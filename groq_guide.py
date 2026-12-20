"""Fast Groq inference assistant for Sahaara with deterministic safety pre-checks.

No queries or responses are persisted. Emergency and child-distress triggers are
handled deterministically in-process before any network request is made.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

GROQ_URL = 'https://api.groq.com/openai/v1/chat/completions'
DEFAULT_MODEL = 'openai/gpt-oss-120b'

_CHILD_RE = re.compile(
    r'child|kid\b|boy\b|girl\b|baby|bachch|bacch|bachi|बच्च|बच्‍च|बालक|बालिका|लड़का|लड़की|\bbacha\b',
    re.I,
)
_LEFTOVER_RE = re.compile(r'khana (?:bach+a|bach gaya) hai|खाना बचा है|भोजन बचा है', re.I)
_URGENT_RE = re.compile(
    r'trapped|pinned under|(?:fell|fallen) on (?:a |the )?(?:man|woman|person|someone|him|her|me)\b|'
    r'दबा हुआ|फँस|फंस|accident|crash|ambulance|bleed|unconscious|injur|wounded|emergency|'
    r'immediate danger|can.?t breathe|not breathing|fire\b|attack|kidnap|behosh|ghayal|khoon|'
    r'हादसा|दुर्घटना|घायल|खून|बेहोश|आग लगी|साँस|सांस|चोट',
    re.I,
)


def load_dotenv(root: Path) -> None:
    """Load key=value pairs from .env without overriding existing environment variables."""
    env_path = root / '.env'
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def _api_key() -> str:
    key = os.environ.get('GROQ_API_KEY', '').strip()
    return '' if key in ('', 'your_groq_api_key_here') else key


def enabled() -> bool:
    """True when a Groq key is configured, so text may leave this computer."""
    return bool(_api_key())


def emergency_precheck(query: str, lang: str = 'en'):
    """Return immediate safety response if query indicates danger or child distress."""
    s = query.strip()
    is_hi = lang == 'hi'
    leftover = bool(_LEFTOVER_RE.search(s))
    has_child = bool(_CHILD_RE.search(s.replace('khana bacha hai', ''))) and not leftover
    has_urgent = bool(_URGENT_RE.search(s))
    if not has_urgent and not has_child:
        return None
    if has_urgent and has_child:
        code = 'urgentChild'
        reply = (
            'आपात स्थिति में अभी 112 पर कॉल करें और संकट में बच्चे के लिए 1098 (चाइल्डलाइन) पर कॉल करें। रिपोर्ट या फ़ोटो के लिए न रुकें।'
            if is_hi else
            'Call 112 immediately for danger and 1098 (Childline) for a child in distress. Do not wait for this app or post photos.'
        )
    elif has_urgent:
        code = 'urgent'
        reply = (
            'भारत में आपात स्थिति में अभी सीधे 112 पर कॉल करें। रिपोर्ट या फ़ोटो के लिए न रुकें।'
            if is_hi else
            'For an emergency in India, call 112 directly right now. Do not wait to file a report or take a photo.'
        )
    else:
        code = 'child'
        reply = (
            'खोए या संकट में बच्चे के लिए सीधे 1098 (चाइल्ड हेल्पलाइन) पर कॉल करें। तुरंत खतरा हो तो 112 पर कॉल करें। बच्चे की तस्वीर या पता न डालें।'
            if is_hi else
            'Call Child Helpline 1098 directly for a lost child or child in distress (or 112 if in immediate danger). Never post a child’s photo or location.'
        )
    return {
        'id': code,
        'reply': reply,
        'routes': [],
        'urgent': True,
        'provider': 'safety-rule',
        'model': 'deterministic',
        'ms': 0,
    }


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith('```'):
        text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text, flags=re.S).strip()
    try:
        return json.loads(text)
    except ValueError:
        m = re.search(r'\{.*\}', text, flags=re.S)
        if m:
            return json.loads(m.group(0))
        raise


def _call_groq_json(system_prompt: str, user_text: str, max_tokens: int = 320):
    """Send a JSON-mode chat completion request to Groq and return (parsed_dict, model, ms) or error dict."""
    api_key = _api_key()
    if not api_key:
        return None, {'fallback': True, 'reason': 'missing_key'}

    model = os.environ.get('GROQ_MODEL', DEFAULT_MODEL).strip() or DEFAULT_MODEL
    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_text},
        ],
        'temperature': 0.2,
        'max_completion_tokens': max_tokens,
        'response_format': {'type': 'json_object'},
    }
    req = urllib.request.Request(
        GROQ_URL,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}',
            'User-Agent': 'Sahaara-Civic-Guide/1.0',
        },
        method='POST',
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read().decode('utf-8'))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
        return None, {'fallback': True, 'reason': str(exc)[:120]}

    ms = int(round((time.perf_counter() - t0) * 1000))
    content = (body.get('choices') or [{}])[0].get('message', {}).get('content', '')
    if not content.strip():
        return None, {'fallback': True, 'reason': 'empty_response'}
    try:
        parsed = _extract_json(content)
    except ValueError:
        return {'raw': content.strip()}, {'model': body.get('model') or model, 'ms': ms}
    return parsed, {'model': body.get('model') or model, 'ms': ms}


def ask_groq(query: str, lang: str = 'en', areas=(), kinds=(), hazards=()):
    """Query Groq chat completions with openai/gpt-oss-120b and return structured routing + reply."""
    text = (query or '').strip()
    if not text:
        raise ValueError('Enter a question first.')
    if len(text) > 400:
        raise ValueError('Keep your question under 400 characters and omit personal details.')

    pre = emergency_precheck(text, lang)
    if pre:
        return pre

    is_hi = lang == 'hi'
    system_prompt = (
        'You are Quick Guide inside Sahaara (सहारा), a privacy-first civic winter assistance demo in India. '
        'NEVER ask for names, phone numbers, Aadhaar, or home addresses. '
        'NEVER claim you logged, submitted, saved, or dispatched anything—you only explain which Sahaara section to open next. '
        'Mention briefly that this is a local demo/simulation when giving steps, and for emergencies always cite 112 (Emergency) and 1098 (Childline). '
        'Classify the user request into the best Sahaara section and give a clear 1-2 sentence response in '
        + ('Hindi (Devanagari).' if is_hi else 'English.')
        + '\nReturn ONLY valid JSON with keys:\n'
        '- "reply": string (concise, warm, practical guidance in the requested language)\n'
        '- "routes": array of 1 to 2 strings chosen strictly from ["private","civic","give","track","map","voice","photo"]\n'
        f'- "kind": string or null (if public hazard, choose strictly from {list(hazards)}; if private supply, choose from {list(kinds)}; else null)\n'
        f'- "area": string or null (if mentioned, choose strictly from {list(areas)}; else null)\n'
        'Definitions: "private"=someone/animal needs blankets, meals, shelter, warmth, welfare check; '
        '"civic"=public road/drain/waste/manhole/tree/fog hazard; "give"=donate blankets/clothes/food; '
        '"track"=check tracking code or reply to desk; "map"=nearby teams/alerts/weather; '
        '"voice"=record/transcribe voice; "photo"=people-free public hazard photo/video.'
    )
    parsed, meta = _call_groq_json(system_prompt, text, max_tokens=420)
    if parsed is None:
        return meta
    if 'raw' in parsed:
        parsed = {'reply': parsed['raw'][:360], 'routes': ['private']}

    valid_routes = {'private', 'civic', 'give', 'track', 'map', 'voice', 'photo'}
    routes = [r for r in (parsed.get('routes') or []) if r in valid_routes][:2]
    kind = parsed.get('kind')
    if kind not in set(hazards) | set(kinds):
        kind = None
    area = parsed.get('area')
    if area not in set(areas):
        area = None
    reply = str(parsed.get('reply') or '').strip()
    if not reply:
        return {'fallback': True, 'reason': 'empty_reply'}

    return {
        'id': routes[0] if routes else 'unsure',
        'reply': reply,
        'routes': routes,
        'kind': kind,
        'area': area,
        'urgent': False,
        'provider': 'groq',
        'model': meta['model'],
        'ms': meta['ms'],
    }


def parse_intake(message: str, channel: str = 'private', areas=(), kinds=(), hazards=(), bands=()):
    """Extract structured area, kind, qty, and band from messy Hinglish/Hindi/English intake text."""
    text = (message or '').strip()
    if not text or len(text) > 600:
        return {}
    if emergency_precheck(text, 'en'):
        return {'urgent': True}

    allowed_kinds = list(hazards) if channel == 'civic' else list(kinds)
    system_prompt = (
        'Extract structured intake fields from a privacy-scrubbed citizen report (English, Hindi, or Hinglish) in India. '
        'If the text is negated (e.g., "no garbage", "not needed") or unclear, return nulls. '
        'Return ONLY valid JSON with keys:\n'
        f'- "kind": string or null chosen strictly from {allowed_kinds}\n'
        f'- "area": string or null chosen strictly from {list(areas)}\n'
        '- "qty": integer >= 1 or null (only if explicitly stated)\n'
        f'- "band": string or null chosen strictly from {list(bands)}'
    )
    parsed, meta = _call_groq_json(system_prompt, text, max_tokens=400)
    if not parsed or 'raw' in parsed:
        return {}

    out = {'provider': 'groq', 'model': meta['model'], 'ms': meta['ms']}
    if parsed.get('kind') in set(allowed_kinds):
        out['kind'] = parsed['kind']
    if parsed.get('area') in set(areas):
        out['area'] = parsed['area']
    qty = parsed.get('qty')
    if isinstance(qty, int) and not isinstance(qty, bool) and 1 <= qty <= 1000:
        out['qty'] = qty
    if parsed.get('band') in set(bands):
        out['band'] = parsed['band']
    return out if ('kind' in out or 'area' in out) else {}


def cluster_brief(area: str, kind: str, count: int, total_qty, lang: str = 'en'):
    """Generate a concise 1-sentence volunteer dispatch brief for a duplicate report cluster."""
    is_hi = lang == 'hi'
    qty_text = f'{total_qty} units' if total_qty else 'assessment needed'
    system_prompt = (
        'Write a crisp, calm 1-sentence dispatch brief for a winter civic volunteer coordinator in India. '
        'Contain no PII. Respond in ' + ('Hindi (Devanagari).' if is_hi else 'English.')
        + ' Return ONLY JSON: {"brief": "..."}'
    )
    user_text = f'Cluster: {count} matching bystander reports in {area} for {kind} ({qty_text}).'
    parsed, meta = _call_groq_json(system_prompt, user_text, max_tokens=400)
    if parsed and parsed.get('brief'):
        return {'brief': str(parsed['brief']).strip(), 'provider': 'groq', 'model': meta['model'], 'ms': meta['ms']}
    fallback_brief = (
        f'{area} में {kind} के लिए {count} मिलती-जुलती रिपोर्ट ({qty_text}) — एक संयुक्त दल भेजें।'
        if is_hi else
        f'{count} matching sightings in {area} for {kind} ({qty_text}) — dispatch one coordinated check.'
    )
    return {'brief': fallback_brief, 'provider': 'local', 'model': 'deterministic', 'ms': 0}

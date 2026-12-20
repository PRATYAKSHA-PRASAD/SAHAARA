// Sahaara AI for the Netlify-hosted demo.
// The Groq key stays here, on the server. The browser never sees it.
// pwa/build.py fills SAHAARA from the Python app (allowed lists, safety
// patterns and fixed emergency replies) so both editions follow one policy.
const SAHAARA = /*SAHAARA*/{"areas":[],"kinds":[],"privateKinds":[],"hazards":[],"bands":[],"maxQuantity":1000000,"childRe":"$^","urgentRe":"$^","leftoverRe":"$^","replies":{"en":{},"hi":{}}}/*END*/;

const GROQ_URL = 'https://api.groq.com/openai/v1/chat/completions';
const DEFAULT_MODEL = 'openai/gpt-oss-120b';
const ROUTES = ['private', 'civic', 'give', 'track', 'map', 'voice', 'photo'];
const CHILD = new RegExp(SAHAARA.childRe, 'i');
const URGENT = new RegExp(SAHAARA.urgentRe, 'i');
const LEFTOVER = new RegExp(SAHAARA.leftoverRe, 'i');

export const config = {
  path: ['/guide', '/api/intake', '/api/brief', '/api/status'],
  // Limits each visitor so the public endpoint cannot drain the Groq account.
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};

function apiKey() {
  const key = (process.env.GROQ_API_KEY || '').trim();
  return key === 'your_groq_api_key_here' ? '' : key;
}

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status,
  headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' },
});

export function emergencyPrecheck(text, lang = 'en') {
  const s = text.trim();
  const leftover = LEFTOVER.test(s);
  const child = CHILD.test(s.replace('khana bacha hai', '')) && !leftover;
  const urgent = URGENT.test(s);
  if (!urgent && !child) return null;
  const id = urgent && child ? 'urgentChild' : urgent ? 'urgent' : 'child';
  const replies = SAHAARA.replies[lang === 'hi' ? 'hi' : 'en'];
  return { id, reply: replies[id], routes: [], urgent: true, provider: 'safety-rule', model: 'deterministic', ms: 0 };
}

function extractJson(text) {
  let s = text.trim();
  if (s.startsWith('```')) s = s.replace(/^```(?:json)?\s*|\s*```$/gs, '').trim();
  try { return JSON.parse(s); } catch {
    const m = s.match(/\{[\s\S]*\}/);
    if (m) return JSON.parse(m[0]);
    throw new Error('not json');
  }
}

async function callGroq(system, user, maxTokens) {
  const key = apiKey();
  if (!key) return [null, { fallback: true, reason: 'missing_key' }];
  const model = (process.env.GROQ_MODEL || '').trim() || DEFAULT_MODEL;
  const started = Date.now();
  let body;
  try {
    const r = await fetch(GROQ_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}`, 'User-Agent': 'Sahaara-Civic-Guide/1.0' },
      body: JSON.stringify({
        model,
        messages: [{ role: 'system', content: system }, { role: 'user', content: user }],
        temperature: 0.2,
        max_completion_tokens: maxTokens,
        response_format: { type: 'json_object' },
      }),
      signal: AbortSignal.timeout(9000),
    });
    if (!r.ok) return [null, { fallback: true, reason: `groq_${r.status}` }];
    body = await r.json();
  } catch {
    return [null, { fallback: true, reason: 'network' }];
  }
  const ms = Date.now() - started;
  const content = body?.choices?.[0]?.message?.content || '';
  if (!content.trim()) return [null, { fallback: true, reason: 'empty_response' }];
  try {
    return [extractJson(content), { model: body.model || model, ms }];
  } catch {
    return [{ raw: content.trim() }, { model: body.model || model, ms }];
  }
}

const isInt = (v, lo, hi) => Number.isSafeInteger(v) && v >= lo && v <= hi;
const list = a => JSON.stringify(a);

export async function askGroq(query, lang) {
  const text = typeof query === 'string' ? query.trim() : '';
  if (!text) return [{ error: 'Enter a question first.' }, 400];
  if (text.length > 400) return [{ error: 'Keep your question under 400 characters and omit personal details.' }, 400];
  const pre = emergencyPrecheck(text, lang);
  if (pre) return [pre, 200];
  const areas = SAHAARA.areas, kinds = SAHAARA.kinds, hazards = SAHAARA.hazards;
  const system =
    'You are Quick Guide inside Sahaara (सहारा), a privacy-first civic winter assistance demo in India. ' +
    'NEVER ask for names, phone numbers, Aadhaar, or home addresses. ' +
    'NEVER claim you logged, submitted, saved, or dispatched anything—you only explain which Sahaara section to open next. ' +
    'Mention briefly that this is a local demo/simulation when giving steps, and for emergencies always cite 112 (Emergency) and 1098 (Childline). ' +
    'Classify the user request into the best Sahaara section and give a clear 1-2 sentence response in ' +
    (lang === 'hi' ? 'Hindi (Devanagari).' : 'English.') +
    '\nReturn ONLY valid JSON with keys:\n' +
    '- "reply": string (concise, warm, practical guidance in the requested language)\n' +
    `- "routes": array of 1 to 2 strings chosen strictly from ${list(ROUTES)}\n` +
    `- "kind": string or null (if public hazard, choose strictly from ${list(hazards)}; if private supply, choose from ${list(kinds)}; else null)\n` +
    `- "area": string or null (if mentioned, choose strictly from ${list(areas)}; else null)\n` +
    'Definitions: "private"=someone/animal needs blankets, meals, shelter, warmth, welfare check; ' +
    '"civic"=public road/drain/waste/manhole/tree/fog hazard; "give"=donate blankets/clothes/food; ' +
    '"track"=check tracking code or reply to desk; "map"=nearby teams/alerts/weather; ' +
    '"voice"=record/transcribe voice; "photo"=people-free public hazard photo/video.';
  let [parsed, meta] = await callGroq(system, text, 420);
  if (!parsed) return [meta, 200];
  if ('raw' in parsed) parsed = { reply: parsed.raw.slice(0, 360), routes: ['private'] };
  const routes = (Array.isArray(parsed.routes) ? parsed.routes : []).filter(r => ROUTES.includes(r)).slice(0, 2);
  const kind = [...hazards, ...kinds].includes(parsed.kind) ? parsed.kind : null;
  const area = areas.includes(parsed.area) ? parsed.area : null;
  const reply = String(parsed.reply || '').trim().slice(0, 600);
  if (!reply) return [{ fallback: true, reason: 'empty_reply' }, 200];
  return [{ id: routes[0] || 'unsure', reply, routes, kind, area, urgent: false, provider: 'groq', model: meta.model, ms: meta.ms }, 200];
}

export async function parseIntake(message, channel) {
  const text = typeof message === 'string' ? message.trim() : '';
  if (!text || text.length > 600) return [{}, 200];
  if (emergencyPrecheck(text, 'en')) return [{ urgent: true }, 200];
  const allowed = channel === 'civic' ? SAHAARA.hazards : SAHAARA.privateKinds;
  const system =
    'Extract structured intake fields from a privacy-scrubbed citizen report (English, Hindi, or Hinglish) in India. ' +
    'If the text is negated (e.g., "no garbage", "not needed") or unclear, return nulls. ' +
    'Return ONLY valid JSON with keys:\n' +
    `- "kind": string or null chosen strictly from ${list(allowed)}\n` +
    `- "area": string or null chosen strictly from ${list(SAHAARA.areas)}\n` +
    '- "qty": integer >= 1 or null (only if explicitly stated)\n' +
    `- "band": string or null chosen strictly from ${list(SAHAARA.bands)}`;
  const [parsed, meta] = await callGroq(system, text, 400);
  if (!parsed || 'raw' in parsed) return [{}, 200];
  const out = { provider: 'groq', model: meta.model, ms: meta.ms };
  if (allowed.includes(parsed.kind)) out.kind = parsed.kind;
  if (SAHAARA.areas.includes(parsed.area)) out.area = parsed.area;
  if (isInt(parsed.qty, 1, 1000)) out.qty = parsed.qty;
  if (SAHAARA.bands.includes(parsed.band)) out.band = parsed.band;
  return [('kind' in out || 'area' in out) ? out : {}, 200];
}

export async function clusterBrief({ area, kind, count = 2, totalQty = null, lang }) {
  const needs = [...SAHAARA.kinds, ...SAHAARA.hazards, ...SAHAARA.privateKinds];
  if (!SAHAARA.areas.includes(area) || !needs.includes(kind)) return [{ error: 'Choose a listed area and need.' }, 400];
  if (!isInt(count, 2, 500)) return [{ error: 'Check the cluster size.' }, 400];
  if (totalQty !== null && !isInt(totalQty, 0, SAHAARA.maxQuantity)) return [{ error: 'Check the cluster quantity.' }, 400];
  const hi = lang === 'hi';
  const qtyText = totalQty ? `${totalQty} units` : 'assessment needed';
  const system =
    'Write a crisp, calm 1-sentence dispatch brief for a winter civic volunteer coordinator in India. ' +
    'Contain no PII. Respond in ' + (hi ? 'Hindi (Devanagari).' : 'English.') + ' Return ONLY JSON: {"brief": "..."}';
  const [parsed, meta] = await callGroq(system, `Cluster: ${count} matching bystander reports in ${area} for ${kind} (${qtyText}).`, 400);
  if (parsed?.brief) return [{ brief: String(parsed.brief).trim().slice(0, 400), provider: 'groq', model: meta.model, ms: meta.ms }, 200];
  return [{ fallback: true, reason: meta.reason || 'no_brief' }, 200];
}

export default async (req) => {
  const url = new URL(req.url);
  if (url.pathname === '/api/status') return json({ ai: Boolean(apiKey()) });
  if (req.method !== 'POST') return json({ error: 'Use POST.' }, 405);
  // Browsers always send Origin on POST. This stops other sites from using the key.
  let sameSite = false;
  try { sameSite = new URL(req.headers.get('origin') || '').host === url.host; } catch {}
  if (!sameSite) return json({ error: 'Use the Sahaara site.' }, 403);
  const raw = await req.text();
  if (raw.length > 4000) return json({ error: 'Request too large.' }, 413);
  let d;
  try { d = JSON.parse(raw); } catch { return json({ error: 'Invalid request.' }, 400); }
  if (!d || typeof d !== 'object' || Array.isArray(d)) return json({ error: 'Invalid data.' }, 400);
  const lang = d.lang === 'hi' ? 'hi' : 'en';
  let result;
  if (url.pathname === '/guide') result = await askGroq(d.query, lang);
  else if (url.pathname === '/api/intake') result = await parseIntake(d.message, d.channel === 'civic' ? 'civic' : 'private');
  else if (url.pathname === '/api/brief') result = await clusterBrief({ ...d, lang });
  else return json({ error: 'Not found.' }, 404);
  return json(...result);
};

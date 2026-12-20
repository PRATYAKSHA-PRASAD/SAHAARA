## Architecture and limits

Browser → loopback Python HTTP server → SQLite. The server sends only area, category, count and fictional inventory fields to Match. The function has no database access. It filters for a full single-hub match, then ranks by approximate area-centre distance, more stock and lower ID. Linear scan, linear worst-case candidate storage. No road routing. SAM mode checks the returned decision against local Python before applying it.

SQLite BEGIN IMMEDIATE serializes state changes. The first valid reservation changes stock and status together. A second sees Reserved and cannot deduct again. SAM runs outside the transaction. Before committing, the server checks that the case is still in Review and the same hub still wins with current inventory. If availability changes the decision, reload and retry. Offers have a separate table and only Review can become Accepted or Declined. Private cases cannot enter Published. Public responses omit all inventory. The separate coordinator inventory endpoint requires a desk key.

Tracking codes are bearer secrets. Local users can read the database. The key is temporary, not production authentication. No encryption at rest, rate limits or automatic deletion. Close the browser after a shared demo. Do not host this server publicly. Keep personal data, exact locations and images of people out.

### Optional Groq assistant

`groq_guide.py` calls the Groq chat completions API (default model `openai/gpt-oss-120b`) only when `GROQ_API_KEY` is set in the environment or in `.env`. It powers three features: Ask Sahaara replies, structured reading of free-text reports (`suggest` with `ai: true`) and dispatch briefs for duplicate clusters on the desk. Emergency and child-distress text is matched by fixed rules first and never sent. Negated text stays local. The browser removes phone, Aadhaar-style, email and link patterns before sending. Every model answer is filtered to the allowed sections, areas, needs and group sizes; anything else is dropped. Timeouts, errors or a missing key fall back to the local rules, so the app behaves the same without the key. The server does not log or store Groq requests or responses; suggested fields are only saved if the person confirms the report. Unit and browser checks run with the key cleared and mock the API.

The hosted demo has no Python server, so on Netlify a Netlify Function (`pwa/netlify-groq.mjs`, written to `../netlify-functions/groq.mjs` by `pwa/build.py`) does the same job in JavaScript. The build copies the allowed lists, safety patterns and fixed emergency replies from the Python modules into it, so both editions share one policy. `pwa/bridge.js` asks `/api/status` once; only `{"ai":true}` routes Ask Sahaara, `suggest` and `clusterBrief` through the function, after the in-browser simulation has answered. The build forces the page's initial `ai` flag off, so a key on the build machine never leaks into the static files. `node pwa/netlify_check.mjs` tests the function with Groq stubbed.

### Decisions and public data

The browser loads winter.html, winter.js, season.js, near.js, tools.js, theme.css, portal.css and winter.css. The release excludes superseded JavaScript screens. The current map uses Leaflet, an offline Indian place index, offline Patna geometry and automatic online street tiles when the map is visible. A coordinator simulates the assigned teams. No real organisation is authenticated or contacted.

AWS SAM CLI runs three small Python Lambda handlers in Docker. Match answers “Which desk can cover the request?” Route answers “Which civic desk handles this reviewed category?” Try the same WSL invocation above with `Route -e civic.json`. Refer selects an assessment desk by category. These functions can be tested separately with fixed events and the same runtime definition as the UI. Python alone works for quick tests. In SAM mode the app requires a matching result from SAM before applying a decision. The local server holds the desk key, database and decision receipts. No handler receives pins, locality notes, private descriptions, chat messages, images or tracking codes. No AWS cloud resources are created.

Run `python routing_eval.py` for 1,500 synthetic blanket requests across four areas, quantities 1–15 and 25 pairs of stock levels. The nearest desk had capacity in 460. Searching eligible desks found 724 feasible matches, including 264 alternatives. In 776 neither could cover the request. This compares two policies on constructed inputs only.

### Optional inputs

On a new Windows installation use Python 3.12 for the separate media environment. Skip this setup on the prepared laptop. Network access is needed for packages and the one-time model download. The downloader checks pinned revisions and file hashes. Rerun after an interrupted download.

```powershell
py -3.12 -m venv ..\Sahaara-ML\env
..\Sahaara-ML\env\Scripts\python.exe -m pip install -r requirements-media.txt
py -3.12 fetch_models.py
```

Keep the environment and weights outside Git. SAHAARA_MODELS can override the sibling Sahaara-ML directory for both scripts. Text and manual selection work without models.

- Local speech recognition may mishear words or place names. Earlier model dependencies and local experiments remain in the checkout for reproducibility.
- **Photo / video** switches to public hazards. Try a generated street scene → Suggest issue locally → check Street waste → choose Danapur → Send for review. Confirm the board remains empty. In Response desk verify and publish, then inspect Find help. Use only synthetic people-free scenes. No accident footage, faces or plates. CLIP compares a still or three silent frames with short labels. User-selected previews stay hidden until a people-free confirmation. The confirmation is a self-check, with no automatic anonymization. If a person is involved, switch to private text. A weak or divided result can leave the issue blank. This cannot reliably detect sensitive content, diagnose emergencies or identify who needs help.
- Chrome decodes media up to 20 MB and sends resized scene pixels to a local worker. No images are stored. Type `python media_check.py --vision` to exercise the generated photo and repeated-frame clip.
- The interface automatically requests an [Open-Meteo](https://open-meteo.com/) city estimate and time in IST. The provider sees a public city reference point and network IP. Results cache for 15 minutes. Service failures show an unavailable state. There is no simulated fallback. See [terms](https://open-meteo.com/en/terms).

## Draft benchmark

Run `python benchmark.py`. These 26 development examples test extraction and deferral. The old out-of-range example used 101. Since 101 is now valid, the new fixture uses 1,000,001. The original and revised totals below are not a fixed-set comparison.

| Synthetic check | Original | Revised |
| --- | ---: | ---: |
| Clear drafts exactly right | 4/10 | 10/10 |
| Ambiguous or invalid inputs deferred | 6/16 | 16/16 |

These are development fixtures used to refine the rules. They cannot establish real-world accuracy. The parser accepts a limited vocabulary and may reject ordinary phrasing or misunderstand intent. Review is always required. No external model receives a draft. A future LLM trial needs verified access, pricing, a spending limit and privacy review before any call.


## Map data

roads.json contains a simplified selection of road, rail and water geometry from nine zoom-12 tiles (x 3015–3017, y 1745–1747, snapshot 20261214_190122_pt). [OpenFreeMap](https://openfreemap.org/) · [© OpenMapTiles](https://openmaptiles.org/) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright). This adapted data is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Retain the attribution and data licence on redistribution. The app draws the bundled geometry locally. Some map details are omitted and tile boundaries may be visible.

The search index and approximate reference areas also use zoom-14 OpenFreeMap place and road labels from the same regional snapshot under the data licence above. Search is local and incomplete. Long and repeated street names may resolve to an approximate midpoint. The grid labels are demo identifiers, not official municipal wards. Matching distances use these coarse reference points. The routing comparison deliberately retains its original four-area fixture for comparability.

### India edition attribution

The Indian place index is adapted from the [GeoNames cities5000 dataset](https://download.geonames.org/export/dump/), filtered by country code IN and rounded. © GeoNames, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It contains 6,596 entries including duplicate names and incomplete local coverage. The index is not an address or border authority. [Leaflet 1.9.4](https://leafletjs.com/) is bundled under the accompanying Leaflet-LICENSE.txt. Interactive street views use [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) subject to the [tile usage policy](https://operations.osmfoundation.org/policies/tiles/). Keep attribution visible. The tutorial uses screenshots of the fictional app with Microsoft Zira synthetic narration, encoded with PyAV.

## Review policy

A single weather report needs matching city conditions no older than 30 minutes or a second reporting session in the same area within 30 minutes. The coordinator still decides. Shaking needs two sessions. Sessions are not verified people. A weather code cannot establish visibility on a particular road. Weather and shaking alerts expire after 30 minutes, other hazards after two hours.

The directory uses fictional named desks and synthetic city inboxes. Only one team holds a current invitation. A stale acceptance is rejected. An accepting team can flag a supply need. The first matching local offer approved by a coordinator clears that flag. There is no real-time NGO feed or proof of delivery. Food distribution is simulated. Stock belongs to a separate Patna exercise. A donation description stays in the private queue.

## Credits

Berkshire Swash and Gotu are distributed with their SIL Open Font Licenses. Claude supplied review suggestions. The author also used Antigravity for review.


I used ChatGPT for planning and starter-code assistance, Codex for implementation, UI, tooling, testing and documentation, and Google Antigravity for a read-only review. The generated street example uses OpenAI image generation. The interface uses HTML, CSS, JavaScript and custom SVG. Python and SQLite run locally. AWS SAM CLI and Docker run the handlers. Playwright and Chrome exercise the UI.

Experimental voice typing uses faster-whisper. The guides use Microsoft Zira and Kokoro hf_alpha with eSpeak NG. The India edition uses Leaflet, OpenStreetMap and [GeoNames](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for GeoNames data. Visual suggestions use [quantized CLIP](https://huggingface.co/Xenova/clip-vit-base-patch32) with ONNX Runtime. These are pretrained models. Model weights are separate. City conditions come from [Open-Meteo](https://open-meteo.com/). Offline map data from [OpenFreeMap](https://openfreemap.org/), [© OpenMapTiles](https://openmaptiles.org/) and [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).


The five campaign scenes are fictional illustrations generated with OpenAI image generation. Claude provided review feedback.

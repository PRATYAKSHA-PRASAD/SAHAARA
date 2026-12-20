# Sahaara · फ़र्क पड़ता है, जब कोई रुकता है।

*It makes a difference when someone stops.*

A privacy-first winter-help web app for India. A bystander can ask for help privately, flag a public hazard for review, or offer supplies. A coordinator invites one nearby fictional team at a time. If a team declines, the invitation moves to the next eligible team. If nobody accepts, the request stays open.

Built solo for **AWS Winter Hacks 2026** (WeMakeDevs × AWS Builder Center, Bharat Builds Tour) by Pratyaksha Prasad, second-year AI & DS student at IIT Patna. Work started on 18 December 2026; the commit history shows the build from that date.

**[Open the latest demo](https://sahara-ai-help.netlify.app/)** · [User guide](docs/Sahaara-User-Guide.pdf) · [Earlier AWS Amplify PWA](https://demo.d1ifvidvxuo79w.amplifyapp.com/)

Use fictional examples only. On Netlify, optional AI features can send text to Groq via a server function. Keep names, contact details and exact locations out of prompts.

Try Report → Show all steps → Hinglish → Read sample message → Confirm private request. In the **same tab**, choose Response desk → Load cases. To reproduce the Match decision, expand the optional local stock simulation and choose Match & reserve.

This demo runs Python and SQLite inside the browser using [Pyodide](https://pyodide.org/) 0.27.7. Each tab has its own fictional data. Reloading clears requests and tracking codes. The desk role is a simulation in that tab. For a private desk key, separate windows, the larger Whisper Base speech model, and AWS SAM, use the laptop edition below. The tutorial videos demonstrate the laptop edition.

**Media on the web** — Choose Voice note, record yourself or select audio, choose English or Hindi and tap Transcribe. Correct the draft before confirming. Under Public hazard, capture or select a people-free scene, confirm that it contains no identifying details, then tap Suggest hazard. Use clips up to 20 seconds and files up to 20 MB. The installed app needs camera or microphone permission for capture. Recording video uses no sound.

The PWA supports optional [Whisper Tiny](https://huggingface.co/Xenova/whisper-tiny) and [CLIP](https://huggingface.co/Xenova/clip-vit-base-patch32) downloads on demand (roughly 55 MB for voice, 100 MB for vision). Inference uses Transformers.js and ONNX Runtime Web in a browser worker. Media stays on the device. Slower phones may need extra time or manual entry. Verify suggestions, especially mixed-language speech. The offline guide uses local rules. The Netlify build also supports optional Groq replies. No Bedrock endpoint or cloud transcription is used.

On supported browsers, use Install Sahaara or the browser install menu. After an online visit the service worker can show emergency information offline. It never caches reports or queues a request. The full demo requires internet access. City weather and street maps depend on external providers.

[Timed demo walkthrough](DEMO.md)

**Simulation only.** All data, NGOs and stock are invented. No real NGO participates. No alerts, messages or supplies leave the demo for a partner. Emergency guidance stays visible without signing in.

## What the laptop edition does

- **Report:** ask for help privately (no contact details are collected) or flag a public hazard. Voice input can help draft a report. Photo and video suggestions are limited to public hazards. Review all suggestions before submitting.
- **Donate:** offer blankets, clothes or meals. Large offers (over 100) need a simulated NGO quantity check before they can be accepted. The maximum is 1,000,000.
- **Track:** follow a request with a private code. The invitation history shows who was asked, who declined and who accepted.
- **Find help:** weather, emergency guidance and nearby services, with an offline Patna road map.
- **Response desk:** a coordinator, protected by a key, invites one team at a time and decides on offers.

## How AWS is used

AWS Amplify Hosting serves the earlier PWA over HTTPS. The web demo runs the matching logic inside the browser. The separate AWS Lambda console test demonstrates the same Match handler in Mumbai. No public Lambda endpoint is needed.

Python serves the UI and stores changes in SQLite. Three **AWS Lambda** handlers (Python 3.12) are defined in `template.yaml` with **AWS SAM**:

| Function | File | Job |
| --- | --- | --- |
| **Refer** | `service/referral.py` | Selects the service for a private request |
| **Route** | `service/civic.py` | Sends a public issue to the right district desk |
| **Match** | `service/router.py` | Checks the separate stock pilot and picks the nearest team with enough stock |

In SAM mode, the app checks each local Lambda response against its own Python policy before it commits anything.

**Local app and cloud test**

- The default app runs Python locally. In SAM mode, all three functions run locally with the AWS SAM CLI and Docker (`sam local invoke`).
- The **Match** function was also deployed by hand and tested in the AWS Lambda console (Mumbai, `ap-south-1`, Python 3.12, handler `router.handler`) with `event.json`. It returned `{"partner": 2, "km": 2.05}`.
- The console test is separate from the app. The app does not call the deployed Lambda. Route and Refer run locally. The manually created Match has a 3-second timeout. The SAM template specifies 10 seconds.

```sh
sam local invoke Match -e event.json
```

Expected output: `{"partner":2,"km":2.05}`. With SAM and Docker installed, run `python sam_demo.py` for a checked local launch. The first run may download an image. On the prepared Windows laptop, `.\demo.cmd community` uses Docker in Ubuntu-20.04 under WSL and opens port 8774. Inspect scripts before running them.

To reproduce Match inside the app, submit the three-blanket Patna Junction sample and open **Optional local stock simulation** in Response desk. Choose **Match & reserve**. The result should show River Hub and 2.05 km. An oversized request stays in Review.

## Run the laptop edition

Extract or clone the whole folder and open a terminal there. Use Python 3.11 or newer. The core app needs only the standard library. Groq is optional and also uses only the standard library.

```sh
python -B app.py --fresh --port 8795
```

Open <http://127.0.0.1:8795/>. Leave the terminal open. This command creates a temporary database, and closing the server ends the session. Use the server address, not an HTML file.

**Optional Sahaara AI (Groq):** the laptop edition can use Groq to read messy Hinglish reports, answer Ask Sahaara and write a one-line dispatch brief for duplicate reports. Copy `.env.example` to `.env` and set `GROQ_API_KEY` (and optionally `GROQ_MODEL`). Without a key, everything runs locally with the built-in rules. With a key, the text you ask Sahaara to read and your Ask Sahaara questions are sent to Groq after phone numbers, ID numbers, emails and links are removed in the browser; the app says so on screen. Emergency and child-distress messages are answered by fixed local rules and never sent. Keep `.env` out of commits, screenshots and archives. The hosted web demo uses Groq only when deployed to Netlify with the Sahaara AI function (see below); on Amplify or any plain static host it stays local.

**Coordinator key:** the key is printed in the terminal at launch. Use it privately in a second browser window. A host can instead set `SAHAARA_DESK_KEY` to a long random ASCII secret of at least 12 characters before launch. Never put the key in source, screenshots or recordings.

Choose **How to use** for narrated English and Hindi walkthroughs. The language switch changes the video too. Choose Donate or Bulk verification in the chapter menu to follow a fictional 30,000-meal offer from entry to acceptance.

## Try it in two windows

1. Choose **Someone needs help**, tick warm clothing and meals, then pick a broad area or use the map. Review before confirming. Save the private code for Track.
2. In **Response desk**, load cases with the key. Choose **Request nearest NGO**. Decline once, check the invitation history in Track, and let the next team accept. A team can flag a need for supplies. A pending question needs an answer or a simulated independent check before closure.
3. In **Donate**, describe the offer, count garments or estimate people fed, and choose pickup or drop-off. Offers above 100 need a simulated NGO quantity check in Response desk before acceptance. Verification alone never changes inventory. The desk checks local demand again on acceptance. An offer never resolves a case by itself. Only the separate fictional Patna stock pilot keeps quantities.
4. Ask Sahaara "A tree has fallen". Open the suggested hazard form, check the category and choose an area. Only reviewed, published hazards appear on the public map. Private reports stay off it.

## Limits

- Weather loads automatically for a city. Street maps use OpenStreetMap. Location permission is optional. Online providers can see network addresses and the requested city or map tiles. The demo includes offline Patna roads.
- Speech and public-scene suggestions need separate local models and can be wrong. Follow the isolated Python 3.12 setup in `TECHNICAL.md`, then run `python fetch_models.py`. No download is needed to type reports. Photo and video are available only inside Public hazard. Confirm drafts manually.
- Ask Sahaara uses local examples and rules. In the laptop edition with a Groq key set, it can also ask Groq; replies are checked against the allowed sections, areas and needs before they are shown.

## Checks

```sh
python -B -m unittest -q
python benchmark.py
python routing_eval.py
```

Browser scripts need Playwright and installed Chrome: `python release_check.py` (phone layouts), `python ui_check.py` (main journeys) and `python media_check.py --vision` (with local models).

See [TECHNICAL.md](TECHNICAL.md) for architecture, model setup, credits and limitations, and `LICENSE` for rights and credits.

## AI tools used

I designed Sahaara, defined the privacy and coordination rules, tested the workflows and ran the AWS console demo. I used ChatGPT for planning and starter code, Codex for implementation, testing and documentation, and Claude and Google Antigravity for review. See [technical credits](TECHNICAL.md) for the image, model and map sources.

## Rebuild the hosted demo

Use a fresh clone in its own parent directory with Chrome and Python Playwright installed. Run these from the repository root. The build uses sibling folders named `browser-ai`, `pwa-runtime` and `hosted`. Keep them dedicated to this build. Only deploy the generated web archive, never the source checkout or local database.

```sh
python pwa/runtime.py
python pwa/weights.py
python pwa/build.py
python pwa/first.py
python pwa/check.py
python pwa/desktop.py
```

The web archive is `../Sahaara-AI-Web.zip`. The build also writes the Netlify Function to `../netlify-functions/groq.mjs`; check it with `node pwa/netlify_check.mjs` (Groq is stubbed). The Pyodide distribution includes its [MPL 2.0 license and source](https://github.com/pyodide/pyodide/tree/0.27.7). The browser runtime is downloaded separately from the source repository.

The media smoke test uses Chrome's simulated microphone, a generated WAV and a synthetic street clip. Install PyAV and Pillow for the optional fixture generator. From the repository root run `python pwa/fixture.py` once, then `python pwa/media_check.py`. Pass the demo URL with a trailing slash as an argument to the check for the hosted version.

## Host on Netlify with Sahaara AI

The web demo is static, so the Groq key cannot go in it: anyone could read it in the browser. Instead `pwa/build.py` writes a Netlify Function (`../netlify-functions/groq.mjs`, from `pwa/netlify-groq.mjs`) that keeps the key on Netlify and answers `/guide`, `/api/intake`, `/api/brief` and `/api/status`. The page asks `/api/status` when it loads and turns on Ask Sahaara replies, report reading and desk dispatch briefs only if the function has a key. Emergency and child-distress text never leaves the fixed rules.

1. Rebuild as above, so `../hosted` and `../netlify-functions` exist.
2. Install the CLI and sign in: `npm install -g netlify-cli`, then `netlify login`.
3. From the folder that contains `hosted`, run `netlify sites:create` once (or `netlify link` for an existing site).
4. Add the key as an environment variable, either in the Netlify UI (Site configuration → Environment variables, scope including Functions) or with `netlify env:set GROQ_API_KEY <your key>`. Optionally set `GROQ_MODEL`. Never put the key in a file you deploy or commit.
5. Deploy: `netlify deploy --prod --dir=hosted --functions=netlify-functions`. Redeploy after changing the key; Netlify fixes environment values at deploy time.
6. Open the site and check the "Before you share" note says Sahaara AI is on. `https://<your-site>/api/status` should show `{"ai":true}`.

Netlify Drop (drag and drop) cannot deploy functions, so it gives the demo without AI. Tab links such as `/desk` work on any host because the build writes a page for each.

The function is a public endpoint that spends your Groq credit. It accepts only same-site POSTs with small bodies and asks Netlify to rate limit each visitor (30 requests a minute). Origin checks can be faked by scripts, and Netlify does not document which plans enforce the rate limit, so also set a spending limit in the Groq console and rotate the key if usage looks wrong.

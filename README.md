# Sahaara · फ़र्क पड़ता है, जब कोई रुकता है।

A bystander can ask for help privately, flag a public hazard for review or offer supplies. A coordinator invites one nearby fictional team at a time. Declines move the invitation to the next eligible team. If nobody accepts, the request stays open.

**Simulation only.** Use invented details. No real NGO participates. No alerts, messages or supplies leave the demo for a partner. Emergency guidance remains visible without signing in.

## Run the app

Extract the whole folder and open a terminal there. Use Python 3.11+ for the core app. It needs only the standard library.

```sh
python -B app.py --fresh --port 8795
```

Open [Sahaara on this computer](http://127.0.0.1:8795/). Leave the terminal open. Use the printed desk key privately in a second browser window. A host can instead set SAHAARA_DESK_KEY to a long random ASCII secret of at least 12 characters before launch. Never put the key in source, screenshots or recordings. This command creates a temporary database for the session. Closing the server ends the rehearsal. Use the server address, not an HTML file.

Choose **How to use** for narrated English and Hindi walkthroughs. The language switch changes the video too. Choose Donate or Bulk verification in the chapter menu to follow a fictional 30,000-meal offer from entry to acceptance. The in-app guides are separate from the competition video.

## Rehearse in two windows

1. Choose **Someone needs help**, tick warm clothing and meals, then pick a broad area or use the map. Review before confirming. Save the private code for Track. Exact meeting points are optional, only for invented examples.
2. In **Response desk**, load cases with the key. Choose **Request nearest NGO**. Decline once, check the invitation history in Track and let the next team accept. A team can flag a need for supplies. A pending question needs an answer or a simulated independent check before closure.
3. In **Donate**, offers above 100 require a simulated NGO quantity check in Response desk before acceptance. Verification alone never changes inventory. Describe the offer, count garments or estimate people fed, and choose pickup or drop-off. The desk checks local demand again on acceptance. An offer never automatically resolves a case. Only the separate fictional Patna stock pilot keeps quantities.
4. Ask Sahaara “A tree has fallen”. Open the suggested hazard form, check the category and choose an area. Only reviewed, published hazards appear on the public map. Private reports stay off it.

## Where AWS fits

Python serves the UI and stores changes in SQLite. In SAM mode, **Refer** selects the service for a private request, **Route** selects the public issue desk and **Match** checks the separate inventory pilot. The app verifies each response against the Python policy before committing. This edition runs AWS SAM CLI locally with Docker. Nothing was deployed.

```sh
sam local invoke Match -e event.json
```

Expected output is `{"partner":2,"km":2.05}`. With native SAM and Docker, run `python sam_demo.py` for a checked local launch. The first run may download an image. On the prepared Windows laptop, `.\demo.cmd community` uses Docker in Ubuntu-20.04 under WSL as Linux root and opens port 8774. Inspect scripts before running. To reproduce Match, submit the three-blanket Patna Junction sample and open **Optional local stock simulation** in Response desk. Choose **Match & reserve**. The result should show River Hub and 2.05 km. An oversized request remains in Review.

## Limits and checks

Weather loads automatically for a city. Online street maps use OpenStreetMap. Location permission is optional. Online providers can see network addresses and the requested city or map tiles. The demo includes offline Patna roads. Speech and public scene suggestions need separate local models and can be wrong. Follow the isolated Python 3.12 setup in TECHNICAL.md, then run `python fetch_models.py` in that environment. No download is needed to type reports. Photo and video are available only inside Public hazard. Confirm drafts manually. Ask Sahaara uses local examples and rules, with no remote chatbot.

Run `python -B -m unittest -q`, `python benchmark.py` and `python routing_eval.py`. Browser scripts require Playwright and installed Chrome. Run `python release_check.py` for phone checks, `python ui_check.py` for the main journeys and `python media_check.py --vision` with local models. See LICENSE for rights and credits. See [architecture, model setup, credits and limitations](TECHNICAL.md). The hackathon write-up and recording plan are separate from this source bundle.

## Unmerged AWS experiment

See [local tests and deployment boundaries](CLOUD-REVIEW.md). Cloud mode is disabled by default.

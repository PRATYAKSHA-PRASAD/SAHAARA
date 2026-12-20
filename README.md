[README.md](https://github.com/user-attachments/files/36611920/README.md)# Sahaara · फ़र्क पड़ता है, जब कोई रुकता है।

*It makes a difference when someone stops.*

A privacy-first winter-help web app for India. A bystander can ask for help privately, flag a public hazard for review, or offer supplies. A coordinator invites one nearby fictional team at a time. If a team declines, the invitation moves to the next eligible team. If nobody accepts, the request stays open.

Built solo for **AWS Winter Hacks 2026** (WeMakeDevs × AWS Builder Center, Bharat Builds Tour) by Pratyaksha Prasad, [COLLEGE], 2029 batch. Work started on 18 December 2026; the commit history shows the build from that date.

**Demo video:** [ADD YOUTUBE LINK]

**Simulation only.** All data, NGOs and stock are invented. No real NGO participates. No alerts, messages or supplies leave the demo for a partner. Emergency guidance stays visible without signing in.

## What it does

- **Report:** ask for help privately (no contact details are collected) or flag a public hazard. Photos, audio and video are checked and processed on the device, and only public hazards use them.
- **Donate:** offer blankets, clothes or meals. Large offers (over 100) need a simulated NGO quantity check before they can be accepted. There is no upper cap on quantity (limit: 1,000,000).
- **Track:** follow a request with a private code. The invitation history shows who was asked, who declined and who accepted.
- **Find help:** weather, emergency guidance and nearby services, with an offline Patna road map.
- **Response desk:** a coordinator, protected by a key, invites one team at a time and decides on offers.

## Where AWS fits

Python serves the UI and stores changes in SQLite. Three **AWS Lambda** handlers (Python 3.12) are defined in `template.yaml` with **AWS SAM**:

| Function | File | Job |
| --- | --- | --- |
| **Refer** | `service/referral.py` | Selects the service for a private request |
| **Route** | `service/civic.py` | Sends a public issue to the right district desk |
| **Match** | `service/router.py` | Checks the separate stock pilot and picks the nearest team with enough stock |

The app checks every Lambda response against its own Python policy before it commits anything.

**What was run on AWS:**

- All three functions run locally with the AWS SAM CLI and Docker (`sam local invoke`).
- The **Match** function was also deployed by hand and tested in the AWS Lambda console (Mumbai, `ap-south-1`, Python 3.12, handler `router.handler`) with `event.json`. It returned `{"partner": 2, "km": 2.05}`.
- Refer and Route were not deployed to AWS. Nothing else runs in the cloud. No AWS keys are stored in this repository.

```sh
sam local invoke Match -e event.json
```

Expected output: `{"partner":2,"km":2.05}`. With SAM and Docker installed, run `python sam_demo.py` for a checked local launch. The first run may download an image. On the prepared Windows laptop, `.\demo.cmd community` uses Docker in Ubuntu-20.04 under WSL and opens port 8774. Inspect scripts before running them.

To reproduce Match inside the app, submit the three-blanket Patna Junction sample and open **Optional local stock simulation** in Response desk. Choose **Match & reserve**. The result should show River Hub and 2.05 km. An oversized request stays in Review.

## Run the app

Extract or clone the whole folder and open a terminal there. Use Python 3.11 or newer. The core app needs only the standard library.

```sh
python -B app.py --fresh --port 8795
```

Open <http://127.0.0.1:8795/>. Leave the terminal open. This command creates a temporary database, and closing the server ends the session. Use the server address, not an HTML file.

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
- Ask Sahaara uses local examples and rules, with no remote chatbot.

## Checks

```sh
python -B -m unittest -q
python benchmark.py
python routing_eval.py
```

Browser scripts need Playwright and installed Chrome: `python release_check.py` (phone layouts), `python ui_check.py` (main journeys) and `python media_check.py --vision` (with local models).

See [TECHNICAL.md](TECHNICAL.md) for architecture, model setup, credits and limitations, and `LICENSE` for rights and credits.

## AI tools used

Built solo by Pratyaksha Prasad. The code was written with **Codex** (OpenAI) under my direction. **Claude** (Anthropic) was used for reviewing builds, testing and hackathon guidance. I chose the idea, the privacy rules and the demo, and I ran and approved all changes. All data in the app is fictional.


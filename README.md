# Sahaara · Winter assistance in Patna

A local Winter Hacks prototype for bystanders and coordinators. All reports, hubs, offers, stock and actions are fictional. No dispatch, public service integration, real partnerships, food handling or cloud deployment. Use sample data only.

For immediate danger in Bihar call **112** directly ([Bihar Police](https://police.bihar.gov.in/public-grievance)). For a child in distress use **1098** ([Patna district](https://patna.nic.in/helpline/)). Checked December 18, 2026. No sign-in needed. Never test these numbers for a demo.

## Start with an observation

Run `.\demo.cmd preview` for a second temporary SAM rehearsal at port 8768 while another demo is open. The two sessions have different desk keys and isolated data. The usual demo.cmd starts on 8766. Existing sessions must be restarted or left open alongside the preview to see these changes.

1. In Report → Private assistance choose **Group in need** → **Read sample message**. Try deleting the place from the sentence, then read again. Search for Boring Road or tap the Patna map. Confirm the highlighted broad area. A map tap snaps to a reference area or zone.
2. Choose Warm clothing. Leave group size as Unsure and enable private follow-up. Confirm and save your tracking code privately. A count of people never turns into a quantity of goods. Only known blanket, bed and meal requests use the stock matcher.
3. In Response desk load cases with the new terminal key. Choose **Refer for assessment**. The Refer Lambda handler receives only the service and area. It selects a simulated specialist desk by category. No stock is deducted. Hold or dismiss questionable cases.
4. Choose **Ask about group size**. In Track enter the code and reply with a range. Return to Response desk, check the reply, simulate acknowledgement and mark resolved. Return to Track and try **Still needed**. The case returns to the assigned inbox without another reservation. Check again after a second resolution. The code acts as a bearer secret. Only preset replies are supported. No phone number, free-form chat, notification or outbound call.
5. For voice, choose the spoken language and record a fictional example under 20 seconds. Listen back. Transcribe, correct missing or invented words, and read the transcript. Automatic mode can miss mixed-language speech. Person-related concerns stay private. Sanitation issues belong under Public hazard.

Run `python referral_check.py` with Playwright and Chrome to rehearse the new case. It uses a test server and simulated interactions. As with the other UI checks, set SAHAARA_SAM first for local Docker execution.

## Windows app

Double-click **Sahaara.cmd** for the everyday local app. It opens Chrome or Edge in an app window on port 8767, starts in Python mode and saves fictional cases to local.sqlite. **demo.cmd** opens an isolated AWS rehearsal on port 8766. Keep the terminal open. Close the window and press Ctrl+C in its own terminal when finished. Browser fallback is available via the printed URL. These launchers use the current Windows installation of Python and the browser. This is a local web app, without a native installer or phone build.

### Map, pickup and verification

- In Report or Donate expand **Choose on the Patna map**. Tap a place or choose **Use my location once**. Location is optional. The browser or OS may use a location provider. For a recording use the fictional map tap. The browser chooses the nearby named area or a coarse grid zone and sends only the area after confirmation. A fix outside the map, or with reported uncertainty over 1.5 km requires manual selection. Approximate distances are between reference points. Never use this map for navigation or actual collection.
- The selection map is an offline extract. The separate public service diagram shows only directory entries and moderated hazards. No private welfare or donor pins. In Donate, select hub drop-off or a pickup area. The latter is visible to the desk and tracking code holder. No pickup is scheduled. Accepting the offer simulates receipt. There is no food handling.
- A second report for the same area and category in 30 minutes triggers a warning for the coordinator. Similarity cannot establish fraud. **Hold for verification** pauses matching and publication. **Return to review** allows a separate decision. **Dismiss** closes an unconfirmed case. There are no real verification calls or automated accusations.
- Run `python map_check.py` with the media environment, Playwright and Chrome. It uses a synthetic street image, a map click and simulated location permissions. Use the SAM setting below to test Route in Docker.

## Quick rehearsal on the prepared Windows laptop

Run `.\demo.cmd` from the project folder in PowerShell. It starts Docker in Ubuntu-20.04 as root and uses WSL SAM with temporary data on http://127.0.0.1:8766. Keep this terminal open and its desk key off camera. Ctrl+C ends this rehearsal. Other ports and the saved database stay separate. Review the WSL requirements below before using this shortcut elsewhere.

## Windows walkthrough

Open this folder in VS Code and select Terminal → New Terminal. Use PowerShell. The main app uses only standard-library Python. Tested with 3.14.6 on Windows, Lambda runtime target 3.12.

```powershell
Remove-Item Env:SAHAARA_SAM -ErrorAction SilentlyContinue
python -m unittest -v
python benchmark.py
python app.py
```

Open http://127.0.0.1:8765 and keep the terminal running. Keep the key in that terminal private. To stop, press Ctrl+C. To reset, stop first and run `Rename-Item local.sqlite "backup-$(Get-Date -Format yyyyMMdd-HHmmss).sqlite"` if the file exists. Restart to get fresh data and a new key.

1. On **Report**, choose a Hinglish, Hindi or English sample. The globe switches interface language and resets the current view. The sample buttons only change the example. Editing the text clears the previous fields. Start with Hinglish. Predict which hub can cover three blankets before looking at **Find help**. Return to Report, click **Read sample message**, check all three fields and confirm. Track should show Review. Copy the code privately before leaving Track. The app clears it on navigation.
2. In **Response desk**, enter your current terminal key and load cases. Match & reserve. Sunrise has only one. River Hub has twelve and should have nine left. Select River Hub in the inbox, simulate desk acknowledgement, mark resolved, then revisit Track and enter the saved code. Leaving Response desk clears the desk key. Use **Clear & lock** before handing the device to someone else.
3. Make one small edit in the message box. Replace 3 with 13. Predict whether stock will split across hubs. Read, confirm and try to reserve. No single hub can cover it, so Review remains. A possible repeat is a prompt to check, never proof of misuse.
4. Try “दानापुर में एक बिस्तर” and then “Danapur no 2 meals”. Check that the latter requires manual entry. No draft submits automatically.
5. Choose Public hazard and send dense fog for review. Verify the empty public board, then verify and publish from the desk. Check the schematic map. Alerts expire on refresh two hours after reporting.
6. Offer two blankets to Sunrise. Its stock stays at one until a coordinator accepts. Now three are available. Try a fictional surplus meal offer and decline it. No contact, pickup or food distribution occurs.

## AWS SAM on this Windows machine

The Windows app can invoke Linux SAM in the existing Ubuntu-20.04 WSL2 distribution, beside Docker Engine. This avoids exposing Docker over TCP. The WSL command runs with root privileges for Docker access. Use only this reviewed checkout and trusted local templates. For another system install [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html) and Docker in the same environment. First invocation downloads a runtime image. No AWS credentials required for this handler.

Use an available port. From this folder in PowerShell run

```powershell
wsl -d Ubuntu-20.04 -u root -- service docker start
wsl -d Ubuntu-20.04 -u root -- docker version
wsl -d Ubuntu-20.04 -u root -- sam --version
wsl -d Ubuntu-20.04 -u root -- env SAM_CLI_TELEMETRY=0 AWS_EC2_METADATA_DISABLED=true sam local invoke Match -e event.json
$env:SAHAARA_SAM='wsl'
python app.py
```

Expect partner 2. Repeat steps 1–2 on fresh data. Configuration alone does not prove execution. Check the successful reservation message and terminal Match result. For native SAM with a working native Docker connection use `$env:SAHAARA_SAM='1'` instead. If a timeout, Docker error or mismatch occurs, the server rolls back. Check the sample invocation, reload the desk and retry. To return to Python stop the app and use the first walkthrough command before restarting.

For a clean rehearsal, use `python app.py --fresh` in place of `python app.py`. It uses a temporary database until exit and leaves any existing local.sqlite untouched. Starting the app prints inventory. Keep that terminal off camera. Use `http://localhost:8765` or `http://127.0.0.1:8765`.

The WSL bridge accepts `SAHAARA_WSL_DISTRO` and `SAHAARA_WSL_USER`. Defaults are Ubuntu-20.04 and root for this machine. Prefer a named Linux user with existing Docker access when available. Adjust the manual WSL commands above to match.

### Repeatable SAM rehearsal

With Docker running and the same SAHAARA_SAM setting, run `python sam_check.py`. It uses a temporary database and port. It exercises HTTP acceptance, civic routing, tracking and a shortage through SAM without changing your demo inventory. HTTP 400 is expected only for the shortage in this rehearsal. Wait for the final OK.

### Browser checks

The browser check uses a separate temporary loopback port. Your running demo can stay open. Install Python Playwright in a test environment with Google Chrome. For a fresh checkout use `python -m pip install playwright==1.66.0`. Run `python ui_check.py` with the desired engine set above. The test uses fresh temporary SQLite files at 1366×768 and 390×844 with touch emulation. It never needs your desk key. The phone test is emulation only.

## Architecture and limits

Browser → loopback Python HTTP server → SQLite. The server sends only area, category, count and fictional inventory fields to Match. The function has no database access. It filters for a full single-hub match, then ranks by approximate area-centre distance, more stock and lower ID. Linear scan, linear worst-case candidate storage. No road routing. SAM mode checks the returned decision against local Python before applying it.

SQLite BEGIN IMMEDIATE serializes state changes. The first valid reservation changes stock and status together. A second sees Reserved and cannot deduct again. SAM runs outside the transaction. Before committing, the server checks that the case is still in Review and the same hub still wins with current inventory. If availability changes the decision, reload and retry. Offers have a separate table and only Review can become Accepted or Declined. Private cases cannot enter Published. The public view exposes directory stock and reviewed hazard kind and area only. Stock changes can still reveal aggregate activity.

Tracking codes are bearer secrets. Local users can read the database. The key is temporary, not production authentication. No encryption at rest, rate limits or automatic deletion. Close the browser after a shared demo. Do not host this server publicly. Keep personal data, exact locations and images of people out.

### Decisions and public data

The browser uses application.html, reporting.js, finder.js and theme.css. The prior assets are retained for earlier running sessions. Start the server to load them. The older index.html is retained for earlier sessions. The four-area SVG map shows fictional services and reviewed public hazards only. It is schematic. A bystander can select Welfare check for a simulated outreach visit, or request a bed. A coordinator can filter the assigned inbox, acknowledge and resolve. The same coordinator simulates both sides. No NGO account or message delivery exists.

AWS SAM CLI runs three small Python Lambda handlers in Docker. Match answers “Which desk can cover the request?” Route answers “Which civic desk handles this reviewed category?” Try the same WSL invocation above with `Route -e civic.json`. Refer selects an assessment desk by category. These functions can be tested separately with fixed events and the same runtime definition as the UI. Python alone works for quick tests. In SAM mode the app requires a matching result from SAM before applying a decision. The local server holds the desk key, database and decision receipts. Neither handler receives recordings, transcripts, images or tracking codes. No AWS cloud resources are created.

Run `python routing_eval.py` for 1,500 synthetic blanket requests across four areas, quantities 1–15 and 25 pairs of stock levels. The nearest desk had capacity in 460. Searching eligible desks found 724 feasible matches, including 264 alternatives. In 776 neither could cover the request. This compares two policies on constructed inputs only.

### Optional inputs

On a new Windows installation use Python 3.12 for the separate media environment. Skip this setup on the prepared laptop. Network access is needed for packages and the one-time model download. The downloader checks pinned revisions and file hashes. Rerun after an interrupted download.

```powershell
py -3.12 -m venv ..\Sahaara-ML\env
..\Sahaara-ML\env\Scripts\python.exe -m pip install -r requirements-media.txt
py -3.12 fetch_models.py
```

Keep the environment and weights outside Git. SAHAARA_MODELS can override the sibling Sahaara-ML directory for both scripts. Text and manual selection work without models.

- **Voice note** accepts your own fictional description or audio file up to 20 seconds. Choose English, Hindi or automatic detection. Whisper runs locally. Correct misheard words, read the draft and review it. Mixed-language performance is unmeasured.
- **Photo / video** switches to public hazards. Try a generated street scene → Suggest issue locally → check Street waste → choose Danapur → Send for review. Confirm the board remains empty. In Response desk verify and publish, then inspect Find help. Use only synthetic people-free scenes. No accident footage, faces or plates. CLIP compares a still or three silent frames with short labels. User-selected previews stay hidden until a people-free confirmation. The confirmation is a self-check, with no automatic anonymization. If a person is involved, switch to private text or voice. A weak or divided result can leave the issue blank. This cannot reliably detect sensitive content, diagnose emergencies or identify who needs help.
- Chrome decodes the file (20 MB limit) and sends resized pixels or mono audio to the local Python worker. Media and draft text are not written to SQLite. Manual choices control submission. Playwright checks use `python media_check.py --vision` and optionally `--audio path-to-synthetic.wav`. For the correction example synthesize “Please send three blankets to Patna Junction.” in English.
- The clock uses India time. Weather starts as a clearly labelled fictional example. Choosing live weather sends only a fixed Patna city point to [Open-Meteo](https://open-meteo.com/) over the network. The provider can see the network IP. Successful results are cached for 15 minutes. Fallback stays labelled. Weather adds context only. [Weather data attribution and terms](https://open-meteo.com/en/terms).

## Draft benchmark

Run `python benchmark.py`. The same 26 hand-written examples at Git revision 2a87174 and now measure exact area, service and quantity together, plus appropriate deferral.

| Synthetic check | Original | Revised |
| --- | ---: | ---: |
| Clear drafts exactly right | 4/10 | 10/10 |
| Ambiguous or invalid inputs deferred | 6/16 | 16/16 |

These are development fixtures used to refine the rules. They cannot establish real-world accuracy. The parser accepts a limited vocabulary and may reject ordinary phrasing or misunderstand intent. Review is always required. No external model receives a draft. A future LLM trial needs verified access, pricing, a spending limit and privacy review before any call.

See [progress](PROGRESS.md) and [submission, credits and recording plan](SUBMISSION.md).

## Map data

roads.json contains a simplified selection of road, rail and water geometry from nine zoom-12 tiles (x 3015–3017, y 1745–1747, snapshot 20261214_190122_pt). [OpenFreeMap](https://openfreemap.org/) · [© OpenMapTiles](https://openmaptiles.org/) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright). This adapted data is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Retain the attribution and data licence on redistribution. The app draws the bundled geometry locally. Some map details are omitted and tile boundaries may be visible.

The search index and approximate reference areas also use zoom-14 OpenFreeMap place and road labels from the same regional snapshot under the data licence above. Search is local and incomplete. Long and repeated street names may resolve to an approximate midpoint. The grid labels are demo identifiers, not official municipal wards. Matching distances use these coarse reference points. The routing comparison deliberately retains its original four-area fixture for comparability.

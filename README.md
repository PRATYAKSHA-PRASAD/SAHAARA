# Sahaara · Winter assistance in Patna

A local Winter Hacks prototype for bystanders and coordinators. All reports, hubs, offers, stock and actions are fictional. No dispatch, public service integration, real partnerships, food handling or cloud deployment. Use sample data only.

For immediate danger in Bihar call **112** directly ([Bihar Police](https://police.bihar.gov.in/public-grievance)). For a child in distress use **1098** ([Patna district](https://patna.nic.in/helpline/)). Checked December 18, 2026. No sign-in needed. Never test these numbers for a demo.

## Windows walkthrough

Open this folder in VS Code and select Terminal → New Terminal. Use PowerShell. The main app uses only standard-library Python. Tested with 3.14.6 on Windows, Lambda runtime target 3.12.

```powershell
Remove-Item Env:SAHAARA_SAM -ErrorAction SilentlyContinue
python -m unittest -v
python benchmark.py
python app.py
```

Open http://127.0.0.1:8765 and keep the terminal running. Keep the key in that terminal private. To stop, press Ctrl+C. To reset, stop first and run `Rename-Item local.sqlite "backup-$(Get-Date -Format yyyyMMdd-HHmmss).sqlite"` if the file exists. Restart to get fresh data and a new key.

1. On **Report**, choose a Hinglish, Hindi or English sample. These controls change the sample text only. Editing the text clears the previous fields. Start with Hinglish. Predict which hub can cover three blankets before looking at **Find help**. Return to Report, click **Read sample message**, check all three fields and confirm. Track should show Review. Copy the code privately before leaving Track. The app clears it on navigation.
2. In **Response desk**, enter your current terminal key and load cases. Match & reserve. Sunrise has only one. River Hub has twelve and should have nine left. Mark resolved, then revisit Track and enter the saved code. Leaving Response desk clears the desk key. Use **Clear & lock** before handing the device to someone else.
3. Make one small edit in the message box. Replace 3 with 13. Predict whether stock will split across hubs. Read, confirm and try to reserve. No single hub can cover it, so Review remains. A possible repeat is a prompt to check, never proof of misuse.
4. Try “दानापुर में एक बिस्तर” and then “Danapur no 2 meals”. Check that the latter requires manual entry. No draft submits automatically.
5. Send dense fog for review. Verify the empty public board, then verify and publish from the desk. Check the schematic map. Alerts expire on refresh two hours after reporting.
6. Offer two blankets to Sunrise. Its stock stays at one until a coordinator accepts. Now three are available. Try a fictional surplus meal offer and decline it. No contact, pickup or food distribution occurs.

## AWS SAM on this Windows machine

The Windows app can invoke Linux SAM in the existing Ubuntu-20.04 WSL2 distribution, beside Docker Engine. This avoids exposing Docker over TCP. The WSL command runs with root privileges for Docker access. Use only this reviewed checkout and trusted local templates. For another system install [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html) and Docker in the same environment. First invocation downloads a runtime image. No AWS credentials required for this handler.

Stop the app first. From this folder in PowerShell run

```powershell
wsl -d Ubuntu-20.04 -u root -- service docker start
wsl -d Ubuntu-20.04 -u root -- docker version
wsl -d Ubuntu-20.04 -u root -- sam --version
wsl -d Ubuntu-20.04 -u root -- env SAM_CLI_TELEMETRY=0 AWS_EC2_METADATA_DISABLED=true sam local invoke Match -e event.json
$env:SAHAARA_SAM='wsl'
python app.py
```

Expect partner 2. Repeat steps 1–2 on fresh data. The footer describes configuration only. Check the successful reservation message and terminal Match result. For native SAM with a working native Docker connection use `$env:SAHAARA_SAM='1'` instead. If a timeout, Docker error or mismatch occurs, the server rolls back. Check the sample invocation, reload the desk and retry. To return to Python stop the app and use the first walkthrough command before restarting.

For a clean rehearsal, use `python app.py --fresh` in place of `python app.py`. It uses a temporary database until exit and leaves any existing local.sqlite untouched. Starting the app prints inventory. Keep that terminal off camera. Use `http://localhost:8765` or `http://127.0.0.1:8765`.

The WSL bridge accepts `SAHAARA_WSL_DISTRO` and `SAHAARA_WSL_USER`. Defaults are Ubuntu-20.04 and root for this machine. Prefer a named Linux user with existing Docker access when available. Adjust the manual WSL commands above to match.

### Repeatable SAM rehearsal

With Docker running and the same SAHAARA_SAM setting, run `python sam_check.py`. It uses a temporary database and port. It exercises HTTP acceptance, tracking and a shortage through SAM without changing your demo inventory. HTTP 400 is expected only for the shortage in this rehearsal. Wait for the final OK.

### Browser checks

The browser check uses a separate temporary loopback port. Your running demo can stay open. Install Python Playwright in a test environment with Google Chrome. For a fresh checkout use `python -m pip install playwright==1.66.0`. Run `python ui_check.py` with the desired engine set above. The test uses fresh temporary SQLite files at 1366×768 and 390×844 with touch emulation. It never needs your desk key. The phone test is emulation only.

## Architecture and limits

Browser → loopback Python HTTP server → SQLite. The server sends only area, category, count and fictional inventory fields to Match. The function has no database access. It filters for a full single-hub match, then ranks by approximate area-centre distance, more stock and lower ID. Linear scan, linear worst-case candidate storage. No road routing. SAM mode checks the returned decision against local Python before applying it.

SQLite BEGIN IMMEDIATE serializes state changes. The first valid reservation changes stock and status together. A second sees Reserved and cannot deduct again. SAM runs outside the transaction. Before committing, the server checks that the case is still in Review and the same hub still wins with current inventory. If availability changes the decision, reload and retry. Offers have a separate table and only Review can become Accepted or Declined. Private cases cannot enter Published. The public view exposes directory stock and reviewed hazard kind and area only. Stock changes can still reveal aggregate activity.

Tracking codes are bearer secrets. Local users can read the database. The key is temporary, not production authentication. No encryption at rest, rate limits or automatic deletion. Close the browser after a shared demo. Do not host this server publicly. Never enter personal data, exact locations or photographs.

## Draft benchmark

Run `python benchmark.py`. The same 26 hand-written examples at Git revision 2a87174 and now measure exact area, service and quantity together, plus appropriate deferral.

| Synthetic check | Original | Revised |
| --- | ---: | ---: |
| Clear drafts exactly right | 4/10 | 10/10 |
| Ambiguous or invalid inputs deferred | 6/16 | 16/16 |

These are development fixtures used to refine the rules. They cannot establish real-world accuracy. The parser accepts a limited vocabulary and may reject ordinary phrasing or misunderstand intent. Review is always required. No external model receives a draft. A future LLM trial needs verified access, pricing, a spending limit and privacy review before any call.

See [progress](PROGRESS.md) and [submission, credits and recording plan](SUBMISSION.md).

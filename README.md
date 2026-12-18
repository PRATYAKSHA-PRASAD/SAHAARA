# Sahaara · Winter assistance in Patna
Local learning prototype for Winter Hacks. Use only fictional examples. It sends no requests to outside organisations. All partner names, stocks and availability are simulated. No deployment, authentication for real users or emergency service connection.

## Windows quick start
Extract the ZIP first. Open the folder containing app.py in VS Code. Open Terminal > New Terminal (PowerShell). Python 3.12 recommended, standard library only.

    py -m unittest -v
    py app.py

If py is unavailable try python. Visit http://127.0.0.1:8765 in your browser. Copy the desk key from the terminal into Response desk. Keep it out of public recordings. Ctrl+C stops the server. To start a fresh simulation stop the app and rename local.sqlite to a backup name. The desk key changes on restart.

## First experiment
1. Read the sample message. Confirm Patna Junction, Blankets and 3. Save your tracking code privately.
2. Go to Find help. Which hub can cover all three units? Predict what happens if you request 13.
3. In Response desk load cases, match and reserve. River Hub should have 9 left because the closer location has only one. Check Track. Resolve the case and check Track again.
4. Send another similar report. The review flag means investigate, not fraud. No automatic punishment.
5. Report dense fog. Check that it is hidden until reviewed, then verify and publish. Private requests cannot take this path. Alerts expire from the board after two hours from reporting on refresh.

## Architecture
index.html uses browser fetch to send JSON to app.py, a Python loopback HTTP service. SQLite BEGIN IMMEDIATE serializes stock reservations and case transitions. Tracking codes are bearer secrets. A temporary desk key protects reviewer actions on this single local machine. Local users can read the database. Never deploy this demo server publicly. Only coarse area, category, quantity and case metadata are saved. The draft message itself is discarded. The duplicate flag compares area and category in a 30-minute window. It can flag unrelated cases. No photos or exact GPS positions.

service/router.py rejects partners with inadequate supply, selects minimum approximate area-centre distance, then prefers higher stock and lower ID. One linear scan of partners with a list of eligible candidates. No splitting or road routing. Shortages stay under review. The sample text parser uses keywords and a single quantity. It can misinterpret negation. Always confirm fields. No trained model or generative AI is active.

## AWS demonstration (unverified)
The template sends only service/router.py to the SAM runtime. With Docker running and AWS SAM CLI installed, stop the local app, then from this directory run:

    sam --version
    docker info
    sam local invoke Match -e event.json
    $env:SAHAARA_SAM="1"
    py app.py

The invocation should return partner 2. First run may download a runtime image. Confirm the footer and actually reserve a case. Compare with the local result. If unavailable, stop the server and run Remove-Item Env:SAHAARA_SAM to return to Python. Never claim AWS ran until verified. SAM local is local execution, not cloud deployment.

## Submission notes
Review and adapt the implementation. Disclose ChatGPT and Codex assistance in the write-up. Built using the Python standard library, vanilla HTML/CSS/JavaScript and an original inline SVG. Official rules https://www.wemakedevs.org/aws/winter/rules
Keep secrets and local data out of Git. Create a fresh repository in this extracted directory and commit your reviewed work with accurate timestamps. Check in separately. Prepare a short write-up and public repository. Show the AWS integration and actual working flows in a public or unlisted YouTube video under three minutes. Aim to submit by 9 PM IST December 20.

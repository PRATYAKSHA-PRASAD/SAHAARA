# Local experiment · IAM-protected Lambda URLs

Pre-cloud main is 180d651. This branch has no deployed resources. Website sign-in is separate from SDK access. The app and SQLite remain on localhost. Lambda URLs would host only the decisions, never the website.

## Unchanged by default

Leave SAHAARA_CLOUD unset. Use Python or SAHAARA_SAM as before. A direct SAM invocation still accepts event.json. The new adapter also understands version 2.0 Function URL events.

## Offline checks

Run `python -m unittest -v test_cloud`. Install requirements-cloud.txt into an isolated environment to include the SDK signing test. The test substitutes temporary fictional credentials and an in-memory HTTP transport. Run `sam validate --region ap-south-1` and `sam local invoke Match -e event.json` with Docker. Local testing does not confirm IAM grants or cloud availability.

## Future setup, only after approval

Review plan eligibility and potential charges before deployment. Inspect the CloudFormation change set, artifact storage, execution roles and log retention. Do not use public authorization. No deployment is part of the local test. Every URL is reachable over the internet but requires AWS IAM signature verification. The local caller will need short-lived credentials and both lambda:InvokeFunctionUrl and lambda:InvokeFunction scoped to these functions, restricted to AWS_IAM and calls via Function URL respectively. Never copy access keys into code or a chat.

The app reads SAHAARA_MATCH_URL, SAHAARA_ROUTE_URL and SAHAARA_REFER_URL from the server environment. Each must be a separate HTTPS Mumbai Lambda URL from the reviewed stack outputs. The SDK dependency is optional until cloud mode is selected. To opt in after authorization set SAHAARA_CLOUD to fictional-only, leave SAHAARA_SAM unset and run a fresh fictional rehearsal. Never use real reports. Do not record account IDs, credentials, tokens or endpoint addresses.

Only predefined area labels, categories, optional need lists or synthetic Match quantities and stock rows pass the client allowlist. No free text, report codes, contacts, media or pins. IAM signs the body. Redirects, malformed hosts, mismatches and service failures stop the action without claiming a successful decision. Check the UI receipt before using any cloud claim in a video. If the test fails, restart with cloud mode unset. Changing branches or unsetting a variable cannot remove deployed resources. Any later teardown must be approved separately and include reviewing remaining artifacts and logs.

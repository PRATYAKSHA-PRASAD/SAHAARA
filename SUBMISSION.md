# Sahaara | Winter Hacks 2026

## Short write-up

On a cold evening in Patna, a bystander sees someone who may need help. How can they ask for a blanket or a welfare check without turning that person into a public post? I’m Pratyaksha, a second-year AI & DS student at IIT Patna. I chose this problem and tested the simulated coordinator workflow as a solo builder.

Sahaara is a local Windows web app. A bystander can review a Hindi, English or Hinglish draft, choose a broad service area and track a private request. Indian town search supports regional reporting. A coordinator can ask private follow-up questions, pause questionable reports, route eligible cases and simulate acknowledgement and follow-up. Separately, a people-free street scene can suggest a public hazard. A person checks the suggestion and a coordinator reviews publication. Direct emergency guidance is accessible before sign-in.

AWS SAM CLI runs three Python Lambda handlers locally in Docker. Match filters for enough stock before comparing distance. Route maps a reviewed civic category to a simulated department. Refer sends an observation without a quantity to a simulated specialist desk. These decisions can be tested independently with small, repeatable events. The local server checks the decision before committing to SQLite. There is no cloud deployment, dispatch, verified NGO integration or measured community impact.

## Recording plan · 160 seconds

Start demo.cmd community with fresh inventory. Select Show all steps to use the sample-based recording flow. Keep keys, tracking codes, usernames and paths off camera. Never film a person in distress or call a helpline. Use visible cuts for waits. Keep the map credits visible.

| Time | Screen and narration |
| --- | --- |
| 0:00–0:15 | Show the app and emergency strip. “On a winter evening in Patna, I see someone who may need help. How do I ask for it without posting their photo? This is Sahaara, a local simulation.” |
| 0:15–0:35 | Switch language, read the Hinglish sample. “The message suggests Patna Junction, three blankets. I check all three fields. If the count is unknown, I can request an assessment and add other needs.” Confirm privately. |
| 0:35–0:50 | Find help. “Sunrise has one blanket. River Hub has twelve. Which should get this request? Notice there is no pin for the person.” |
| 0:50–1:12 | Show template.yaml, event.json, then the README Match invocation with Docker logs and partner 2. “AWS SAM CLI lets me run and test three Lambda functions locally. Match checks capacity first, then distance. It gets structured fields and inventory.” |
| 1:12–1:36 | In the unlocked Response desk, hold, return to review, match and reserve. “A repeated report might be a second person, so I can pause it for a check. Here is the verified SAM decision. River Hub has nine left. SQLite prevents double reservation.” |
| 1:36–1:52 | Select River Hub, acknowledge and resolve. Show cropped Track. “I can simulate the assigned desk’s response and follow up. If no desk has enough, the case stays open.” |
| 1:52–2:20 | Photo / video → generated street scene → suggest → tap Danapur → send for review → verify and publish. “A separate public channel uses local CLIP to suggest street waste. The image stays on the laptop. After review, the Route function routes the issue to a fictional sanitation desk. Only the issue and area appear publicly.” |
| 2:20–2:32 | Show a pre-recorded Group in need referral and Track question. “One group can need food, clothing and shelter. Refer coordinates a joint assessment. If the reporter goes quiet, the team still has to check.” |
| 2:32–2:40 | Show credits. “Real use would need verified partners, stronger access controls and field testing. No real alerts were sent.” |

## Credits

I used ChatGPT for planning and starter-code assistance, Codex for implementation, UI, tooling, testing and documentation, and Google Antigravity for a read-only review. The generated street example uses OpenAI image generation. The interface uses HTML, CSS, JavaScript and custom SVG. Python and SQLite run locally. AWS SAM CLI and Docker run the handlers. Playwright and Chrome exercise the UI.

Experimental voice typing uses faster-whisper. The guides use Microsoft Zira and Kokoro hf_alpha with eSpeak NG. The India edition uses Leaflet, OpenStreetMap and [GeoNames](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for GeoNames data. Visual suggestions use [quantized CLIP](https://huggingface.co/Xenova/clip-vit-base-patch32) with ONNX Runtime. These are pretrained models. Model weights are separate. Optional city conditions come from [Open-Meteo](https://open-meteo.com/). Offline map data from [OpenFreeMap](https://openfreemap.org/), [© OpenMapTiles](https://openmaptiles.org/) and [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).

## Release checklist

- [x] Winter Hacks check-in confirmed by Pratyaksha.
- [ ] Confirm age 18+, Indian university eligibility, WeMakeDevs registration and AWS Builder Center enrollment verification. Verification can follow submission. One team and entry per person.
- [ ] Confirm original work began within the event window, Dec 17 at 8 AM IST through end of Dec 20. Preserve authentic history and review every contribution, including the starter, for authorship and permitted use. Correct the AI disclosure if needed. Choose a repository licence deliberately.
- [ ] Rerun tests and both SAM demonstrations. Include only observed results in the write-up and video. Review public Git history, files and metadata for personal data, local database, secrets and task brief. Never upload the extracted folder wholesale.
- [ ] With permission, publish the reviewed repository and upload the under-three-minute video to YouTube as public or unlisted. Test both URLs signed out. Enter those links and short write-up on the Winter Hacks form by **9 PM IST December 20, 2026**. Official close is midnight IST at the end of Sunday. Confirm receipt.
- [ ] At submission record the exact commit with `git rev-parse HEAD`, tag that SHA using `git tag winter-hacks-2026-submitted <SHA>` and keep an immutable local archive, video, write-up and receipt. Do not rewrite history or move the tag.

[Official overview](https://www.wemakedevs.org/aws/winter) · [Rules](https://www.wemakedevs.org/aws/winter/rules) checked Dec 18, 2026.

The five campaign photographs are AI-generated illustrations of fictional volunteer activities created with OpenAI image generation. No photographs of beneficiaries or evidence of partnerships are presented.

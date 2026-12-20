# Sahaara walkthrough

[Open the web demo](https://sahara-ai-help.netlify.app/) · [User guide](docs/Sahaara-User-Guide.pdf)

The opening shows the hosted PWA at desktop and mobile sizes. The workflow uses the laptop edition with fictional data, synthetic audio and a sample street image. The cursor is animated over browser captures. The formatted AWS CLI result comes from a separate invocation of the deployed Match function using event.json. The web app does not call this Lambda. No real dispatch takes place.

00:00  It’s cold. Someone is sleeping outside the station. Who do you call?

00:05  I’m Pratyaksha from IIT Patna. I built Sahaara for that moment.

00:10  It’s an installable web app. Emergency numbers are visible without signing in.

00:15  Is this a private need or a public hazard?

00:19  On the laptop, I can start with a voice note.

00:23  Whisper transcribes this sample locally. I can correct any mistakes before submitting.

00:28  I can also type in Hindi, English or Hinglish.

00:32  This message asks for three blankets near Patna Junction. Watch what Sahaara extracts.

00:37  It picks up the quantity and the type of help.

00:41  I check the area on the map and leave precise sharing off.

00:46  I review the draft and confirm.

00:49  My tracking code lets me follow up without publishing anyone’s location.

00:54  The response desk invites one fictional team at a time.

00:58  Let’s say the first team can’t help.

01:02  The next team gets the invitation. If everyone declines, the request stays open.

01:07  The desk can also spot possible duplicates before dispatch.

01:11  Here’s a separate matching test. What if the closest team has just one blanket?

01:16  AWS SAM defines three functions for supply matching, hazard routing and team referrals.

01:22  For three blankets, only the second partner has enough stock in our test.

01:27  I invoked Match on AWS Lambda in Mumbai with that exact fictional event.

01:33  AWS returned partner two, just over two kilometres away.

01:38  Now I’ll run the same decision locally.

01:42  River Hub, 2.05 kilometres. The app and the separate Lambda test agree.

01:47  The reporter can see that update privately.

01:51  A fallen tree is different. The guide directs me to public hazards.

01:56  For a people-free photo, I can ask the local vision model for a suggestion.

02:01  It suggests street waste. A person still checks the category.

02:05  Here’s another example, an open manhole near Gandhi Maidan.

02:09  It starts in review.

02:12  A coordinator verifies the hazard before publishing.

02:16  Now it’s on the public map. The blanket request never appears here.

02:21  Donors can help too. Here’s an offer of 150 blankets.

02:25  I choose a handoff area and generate a bag tag.

02:29  The tag identifies the donation without displaying my phone number.

02:33  Large offers need a separate quantity check.

02:37  Then the team can accept.

02:40  This demo simulates every response. The goal is to make stopping to help easier.

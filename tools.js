function checkedNeeds(){return Array.from(document.querySelectorAll('#more input:checked'),b=>b.value)}
function needChoices(){
 return `<fieldset class="needset" id="more"><legend>${t('What would help? Select all that apply.','क्या मदद चाहिए? सभी ज़रूरतें चुनें।')}</legend>
 ${Object.entries(data.groups).map(([group,[,items]])=>`<h4>${label(group)}</h4><div class="needs">${items.map(n=>`<label class="tick"><input type="checkbox" value="${esc(n)}">${label(n)}</label>`).join('')}</div>`).join('')}<label class="write"><b>${t('Need something else?','कुछ और चाहिए?')}</b>
 <textarea id="writeNeed" maxlength="180" rows="2" placeholder="${t('Write a need here, even if you didn’t tick anything.','कोई विकल्प न चुना हो तो भी ज़रूरत लिखें।')}"></textarea>
 <span class="note">${t('Private to the response desk. Leave out names, addresses and phone numbers.','केवल निजी समीक्षा के लिए। नाम, पता या फ़ोन न लिखें।')}</span></label></fieldset>`
}
function moreNeeds(){
 const selected=checkedNeeds();
 if(selected.length>1||!data.areas.includes($('area').value)){
  $('qty').value='';$('units').hidden=true
 }
 if(selected.length&&!$('qty').value)$('destination').textContent=t('Ask a nearby team to assess these needs. No stock count required.','पास की टीम ज़रूरतें जाँचेगी। मात्रा बताना ज़रूरी नहीं है।')
}
function privateFields(){
 return `<label>${t('Private description · optional','निजी विवरण · वैकल्पिक')}<textarea id="description" rows="3" maxlength="480" placeholder="${t('Describe what you saw. No names, phone numbers or addresses.','स्थिति बताएँ। नाम, फोन, पता न दें।')}"></textarea></label>`
}
function extraSummary(c){
 if(!c.needs)return '';
 return `<div class="tags">${c.needs.slice(1).map(n=>pill(label(n))).join('')}</div>${c.locality?`<p>${esc(c.locality)}</p>`:''}${c.description?`<p class="note">${esc(c.description)}</p>`:''}
 ${c.needs.length>1?`<p>${t('Teams for review','समीक्षा दल')} · ${[...new Set(c.needs.map(n=>Object.values(data.groups).find(([,a])=>a.includes(n))?.[0]))].map(label).join(' · ')}</p>`:''}`
}
function attachChat(root,c,staff){
 if(!c.needs)return;
 const area=document.createElement('div');root.append(area);
 const active=['Referred','Reserved','Acknowledged'].includes(c.status);
 if(c.shared&&(!staff||active)){
  const b=document.createElement('button');b.className='outline';
  b.textContent=staff?t('View consented pin','अनुमति वाला बिंदु देखें'):t('Stop sharing pin','स्थान साझा करना बंद करें');
  area.append(b);
  b.onclick=()=>task(b,async()=>{
   const r=await api(staff?'pin':'revoke',{id:c.id});
   if(!area.isConnected)return;
   b.remove();
   if(!staff){area.prepend(document.createTextNode(t('Pin removed','स्थान हटाया')));return}
   const view=document.createElement('div');view.className='geo';area.append(view);
   const m=baseMap(view,r.pin,16);dot(m,r.pin);
   const coords=document.createElement('p');coords.textContent=t('Private demo pin · ','निजी बिंदु · ')+r.pin.map(v=>v.toFixed(5)).join(', ');
   area.append(coords);
   const hide=()=>{m.remove();view.remove();coords.remove();clearInterval(timer)};
   const timer=setInterval(async()=>{
    if(!area.isConnected)return hide();
    try{await api('pin',{id:c.id})}catch{hide()}
   },3500);
   setTimeout(()=>{if(coords.isConnected)hide()},Math.min(30000,r.seconds*1000))
  })
 }
 if(!c.consent)return;
 const talk=document.createElement('section');talk.className='chat';area.append(talk);
 talk.innerHTML=`<h3>${t('Private messages','निजी संदेश')}</h3><div class="lines" aria-live="polite"></div>
 <p class="needed" role="status"></p>
 ${active?`<label>${staff?t('Ask the reporter','रिपोर्टर से पूछें'):t('Optional reply','वैकल्पिक उत्तर')}<textarea maxlength="360" rows="2" placeholder="${t('No contact details, addresses or photos','संपर्क, पता या फोटो न दें')}"></textarea></label><button class="send">${staff?t('Send question','सवाल भेजें'):t('Send reply','जवाब भेजें')}</button>`:t('Messages open after assignment.','आवंटन के बाद संदेश भेजें।')}`;
 const lines=talk.querySelector('.lines'),warning=talk.querySelector('.needed');
 let last=-1;
 async function read(){
  const messages=await api('thread',{id:c.id});
  if(!talk.isConnected||messages.length<=last)return;
  last=messages.length;
  if(!staff&&!active&&messages.length&&c.status==='Review'&&$('code')?.value.trim()===c.id){
    const latest=await api('track',{id:c.id});
    if(latest.status!=='Review'&&talk.isConnected){await track();return}
  }
  lines.innerHTML=messages.map(m=>`<p><b>${label(m.role)}</b> · ${new Date(m.stamp*1000).toLocaleTimeString('en-IN',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Kolkata'})} IST<br>${esc(m.body)}</p>`).join('')||t('No messages yet.','अभी कोई संदेश नहीं।');
  const pending=messages.at(-1)?.role==='Team'||c.question;
  warning.textContent=pending?t('Reply optional. The team must verify independently if nobody replies. This stays open.','उत्तर वैकल्पिक है। उत्तर न मिले तो दल स्वयं जाँच करे। मामला खुला रहेगा।'):'';
  if(staff){
   for(const b of root.querySelectorAll('[data-case-action]')){
    if(['close','resolve','dismiss'].includes(b.dataset.caseAction))b.hidden=!!pending;
    if(b.dataset.caseAction==='verify')b.hidden=!pending
   }
  }
 }
 const refresh=()=>read().catch(()=>{warning.textContent=t('Reload to reconnect.','फिर लोड करें।')});
 refresh();
 const timer=setInterval(()=>{if(!talk.isConnected)clearInterval(timer);else if(!document.hidden)refresh()},4000);
 const send=talk.querySelector('.send');
 if(send)send.onclick=()=>task(send,async()=>{
  const field=talk.querySelector('textarea');
  await api(staff?'question':'reply',{id:c.id,text:field.value});
  field.value='';await read()
 })
}
let conditionsTimer, weatherRequest=0, fetchingCity=null;
async function loadConditions(city){
 if(fetchingCity===city)return;
 const request=++weatherRequest;
 fetchingCity=city;
 let reading;
 try{reading=await api('weather',{city})}catch{reading={unavailable:true}}
 if(request!==weatherRequest)return;
 fetchingCity=null;
 if(city!==targetCity)return;
 live={...reading,city,loaded:Date.now()};
 weather();
}
function weather(){
 const el=$('weather');if(!el)return;
 clearTimeout(conditionsTimer);
 const city=targetCity;
 const age=live?.city===city?Date.now()-live.loaded:Infinity;
 const ttl=live?.unavailable?120000:900000;
 const now=age<ttl?live:null;
 if(now?.unavailable){
  el.innerHTML='<p role="status" class="note" id="nearStatus">'+t('Weather unavailable. Check your internet connection.','मौसम उपलब्ध नहीं। इंटरनेट कनेक्शन जाँचें।')+'</p>';
  conditionsTimer=setTimeout(weather,Math.max(100,ttl-age+100));return
 }
 const summary=!now?t('Checking local conditions…','स्थानीय स्थिति जाँच रहे हैं…'):climate(now.code,now.temperature);
 const coldWave=now&&!now.unavailable&&(now.temperature<=15||[45,48].includes(now.code));
 el.innerHTML=`<div class="line"><small>${t('Travel conditions','रास्ते की स्थिति')}</small><b>${esc(city)}</b></div>
 ${coldWave?`<div class="coldWatch"><strong>${t('Cold-Wave Watch Active','शीतलहर चेतावनी सक्रिय')}</strong><span>${t('Blankets & shelter prioritised tonight.','आज रात कंबल और आश्रय को प्राथमिकता।')}</span><button type="button" class="outline" id="coldQuick">${t('Report cold-wave need','शीतलहर मदद दर्ज करें')} →</button></div>`:''}
 <p role="status" id="nearStatus">${summary}</p>
 ${now&&!now.unavailable?`<small><span class="temp">${esc(now.temperature)}°C</span> · ${esc(now.at.replace('T',' '))} IST</small>`:''}
 <p class="note"><a href="https://open-meteo.com/" target="_blank" rel="noreferrer">Open-Meteo</a> · ${t('City estimate only. No report or pin is sent.','केवल शहर का अनुमान। रिपोर्ट या बिंदु नहीं भेजे जाते।')}</p>
`;
 if($('coldQuick'))$('coldQuick').onclick=()=>{channel='private';mode='text';show(0).then(()=>{$('private')?.click();goStep(2)})};
 if(!now){loadConditions(city);return}
 conditionsTimer=setTimeout(weather,Math.max(100,ttl-age+100))
}
function tutorial(){
 const dialog=$('guide');
 dialog.innerHTML=`<div class="line"><h2>${t('How to use Sahaara','सहारा का उपयोग')}</h2><button class="outline" id="backGuide">${t('Close','बंद करें')}</button></div>
 <div class="actions" id="chapters"></div>
 <video controls playsinline preload="none" poster="/shawl.png" aria-label="Walkthrough" src="/winter-${hi?'hi':'en'}.mp4"></video>
 <p class="note">${t('English walkthrough · fictional examples','हिन्दी वीडियो · काल्पनिक उदाहरण')}</p>
 <details class="stepGroup" open><summary>${t('1–4 · Reporting & locations','1–4 · रिपोर्ट और स्थान')}</summary><ol>${[
 t('For immediate danger in India, call 112 directly. This simulation cannot send help.','भारत में तत्काल खतरे पर सीधे 112 पर कॉल करें। यह अभ्यास सहायता नहीं भेजता।'),
 t('For a person or animal choose Private assistance. Type a fictional situation or use Group in need. Never photograph a vulnerable person.','व्यक्ति या पशु के लिए निजी सहायता चुनें। स्थिति लिखें। किसी असुरक्षित व्यक्ति का फोटो न लें।'),
 t('Search your town, use the location button or tap the map. Zoom with + and −. Keep precise sharing off unless using a fictional meeting point.','शहर खोजें, स्थान चुनें या नक्शे पर दबाएँ। + और − से ज़ूम करें। सटीक स्थान के लिए सिर्फ काल्पनिक बिंदु लें।'),
 t('Tick all relevant needs and add a private description. Leave quantities blank if unsure.','सभी ज़रूरतें और विवरण भरें। संख्या पता नहीं तो खाली छोड़ें।')
 ].map(v=>`<li>${v}</li>`).join('')}</ol></details>
 <details class="stepGroup"><summary>${t('5–9 · Tracking, donations & desk review','5–9 · स्थिति, दान और डेस्क जाँच')}</summary><ol start="5">${[
 t('Opt in to messaging and save your private code. Reopen Track to see questions. You can skip replies or report Still needed.','संदेश की अनुमति दें और निजी कोड रखें। ट्रैक में सवाल देखें। उत्तर वैकल्पिक है।'),
 t('Use Public hazard for closures, construction, open manholes or fog. The desk reviews before publishing. Find help shows reviewed alerts.','सड़क बंद, निर्माण, खुले मैनहोल या कोहरे की रिपोर्ट सार्वजनिक खतरे में दें। जाँच के बाद ही यह प्रकाशित होती है।'),
 t('For a hazard, use Photo / video and choose a fictional empty street file. Confirm the suggested category yourself.','खतरे के लिए फ़ोटो या वीडियो में काल्पनिक खाली सड़क की फ़ाइल चुनें। श्रेणी खुद जाँचें।'),
 t('Response desk lets coordinators invite one demo team at a time. If all decline, the request stays open.','डेस्क एक बार में एक संस्था से पूछती है। सभी मना करें तो भी अनुरोध खुला रहता है।'),
 t('Choose Donate beside Report. Describe the items, count garments or estimate people fed and pick a handoff. Above 100, the demo team verifies the quantity before acceptance. Follow the offer in Track.','रिपोर्ट के बाद दान चुनें। सामान, मात्रा और संग्रह का विकल्प दें। भोजन के लिए लोगों की संख्या लिखें। सौ से अधिक होने पर स्वीकृति से पहले मात्रा की पुष्टि होगी। कोड से स्थिति देखें।')
 ].map(v=>`<li>${v}</li>`).join('')}</ol></details>`;
 const movie=dialog.querySelector('video');
 const chapters={"en": [0.0, 28.2, 44.33, 68.6, 83.8, 112.67, 133.0, 148.53, 187.8], "hi": [0.0, 26.53, 41.93, 67.53, 82.67, 111.2, 132.2, 146.13, 181.33]};
 const labels=hi?['शुरू करें','निजी मदद','स्थान','स्थिति','खतरा और फ़ाइल','नक्शा','डेस्क','दान','बड़े दान की जाँच']:['Start','Private help','Location','Track','Hazards & files','Map','Desk','Donate','Large donation check'];
 labels.forEach((name,i)=>{
  const btn=document.createElement('button');btn.className='outline';btn.textContent=name;
  btn.onclick=()=>{const seek=()=>{movie.currentTime=chapters[hi?'hi':'en'][i]};
   movie.onloadedmetadata=null;
   if(movie.readyState)seek();else movie.onloadedmetadata=seek;
   movie.play().catch(()=>{});movie.scrollIntoView({block:'nearest'})};
  $('chapters').append(btn)
 });
 $('backGuide').onclick=()=>dialog.close();dialog.onclose=()=>dialog.querySelector('video').pause();dialog.showModal()
}
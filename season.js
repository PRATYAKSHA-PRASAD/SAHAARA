// Original illustrations from the Gali, Patchwork and Postcard studies.
let artwork=0;
function neighbourhood(direction){
 const wintry=()=>['winter','fog','night'].includes(document.body.dataset.sky);
 const ink='#482c26',saffron='#ed9c2d',brick='#bc4729',leaf='#205e4e',paper='#ffefd0';
 const row=(n,draw)=>Array.from({length:n},(_,i)=>draw(i)).join('');
 function plant(x,y,s){return `<g transform="translate(${x} ${y}) scale(${s})" fill="${leaf}">
 <path d="M0 0Q-38-9-34-31Q-11-27 0 0Q-26-39-11-55Q5-30 0 0Q3-48 24-48Q26-23 0 0Q20-29 37-18Q27-1 0 0"/><path fill="${brick}" d="M-18-4h36l-5 24h-25Z"/><path d="M-18 1h36m-31 7 5 6 7-6 7 6 7-6" fill="none" stroke="${paper}"/></g>`}
 function arch(x,y){return `<g transform="translate(${x} ${y})"><path d="M0 78V24C2-7 49-9 50 24V78Z" fill="${leaf}"/><path d="M8 70V27Q10 10 24 10T42 27V70Z" fill="#ffcb60"/><path d="M25 8v64M5 30h40" stroke="${leaf}" stroke-width="4"/><path d="M-6 78h62M-4 84h58"/></g>`}
 function homes(side){return `<svg class="block ${side}" viewBox="0 0 410 326" aria-hidden="true"><g stroke="${ink}" stroke-width="2.1" fill="none" stroke-linecap="round" stroke-linejoin="round">
 <path d="M-8 10Q176 108 410 4M0 36Q217 92 362 14" stroke-width="1.4"/>
 <g fill="${ink}" transform="translate(272 43)"><path d="M-21-9Q-6-9 2-18Q12-26 14-14L21-12 13-11Q11 7-9-2L-19-1Z"/><path d="M3-4v6m-6-6v7"/><circle cx="10" cy="-15" r="1.5" fill="white" stroke="none"/></g>
 <path d="M165 326v-148l105 3v-32h50v59h34v118" fill="#f2c892" stroke="none"/>
 <path d="M324 324q-23-49 22-50-8-29 24-31 29 1 21 32 32 2 12 49" stroke="none" fill="#8daa68"/>
 <path d="M-5 327V64L171 59l-1 83 65 2-1 182" fill="${side==='west'?'#eb976e':'#f7bc54'}"/>
 <path d="M-5 67l184-5-1-11-185 5Zm152 79h96v-10l-97 2Z" fill="${brick}"/>
 <path d="M39 55V28l17-10h55l10 9v26M42 28h78M54 10v11M22 53V2m-13 8h29" fill="${paper}"/>
 ${arch(8,79)}${arch(80,78)}${plant(187,120,.84)}
 <path d="M-6 163l161-3v16L-5 181Z" fill="${paper}"/><path d="M0 182h155l-16 11-144 2" fill="${ink}"/>
 <path d="M0 124l153-3v39H0" fill="none" stroke-width="4"/>${row(13,i=>`<path d="M${i*12} 124v36"/>`)}
 <path d="M24 123l65-1 3 61-65 2Z" fill="${wintry()?brick:leaf}"/><path d="M26 130l63-2m-62 45 63-2m-60-18 10-12 10 12-10 11Zm24-1 10-12 10 12-10 11Z" stroke="${paper}"/>
 ${row(11,i=>`<path d="M${28+i*6} 185l-1 7"/>`)}
 <path d="M16 319l1-104 92-3 2 107Z" fill="${leaf}"/><path d="M31 319v-80h61v80" fill="${ink}"/>
 <path d="M1 205l120-2 17 32Q126 252 111 235Q99 252 85 235Q70 253 56 235Q39 253 28 235Q13 250-5 235Z" fill="${paper}"/><path d="M15 206l17-1-4 30q-12 14-24 3Zm43-1h17l10 30q-15 17-29 0Zm42-1h20l17 31q-11 16-26 0Z" fill="${brick}"/>
 ${arch(163,173)}${plant(174,299,1.1)}${plant(228,308,.64)}${side==="east"?plant(282,303,1.55)+plant(332,303,.84):""}
 <path d="M-5 322q197-7 415 1" stroke-width="4"/>
 <g class="cycle" transform="translate(255 254)" stroke-width="3"><circle cx="8" cy="44" r="22" fill="${paper}"/><circle cx="94" cy="44" r="22" fill="${paper}"/><path d="M8 44l23-33 18 33H8m41 0 29-33-47 0m63 33L73-8h-13M31 11l-5-12m-10 0h20"/><path d="M83 19l-4-18h30l-5 18z" fill="${saffron}"/></g>
 </g></svg>`}
 if(direction===1)return `<svg viewBox="0 0 1440 310" preserveAspectRatio="xMidYMax meet" width="100%" height="100%">${row(2,j=>`<g transform="translate(${j?1440:0} 0) scale(${j?-1:1} 1)">${row(20,i=>`<g transform="translate(${i%4*74-8} ${Math.floor(i/4)*74-31})"><rect width="74" height="74" fill="${[brick,saffron,leaf,'#efb18d'][(i+Math.floor(i/4))%4]}"/><rect x="4" y="4" width="66" height="66" fill="none" stroke="${paper}" stroke-dasharray="3 4"/>${i%3?'<path d="M37 10Q8 10 37 37Q64 8 37 10M37 64Q65 65 37 37Q8 65 37 64M10 37Q10 8 37 37Q8 64 10 37M64 37Q65 65 37 37Q65 8 64 37" fill="#fff0cb"/>':'<path d="M8 37L37 8 66 37 37 66Z" fill="#fff0cb"/><circle cx="37" cy="37" r="14" fill="#b73e23"/>'}</g>`)}</g>`)}</svg>`;
 if(direction===2)return `<svg class="letter" viewBox="0 0 1440 310" width="100%" height="100%" preserveAspectRatio="xMidYMax meet"><g transform="rotate(-11 200 145)" stroke="${ink}" stroke-width="3" fill="none"><path d="M63 84h222v147H63Z" fill="${saffron}"/><path d="M63 84l111 89 111-89M63 231l80-82m142 82-80-82"/><circle cx="175" cy="170" r="22" fill="${brick}"/><path d="M175 182q-26-21-11-24 6 0 11 7 12-14 15-2 2 6-15 19" fill="${paper}" stroke="none"/></g><g transform="translate(1210 150) rotate(12)" stroke="${leaf}" fill="none" stroke-width="3"><circle r="99" stroke-width="8" stroke-dasharray="3 5"/><circle r="84"/>${plant(0,5,1.25)}<path d="M-50 45h100m-74 11h48"/>${row(4,i=>`<path d="M35 ${i*14-28}q45-26 90 0t100 0"/>`)}</g></svg>`
 return homes('west')+homes('east')
}
let town='',point=null;
function stamp(){return '<svg aria-hidden="true" data-mark="circle" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180"><g transform="rotate(0 90 90)" fill="#104a3c"><circle cx="90" cy="16" r="12"/><path d="M21 61 Q40 32 73 24 Q89 44 107 24 Q139 31 158 60 Q160 69 151 66 Q131 47 113 46 Q95 41 76 45 Q49 49 29 66 Q20 69 21 61Z"/></g><g transform="rotate(120 90 90)" fill="#208371"><circle cx="90" cy="16" r="12"/><path d="M21 61 Q40 32 73 24 Q89 44 107 24 Q139 31 158 60 Q160 69 151 66 Q131 47 113 46 Q95 41 76 45 Q49 49 29 66 Q20 69 21 61Z"/></g><g transform="rotate(240 90 90)" fill="#bb482a"><circle cx="90" cy="16" r="12"/><path d="M21 61 Q40 32 73 24 Q89 44 107 24 Q139 31 158 60 Q160 69 151 66 Q131 47 113 46 Q95 41 76 45 Q49 49 29 66 Q20 69 21 61Z"/></g><path fill="#e87638" d="M90 103C81 96 65 84 71 73Q78 61 90 73Q102 61 109 73C115 84 99 96 90 103Z"/><path transform="" fill="#104a3c" d="M87 132C70 126 55 116 53 103L51 80C51 72 57 73 59 82L63 99Q65 106 74 110L64 97C60 90 66 88 70 93L85 107Q89 112 87 132Z"/><path transform="translate(180 0) scale(-1 1)" fill="#208371" d="M87 132C70 126 55 116 53 103L51 80C51 72 57 73 59 82L63 99Q65 106 74 110L64 97C60 90 66 88 70 93L85 107Q89 112 87 132Z"/></svg>'}
function wintry(){return [10,11,0,1].includes(new Date().getMonth())}
// Campaign content never uses private reports or precise locations.
function outlook(){
 const r=live?.city===targetCity&&Date.now()-live.loaded<900000?live:null;
 let theme=wintry()?'winter':'neighbours';
 if(r){
  const c=r.code;
  if([45,48].includes(c))theme='fog';
  else if(c>=95)theme='storm';
  else if((c>=51&&c<=67)||(c>=80&&c<=82))theme='rain';
  else if(r.is_day===false)theme='night';
  else if(r.temperature>=32)theme='heat';
  else if(r.temperature<=15||c>=71)theme='winter';
  else if(c<=1&&r.is_day)theme='sun';
  else theme=wintry()&&r.temperature<20?'winter':'neighbours';
 }
 const lines={
 "night":["Night · Demo only","The city sleeps. Sahaara doesn’t.","रात · केवल अभ्यास","शहर सोता है। सहारा जागता है।"],
 "winter": [
  "Winter care",
  "Let’s make winter warm for everyone.",
  "सर्दी में साथ",
  "आइए, इस सर्दी में सबको गर्माहट दें।"
 ],
 "heat": [
  "Hot weather",
  "When the sun is harsh, be someone’s shade.",
  "गर्मी",
  "तेज़ धूप में किसी की छाँव बनें।"
 ],
 "rain": [
  "Rain",
  "When it pours, let’s be the shelter.",
  "बारिश",
  "जब बारिश तेज़ हो, किसी का आसरा बनें।"
 ],
 "fog": [
  "Fog",
  "Even in this thick fog, let no one go unseen.",
  "कोहरा",
  "घने कोहरे में भी कोई नज़र से छूट न जाए।"
 ],
 "storm": [
  "Thunderstorms",
  "When it pours, let’s be the shelter.",
  "आँधी और बारिश",
  "जब बारिश तेज़ हो, किसी का आसरा बनें।"
 ],
 "sun": [
  "Sunny skies",
  "A good day to pass kindness forward.",
  "खिली धूप",
  "आज किसी के काम आएँ।"
 ],
 "neighbours": [
  "Neighbourhood care",
  "A good day to pass kindness forward.",
  "पड़ोस का साथ",
  "आज किसी के काम आएँ।"
 ]
};
 const [title,subtitle,hnTitle,hnSubtitle]=lines[theme];
 return {theme,title:t(title,hnTitle),subtitle:t(subtitle,hnSubtitle),r}
}
function paint(){
 if(!$('motto')||page!==0)return;
 const {theme,title,subtitle,r}=outlook();
 document.body.dataset.sky=theme;
 $('art').innerHTML=neighbourhood(artwork);
 const picture='shawl';
 const src='/'+picture+'.png';
 if($('feature').getAttribute('src')!==src)$('feature').src=src;
 $('condition').textContent=r?targetCity+'  ·  '+r.temperature+'°C  /  '+title:title;
 $('motto').lang='hi';
 $('motto').innerHTML='फ़र्क पड़ता है, <em>जब कोई रुकता है।</em>';
 $('nightNote').hidden=theme!=='night';
 $('seasonLine').textContent=subtitle;
}
function restyle(){
 $('word').innerHTML=stamp()+'<span>'+t('Sahaara','सहारा')+'</span>';
 document.title='Sahaara · India';
 paint()
}
function campaign(){
 document.body.dataset.view=page;
 $('identity').innerHTML=`<div class="town"><button id="startHere">${locateIcon}${town?esc(town):t('Use my location','मेरा स्थान')}</button><button id="chooseCity">${t('Choose a city','शहर चुनें')} ▾</button></div>
 <div id="word"></div><div class="headActions"><button id="checkWeather">${t('Alerts & weather','सूचनाएँ और मौसम')} ↘</button><button id="give">${icon('heart')}${t('Give supplies','सामान दें')}</button></div>`;
 if(!$('cityTools'))$('localPrompt').insertAdjacentHTML('afterend','<div id="cityTools" class="wrap"></div>');
 $('cityTools').replaceChildren();
 if(page===0)$('cityTools').append(...$('identity').querySelectorAll('.town,.headActions'));
 $('hero').hidden=page!==0;
 $('hero').innerHTML=`<div id="art" aria-hidden="true"></div><div class="wrap cover">
 <div id="condition"></div><h1 id="motto"></h1>
 <p id="seasonLine"></p><div id="nightNote" hidden>${t('Demo only. No overnight monitoring or dispatch.','केवल अभ्यास। रात में कोई निगरानी या सहायता नहीं भेजी जाती।')}</div>
 <div class="heroActions"><button id="begin">${t('Get help privately','निजी मदद माँगें')} <span>↘</span></button>
 <button id="guideCTA"><span>▶</span> ${t('See how it works','कैसे काम करता है')}</button></div></div>`;
 $('begin').onclick=()=>{if($('private'))$('private').click()};
 $('guideCTA').onclick=()=>{tutorial();$('guide').querySelector('video').play().catch(()=>{})};
 $('shortcuts').innerHTML=page===0?`<button id="mobileBoard">${t('Nearby alerts & weather','आसपास की सूचनाएँ और मौसम')} ↓</button><button id="mobileNeeds">${t('Choose needs','ज़रूरत चुनें')} ↓</button>`:'';
 if(page===0){
  $('mobileBoard').onclick=()=>$('checkWeather').click();
  $('mobileNeeds').onclick=()=>{$('private').click();$('more')?.scrollIntoView({block:'start'})}
 }
 $('give').onclick=()=>show(4);
 $('checkWeather').hidden=page===3;
 $('checkWeather').onclick=()=>{const w=$('alerts')?.closest('article');if(w)w.scrollIntoView({block:'start'});else $('chooseCity').click()};
 $('stories').hidden=page!==0;
 $('stories').innerHTML=`<div class="journey"><small>${t('How Sahaara works','सहारा कैसे काम करता है')}</small>
 <h2>${t('You spot the need. We help you find the right hands. You stay in the loop.','आप ज़रूरत पहचानते हैं। सहारा सही टीम खोजने में मदद करता है। आप जुड़े रहते हैं।')}</h2>
 <div class="routeSteps">${[
 [t('Notice','देखें'),t('Choose private help for a person or animal. Describe the need and mark the area on the map. A headcount is optional.','व्यक्ति या पशु के लिए निजी मदद चुनें। ज़रूरत लिखें और नक्शे पर क्षेत्र चुनें। संख्या बताना ज़रूरी नहीं है।')],
 [t('Connect','जोड़ें'),t('A coordinator reviews the request and asks the nearest eligible demo team. If it declines, the next team can respond.','समन्वयक अनुरोध जाँचकर पास की उपयुक्त काल्पनिक टीम से पूछता है। मना करने पर अगली टीम को मौका मिलता है।')],
 [t('Follow up','खबर लें'),t('Keep your tracking code. Reply to questions if you can. An unanswered question calls for a team check, not automatic closure.','कोड सँभालें। हो सके तो सवालों के जवाब दें। जवाब न मिले तो टीम जाँच करती है। अनुरोध अपने आप बंद नहीं होता।')]
 ].map(([a,b],i)=>`<section><b>0${i+1}</b><h3>${a}</h3><p>${b}</p></section>`).join('')}</div>
 </div>
 <div class="story follow"><img src="/follow.png" alt="${t('A fictional coordinator reading a message','संदेश पढ़ती एक काल्पनिक समन्वयक')}" decoding="async"><div>
 <small>${t('Private follow-up','निजी बातचीत')}</small>
 <h2>${t('Sometimes, all someone needs is someone.','कभी-कभी बस किसी का साथ चाहिए।')}</h2>
 <p>${t('Imagine a group needs blankets, but you’re unsure how many. With your permission, a coordinator can ask in Track. You can answer without sharing your phone number. If help is still needed after a case is marked resolved, you can reopen it.','मान लीजिए कुछ लोगों को कंबल चाहिए पर संख्या पता नहीं। आपकी अनुमति से टीम स्थिति वाले भाग में सवाल पूछ सकती है। बिना फ़ोन नंबर दिए जवाब दें। मदद न मिली हो तो अनुरोध दोबारा खोलें।')}</p>
 <button id="storyTrack">${t('Track a request','अनुरोध की स्थिति')} →</button></div></div>
 <div class="story gift"><img src="/blankets.png" alt="${t('Folded blankets and a woollen scarf','तह किए कंबल और ऊनी मफ़लर')}" decoding="async"><div>
 <small>${t('Winter donations · Patna demo','सर्दी में दान · पटना अभ्यास')}</small>
 <h2>${t('No one should face the cold alone.','ठंड में कोई अकेला न रहे।')}</h2>
 <p>${t('Offer blankets or surplus meals. Choose a demo hub or a pickup area on the map. The coordinator checks your offer before adding it to the available supplies. No collection or delivery takes place.','कंबल या अतिरिक्त भोजन देने का प्रस्ताव रखें। केंद्र या नक्शे पर संग्रह क्षेत्र चुनें। टीम की मंज़ूरी पर ही सामान गिना जाता है। असली संग्रह या वितरण नहीं होता।')}</p>
 <button id="storyGive">${t('Offer supplies','सामान दें')} →</button></div></div>
 <div class="story haze"><img src="/fog.png" alt="${t('An auto rickshaw on a foggy road','कोहरे में सड़क पर एक ऑटो')}" decoding="async"><div>
 <small>${t('Public hazards','सार्वजनिक खतरे')}</small>
 <h2>${t('Clearing the haze with care.','कोहरे में भी एक-दूसरे का ख़याल।')}</h2>
 <p>${t('A weather reading can suggest fog. A public warning needs two reports from separate sessions in the same area within 30 minutes and a coordinator’s review. The public map never shows private cases.','मौसम से कोहरे का संकेत मिल सकता है। सार्वजनिक चेतावनी के लिए एक ही इलाके से 30 मिनट में दो अलग सत्रों की रिपोर्ट और समन्वयक की जाँच ज़रूरी है। निजी मामले सार्वजनिक नक्शे पर नहीं दिखते।')}</p>
 <button id="storyMap">${t('See reviewed alerts','जाँची गई सूचनाएँ देखें')} →</button></div></div>
 <div class="story"><img src="/reunion.png" alt="${t('Fictional scene of a family reunion','परिवार के मिलन का काल्पनिक दृश्य')}" decoding="async"><div>
 <small>${t('Child Helpline · India','चाइल्ड हेल्पलाइन · भारत')}</small>
 <h2>${t('Child in distress?','बच्चा संकट में है?')}</h2>
 <p>${t('Call 1098 directly. For immediate danger, call 112. Do not post a child’s photo or location. Sahaara cannot contact emergency services.','सीधे 1098 पर कॉल करें। तत्काल खतरे में 112 पर कॉल करें। बच्चे की तस्वीर या स्थान पोस्ट न करें। सहारा सहायता नहीं भेज सकता।')}</p>
 <button id="childAsk">${t('Ask Sahaara','सहारा से पूछें')} →</button></div></div>
  <p class="note">${t('Local demonstration · AI-generated scenes · Fictional organisations and supplies','स्थानीय अभ्यास · एआई से बने दृश्य · काल्पनिक संस्थाएँ और सामान')}</p>`;
 $('storyGive').onclick=()=>show(4);
 $('storyMap').onclick=()=>show(2);
 $('childAsk').onclick=()=>{openAssistant();$('assistant').querySelector('[data-q="0"]').click()};
 $('storyTrack').onclick=()=>show(1);
 const overview=$('overview');
 overview.replaceChildren();
 overview.hidden=page!==0;
 if(page===0){
  overview.innerHTML=`<div class="artControls" role="group" aria-label="${t('Illustration','चित्र')}">
   ${[t('Gali','गली'),t('Patchwork','पैबंद'),t('Postcard','पोस्टकार्ड')].map((name,i)=>`<button data-art="${i}" aria-pressed="${artwork===i}">${name}</button>`).join('')}
  </div>
  <section class="film">
   <div><small>${t('How Sahaara works','सहारा कैसे काम करता है')}</small>
   <h2>${t('You noticed. <em>That’s where it starts.</em>','आपने देखा। <em>यहीं से शुरुआत होती है।</em>')}</h2>
   <p class="intro">${t('Request help for someone, flag a public hazard or offer supplies. Fictional demo partners only.','किसी के लिए मदद माँगें, सार्वजनिक खतरा बताएँ या सामान दें। सभी टीमें काल्पनिक हैं।')}</p>

   <button id="filmLink">${t('Watch the walkthrough','वीडियो देखें')} ↗</button></div>
   <button id="filmPoster" aria-label="${t('Play the English walkthrough','हिन्दी वीडियो चलाएँ')}"><img id="feature" alt="${t('A neighbour sharing a shawl, illustrated scene','शॉल बाँटते पड़ोसी का काल्पनिक दृश्य')}" fetchpriority="high"><span aria-hidden="true">▶</span></button>
  </section>`;
  for(const btn of overview.querySelectorAll('[data-art]'))btn.onclick=()=>{
    artwork=Number(btn.dataset.art);
    for(const item of overview.querySelectorAll('[data-art]'))item.setAttribute('aria-pressed',String(item===btn));
    paint();
    $('identity').scrollIntoView({block:'start',behavior:'instant'});
  };
  $('filmLink').onclick=$('filmPoster').onclick=()=>$('guideCTA').click();
  const steps=$('stories').querySelector('.journey');
  steps.querySelector('small').textContent=t('From a report to a response','रिपोर्ट से मदद तक');
  overview.append(steps);
  overview.insertAdjacentHTML('beforeend',`<section class="privacyNote">
   <h3>${t('Before you share','जानकारी देने से पहले')}</h3>
   <p>${t('Private reports stay on this computer and off the public map. Anyone with your tracking code can read your updates. Keep it secret.','निजी रिपोर्ट इसी कंप्यूटर पर रहती है और सार्वजनिक नक्शे पर नहीं आती। कोड रखने वाला आपकी जानकारी देख सकता है। इसे गुप्त रखें।')}</p>
   <p>${t('Location is optional. City weather uses Open-Meteo. Map tiles use OpenStreetMap. These services can see your IP address and the requested city or map area.','स्थान देना ज़रूरी नहीं है। Open-Meteo मौसम और OpenStreetMap नक्शा दिखाते हैं। ये सेवाएँ आपका आईपी पता और चुना शहर या नक्शे का क्षेत्र देख सकती हैं।')}</p>
  </section>`);
  $('localPrompt').before(overview);
 }

}
function seasonHead(){
 campaign();
 $('localPrompt').textContent=t('Optional · Choosing a city loads weather from Open-Meteo using only the city centre.','वैकल्पिक · केवल शहर के केंद्र से Open-Meteo पर मौसम देखें।');
 const city=$('chooser');
 function apply(n,all){
  const previous=town;town=n;point=all[n];live=null;targetCity=n;
  $('startHere').innerHTML=locateIcon+esc(n);
  $('localPrompt').textContent=t('Approximate city only · Choose a different report area below','केवल शहर · रिपोर्ट का क्षेत्र नीचे चुनें');
  if($('area')&&(!$('area').value||($('area').value===previous&&!geoPin))){
   if(![...$('area').options].some(o=>o.value===n))$('area').add(new Option(n,n));
   $('area').value=n;$('area').dispatchEvent(new Event('change'))
  }
  if($('publicPlaces')){const card=$('map').closest('article');card.outerHTML=mapCard();drawMap()}
  if($('alerts'))$('alerts').closest('article').outerHTML=board();
  // Weather follows the chosen city, independently of a private reporting pin.
  targetCity=n;weather();
  if($('lookup'))$('lookup').click()
 }
 $('startHere').onclick=async()=>{
  const active=$('startHere');
  const all=await cities;
  const fail=()=>$('localPrompt').textContent=t('Location unavailable. Choose your city instead.','स्थान उपलब्ध नहीं। शहर चुनें।');
  if(!navigator.geolocation)return fail();
  $('localPrompt').textContent=t('Waiting for location permission…','स्थान की अनुमति की प्रतीक्षा…');
  navigator.geolocation.getCurrentPosition(({coords:c})=>{
   if(!active.isConnected)return;
   const [n,km]=nearestPlace(all,c.latitude,c.longitude);
   if(km>100||c.accuracy>25000||c.latitude<6||c.latitude>37.7||c.longitude<68||c.longitude>97.6)return fail();
   apply(n,all)
  },fail,{timeout:10000,enableHighAccuracy:false})
 };
 $('chooseCity').onclick=async()=>{
  const all=await cities;
  city.innerHTML=`<div class="line"><h2>${t('Nearby alerts','आसपास की सूचनाएँ')}</h2><button id="cancelCity">${t('Close','बंद करें')}</button></div><label>${t('Your city or town','अपना शहर')}<input id="townSearch" placeholder="Delhi, Patna, Mumbai…" autocomplete="off"></label><div class="nameGrid" id="townHits"></div>`;
  $('cancelCity').onclick=()=>city.close();
  $('townSearch').oninput=()=>{
   const q=$('townSearch').value.toLowerCase().trim();
   const names=q?Object.keys(all).filter(n=>n.toLowerCase().includes(q)).sort((a,b)=>a.length-b.length).slice(0,12):['Patna','Delhi','Mumbai','Bihta','Kolkata','Chennai','Bengaluru','Pune'];
   $('townHits').replaceChildren();
   for(const n of names){const btn=document.createElement('button');btn.textContent=n;btn.onclick=()=>{apply(n,all);city.close()};$('townHits').append(btn)}
  };$('townSearch').oninput();city.showModal()
 };
 restyle()
}
function climate(code,temp){
 if([45,48].includes(code))return t('Fog indicated. Report dense fog only if you see it locally.','कोहरे का संकेत। घना कोहरा खुद देखने पर ही रिपोर्ट करें।');
 if([95,96,99].includes(code))return t('Thunderstorm indicated. Check local advisories.','आँधी का संकेत। स्थानीय सूचना देखें।');
 if(temp<=12)return t('Cold conditions. Check whether neighbours need warm layers or shelter.','ठंड है। पड़ोस में गर्म कपड़े या आश्रय की ज़रूरत पूछें।');
 if(code>=51&&code<=67)return t('Rain indicated. Watch for waterlogging.','बारिश का संकेत। जलभराव पर नज़र रखें।');
 return t('City estimate · No automatic public alert','शहर का अनुमान · स्वतः सार्वजनिक चेतावनी नहीं')
}
function ngoStatus(c){
 if(!Object.hasOwn(c,'target'))return '';
 const entry=data.directory.find(e=>e[0]===c.target);
 return `<section class="invite"><b>${entry?esc(entry[0]):t('No eligible local desk · manual review','कोई स्थानीय टीम नहीं · समीक्षा ज़रूरी')}</b>
 ${entry?`<p>${esc(entry[1])} · ${esc(entry[3])}<br>${t('Fictional inbox · no email sent','काल्पनिक इनबॉक्स · ईमेल नहीं भेजा')}</p>`:''}
 ${c.declined.length?t('Declined · ','अस्वीकार · ')+c.declined.map(esc).join(', '):''}</section>`
}

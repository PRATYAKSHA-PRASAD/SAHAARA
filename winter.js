'use strict';
const $=id=>document.getElementById(id);
let hi=false, page=0, area='Patna Junction', channel='private', mode='text', currentView=0;
let data, key='', live=null, release=()=>{};
const t=(en,hn)=>hi?hn:en;
const names={
 'Invited':'अनुरोध भेजा','Needs coordinator':'समन्वयक की ज़रूरत','Fallen tree':'गिरा पेड़','Road closure':'सड़क बंद','Construction':'निर्माण कार्य','Open manhole':'खुला मैनहोल','Thunderstorm':'आँधी','Felt shaking':'झटके महसूस हुए','Safety review desk':'सुरक्षा जाँच डेस्क',
 'Boring Road':'बोरिंग रोड','Rajendra Nagar':'राजेन्द्र नगर','Digha':'दीघा','Khagaul':'खगौल','Bailey Road':'बेली रोड',
 'Clothing & shelter':'कपड़े और आश्रय','Warm clothing':'गर्म कपड़े','Food & water':'भोजन और पानी','Drinking water':'पीने का पानी',
 'Health & access':'स्वास्थ्य और सुविधा','Health support':'स्वास्थ्य सहायता','Mobility assistance':'चलने में सहायता','Hygiene supplies':'स्वच्छता सामग्री',
 'Child welfare':'बाल कल्याण','Child unwell':'बीमार बच्चा','Child safety':'बच्चे की सुरक्षा','Personal safety':'सुरक्षा','Bullying':'बदमाशी','Harassment':'उत्पीड़न','Unsafe surroundings':'असुरक्षित वातावरण',
 'Animal welfare':'पशु कल्याण','Animal in distress':'संकट में पशु','Animal shelter':'पशु आश्रय','Animal food or water':'पशु के लिए खाना या पानी',
 'Community support':'सामुदायिक सहायता','Older person needs help':'बुजुर्ग को सहायता','Other assistance':'अन्य सहायता',
 'Winter outreach':'शीतकालीन सहायता','Food support desk':'भोजन सहायता','Care navigation desk':'स्वास्थ्य सहायता केंद्र','Child support desk':'बाल सहायता केंद्र','Safeguarding desk':'सुरक्षा केंद्र','Animal care desk':'पशु सहायता केंद्र','Community help desk':'सामुदायिक सहायता केंद्र',
 'Referred':'संस्था को भेजा','One':'एक','Unsure':'पता नहीं','Still needed':'अभी ज़रूरत है','Help received':'मदद मिली',
 'Patna Junction':'पटना जंक्शन','Danapur':'दानापुर','Gandhi Maidan':'गांधी मैदान','Kankarbagh':'कंकड़बाग',
 'Blankets':'कंबल','Meals':'भोजन','Shelter beds':'आश्रय में बिस्तर','Welfare check':'कुशलक्षेम जाँच',
 'Overflowing drain':'उफनती नाली','Waterlogging':'जलभराव','Broken streetlight':'खराब स्ट्रीट लाइट','Unsafe footpath':'असुरक्षित फुटपाथ','Drainage desk':'जल निकासी विभाग','Street lighting desk':'प्रकाश विभाग',
 'Dense fog':'घना कोहरा','Road damage':'क्षतिग्रस्त सड़क','Street waste':'सड़क पर कचरा','Blocked road':'बंद सड़क','Closed facility':'बंद सुविधा केंद्र',
 'Sunrise Desk':'सनराइज़ डेस्क','River Hub':'रिवर हब','East House':'ईस्ट हाउस','West House':'वेस्ट हाउस','Community Kitchen':'सामुदायिक रसोई','Night Outreach':'रात्रि सहायता',
 'Travel advisory desk':'यात्रा सूचना केंद्र','Sanitation desk':'सफाई विभाग','Road access desk':'यातायात सहायता','Service directory desk':'सेवा सूचना केंद्र','Road maintenance desk':'सड़क रखरखाव विभाग',
 'Verify quantity':'मात्रा की पुष्टि बाकी','Checking':'जाँच जारी','Review':'समीक्षा में','Reserved':'आरक्षित','Resolved':'पूर्ण','Acknowledged':'स्वीकृति मिली','Published':'प्रकाशित','Dismissed':'खारिज','Declined':'अस्वीकृत','Accepted':'स्वीकृत','Delivered':'वितरित'
};
const tr=v=>hi&&names[v]||v;
const esc=value=>String(value??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const label=v=>esc(tr(v));
const opt=items=>items.map(v=>`<option value="${esc(v)}">${label(v)}</option>`).join('');
const paths={
 edit:'M4 16 16 4l4 4L8 20H4zM13 7l4 4',pin:'M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',map:'M3 5l6-2 6 3 6-2v15l-6 2-6-3-6 2zM9 3v15m6-12v15',
 desk:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',heart:'M12 21 4 13C-3 5 7 0 12 6c5-6 15-1 8 7z',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 4v3',flag:'M5 22V3c6-4 8 4 15 0v11c-7 4-9-4-15 0',
 mic:'M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0zM5 11a7 7 0 0 0 14 0M12 18v4m-4 0h8',
 camera:'M3 6h4l2-3h6l2 3h4v14H3zM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 clock:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
 phone:'M7 3H3c0 11 7 18 18 18v-5l-6-2-2 2-5-5 2-2z',globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-8 10 0 20 8-10 0-20',
 cloud:'M6 19a5 5 0 0 1-1-10 7 7 0 0 1 13 1 4.5 4.5 0 1 1 0 9z',check:'M4 12l5 5L20 6'};
const icon=k=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[k]}"/></svg>`;
const pill=(txt,amber=false)=>`<span class="pill ${amber?'amber':''}">${txt}</span>`;
const guarded=new Set(['mergeCluster','clusterBrief','acceptedOffers','deliverOffer','seedDemo','requestSupplies','inventory','invite','take','pass','pin','question','verify','ask','refer','hold','resume','desk','history','credit','verifyOffer','decline','accept','publish','dismiss','resolve','ack','close']);
let messageTimeout;
function message(text='',ok=false){
 clearTimeout(messageTimeout);
 if(text)messageTimeout=setTimeout(()=>message(),6000);
 $('msg').textContent=text;$('msg').className=ok?'ok':'';
}
async function api(op,payload={},lang='auto'){
 const binary=payload instanceof ArrayBuffer;
 const headers={'Content-Type':binary?'application/octet-stream':'application/json'};
 if(guarded.has(op))headers['X-Desk']=key;
 if(binary)headers['X-Language']=lang;
 const r=await fetch('/'+op,{method:'POST',headers,body:binary?payload:JSON.stringify(payload)});
 const value=await r.json();
 if(!r.ok){
  let reason=value.error||'Please retry.';
  const donationErrors={
   'Enter a whole number of at least 1 for the donation.':'दान की मात्रा कम से कम 1 और पूरी संख्या होनी चाहिए।',
   'Choose a pickup area from the map or select drop-off.':'नक्शे से संग्रह क्षेत्र चुनें या खुद पहुँचाने का विकल्प चुनें।',
   'Describe the other supplies you want to donate.':'जिस अन्य सामान का दान करना है उसका विवरण लिखें।',
   'Describe the items only. Leave out contact details and addresses.':'सिर्फ सामान का विवरण दें। संपर्क जानकारी या पता न लिखें।',
   'Verify the bulk quantity before accepting this offer.':'दान स्वीकार करने से पहले मात्रा की पुष्टि करें।',
   'This quantity is too large. Split the offer into quantities of 1,000,000 or fewer.':'इतनी बड़ी संख्या सही दर्ज नहीं हो सकती। दान छोटे भागों में बाँटें।',
   'This offer would exceed the exact stock range. Split the quantity.':'स्टॉक की सीमा पार हो जाएगी। मात्रा छोटे भागों में बाँटें।'
  };
  if(hi&&Object.hasOwn(donationErrors,reason))reason=donationErrors[reason];
  else if(hi)reason=reason.includes('second session')?'पुष्टि के लिए 30 मिनट में उसी क्षेत्र की एक और रिपोर्ट चाहिए।':reason.includes('capacity')?'एक केंद्र पर पर्याप्त स्टॉक नहीं है। अनुरोध समीक्षा में रहेगा।':reason.includes('SAM')?'SAM जाँच विफल। Docker जाँचें।':reason.includes('desk key')?'टर्मिनल की सही डेस्क कुंजी डालें।':reason.includes('tracking')?'ट्रैकिंग कोड जाँचें।':'जानकारी जाँचें और दोबारा प्रयास करें।';
  throw Error(reason)
 }
 return value
}
window.onunhandledrejection=e=>{e.preventDefault();message(e.reason.message||t('Check the local server.','स्थानीय सर्वर जाँचें।'))};
function task(btn,action,caption){
 if(btn.disabled)return;
 const stamp=currentView,original=btn.innerHTML;
 const controls=[...btn.closest('article,section')?.querySelectorAll('button:not([data-lock]),input,textarea,select')||[btn]].filter(a=>!a.disabled);
 controls.forEach(c=>c.disabled=true);btn.textContent=caption||t('Working…','कृपया रुकें…');message();
 Promise.resolve().then(action).catch(e=>{if(currentView===stamp)message(e.message)}).finally(()=>{
  if(btn.isConnected)btn.innerHTML=original;controls.forEach(c=>{if(c.isConnected)c.disabled=false})
 })
}
function header(){
 document.documentElement.lang=hi?'hi':'en';
 $('language').innerHTML=icon('globe')+t('हिन्दी','English');
 $('language').setAttribute('aria-label',t('हिन्दी में बदलें','Switch to English'));
 $('language').lang=hi?'en':'hi';
 // Phones show short labels so both numbers fit on one line.
 $('urgent').innerHTML=`<span class="dials"><span>${icon('phone')} <span class="full">${t('Immediate danger or accident? Call','खतरा या दुर्घटना? सीधे कॉल करें')}</span><span class="brief">${t('Emergency','आपातकाल')}</span> <a class="dial" href="tel:112">112</a></span>
 <span><span class="full">${t('Child helpline','बाल हेल्पलाइन')}</span><span class="brief">${t('Childline','चाइल्डलाइन')}</span> <a class="dial" href="tel:1098">1098</a></span></span><span>${t('Demo','अभ्यास')}</span>`;
 const links=[t('Report','रिपोर्ट'),t('Track','स्थिति'),t('Find help','नक्शा'),t('Response desk','डेस्क'),t('Donate','दान')];
 const order=[0,4,1,2,3];
 $('nav').innerHTML=order.map(i=>`<button data-page="${i}" class="${i===page?'on':''}" ${i===page?'aria-current="page"':''}>${icon(['edit','search','map','desk','heart'][i])}${links[i]}</button>`).join('');
 [...$('nav').children].forEach(btn=>btn.onclick=()=>{const i=Number(btn.dataset.page);if(i===0&&page===0){allSteps=false;goStep(1);return}show(i)});
 seasonHead();
 $('urgent').insertAdjacentHTML('beforeend',`<button id="learn" class="outline">${t('How to use','कैसे उपयोग करें')}</button>`);
 $('learn').onclick=tutorial;
 if($('installDemo'))$('installDemo').textContent=t('Install Sahaara','सहारा इंस्टॉल करें');
 const guideLabel=t('Quick Guide','त्वरित गाइड');
 $('askAI').setAttribute('aria-label',guideLabel);
 $('askAI').textContent=guideLabel;
 $('askAI').insertAdjacentHTML('afterbegin','<svg aria-hidden="true" data-mark="dialogue" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 102 102" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="3.7"><path d="M24 46C21 22 41 12 71 15L80 12L75 25Q65 38 43 32Q28 28 24 46ZM39 32C45 47 75 39 78 56"/><g transform="rotate(180 51 51)"><path d="M24 46C21 22 41 12 71 15L80 12L75 25Q65 38 43 32Q28 28 24 46ZM39 32C45 47 75 39 78 56"/></g></svg>');
 $('askAI').onclick=openAssistant;
 $('cornerBrand').innerHTML=stamp()+'<span>Sahaara</span>';
 $('cornerBrand').setAttribute('aria-label',t('Sahaara home','सहारा मुख्य पृष्ठ'));
 $('appBack').textContent='← '+t('Back','वापस');
 $('appBack').hidden=page===0;
 $('appBack').onclick=()=>history.state?.depth?history.back():show(initialRoute.page,initialRoute.code,true,true).then(()=>{
 if(initialRoute.page===0&&initialRoute.step>1)goStep(initialRoute.step,false,false)
});
 syncCorner();
 $('privacy').textContent=t('Fictional teams · Optional location · No dispatch','काल्पनिक संस्थाएँ · स्थान वैकल्पिक · कोई असली प्रेषण नहीं')
}
function safeExit(){
 geoPin=null;release();release=()=>{};
 $('panel').replaceChildren();$('rail').replaceChildren();message()
}
function syncCorner(){
 $('cornerBrand').hidden=$('word').getBoundingClientRect().bottom>0;
}
window.addEventListener('scroll',syncCorner,{passive:true});
$('cornerBrand').onclick=()=>page===0?window.scrollTo({top:0,behavior:'instant'}):show(initialRoute.page,initialRoute.code,true,true).then(()=>{
 if(initialRoute.page===0&&initialRoute.step>1)goStep(initialRoute.step,false,false)
});
function startReport(which){
 allSteps=false;
 if($(which))$(which).click()
}
// Client-side SPA routing: URL reflects view/step without ever placing secret codes or keys in history.
const ROUTES=[
 {page:0,path:'/report'},
 {page:1,path:'/track'},
 {page:2,path:'/help'},
 {page:3,path:'/desk'},
 {page:4,path:'/donate'}
];
let donateHubPreset='';
function routeFromLocation(){
 const path=location.pathname.replace(/\/+$/,'')||'/';
 const params=new URLSearchParams(location.search);
 const found=ROUTES.find(r=>r.path===path);
 return {
  page:found?found.page:0,
  channel:params.get('type')==='civic'?'civic':'private',
  step:Math.min(3,Math.max(1,Number(params.get('step'))||1)),
  hub:params.get('hub')||'',
  code:params.get('code')||''
 };
}
function buildUrl(tab,step=1){
 const route=ROUTES.find(r=>r.page===tab)||ROUTES[0];
 const params=new URLSearchParams();
 if(tab===0&&channel==='civic')params.set('type','civic');
 if(tab===0&&step>1)params.set('step',String(step));
 if(tab===4&&donateHubPreset)params.set('hub',donateHubPreset);
 const qs=params.toString();
 return qs?`${route.path}?${qs}`:route.path;
}
function visit(tab,step=1,replace=false){
 const prev=history.state;
 const url=buildUrl(tab,step);
 if(!replace&&prev?.tab===tab&&prev?.step===step&&prev?.channel===channel&&location.pathname+location.search===url)return;
 history[replace?'replaceState':'pushState']({tab,step,channel,depth:(prev?.depth||0)+(replace?0:1)},'',url);
}
history.scrollRestoration='manual';
const initialRoute=routeFromLocation();
channel=initialRoute.channel;
donateHubPreset=initialRoute.hub;
history.replaceState({tab:initialRoute.page,step:initialRoute.step,channel,depth:0},'',location.pathname==='/'?'/':buildUrl(initialRoute.page,initialRoute.step));
window.addEventListener('popstate',async e=>{
 const back=e.state||routeFromLocation();
 allSteps=false;
 const tab=back.tab??back.page??0;
 const rebuild=page!==tab||tab===0&&channel!==back.channel;
 channel=back.channel||'private';
 if(rebuild){mode='text';await show(tab,'',true,true)}
 if(tab===0){
  goStep(back.step===3&&rebuild?1:back.step,true,false)
 }
});
async function show(i,ticket='',retain=false,returning=false){
 if(!returning&&!retain&&i!==page)visit(i);
 const stamp=++currentView;
 if(i!==0&&i!==4){targetCity=town||'Patna';if(live?.city!==targetCity)live=null}
 safeExit(); page=i; header();window.scrollTo({top:0,behavior:"instant"});
 $('content').className=i===3||i===2?'wide':i===4?'donateLayout':'';
 const snapshot=await api('public',{city:town||'Patna'});if(stamp!==currentView)return;
 data=snapshot;aiNotice();
 $('foot').textContent=t('Local civic simulation · Privacy-first','स्थानीय अभ्यास · गोपनीयता-प्रथम');
 if(i===0){report();side()}
 if(i===1){tracking(ticket);side()}
 if(i===2)findHelp();
 if(i===3)await coordinator();
 if(i===4){donate();side()}
}
function lock(){
 allSteps=false;town='';point=null;key='';live=null;targetCity='Patna';channel='private';mode='text';donateHubPreset='';
 try{localStorage.removeItem('sahaara_saved_codes')}catch{}
 show(0)
}
$('language').onclick=()=>{
 hi=!hi;
 const savedCode=$('code')?.value?.trim()||'';
 show(page,savedCode,true,true)
};
const ist=()=>new Intl.DateTimeFormat(hi?'hi-IN':'en-IN',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Kolkata'}).format(new Date());
setInterval(()=>{if($('time'))$('time').textContent=ist()+' IST'},15000);
function refreshBoard(){
 const prev=$('alerts')?.closest('article');if(!prev)return;
 prev.outerHTML=board();
 if(page!==2)attachOpenMap()
}
function attachOpenMap(){
 $('alerts').closest('article').insertAdjacentHTML('beforeend',`<button class="outline" id="openMap">${t('Open public map','सार्वजनिक नक्शा खोलें')} →</button>`);
 $('openMap').onclick=()=>show(2)
}
function board(){
 const visible=data.alerts.filter(a=>point?a.area===town||nearby(data.points[a.area]||townPoints[a.area]||[NaN,NaN]):data.areas.includes(a.area)||a.area==='Patna');

 return `<article><div class="line"><small>${t('Nearby · reviewed','सामुदायिक बोर्ड')}</small>${pill(String(visible.length))}</div><h2>${t('Public alerts','सार्वजनिक सूचनाएँ')}</h2>
 <div id="alerts">${visible.map(a=>`<section class="alertline">${label(a.kind)} · ${label(a.area)}</section>`).join('')||t('No active public alerts.','कोई सक्रिय सूचना नहीं।')}</div>
 <p class="note">${t('Simulated alerts · Broad areas only','केवल काल्पनिक सूचनाएँ · अनुमानित क्षेत्र')}</p></article>`
}
function mapCard(){
 return `<article class="mapbox"><div class="maphead"><small>${t('Public service map','सेवा नक्शा')}</small><h2>${t('Explore by area','क्षेत्र चुनें')}</h2></div><div id="map" class="geo"></div><div id="mapdetails" class="mapdetails">${streetButton()}<p class="note">${t('Nearby demo teams and reviewed alerts only.','केवल स्थानीय काल्पनिक केंद्र और जाँची गई चेतावनियाँ।')}</p><div id="publicPlaces"></div></div></article>`
}
async function drawMap(){
 const el=$('map'),places=$('publicPlaces');
 const map=baseMap(el,point||[25.61,85.112],12);
 localRoads(map,el);
 streets(map,$('mapdetails').querySelector('.streets'));
 const towns=await cities;if(!el.isConnected)return;
 const pts={...towns,...data.points};
 const marks=[];
 for(const a of [...new Set([...data.directory.map(p=>p[1]),...data.alerts.filter(h=>point?nearby(pts[h.area]):data.areas.includes(h.area)).map(h=>h.area)])]){
  const lines=[...data.alerts.filter(h=>h.area===a).map(h=>label(h.kind)),...data.directory.filter(p=>p[1]===a).map(p=>label(p[0]))];
  const mark=dot(map,pts[a]).bindTooltip(label(a),{permanent:true,direction:'top'}).bindPopup(lines.join('<br>'));marks.push(pts[a]);
  if(data.alerts.some(h=>h.area===a))mark.setStyle({fillColor:'#c74618'});
  else mark.setStyle({fillColor:'#0d584a'});
  const b=document.createElement('button');b.className='outline';b.textContent=tr(a);
  b.onclick=()=>{map.setView(pts[a],13);mark.openPopup()};places.append(b)
 }
 if(point)map.setView(point,13);else map.fitBounds(marks.filter(p=>Math.abs(p[0]-25.61)<.4&&Math.abs(p[1]-85.14)<.4),{padding:[32,48],maxZoom:12});
 el.insertAdjacentHTML('beforeend','<span class="visually-hidden">'+data.alerts.map(h=>label(h.kind)).join(' ')+'</span>')
}
function side(){
 if(page===1){
  $('rail').innerHTML=`<button id="compactAlerts" class="outline">${t('Nearby alerts & travel conditions','आसपास की सूचनाएँ और यात्रा की स्थिति')} →</button>`;
  $('compactAlerts').onclick=()=>show(2);return
 }
 if(page===4){
  const shortages=data.shortages||[];
  $('rail').innerHTML=`<article><small>${t('Needed right now','तत्काल आवश्यकता')}</small><h2>${t('Local shortages','स्थानीय कमी')}</h2>
  <p>${t('Pick a need below to pre-fill your anonymous offer, or choose any hub window.','नीचे किसी माँग को चुनकर अपना गुमनाम दान तुरंत भरें।')}</p>
  ${shortages.length?shortages.map((s,idx)=>`<div class="shortageItem"><div class="line"><b>${label(s.kind)} · ${label(s.area)}</b>${pill(t(s.need+' short',s.need+' की कमी'),true)}</div><span class="note">${label(s.name)} · ${t('Current stock','वर्तमान स्टॉक')}: ${s.stock}</span><button class="outline matchNeed" data-need-idx="${idx}">${t('Match this need','इस माँग को पूरा करें')} →</button></div>`).join(''):`<p class="note">${t('All demo hubs currently hold baseline stock. Offers still route to the lowest-stock hub.','सभी केंद्रों में सामान्य स्टॉक है। नए दान सबसे कम स्टॉक वाले केंद्र को जाएँगे।')}</p>`}
  </article>
  <article class="tinted"><small>${t('Zero-PII handoff','बिना पहचान हस्तांतरण')}</small><h3>${t('How anonymous drop-off works','गुमनाम हस्तांतरण कैसे काम करता है')}</h3>
  <ol class="handoffSteps"><li>${t('Pick a Drop-Off Box or a public Landmark Relay window.','ड्रॉप-ऑफ़ बॉक्स या सार्वजनिक लैंडमार्क रिले समय चुनें।')}</li><li>${t('Label your bag with the generated Bag Tag. No name or phone.','बैग पर मिला बैग टैग लिखें। नाम या फ़ोन नहीं।')}</li><li>${t('Save your receipt to track verification.','स्थिति देखने के लिए रसीद सहेजें।')}</li></ol></article>`;
  for(const b of $('rail').querySelectorAll('.matchNeed')){
   b.onclick=()=>{
    const item=shortages[Number(b.dataset.needIdx)];
    if(!item)return;
    if($('supply')){$('supply').value=item.kind;$('supply').dispatchEvent(new Event('change'))}
    if($('amount'))$('amount').value=String(Math.max(1,item.need));
    if($('pickup')){$('pickup').value=item.area;$('pickup').dispatchEvent(new Event('change'))}
    $('supply')?.scrollIntoView({behavior:'smooth',block:'center'});
   };
  }
  return
 }
 $('rail').innerHTML=board()+'<article class="weather" id="weather"></article>';
 attachOpenMap();
 weather()
}
function findHelp(){
 const hubs=data.hubs?.length?data.hubs:data.directory.map(([n,a,k])=>({name:n,area:a,kind:k,hours:t('Open 6 PM – 9 PM','शाम 6 – रात 9 बजे'),accepts:['Blankets','Warm clothing'],stock:[]}));
 const stockLine=h=>(h.stock||[]).length?`<p class="teamStock">${t('Pilot stock here','यहाँ पायलट स्टॉक')} · ${h.stock.map(s=>`<span class="${s.stock<=2?'low':''}">${label(s.kind)} ${esc(s.stock)}</span>`).join('')}</p>`:'';
 $('panel').innerHTML=mapCard()+`<article><small>${t('Demo partners (fictional)','काल्पनिक संस्था नेटवर्क')}</small><h2>${t('Nearby teams','आसपास की टीमें')} · ${label(town||'Patna')}</h2>
 <p>${t('Fictional outreach teams with hours and accepted items. Stock shows the simulated Patna pilot for that area.','काल्पनिक टीमें, उनका समय और स्वीकृत सामग्री। स्टॉक उस क्षेत्र के काल्पनिक पटना पायलट का है।')}</p>
 <div class="teamGrid">${hubs.map(h=>`<section class="teamCard">
  <h3>${esc(h.name)}</h3>
  <div class="teamMeta"><span>${icon('pin')} ${label(h.area)}</span><span>${icon('clock')} ${esc(h.hours)}</span></div>
  <div class="tags">${(h.accepts||[]).map(item=>pill(label(item))).join('')}</div>
  ${stockLine(h)}
  <div class="actions"><button class="outline hubDonate" data-hub="${esc(h.area)}">${t('Donate here','यहाँ दान करें')} →</button><button class="bare hubReport" data-hub="${esc(h.area)}">${t('Request help','मदद माँगें')}</button></div>
 </section>`).join('')}</div>
</article>`;
 for(const btn of $('panel').querySelectorAll('.hubDonate'))btn.onclick=()=>{donateHubPreset=btn.dataset.hub;show(4)};
 for(const btn of $('panel').querySelectorAll('.hubReport'))btn.onclick=()=>{area=btn.dataset.hub;show(0)};
 $('rail').innerHTML=board()+'<article id="weather" class="weather"></article>'+`<article><small>${t('Simulated civic routing','काल्पनिक नागरिक सेवाएँ')}</small><h3>${t('Where hazards go','समस्या कहाँ जाती है')}</h3><dl class="routing">${data.hazards.map(k=>`<div><dt>${label(k)}</dt><dd>${label(data.desks[k])}</dd></div>`).join('')}</dl></article>`;
 drawMap();weather()
}

function bandInput(id,selected='Unsure'){
 return `<label>${t('Approximate group size · optional','अनुमानित संख्या · वैकल्पिक')}<select id="${id}">${data.bands.map(b=>`<option value="${b}" ${selected===b?'selected':''}>${label(b)}</option>`).join('')}</select></label>`
}
function isStock(k){return ['Meals','Blankets','Shelter beds'].includes(k)}
function report(){
 geoPin=null;release();release=()=>{};
 const civic=channel==='civic';
 $('panel').innerHTML=`<article id="intake">
 <div class="line stepbar"><small>${civic?t('Public hazard','सार्वजनिक खतरा'):t('Report','रिपोर्ट')}</small><button id="allSteps"></button></div>
 <div class="firstStep">
 <h2>${t('What do you want to report?','आप क्या रिपोर्ट करना चाहते हैं?')}</h2>
 <div class="switch">
 <button id="private" aria-label="${t('Private assistance','निजी सहायता')}">${icon('lock')}<span><b>${t('Private assistance','निजी सहायता')}</b>${t('A person or animal needs help. This stays off the public map.','किसी व्यक्ति या पशु को मदद चाहिए। यह नक्शे पर नहीं दिखेगा।')}</span>→</button>
 <button id="civic" aria-label="${t('Public hazard','सार्वजनिक समस्या')}">${icon('flag')}<span><b>${t('Public hazard','सार्वजनिक समस्या')}</b>${t('A blocked road, open manhole or waste. Reviewed before posting.','बंद सड़क, खुला मैनहोल या कचरा। प्रकाशन से पहले जाँच होगी।')}</span>→</button>
 </div>
 <button id="unsure">${t('Not sure where to start? Ask Sahaara','कहाँ से शुरू करें? सहारा से पूछें')} ↗</button></div>
 <div class="detailStep">
 <button id="toStart" class="back">← ${t('Change report type','प्रकार बदलें')}</button>
 <small>${t('Step 2 of 3','चरण 2 / 3')}</small>
 <h2>${civic?t('Which public hazard did you see?','कौन सा सार्वजनिक खतरा देखा?'):t('What would help?','क्या मदद चाहिए?')}</h2>
  <div class="modes">
 ${[['text','edit',t('Message','संदेश')],['voice','mic',t('Voice typing','बोलकर लिखें')],['vision','camera',t('Photo / video','फ़ोटो / वीडियो')]].filter(([id])=>civic||id!=='vision').map(([id,ico,name])=>`<button id="${id}" class="${id===mode?'on':''}" aria-pressed="${mode===id}">${icon(ico)}${name}</button>`).join('')}
 </div>
 <p>${civic?t('Only the area and issue can go public after human review. Never include people or identifying details.','मानव समीक्षा के बाद केवल क्षेत्र और समस्या सार्वजनिक हो सकते हैं। किसी व्यक्ति या पहचान का विवरण न दें।'):t('Private to the response desk. Use a fictional example without names, photos or exact locations.','केवल समन्वय डेस्क के लिए। नाम, तस्वीर या सटीक पता दिए बिना काल्पनिक उदाहरण लें।')}</p>
 <div id="media" ${mode==='text'?'hidden':''}></div>
 <div ${mode==='vision'?'hidden':''}>
 <div class="samples" ${mode!=='text'?'hidden':''}><span class="note">${t('Try a sample','उदाहरण')}</span>
 <button lang="en">Hinglish</button><button lang="hi">हिन्दी</button><button lang="en">English</button>${civic?'':`<button>${t('Group in need','समूह की मदद')}</button>`}</div>
 <textarea rows="2" id="note" maxlength="600" aria-label="${t('Sample message','संदेश')}" placeholder="${t('Describe the situation in your own words','अपने शब्दों में बताएं')}"></textarea>
 <div id="piiStatus" role="status"></div>
 <div class="actions"><button class="soft" id="read">${mode==='text'?t('Read sample message','संदेश पढ़ें'):t('Read transcript','आवाज़ का पाठ पढ़ें')}</button><span class="note">${t('On-device PII shield · Checks before sending','उपकरण पर गोपनीयता सुरक्षा · भेजने से पहले जाँच')}</span></div>
 </div>
 <div id="hint" role="status"></div>
 </div><div id="review">
 <div id="needArea">
 ${civic?'':needChoices()}
 <button id="toPlace">${t('Next · Choose on the map','आगे · नक्शे पर चुनें')} →</button>
 </div>
 <div class="placeStep"><button class="back" id="backDetails">← ${t('Edit details','जानकारी बदलें')}</button>
 <small>${t('Step 3 of 3','चरण 3 / 3')}</small><h2>${t('Choose the area on the map','नक्शे पर क्षेत्र चुनें')}</h2><p id="recap"></p>
 <div class="${civic?'pair':'fields'}">
 <label>${t('Area','क्षेत्र')}<select id="area"><option value="">${t('Choose area','क्षेत्र चुनें')}</option>${opt(data.areas)}</select></label>
 <label ${civic?'':'hidden style="display:none"'}>${civic?t('Issue','समस्या'):t('Request','ज़रूरत')}<select id="kind"><option value="">${t('Choose one','चुनें')}</option>${civic?`<optgroup label="${t('Cleanliness','सफाई')}">${opt(['Street waste','Overflowing drain','Waterlogging'])}</optgroup><optgroup label="${t('Roads & services','सड़क और सेवाएँ')}">${opt(data.hazards.filter(v=>!['Street waste','Overflowing drain','Waterlogging'].includes(v)))}</optgroup>`:Object.entries(data.groups).map(([k,[,items]])=>`<optgroup label="${label(k)}">${opt(items)}</optgroup>`).join('')}</select></label>
 ${civic?'':`<label id="units" hidden><span id="unitTitle"></span><input id="qty" type="number" min="1" step="1" placeholder="${t('If known','यदि पता हो')}"></label>`}
 </div>
 ${civic?'':`${privateFields()}<div class="estimate">${bandInput('band')}<p class="note">${t('Unsure is fine. Leave units blank to ask a team to assess the need. A group size never reserves supplies.','मात्रा पता नहीं है तो खाली छोड़ें। टीम ज़रूरत जाँचेगी। समूह की संख्या से सामान आरक्षित नहीं होगा।')}</p>
 <label><input id="consent" type="checkbox"> ${t('Allow a private follow-up through Track. I’ll check back with my code.','ट्रैक में निजी सवाल की अनुमति दें। मैं कोड से वापस देखूँगा।')}</label></div>`}
 <p class="note" aria-live="polite" id="destination"></p>
 <p class="note">${civic?t('Report one issue at a time. Fog or storms require matching weather or a second recent session. Shaking requires two sessions. A coordinator reviews every alert.','एक बार में एक समस्या भेजें। कोहरे या तूफ़ान के लिए मौसम का मेल या दूसरी रिपोर्ट, झटकों के लिए दो रिपोर्ट और हमेशा जाँच ज़रूरी है।'):t('Demo only. The desk simulates partner contact. No one is dispatched.','अभ्यास है। संपर्क काल्पनिक है। असली मदद नहीं भेजी जाती।')}</p>
 <button class="full" id="submit">${civic?t('Send for review','समीक्षा के लिए भेजें'):t('Confirm private request →','निजी अनुरोध भेजें →')}</button>
 </div></div>
 <details><summary>${t('What happens next?','आगे क्या होगा?')}</summary>${civic?t('A coordinator verifies the hazard, then a simulated civic desk receives the area and issue. Alerts expire two hours after reporting.','समन्वयक जाँच के बाद क्षेत्र और समस्या काल्पनिक विभाग को भेजता है। सूचना दो घंटे बाद हटती है।'):t('A coordinator can assign a fictional NGO and track follow-up. If you are unsure what is needed, choose Welfare check. No one is actually dispatched.','समन्वयक काल्पनिक संस्था को काम दे सकता है। ज़रूरत स्पष्ट न हो तो कुशलक्षेम जाँच चुनें। कोई असली सहायता नहीं भेजी जाती।')}</details>
 </article>
 <article class="tinted"><h3>${icon('phone')} ${t('Accident or immediate danger?','दुर्घटना या तत्काल खतरा?')}</h3>
 <p>${t('Call 112 directly in India. Do not wait for a report or take photos. Sahaara cannot call or verify whether anyone has called.','भारत में सीधे 112 पर कॉल करें। रिपोर्ट की प्रतीक्षा या फ़ोटो न लें। सहारा कॉल नहीं करता और कॉल की पुष्टि नहीं कर सकता।')}</p></article>`;
 function change(next,format){
  if(next===channel&&format===mode){goStep(2);return}
  channel=next;mode=format;message();report();goStep(2)
 }
 $('private').setAttribute('aria-pressed',String(!civic));
 $('civic').setAttribute('aria-pressed',String(civic));
 setupSteps(civic);
 $('unsure').onclick=openAssistant;
 $('private').onclick=()=>change('private','text');
 $('civic').onclick=()=>change('civic','text');
 for(const format of civic?['text','voice','vision']:['text','voice'])$(format).onclick=()=>change(format==='vision'?'civic':channel,format);
 const examples=civic?['Danapur mein kachra hai','गांधी मैदान में घना कोहरा','Road damage near Patna Junction']:['Patna Junction par 3 kambal chahiye','गांधी मैदान में पांच कंबल चाहिए','Danapur needs 2 meals',t('I saw several people near Boring Road who need warm clothes. I am unsure how many.','बोरिंग रोड पर कुछ लोगों को गर्म कपड़े चाहिए।')];
 const buttons=[...document.querySelectorAll('.samples button')];
 function select(i){
  clearDraft();$('note').value=examples[i]||'';
  buttons.forEach((btn,j)=>btn.setAttribute('aria-pressed',String(i===j)))
 }
 buttons.forEach((btn,i)=>btn.onclick=()=>select(i));
 select(mode==='text'&&allSteps?(hi?1:0):-1);
 if(!allSteps){
  $('note').placeholder=t('Optional · Describe what happened, or select below','वैकल्पिक · लिखें या नीचे विकल्प चुनें');
  if(mode==='text')$('read').textContent=t('Suggest details','सुझाव देखें');
 }
 $('note').oninput=()=>{
  clearDraft(); buttons.forEach(b=>b.setAttribute('aria-pressed','false'));
  if(/accident|ambulance|injured|crash|बेहोश|हादसा|दुर्घटना|घायल|एक्सीडेंट|खून|चोट|बेहोश|ghayal/i.test($('note').value))urgent()
 };
 $('read').onclick=()=>task($('read'),readDraft,t('Reading…','पढ़ रहे हैं…'));
 attachPicker('area');
 if($('more')){
  const other=$('writeNeed'), tick=$('more').querySelector('input[value="Other assistance"]');
  other.oninput=()=>{
   if(tick.checked!==!!other.value.trim()){tick.checked=!!other.value.trim();$('more').dispatchEvent(new Event('change'))}
  };
  tick.onchange=()=>{if(!tick.checked&&other.value.trim()){tick.checked=true;other.focus()}};
  $('more').onchange=()=>{
   $('kind').value=checkedNeeds()[0]||'';$('qty').value='';destination()
 }}
 $('kind').onchange=()=>{if($('qty'))$('qty').value='';destination()};
 if($('qty'))$('qty').oninput=destination;
 $('submit').onclick=()=>task($('submit'),async()=>{
  const stamp=currentView,body={kind:$('kind').value,area:$('area').value,qty:civic?1:isStock($('kind').value)&&$('qty').value!==''?+$('qty').value:null};
  if(civic){sessionStorage.reportSource??=crypto.randomUUID();body.source=sessionStorage.reportSource}
  if(!civic){body.band=$('band').value;body.consent=$('consent').checked;
   body.needs=checkedNeeds();body.kind=body.needs[0];const custom=$('writeNeed').value.trim();
   body.description=[custom?t('Requested help — ','मदद — ')+custom:'',$('description').value.trim()].filter(Boolean).join('\n');
   if(body.description.length>480)throw Error(t('Shorten the written need or description to fit 480 characters together.','ज़रूरत और विवरण मिलाकर 480 अक्षर तक लिखें।'));
   body.locality=$('locality').value;
   if(body.needs.length>1||!data.areas.includes(body.area))body.qty=null;
   if($('sharePin').checked&&geoPin){body.pin=geoPin;body.sharePin=true}
  }
  if(!body.area)throw Error(t('Choose a report area on the map or in the list.','नक्शे या सूची में क्षेत्र चुनें।'));
  if(body.qty!==null&&(!Number.isSafeInteger(body.qty)||body.qty<1))throw Error(t('Enter a whole number of 1 or more.','कम से कम 1 की पूरी संख्या लिखें।'));
  if(body.qty>data.maxQuantity)throw Error(t('Quantity too large. Use 1,000,000 or fewer per request.','एक अनुरोध में 10 लाख तक की संख्या लिखें।'));
  if(!$('review').hidden&&body.kind){
    const res=await api('new',body);
    if(stamp===currentView)await show(1,res.id)
  }else throw Error(t('Choose a need and review the details before submitting.','क्षेत्र और ज़रूरत चुनें। मात्रा वैकल्पिक है।'))
 });
 if(mode!=='text')media()
}
function clearDraft(){
 message();
 $('review').hidden=false;
 if($('more')){
  $('more').querySelectorAll('input').forEach(e=>{e.checked=e.value==='Other assistance'&&!!$('writeNeed').value.trim()});
 }
 if($('units')){$('units').hidden=true;$('consent').checked=false;$('band').value='Unsure'}
 for(const k of ['area','kind','qty'])if($(k))$(k).value='';
 $('area').dispatchEvent(new Event('change'));
 $('hint').textContent='';$('destination').textContent=''
}
function urgent(){
 $('review').hidden=true;
 $('hint').textContent=t('Possible emergency. Call 112 directly now. This demo cannot dispatch an ambulance or police.','संभावित आपात स्थिति। सीधे 112 पर कॉल करें। यह डेमो एम्बुलेंस या पुलिस नहीं भेज सकता।')
}
function destination(){
 const k=$('kind').value;
 if($('qty')){
  $('units').hidden=!isStock(k);
  $('unitTitle').textContent=label(k)+t(' · units',' · मात्रा');
  const entry=Object.values(data.groups).find(([,items])=>items.includes(k));
  const desk=entry?entry[0]:'';
  $('destination').textContent=!k?'':(k.startsWith('Child')?t('Child in distress? Call 1098 directly. ','संकट में बच्चा? सीधे 1098 पर कॉल करें। '):'')+
    (isStock(k)&&$('qty').value?t('Coordinator checks the nearest eligible team','समीक्षा के बाद निकटतम टीम से अनुरोध'):t('Suggested referral · ','सुझाव · ')+tr(desk))+t(' · simulation only',' · केवल अभ्यास');
  moreNeeds();return
 }
 $('destination').textContent=k?t('Suggested route · ','सुझाया मार्ग · ')+(tr(data.desks[k])||t('Private NGO review','निजी संस्था समीक्षा'))+t(' · simulation',' · अभ्यास'):''
}
function scrubPII(raw){
 let stripped=0;
 let clean=String(raw||'');
 const patterns=[
  /\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b/g,
  /(?:\+?91[\s-]?)?[6-9]\d{9}\b/g,
  /\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b/g,
  /https?:\/\/\S+/gi
 ];
 for(const re of patterns){
  clean=clean.replace(re,()=>{stripped++;return '[redacted]'})
 }
 return {clean,stripped}
}
async function readDraft(){
 const note=$('note');clearDraft();
 const {clean,stripped}=scrubPII(note.value);
 if(stripped){note.value=clean}
 if($('piiStatus')){
  const sent=data.ai?t('sent to Groq','Groq को भेजा गया'):t('kept on this computer','इसी कंप्यूटर पर रखा गया');
  $('piiStatus').innerHTML=`<span class="piiBadge ${stripped?'scrubbed':''}">${icon('lock')} ${stripped?t(`Privacy Shield: removed ${stripped} phone/ID detail${stripped>1?'s':''} · rest ${sent}`,`गोपनीयता सुरक्षा: ${stripped} निजी विवरण हटाए · बाकी ${sent}`):t(`Privacy Shield: no phone or ID found · text ${sent}`,`गोपनीयता सुरक्षा: कोई फ़ोन या आईडी नहीं मिली · लिखा हुआ ${sent}`)}</span>`;
 }
 const r=await api('suggest',{message:clean,ai:true,channel});
 if(!note.isConnected)return;
 if(r.urgent){urgent();return}
 if(!r.kind){
  if(r.area){$('area').value=r.area;$('area').dispatchEvent(new Event('change'))}
  $('hint').textContent=t('Choose what you noticed and search or tap the area. You can leave the count unknown.','ज़रूरत और क्षेत्र चुनें। संख्या बताना ज़रूरी नहीं।');message($('hint').textContent);return
 }
 if(data.hazards.includes(r.kind)!==(channel==='civic')){
  $('hint').textContent=t('Check the report type above. No automatic change between private and public.','ऊपर रिपोर्ट का प्रकार जाँचें। निजी और सार्वजनिक के बीच बदलाव स्वयं करें।');
  $('review').hidden=true;return
 }
 if($('more'))for(const b of $('more').querySelectorAll('input'))b.checked=b.value===r.kind||(b.value==='Other assistance'&&!!$('writeNeed').value.trim());
 $('kind').value=r.kind;$('area').value=r.area||'';$('area').dispatchEvent(new Event('change'));
 if($('qty'))$('qty').value=r.qty||'';
 if(r.band&&$('band')&&[...$('band').options].some(o=>o.value===r.band))$('band').value=r.band;
 destination();
 $('hint').textContent=(r.provider==='groq'?`${t('Sahaara AI','सहारा AI')} · ${r.ms} ms — `:'')+t('Check the suggested need and area. No headcount required.','सिर्फ सुझाव। खाली जानकारी भरें और हर विकल्प जाँचें।')
}
function media(){
 const voice=mode==='voice',enabled=data.models[mode],box=$('media');
 box.innerHTML=`<h3>${voice?t('Record your own description','अपनी आवाज़ में बताएं'):t('Public scene only','केवल सार्वजनिक दृश्य')}</h3>
 <p class="note">${voice?t('Up to 20 seconds. Never record another person. Review the transcript before using it.','अधिकतम 20 सेकंड। किसी और को रिकॉर्ड न करें। लिखे हुए शब्द जाँचें।'):t('Use a fictional, people-free road or waste example. No faces, plates, people in distress or accident victims. Video analysis samples three frames without sound.','सड़क या कचरे का काल्पनिक दृश्य चुनें। व्यक्ति, चेहरा, वाहन नंबर या घायल न दिखाएँ। वीडियो के तीन चित्र बिना आवाज़ देखे जाते हैं।')}</p>
 ${voice?`<label>${t('Spoken language','भाषा')}<select id="spoken"><option value="auto">${t('Auto · mixed speech may miss words','स्वचालित · कुछ शब्द छूट सकते हैं')}</option><option value="hi">हिन्दी</option><option value="en">English</option></select></label><button id="record" class="outline">${icon('mic')}${t('Record voice','रिकॉर्ड करें')}</button>`:''}
 <label>${t('Choose a file · 20 MB max','फ़ाइल चुनें · अधिकतम 20 MB')}<input type="file" id="file" accept="${voice?'audio/*,.webm,.m4a,.ogg,.aac':'image/jpeg,image/png,image/webp,video/mp4,video/webm'}"></label>
 <div id="preview"></div><button id="analyze" disabled>${voice?t('Transcribe locally','स्थानीय लिप्यंतरण'):t('Suggest issue locally','स्थानीय सुझाव')}</button>
 <p class="note">${enabled?t('Local model available. Your file is not saved or forwarded.','स्थानीय मॉडल उपलब्ध है। फ़ाइल सहेजी या आगे नहीं भेजी जाती।'):t('Local model missing. See README and run python fetch_models.py for models, or continue manually.','मॉडल के लिए README देखें और python fetch_models.py चलाएँ। या विवरण खुद भरें।')}</p>`;
 let url,stream,rec,timer,blob,preview;
 const cleanup=()=>{if(url)URL.revokeObjectURL(url);url=null;blob=null;preview=null};
 const stop=()=>{clearTimeout(timer);if(rec?.state==='recording')rec.stop();stream?.getTracks().forEach(x=>x.stop())};
 release=()=>{if(rec)rec.onstop=null;stop();cleanup()};
 let revision=0;
 async function load(file){
  const id=++revision;
  const current=()=>box.isConnected&&revision===id;
  cleanup();clearDraft();message();$('preview').replaceChildren();$('analyze').disabled=true;
  if(voice)$('note').value='';
  function rejectFile(reason){
   if(!current())return;
   cleanup();$('file').value='';$('preview').textContent=reason;$('analyze').disabled=true;
  }
  if(!file)return;
  if(!file.size)return rejectFile(t('This file is empty. Choose a different file.','फ़ाइल खाली है। दूसरी फ़ाइल चुनें।'));
  if(file.size>20*1024*1024){
   const mb=Math.ceil(file.size/1048576*10)/10;
   return rejectFile(t('File size is '+mb+' MB. Choose a file up to 20 MB.','फ़ाइल '+mb+' MB की है। 20 MB तक की फ़ाइल चुनें।'))
  }
  const type=file.type.split(';')[0],name=file.name||'';
  const audio=type.startsWith('audio/')||/\.(webm|m4a|ogg|aac|mp3|wav)$/i.test(name);
  const image=/^image\/(jpeg|png|webp)$/.test(type);
  const video=/^video\/(mp4|webm)$/.test(type);
  if(voice?!audio:!image&&!video){
   const format=type||name.split('.').pop().slice(-12)||t('unknown','अज्ञात');
   return rejectFile(format+' · '+(voice?t('Choose an audio recording such as WAV, MP3 or WebM.','WAV, MP3 या WebM जैसी ऑडियो रिकॉर्डिंग चुनें।'):t('Choose JPG, PNG, WebP, MP4 or WebM.','JPG, PNG, WebP, MP4 या WebM चुनें।')))
  }
  const el=document.createElement(voice?'audio':video?'video':'img');
  el.controls=voice;el.muted=!voice;
  if(!voice)el.className='shield';
  if(el.tagName==='IMG')el.alt=t('Private preview of fictional street scene','काल्पनिक सड़क का निजी पूर्वावलोकन');
  url=URL.createObjectURL(file);
  $('preview').textContent=t('Checking file…','फ़ाइल की जाँच…');
  try{
   let duration;
   if(voice){
    el.src=url;
    const ctx=new AudioContext({sampleRate:16000});
    try{duration=(await ctx.decodeAudioData(await file.arrayBuffer())).duration}finally{await ctx.close()}
   }else if(image){
    el.src=url;await el.decode()
   }else{
    await new Promise((resolve,reject)=>{
     const timer=setTimeout(reject,10000);
     el.onloadeddata=()=>{clearTimeout(timer);resolve()};
     el.onerror=()=>{clearTimeout(timer);reject()};
     el.preload='auto';el.src=url
    });
    if(!el.videoWidth||!el.videoHeight)throw Error();
    duration=el.duration
   }
   if(!current())return;
   if(duration!==undefined){
    if(!Number.isFinite(duration)||duration<0.1)throw Error();
    if(duration>(voice&&!name?20.5:20)){
     const seconds=Math.ceil(duration*10)/10;
     return rejectFile(t('This clip is '+seconds+' seconds long. Trim it to 20 seconds or less.','यह क्लिप '+seconds+' सेकंड की है। इसे 20 सेकंड या कम करें।'))
    }
   }
  }catch{
   const kind=voice?t('audio','ऑडियो'):image?t('image','चित्र'):t('video','वीडियो');
   return rejectFile(t('Cannot read this '+kind+'. The file may be damaged or unsupported. Try another file.','यह '+kind+' नहीं खुला। फ़ाइल खराब या असमर्थित हो सकती है। दूसरी फ़ाइल चुनें।'))
  }
  blob=file;preview=el;$('preview').replaceChildren(el);
  if(!voice){
   const safe=document.createElement('button');safe.className='outline';safe.id='reveal';
   safe.textContent=t('I checked it contains no people or identifiers','मैंने जाँचा है कि कोई व्यक्ति या पहचान नहीं है');
   safe.onclick=()=>{preview.className='';preview.controls=video;safe.remove();$('analyze').disabled=!enabled};
   $('preview').append(safe)
  }else $('analyze').disabled=!enabled
 }
 $('file').onchange=e=>load(e.target.files[0]);
 if(!voice){
  const tools=document.createElement('div');tools.className='actions';
  const sample=document.createElement('button');sample.className='outline';sample.id='sample';
  sample.textContent=t('Try a generated street scene','काल्पनिक सड़क का चित्र देखें');
  sample.onclick=async()=>{
    const r=await fetch('/sample-street.png');
    if(!r.ok)throw Error(t('Sample unavailable','उदाहरण उपलब्ध नहीं'));
    const example=await r.blob();
    if(!box.isConnected)return;
    $('file').value='';await load(example);$('reveal')?.click()
  };
  const alternative=document.createElement('button');
  const write=document.createElement('button');write.className='outline';write.id='writeInstead';
  write.textContent=t('Describe privately in text','निजी संदेश लिखें');
  write.onclick=()=>{channel='private';mode='text';report();$('note').value='';clearDraft();$('note').focus()};
  tools.append(sample,write);box.prepend(tools);
 }

 if(voice)$('spoken').value=hi?'hi':'en';
 if(voice)$('record').onclick=async()=>{
  const b=$('record');
  if(rec?.state==='recording'){stop();return}
  b.disabled=true;
  try{
   if(!window.MediaRecorder||!navigator.mediaDevices)throw Error('unsupported');
   stream=await navigator.mediaDevices.getUserMedia({audio:true});
   if(!b.isConnected){stop();return}
   rec=new MediaRecorder(stream);const chunks=[];
   rec.ondataavailable=e=>chunks.push(e.data);
   rec.onstop=()=>{stop();if(!b.isConnected)return;load(new Blob(chunks,{type:rec.mimeType.split(';')[0]}));b.textContent=t('Record again','फिर रिकॉर्ड करें');$('file').disabled=false};
   clearDraft();$('note').value='';rec.start();b.textContent=t('Stop recording','रोकें');$('file').disabled=true;$('analyze').disabled=true;timer=setTimeout(stop,20000)
  }catch{stop();message(t('Recording unavailable. Choose audio or type a message.','रिकॉर्डिंग उपलब्ध नहीं। ऑडियो चुनें या लिखें।'))}
  finally{b.disabled=false}
 };
 $('analyze').onclick=()=>task($('analyze'),async()=>{
  clearDraft();
  if(voice){
    $('note').value='';
    const lang=$('spoken').value;
    const ctx=new AudioContext({sampleRate:16000});
    let audio;
    try{audio=await ctx.decodeAudioData(await blob.arrayBuffer())}finally{await ctx.close()}
    if(audio.duration>20.5||audio.duration<.1)throw Error(t('Choose up to 20 seconds.','20 सेकंड तक का ऑडियो चुनें।'));
    const pcm=Int16Array.from(audio.getChannelData(0).subarray(0,320000),v=>Math.max(-1,Math.min(1,v))*32767);
    const out=await api('voice',pcm.buffer,lang);
    if(!box.isConnected)return;
    $('note').value=out.text;
    $('note').scrollIntoView({block:'center'});
    $('hint').textContent=out.text?t('Correct missing words or try another language with this recording. Then read the transcript.','पाठ की गलतियाँ सुधारें, फिर पढ़ें।'):t('No clear speech. Please type.','आवाज़ स्पष्ट नहीं। लिखें।');
    if(/accident|ambulance|injured|crash|घायल|दुर्घटना|एक्सीडेंट/i.test(out.text))urgent()
  }else{
    const bytes=await frames(preview);
    const out=await api('vision',bytes);if(!box.isConnected)return;
    $('kind').value=out.kind||'';destination();
    $('hint').textContent=out.kind?t('CLIP suggestion only. Verify the issue and choose a broad area.','सिर्फ CLIP सुझाव। समस्या जाँचें और क्षेत्र चुनें।'):t('No clear match. Select the issue manually or leave it unreported.','स्पष्ट मिलान नहीं। स्वयं चुनें या रिपोर्ट न करें।')
  }
 },t('Analysing on this device…','इसी उपकरण पर जाँच जारी…'))
}
async function frames(el){
 const wait=event=>new Promise((resolve,reject)=>{
  const timeout=setTimeout(()=>reject(Error(t('Cannot decode file.','फ़ाइल नहीं खुली।'))),6000);
  el.addEventListener(event,()=>{clearTimeout(timeout);resolve()},{once:true})
 });
 const video=el.tagName==='VIDEO';
 if(video){
  el.pause();
  if(el.readyState<2)await wait('loadeddata');
  if(!Number.isFinite(el.duration)||el.duration>20)throw Error(t('Use video under 20 seconds.','20 सेकंड तक का वीडियो लें।'))
 }else await el.decode();
 const canvas=document.createElement('canvas');canvas.width=canvas.height=224;
 const ctx=canvas.getContext('2d',{willReadFrequently:true});
 const times=video?[.15,.5,.85]:[0],raw=new Uint8Array(150528*times.length);
 let index=0;
 for(const f of times){
  if(video){const ready=wait('seeked');el.currentTime=f*el.duration;await ready}
  ctx.drawImage(el,0,0,224,224);
  const rgba=ctx.getImageData(0,0,224,224).data;
  for(let i=0;i<rgba.length;i++)if(i%4!==3)raw[index++]=rgba[i]
 }
 return raw.buffer
}

const lockButton=()=>`<button class="outline" data-lock onclick="lock()">${icon('lock')}${t('Clear &amp; lock','साफ़ करके बंद करें')}</button>`;
function getSavedCodes(){
 try{return JSON.parse(localStorage.getItem('sahaara_saved_codes')||'[]')}catch{return []}
}
function saveLocalCode(code){
 if(!code)return;
 try{
  const list=[code,...getSavedCodes().filter(x=>x!==code)].slice(0,5);
  localStorage.setItem('sahaara_saved_codes',JSON.stringify(list));
 }catch{}
}
function tracking(ticket){
 const saved=getSavedCodes();
 $('panel').innerHTML=`<article><small>${t('Private tracking','निजी स्थिति')}</small>
 <h2>${ticket?t('Report saved','रिपोर्ट सहेजी गई'):t('Check progress','प्रगति देखें')}</h2>
 <p>${t('Save your code privately before leaving this screen. Anyone with the code can check status.','यहाँ से जाने से पहले कोड सुरक्षित रखें। कोड से कोई भी स्थिति देख सकता है।')}</p>
 <label>${t('Tracking code','ट्रैकिंग कोड')}<input autocomplete="off" spellcheck="false" id="code" placeholder="${t('e.g. SAH-842-K9','जैसे SAH-842-K9')}"></label>
 ${saved.length?`<div class="tags" style="margin-bottom:10px"><span class="note">${t('Saved on this browser:','इस ब्राउज़र में सहेजे कोड:')}</span>${saved.map(sc=>`<button type="button" class="outline savedCodeBtn" data-saved="${esc(sc)}">${esc(sc.replace(/^offer-/,'').slice(0,10))}…</button>`).join('')}</div>`:''}
 <div class="actions"><button class="outline" id="copyCode">${t('Copy code','कोड कॉपी करें')}</button><span role="status" id="copied"></span><button id="track">${t('Check status','स्थिति देखें')}</button>${lockButton()}</div>
 <div id="progress" role="status"></div></article>`;
 $('code').value=ticket;
 const syncTrackBtns=()=>{
  const hasCode=$('code').value.trim().length>0;
  $('copyCode').disabled=!hasCode;
  $('track').disabled=!hasCode;
  const lb=$('panel').querySelector('[data-lock]');
  if(lb)lb.disabled=!hasCode&&!getSavedCodes().length;
 };
 $('code').oninput=()=>{$('copied').textContent='';$('progress').replaceChildren();syncTrackBtns()};
 for(const sb of $('panel').querySelectorAll('.savedCodeBtn')){
  sb.onclick=()=>{$('code').value=sb.dataset.saved;syncTrackBtns();task($('track'),track)};
 }
 $('copyCode').onclick=async()=>{
  const input=$('code'),code=input.value.trim(),feedback=$('copied');
  if(!code){input.focus();feedback.textContent=t('Enter a code first.','पहले कोड डालें।');return}
  try{
   await navigator.clipboard.writeText(code);
   if(input.value.trim()===code)feedback.textContent=t('Copied','कॉपी हुआ')
  }catch{input.select();feedback.textContent=t('Code selected. Use Copy on your device.','कोड चुना गया। अपने उपकरण से कॉपी करें।')}
 };
 $('track').onclick=()=>task($('track'),track);
 syncTrackBtns();
 if(ticket)track()
}
async function track(){
 const box=$('progress'),code=$('code').value.trim();
 box.replaceChildren();
 const c=await api('track',{id:code});
 if(!box.isConnected||$('code').value.trim()!==code)return;
 const civic=data.hazards.includes(c.kind);
 const path=c.offer?[...(c.qty>data.bulkThreshold?['Verify quantity']:[]),'Review',c.status==='Declined'?'Declined':'Accepted',...(c.status==='Delivered'?['Delivered']:[])]:['Review',civic?'Published':Object.hasOwn(c,'target')?'Invited':c.qty==null?'Referred':'Reserved','Acknowledged','Resolved'];
 const position=path.indexOf(c.status);
 const impactBanner=c.status==='Delivered'?`<div class="impactBanner">${icon('check')} ${esc(c.deliveredNote||t('Distributed locally · Zero-PII verified','स्थानीय वितरण पूर्ण · बिना पहचान सत्यापित'))}</div>`:'';
 const handoffBlock=c.offer&&c.bagTag?`<div class="receiptCard">
  <small>${t('Anonymous Handoff Receipt','गुमनाम हस्तांतरण रसीद')}</small>
  <div class="receiptGrid">
   <div class="receiptItem"><small>${t('Bag Tag (write on bag)','बैग टैग')}</small><b>${esc(c.bagTag)}</b></div>
   <div class="receiptItem"><small>${t('Handoff Mode','तरीका')}</small><b>${c.handoffMode==='relay'?t('Landmark Relay','लैंडमार्क रिले'):t('Drop-off Box','ड्रॉप-ऑफ़ बॉक्स')}</b></div>
   <div class="receiptItem"><small>${t('Time Window','समय')}</small><b>${esc(c.handoffWindow||'Today 6:00–8:00 PM')}</b></div>
   ${c.relayPin?`<div class="receiptItem"><small>${t('Handshake PIN','हैंडशेक पिन')}</small><b>${esc(c.relayPin)}</b></div>`:''}
  </div>
  <div class="actions">
   <button type="button" class="outline" id="downloadReceipt">${t('Save receipt (.txt)','रसीद डाउनलोड करें (.txt)')}</button>
   <label class="tick" style="margin:0"><input type="checkbox" id="rememberLocal" ${getSavedCodes().includes(code)?'checked':''}> ${t('Remember on this browser','इस ब्राउज़र में सहेजें')}</label>
  </div>
 </div>`:`<div class="actions" style="margin-top:10px">
  <button type="button" class="outline" id="downloadReceipt">${t('Save receipt (.txt)','रसीद डाउनलोड करें (.txt)')}</button>
  <label class="tick" style="margin:0"><input type="checkbox" id="rememberLocal" ${getSavedCodes().includes(code)?'checked':''}> ${t('Remember on this browser','इस ब्राउज़र में सहेजें')}</label>
 </div>`;
 box.innerHTML=`<section style="margin-top:18px"><div class="line"><h3>${c.offer?t('Offer · ','दान · '):''}${civic||c.qty==null?'':esc(c.qty)+' × '}${label(c.kind)} · ${label(c.area)}</h3>${c.offer?`<p>${c.pickup?t('Landmark / hub · ','केंद्र / क्षेत्र · ')+label(c.pickup):t('Community Drop-Off Box','सामुदायिक ड्रॉप-ऑफ़ बॉक्स')}</p>`:''}${pill(label(c.status))}</div>
 ${impactBanner}${handoffBlock}
 ${c.recipient?'<p>'+t('Accepted for demo team · ','काल्पनिक संस्था · ')+esc(c.recipient)+'</p>':''}${ngoStatus(c)}${extraSummary(c)}<div class="steps">${path.map((a,j)=>`<span class="${j<=position?'done':''}">${label(a)}</span>`).join('')}</div>
 ${c.desk?`<p>${t('Simulated destination','काल्पनिक संस्था')} · ${label(c.desk)}</p>`:''}
 <p>${c.status==='Verify quantity'?t('Bulk offer received. A demo NGO must check the quantity before acceptance.','बड़ा दान मिला। स्वीकृति से पहले काल्पनिक संस्था मात्रा जाँचेगी।'):c.status==='Review'?t('Waiting for a coordinator to review.','समन्वयक की समीक्षा का इंतज़ार है।'):t('Simulation only. No real assistance was sent.','केवल अभ्यास। वास्तविक सहायता नहीं भेजी गई।')}</p></section>`;
 if($('downloadReceipt'))$('downloadReceipt').onclick=()=>{
  const lines=[
   'SAHAARA (सहारा) · ANONYMOUS RECEIPT (DEMO)',
   `Tracking Code: ${code}`,
   `Type: ${c.offer?'Donation Offer':'Support / Hazard Report'}`,
   `Item / Issue: ${c.qty!=null?c.qty+' x ':''}${c.kind}`,
   `Area: ${c.area}`,
   c.bagTag?`Bag Tag: ${c.bagTag}`:'',
   c.handoffMode?`Handoff: ${c.handoffMode} (${c.handoffWindow||''})`:'',
   c.relayPin?`Handshake PIN: ${c.relayPin}`:'',
   `Status: ${c.status}`
  ].filter(Boolean).join('\n');
  const blob=new Blob([lines],{type:'text/plain;charset=utf-8'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=`sahaara-${code.slice(0,10)}.txt`;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1500);
 };
 if($('rememberLocal'))$('rememberLocal').onchange=e=>{
  if(e.target.checked)saveLocalCode(code);
  else{try{localStorage.setItem('sahaara_saved_codes',JSON.stringify(getSavedCodes().filter(x=>x!==code)))}catch{}}
 };
 if(c.consent&&c.question&&c.status!=='Checking'){
  box.insertAdjacentHTML('beforeend',`<section>${t('The simulated desk asks how many people or animals you saw. An estimate is enough.','कितने लोग या पशु दिखे? अनुमान पर्याप्त है।')}${bandInput('answerBand',c.band)}<button id="answer">${t('Reply privately','निजी उत्तर दें')}</button></section>`);
  $('answer').onclick=()=>task($('answer'),async()=>{await api('answer',{id:code,band:$('answerBand').value});if(box.isConnected)await track()})
 }
 if(c.consent&&c.status!=='Resolved'&&!c.question)box.insertAdjacentHTML('beforeend',`<p>${t('Private follow-up enabled. Check here again for questions.','निजी सवालों के लिए यहाँ फिर देखें।')}</p>`);
 if(c.consent&&c.status==='Resolved'){
  box.insertAdjacentHTML('beforeend',`<section id="outcome">${t('The desk marked this resolved. Is help still needed?','केंद्र ने काम पूरा बताया। अभी मदद चाहिए?')}${c.outcome?label(c.outcome):''}</section>`);
  if(!c.outcome)for(const outcome of ['Help received','Still needed','Unsure']){
   const btn=document.createElement('button');btn.textContent=tr(outcome);$('outcome').append(btn);
   btn.onclick=()=>task(btn,async()=>{await api('feedback',{id:code,outcome});if(box.isConnected)await track()})
  }
 }
 attachChat(box,c,false);
}
function donate(){
 let handoffMode='dropoff';
 $('panel').innerHTML=`<article><small>${t('Zero-PII Anonymous Donation','बिना पहचान गुमनाम दान')}</small><h2>${t('What would you like to give?','आप क्या देना चाहेंगे?')}</h2>
 <p>${t('No names, phones, or home addresses. Choose a Community Drop-Off Box or a public Landmark Relay window and save your Bag Tag receipt.','नाम, फ़ोन या घर का पता नहीं। सामुदायिक ड्रॉप-ऑफ़ बॉक्स या सार्वजनिक लैंडमार्क रिले चुनें और बैग टैग रसीद सहेजें।')}</p>
 <label>${t('Supplies','सामग्री')}<select id="supply"><option value="Blankets">${label('Blankets')}</option><option value="Meals">${t('Surplus meals','बचा भोजन')}</option><option value="Warm clothing">${t('Warm clothing','गर्म कपड़े')}</option><option value="Other supplies">${t('Other supplies','अन्य सामग्री')}</option></select></label>
 <label>${t('Describe the items','सामग्री का विवरण')}<textarea id="offerNote" maxlength="200" rows="2" placeholder="${t('Items only. No names, addresses or contact details.','केवल सामान लिखें। नाम, पता या फ़ोन नहीं।')}"></textarea></label>
 <label><span id="unit"></span><input type="number" min="1" step="1" id="amount" aria-describedby="bulkHint amountError" value="1"></label>
 <p class="note" id="offerHint"></p>
 <p class="note" id="bulkHint">${t('Above '+data.bulkThreshold+', a demo NGO must verify the quantity before accepting.','अगर मात्रा '+data.bulkThreshold+' से अधिक हो तो स्वीकृति से पहले काल्पनिक संस्था इसकी पुष्टि करेगी।')}</p>
 <span role="alert" id="amountError"></span>
 <label style="margin-top:12px">${t('Anonymous handoff method','गुमनाम हस्तांतरण का तरीका')}</label>
 <div class="handoffModes" role="group" aria-label="${t('Handoff method','हस्तांतरण का तरीका')}">
  <button type="button" id="modeDropoff" class="on" aria-pressed="true"><b>${t('Drop-Off Box','ड्रॉप-ऑफ़ बॉक्स')}</b><span>${t('Drop tagged bag at a hub locker during a 2-hr window.','2 घंटे के समय में केंद्र पर बैग टैग लगाकर छोड़ें।')}</span></button>
  <button type="button" id="modeRelay" aria-pressed="false"><b>${t('Landmark Relay','लैंडमार्क रिले')}</b><span>${t('Volunteer meets at a public landmark using a 4-digit PIN.','सार्वजनिक जगह पर 4-अंकीय पिन से स्वयंसेवक को दें।')}</span></button>
 </div>
 <div class="fields">
  <label><span id="hubLabel">${t('Drop-off hub area','ड्रॉप-ऑफ़ केंद्र')}</span><select id="pickup"><option value="">${t('Auto-assign nearest hub','निकटतम केंद्र स्वतः चुनें')}</option>${data.areas.map(a=>`<option value="${esc(a)}">${label(a)}</option>`).join('')}</select></label>
  <label>${t('Time window','समय स्लॉट')}<select id="handoffWindow"></select></label>
 </div>
 <button id="offer">${t('Generate Bag Tag & Submit','बैग टैग बनाएँ और भेजें')}</button></article>`;
 const units={'Blankets':t('How many blankets?','कितने कंबल?'),'Meals':t('How many people can this feed?','कितने लोगों का भोजन है?'),'Warm clothing':t('How many garments?','कितने कपड़े?'),'Other supplies':t('How many items or packs?','कितने सामान या पैकेट?')};
 function syncWindows(){
  const list=handoffMode==='dropoff'
   ?[t('Today · 6:00–8:00 PM','आज · शाम 6–8 बजे'),t('Tonight · 8:00–10:00 PM','आज रात · 8–10 बजे'),t('Tomorrow · 8:00–10:00 AM','कल · सुबह 8–10 बजे')]
   :[t('Today · 7:00–7:30 PM','आज · शाम 7:00–7:30'),t('Tomorrow · 7:30–8:00 AM','कल · सुबह 7:30–8:00')];
  $('handoffWindow').innerHTML=list.map(w=>`<option value="${esc(w)}">${esc(w)}</option>`).join('');
  $('hubLabel').textContent=handoffMode==='dropoff'?t('Drop-off hub area','ड्रॉप-ऑफ़ केंद्र'):t('Public landmark area','सार्वजनिक लैंडमार्क क्षेत्र');
 }
 $('modeDropoff').onclick=()=>{handoffMode='dropoff';$('modeDropoff').className='on';$('modeDropoff').setAttribute('aria-pressed','true');$('modeRelay').className='';$('modeRelay').setAttribute('aria-pressed','false');syncWindows()};
 $('modeRelay').onclick=()=>{handoffMode='relay';$('modeRelay').className='on';$('modeRelay').setAttribute('aria-pressed','true');$('modeDropoff').className='';$('modeDropoff').setAttribute('aria-pressed','false');syncWindows()};
 syncWindows();
 if(donateHubPreset&&data.areas.includes(donateHubPreset)){$('pickup').value=donateHubPreset;donateHubPreset=''}
 function unit(){
  const k=$('supply').value;
  $('unit').textContent=units[k];
  $('offerHint').textContent=k==='Other supplies'||k==='Warm clothing'?t('Describe the items for manual review. These do not change food or blanket stock.','समीक्षा के लिए विवरण लिखें। इससे कंबल या भोजन का स्टॉक नहीं बदलता।'):t('Enter a whole number, at least 1.','कम से कम 1 की पूरी संख्या लिखें।')
 }
 const amount=$('amount');
 amount.oninput=()=>{$('amountError').textContent='';amount.removeAttribute('aria-invalid')};
 $('supply').onchange=()=>{unit();amount.value='';amount.oninput()};unit();
 attachPicker('pickup');
 $('offer').onclick=()=>task($('offer'),async()=>{
  const stamp=currentView;
  const qty=amount.valueAsNumber;
  if(!Number.isSafeInteger(qty)||qty<1||qty>data.maxQuantity){
   $('amountError').textContent=qty>data.maxQuantity?t('Quantity too large. Split it into offers of 1,000,000 or fewer.','मात्रा बहुत बड़ी है। इसे छोटे भागों में बाँटें।'):t('Enter a whole number of at least 1.','कम से कम 1 की पूरी संख्या लिखें।');
   amount.setAttribute('aria-invalid','true');amount.focus();amount.scrollIntoView({block:'center'});return
  }
  const d=await api('offer',{kind:$('supply').value,note:$('offerNote').value.trim(),qty,pickup:$('pickup').value,handoffMode,handoffWindow:$('handoffWindow').value});
  if(currentView===stamp)await show(1,d.id)
 })
}
function coordinator(){
 $('panel').innerHTML=`<article><small>${icon('lock')} ${t('Coordinator access','समन्वयक प्रवेश')}</small>
 <label>${t('Desk key','डेस्क कुंजी')}<input type="password" id="key" autocomplete="off"></label>
 <div class="actions"><button id="load">${t('Load cases','अनुरोध देखें')}</button><button class="outline" id="seedDemo">${t('Load sample cases','उदाहरण मामले देखें')}</button>${lockButton()}</div>
 <details><summary>${t('Where is my key?','कुंजी कहाँ है?')}</summary>${t('The demo host sets SAHAARA_DESK_KEY or gets a temporary key in the launch terminal. Keep the key private and out of recordings.','संचालक SAHAARA_DESK_KEY तय कर सकते हैं या टर्मिनल की अस्थायी कुंजी लें। कुंजी निजी रखें।')}</details></article>
 <article id="queue" hidden><div id="metrics"></div><div id="clusters"></div><div id="cases"></div><div id="acceptedQueue"></div></article>`;
 $('rail').innerHTML=`<article id="deskIntro"><small>${t('Coordinator preview','डेस्क का उदाहरण')}</small><h2>${t('Review a request','अनुरोध की समीक्षा')}</h2><p>${t('Check private cases, review supply offers and flag shortages. Invite one team at a time. Or click Load sample cases to explore realistic workflows immediately.','निजी अनुरोध और दान जाँचें। कमी दर्ज करें और एक बार में एक संस्था को बुलाएँ। तुरंत देखने के लिए उदाहरण मामले लोड करें।')}</p><section><b>${t('Example · Winter clothing','उदाहरण · गर्म कपड़े')}</b><p>${t('If a team declines, invite the next one. Keep the request open until someone accepts.','मना करने पर अगली संस्था से पूछें। तब तक अनुरोध खुला रखें।')}</p></section></article>`
 $('key').value=key;
 $('load').onclick=()=>task($('load'),desk);
 $('seedDemo').onclick=()=>task($('seedDemo'),async()=>{key=$('key').value;await api('seedDemo');await desk()});
 if(key)return desk()
}
function proof(c){
 const sam=c.engine==='SAM local verified';
 const fn=data.hazards.includes(c.kind)?'Route':c.qty==null||Object.hasOwn(c,'target')?'Refer':'Match';
 return `<div class="proof"><b>${sam?t('Local container check · ','स्थानीय कंटेनर जाँच · ')+fn+' ✓':t('Local simulation · Verified','स्थानीय अभ्यास · जाँचा गया')}</b>
 · ${label(c.desk)} ${c.km!=null?' · '+esc(c.km)+' km':''}
 <div>${sam?t('Verified locally against civic routing rules.','नागरिक नियमों से स्थानीय जाँच पूर्ण।'):t('Local simulation only','सिर्फ स्थानीय अभ्यास')}</div></div>`
}
async function desk(){
 const stamp=currentView;
 key=$('key').value;
 $('queue').hidden=true;
 $('cases').replaceChildren();$('clusters')?.replaceChildren();$('acceptedQueue')?.replaceChildren();$('history')?.remove();
 let rows,history,inventory,acceptedOffers;
 try{[rows,history,inventory,acceptedOffers,data]=await Promise.all([api('desk'),api('history'),api('inventory'),api('acceptedOffers'),api('public',{city:town||'Patna'})])}
 catch(err){key='';throw err}
 if(stamp!==currentView)return;
 $('queue').hidden=false;$('deskIntro')?.remove();
 const pending=rows.filter(c=>['Review','Checking'].includes(c.status)&&!c.offer);
 const shortage=c=>c.qty!=null&&data.kinds.includes(c.kind)&&!c.offer&&c.status==='Review'&&!inventory.some(p=>p.kind===c.kind&&p.stock>=c.qty);
 const stats=[[t('In review','समीक्षा'),pending.length],[t('Offers','दान'),rows.filter(c=>c.offer).length],[t('Assigned','आवंटित'),rows.filter(c=>!['Checking','Review'].includes(c.status)).length],[t('Shortages','कमी'),pending.filter(shortage).length]];
 $('metrics').innerHTML=`<h2>${t('Open cases','खुले अनुरोध')}</h2><div class="metrics">${stats.map(([l,n])=>`<div><b>${n}</b>${l}</div>`).join('')}</div>`;
 $('rail').insertAdjacentHTML('afterbegin',`<article id="history"><small>${t('Decision log · Desk only','निर्णय रिकॉर्ड · निजी')}</small><h2>${t('Recent decisions','हाल के निर्णय')}</h2>
 <p>${t('Last five local triage decisions.','पिछले पाँच स्थानीय निर्णय।')}</p>
 ${history.slice(0,5).map(c=>`<section>${label(c.kind)} · ${label(c.status)}${proof(c)}</section>`).join('')||t('No decisions yet.','अभी कोई निर्णय नहीं।')}</article>`);
 const routed=[...new Set(rows.map(c=>c.desk).filter(Boolean))];
 if(routed.length){
   const filter=document.createElement('label');
   filter.innerHTML=t('View simulated inbox','काल्पनिक इनबॉक्स देखें')+
    '<select id="inbox"><option value="">'+t('All open cases','सभी खुले अनुरोध')+'</option>'+opt(routed)+'</select>';
   $('metrics').append(filter);
   $('inbox').onchange=e=>[...$('cases').children].forEach((card,index)=>{
      card.hidden=!!e.target.value&&rows[index].desk!==e.target.value
   })
 }
 if(!rows.length)$('cases').textContent=t('No open cases.','कोई खुला अनुरोध नहीं।');
 const clusterMap=new Map();
 for(const c of rows){
  if(!c.offer&&c.status==='Review'){
   const k=c.area+'|'+c.kind;
   if(!clusterMap.has(k))clusterMap.set(k,[]);
   clusterMap.get(k).push(c);
  }
 }
 for(const [ck,group] of clusterMap){
  if(group.length<2)continue;
  const [cArea,cKind]=ck.split('|');
  const totalQty=group.every(x=>x.qty!=null)?group.reduce((s,x)=>s+x.qty,0):null;
  const box=document.createElement('section');
  box.className='clusterCard';
  box.innerHTML=`<div class="line"><small>${t('Duplicate cluster detected','मिलते-जुलते अनुरोधों का समूह')}</small>${pill(group.length+' '+t('reports','रिपोर्ट'),true)}</div>
  <h3>${label(cKind)} · ${label(cArea)}${totalQty!=null?' · '+totalQty+' ×':''}</h3>
  <p class="note">${t('Combine these matching sightings into one dispatch so teams are not sent twice.','इन मिलती-जुलती रिपोर्टों को एक साथ जोड़ें ताकि एक ही जगह दो बार दल न जाए।')}</p>
  <div class="actions"><button type="button" class="outline briefBtn">${t('AI Dispatch Brief','AI संक्षिप्त विवरण')}</button><button type="button" class="mergeBtn">${t('Merge & Keep Primary','एक साथ जोड़ें')}</button></div>
  <div class="clusterBriefSlot"></div>`;
  box.querySelector('.briefBtn').onclick=()=>task(box.querySelector('.briefBtn'),async()=>{
   const res=await api('clusterBrief',{area:cArea,kind:cKind,count:group.length,totalQty,lang:hi?'hi':'en'});
   box.querySelector('.clusterBriefSlot').innerHTML=`<p class="clusterBrief"><strong>${esc(res.provider==='groq'?`${t('Sahaara AI','सहारा AI')} · ${res.ms} ms`:t('Local brief','स्थानीय विवरण'))}:</strong> ${esc(res.brief)}</p>`;
  });
  box.querySelector('.mergeBtn').onclick=()=>task(box.querySelector('.mergeBtn'),async()=>{
   await api('mergeCluster',{area:cArea,kind:cKind});
   if(stamp===currentView)await desk();
  });
  $('clusters').append(box);
 }
 if(acceptedOffers.length&&$('acceptedQueue')){
  $('acceptedQueue').innerHTML=`<h3 style="margin-top:20px">${t('Accepted offers · Ready for Blind Impact','स्वीकृत दान · वितरण के लिए तैयार')}</h3>`;
  for(const ao of acceptedOffers){
   const card=document.createElement('section');
   card.innerHTML=`<div class="line"><b>${esc(ao.qty)} × ${label(ao.kind)} · ${label(ao.pickup||ao.area)}</b>${pill(label(ao.status))}</div>
   <p class="note">${ao.bagTag?t('Bag Tag','बैग टैग')+': '+esc(ao.bagTag)+' · ':''}${esc(ao.handoffWindow||'')}</p>
   <button type="button" class="outline deliverBtn">${t('Mark Delivered (Blind Impact)','वितरित चिह्नित करें')} ✓</button>`;
   card.querySelector('.deliverBtn').onclick=()=>task(card.querySelector('.deliverBtn'),async()=>{
    await api('deliverOffer',{id:ao.id});
    if(stamp===currentView)await desk();
   });
   $('acceptedQueue').append(card);
  }
 }
 for(const c of rows){
  const s=document.createElement('section');
  const civic=data.hazards.includes(c.kind);
  const partner=inventory.find(p=>p.id===c.partner);
  const capacity=inventory.filter(p=>p.kind===c.kind);
  const night=[0,1,2,3,4,5,18,19,20,21,22,23].includes(new Date(Date.now()+19800000).getUTCHours());
  const outreach=night&&!c.offer&&['Shelter beds','Welfare check','Blankets'].includes(c.kind)&&c.status==='Review';
  const type=c.offer?t('Donation','दान'):civic?t('Public hazard','सार्वजनिक समस्या'):t('Private request','निजी अनुरोध');
  s.innerHTML=`<div class="line"><small>${type} · ${c.id.replace(/^offer-/,'').startsWith('demo-')?t('Sample','उदाहरण'):esc(c.id.replace(/^offer-/,'').slice(0,5))}</small>${pill(label(c.status),c.status==='Review')}</div>
  <h3>${civic||c.qty==null?'':esc(c.qty)+' × '}${label(c.kind)} · ${label(c.area)}</h3>${c.offer?`<p>${c.pickup?t('Landmark / hub · ','केंद्र / क्षेत्र · ')+label(c.pickup):t('Community Drop-Off Box','सामुदायिक ड्रॉप-ऑफ़ बॉक्स')}${c.bagTag?' · '+esc(c.bagTag):''}${c.handoffWindow?' · '+esc(c.handoffWindow):''}${c.relayPin?' · PIN '+esc(c.relayPin):''}</p>`:''}
  ${ngoStatus(c)}${c.sightings!=null?`<p>${t('Reporting sessions in 30 minutes','30 मिनट में रिपोर्ट सत्र')} · ${c.sightings}</p>${c.kind==='Felt shaking'?t('Two sessions required','दो सत्र ज़रूरी'):t('If only one, verify against current weather for ','एक रिपोर्ट पर मौसम से जाँचें · ')+label(c.weatherCity)}`:''}
  ${extraSummary(c)}${c.engine?proof(c):''}
  ${c.band?`<p>${t('Group size','समूह')} · ${label(c.band)} ${c.question?t(' · Awaiting reply',' · उत्तर की प्रतीक्षा'):''} ${c.outcome?label(c.outcome):''}</p>`:''}
  ${c.qty==null?pill(t('Assessment only · No stock deduction','केवल आकलन · कोई कटौती नहीं')):''}
  ${outreach?pill(t('Nighttime · Check winter needs','रात्रि · सर्दी की ज़रूरत जाँचें'),true):''}
  ${c.status==='Checking'?`<p class="alertline">${t('On hold. Check the details independently before returning to review.','रोक दिया है। समीक्षा से पहले जानकारी की स्वतंत्र जाँच करें।')}</p>`:''}
  ${c.flag?`<p class="alertline">${t('Similar report within 30 minutes. This could be a separate need. Check before acting.','30 मिनट में मिलती-जुलती रिपोर्ट। पहले जाँचें।')}</p>`:''}
  ${c.offer?`<p>${esc(c.note)}</p>${c.requestedBy?'<b>'+t('Requested by · ','माँग · ')+esc(c.requestedBy)+'</b>':''}<p>${label(c.reason||'')} · ${partner?label(partner.name)+' · '+partner.stock+' → '+(partner.stock+c.qty)+' '+t('if accepted','स्वीकार होने पर'):t('Coordinator review only. No stock change.','समन्वयक समीक्षा। स्टॉक नहीं बदलेगा।')}</p>`:''}
  ${c.status==='Review'&&!c.offer?`<p>${civic?t('Simulate routing to ','काल्पनिक विभाग · ')+label(data.desks[c.kind]):t('Invite one fictional team at a time.','एक बार में एक काल्पनिक संस्था।')}</p>`:''}
  ${shortage(c)?pill(t('Pilot stock insufficient · NGO requests remain available','एक केंद्र में पर्याप्त स्टॉक नहीं'),true):''}
  <div class="actions"></div>`;
  if(c.qty!=null&&!civic&&!c.offer&&c.status==='Review'){
   const explain=document.createElement('p');
   explain.className='note';
   explain.textContent=t('Full quantity first, then nearest area. ','पहले पूरी मात्रा, फिर निकटतम क्षेत्र। ')+capacity.map(p=>
     tr(p.name)+(p.stock<c.qty?t(' short by ',' कमी ')+(c.qty-p.stock):t(' can cover',' पर्याप्त'))).join(' · ');
   s.querySelector('.actions').before(explain);explain.hidden=true
  }
  const actions=c.offer?[c.status==='Verify quantity'?['verifyOffer',t('Simulate NGO quantity check','संस्था द्वारा मात्रा की जाँच का अभ्यास')]:['credit',t('Accept offer','दान स्वीकारें')],['decline',t('Decline','अस्वीकार')]]:
   c.status==='Invited'?[['take',t('NGO accepts','संस्था ने स्वीकारा')],['pass',t('Decline & try next','अगली संस्था चुनें')]]:
   c.status==='Needs coordinator'?[]:
   c.status==='Checking'?[['resume',t('Return to review','समीक्षा में लौटाएँ')],['dismiss',t('Dismiss','खारिज करें')]]:
   c.status==='Review'?[civic?['publish',t('Verify & publish','जाँचकर प्रकाशित करें')]:['invite',t('Request nearest NGO','निकटतम संस्था से अनुरोध करें')],['hold',t('Hold for verification','जाँच के लिए रोकें')],['dismiss',t('Dismiss','खारिज करें')]]:
   c.status==='Acknowledged'?[['close',t('Mark resolved','पूर्ण करें')]]:
   [['ack',t('Simulate desk acknowledgement','काल्पनिक स्वीकृति')],...(c.status==='Reserved'?[['resolve',t('Mark resolved','पूर्ण करें')]]:[])];
  if(c.status==='Review'&&c.qty!=null&&!civic&&!c.offer)actions.push(['accept',t('Match & reserve','चुनें और आरक्षित करें')]);
  if(c.consent&&!c.question&&['Acknowledged','Reserved','Review'].includes(c.status))actions.push(['ask',t('Ask about group size','समूह की संख्या पूछें')]);
  if(c.consent)actions.push(['verify',t('Simulate independent team check','टीम की स्वतंत्र जाँच का अभ्यास')]);
  actions.forEach(([op,title],idx)=>{
   const b=document.createElement('button');b.textContent=title;b.dataset.caseAction=op;if(op==='verify')b.hidden=true;
   if(idx)b.className='outline';
   b.onclick=()=>task(b,async()=>{
    if(op==='verifyOffer'&&!confirm(t('Simulate the NGO confirming this amount? ','इस मात्रा की पुष्टि का अभ्यास करें? ')+c.qty+' × '+tr(c.kind)))return;
    const result=await api(op,{id:c.id,target:c.target,requestedBy:c.requestedBy});
    if(stamp!==currentView)return;
    await show(3,'',true);
    if(page===3&&result.engine)message((op==='invite'?t('Routing checked via ','भेजा · '):op==='accept'?t('Reserved via ','आरक्षित · '):t('Published via ','प्रकाशित · '))+result.engine,true)
   },op==='accept'?t('Matching…','चयन जारी…'):op==='publish'?t('Routing…','मार्ग चयन…'):undefined);
   if(op==='accept'){
    const pilot=document.createElement('details');
    pilot.innerHTML='<summary>'+t('Optional local stock simulation','वैकल्पिक स्टॉक अभ्यास')+'</summary>';
    const explain=s.querySelector('p.note[hidden]');if(explain){explain.hidden=false;pilot.append(explain)}
    pilot.append(b);s.append(pilot)
   }else s.querySelector('.actions').append(b)
  });
  if(c.target&&c.status==='Acknowledged'){
   for(const kind of (c.needs||[]).filter(n=>['Blankets','Meals','Warm clothing'].includes(n))){
    const flag=document.createElement('button');flag.className='outline';flag.disabled=c.requested.includes(kind);
    flag.textContent=(flag.disabled?t('Requested · ','माँग दर्ज · '):t('Request donations · ','दान माँगें · '))+tr(kind);
    flag.onclick=()=>task(flag,async()=>{await api('requestSupplies',{id:c.id,target:c.target,kind});if(stamp===currentView)await desk()});
    s.querySelector('.actions').append(flag)
   }
  }
  $('cases').append(s);attachChat(s,c,true)
 }
}
show(initialRoute.page,initialRoute.code,true,true).then(()=>{
 if(initialRoute.page===0&&initialRoute.step>1)goStep(initialRoute.step,false,false)
});

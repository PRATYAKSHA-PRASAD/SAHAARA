// A local nearest-example classifier. Safety checks run first. No chat storage.
const topics={
 private:['blanket','warm clothes','person needs food','someone needs shelter','people sleeping outside','homeless man','animal in distress','dog needs help','bullying','drinking water needed','elderly person','a family needs help','kambal chahiye','kapde chahiye','khana chahiye','rehne ki jagah','खाना चाहिए','कंबल','कपड़े चाहिए','रहने की जगह','जानवर','बुजुर्ग','पीने का पानी'],
 civic:['pothole','road is blocked','broken road','road closure','street waste','garbage','open manhole','construction','drain overflowing','dense fog','waterlogging','public hazard','kachra','sadak band','sadak tuti','gaddha','कचरा','सड़क बंद','गड्ढा','खुला मैनहोल','घना कोहरा','जलभराव'],
 give:['give away','donate','donation','surplus meals','extra food','spare blankets','offer supplies','I have extra blankets','daan karna','खाना बचा है','दान','कंबल देना'],
 track:['check status','tracking code','track','my case','my report','reply to a message','answer a question','follow up','mera case','स्थिति','जवाब देना','मेरी रिपोर्ट'],
 map:['nearby services','find help','map','where are the ngos','ngo contacts','alerts nearby','local alerts','नक्शा','सेवा केंद्र','आसपास की सूचनाएँ'],
 voice:['voice typing','record audio','microphone','voice note','bol kar','आवाज़','बोलकर'],
 photo:['photo','video','upload image','तस्वीर','फोटो','फ़ोटो','वीडियो']
};
function civicHint(text){
 const q=text.normalize('NFC').toLowerCase();
 if(/\b(no|not|never|cleared|removed|hasn.t|isn.t|nahi|nahin)\b|नहीं|हटा दिया/.test(q))return '';
 if(/(tree|branch|ped\b|पेड़|पेड़|पेड़|डाल)/.test(q)&&/fallen|fell|falling|down|uproot|across|block|gir|गिर|उखड़/.test(q))return 'Fallen tree';
 if(/construction|road ?works?|निर्माण|kaam chal/.test(q))return 'Construction';
 if(/manhole|मैनहोल/.test(q))return 'Open manhole';
 if(/(road|street|path|sadak|rasta|रास्ता|सड़क)/.test(q)&&/block|obstruct|band\b|बंद/.test(q))return 'Blocked road';
 return ''
}
const classify=(()=>{
 function grams(q){
  const tokens=q.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{M} ]/gu,' ').split(/\s+/);
  const bag=new Set();
  for(const w of tokens){
   if(!w||/^(i|a|is|the|where|can|how|do|to|there|report|for|in|me|this|it|hai|ka|ki|है|के|की)$/.test(w))continue;
   const token=' '+w+' ';
   for(let i=0;i+3<=token.length;i++)bag.add(token.slice(i,i+3))
  }
  return [...bag]
 }
 const corpus=Object.entries(topics).flatMap(([id,examples])=>examples.map(x=>[id,grams(x)]));
 const df=new Map();
 for(const [,words] of corpus)for(const g of words)df.set(g,(df.get(g)||0)+1);
 const weight=g=>Math.log((corpus.length+1)/(1+(df.get(g)||0)))**2;
 const norm=v=>Math.sqrt(v.reduce((s,g)=>s+weight(g),0))||1;
 return text=>{
  const s=text.toLowerCase().normalize('NFC');
  const leftover=/khana (?:bach+a|bach gaya) hai|खाना बचा है|भोजन बचा है/.test(s);
  const child=/child|kid\b|boy\b|girl\b|baby|bachch|bacch|bachi|बच्च|बच्‍च|बालक|बालिका|लड़का|लड़की/.test(s)||/\bbacha\b/.test(s.replace(/khana bacha hai/g,''));
  const emergency=/trapped|pinned under|(?:fell|fallen) on (?:a |the )?(?:man|woman|person|someone|him|her|me)\b|दबा हुआ|फँस|accident|crash|ambulance|bleed|unconscious|injur|wounded|emergency|immediate danger|can.t breathe|not breathing|fire\b|attack|kidnap|behosh|ghayal|khoon|हादसा|दुर्घटना|घायल|खून|बेहोश|आग लगी|साँस|सांस|चोट/.test(s);
  if(emergency)return child?'urgentChild':'urgent';
  if(child)return 'child';
  if(leftover)return 'give';
  if(/\b(lost|missing) (person|woman|man)|लापता|गुमशुदा/.test(s))return 'urgent';
  if(/\b(donate|donating|donation|donations|give away|surplus|spare|extra food|extra blankets)\b|दान|देना है/.test(s))return 'give';
  if(/\b(track|status|tracking)\b|स्थिति/.test(s))return 'track';
  if(civicHint(s))return /blanket|shelter|food|कंबल|खाना/.test(s)?'mixed':'civic';
  if(/tree|branch|ped\b|पेड़/.test(s)&&/not |no |cleared|removed|hasn.t|nahi|नहीं/.test(s))return 'unsure';
  const q=grams(s),set=new Set(q),len=norm(q),scores={};
  for(const [id,v] of corpus){
   const overlap=v.reduce((n,g)=>n+(set.has(g)?weight(g):0),0);
   scores[id]=Math.max(scores[id]||0,overlap/(len*norm(v)))
  }
  const [[first,a],[,b]]=Object.entries(scores).sort((x,y)=>y[1]-x[1]);
  if(scores.private>.32&&scores.civic>.32)return 'mixed';
  return a<.32||a-b<.045?'unsure':first
 }
})();
function openAssistant(){
 const box=$('assistant');
 const demos=[t('A child is lost','बच्चा खो गया है'),t('A road is blocked','सड़क बंद है'),t('Someone needs shelter','रहने की जगह चाहिए'),t('I have extra food','खाना बचा है')];
 box.innerHTML=`<div class="line"><h2 id="askTitle">${t('Ask Sahaara','सहारा से पूछें')}</h2><button id="exitAsk" aria-label="${t('Close','बंद करें')}">×</button></div>
 <p>${t('Fast AI guide for finding the right section. Never enter names, phone numbers, or home addresses.','सही भाग खोजने के लिए त्वरित एआई गाइड। नाम, फ़ोन नंबर या घर का पता न लिखें।')}</p>
 <p class="direct">${t('India · Emergency 112 · Child Helpline 1098. Call directly. This demo cannot send help.','भारत · आपातकाल 112 · चाइल्ड हेल्पलाइन 1098। सीधे कॉल करें। यह अभ्यास मदद नहीं भेज सकता।')}</p>
 <form id="askForm"><label>${t('What do you want to do?','आप क्या करना चाहते हैं?')}<input id="query" autocomplete="off" maxlength="220" required></label><button id="askSubmit">${t('Ask guide','सहायता पूछें')} →</button></form>
 <div class="demoQueries">${demos.map((x,i)=>`<button data-q="${i}">${x}</button>`).join('')}</div>
 <div id="answer" role="status"></div>`;
 $('exitAsk').onclick=()=>box.close();
 $('query').oninput=()=>$('answer').replaceChildren();
 box.onclose=()=>box.replaceChildren();
 const routes={private:[0,t('Private assistance','निजी सहायता')],civic:[0,t('Public hazard','सार्वजनिक खतरा')],track:[1,t('Track','स्थिति')],map:[2,t('Find help','नक्शा')],give:[4,t('Donate','दान')],voice:[0,t('Voice typing','बोलकर लिखें')],photo:[0,t('People-free public scene','बिना लोगों का दृश्य')]};
 const child=t('In India call Child Helpline 1098 directly for a lost child or a child in distress. For immediate danger call 112. Do not wait for this app. Keep names, locations and photos off the public board.','भारत में खोए या संकट में बच्चे की मदद के लिए सीधे 1098 पर कॉल करें। तुरंत खतरा हो तो 112। ऐप का इंतज़ार न करें। नाम, पता और फ़ोटो सार्वजनिक न करें।');
 const urgent=t('For an emergency in India, call 112 directly now. Do not wait to file a report or take a photo.','भारत में आपात स्थिति में अभी 112 पर कॉल करें। रिपोर्ट या फ़ोटो के लिए न रुकें।');
 const localAnswers={
  child,urgent,urgentChild:urgent+' '+child,
  private:t('Choose Private assistance. Tick all needs or write your own, choose an area and review. Only the desk and the private tracking view show the request.','निजी सहायता चुनें। सभी ज़रूरतें चुनें या लिखें, क्षेत्र चुनकर जाँचें। केवल डेस्क और निजी ट्रैक में अनुरोध दिखेगा।'),
  civic:t('Choose Public hazard for an issue with a place. Select the issue and area. A coordinator reviews it before publication. Leave people and personal details out.','जगह की समस्या के लिए सार्वजनिक खतरा चुनें। समस्या और क्षेत्र चुनें। प्रकाशन से पहले जाँच होगी। व्यक्ति की जानकारी न दें।'),
  mixed:t('Keep the person’s needs private. Report the street issue separately without identifying anyone.','व्यक्ति की ज़रूरत निजी रखें। सड़क की समस्या अलग से दर्ज करें।'),
  track:t('Open Track and enter your code there, never in this chat. Read desk questions and check progress.','स्थिति खोलकर वहीं कोड डालें। यहाँ कोड न लिखें।'),
  give:t('Use Donate to offer blankets or surplus meals. Choose Drop-off Box or Landmark Relay.','दान में कंबल या बचा भोजन दें। ड्रॉप-ऑफ़ बॉक्स या लैंडमार्क रिले चुनें।'),
  map:t('Find help shows fictional team hubs, hours, and reviewed public alerts. No private cases appear on the map.','नक्शे पर काल्पनिक संस्थाएँ, समय और जाँची गई सूचनाएँ हैं। निजी मामले नहीं दिखते।'),
  voice:t('Choose a report type, then Voice typing. Record only yourself and correct the transcript before review.','रिपोर्ट का प्रकार चुनें और बोलकर लिखें। अपनी ही आवाज़ रिकॉर्ड करें और लिखे शब्द जाँचें।'),
  photo:t('Only use people-free public scenes for Photo / video. For a person, use private text or your own voice.','फ़ोटो या वीडियो में कोई व्यक्ति नहीं होना चाहिए। किसी व्यक्ति की मदद के लिए निजी संदेश या अपनी आवाज़ चुनें।'),
  unsure:t('I’m unsure. Is this about helping someone, a public place, or an existing request?','स्पष्ट नहीं है। क्या किसी व्यक्ति को मदद चाहिए, सार्वजनिक जगह की समस्या है या पहले की रिपोर्ट है?')
 };
 function renderAnswer({text,badge,allowed,hint,areaHint,isUrgent}){
  const urgentHtml=isUrgent?`<div class="urgentActions"><a class="callBtn" href="tel:112">${icon('phone')}112</a><a class="callBtn secondary" href="tel:1098">${icon('phone')}1098</a></div>`:'';
  $('answer').innerHTML=`${badge?`<div class="aiBadge">${esc(badge)}</div>`:''}`+
   `${hint?'<div><strong>'+label(hint)+(areaHint?' · '+label(areaHint):'')+'</strong></div>':''}`+
   `<p>${esc(text)}</p>${urgentHtml}`+
   allowed.map(k=>`<button data-route="${k}">${routes[k][1]} →</button>`).join('');
  for(const btn of box.querySelectorAll('[data-route]'))btn.onclick=async()=>{
   const k=btn.dataset.route,tab=routes[k][0];
   const target=k==='photo'?'vision':k;
   if(page===0&&(tab!==0||k==='private'&&channel==='civic'||k==='civic'&&channel==='private'||k==='photo'||k==='voice')&&
    ($('writeNeed')?.value||$('description')?.value||$('area')?.value&&$('area').value!==town||$('more')?.querySelector('input:checked')||$('note')?.matches(':focus')||$('note')?.value&&document.querySelector('.samples button[aria-pressed=true]')===null)){
    if(!confirm(t('Leave this draft and open another section?','मसौदा छोड़कर दूसरा भाग खोलें?')))return
   }
   box.close();
   if(page!==tab)await show(tab);
   if(tab===0){
    if(k==='photo'&&channel!=='civic')$('civic').click();
    if(k==='voice'||k==='photo'||k!==channel)$(target).click();
    if(hint&&$('kind')&&[...$('kind').options].some(o=>o.value===hint)){
     $('kind').value=hint;$('kind').dispatchEvent(new Event('change'))
    }
    if(areaHint&&$('area')&&[...$('area').options].some(o=>o.value===areaHint)){
     $('area').value=areaHint;$('area').dispatchEvent(new Event('change'))
    }
    goStep(2)
   }
  };
  $('answer').scrollIntoView({block:'nearest'})
 }
 async function reply(){
  const raw=$('query').value.trim();if(!raw)return;
  const localId=classify(raw),localHint=localId==='civic'?civicHint(raw):'';
  if(['urgent','child','urgentChild'].includes(localId)){
   renderAnswer({text:localAnswers[localId],badge:t('Instant safety check','तत्काल सुरक्षा जाँच'),allowed:[],hint:'',isUrgent:true});
   return
  }
  const btn=$('askSubmit');btn.disabled=true;btn.textContent=t('Thinking…','सोच रहा है…');
  let remote=null;
  try{
   // Only ask the server when it has Sahaara AI configured; otherwise answer locally.
   if(data?.ai){
    const r=await fetch('/guide',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:raw,lang:hi?'hi':'en'})});
    if(r.ok)remote=await r.json();
   }
  }catch{}finally{
   if(btn.isConnected){btn.disabled=false;btn.textContent=t('Ask guide','सहायता पूछें')+' →'}
  }
  if(!box.isConnected)return;
  if(remote&&!remote.fallback&&remote.reply){
   if(remote.urgent){
    renderAnswer({text:remote.reply,badge:t('Instant safety check','तत्काल सुरक्षा जाँच'),allowed:[],hint:'',isUrgent:true});
    return
   }
   const allowed=(remote.routes||[]).filter(k=>routes[k]);
   renderAnswer({
    text:remote.reply,
    badge:`${t('Sahaara AI','सहारा AI')} · ${remote.ms} ms`,
    allowed:allowed.length?allowed:['private','civic'],
    hint:remote.kind||localHint,
    areaHint:remote.area||'',
    isUrgent:false
   });
   return
  }
  const allowed=localId==='mixed'?['private','civic']:localId==='unsure'?['private','civic','track']:localId==='photo'?['private','photo']:routes[localId]?[localId]:[];
  renderAnswer({text:localAnswers[localId],badge:t('Local guide','स्थानीय गाइड'),allowed,hint:localHint,areaHint:'',isUrgent:false})
 }
 $('askForm').onsubmit=e=>{e.preventDefault();reply()};
 for(const b of box.querySelectorAll('[data-q]'))b.onclick=()=>{$('query').value=demos[b.dataset.q];reply()};
 box.showModal()
}
// Keep form controls mounted while stepping back so edits and map state survive.
let allSteps=false;
function goStep(n,scroll=true,remember=true){
 const root=$('intake');if(!root)return;message();
 if(scroll&&remember&&!allSteps)visit(0,n);
 root.dataset.step=allSteps?'all':n;
 $('allSteps').textContent=allSteps?t('Step by step','एक-एक चरण'):t('Show all steps','सभी चरण');
 if(n===3||allSteps)requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
 if(scroll)$('nav').scrollIntoView({block:'start',behavior:'instant'})
}
function setupSteps(civic){
 const kind=$('kind').closest('label');
 if(civic)$('needArea').prepend(kind);
 $('allSteps').onclick=()=>{allSteps=!allSteps;if(mode==='text'&&allSteps&&!$('note').value&&!$('area').value&&!$('writeNeed')?.value&&!$('more')?.querySelector('input:checked')){report();return}goStep(1)};
 function stepBack(to){
  allSteps=false;
  if(history.state?.depth&&history.state?.step===to+1)history.back();
  else {visit(0,to,true);goStep(to,true,false)}
 }
 $('toStart').onclick=()=>stepBack(1);
 $('backDetails').onclick=()=>stepBack(2);
 $('toPlace').onclick=()=>{
  if($('review').hidden){$('hint').scrollIntoView({block:'center'});return}
  if(civic?!$('kind').value:!checkedNeeds().length){
   $('hint').textContent=civic?t('Choose the public issue you saw.','सार्वजनिक समस्या चुनें।'):t('Choose at least one need or write your own below.','ज़रूरत चुनें या नीचे लिखें।');
   $('hint').scrollIntoView({block:'center'});return
  }
  const values=civic?[$('kind').value]:checkedNeeds();
  $('recap').textContent=values.map(tr).join(' · ')+($('writeNeed')?.value?' — '+$('writeNeed').value:'');
  goStep(3)
 };
 goStep(1,false)
}
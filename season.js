const choices=[
['Sahaara','सहारा','Support'],['KoiPaas','कोई पास','Someone nearby'],['SunoZara','सुनो ज़रा','A moment of attention'],['GaliMitra','गली मित्र','A friend on your street'],['PaasPados','पास पड़ोस','The neighbourhood'],['DekhBhaal','देखभाल','Care'],['AasPaas','आसपास','Around you'],['HaathBadhao','हाथ बढ़ाओ','Reach out'],
['MohallaSaath','मोहल्ला साथ','A neighbourhood together'],['GaliGoonj','गली गूँज','A voice on every street'],['KhabarLo','खबर लो','Check on someone'],['DastakDo','दस्तक दो','Knock for help'],['ZaraDekho','ज़रा देखो','Take a closer look'],['PadosKiAwaaz','पड़ोस की आवाज़','Voice of the neighbourhood'],['EkPukaar','एक पुकार','One call for help'],['NazarPaas','नज़र पास','Keeping an eye nearby'],
['KoiHai','कोई है','Is someone there?'],['KaamAao','काम आओ','Be there for someone'],['SaathYahin','साथ यहीं','Support right here'],['PaasBulao','पास बुलाओ','Call someone closer'],['FikrKaro','फ़िक्र करो','Show you care'],['SunoShehar','सुनो शहर','Listen, city'],['NekiPaas','नेकी पास','Kindness nearby'],['MadadYahin','मदद यहीं','Help right here'],
['GaliSe','गली से','From the street'],['ZaraThehro','ज़रा ठहरो','Pause for a moment'],['EkIshaara','एक इशारा','A single signal'],['PadosiPlus','पड़ोसी प्लस','An extra neighbour'],['SaathDena','साथ देना','Stand by someone'],['PehlaHaath','पहला हाथ','The first helping hand'],['KoiApna','कोई अपना','Someone who cares'],['HumYahin','हम यहीं','We are right here'],['NekiSetu','नेकी सेतु','A bridge of kindness']];
let direction=0,brand=0,logo=0,season='auto',town='',point=null,paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
const marks=['Neighbours talking','Heart pin','Linked hands','Neighbour windows','Signal bird','Marigold','Listening ear','Lantern'];
function stamp(i){
 const art=[
 '<path fill="#195e48" d="M2 20L20 5 38 20V40H16L5 48V40H2Z"/><path fill="#c34523" stroke="#fff2d7" stroke-width="2" d="M24 32L43 15 62 32V53H58V61L46 53H24Z"/><path fill="#ffda75" d="M14 21h10v10H14Zm24 12h11v11H38Z"/>',
 '<path d="M32 61C25 54 9 39 9 26a23 23 0 1146 0c0 13-16 28-23 35" fill="#de4c3e"/><path d="M32 40L20 28C12 18 26 12 32 21C38 12 52 18 44 28Z" fill="white"/>',
 '<g stroke-width="10" fill="none"><path d="M7 34l14 14q6 6 13-1l12-12" stroke="#166456"/><path d="M57 30L43 16q-6-6-13 1L18 29" stroke="#f38635"/></g><circle cx="11" cy="17" r="7" fill="#166456"/><circle cx="53" cy="47" r="7" fill="#f38635"/>',
 '<path d="M4 26L21 9l17 17v30H4Z" fill="#205541"/><path d="M27 31L44 14l17 17v25H27Z" fill="#e26338"/><path d="M12 32h9v12h-9zm27 3h10v11H39z" fill="#ffdf91"/>',
 '<path d="M3 15l30 12L60 5 45 42 23 58l4-19z" fill="#205541"/><path d="M3 15l22 1 8 11-6 12Z" fill="#ee8755"/><path d="M27 39L60 5 45 42Z" fill="#ff894a"/>',
 Array.from({length:6},(_,i)=>`<path transform="rotate(${i*60} 32 32)" d="M32 29Q15 15 32 2Q49 15 32 29" fill="${i%2?'#e2661f':'#b63317'}"/>`).join('')+'<circle cx="32" cy="32" r="8" fill="#ffa431"/>',
 '<path d="M12 27C12 0 52 1 52 25c0 11-11 12-15 23-3 12-19 10-19 0M22 26c0-16 21-14 19 0-1 6-9 6-10 12" fill="none" stroke="#5e4898" stroke-width="7"/><circle cx="11" cy="39" r="6" fill="#eb633b"/>',
 '<path d="M23 15C22 1 42 1 41 15M12 21h40L40 12H24ZM18 51h28l6 6H12Z" stroke="#43251b" stroke-width="4" fill="#43251b"/><path d="M17 26h30l-4 21H21z" fill="#ff942d"/><path d="M32 28l6 12-6 4-6-4Z" fill="white"/>'];
 return '<svg viewBox="0 0 64 64" aria-hidden="true" stroke-linecap="round" stroke-linejoin="round">'+art[i]+'</svg>'
}
function wintry(){return season==='winter'||(season==='auto'&&[10,11,0,1].includes(new Date().getMonth()))}
function sky(){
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
 if(direction===1)return `<svg viewBox="0 0 1440 310" preserveAspectRatio="xMidYMid slice" width="100%" height="100%">${row(2,j=>`<g transform="translate(${j?1440:0} 0) scale(${j?-1:1} 1)">${row(20,i=>`<g transform="translate(${i%4*74-8} ${Math.floor(i/4)*74-31})"><rect width="74" height="74" fill="${[brick,saffron,leaf,'#efb18d'][(i+Math.floor(i/4))%4]}"/><rect x="4" y="4" width="66" height="66" fill="none" stroke="${paper}" stroke-dasharray="3 4"/>${i%3?'<path d="M37 10Q8 10 37 37Q64 8 37 10M37 64Q65 65 37 37Q8 65 37 64M10 37Q10 8 37 37Q8 64 10 37M64 37Q65 65 37 37Q65 8 64 37" fill="#fff0cb"/>':'<path d="M8 37L37 8 66 37 37 66Z" fill="#fff0cb"/><circle cx="37" cy="37" r="14" fill="#b73e23"/>'}</g>`)}</g>`)}</svg>`;
 if(direction===2)return `<svg class="letter" viewBox="0 0 1440 310" width="100%" height="100%" preserveAspectRatio="xMidYMid slice"><g transform="rotate(-11 200 145)" stroke="${ink}" stroke-width="3" fill="none"><path d="M63 84h222v147H63Z" fill="${saffron}"/><path d="M63 84l111 89 111-89M63 231l80-82m142 82-80-82"/><circle cx="175" cy="170" r="22" fill="${brick}"/><path d="M175 182q-26-21-11-24 6 0 11 7 12-14 15-2 2 6-15 19" fill="${paper}" stroke="none"/></g><g transform="translate(1210 150) rotate(12)" stroke="${leaf}" fill="none" stroke-width="3"><circle r="99" stroke-width="8" stroke-dasharray="3 5"/><circle r="84"/>${plant(0,5,1.25)}<path d="M-50 45h100m-74 11h48"/>${row(4,i=>`<path d="M35 ${i*14-28}q45-26 90 0t100 0"/>`)}</g></svg>`
 return homes('west')+homes('east')
}
function headline(){
 const r=live?.city===targetCity&&Date.now()-live.loaded<900000?live:null;
 if(r&&[45,48].includes(r.code))return t('Through the fog, look out for each other.','कोहरे में एक दूसरे का ख़याल रखें।');
 if(r&&r.code>=95)return t('When storms gather, stay connected.','तूफ़ान में साथ रहें।');
 if(r&&r.code>=51&&r.code<70)return t('Share a little shelter from the rain.','बारिश में किसी को आसरा दें।');
 if(r&&r.temperature>=32)return t('Share water. Share shade.','पानी बाँटें, छाँव दें।');
 if((r&&r.temperature<=15)||wintry())return t('Let’s make winter warmer for everyone.','इस सर्दी, सबके लिए थोड़ी गर्माहट।');
 return t('A little care goes a long way.','थोड़ी सी परवाह, बहुत बड़ा फ़र्क़।')
}
function restyle(){
 document.body.classList.toggle('snowy',wintry());document.body.classList.toggle('calm',paused);
 if(!$('word'))return;
 $('word').innerHTML=stamp(logo)+'<span>'+esc(choices[brand][hi?1:0])+'</span>';
 $('motto').textContent=headline();
 $('valley').innerHTML=sky();
 $('word').classList.toggle('long', choices[brand][0].length>9);
 document.title=choices[brand][0]+' · India'
}
function chooseBrand(){
 const modal=$('chooser');
 modal.innerHTML=`<div class="line"><h2>${t('Try a name & symbol','नाम और चिह्न चुनें')}</h2><button id="doneBrand">${t('Done','पूर्ण')}</button></div>
 <div id="mini"></div><div class="markGrid">${marks.map((m,i)=>`<button data-logo="${i}">${stamp(i)}${i+1} · ${m}</button>`).join('')}</div>
 <div class="nameGrid">${choices.map(([en,hn,meaning],i)=>`<button data-name="${i}"><b>${en}</b>${hn} · ${meaning}</button>`).join('')}</div>
 <p>Local preview only. Availability and trademark status are unverified.</p>`;
 function sync(){
  restyle();$('mini').innerHTML=$('word').innerHTML;
  for(const b of modal.querySelectorAll('[data-name]')){b.setAttribute('aria-pressed',+b.dataset.name===brand);b.onclick=()=>{brand=+b.dataset.name;sync()}}
  for(const b of modal.querySelectorAll('[data-logo]')){b.setAttribute('aria-pressed',+b.dataset.logo===logo);b.onclick=()=>{logo=+b.dataset.logo;sync()}}
 }
 sync();$('doneBrand').onclick=()=>modal.close();modal.showModal()
}
function seasonHead(){
 $('hero').innerHTML=`<div id="valley"></div><div id="fall" aria-hidden="true"></div>
 <div class="identity"><h1 id="word"></h1><p id="motto"></p></div>
 <div id="homeCity"><button id="startHere">${locateIcon} ${town?esc(town):t('Use my location','मेरा स्थान')}</button><button id="chooseCity">${t('Choose a city','शहर चुनें')}</button></div>
 <div id="localPrompt" role="status">${t('Show nearby alerts • Location is optional','आसपास की सूचनाएँ • स्थान वैकल्पिक है')}</div>`;
 $('seasonTools').innerHTML=`<select aria-label="Season" id="seasonMode"><option value="auto">${t('Seasonal','मौसमी')}</option><option value="winter">${t('Winter','सर्दी')}</option><option value="plain">${t('Year-round','साल भर')}</option></select><select aria-label="Artwork" id="styleMode"><option>Gali</option><option>Patchwork</option><option>Postcard</option></select><button id="brandEdit">${t('Try logos','लोगो चुनें')}</button>`;
 $('seasonMode').value=season;
 $('seasonMode').onchange=e=>{season=e.target.value;restyle()};


 $('styleMode').selectedIndex=direction; $('styleMode').onchange=e=>{direction=e.target.selectedIndex;restyle()};
 $('brandEdit').onclick=chooseBrand;
 const city=$('chooser');
 function apply(n,all){
  town=n;point=all[n];live=null;targetCity=n;
  $('startHere').innerHTML=locateIcon+esc(n);
  $('localPrompt').textContent=t('Approximate city only · Choose a different report area below','केवल शहर · रिपोर्ट का क्षेत्र नीचे चुनें');
  if($('area')&&!$('area').value){
   if(![...$('area').options].some(o=>o.value===n))$('area').add(new Option(n,n));
   $('area').value=n;$('area').dispatchEvent(new Event('change'))
  }
  if($('publicPlaces')){const card=$('map').closest('article');card.outerHTML=mapCard();drawMap()}
  if($('alerts'))$('alerts').closest('article').outerHTML=board();
  weather()
 }
 $('startHere').onclick=async()=>{
  const all=await cities;
  const fail=()=>$('localPrompt').textContent=t('Location unavailable. Choose your city instead.','स्थान उपलब्ध नहीं। शहर चुनें।');
  if(!navigator.geolocation)return fail();
  $('localPrompt').textContent=t('Waiting for location permission…','स्थान की अनुमति की प्रतीक्षा…');
  navigator.geolocation.getCurrentPosition(({coords:c})=>{
   const [n,km]=nearestPlace(all,c.latitude,c.longitude);
   if(km>100||c.accuracy>25000)return fail();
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
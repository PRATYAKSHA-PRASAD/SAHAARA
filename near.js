let townPoints={};
const cities=fetch('/india.json').then(r=>r.json()).then(all=>townPoints=all);
function nearby(p){return point&&111*Math.hypot(p[0]-point[0],(p[1]-point[1])*.9)<25}
let targetCity='Patna',geoPin=null,offlineRoads;
const locateIcon='<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3" fill="currentColor"/><path d="M12 0v5m0 14v5M0 12h5m14 0h5"/></svg>';
function nearestPlace(points,lat,lon){
 let best=Infinity,name='';
 for(const [key,[a,b]] of Object.entries(points)){
  const distance=111*Math.hypot(a-lat,(b-lon)*Math.cos(lat*Math.PI/180));
  if(distance<best){best=distance;name=key}
 }
 return [name,best]
}
function baseMap(el,center,z){
 const m=L.map(el,{zoomControl:true,scrollWheelZoom:false,minZoom:4,maxZoom:18,attributionControl:true}).setView(center,z);
 new ResizeObserver(()=>{if(el.isConnected)m.invalidateSize()}).observe(el);
 return m
}
function streets(m,btn){
 let tiles;
 btn.onclick=()=>{
  if(tiles)m.removeLayer(tiles);
  btn.hidden=true;
  tiles=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,updateWhenIdle:true,keepBuffer:1,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap contributors</a>'});
  tiles.on('tileerror',()=>{btn.hidden=false;btn.textContent=t('Retry street map','सड़कें फिर दिखाएँ')});
  tiles.addTo(m)
 };
 const observer=new IntersectionObserver(entries=>{
  if(entries.some(e=>e.isIntersecting)){observer.disconnect();btn.click()}
 });
 observer.observe(m.getContainer())
}
function streetButton(){return `<button type="button" class="outline streets">${t('Load streets online','सड़कें ऑनलाइन दिखाएँ')}</button><p class="note">${t('OpenStreetMap receives the viewed map tiles and your IP. Zooming in can reveal the vicinity.','OpenStreetMap को दिखाए गए क्षेत्र और आईपी का पता चलता है।')}</p>`}
function dot(m,p){
 return L.circleMarker(p,{radius:9,color:'#fff',weight:3,fillColor:'#b13d20',fillOpacity:1}).addTo(m)
}
async function attachPicker(id){
 const target=$(id),privateCase=id==='area'&&channel==='private';
 geoPin=null;
 const el=document.createElement('section');
 el.className='placePicker';
 el.innerHTML=`<div class="line"><h3>${id==='pickup'?t('Pickup area','संग्रह क्षेत्र'):t('Tap the map or search below','नक्शे पर दबाएँ या खोजें')}</h3>
 <button id="locate" class="soft">${locateIcon}${t('Use my location','मेरा स्थान')}</button></div>
 <label>${t('Search India by city, town or locality','शहर, कस्बा या क्षेत्र खोजें')}<input id="searchArea" autocomplete="off" placeholder="${t('Try Mumbai, Bihta or Boring Road','मुंबई, बिहटा या बोरिंग रोड')}"></label>
 <div id="hits"></div><p class="note" id="placeHint" role="status">${t('Select a result or tap the map. Location access is optional.','परिणाम चुनें या नक्शे पर दबाएँ। स्थान अनुमति वैकल्पिक है।')}</p>
 <div id="street" class="geo"></div>${streetButton()}
 ${privateCase?`<label>${t('Local area if missing · optional','अन्य मोहल्ला · वैकल्पिक')}<input id="locality" maxlength="80" placeholder="${t('Neighbourhood only · no house number','सिर्फ मोहल्ला, घर का नंबर नहीं')}"></label>
 <label class="tick"><input type="checkbox" id="sharePin" disabled>${t('Share this precise demo pin with the assigned simulated desk for up to 30 minutes.','काल्पनिक टीम को अधिकतम 30 मिनट के लिए बिंदु दिखाएँ।')}</label>
 <p class="note">${t('Fictional examples only. Never share the location of a vulnerable person. Use a safe meeting point. Revoke in Track.','काल्पनिक उदाहरण ही दें। किसी असुरक्षित व्यक्ति का पता न दें। सुरक्षित मिलन स्थल चुनें। ट्रैक से अनुमति हटाएँ।')}</p>`:''}`;
 (target.closest('.fields,.pair')||target.closest('label')).before(el);
 const selected=target.closest('label');
 selected.classList.add('mapSelection');
 el.querySelector('#street').after(selected);
 const input=$('searchArea'),hits=$('hits'),hint=$('placeHint'),share=$('sharePin');
 const map=baseMap($('street'),point||[25.606,85.126],13);
 streets(map,el.querySelector('.streets'));
 let marker,revision=0;
 const all=await cities;
 if(!el.isConnected)return;
 const pts={...all,...data.points};
 let streetsIndex={};
 fetch('/street-index.json').then(r=>r.json()).then(x=>{streetsIndex=Object.fromEntries(Object.entries(x).map(([n,[x,y]])=>[n,[y,x]]))});
 for(const opt of target.options)if(opt.value.startsWith('Patna zone '))opt.hidden=true;
 function invalidate(){
  revision++;geoPin=null;if(marker)marker.remove();
  if(share){share.checked=false;share.disabled=true}
 }
 function set(name,point,manual=false){
  invalidate();input.value='';hits.replaceChildren();
  if(!name){targetCity=town||'Patna';weather();hint.textContent=t('Choose an area or tap the map.','क्षेत्र चुनें।');return}
  if(![...target.options].some(o=>o.value===name))target.add(new Option(name,name));
  target.value=name;
  if(manual&&share){geoPin=point;share.disabled=false}
  const center=point||pts[name];
  marker=dot(map,center);
  map.setView(center,manual?Math.max(map.getZoom(),12):13);
  hint.textContent=t('Check selection · ','चयन जाँचें · ')+tr(name)+(manual?t(' · approximate area',' · अनुमानित क्षेत्र'):'');
  const city=all[name]?name:nearestPlace(all,...center)[0];
  targetCity=data.areas.includes(name)?'Patna':city;
  weather();
  if(id==='area')destination()
 }
 function choose(lat,lon,accuracy=0){
  const [name,km]=nearestPlace(pts,lat,lon);
  target.value='';invalidate();
  if(accuracy>2000||km>100||lat<6||lat>37.7||lon<68||lon>97.6){
   hint.textContent=t('Too uncertain or outside coverage. Search for an Indian town.','स्थान अस्पष्ट है। भारतीय शहर खोजें।');return
  }
  set(name,[lat,lon],true)
 }
 target.onchange=()=>set(target.value);
 if(town&&!target.value&&id==='area')set(town);
 if(target.value)set(target.value);else if(town)set(town);else if(point)map.setView(point,11);
 const aliases={'bangalore':'Bengaluru','bombay':'Mumbai','calcutta':'Kolkata','पटना':'Patna','मुंबई':'Mumbai','दिल्ली':'Delhi','बिहटा':'Bihta','बेंगलुरु':'Bengaluru'};
 input.oninput=()=>{
  invalidate();target.value='';hits.replaceChildren();
  const q=input.value.toLowerCase().trim();if(!q)return;
  const pool={...streetsIndex,...pts};
  const results=Object.keys(pool).filter(k=>aliases[q]===k||(k+' '+(names[k]||'')).toLowerCase().includes(q)&&!k.startsWith('Patna zone')).sort((a,b)=>Number(b.toLowerCase()===q)-Number(a.toLowerCase()===q)||a.length-b.length);
  for(const n of results.slice(0,8)){
   const b=document.createElement('button');b.className='outline';b.textContent=tr(n);
   b.onclick=()=>Object.hasOwn(pts,n)?set(n):choose(...pool[n]);hits.append(b)
  }
  hint.textContent=results.length?t('Select a match to confirm.','एक परिणाम चुनें।'):t('Try a nearby town or tap the map.','पास का शहर खोजें या नक्शे पर दबाएँ।')
 };
 map.on('click',e=>{if(!target.disabled)choose(e.latlng.lat,e.latlng.lng)});
 $('locate').onclick=()=>{
  invalidate();target.value='';const stamp=revision;
  const fail=()=>{if(stamp===revision)hint.textContent=t('Location unavailable. Search or tap instead.','स्थान उपलब्ध नहीं। स्वयं चुनें।')};
  hint.textContent=t('Waiting for browser permission…','अनुमति की प्रतीक्षा…');
  if(!navigator.geolocation)return fail();
  navigator.geolocation.getCurrentPosition(({coords:c})=>{if(el.isConnected&&!target.disabled&&stamp===revision)choose(c.latitude,c.longitude,c.accuracy)},fail,{timeout:10000,maximumAge:0,enableHighAccuracy:true})
 };
 await localRoads(map,el);
 if(!el.isConnected)return;
 let layer=L.layerGroup().addTo(map);
 function labels(){
  layer.clearLayers();
  const bounds=map.getBounds(),z=map.getZoom();
  let used=[];
  for(const [name,point] of Object.entries({...data.points,...all})){
   if(!bounds.contains(point)||name.startsWith('Patna zone'))continue;
   const p=map.latLngToContainerPoint(point);
   if(used.some(q=>Math.abs(q.x-p.x)<110&&Math.abs(q.y-p.y)<37))continue;
   used.push(p);
   L.circleMarker(point,{radius:3,color:'#216457',interactive:false}).addTo(layer).bindTooltip(esc(tr(name)),{permanent:true,direction:'top',className:'town'});
   if(used.length>30)break
  }
 }
 map.on('moveend',labels);labels()
}
async function localRoads(map,el){
 const offline=L.layerGroup().addTo(map);
 if(!map._sahaaraAttributed){
  map.attributionControl.addAttribution('<a href="https://openfreemap.org">OpenFreeMap</a> · © OpenMapTiles · <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>');
  map._sahaaraAttributed=true;
 }
 if(!offlineRoads)offlineRoads=(await (await fetch('/roads.json')).json()).ways;
 if(!el.isConnected)return;
 const renderer=L.canvas();
 const shape=offlineRoads.filter(([k])=>k!=='minor').map(([,line])=>line.map(([x,y])=>[y,x]));
 L.polyline(shape,{color:'#96aba1',weight:1.5,interactive:false,renderer,pane:'tilePane'}).addTo(offline);
}

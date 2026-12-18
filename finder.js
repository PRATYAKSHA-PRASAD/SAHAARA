// Public reference points only. A click or device fix is reduced to a service area here.
const centers={'Danapur':[85.050,25.620],'Gandhi Maidan':[85.145,25.620],'Patna Junction':[85.137,25.603],'Kankarbagh':[85.161,25.594]};
let streetData,streets;
function nearest(a,b,points=centers){
 return Object.entries(points).map(([n,[lon,lat]])=>[n,111*Math.hypot(.902*(lon-a),lat-b)]).sort((i,j)=>i[1]-j[1])[0];
}
function hubArea(name){return nearest(...data.points[name].slice().reverse())[0]}

function attachPicker(id){
 const target=$(id), d=document.createElement('details');
 d.className='picker';
 d.innerHTML=`<summary>${t('Choose on the Patna map','पटना के नक्शे पर चुनें')}</summary>
 <p class="note">${t('Tap to drop a pin. It snaps to a locality or broad zone. Check the highlighted area before sending.','नज़दीकी क्षेत्र चुनने के लिए नक्शे पर दबाएँ। केवल क्षेत्र सहेजा जाएगा। चयन जाँचें।')}</p>
 <canvas id="street" aria-label="${t('Patna roads. Use the area menu for keyboard access.','पटना की सड़कें। कीबोर्ड से ऊपर क्षेत्र चुनें।')}"></canvas>
 <div class="credit"><a href="https://openfreemap.org/" target="_blank" rel="noreferrer">OpenFreeMap</a> · <a href="https://openmaptiles.org/" target="_blank" rel="noreferrer">© OpenMapTiles</a> · <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">© OpenStreetMap contributors · ODbL</a></div>
 <button class="outline" id="locate">${t('Use my location once','एक बार मेरा स्थान लें')}</button>
 <p class="note">${t('Optional. Your browser or OS may use a location service. Sahaara discards the point. No live tracking.','वैकल्पिक। उपकरण स्थान सेवा का उपयोग कर सकता है। सहारा बिंदु नहीं रखता।')}</p>
 <strong role="status"></strong>`;
 (target.closest('.fields,.pair')||target.closest('label')).after(d);
 const points=Object.fromEntries(Object.entries(data.points).map(([k,[y,x]])=>[k,[x,y]]));
 const named=Object.fromEntries(Object.entries(points).filter(([n])=>!n.startsWith('Patna zone ')));
 const search=document.createElement('div');
 search.className='lookupArea';
 search.innerHTML=`<label>${t('Search a locality or road','मोहल्ला या सड़क खोजें')}<input id="searchArea" autocomplete="off" placeholder="${t('Try Boring Road or Rajendra Nagar','बोरिंग रोड या राजेन्द्र नगर')}"></label><div id="hits"></div>`;
 d.before(search);
 // Zones can be picked on the map without listing dozens of codes in the menu.
 for(const option of target.options)if(option.value.startsWith('Patna zone '))option.hidden=true;

 const input=search.querySelector('input'),hits=search.querySelector('#hits');
 input.oninput=async()=>{
  request++;
  target.value='';result.textContent='';hits.replaceChildren();draw();
  const q=input.value.toLowerCase().trim();
  if(!q)return;
  try{if(!streets)streets=await (await fetch('/street-index.json')).json()}catch{streets={}}
  if(input.value.toLowerCase().trim()!==q)return;
  const all=Object.assign({},streets,named);
  const matches=Object.keys(all).filter(k=>(k+' '+(names[k]||'')).toLowerCase().includes(q)).sort((a,b)=>Number(b.toLowerCase()===q)-Number(a.toLowerCase()===q)||a.length-b.length);
  hits.replaceChildren();
  for(const n of matches.slice(0,6)){
   const btn=document.createElement('button');btn.className='outline';btn.textContent=tr(n);
   btn.onclick=()=>{request++;d.open=true;choose(...all[n],0,named[n]?n:'');input.value='';hits.replaceChildren()};
   hits.append(btn)
  }
  if(!matches.length){hits.textContent=t('No local match. Tap the map instead.','नाम नहीं मिला। नक्शे पर चुनें।');d.open=true}
 };
 const canvas=d.querySelector('canvas'), result=d.querySelector('strong'), locate=d.querySelector('button');
 let transform, request=0, boxes=[];
 function draw(){
  if(!d.open||!streetData||!d.isConnected)return;
  const w=canvas.clientWidth,h=canvas.clientHeight;
  if(!w)return;
  canvas.width=w*2;canvas.height=h*2;
  const ctx=canvas.getContext('2d');ctx.scale(2,2);
  const scale=Math.min(w/.184,h/.105),x=a=>w/2+(a-85.111)*scale,y=b=>h/2-(b-25.605)*scale/.902;
  transform=(u,v)=>[85.111+(u-w/2)/scale,25.605-(v-h/2)*.902/scale];
  ctx.fillStyle='#efece1';ctx.fillRect(0,0,w,h);
  for(const [k,line] of streetData){
   const water=k==='water',minor=k==='minor'||k==='rail';
   ctx.strokeStyle=minor?'#d6d5c9':k==='tertiary'?'white':'#efa96e';
   ctx.lineWidth=minor?.65:1.6;ctx.beginPath();
   for(const [a,b] of line)ctx.lineTo(x(a),y(b));
   if(water){ctx.fillStyle='#abd7de';ctx.fill()}else ctx.stroke()
  }
  ctx.font='bold 12px system-ui';ctx.textBaseline='middle';
  boxes=[];
  for(const [name,[a,b]] of Object.entries(centers)){
   const u=x(a),v=y(b),active=name===target.value;
   const title=label(name),len=ctx.measureText(title).width+12;
   const left=Math.max(2,Math.min(w-len-2,u-(name==='Patna Junction'?len+5:len/2)));
   const top=name==='Patna Junction'?v+3:name==='Kankarbagh'?v+7:v-30;
   boxes.push({left,top,len,a,b});
   ctx.fillStyle=active?'#a8401b':'#0f554d';ctx.beginPath();ctx.arc(u,v,5,0,7);ctx.fill();
   ctx.beginPath();ctx.roundRect(left,top,len,21,5);ctx.fill();ctx.fillStyle='white';ctx.fillText(title,left+6,top+11)
  }
  if(points[target.value]){
   const [a,b]=points[target.value];
   ctx.beginPath();ctx.arc(x(a),y(b),12,0,7);ctx.lineWidth=3;ctx.strokeStyle='#b24118';ctx.stroke();
   ctx.beginPath();ctx.arc(x(a),y(b),5,0,7);ctx.fillStyle='#b24118';ctx.fill()
  }
 }
 function choose(a,b,accuracy=0,preferred=''){
  if(!target.isConnected||target.disabled)return;
  const [name,km]=nearest(a,b,named);
  const zone='Patna zone '+String.fromCharCode(65+Math.min(5,Math.floor((25.655-b)*60)))+(1+Math.min(9,Math.floor((a-85.015)/.019)));
  input.value='';hits.replaceChildren();
  target.value='';
  if(!(accuracy<=1500&&a>=85.015&&a<=85.205&&b>=25.555&&b<=25.655)){
   result.textContent=t('Outside coverage or too uncertain. Choose manually.','क्षेत्र से बाहर या अनिश्चित। स्वयं चुनें।')
  }else{
   target.value=preferred||(km<=1.4?name:zone);result.textContent=t('Approximate area · ','अनुमानित क्षेत्र · ')+tr(target.value)
  }
  draw()
 }
 d.ontoggle=async()=>{
  if(!d.open){request++;return}
  try{if(!streetData)streetData=(await (await fetch('/roads.json')).json()).ways;draw()}
  catch{result.textContent=t('Map unavailable. Use the area menu.','नक्शा उपलब्ध नहीं। सूची से चुनें।')}
 };
 target.addEventListener('change',()=>{request++;input.value='';hits.replaceChildren();result.textContent='';draw()});
 canvas.onclick=e=>{
  request++;
  if(!transform||target.disabled)return;
  const x=e.offsetX,y=e.offsetY;
  const hit=boxes.find(b=>x>=b.left&&x<=b.left+b.len&&y>=b.top&&y<=b.top+21);
  if(hit)choose(hit.a,hit.b);else choose(...transform(x,y))
 };
 locate.onclick=()=>{
  const stamp=++request;
  const fail=()=>{if(stamp===request)result.textContent=t('Location unavailable. Choose manually.','स्थान उपलब्ध नहीं। स्वयं चुनें।')};
  result.textContent=t('Waiting for permission…','अनुमति की प्रतीक्षा…');
  if(!navigator.geolocation)return fail();
  navigator.geolocation.getCurrentPosition(({coords:c})=>{if(stamp===request)choose(c.longitude,c.latitude,c.accuracy)},fail,{maximumAge:0,timeout:9000,enableHighAccuracy:false})
 };
 new ResizeObserver(draw).observe(canvas);
}
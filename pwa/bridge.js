const simulation=new Worker('/worker.js');
let engineReady=false;
const callbacks=new Map();
let callId=0;
simulation.onmessage=({data:[id,result]})=>{
  if(id===0){
    engineReady=result;
    if(!result)document.getElementById('scope').textContent='Could not start simulation. Check your connection and reload.';
    return;
  }
  callbacks.get(id)?.(result);
  callbacks.delete(id);
};
function simulate(op,payload){
  return new Promise(resolve=>{
    const id=++callId;
    callbacks.set(id,resolve);
    simulation.postMessage([id,op,payload]);
  });
}
if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js');
window.addEventListener('beforeinstallprompt',event=>{
  event.preventDefault();
  const button=document.querySelector('#installDemo');
  button.hidden=false;
  button.onclick=async()=>{await event.prompt();button.hidden=true};
});
const localWeather=new Map();
async function cityConditions(city='Patna'){
 try{
  const cached=localWeather.get(city);
  if(cached&&Date.now()-cached.time<900000)return cached.reading;
  const places=await cities;
  const [lat,lon]=places[city];
  const res=await fetch('https://api.open-meteo.com/v1/forecast?latitude='+lat.toFixed(2)+'&longitude='+lon.toFixed(2)+'&current=temperature_2m,weather_code,is_day&timezone=Asia%2FKolkata',{referrerPolicy:'no-referrer',credentials:'omit',signal:AbortSignal.timeout(6000)});
  const c=(await res.json()).current;
  if(!Number.isFinite(c.temperature_2m)||!Number.isInteger(c.weather_code)||!/^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(c.time))throw Error();
  const reading={temperature:Math.round(c.temperature_2m*10)/10,code:c.weather_code,is_day:c.is_day===1,at:c.time};
  localWeather.set(city,{time:Date.now(),reading});
  return reading;
 }catch{return {unavailable:true}}
}

// Sahaara AI on Netlify. /api/status says whether the site's Netlify Function has a
// Groq key. Hosts without the function (Amplify, a local static server) answer 404,
// so AI stays off and every request remains inside this tab.
const groqReady=fetch('/api/status',{cache:'no-store'}).then(r=>r.ok?r.json():{}).then(d=>d?.ai===true).catch(()=>false);
async function groqCall(path,body){
 try{
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(!r.ok)return null;
  const value=await r.json();
  return value&&!value.fallback?value:null;
 }catch{return null}
}
async function withGroq(op,payload,value){
 if(!value||value.error||!['public','suggest','clusterBrief'].includes(op)||!await groqReady)return value;
 if(op==='public')return {...value,ai:true};
 if(op==='suggest'){
  // Same rule as the laptop server: only ask when local rules found nothing and the text is not negated.
  const msg=typeof payload.message==='string'?payload.message:'';
  if(!payload.ai||value.urgent||value.kind||!msg.trim()||/(?<!\S)(?:no|not|or|ya|या|nahi|nahin|नहीं)(?!\S)/.test(' '+msg.toLowerCase()+' '))return value;
  const extra=await groqCall('/api/intake',{message:msg,channel:payload.channel==='civic'?'civic':'private'});
  return extra&&(extra.kind||extra.area||extra.urgent)?{...value,...extra}:value;
 }
 const brief=await groqCall('/api/brief',payload);
 return brief?.brief?brief:value;
}

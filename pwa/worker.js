importScripts('/runtime/pyodide.js');
async function startPython(){
  const py=await loadPyodide({indexURL:'/runtime/'});
  await py.loadPackage('sqlite3');
  const source=await (await fetch('/simulation.json')).json();
  py.FS.mkdirTree('/demo/service');
  for(const [name,text] of Object.entries(source))py.FS.writeFile('/demo/'+name,text);
  py.runPython(`
import sys,json
sys.path.insert(0,'/demo')
import app
app.init()
app.weather=lambda *args: {'unavailable':True}
def simulate(raw):
    op, payload = json.loads(raw)
    try:
        return json.dumps(app.action(op, payload, app.KEY))
    except ValueError as e:
        return json.dumps({'error':str(e)})
`);
  return py.globals.get('simulate');
}
const ready=startPython();ready.then(()=>postMessage([0,true]),()=>postMessage([0,false]));
onmessage=async ({data:[id,op,payload]})=>{
  try{
    const run=await ready;
    postMessage([id, JSON.parse(run(JSON.stringify([op,payload])))]);
  }catch(e){
    console.error(String(e));
    postMessage([id,{error:'Cannot start local simulation. Check your connection and reload.'}]);
  }
};

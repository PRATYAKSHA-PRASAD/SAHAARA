from pathlib import Path as P
import json,shutil,sys,zipfile,re
try:
 from playwright.sync_api import sync_playwright
except ImportError:
 sync_playwright=None
out=P('../hosted')
out.mkdir(exist_ok=True)
existing_web=P('../Sahaara-AI-Web.zip')
def extract_from_web(prefixes,exact=()):
 if not existing_web.is_file():
  raise SystemExit(f'Missing {existing_web} and external runtime/browser-ai assets.')
 with zipfile.ZipFile(existing_web) as z:
  for member in z.namelist():
   if member in exact or any(member.startswith(p) for p in prefixes):
    dest=out/member
    dest.parent.mkdir(parents=True,exist_ok=True)
    with z.open(member) as src, open(dest,'wb') as dst:
     shutil.copyfileobj(src,dst)
def read(f):return P(f).read_text('utf8')
def write(f,s):(out/f).write_text(s,encoding='utf8')
for f in 'winter.css portal.css theme.css leaflet.css leaflet.js near.js guide-ai.js season.js tools.js street-index.json roads.json patna.svg skyline.svg shawl.png blankets.png reunion.png fog.png follow.png sample-street.png winter-en.mp4 winter-hi.mp4 gotu.ttf berkshireswash.ttf gotu-OFL.txt berkshireswash-OFL.txt Leaflet-LICENSE.txt LICENSE service/india.json pwa/worker.js pwa/bridge.js pwa/sw.js pwa/offline.html'.split():
 shutil.copyfile(f,out/P(f).name)
if P('../pwa-runtime').is_dir():
 shutil.copytree('../pwa-runtime',out/'runtime',dirs_exist_ok=True)
else:
 extract_from_web(('runtime/',))
files='app.py groq_guide.py conversations.py outreach.py context_local.py service/router.py service/civic.py service/referral.py service/india.json service/districts.json'.split()
write('simulation.json',json.dumps({f:read(f) for f in files},ensure_ascii=False))
write('sw.js',read('pwa/sw.js').replace('OFFLINE_PAGE',json.dumps(read('pwa/offline.html'))))
html=read('winter.html').replace('</head>','''<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/icon192.png"><link rel="icon" href="/icon192.png">
<script src="/bridge.js"></script></head>''').replace('<body>','''<body>
<div class="scopeBar"><span id="scope">Loading Sahaara… · India emergency 112 · Child helpline 1098 · No dispatch</span> <button hidden id="installDemo">Install Sahaara</button></div>''')
html=html.replace('<head>','<head>\n<base href="/">',1)
write('index.html',html)
# Static hosts have no server routes, so give each tab URL its own copy.
# Amplify redirects /desk to /desk/, which then serves desk/index.html.
ROUTES=('report','track','help','desk','donate')
for route in ROUTES:
 (out/route).mkdir(exist_ok=True)
 write(route+'/index.html',html)
s=read('winter.js')
s=s[:s.index(' const binary=payload')] + """ if(op==='weather')return cityConditions(payload.city);
 const value=await withGroq(op,payload,await simulate(op,payload));
 if(op==='public')document.getElementById('scope').textContent=t('Practice only · Use fictional details. Both roles share this tab. Reloading clears it. No dispatch.','केवल अभ्यास · काल्पनिक जानकारी दें। दोनों भूमिकाएँ इसी टैब में हैं। रीलोड करने पर डेटा मिट जाएगा।');
 if(value.error){
""" + s[s.index('  let reason=value.error'):]
# Reuse laptop file validation and recording. Never include inference requests.
controls=s[s.index(' let url,stream,rec,timer,blob,preview;'):s.index(" $('analyze').onclick=")]
controls=controls.replace(" if(voice)$('spoken').value=hi?'hi':'en';","")
controls=controls.replace(";$('analyze').disabled=!enabled","").replace("else $('analyze').disabled=!enabled","")
controls=controls.replace("$('analyze').disabled=true;","")
controls=controls.replace("cleanup();clearDraft();message();","cleanup();clear.hidden=true;message();")
controls=controls.replace("if(voice)$('note').value='';","").replace("clearDraft();$('note').value='';rec.start();","clear.click();rec.start();")
controls=controls.replace("blob=file;preview=el;","clear.hidden=false;blob=file;preview=el;el.style.maxWidth='100%';el.playsInline=true;")
controls=controls.replace("mp4|webm","mp4|webm|quicktime").replace("MP4 or WebM","MP4, MOV or WebM")
controls=controls.replace("if(url)URL.revokeObjectURL(url);","preview?.pause?.();if(url)URL.revokeObjectURL(url);")
controls=controls.replace("release=()=>{","release=()=>{window.removeEventListener('pagehide',stop);").replace(" let revision=0;"," window.addEventListener('pagehide',stop);let revision=0;")
assert "$('analyze')" not in controls
controls=controls.replace("const cleanup=()=>{","const cleanup=()=>{resetAI();").replace("release=()=>{","release=()=>{closeCamera();window.removeEventListener('pagehide',closeCamera);")
controls=controls.replace('safe.remove()','safe.remove();think.disabled=false').replace('clear.hidden=false;','clear.hidden=false;think.disabled=!voice;').replace('duration=el.duration','duration=file.recordedSeconds||el.duration')
controls=controls.replace("const id=++revision;","closeCamera();const id=++revision;")
s=s[:s.index('function media(){')]+read('pwa/media.js')+read('pwa/camera.js')+read('pwa/thinking.js')+controls+'\n}\n'+s[s.index('async function frames('):]
import sys,tempfile
sys.path.insert(0,str(P.cwd()))
import app
with tempfile.TemporaryDirectory() as tmp:
 app.DB=P(tmp)/'clean.sqlite'
 app.init()
 initial=app.action('public',{'city':'Patna'})
 initial['models']={'voice':True,'vision':True}
 initial['ai']=False  # Only /api/status may turn AI on, never the build machine's .env.
assert not initial['alerts']
fast="const value=await withGroq(op,payload,await simulate(op,payload));"
assert s.count(fast)==1
s=s.replace(fast,"const value=await withGroq(op,payload,(op==='public'&&(!data||!engineReady)&&payload.city==='Patna')?"+json.dumps(initial,ensure_ascii=False)+":await simulate(op,payload));")
# Netlify Function for Sahaara AI. Its lists, safety patterns and emergency
# replies come from the Python app so both editions follow one policy.
import groq_guide
from service import referral
policy=dict(areas=list(app.LOCAL)+['Patna','Delhi','Mumbai','Bengaluru','Kolkata'],kinds=app.KINDS,
            privateKinds=app.KINDS+[i for _,items in referral.GROUPS.values() for i in items],
            hazards=app.HAZARDS,bands=referral.BANDS,maxQuantity=app.MAX_QUANTITY,
            childRe=groq_guide._CHILD_RE.pattern,urgentRe=groq_guide._URGENT_RE.pattern,leftoverRe=groq_guide._LEFTOVER_RE.pattern,
            replies={lang:{code:groq_guide.emergency_precheck(sample,lang)['reply'] for code,sample in
                     (('urgent','accident'),('child','child'),('urgentChild','accident child'))} for lang in ('en','hi')})
fn=read('pwa/netlify-groq.mjs')
fn=re.sub(r'/\*SAHAARA\*/.*?/\*END\*/',lambda m:json.dumps(policy,ensure_ascii=False),fn,count=1,flags=re.S)
assert '/*SAHAARA*/' not in fn
functions=P('../netlify-functions');functions.mkdir(exist_ok=True)
(functions/'groq.mjs').write_text(fn,encoding='utf8')
s=s.replace("if($(which))$(which).click()","if($(which))$(which).click();else show(0).then(()=>$(which)?.click())")
write('winter.css',read('winter.css')+"""
#captureNow:disabled{opacity:.55} #media video{max-width:100%} #media button{white-space:normal} #media #think{margin-block:8px} #askAI{white-space:nowrap}

@media(max-width:700px){body #askAI{width:auto;min-width:48px;height:44px;padding:6px 11px;gap:5px;font-size:13px;border-radius:25px}body #askAI svg{width:19px;height:23px}body #media input{max-width:100%}body{padding-bottom:56px}}
#aiStatus{font-weight:600;margin:8px 0}
""")
s=s.replace("Voice typing','बोलकर लिखें","Voice note','आवाज़").replace("Read transcript','आवाज़ का पाठ पढ़ें","Suggest from text','लिखे संदेश से सुझाव")
s=s[:s.index(' <label>${t(\'Desk key\'')] + """ <p>${t('Try the coordinator role using only this tab’s fictional cases.','इसी टैब के काल्पनिक अनुरोध देखें।')}</p>
 <div class="actions"><button id="load">${t('Load cases','अनुरोध देखें')}</button><button class="outline" id="seedDemo">${t('Load sample cases','उदाहरण मामले देखें')}</button></div></article>
""" + s[s.index(' <article id="queue"'):]
s=s.replace(" $('key').value=key;","").replace("key=$('key').value;","key='practice';")
write('winter.js',s.replace('Practice only · Use fictional details. Both roles share this tab. Reloading clears it. No dispatch.','Practice only · Use fictional details. Both roles share this tab. Reload clears cases. No dispatch.'))
guide=read('guide-ai.js').replace("$(target).click()","$(target)?.click()")
guide=guide.replace("Voice typing','बोलकर लिखें","Voice note','आवाज़")
guide=re.sub(r'^\s*voice:t.*$',"  voice:t('Choose Voice note, record yourself and tap Transcribe. Check the suggested details. Audio stays on your device.','आवाज़ चुनें, अपनी आवाज़ रिकॉर्ड करें और जानकारी खुद लिखें।'),",guide,flags=re.M)
guide=re.sub(r'^\s*photo:t.*$',"  photo:t('Select Public hazard, then Photo / video. Preview a people-free scene and tap Suggest hazard. Check the result.','सार्वजनिक खतरा चुनें। बिना लोगों का दृश्य देखें और खतरा खुद चुनें।'),",guide,flags=re.M)
guide=guide.replace("if(/construction",r'''if(/garbage|trash|rubbish|litter|kachra|kooda|कचरा|कूड़ा/.test(q))return 'Street waste';
 if(/pothole|pot hole|damaged road|broken road|gaddha|गड्ढा/.test(q))return 'Road damage';
 if(/dense fog|thick fog|poor visibility|kohra|कोहरा/.test(q))return 'Dense fog';
 if(/street ?light.*(out|broken|off|dark)|बत्ती बंद/.test(q))return 'Broken streetlight';
 if(/road closure|road is closed|road closed|closed road/.test(q))return 'Road closure';
 if(/construction''')
guide=guide.replace("if(civicHint(s))",r'''if(/भोजन बचा|bacha hua khana|want to give|can i give|desire to donate/.test(s))return 'give';
  if(civicHint(s))''')
guide=guide.replace("if(leftover)return 'give';", """if(leftover)return 'give';
  if(/camera|permission|take (?:a )?picture|कैमरा/.test(s))return 'photo';
  if(/transcrib|voice note|microphone|आवाज़|आवाज/.test(s))return 'voice';
  if(/install|download the app|add to home|इंस्टॉल/.test(s))return 'install';
  if(/can.t find my code|lost my code|after reload|after refresh|code expired|कोड खो/.test(s))return 'session';
  if(/who sees|who can see|is (it|this) private|anonymous|गोपनीय/.test(s))return 'privacy';
  if(/cold|ठंड|thand|hungry|भूख|bhook|so raha|sleeping rough|no warm|nowhere to sleep/.test(s)&&!/donat|give|दान/.test(s)&&!civicHint(s))return 'private';""")
guide=guide.replace('child,urgent,urgentChild:',"""install:t('In Chrome use Install app or Add to Home screen. On iPhone use Safari, Share, then Add to Home Screen.','Chrome में ऐप इंस्टॉल करें। iPhone पर Safari में शेयर फिर होम स्क्रीन पर जोड़ें।'),
   session:t('Demo reports exist only in this tab until reload. A code cannot restore an earlier session.','रिपोर्ट इसी टैब में रीलोड होने तक रहती है। पुराना कोड वापस नहीं लाता।'),
   privacy:t('Cases stay in this tab. A reviewed public hazard can appear on this demo map. Leave out names and precise addresses.','मामले इसी टैब में हैं। समीक्षा के बाद सार्वजनिक खतरा नक्शे पर दिख सकता है। नाम और पता न दें।'),
   child,urgent,urgentChild:""")
guide=guide.replace('Select Public hazard, then Photo / video.', 'Select Public hazard, then Photo / video. Allow camera access in browser settings or choose a file.')
write('guide-ai.js',guide)
icons=[]
if sync_playwright is not None:
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome')
  page=b.new_page()
  mark=read('season.js').split("function stamp(){return '")[1].split("'}")[0]
  for n in [192,512]:
   page.set_content(f'<body style="margin:0"><div style="width:{n}px;height:{n}px;background:#fff3d5;padding:{int(n*.12)}px;box-sizing:border-box">{mark}</div>')
   page.locator('div').screenshot(path=str(out/f'icon{n}.png'))
   icons.append(dict(src=f'/icon{n}.png',sizes=f'{n}x{n}',type='image/png'))
  b.close()
else:
 extract_from_web((),exact=('icon192.png','icon512.png'))
 icons=[dict(src=f'/icon{n}.png',sizes=f'{n}x{n}',type='image/png') for n in (192,512)]
write('manifest.webmanifest',json.dumps(dict(name='Sahaara · Winter help demo',short_name='Sahaara',id='/',start_url='/',scope='/',display='standalone',background_color='#fff3d5',theme_color='#301628',icons=icons)))
# Only export the reviewed public assets, even in a reused build folder.
PUBLIC = """LICENSE
Leaflet-LICENSE.txt
berkshireswash-OFL.txt
berkshireswash.ttf
blankets.png
bridge.js
fog.png
follow.png
gotu-OFL.txt
gotu.ttf
guide-ai.js
icon192.png
icon512.png
index.html
india.json
leaflet.css
leaflet.js
manifest.webmanifest
near.js
offline.html
patna.svg
portal.css
reunion.png
roads.json
runtime/LICENSE.txt
runtime/pyodide-lock.json
runtime/pyodide.asm.js
runtime/pyodide.asm.wasm
runtime/pyodide.js
runtime/python_stdlib.zip
runtime/sqlite3-1.0.0-cp312-cp312-pyodide_2024_0_wasm32.whl
sample-street.png
season.js
shawl.png
simulation.json
skyline.svg
street-index.json
sw.js
theme.css
tools.js
winter-en.mp4
winter-hi.mp4
winter.css
winter.js
worker.js""".splitlines()
assets=P('../browser-ai')
models={f'ai/{n}':assets/n for n in 'transformers.min.js ort.min.js ort-wasm.wasm ort-wasm-simd.wasm CLIP.txt Transformers.txt Whisper.txt ORT.txt'.split()}
models['ai/vision.onnx']=assets/'vision.onnx'
models['ai/labels.json']=P('pwa/labels.json')
models['infer.js']=P('pwa/infer.js')
for n in 'config.json generation_config.json tokenizer.json tokenizer_config.json preprocessor_config.json encoder_model_quantized.onnx decoder_model_merged_quantized.onnx'.split():
 models['ai/whisper/'+('onnx/' if n.endswith('.onnx') else '')+n]=assets/'whisper'/n
if assets.is_dir():
 for name,src in models.items():
  (out/name).parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(src,out/name)
else:
 extract_from_web(('ai/',),exact=('infer.js',))
 (out/'ai/labels.json').parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(P('pwa/labels.json'),out/'ai/labels.json')
 shutil.copyfile(P('pwa/infer.js'),out/'infer.js')
for name in models:
 PUBLIC.append(name)
PUBLIC+=[route+'/index.html' for route in ROUTES]
if '--quick' in sys.argv:sys.exit()
with zipfile.ZipFile('../Sahaara-AI-Web.zip' ,'w',zipfile.ZIP_DEFLATED) as z:
 for name in PUBLIC:
  f=out/name
  if f.is_symlink() or not f.resolve().is_relative_to(out.resolve()):
   raise ValueError(name)
  z.write(f,name)

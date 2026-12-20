from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import sys,os,threading,ast
from pathlib import Path
examples=ast.literal_eval('{' + Path('guide_check.py').read_text('utf8').split('questions={')[1].split('}')[0]+'}')
if len(sys.argv)<2:
 os.chdir('../hosted')
 class Web(SimpleHTTPRequestHandler):
  def log_message(self,*args):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Web)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/'
else:url=sys.argv[1]
with sync_playwright() as pw:
 b=pw.chromium.launch_persistent_context('',channel='chrome',headless=True)
 p=b.new_page();p.set_viewport_size({'width':390,'height':844});p.emulate_media(reduced_motion='reduce')
 p.set_default_timeout(12000)
 p.on('pageerror',lambda e:print(str(e)[:200]))
 p.on('console',lambda e:print(e.text[-480:]) if e.type=='error' else None)
 p.on('request',lambda r:print('Unexpected',r.method) if r.method!='GET' else None)
 p.route('**/runtime/*',lambda r:r.abort())
 p.route('https://api.open-meteo.com/**',lambda r:r.abort())
 p.goto(url,wait_until='domcontentloaded',timeout=60000)
 from playwright.sync_api import expect
 p.click('#goHazard')
 expect(p.locator('#vision')).to_be_visible()
 print('First hazard click works with blocked Python runtime')
 assert p.locator('#askAI').evaluate("b=>parseFloat(getComputedStyle(b).fontSize)>10")
 print('Assistant label',p.inner_text('#askAI'))
 examples.update({'install':['how to install'], 'privacy':['who sees this?'], 'session':['I lost my code']})
 examples['private']+=['he has nowhere to sleep','thand lag rahi hai']
 examples['civic']+=['dense fog on road','road is closed','street light broken','trash pile','सड़क पर गड्ढा']
 examples['photo']+=['camera not opening']
 failures=[(q,k) for k,qs in examples.items() for q in qs if p.evaluate('q=>classify(q)',q)!=k]
 print(sum(map(len,examples.values())),failures)
 assert not failures
 p.click('#askAI')
 p.fill('#query','a tree has fallen')
 p.press('#query','Enter')
 expect(p.locator('#answer')).to_contain_text('Fallen tree')
 print('Assistant response OK')

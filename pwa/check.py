from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import sys,os,threading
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
 p.route('https://api.open-meteo.com/**',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 p.goto(url,wait_until='domcontentloaded',timeout=60000)
 p.wait_for_selector('#begin',timeout=45000)
 p.wait_for_function('document.querySelector(\'#scope\').textContent.includes(\'Practice only\')',timeout=60000)
 print('Loaded',p.inner_text('#scope'),p.evaluate('document.documentElement.scrollWidth'))
 print(p.context.new_cdp_session(p).send('Page.getInstallabilityErrors'))

 from playwright.sync_api import expect
 def click(name):p.get_by_role('button',name=name,exact=True).click()
 p.click('#allSteps')
 click('Hinglish')
 click('Read sample message')
 expect(p.locator('#qty')).to_have_value('3')
 click('Confirm private request →')
 expect(p.locator('#progress')).to_contain_text('Review')
 click('Response desk')
 click('Load cases')
 expect(p.locator('#cases')).to_contain_text('Blankets')
 p.locator('#cases details summary').filter(has_text='Optional local stock').first.click()
 click('Match & reserve')
 expect(p.locator('#cases .proof')).to_contain_text('River Hub')
 print(p.inner_text('#cases')[:230])
 click('Donate')
 print(p.inner_text('#panel')[:100])
 print(p.evaluate('navigator.serviceWorker.getRegistrations().then(x=>x.map(y=>y.scope))'));p.wait_for_function('!!navigator.serviceWorker.controller',timeout=6000);print('Controlled')
 p.context.set_offline(True)
 p.reload(wait_until='domcontentloaded')
 print(p.inner_text('body')[:88])
 assert 'Offline' in p.inner_text('body')

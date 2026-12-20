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
 p=b.new_page();p.set_viewport_size({'width':1366,'height':844});p.emulate_media(reduced_motion='reduce')
 p.set_default_timeout(12000)
 p.on('pageerror',lambda e:print(str(e)[:200]))
 p.on('console',lambda e:print(e.text[-480:]) if e.type=='error' else None)
 p.on('request',lambda r:print('Unexpected',r.method) if r.method!='GET' else None)
 #p.route('https://api.open-meteo.com/**',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 p.goto(url,wait_until='domcontentloaded',timeout=60000)
 p.wait_for_selector('#begin',timeout=45000)
 p.wait_for_function('document.querySelector(\'#scope\').textContent.includes(\'Practice only\')',timeout=60000)
 print('Loaded',p.inner_text('#scope'),p.evaluate('document.documentElement.scrollWidth'))
 print(p.context.new_cdp_session(p).send('Page.getInstallabilityErrors'))

 from playwright.sync_api import expect
 def click(name):p.get_by_role('button',name=name,exact=True).click()

 print('weather',p.evaluate("cityConditions('Patna')"))
 click('Donate')
 p.fill('#amount','30000');p.select_option('#pickup','Danapur')
 p.click('#offer')
 expect(p.locator('#progress')).to_contain_text('Verify quantity')
 click('Response desk');click('Load cases')
 p.once('dialog',lambda d:d.accept() if d.type=='confirm' and '30' in d.message else d.dismiss())
 click('Simulate NGO quantity check');click('Accept offer')
 expect(p.locator('#cases')).to_have_text('No open cases.')
 print('Bulk offer verified and accepted')
 click('Report')
 p.click('#allSteps')
 click('Public hazard')
 p.select_option('#area','Gandhi Maidan')
 p.select_option('#kind','Open manhole')
 click('Send for review')
 expect(p.locator('#progress')).to_contain_text('Review')
 assert not p.evaluate("simulate('public',{}).then(d=>d.alerts.length)")
 click('Response desk');click('Load cases')
 click('Verify & publish')
 expect(p.locator('#cases')).to_contain_text('Published')
 print('Hazards',p.evaluate("simulate('public',{}).then(d=>d.alerts)"))
 p.reload(wait_until='domcontentloaded')
 p.wait_for_function("document.querySelector('#scope').textContent.includes('Practice only')",timeout=60000)
 assert not p.evaluate("simulate('public',{}).then(d=>d.alerts.length)")
 print('Reload cleared demo data')

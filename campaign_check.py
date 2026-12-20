"""Run in an isolated browser using synthetic reports and weather fixtures."""
from pathlib import Path
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep checks local and deterministic.
import app,tempfile,threading

from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw,app.ThreadingHTTPServer(('127.0.0.1',0),app.Web) as server:
 app.DB=Path(tmp)/'test'
 app.Web.log_message=lambda *a:None
 app.init()
 threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  b=pw.chromium.launch(channel='chrome')
  p=b.new_page(permissions=['geolocation'],geolocation={'latitude':19.0721,'longitude':72.8833,'accuracy':15},viewport={'width':1366,'height':810})
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(12000)
  calls=[]
  def weather(route):
   payload=route.request.post_data_json
   calls.append(payload)
   route.fulfill(json=response)
  p.route('**/weather',weather)
  response=dict(code=1,is_day=True,temperature=25,at='2026-12-19T10:00')
  p.goto(f'http://127.0.0.1:{server.server_port}/')
  # Guard the approved identity and split hero against regressions.
  assert p.locator('#word [data-mark="circle"] circle').count()==3
  assert p.locator('#askAI [data-mark="dialogue"]').count()==1
  assert p.locator('#art .drift').count()==5
  assert not p.locator('#motion').count()
  assert p.locator('#art').evaluate('e=>e.getAnimations({subtree:true}).length>0')
  assert p.locator('#filmPoster').bounding_box()['x'] > p.locator('.film h2').bounding_box()['x']
  assert not p.locator('[data-art]').count()
  assert p.locator('#filmPoster').evaluate("e=>e.tagName==='DIV'")
  p.click('#learn')
  p.locator('#guide video').evaluate('e=>e.play()')
  p.wait_for_selector('#guide[open] video')
  p.wait_for_function("document.querySelector('#guide video').currentTime>0")
  p.click('#backGuide')
  assert p.locator('#overview .privacyNote').is_visible()
  assert p.locator('#overview').bounding_box()['y'] < p.locator('#intake').bounding_box()['y']
  p.click('#allSteps')
  p.wait_for_selector('#note')
  p.click('#startHere')
  p.wait_for_function("live?.city==='Mumbai'")
  p.get_by_text('25°C',exact=True).first.wait_for()
  assert calls[0]=={'city':'Patna'} and calls[-1]=={'city':'Mumbai'},calls
  print('Location request',calls)
  assert p.input_value('#area')=='Mumbai'
  hero=p.inner_text('#motto')
  assert 'when someone stops' in hero or 'जब कोई रुकता है' in hero,hero
  for code,temp,day in [(45,7,True),(65,21,True),(95,22,True),(0,38,True),(3,8,True),(0,12,False)]:
   response.update(code=code,temperature=temp,is_day=day)
   p.evaluate('()=>{live=null;weather()}')
   p.get_by_text(f'{temp}°C',exact=True).first.wait_for()
   assert hero==p.inner_text('#motto')
   assert p.inner_text('#seasonLine')=='Let’s make winter warm for everyone.'
  print('Six weather conditions retained the winter message')
  assert not app.action('public',{})['alerts']
  p.fill('#writeNeed','Help reading a timetable')
  assert p.is_checked('#more input[value="Other assistance"]')
  p.check('#more input[value="Meals"]')
  assert p.locator('#more input:checked').count()==2
  p.uncheck('#more input[value="Meals"]')
  p.click('#submit')
  p.wait_for_selector('#progress')
  assert 'timetable' in p.inner_text('#progress')
  assert 'timetable' in str(app.action('desk',{},app.KEY))
  assert 'timetable' not in str(app.action('public',{}))
  print('Write-in alone reaches desk and tracking only')
  p.click('#nav button:first-child')
  p.click('#language')
  for width in [360,390,768,1024,1366]:
   p.set_viewport_size({'width':width,'height':824})
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
  assert not errors,errors
  print('Hindi widths and browser errors checked')
  b.close()
 finally:
  server.shutdown()

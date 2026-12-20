"""Exercise guided reporting and on-device navigation with fictional prompts."""
from pathlib import Path
import tempfile, threading
from playwright.sync_api import sync_playwright,expect
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep checks local and deterministic.
import app
questions={
 'child':['I found a lost child','An unattended boy near the gate','एक बच्चा खो गया','ek bacha akela hai','बच्चा रास्ता भूल गया है','bachcha kho gaya'],
 'urgent':['Someone is trapped under a fallen tree','An accident on the road','Someone is unconscious','घायल व्यक्ति','ambulance needed'],
 'urgentChild':['injured child near a pothole'],
 'civic':['a tree has fallen','ped gir gaya','सड़क पर पेड़ गिर गया है','road under construction','a branch fell across the path','There is a pothole','How can I report an open manhole?', 'सड़क पर कचरा है','sadak band hai'],
 'private':['someone needs a blanket','a family is homeless','कंबल चाहिए','kambal chahiye'],
 'track':['where can I check the status?','How can I reply to a message?'],
 'give':['Can I donate blankets?','मेरे पास खाना बचा है','khana bacha hai','भोजन बचा है'],
 'map':['How can I find nearby services?'],
 'photo':['upload a photo'],
 'voice':['How do I record audio?'],
 'unsure':['No tree has fallen','xyz123','I am not sure']
}
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw,app.ThreadingHTTPServer(('127.0.0.1',0),app.Web) as server:
 app.DB=Path(tmp)/'test'
 app.Web.log_message=lambda *a:None
 app.init()
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(channel='chrome')
 errors=[]
 for width in [1366,390]:
  p=b.new_page(viewport={'width':width,'height':820})
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(6000)
  p.goto(f'http://127.0.0.1:{server.server_port}/')
  p.wait_for_selector('#private')
  if width==1366:
   failed=[]
   for label,examples in questions.items():
    for q in examples:
     got=p.evaluate('q=>classify(q)',q)
     if got!=label:failed.append((q,label,got))
   print('Prompts',sum(map(len,questions.values())), 'misses',ascii(failed),flush=True)
  p.click('#askAI')
  p.click('[data-q="0"]')
  expect(p.locator('#answer')).to_contain_text('1098')
  assert not p.locator('[data-route]').count()
  p.fill('#query','A tree has fallen')
  p.press('#query','Enter')
  p.click('[data-route="civic"]')
  expect(p.locator('#kind')).to_have_value('Fallen tree')
  p.select_option('#kind','Road closure')
  p.click('#toPlace')
  expect(p.locator('#recap')).to_contain_text('Road closure')
  p.select_option('#area','Danapur')
  p.click('#submit')
  p.wait_for_selector('#progress')
  assert not app.action('public',{})['alerts']
  p.click('#nav button:first-child')
  p.click('#private')
  p.fill('#writeNeed','Help reading a bus timetable')
  p.click('#toPlace')
  p.click('#backDetails')
  assert 'timetable' in p.input_value('#writeNeed')
  p.click('#toPlace')
  p.select_option('#area','Danapur')
  p.click('#submit')
  expect(p.locator('#progress')).to_contain_text('timetable')
  assert 'timetable' not in str(app.action('public',{}))
  assert not errors,errors
  print(width,'passed guided private and public requests')
  p.close()
 b.close()
 server.shutdown()
 assert not failed,failed

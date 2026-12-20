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
 b=pw.chromium.launch_persistent_context('',channel='chrome',headless=True,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page();p.set_viewport_size({'width':390,'height':844});p.emulate_media(reduced_motion='reduce')
 p.on('console',lambda e:print(e.text[:240]) if e.type=='warning' else None)
 p.set_default_timeout(12000)
 errors=[];writes=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:writes.append(r.method) if r.method!='GET' else None)

 p.on('request',lambda r:print('Unexpected',r.method) if r.method!='GET' else None)
 p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 p.goto(url,wait_until='domcontentloaded',timeout=60000)
 p.wait_for_selector('#begin',timeout=45000)
 p.wait_for_function('document.querySelector(\'#scope\').textContent.includes(\'Practice only\')',timeout=60000)
 print('Loaded',p.inner_text('#scope'),p.evaluate('document.documentElement.scrollWidth'))
 print(p.context.new_cdp_session(p).send('Page.getInstallabilityErrors'))

 from playwright.sync_api import expect
 def click(name):p.get_by_role('button',name=name,exact=True).click()

 from pathlib import Path
 import io,wave
 p.click('#allSteps')
 assert not p.locator('#vision').count()
 p.click('#voice')
 p.click('#record')
 expect(p.locator('#record')).to_have_text('Stop recording')
 p.wait_for_timeout(1250)
 p.click('#record')
 expect(p.locator('#preview audio')).to_be_visible()
 p.click('#clearMedia')
 assert not p.locator('#preview audio').count()
 print('Mock microphone, playback control, clear OK')
 def audio(seconds):
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setparams((1,2,16000,0,'NONE',''))
        w.writeframes(bytes(32000*seconds))
    return dict(name='example.wav',mimeType='audio/wav',buffer=out.getvalue())
 p.set_input_files('#file',audio(24))
 expect(p.locator('#preview')).to_contain_text('Trim')
 p.set_input_files('#file',audio(2))
 expect(p.locator('#preview audio')).to_be_visible()
 import os
 if os.getenv('SAHAARA_TEST_WAV'):
  p.set_input_files('#file',os.environ['SAHAARA_TEST_WAV'])
  p.click('#think')
  p.wait_for_function("!document.querySelector('#think').disabled",timeout=160000)
  print('Voice',p.inner_text('#aiStatus'),p.input_value('#note'))
  assert p.input_value('#note').strip()
 if os.getenv('SAHAARA_TEST_HINDI'):
  p.select_option('#speechLang','hi')
  p.fill('#note','')
  p.set_input_files('#file',os.environ['SAHAARA_TEST_HINDI'])
  p.click('#think')
  p.wait_for_function("!document.querySelector('#think').disabled",timeout=160000)
  print('Hindi speech',p.inner_text('#aiStatus'),p.input_value('#note'))
  assert p.input_value('#note').strip()
 p.fill('#note','Patna Junction par 3 kambal chahiye')
 p.click('#read')
 expect(p.locator('#qty')).to_have_value('3')
 print('Audio 24s rejected, 2s accepted, manual draft passed')
 click('Public hazard')
 p.click('#vision')
 assert p.locator('#still').get_attribute('capture')=='environment'
 assert p.locator('#clip').get_attribute('capture')=='environment'
 p.set_input_files('#file',dict(name='bad.jpg',mimeType='image/jpeg',buffer=b'not an image'))
 expect(p.locator('#preview')).to_contain_text('Cannot read')
 p.click('#snap')
 p.click('#captureNow')
 p.wait_for_timeout(400);print('PRE',p.inner_text('#preview'),errors);p.click('#reveal')
 expect(p.locator('#preview img')).to_be_visible()
 p.click('#film')
 p.click('#captureNow')
 p.wait_for_timeout(1100)
 p.click('#captureNow')
 p.wait_for_timeout(400);print('PRE',p.inner_text('#preview'),errors);p.click('#reveal')
 expect(p.locator('#preview video')).to_be_visible()
 print('Camera and silent video passed')
 p.click('#sample')
 expect(p.locator('#preview img')).to_be_visible()
 p.click('#think')
 p.wait_for_function("!document.querySelector('#think').disabled",timeout=160000)
 print('Vision',p.inner_text('#aiStatus'),p.input_value('#kind'))
 assert p.input_value('#kind')=='Street waste'
 p.set_input_files('#file',str(Path(__file__).resolve().parents[2]/'demo-street-test.mp4'))
 p.wait_for_timeout(400);print('PRE',p.inner_text('#preview'),errors);p.click('#reveal')
 expect(p.locator('#preview video')).to_be_visible()
 p.click('#think')
 p.wait_for_function("!document.querySelector('#think').disabled",timeout=160000)
 print('Video',p.inner_text('#aiStatus'))
 assert p.input_value('#kind')=='Street waste'
 p.select_option('#kind','Open manhole')
 p.select_option('#area','Danapur')
 click('Send for review')
 expect(p.locator('#progress')).to_contain_text('Review')
 assert not writes and not errors,(writes,errors)
 print('Private photo block, corrupt file, photo, sample, video, hazard review, no POST passed')

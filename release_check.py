"""Isolated browser checks with synthetic data, no contacts or real location."""
import tempfile,threading,io,wave
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep browser checks local and deterministic.
import app

def check(browser,host):
    p=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
    p.set_default_timeout(15000)
    p.route('https://**',lambda route:route.abort())
    p.route('**/weather',lambda route:route.fulfill(json={'unavailable':True}))
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(host)
    p.wait_for_selector('#begin')
    for width in [1366,768,390,360]:
        p.set_viewport_size({'width':width,'height':844})
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        print(width,p.evaluate("""Array.from(document.querySelectorAll('#nav button,#learn,#chooseCity,#startHere,#askAI'),x=>x.offsetHeight)"""),flush=True)
        assert p.evaluate("document.querySelector('#nav').offsetHeight<90")
    p.set_viewport_size({'width':390,'height':844})
    p.click('#begin')
    assert p.locator('#vision').count()==0
    p.click('#voice')
    def upload(name,mime,content,error):
        p.set_input_files('#file',dict(name=name,mimeType=mime,buffer=content))
        expect(p.locator('#preview')).to_contain_text(error)
        expect(p.locator('#analyze')).to_be_disabled()
    raw=io.BytesIO()
    with wave.open(raw,'wb') as f:
        f.setparams((1,2,8000,0,'NONE','NONE'));f.writeframes(bytes(30*16000))
    upload('long.wav','audio/wav',raw.getvalue(),'20 seconds')
    upload('empty.wav','audio/wav',b'','empty')
    upload('broken.webm','video/webm',b'broken','Cannot read')
    p.click('#goHazard');p.click('#vision')
    upload('readme.txt','text/plain',b'hello','text/plain')
    upload('broken.png','image/png',b'broken','Cannot read')
    upload('large.jpg','image/jpeg',bytes(21*1024*1024),'21 MB')
    for amount in (3000,1000000):
        p.locator('#nav [data-page="4"]').click()
        p.fill('#amount',str(amount));p.select_option('#pickup','Danapur')
        p.click('#offer')
        expect(p.locator('#progress')).to_contain_text('Verify quantity')
        p.evaluate("""navigator.clipboard.writeText=async t=>{window.copiedOK=t===document.querySelector('#code').value}""")
        p.click('#copyCode')
        expect(p.locator('#copied')).to_have_text('Copied')
        assert p.evaluate('window.copiedOK')
    p.locator('#nav [data-page="3"]').click()
    assert app.KEY not in p.content()
    p.fill('#key',app.KEY);p.click('#load')
    expect(p.locator('#cases')).to_contain_text('1 → 3001')
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('Mobile bulk offers, privacy, file errors and copy callback passed')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw,app.ThreadingHTTPServer(('127.0.0.1',0),app.Web) as server:
        app.DB=Path(tmp)/'test'
        app.Web.log_message=lambda *a:None
        app.init()
        threading.Thread(target=server.serve_forever,daemon=True).start()
        b=pw.chromium.launch(channel='chrome')
        try:check(b,f'http://127.0.0.1:{server.server_port}/')
        finally:
            b.close()
            server.shutdown()

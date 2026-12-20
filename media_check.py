"""Opt-in local browser tests. Use --vision or --audio with a synthetic WAV."""
from pathlib import Path
import argparse,threading,tempfile,subprocess
from playwright.sync_api import sync_playwright,expect
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep checks local and deterministic.
import app,context_local

def check(page,base,opts,tmp):
    page.on('pageerror',lambda exc:print(str(exc)))
    page.set_default_timeout(18000)
    page.goto(base)
    page.click('#allSteps')
    if opts.audio:
        page.click('#voice')
        page.select_option('#spoken',opts.spoken)
        page.set_input_files('#file',opts.audio)
        expect(page.locator('#preview audio')).to_be_visible()
        page.click('#analyze')
        expect(page.locator('#analyze')).to_be_enabled(timeout=110000)
        message=page.input_value('#note')
        print('Synthetic audio',ascii(message),ascii(page.inner_text('#msg')),ascii(page.inner_text('#hint')))
        assert message.strip()
        page.fill('#note','Patna Junction par 3 kambal chahiye')
        page.click('#read')
        expect(page.locator('#area')).to_have_value('Patna Junction')
        page.reload()
    if opts.vision:
        page.click('#goHazard')
        page.click('#vision')
        page.click('#sample')
        expect(page.locator('#analyze')).to_be_enabled()
        page.click('#analyze')
        expect(page.locator('#analyze')).to_be_enabled(timeout=100000)
        print('Photo result',page.input_value('#kind'),page.inner_text('#hint'),page.inner_text('#msg'))
        expect(page.locator('#kind')).to_have_value('Street waste')
        expect(page.locator('#area')).to_have_value('')
        # A silent test clip repeats the exact synthetic input. No camera or microphone needed.
        video=str(tmp/'street.mp4')
        subprocess.run([str(context_local.PY),'-I','-c',"""
import av,sys
from PIL import Image
im=Image.open('sample-street.png').convert('RGB').resize((512,512))
with av.open(sys.argv[1],'w') as file:
 stream=file.add_stream('libx264',rate=10)
 stream.cctx.width=stream.cctx.height=512
 stream.cctx.pix_fmt='yuv420p'
 for i in range(20):
  for packet in stream.encode(av.VideoFrame.from_image(im)):file.mux(packet)
 for packet in stream.encode():file.mux(packet)
""",video],check=True,cwd=app.ROOT)
        page.set_input_files('#file',video)
        expect(page.locator('#analyze')).to_be_disabled()
        page.click('#reveal')
        page.click('#analyze')
        expect(page.locator('#analyze')).to_be_enabled(timeout=100000)
        print('Video result',page.input_value('#kind'),page.inner_text('#hint'),page.inner_text('#msg'))
        expect(page.locator('#kind')).to_have_value('Street waste')
    assert not app.action('desk',{},app.KEY)
    assert not app.action('public',{})['alerts']
    print('No automatic submission or publication.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--audio',type=Path)
    parser.add_argument('--spoken',choices=['hi','en','auto'],default='en')
    parser.add_argument('--vision',action='store_true')
    opts=parser.parse_args()
    if not (opts.audio or opts.vision):parser.error('choose --vision or --audio PATH')
    with tempfile.TemporaryDirectory() as folder,sync_playwright() as pw:
        tmp=Path(folder)
        app.DB=tmp/'test.sqlite'
        app.init()
        with app.ThreadingHTTPServer(('127.0.0.1',0),app.Web) as server:
            server.daemon_threads=False
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(channel='chrome',headless=True)
            try:
                check(browser.new_page(),f'http://127.0.0.1:{server.server_port}/',opts,tmp)
            finally:
                browser.close()
                server.shutdown()

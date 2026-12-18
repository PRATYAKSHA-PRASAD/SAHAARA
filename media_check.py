"""Opt-in local browser tests. Pass a synthetic speech WAV with --audio and/or use --vision."""
from pathlib import Path
import argparse,threading,tempfile,subprocess
from playwright.sync_api import sync_playwright,expect
import app,context_local

def check(page,base,opts,tmp):
    page.on('pageerror',lambda exc:print(str(exc)))
    page.set_default_timeout(8000)
    page.goto(base)
    if opts.audio:
        page.click('#voice')
        page.select_option('#spoken','en')
        page.set_input_files('#file',opts.audio)
        expect(page.locator('#preview audio')).to_be_visible()
        page.click('#analyze')
        expect(page.locator('#analyze')).to_be_enabled(timeout=100000)
        message=page.input_value('#note')
        assert message.strip(),page.inner_text('#msg')
        print('Synthetic audio',ascii(message))
        page.click('#read')
        expect(page.locator('#read')).to_be_enabled()
        print('Draft fields',page.input_value('#kind'),page.input_value('#area'),page.input_value('#qty'))
        if 'Putna Junction' in message:
            expect(page.locator('#area')).to_have_value('')
            page.fill('#note',message.replace('Putna Junction','Patna Junction'))
            page.click('#read')
            expect(page.locator('#area')).to_have_value('Patna Junction')
            expect(page.locator('#kind')).to_have_value('Blankets')
            expect(page.locator('#qty')).to_have_value('3')
            print('Simulated manual correction restored all three fields.')
    if opts.vision:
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

"""Integration rehearsal. Uses mocked location and an isolated database."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep checks local and deterministic.
import app,threading,tempfile,os

def check(browser,port):
    p=browser.new_page(viewport={'width':390,'height':844},has_touch=True,
        permissions=['geolocation'],geolocation={'latitude':25.62123,'longitude':85.05012,'accuracy':50})
    p.set_default_timeout(12000)
    posts=[]
    p.on('request',lambda r:posts.append(r.post_data) if r.url.endswith(('/new','/offer')) else None)
    p.goto(f'http://127.0.0.1:{port}/')
    p.click('#allSteps')
    def click(name):p.get_by_role('button',name=name,exact=True).click()
    def desk():
        click('Response desk')
        p.fill('#key',app.KEY)
        p.click('#load')
    p.click('#civic')
    p.click('#vision')
    p.click('#writeInstead')
    expect(p.locator('#note')).to_be_visible()
    expect(p.locator('#private')).to_have_attribute('aria-pressed','true')
    p.click('#civic')
    p.click('#vision')
    p.click('#sample')
    p.click('#analyze')
    expect(p.locator('#kind')).to_have_value('Street waste',timeout=95000)
    p.click('#street',position={'x':126,'y':120})
    expect(p.locator('#area')).not_to_have_value('')
    p.fill('#searchArea','Danapur')
    p.locator('#hits button').first.click()
    expect(p.locator('#area')).to_have_value('Danapur')
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if os.getenv('MAP_SCREEN'):p.locator('.placePicker').screenshot(path=os.environ['MAP_SCREEN'])
    p.click('#submit')
    expect(p.locator('#progress')).to_contain_text('Review')
    assert not app.action('public',{})['alerts']
    desk()
    click('Verify & publish')
    expect(p.locator('#cases .proof')).to_contain_text('Sanitation desk',timeout=115000)
    print('Street waste reviewed and routed',app.action('public',{})['alerts'])
    click('Donate')
    p.click('#locate')
    expect(p.locator('#pickup')).to_have_value('Danapur')
    p.context.set_geolocation({'latitude':0,'longitude':0})
    p.click('#locate')
    expect(p.locator('#pickup')).to_have_value('')
    p.context.set_geolocation({'latitude':25.62123,'longitude':85.05012})
    p.click('#locate')
    expect(p.locator('#pickup')).to_have_value('Danapur')
    p.click('#offer')
    expect(p.locator('#progress')).to_contain_text('Pickup area · Danapur')
    desk()
    expect(p.locator('#cases')).to_contain_text('Pickup area · Danapur')
    assert len(posts)==2 and all('25.62' not in a and '85.05' not in a for a in posts)
    print('Map tap, GPS simulation, out-of-range rejection and private pickup passed',posts)
    p.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder,sync_playwright() as pw:
        app.DB=Path(folder)/'demo.sqlite'
        app.init()
        with app.ThreadingHTTPServer(('127.0.0.1',0),app.Web) as server:
            server.daemon_threads=False
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(channel='chrome')
            try:check(browser,server.server_port)
            finally:
                browser.close()
                server.shutdown()

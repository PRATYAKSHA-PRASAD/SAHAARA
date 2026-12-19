"""Two isolated browser tabs, synthetic geolocation, and a fictional referral."""
from map_check import app,threading,Path,tempfile,sync_playwright,expect,os

def check(browser,port):
    root=f'http://127.0.0.1:{port}/'
    errors=[]
    p=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,
      permissions=['geolocation'],geolocation={'latitude':19.0721,'longitude':72.8833,'accuracy':15})
    s=browser.new_page(viewport={'width':1366,'height':768})
    for tab in (p,s):
        tab.on('pageerror',lambda exc:errors.append(str(exc)))
        tab.set_default_timeout(12000)
        tab.goto(root)
    p.click('#learn')
    expect(p.locator('#guide li')).to_have_count(7)
    p.click('#backGuide')
    expect(p.locator('#voice')).to_have_count(0)
    p.click('#street .leaflet-control-zoom-in')
    p.fill('#searchArea','Mumbai')
    p.locator('#hits button').first.click()
    expect(p.locator('#area')).to_have_value('Mumbai')
    p.click('#locate')
    expect(p.locator('#sharePin')).to_be_enabled()
    p.check('#sharePin')
    p.fill('#locality','Demo neighbourhood')
    p.select_option('#kind','Warm clothing')
    p.click('#more summary')
    for need in ['Meals','Drinking water','Shelter beds']:
        p.check('#more input[value="'+need+'"]')
    p.fill('#description','A group needs somewhere warm for the evening.')
    p.check('#consent')
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    p.click('#submit')
    expect(p.locator('#progress')).to_contain_text('Drinking water')
    code=p.input_value('#code')
    s.locator('#nav button').nth(3).click()
    s.fill('#key',app.KEY)
    s.click('#load')
    def desk(title):s.get_by_role('button',name=title,exact=True).click()
    desk('Refer for assessment')
    expect(s.locator('#cases .proof')).to_contain_text('Joint support desk',timeout=115000)
    desk('View consented pin')
    expect(s.locator('#cases')).to_contain_text('Private demo pin')
    p.get_by_role('button',name='Stop sharing pin').click()
    expect(s.locator('#cases')).not_to_contain_text('Private demo pin',timeout=10000)
    desk('Simulate desk acknowledgement')
    s.fill('#cases .chat textarea','Could you clarify which supplies are needed first?')
    s.click('#cases .send')
    expect(p.locator('#progress .lines')).to_contain_text('clarify',timeout=12000)
    p.fill('#progress .chat textarea','Food and water first.')
    p.click('#progress .send')
    expect(s.locator('#cases .lines')).to_contain_text('Food and water first.',timeout=15000)
    s.fill('#cases .chat textarea','Can you estimate the size of the group?')
    s.click('#cases .send')
    expect(s.locator('#cases [data-case-action=close]')).to_be_hidden()
    desk('Simulate independent team check')
    desk('Mark resolved')
    expect(s.locator('#cases')).to_have_text('No open cases.')
    assert app.action('track',dict(id=code))['status']=='Resolved'
    assert not errors,errors
    print('Mobile reporter + desktop desk passed: search, zoom, mocked location, revoke, four needs, private thread, independent check and closure.')
    p.close()
    s.close()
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

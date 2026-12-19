"""Private referral, anonymous question and outcome rehearsal."""
from map_check import app,threading,Path,tempfile,sync_playwright,expect,os

def check(browser,port):
    p=browser.new_page(viewport={'width':390,'height':844},has_touch=True)
    p.on('pageerror',lambda e:print(str(e)))
    p.set_default_timeout(9000)
    p.goto(f'http://127.0.0.1:{port}/')
    p.click('#allSteps')
    def click(name):p.get_by_role('button',name=name,exact=True).click()
    def desk():
        click('Response desk')
        p.fill('#key',app.KEY)
        p.click('#load')
    def track():
        click('Track')
        p.fill('#code',code)
        p.click('#track')
    click('Group in need')
    p.click('#read')
    expect(p.locator('#area')).to_have_value('Boring Road')
    p.fill('#note','There are several people here who need warm clothes')
    p.click('#read')
    expect(p.locator('#kind')).to_have_value('Warm clothing')
    expect(p.locator('#qty')).to_be_hidden()
    p.fill('#searchArea','boring road')
    p.locator('#hits button').first.click()
    expect(p.locator('#area')).to_have_value('Boring Road')
    p.check('#consent')
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if os.getenv('FLOW_SCREEN'):p.locator('#review').screenshot(path=os.environ['FLOW_SCREEN'])
    p.click('#submit')
    expect(p.locator('#progress')).to_contain_text('Review')
    code=p.input_value('#code')
    desk()
    click('Request nearest NGO')
    expect(p.locator('#cases .proof')).to_contain_text('Winter outreach',timeout=115000)
    click('NGO accepts')
    click('Ask about group size')
    expect(p.locator('#cases')).to_contain_text('Awaiting reply')
    track()
    p.select_option('#answerBand','6–10')
    click('Reply privately')
    expect(p.locator('#answer')).to_have_count(0)
    desk()
    expect(p.locator('#cases')).to_contain_text('6–10')
    click('Mark resolved')
    expect(p.locator('#cases')).to_have_text('No open cases.')
    track()
    click('Still needed')
    expect(p.locator('#progress .line')).to_contain_text('Acknowledged')
    desk()
    expect(p.locator('#cases')).to_contain_text('Still needed')
    click('Mark resolved')
    expect(p.locator('#cases')).to_have_text('No open cases.')
    track()
    click('Help received')
    expect(p.locator('#outcome button')).to_have_count(0)
    assert not app.action('public',{})['alerts']
    assert [p['stock'] for p in app.action('public',{})['partners']]==[r[-1] for r in app.SEED]
    print('Private assessment, question, reply, reopening and confirmation passed. Stock unchanged.')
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

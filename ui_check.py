"""Run with Python Playwright and installed Chrome. Uses a separate loopback port."""
import re
import tempfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import os
os.environ.setdefault('GROQ_API_KEY','')  # Keep browser checks local and deterministic.
import app

def exercise(browser, width, height, port):
    page = browser.new_page(viewport=dict(width=width,height=height),
                            is_mobile=width<500, has_touch=width<500)
    page.set_default_timeout(6000)
    host='localhost' if width<500 else '127.0.0.1'
    page.on('pageerror',lambda e:print('Browser error',ascii(str(e))))
    page.goto(f'http://{host}:{port}/')
    page.wait_for_selector('#private',timeout=20000)
    def click(name):
        page.get_by_role('button',name=name,exact=True).click()
        if name=='Response desk':
            # The key stays in memory for this tab until "Clear & lock".
            expect(page.locator('#key')).to_have_value(re.compile(r'^$|^'+re.escape(app.KEY)+'$'))
            # Returning to an unlocked desk already loads cases automatically.
            if not page.input_value('#key'):
                page.fill('#key',app.KEY)
                click('Load cases')
        if name=='Track':
            expect(page.locator('#code')).to_have_value('')
            page.fill('#code',ticket)
            click('Check status')
    def fits():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for number in ['112','1098']:
        expect(page.get_by_text(number,exact=True)).to_be_in_viewport()
    page.click('#allSteps')
    page.wait_for_selector('#note',timeout=20000)
    for sample,area,kind,qty in [('हिन्दी','Gandhi Maidan','Blankets','5'),
                                 ('English','Danapur','Meals','2')]:
        click(sample)
        expect(page.locator('#qty')).to_have_value('')
        click('Read sample message')
        for field,expected in [('area',area),('kind',kind),('qty',qty)]:
            expect(page.locator('#'+field)).to_have_value(expected)
    click('Hinglish')
    click('Read sample message')
    expect(page.locator('#qty')).to_have_value('3')
    fits()
    page.get_by_role('button',name='Confirm private request →').evaluate('(b)=>{b.click();b.click()}')
    ticket=page.input_value('#code')
    expect(page.locator('#progress')).to_contain_text('Review')
    click('Response desk')
    expect(page.locator('#cases')).to_contain_text('Blankets')
    expect(page.locator('#cases section')).to_have_count(1)
    assert 'publish' not in page.inner_text('#cases')
    click('Hold for verification')
    expect(page.locator('#cases')).to_contain_text('Checking')
    expect(page.get_by_role('button',name='Match & reserve')).to_have_count(0)
    click('Return to review')
    page.locator('#cases details summary').filter(has_text='Optional local stock').first.click()
    click('Match & reserve')
    try:
        expect(page.locator('#cases .proof')).to_contain_text('River Hub',timeout=115000 if app.SAM else 6000)
    except AssertionError:
        print(page.inner_text('#msg'))
        raise
    fits()
    if app.SAM:
        expect(page.locator('#msg')).to_have_text('Reserved via SAM local verified')
    page.select_option('#inbox','River Hub')
    click('Simulate desk acknowledgement')
    expect(page.locator('#cases')).to_contain_text('Acknowledged')
    click('Mark resolved')
    expect(page.locator('#cases')).to_have_text('No open cases.')
    click('Track')
    expect(page.locator('#progress')).to_contain_text('Resolved')
    click('Find help')
    expect(page.locator('#panel')).not_to_contain_text('9 available')
    assert app.action('inventory',{},app.KEY)[1]['stock']==9
    print(width, 'SAM' if app.SAM else 'Python', 'River Hub 12 -> 9, Resolved',flush=True)
    click('Donate')
    page.fill('#amount','2')
    click('Generate Bag Tag & Submit')
    expect(page.locator('#progress')).to_contain_text('Review')
    click('Response desk')
    click('Accept offer')
    expect(page.locator('#cases')).to_have_text('No open cases.')
    click('Find help')
    expect(page.locator('#panel')).not_to_contain_text('3 available')
    assert app.action('inventory',{},app.KEY)[0]['stock']==3
    click('Report')
    page.fill('#note','Danapur no 2 meals')
    click('Read sample message')
    expect(page.locator('#qty')).to_have_value('')
    expect(page.locator('#msg')).to_contain_text('Choose what you noticed')
    for field in ['#kind','#area']:
        expect(page.locator(field)).to_have_value('')
    expect(page.locator('#qty')).to_be_hidden()
    click('Confirm private request →')
    expect(page.locator('#hint')).to_contain_text('Choose what you noticed')
    click('Public hazard')
    page.select_option('#area','Gandhi Maidan')
    page.select_option('#kind','Open manhole')
    click('Send for review')
    expect(page.locator('#progress')).to_contain_text('Review')
    assert not app.action('public',{})['alerts']
    click('Response desk')
    click('Verify & publish')
    expect(page.locator('#cases')).to_contain_text('Published',timeout=115000 if app.SAM else 6000)
    click('Find help')
    expect(page.locator('#alerts')).to_contain_text('Open manhole')
    expect(page.locator('#map')).to_contain_text('Open manhole')
    fits()
    print(width, 'offer, moderation and map passed')
    before=page.inner_text('#publicPlaces')
    click('Report')
    click('Private assistance')
    click('Read sample message')
    expect(page.locator('#qty')).to_have_value('3')
    page.fill('#qty','13')
    click('Confirm private request →')
    ticket=page.input_value('#code')
    expect(page.locator('#progress')).to_contain_text('Review')
    click('Response desk')
    page.locator('#cases details summary').filter(has_text='Optional local stock').first.click()
    click('Match & reserve')
    expect(page.locator('#msg')).to_contain_text('Case stays open for review',timeout=115000)
    click('Track')
    expect(page.locator('#progress')).to_contain_text('Review')
    click('Find help')
    expect(page.locator('#publicPlaces')).to_have_text(before,use_inner_text=True)
    expect(page.locator('#panel')).not_to_contain_text('9 available')
    assert app.action('inventory',{},app.KEY)[1]['stock']==9
    print(width,'shortage in Review, unchanged map and stock')
    click('Response desk')
    expect(page.locator('#cases')).to_contain_text('Review')
    click('Clear & lock')
    page.locator('#nav').get_by_role('button',name='Track',exact=True).click()
    expect(page.locator('#code')).to_have_value('')
    click('Report')
    click('Private assistance')
    page.fill('#note','accident near Patna Junction')
    expect(page.locator('#hint')).to_contain_text('112')
    expect(page.locator('#submit')).to_be_hidden()
    page.locator('#language').click()
    expect(page.locator('#private')).to_contain_text('निजी')
    page.click('#private')
    page.click('.samples button[lang=hi]')
    page.locator('#read').click()
    expect(page.locator('#qty')).to_have_value('5')
    fits()
    page.click('#language')
    expect(page.locator('#nav button')).to_have_text(['Report','Donate','Track','Find help','Response desk'])
    page.locator('#nav button').nth(1).click()
    page.select_option('#supply','Meals')
    page.fill('#amount','0')
    page.click('#offer')
    expect(page.locator('#amountError')).to_contain_text('whole number')
    page.fill('#amount','30000')
    page.select_option('#pickup','Patliputra Kurji Road')
    page.click('#offer')
    expect(page.locator('#progress')).to_contain_text('Bulk offer received')
    ticket=page.input_value('#code')
    click('Response desk')
    expect(page.locator('[data-case-action=credit]')).to_have_count(0)
    page.once('dialog',lambda d:d.accept())
    page.click('[data-case-action=verifyOffer]')
    expect(page.locator('[data-case-action=credit]')).to_be_visible()
    assert app.action('inventory',{},app.KEY)[4]['stock']==40
    page.click('[data-case-action=credit]')
    expect(page.locator('[data-case-action=credit]')).to_have_count(0)
    assert app.action('inventory',{},app.KEY)[4]['stock']==30040
    click('Track')
    assert app.action('track',dict(id=ticket))['status']=='Accepted'
    print(width,'bulk verification, acceptance and tracking passed',flush=True)
    page.close()

if __name__ == '__main__':
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        with app.ThreadingHTTPServer(('127.0.0.1',0),app.Web) as server:
            server.daemon_threads=False
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:
                for width,height in [(1366,768),(390,844)]:
                    app.DB=Path(tmp)/str(width)
                    app.init()
                    exercise(browser,width,height,server.server_port)
            finally:
                server.shutdown()
                browser.close()

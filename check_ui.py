import sys, os, tempfile, threading
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'Source_Code'))
tmp=tempfile.TemporaryDirectory()
os.environ['HOP_DB']=tmp.name+'/ui.db'
import app,core
core.init()
with core.database() as db:
    for i,book in enumerate(['B01','B02','B03']):
        db.execute("INSERT INTO loans(id,npm,book,status,reason,notified) VALUES(?,?,?,'Disetujui','Buku siap dibaca',CURRENT_TIMESTAMP)",(str(i),'26063100'+str(1+i//2),book))
server=make_server('127.0.0.1',0,app.app)
threading.Thread(target=server.serve_forever,daemon=True).start()
screens = Path('artifacts')
screens.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge')
    p=browser.new_page(has_touch=True,viewport={'width':1200,'height':900})
    p.goto('http://127.0.0.1:'+str(server.server_port))
    p.wait_for_selector('.online')
    p.locator('.taken').first.hover()
    assert '001' in p.locator('.boardNote').inner_text()
    p.screenshot(path=screens / 'Katalog.png',full_page=True)
    p.screenshot(path=screens / 'Koleksi.png',clip={'x':0,'y':0,'width':1200,'height':750})
    p.locator('.tabs button').nth(2).click()
    assert p.locator('.tile').count()==3
    p.locator('.tile').first.click()
    assert p.input_value('[name=book]')=='B01'
    assert p.evaluate("document.querySelector('link[rel=icon]').href.endsWith('/hoplib.svg') && document.querySelector('nav img').naturalWidth>0")
    c=p.get_by_role('combobox')
    def verify(side):
        before=p.locator('form').bounding_box()
        button=p.locator('form [type=submit]').bounding_box()
        c.click()
        menu=p.locator('#titles').bounding_box()
        assert p.locator('form').bounding_box()==before
        assert p.locator('form [type=submit]').bounding_box()==button
        assert menu['y']>=0 and menu['y']+menu['height']<=p.viewport_size['height']
        assert (menu['y']<c.bounding_box()['y'])==side
        print(p.viewport_size,side,menu)
    p.evaluate('scrollTo(0,document.body.scrollHeight)')
    verify(True)
    p.locator('main').screenshot(path=screens / 'Dropdown.png',animations='disabled')
    c.press('Escape')
    assert not p.locator('#titles').is_visible()
    p.set_viewport_size({'width':1200,'height':360})
    c.evaluate("el=>el.scrollIntoView({block:'start'})")
    verify(False)
    c.press('ArrowDown')
    c.press('Enter')
    assert p.input_value('[name=book]')=='B02'
    for w in [390,320]:
        p.set_viewport_size({'width':w,'height':844})
        p.locator('.taken').first.tap()
        assert '001' in p.locator('.boardNote').inner_text()
        if w==390:p.screenshot(path=screens / 'KatalogMobile.png',full_page=True)
        c.evaluate("el=>el.scrollIntoView({block:'center'})")
        verify(True)
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.get_by_role('option',name='Sistem Terdistribusi').tap()
        assert p.input_value('[name=book]')=='B01'
    browser.close()
server.shutdown()
print('UI PASS')

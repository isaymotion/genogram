"""Screenshots of the free Android app (Plus card, locked buttons). Usage: python3 -I plus_shots.py <android www> <out folder>"""
import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
import os; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tests','t_190.py')).read(); MOCK=src.split('MOCK = """')[1].split('"""')[0]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=sys.argv[1]));threading.Thread(target=s.serve_forever,daemon=True).start()
U='http://127.0.0.1:%d/index.html'%s.server_port
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2); ctx.add_init_script(MOCK)
    ctx.route('**/js/capacitor.js',lambda r:r.fulfill(status=200,content_type='application/javascript',body=''))
    pg=ctx.new_page(); pg.goto(U); pg.wait_for_timeout(1500); pg.evaluate("localStorage.setItem('g:v1:introSeen','true')"); pg.reload(); pg.wait_for_timeout(1800)
    pg.click('[data-act="sample-n"][data-n="0"]'); pg.wait_for_timeout(900)
    pg.screenshot(path=sys.argv[2]+'/s1_view.png')
    pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); pg.wait_for_timeout(300); pg.screenshot(path=sys.argv[2]+'/s2_viewbottom.png')
    pg.click('[data-act="pdf"]'); pg.wait_for_timeout(400); pg.screenshot(path=sys.argv[2]+'/s3_sheet.png'); pg.keyboard.press('Escape')
    pg.evaluate("location.hash=location.hash.replace('/view','')"); pg.wait_for_timeout(500)
    pg.click('.member__head'); pg.wait_for_timeout(400); pg.evaluate("document.querySelector('.member.is-open').scrollIntoView()"); pg.wait_for_timeout(200); pg.screenshot(path=sys.argv[2]+'/s4_member.png')
    pg.evaluate("document.documentElement.setAttribute('data-theme','dark')"); pg.click('[data-act="sample"]') if False else None
    pg.evaluate("location.hash='#/about'"); pg.wait_for_timeout(500); pg.evaluate("document.querySelector('[data-act=plus]').scrollIntoView({block:'center'})"); pg.screenshot(path=sys.argv[2]+'/s5_about_dark.png')
    b.close()

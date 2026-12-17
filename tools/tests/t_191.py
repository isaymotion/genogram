"""1.9.1 review code for Genogram Plus. Usage: GENO_REVIEW_CODE=<code> python3 -I t_191.py <android www> <ios www>
The code is NOT in this public repo (it is in the private claude.ai project handoff). Without it, the right-code checks are skipped.
The Android www (built with `node build-web.js android`) is the free app with the Plus upgrade; the iOS www must stay fully open.
Capacitor and the store plugin are mocked in the page, like t_native.py."""
import os, sys, threading, http.server, functools, base64, struct
from playwright.sync_api import sync_playwright
AND, IOS = sys.argv[1], sys.argv[2]
def serve(d):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/index.html' % s.server_port
UA, UI = serve(AND), serve(IOS)
MOCK = """
window.__prefs = JSON.parse(sessionStorage.getItem('__prefs') || '{}'); window.__shared = []; window.__files = [];
window.__owned = sessionStorage.getItem('__owned') === '1'; window.__buys = 0;
function savePrefs(){ sessionStorage.setItem('__prefs', JSON.stringify(window.__prefs)); }
window.Capacitor = { isNativePlatform: () => true, registerPlugin: (n) => ({
 Preferences: { set: ({key,value}) => { __prefs[key]=value; savePrefs(); return Promise.resolve(); }, remove: ({key}) => { delete __prefs[key]; savePrefs(); return Promise.resolve(); },
   keys: () => Promise.resolve({keys:Object.keys(__prefs)}), get: ({key}) => Promise.resolve({value: key in __prefs ? __prefs[key] : null}) },
 Filesystem: { writeFile: (o) => { __files.push(o); return Promise.resolve({uri:'file:///cache/'+o.path}); } },
 Share: { share: (o) => { __shared.push(o); return Promise.resolve({}); } },
 NativeBiometric: { isAvailable: () => Promise.resolve({isAvailable:true}), verifyIdentity: () => Promise.resolve() },
 NativePurchases: {
   getPurchases: () => Promise.resolve({purchases: __owned ? [{productIdentifier:'genogram_plus', purchaseState:'1'}] : []}),
   restorePurchases: () => Promise.resolve(),
   getProducts: () => Promise.resolve({products:[{identifier:'genogram_plus', priceString:'₱249.00'}]}),
   purchaseProduct: (o) => { __buys++; if (o.productIdentifier !== 'genogram_plus') return Promise.reject(new Error('id')); __owned = true; sessionStorage.setItem('__owned','1'); return Promise.resolve({productIdentifier:o.productIdentifier, purchaseState:'1'}); },
   addListener: () => Promise.resolve({remove(){}}) } }[n]) };
"""
res = []; errs = []
def ok(name, cond): res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name)
def png_h(b64):
    raw = base64.b64decode(b64); return struct.unpack('>II', raw[16:24]) if raw[:8] == b'\x89PNG\r\n\x1a\n' else (0, 0)
with sync_playwright() as p:
    b = p.chromium.launch()
    def page(url, owned=False):
        ctx = b.new_context(viewport={'width': 1200, 'height': 900}); ctx.add_init_script(MOCK if not owned else "sessionStorage.setItem('__owned','1');" + MOCK)
        ctx.route('**/js/capacitor.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body='/* mocked */'))
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        pg.goto(url); pg.wait_for_selector('[data-act="sample"], [data-act="intro-next"], #welcome', timeout=15000); pg.wait_for_timeout(1900)
        pg.evaluate("localStorage.setItem('g:v1:introSeen','true')"); pg.reload(); pg.wait_for_timeout(1900)
        return pg
    CODE = os.environ.get('GENO_REVIEW_CODE', '')
    pg = page(UA)
    pg.evaluate("location.hash = '#/about'"); pg.wait_for_timeout(400); pg.click('[data-act="plus"]'); pg.wait_for_timeout(300)
    ok('android: Plus card has "Have a code?"', pg.is_visible('[data-plus-act="code"]') and not pg.is_visible('#plus-code-in'))
    pg.click('[data-plus-act="code"]'); pg.wait_for_timeout(200)
    ok('tapping it shows the code box', pg.is_visible('#plus-code-in'))
    pg.fill('#plus-code-in', 'GENO-AAAA-BBBB-CCCC'); pg.click('[data-plus-act="redeem"]'); pg.wait_for_timeout(1500)
    ok('a wrong code is refused, Plus stays off', 'did not work' in pg.inner_text('#plus-status') and pg.evaluate('GenoNative.plus') is False)
    pg.fill('#plus-code-in', ''); pg.click('[data-plus-act="redeem"]'); pg.wait_for_timeout(300)
    ok('an empty code does nothing', pg.evaluate('GenoNative.plus') is False)
    ok('the code is not in the app files', not CODE or CODE.upper().replace('-', '')[4:] not in open(os.path.join(AND, 'js', 'native.js')).read().upper())
    if CODE:
        pg.fill('#plus-code-in', CODE.lower().replace('-', ' ')); pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
        ok('the right code (any case, spaces) turns Plus on', pg.evaluate('GenoNative.plus') is True and not pg.evaluate("!!document.getElementById('plus-sheet')"))
        pg.reload(); pg.wait_for_timeout(3000)
        ok('Plus stays on after restart although the store says not bought', pg.evaluate('GenoNative.plus && __owned === false'))
        pg.evaluate("location.hash = '#/about'"); pg.wait_for_timeout(400)
        ok('About says Plus is on', 'Genogram Plus is on' in pg.inner_text('main'))
    else:
        print('SKIP right-code checks (set GENO_REVIEW_CODE)')
    pg2 = page(UI)
    ok('ios: no Plus, no code anywhere', pg2.evaluate("!window.GENO_FREEMIUM && !GenoNative.redeemCode") and 'Have a code' not in pg2.content())
    ok('no console errors', not errs) or print(errs[:5])
    b.close()
print('%d of %d passed' % (sum(1 for _, c in res if c), len(res)))

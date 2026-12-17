"""1.9.0 Genogram Plus. Usage: python3 -I t_190.py <android www> <ios www>
The Android www (built with `node build-web.js android`) is the free app with the Plus upgrade; the iOS www must stay fully open.
Capacitor and the store plugin are mocked in the page, like t_native.py."""
import sys, threading, http.server, functools, base64, struct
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
    # ---------- Android, free ----------
    pg = page(UA)
    ok('android: free mode on, Plus off', pg.evaluate('window.GENO_FREEMIUM === true && GenoNative.plus === false'))
    ok('android: store price read', pg.evaluate("GenoNative.plusPrice") == '₱249.00')
    pg.click('[data-act="sample-n"][data-n="0"]'); pg.wait_for_timeout(700)
    ok('sample family draws fully (twins, loss, enmeshed line on the chart)', pg.evaluate("document.querySelectorAll('#canvas svg *').length") > 100)
    ok('Save PDF and Share file are marked Plus', pg.evaluate("!!document.querySelector('[data-act=pdf][data-plus]') && !!document.querySelector('[data-act=sharefile][data-plus]')"))
    pg.click('[data-act="pdf"]'); pg.wait_for_timeout(300)
    ok('Save PDF opens the Plus card, nothing saved', pg.evaluate("!!document.getElementById('plus-sheet') && __shared.length === 0"))
    ok('Plus card shows the store price', '₱249.00' in pg.inner_text('#plus-sheet'))
    pg.click('[data-plus-act="close"]'); pg.wait_for_timeout(200)
    pg.click('[data-act="sharefile"]'); pg.wait_for_timeout(300)
    ok('Share file opens the Plus card', pg.evaluate("!!document.getElementById('plus-sheet') && __shared.length === 0")); pg.keyboard.press('Escape')
    ok('Move people, household outline locked; notes read-only', pg.evaluate("!!document.querySelector('[data-act=movemode][data-plus]') && !!document.querySelector('[data-tog=household][data-plus]') && document.querySelector('textarea[data-k=notes]').readOnly"))
    pg.click('[data-act="png"]'); pg.wait_for_timeout(1500)
    free_png = pg.evaluate("__files.length ? __files[__files.length-1] : null")
    ok('Save picture works in the free app', free_png and free_png['path'].endswith('.png'))
    fw, fh = png_h(free_png['data']) if free_png else (0, 0)
    # family step: locked relatives and symbols
    pg.click('.actionbar a[href$="' + "" + '"]') if False else pg.evaluate("location.hash = location.hash.replace('/view','')"); pg.wait_for_timeout(500)
    pg.click('[data-act="add"][data-rel=""]'); pg.wait_for_timeout(400)
    rel = 'select[data-k="rel"]'
    ok('relationship list marks Plus relatives', pg.evaluate("(() => { const s=[...document.querySelectorAll('select[data-k=rel]')].pop(); const o=v=>[...s.options].find(x=>x.value===v); return o('Male cousin').dataset.plus==='1' && !o('Father').dataset.plus && !o('Paternal grandmother').dataset.plus && o('Pet').dataset.plus==='1'; })()"))
    n0 = pg.evaluate("JSON.parse(localStorage.getItem('g:v1:charts')).byId[document.querySelector('.editor').dataset.chart].family.filter(m=>m.rel==='Male cousin').length")
    pg.evaluate("(() => { const s=[...document.querySelectorAll('select[data-k=rel]')].pop(); s.value='Male cousin'; s.dispatchEvent(new Event('input',{bubbles:true})); })()"); pg.wait_for_timeout(500)
    n1 = pg.evaluate("JSON.parse(localStorage.getItem('g:v1:charts')).byId[document.querySelector('.editor').dataset.chart].family.filter(m=>m.rel==='Male cousin').length")
    ok('choosing a Plus relative is blocked and opens the card', n1 == n0 and pg.evaluate("!!document.getElementById('plus-sheet')")); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.evaluate("(() => { const s=[...document.querySelectorAll('select[data-k=rel]')].pop(); s.value='Son'; s.dispatchEvent(new Event('input',{bubbles:true})); })()"); pg.wait_for_timeout(500)
    ok('choosing a free relative works', pg.evaluate("JSON.parse(localStorage.getItem('g:v1:charts')).byId[document.querySelector('.editor').dataset.chart].family.some(m=>m.rel==='Son' && !m.name)"))
    ok('Twin, medical illness, birth year locked for the new son', pg.evaluate("(() => { const e=document.querySelector('.member.is-open'); return !!e.querySelector('[data-tog=twin][data-plus]') && !!e.querySelector('[data-tog=med][data-plus]') && e.querySelector('input[data-k=born]').readOnly; })()"))
    ok('couple list: divorced free, engagement Plus', pg.evaluate("(() => { const s=document.querySelector('select[data-k=parentsRel]'); const o=v=>[...s.options].find(x=>x.value===v); return !o('Divorce').dataset.plus && o('Engagement').dataset.plus==='1'; })()"))
    ok('values already in the sample keep their place (selected option not marked)', pg.evaluate("[...document.querySelectorAll('select option[selected][data-plus]')].length === 0"))
    # lines step
    pg.evaluate("location.hash = location.hash + '/lines'"); pg.wait_for_timeout(500)
    ok('line kinds: Close free, Hostile and abuse Plus', pg.evaluate("(() => { const s=document.querySelector('select[data-k=type]'); const o=v=>[...s.options].find(x=>x.value===v); return !o('Close').dataset.plus && !o('Cut off / estranged').dataset.plus && o('Hostile').dataset.plus==='1' && o('Physical abuse toward').dataset.plus==='1'; })()"))
    # About and What's new
    pg.evaluate("location.hash = '#/about'"); pg.wait_for_timeout(400)
    ok('About shows the Plus card with Restore', pg.evaluate("!!document.querySelector('[data-act=plus]') && !!document.querySelector('[data-act=plus-restore]')"))
    pg.evaluate("location.hash = '#/privacy'"); pg.wait_for_timeout(400)
    ok('privacy page explains the purchase', 'Genogram Plus' in pg.inner_text('main'))
    pg.evaluate("location.hash = '#/whats-new'"); pg.wait_for_timeout(400)
    t = pg.inner_text('main'); ok("What's new: the free-app entry only", 'Genogram is free, with Genogram Plus' in t and 'Small improvements' not in t)
    # buy
    pg.evaluate("location.hash = '#/about'"); pg.wait_for_timeout(300); pg.click('[data-act="plus"]'); pg.wait_for_timeout(200)
    pg.click('[data-plus-act="buy"]'); pg.wait_for_timeout(1800)
    ok('buying turns Plus on and closes the card', pg.evaluate("GenoNative.plus === true && !document.getElementById('plus-sheet') && __buys === 1"))
    ok('saved on the phone for offline use', pg.evaluate("__prefs['geno-plus']") == '1')
    ok('nothing is marked Plus any more', pg.evaluate("document.querySelectorAll('[data-plus]').length === 0"))
    pg.evaluate("location.hash = '#/'"); pg.wait_for_timeout(300); pg.click('[data-act="sample-n"][data-n="0"]'); pg.wait_for_timeout(700)
    ok('with Plus: no locks on the chart page', pg.evaluate("document.querySelectorAll('[data-plus]').length === 0"))
    pg.click('[data-act="png"]'); pg.wait_for_timeout(1500)
    plus_png = pg.evaluate("__files[__files.length-1]"); pw, ph = png_h(plus_png['data'])
    ok('free picture has the extra “Made with Genogram” strip', fw == pw and fh > ph > 0)
    n = pg.evaluate('__shared.length'); pg.click('[data-act="pdf"]'); pg.wait_for_timeout(1500)
    ok('with Plus: Save PDF saves', pg.evaluate('__shared.length') == n + 1 and pg.evaluate("__files[__files.length-1].path").endswith('.pdf'))
    pg.context.close()
    # refund: the phone says Plus, the store does not -> off after the check
    pg = page(UA); pg.evaluate("__prefs['geno-plus']='1'; sessionStorage.setItem('__prefs', JSON.stringify(__prefs))"); pg.reload(); pg.wait_for_timeout(2600)
    ok('a refunded purchase turns Plus off', pg.evaluate('GenoNative.plus === false') and pg.evaluate("__prefs['geno-plus']") == '')
    pg.context.close()
    # restore on a new phone
    pg = page(UA, owned=True)
    ok('owned on the account: Plus turns on by itself at start', pg.evaluate('GenoNative.plus === true'))
    pg.context.close()
    # ---------- iOS: everything open ----------
    pg = page(UI)
    ok('ios: no free mode', pg.evaluate('!window.GENO_FREEMIUM'))
    pg.click('[data-act="sample-n"][data-n="0"]'); pg.wait_for_timeout(700)
    locks = pg.evaluate("document.querySelectorAll('[data-plus]').length")
    pg.evaluate("location.hash = location.hash.replace('/view','')"); pg.wait_for_timeout(400); pg.click('[data-act="add"][data-rel=""]'); pg.wait_for_timeout(300)
    locks += pg.evaluate("document.querySelectorAll('[data-plus]').length + [...document.querySelectorAll('option')].filter(o=>/· Plus/.test(o.textContent)).length")
    pg.evaluate("location.hash = location.hash + '/lines'"); pg.wait_for_timeout(400); locks += pg.evaluate("document.querySelectorAll('[data-plus], .plus-tag').length")
    ok('ios: nothing locked anywhere', locks == 0)
    pg.evaluate("location.hash = '#/about'"); pg.wait_for_timeout(300)
    ok('ios: no Plus on About', 'Genogram Plus' not in pg.inner_text('main'))
    pg.evaluate("location.hash = '#/whats-new'"); pg.wait_for_timeout(300)
    t = pg.inner_text('main'); ok("ios: What's new shows the neutral entry", 'Small improvements' in t and 'Plus' not in t)
    pg.evaluate("location.hash = '#/privacy'"); pg.wait_for_timeout(300)
    ok('ios: privacy page has no Plus row', 'Genogram Plus' not in pg.inner_text('main'))
    pg.context.close()
    b.close()
ok('no console errors', not errs); errs and print(errs[:5])
print('%d of %d passed' % (sum(1 for r in res if r[1]), len(res)))

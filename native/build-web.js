/* Copies the website (the repo root) into native/www for the phone app, and changes index.html so that
   js/native.js starts first: it restores saved genograms from the phone's own storage, then loads the app.
   Run: node build-web.js ios|android   (from native/). Nothing here changes the website itself.
   Store rule: the iOS build must not mention the other store or its system, and the Android build must not mention
   Apple's. The platform's words are removed below, then every text file in www is checked and the build stops on a hit. */
const fs = require('fs'), path = require('path');
const PLATFORM = process.argv[2] || 'ios';
if (!['ios', 'android'].includes(PLATFORM)) throw new Error('usage: node build-web.js ios|android');
// The Android app is free with a one-time in-app upgrade (Genogram Plus); the iOS app is paid upfront with everything open.
const FREEMIUM = PLATFORM === 'android';
const root = path.resolve(__dirname, '..'), out = path.join(__dirname, 'www');
const COPY = ['index.html', 'css', 'js', 'data', 'fonts', 'icons'];
fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out);
for (const f of COPY) fs.cpSync(path.join(root, f), path.join(out, f), { recursive: true });
fs.copyFileSync(path.join(__dirname, 'js', 'native.js'), path.join(out, 'js', 'native.js'));
// Capacitor's JS runtime: the native bridge alone has no registerPlugin(), so without this js/native.js
// cannot reach the Share, Filesystem, Preferences or Face ID plugins (Save PDF / picture / file did nothing).
fs.copyFileSync(require.resolve('@capacitor/core/dist/capacitor.js'), path.join(out, 'js', 'capacitor.js'));
let html = fs.readFileSync(path.join(out, 'index.html'), 'utf8');
const re = /<script src="((?:data|js)\/[^"]+\.js)"><\/script>\s*/g, list = [];
html = html.replace(re, (m, src) => { list.push(src); return ''; });
if (!list.includes('js/app.js')) throw new Error('index.html: app scripts not found');
html = html.replace('<link rel="manifest" href="manifest.webmanifest">', '')
  .replace('</body>', '<script>window.GENO_SCRIPTS = ' + JSON.stringify(list) + ';' + (FREEMIUM ? ' window.GENO_FREEMIUM = true;' : '') + '</script>\n<script src="js/capacitor.js"></script>\n<script src="js/native.js"></script>\n</body>');
// web-only Apple home-screen tags are not needed inside the app
html = html.replace(/\s*<meta name="apple-[^>]*>/g, '').replace(/\s*<link rel="apple-touch-icon"[^>]*>/g, '');
fs.writeFileSync(path.join(out, 'index.html'), html);
fs.rmSync(path.join(out, 'icons', 'apple-touch-icon.png'), { force: true });
const cssPath = path.join(out, 'css', 'app.css');
fs.writeFileSync(cssPath, fs.readFileSync(cssPath, 'utf8').replace(/-apple-system,/g, ''));
// Words that must not appear in each store's build (Capacitor's own runtime, js/capacitor.js, is framework code and skipped)
const BANNED = {
  ios: /google play|play store|play console|\bandroid\b|chrome/i,
  android: /\bapple\b|apple-|app store|appstore|\bios\b|\biphone|\bipad\b|face id|touch id|testflight|safari|xcode|macos/i
}[PLATFORM];
const hits = [];
(function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const f = path.join(dir, e.name), rel = path.relative(out, f);
    if (e.isDirectory()) { walk(f); continue; }
    if (rel === path.join('js', 'capacitor.js') || !/\.(html|js|css|json|txt|webmanifest|svg)$/i.test(e.name)) continue;
    fs.readFileSync(f, 'utf8').split('\n').forEach((line, i) => { const m = line.match(BANNED); if (m) hits.push(rel + ':' + (i + 1) + ': "' + m[0] + '"'); });
  }
})(out);
if (hits.length) { console.error('Store wording check FAILED for ' + PLATFORM + ':\n  ' + hits.join('\n  ')); process.exit(1); }
console.log('store wording check passed for ' + PLATFORM);
console.log('www ready: ' + list.length + ' app scripts load after js/native.js');

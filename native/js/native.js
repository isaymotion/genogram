/* Phone app only. Copied into www/ by build-web.js; never on the website.
   1. Keeps a copy of every saved item (keys starting "g:v1:") in the phone's own app storage (Capacitor Preferences),
      because the phone may clear a web view's storage when space runs low. If the web view's copy is gone, it is restored.
   2. window.GenoNative.save(): writes a picture, PDF, genogram file or backup to the cache and opens the native share sheet.
   3. window.GenoNative.bio / bioCheck(): face or fingerprint unlock for the passcode lock.
   4. Only in the free app (window.GENO_FREEMIUM, set by build-web.js for one store): the one-time upgrade “Genogram Plus”.
      GenoNative.plus (true once bought), plusPrice (the store's price text), buyPlus() -> 'ok' | 'pending' | 'fail',
      restorePlus() -> true | false. The purchase is handled by the store on the phone: no server, no account of ours.
      The last known answer is kept in the phone's storage (key "geno-plus", not a g:v1: key) so Plus works offline;
      the store is asked again at every start, and a refunded purchase turns Plus off. Event "genoplus" when it changes.
   Then it loads the app's own scripts (window.GENO_SCRIPTS) in order. */
(function () {
  'use strict';
  var PFX = 'g:v1:', C = window.Capacitor;
  function loadApp() {
    var list = (window.GENO_SCRIPTS || []).slice();
    (function next() {
      var src = list.shift(); if (!src) return;
      var s = document.createElement('script'); s.src = src; s.async = false;
      s.onload = next; s.onerror = next; document.body.appendChild(s);
    })();
  }
  if (!C || !C.isNativePlatform || !C.isNativePlatform() || !C.registerPlugin) { loadApp(); return; }
  var Prefs = C.registerPlugin('Preferences'), Files = C.registerPlugin('Filesystem'), Share = C.registerPlugin('Share'), Bio = C.registerPlugin('NativeBiometric');
  var SP = Storage.prototype, rawSet = SP.setItem, rawDel = SP.removeItem;
  function mine(st, k) { return st === window.localStorage && typeof k === 'string' && k.indexOf(PFX) === 0; }
  SP.setItem = function (k, v) { rawSet.call(this, k, v); if (mine(this, k)) Prefs.set({ key: k, value: String(v) }).catch(function () {}); };
  SP.removeItem = function (k) { rawDel.call(this, k); if (mine(this, k)) Prefs.remove({ key: k }).catch(function () {}); };

  function localKeys() { var a = [], i, k; for (i = 0; i < localStorage.length; i++) { k = localStorage.key(i); if (k && k.indexOf(PFX) === 0) a.push(k); } return a; }
  function restore() {
    var have = localKeys();
    if (have.length) {   // the web view still has everything: make sure the phone's copy matches
      return Promise.all(have.map(function (k) { return Prefs.set({ key: k, value: localStorage.getItem(k) }); }));
    }
    return Prefs.keys().then(function (r) {
      var keys = (r && r.keys || []).filter(function (k) { return k.indexOf(PFX) === 0; });
      return Promise.all(keys.map(function (k) { return Prefs.get({ key: k }).then(function (g) { if (g && g.value != null) rawSet.call(localStorage, k, g.value); }); }));
    });
  }
  function toB64(data) {
    var bytes = typeof data === 'string' ? new TextEncoder().encode(data) : (data instanceof Uint8Array ? data : new Uint8Array(data));
    var out = '', i, step = 0x8000;
    for (i = 0; i < bytes.length; i += step) out += String.fromCharCode.apply(null, bytes.subarray(i, i + step));
    return btoa(out);
  }
  window.GenoNative = {
    bio: false,
    save: function (data, name) {
      var safe = String(name || 'genogram').replace(/[\/\\:*?"<>|]+/g, '-');
      return Files.writeFile({ path: safe, data: toB64(data), directory: 'CACHE' })
        .then(function (r) { return Share.share({ title: safe, files: [r.uri] }); });
    },
    bioCheck: function (reason) {
      return Bio.verifyIdentity({ reason: reason, title: 'Genogram', useFallback: false }).then(function () { return true; }, function () { return false; });
    }
  };
  var noop = function () {}, plusReady = Promise.resolve(), plusCheck = noop;
  if (window.GENO_FREEMIUM) {
    var IAP = C.registerPlugin('NativePurchases'), PID = 'genogram_plus', PKEY = 'geno-plus', N = window.GenoNative;
    N.plus = false; N.plusPrice = ''; var review = false, RKEY = 'geno-review';
    var setPlus = function (on) { on = !!on || review; var was = N.plus; N.plus = on; Prefs.set({ key: PKEY, value: on ? '1' : '' }).catch(noop); if (was !== on) window.dispatchEvent(new Event('genoplus')); return on; };
    var owned = function () {
      return IAP.getPurchases({ productType: 'inapp' }).then(function (r) {
        return ((r && r.purchases) || []).some(function (t) { return t && t.productIdentifier === PID && (t.purchaseState == null || String(t.purchaseState) === '1'); });
      });
    };
    N.buyPlus = function () {
      return IAP.purchaseProduct({ productIdentifier: PID, productType: 'inapp' }).then(function (t) {
        var st = t && t.purchaseState != null ? String(t.purchaseState) : '1';
        if (st === '1') { setPlus(true); return 'ok'; }
        return st === '2' ? 'pending' : 'fail';
      }, function () {   // cancelled, or already owned: ask the store what this account has
        return owned().then(function (o) { if (o) { setPlus(true); return 'ok'; } return 'fail'; }, function () { return 'fail'; });
      });
    };
    N.restorePlus = function () {
      return IAP.restorePurchases().catch(noop).then(owned).then(function (o) { if (o) setPlus(true); return o; }, function () { return false; });
    };
    /* Review code (1.9.1): store reviewers cannot pay, so a code given only to them unlocks Plus
       on that one device. Only a PBKDF2 hash of the code is here; the code itself is in the private project notes. */
    var RC = { salt: '29341a09ee7ac3ddff42527c1a165c4e', iter: 200000, hash: '93344843d0444ac4ecdb600d38fbc3f6add96d94295e0f06acf2c82105685b19' };
    N.redeemCode = function (text) {
      var c = String(text || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
      if (c.length === 16 && c.indexOf('GENO') === 0) c = c.slice(4);
      if (c.length !== 12 || !(window.crypto && crypto.subtle)) return Promise.resolve(false);
      var hex = function (b) { return Array.prototype.map.call(new Uint8Array(b), function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); };
      var salt = new Uint8Array(RC.salt.match(/../g).map(function (x) { return parseInt(x, 16); }));
      return crypto.subtle.importKey('raw', new TextEncoder().encode(c), 'PBKDF2', false, ['deriveBits'])
        .then(function (k) { return crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: salt, iterations: RC.iter }, k, 256); })
        .then(function (b) { if (hex(b) !== RC.hash) return false; review = true; Prefs.set({ key: RKEY, value: '1' }).catch(noop); setPlus(true); return true; }, function () { return false; });
    };
    plusReady = Promise.all([Prefs.get({ key: PKEY }), Prefs.get({ key: RKEY }).catch(noop)]).then(function (g) {
      review = !!(g[1] && g[1].value === '1'); N.plus = review || !!(g[0] && g[0].value === '1'); }, noop);
    plusCheck = function () {   // after the app has started; one store request at a time
      IAP.restorePurchases().catch(noop).then(owned).then(setPlus, noop)
        .then(function () { return IAP.getProducts({ productIdentifiers: [PID], productType: 'inapp' }); })
        .then(function (r) { var pr = r && r.products && r.products[0]; if (pr && pr.priceString) N.plusPrice = pr.priceString; }, noop);
      try { IAP.addListener('transactionUpdated', function () { owned().then(function (o) { if (o) setPlus(true); }, noop); }); } catch (e) {}
    };
  }
  var bioReady = Bio.isAvailable({ useFallback: false }).then(function (r) { window.GenoNative.bio = !!(r && r.isAvailable); }, function () {});
  var start = function () { loadApp(); setTimeout(plusCheck, 1500); };
  Promise.all([restore().catch(noop), bioReady, plusReady]).then(start, start);
})();

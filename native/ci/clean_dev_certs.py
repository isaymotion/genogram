"""Deletes the Apple Development certificates that earlier cloud builds made with the API key
(their names contain "Created via API"). Each GitHub Mac is new, so Xcode makes a fresh one every run
and Apple's limit is soon reached ("Your account has reached the maximum number of certificates").
Certificates made on her own Mac, and distribution certificates, are never touched.
Needs ASC_KEY_ID, ASC_ISSUER_ID and KEY_PATH (the .p8 file). Usage: python3 clean_dev_certs.py"""
import os, time, json, urllib.request, jwt
kid, iss, key = os.environ['ASC_KEY_ID'], os.environ['ASC_ISSUER_ID'], open(os.environ['KEY_PATH']).read()
tok = jwt.encode({'iss': iss, 'iat': int(time.time()), 'exp': int(time.time()) + 600, 'aud': 'appstoreconnect-v1'},
                 key, algorithm='ES256', headers={'kid': kid, 'typ': 'JWT'})
def call(method, url):
    req = urllib.request.Request(url, method=method, headers={'Authorization': 'Bearer ' + tok})
    with urllib.request.urlopen(req) as r: body = r.read()
    return json.loads(body) if body else None
certs = call('GET', 'https://api.appstoreconnect.apple.com/v1/certificates?limit=200')['data']
for c in certs:
    a = c['attributes']; name = a.get('name') or a.get('displayName') or ''
    ctype = a.get('certificateType', '')
    robot = 'Created via API' in name and ctype in ('DEVELOPMENT', 'IOS_DEVELOPMENT')
    print(('delete ' if robot else 'keep   ') + ctype + ' | ' + name + ' | expires ' + str(a.get('expirationDate', ''))[:10])
    if robot: call('DELETE', 'https://api.appstoreconnect.apple.com/v1/certificates/' + c['id'])

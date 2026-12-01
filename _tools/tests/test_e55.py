"""اختبار قواعد «أول 55» ليلة عيد الاتحاد (e55/) على المحاكي (منفذ 9000).
التشغيل: المحاكي شغال ثم  python3 _tools/tests/test_e55.py"""
import base64, json, os, subprocess, sys, tempfile, shutil, time, threading
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = os.environ.get('EMU', 'http://127.0.0.1:9000'); NS = 'demo-el3'
OWNER = {'Authorization': 'Bearer owner'}
S = requests.Session(); S.trust_env = False
ok = fail = 0


def tok(u):
    e = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).rstrip(b'=').decode()
    n = int(time.time())
    return e({'alg': 'none', 'typ': 'JWT'}) + '.' + e({'sub': u, 'user_id': u, 'iat': n, 'exp': n + 3600, 'aud': NS,
        'iss': 'https://securetoken.google.com/' + NS, 'auth_time': n, 'firebase': {'sign_in_provider': 'anonymous'}}) + '.'


def url(path, u=None): return f'{B}/{path}.json?ns={NS}' + (f'&auth={tok(u)}' if u else '')
def check(name, got, want):
    global ok, fail
    g = got == want; ok += g; fail += (not g)
    print(('✅' if g else '❌'), name, '→', got, '' if g else f'(المتوقع {want})')


inc = {'.sv': {'increment': 1}}; TS = {'.sv': 'timestamp'}
def body(u, e='ad', m=0, c=None, extra=None):
    b = {f'alam/g/{u}': {'e': e, 'm': m, 't': TS, **({'c': c} if c else {})}, 'alam/t/n': inc, f'alam/t/e/{e}': inc}
    if c: b[f'alam/t/c/{c}'] = inc
    if extra: b.update(extra)
    return b
def patch(u, b): return S.patch(url('', u), data=json.dumps(b))
def get(p): return S.get(url(p), headers=OWNER).json()

def rules(e55):
    d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, '_tools', 'firebase')); os.makedirs(os.path.join(d, 'predict'))
    shutil.copy(os.path.join(ROOT, '_tools', 'firebase', 'make_rules.py'), os.path.join(d, '_tools', 'firebase'))
    json.dump({'matches': []}, open(os.path.join(d, 'predict', 'data.json'), 'w'))
    subprocess.run([sys.executable, 'make_rules.py'], cwd=os.path.join(d, '_tools', 'firebase'), check=True, env={**os.environ, 'E55': str(e55)})
    r = S.put(f'{B}/.settings/rules.json?ns={NS}', data=open(os.path.join(d, '_tools', 'firebase', 'rules.json')).read(), headers=OWNER)
    assert r.status_code == 200, r.text

def claim(u, k, uid=None, c='ain'):
    return S.patch(url('', u), data=json.dumps({f'e55/u/{uid or u}': k, f'e55/s/{k}': {'t': TS, **({'c': c} if c else {})}})).status_code

NOW = int(time.time() * 1000)
def fan(u, c='ain', n='سالم'):
    S.put(url(f'f/{u}'), data=json.dumps({'c': c, 'n': n, 't': 1}), headers=OWNER)
def reset():
    S.put(url(''), data='{}', headers=OWNER)
    for u in ['a', 'b', 'c', 'd', 'late'] + [f'z{i}' for i in range(3, 56)]: fan(u)
# قبل الموعد
rules(NOW + 3600000); reset()
check('قبل 12 مرفوض', claim('a', 1), 401)
# بعد الموعد
rules(NOW - 60000); reset()
check('أول واحد رقم 1', claim('a', 1), 200)
check('نفس البطاقة رقم ثاني', claim('a', 2), 401)
check('رقم مأخوذ', claim('b', 1), 401)
check('قفز رقم (3 قبل 2)', claim('b', 3), 401)
check('بدون نادي مرفوض', claim('b', 2, c=None), 401)
fan('b', n=''); check('بدون اسم مرفوض', claim('b', 2), 401)
fan('b', n='س'); check('اسم حرف واحد مرفوض', claim('b', 2), 401)
fan('b', c='none'); check('بطاقة بدون نادي مرفوض', claim('b', 2, c='ain'), 401)
fan('b', c='wasl'); check('نادي غير اللي في بطاقته مرفوض', claim('b', 2, c='ain'), 401)
check('رقم 2 (اسم ونادي)', claim('b', 2, c='wasl'), 200)
check('رقم باسم بطاقة ثانية', claim('c', 3, uid='d'), 401)
check('رقم بدون وقت السيرفر', S.patch(url('', 'c'), data=json.dumps({'e55/u/c': 3, 'e55/s/3': {'t': 123}})).status_code, 401)
check('وقت بدون رقم', S.patch(url('', 'c'), data=json.dumps({'e55/s/3': {'t': TS}})).status_code, 401)
check('رقم بدون وقت', S.patch(url('', 'c'), data=json.dumps({'e55/u/c': 3})).status_code, 401)
check('نادي غلط', claim('c', 3, c='barca'), 401)
check('حقل زايد (uid)', S.patch(url('', 'c'), data=json.dumps({'e55/u/c': 3, 'e55/s/3': {'t': TS, 'u': 'c'}})).status_code, 401)
check('رقم كسر مرفوض', claim('c', 2.5) != 200, True)
for i in range(3, 56):
    if claim(f'z{i}', i) != 200: check(f'رقم {i}', 'رفض', 200)
check('الـ55 كاملين', len([x for x in (lambda v: v.values() if isinstance(v, dict) else v)(S.get(url('e55/s'), headers=OWNER).json()) if x]), 55)
check('رقم 56 مرفوض', claim('late', 56), 401)
check('مسح الرقم مرفوض', S.delete(url('e55/u/a', 'a')).status_code, 401)
check('الأوقات مقروءة للكل', S.get(url('e55/s')).status_code, 200)
check('صاحب الرقم يقراه', S.get(url('e55/u/b', 'b')).json(), 2)
check('غيره ما يقراه', S.get(url('e55/u/b', 'a')).status_code, 401)
# بعد نهاية 3 ديسمبر
rules(NOW - 3 * 86400000); reset()
check('بعد 4 ديسمبر مرفوض', claim('a', 1), 401)
print(f'النتيجة: {ok} نجح · {fail} فشل'); sys.exit(1 if fail else 0)

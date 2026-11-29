"""رجوع البطاقة القديمة آلياً (assets/fan.js → heal، إصلاح 29 نوفمبر).
  1) رمز الاسترجاع في التلفون تابع لبطاقة غير الحالية ⇒ ترجع البطاقة القديمة ويطلع «رجّعنا بطاقتك ونقاطك».
  2) الرمز تابع لنفس البطاقة ⇒ ما يتغير شي، وما نعيد الفحص.
  3) ما في رمز، والسيرفر كاتب rb/<البطاقة> ⇒ ترجع القديمة.
  4) الشبكة ما ردت ⇒ ما يتغير شي، ونعيد المحاولة المرة الجاية.
  python3 _tools/tests/ui_heal.py   (يحتاج http.server على 8765؛ كل طلبات Firebase مزيّفة)"""
import asyncio, json, hashlib, base64, os
from playwright.async_api import async_playwright
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

B = 'http://localhost:8765'
ok = fail = 0
CODE = 'KXWM9B3K'


def chk(c, m):
    global ok, fail
    ok += bool(c); fail += (not c)
    if not c:
        print('❌', m)


H = hashlib.sha256(('el3azy-rk|' + CODE).encode()).hexdigest()
K = hashlib.sha256(('el3azy-rkk|' + CODE).encode()).digest()


def rk_entry(u):
    iv = os.urandom(12)
    ct = AESGCM(K).encrypt(iv, json.dumps({'r': 'R-' + u, 'u': u}).encode(), None)
    return {'u': u, 'c': base64.b64encode(ct).decode(), 'i': base64.b64encode(iv).decode()}


async def run(b, rk_owner, rb=None, net_down=False, has_code=True, checked=False):
    pg = await b.new_page(viewport={'width': 390, 'height': 844})
    now = 'Date.now()+3600e3'
    init = (f"if(!sessionStorage.getItem('t')){{sessionStorage.setItem('t',1);"
            f"localStorage.setItem('el3azy_fb',JSON.stringify({{t:'tn',r:'R-NEW',u:'NEW',exp:{now}}}));"
            "localStorage.setItem('el3azy_club',JSON.stringify('wahda'));localStorage.setItem('el3azy_name',JSON.stringify('العازي'));"
            + (f"localStorage.setItem('el3azy_rk',JSON.stringify('{CODE}'));" if has_code else '')
            + ("localStorage.setItem('el3azy_heal',JSON.stringify('NEW'));" if checked else '') + "}")
    await pg.add_init_script(init)
    seen = {'ref': 0}

    async def db(r):
        u = r.request.url
        if net_down:
            return await r.abort()
        if f'/rk/{H}.json' in u:
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rk_entry(rk_owner) if rk_owner else None))
        if '/rb/' in u:
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rb))
        if '/f/OLD.json' in u:
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps({'c': 'wahda', 'n': 'العازي', 't': 1}))
        if r.request.method != 'GET':
            return await r.abort()
        return await r.fulfill(status=200, content_type='application/json', body='null')

    async def ref(r):
        seen['ref'] += 1
        body = r.request.post_data or ''
        if net_down:
            return await r.abort()
        uid = 'OLD' if 'R-OLD' in body else 'NEW'
        await r.fulfill(status=200, content_type='application/json',
                        body=json.dumps({'id_token': 't-' + uid, 'refresh_token': 'R-' + uid, 'user_id': uid, 'expires_in': '3600'}))
    await pg.route('**/*firebasedatabase.app/**', db)
    await pg.route('**/securetoken.googleapis.com/**', ref)
    await pg.route('**/identitytoolkit.googleapis.com/**', lambda r: r.abort())
    await pg.route('**/gc.zgo.at/**', lambda r: r.abort())
    await pg.goto(B + '/fans/'); await pg.wait_for_timeout(3500)
    fb = json.loads(await pg.evaluate("localStorage.getItem('el3azy_fb')") or '{}')
    note = await pg.evaluate("[...document.querySelectorAll('[role=status]')].map(e=>e.textContent).join('|')")
    healk = await pg.evaluate("localStorage.getItem('el3azy_heal')")
    rk = await pg.evaluate("localStorage.getItem('el3azy_rk')")
    await pg.close()
    return fb.get('u'), note, healk, rk


async def main():
    print('— رجوع البطاقة القديمة آلياً —')
    async with async_playwright() as p:
        b = await p.chromium.launch()
        u, note, hk, rk = await run(b, 'OLD')
        chk(u == 'OLD', f'1) الرمز لبطاقة ثانية ⇒ ترجع القديمة ({u})')
        chk('رجّعنا بطاقتك' in note, f'1) يطلع «رجّعنا بطاقتك ونقاطك» ({note!r})')
        chk(json.loads(rk or 'null') == CODE, '1) الرمز يظل نفسه')
        u, note, hk, rk = await run(b, 'NEW')
        chk(u == 'NEW' and not note, f'2) الرمز لنفس البطاقة ⇒ ما يتغير شي ({u}, {note!r})')
        chk(json.loads(hk or 'null') == 'NEW', '2) تأكدنا منها وما نعيد الفحص')
        u, note, hk, rk = await run(b, None, rb={'u': 'OLD', 'r': 'R-OLD'}, has_code=False)
        chk(u == 'OLD' and 'رجّعنا بطاقتك' in note, f'3) rb من السيرفر ⇒ ترجع القديمة ({u}, {note!r})')
        u, note, hk, rk = await run(b, None, rb=None, has_code=False)
        chk(u == 'NEW' and json.loads(hk or 'null') == 'NEW', f'3ب) ما في شي في السيرفر ⇒ نفس البطاقة ({u}, {hk})')
        u, note, hk, rk = await run(b, 'NEW', rb={'u': 'OLD', 'r': 'R-OLD'}, checked=True)
        chk(u == 'OLD', f'3ج) البطاقة انفحصت قبل، وبعدين السيرفر كتب rb ⇒ ترجع القديمة ({u})')
        u, note, hk, rk = await run(b, 'OLD', net_down=True)
        chk(u == 'NEW' and hk is None, f'4) الشبكة ما ردت ⇒ ما يتغير شي ونعيد المرة الجاية ({u}, {hk})')
        await b.close()
    print(f'النتيجة: {ok} نجح · {fail} فشل')

asyncio.run(main())

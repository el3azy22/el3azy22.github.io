"""بطاقة المشجع ما تتبدّل لو تجديد الدخول فشل (إصلاح 29 نوفمبر).
المشكلة: لو طلب تجديد الدخول ما رد (الشبكة ضعيفة، السيرفر بطيء) الصفحة كانت تسوي حساب جديد وتمسح القديم،
فيطلع للمشجع بطاقة جديدة بنفس الاسم والنادي ونقاطه القديمة تضيع منه.
الحين: 3 محاولات، ولو ما رد يفشل الطلب بس والبطاقة تظل. حساب جديد بس لو السيرفر قال إن الحساب انحذف فعلاً.
  python3 _tools/tests/ui_auth.py   (يحتاج http.server على 8765؛ ما يلمس Firebase الحقيقي: كل الطلبات مزيّفة)"""
import asyncio, json
from playwright.async_api import async_playwright

B = 'http://localhost:8765'
ok = fail = 0


def chk(c, m):
    global ok, fail
    ok += bool(c); fail += (not c)
    if not c:
        print('❌', m)


OLD = {'t': 'x', 'r': 'R-OLD', 'u': 'OLDUID', 'exp': 0}
# الصفحة ← كيف نوصل لدالة الدخول فيها
PAGES = {'fan.js (الرئيسية)': ('/', 'EL3FAN.tok()'), 'منو اللاعب': ('/mano/', 'mano/index.html:fbTok'),
         'التوقعات': ('/predict/', 'predict/index.html:tok'), 'قيّم اللاعبين': ('/rate/', 'rate/index.html:fbTok')}
ROOT = __import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', '..'))


def extract(spec):
    # دالة الدخول من ملف الصفحة كما هي (بدون تعديل)، وتنشغل في الصفحة نفسها بعد ما تحمّل
    f, fn = spec.split(':')
    src = open(__import__('os').path.join(ROOT, f), encoding='utf8').read()
    i = src.index(f'async function {fn}(){{'); j = src.index('return a;\n}', i) + len('return a;\n}')
    stub = ("const FB={key:'k',db:'d'};const now=()=>Date.now();"
            "const PID={get(k,o){const v=localStorage.getItem('el3azy_'+k);return v!=null?JSON.parse(v):null},set(k,v){localStorage.setItem('el3azy_'+k,JSON.stringify(v))}};"
            + ("const FBK=()=>'fb';" if 'FBK()' in src[i:j] else "const FBK='fb';"))
    return f"(async()=>{{ {stub} {src[i:j]} ; return {fn}() }})()"


async def run(b, path, call, mode):
    pg = await b.new_page()
    n = {'up': 0, 'ref': 0}
    await pg.add_init_script("localStorage.setItem('el3azy_mano_seenHow','true')")

    async def ref(r):
        n['ref'] += 1
        if mode == 'net':
            return await r.abort()
        if mode == 'dead':
            return await r.fulfill(status=400, body='{"error":{"message":"USER_NOT_FOUND"}}')
        if mode == 'flaky' and n['ref'] < 3:
            return await r.abort()
        await r.fulfill(status=200, content_type='application/json',
                        body=json.dumps({'id_token': 't2', 'refresh_token': 'R-OLD', 'user_id': 'OLDUID', 'expires_in': '3600'}))

    async def up(r):
        n['up'] += 1
        await r.fulfill(status=200, content_type='application/json',
                        body=json.dumps({'idToken': 'tn', 'refreshToken': 'R-NEW', 'localId': 'NEWUID', 'expiresIn': '3600'}))
    await pg.route('**/securetoken.googleapis.com/**', ref)
    await pg.route('**/identitytoolkit.googleapis.com/**', up)
    await pg.route('**/*firebasedatabase.app/**', lambda r: r.abort())
    await pg.route('**/gc.zgo.at/**', lambda r: r.abort())
    await pg.goto(B + path); await pg.wait_for_timeout(2500)
    n['up'] = n['ref'] = 0          # اللي سوته الصفحة بروحها وقت التحميل ما يدخل
    await pg.evaluate("localStorage.setItem('el3azy_fb'," + json.dumps(json.dumps(OLD)) + ")")
    expr = call if call.startswith('EL3FAN') else extract(call)
    res = await pg.evaluate(f"({expr}).then(a=>a.u).catch(e=>'ERR:'+e.message)")
    uid = json.loads(await pg.evaluate("localStorage.getItem('el3azy_fb')") or '{}').get('u')
    await pg.close()
    return res, uid, n


async def main():
    print('— بطاقة المشجع وتجديد الدخول —')
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nm, (path, call) in PAGES.items():
            res, uid, n = await run(b, path, call, 'net')
            chk(n['up'] == 0 and uid == 'OLDUID' and str(res).startswith('ERR'), f'{nm}: الشبكة ما ردت ⇒ لازم البطاقة تظل ({res}, {uid}, {n})')
            chk(n['ref'] == 3, f'{nm}: 3 محاولات تجديد ({n})')
            res, uid, n = await run(b, path, call, 'flaky')
            chk(res == 'OLDUID' and uid == 'OLDUID' and n['up'] == 0, f'{nm}: ردت في المحاولة الثالثة ⇒ نفس البطاقة ({res}, {uid}, {n})')
            res, uid, n = await run(b, path, call, 'ok')
            chk(res == 'OLDUID' and n['ref'] == 1 and n['up'] == 0, f'{nm}: تجديد عادي ({res}, {n})')
            res, uid, n = await run(b, path, call, 'dead')
            chk(res == 'NEWUID' and n['up'] == 1, f'{nm}: الحساب انحذف فعلاً ⇒ حساب جديد ({res}, {n})')
        await b.close()
    print(f'النتيجة: {ok} نجح · {fail} فشل')

asyncio.run(main())

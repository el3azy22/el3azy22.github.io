"""رحلة «منو اللاعب؟» من الواجهة ضد محاكي Firebase: الحفظ، الخبير، وانقطاع الاتصال قبل التأكيد.
يحتاج: المحاكي (9000) + python3 -m http.server 8765 من جذر المستودع + Chrome.
  python3 _tools/tests/ui_mano.py"""
import asyncio, base64, json, os, sys, time
import requests
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(__file__))
import test_rules as T

PROD = 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'
D = json.load(open(os.path.join(T.ROOT, 'mano', 'data.json')))
NM = {p['id']: p['n'] for p in D['players']}
day = (int(time.time() * 1000) - 1794859200000) // 86400000 + 1
# بعد النقل: الجدول في q (الاختبار يكتبه في المحاكي). لازم يوصل لين اليوم الحقيقي: كان 30 يوم بس فطاح الاختبار من اليوم 31 (17 ديسمبر)
E = D.get('schedule') or ['soufiane-rahimi'] + [p['id'] for p in D['players'] if p.get('ap', 0) >= 5 and p['id'] != 'soufiane-rahimi'][:max(40, day + 5)]
assert len(E) > day, f'جدول الاختبار {len(E)} يوم واليوم {day}'
P = ['alassane-diallo']


def fake_signup(uid):
    async def h(route):
        await route.fulfill(content_type='application/json', body=json.dumps({'idToken': T.tok(uid), 'refreshToken': 'r', 'localId': uid, 'expiresIn': '3600'}))
    return h


def to_emu(lose_patch=False):
    async def h(route):
        r = route.request
        u = r.url.replace(PROD, T.B).replace('.json?', f'.json?ns={T.NS}&').replace('.json', '.json' if '?' in r.url else f'.json?ns={T.NS}')
        resp = requests.request(r.method, u, data=r.post_data)
        if lose_patch and r.method == 'PATCH':
            await route.fulfill(status=503, body='')   # وصل السيرفر بس الرد ضاع
        else:
            await route.fulfill(status=resp.status_code, body=resp.text, content_type='application/json')
    return h


async def play(b, uid, club, easy, pro=None, lose=False, extra=None, act=None):
    seed = {f'g_{day}_easy': easy, 'seenHow': True, 'mode': 'pro' if pro else 'easy', **(extra or {})}
    if pro:
        seed[f'g_{day}_pro'] = pro
        seed[f'pa_{day}'] = P[0]          # لاعب الخبير عشوائي لكل جهاز: نثبته للاختبار
    js = ';'.join(f"localStorage.setItem('el3azy_mano_{k}',{json.dumps(json.dumps(v))})" for k, v in seed.items())
    js += f";localStorage.setItem('el3azy_club',JSON.stringify('{club}'))"
    ctx = await b.new_context(viewport={'width': 390, 'height': 800})
    await ctx.add_init_script(js)
    pg = await ctx.new_page()
    await pg.route('**/identitytoolkit.googleapis.com/**', fake_signup(uid))
    await pg.route('**/securetoken.googleapis.com/**', lambda r: r.abort())
    await pg.route(PROD + '/**', to_emu(lose))
    await pg.goto('http://localhost:8765/mano/'); await pg.wait_for_timeout(3000)
    if act:      # يكتب اسم لاعب في خانة البحث ويختار أول اقتراح
        await pg.fill('#gIn', NM[act]); await pg.wait_for_timeout(300); await pg.press('#gIn', 'Enter'); await pg.wait_for_timeout(2500)
    st = await pg.evaluate(f"[localStorage.getItem('el3azy_mano_sub_{day}_easy'),localStorage.getItem('el3azy_mano_sub_{day}_pro')]")
    await ctx.close()
    return [json.loads(x) if x else None for x in st]


async def restore(b, uid, club):
    js = (f"localStorage.setItem('el3azy_mano_seenHow','true');localStorage.setItem('el3azy_club',JSON.stringify('{club}'));"
          f"localStorage.setItem('el3azy_fb',JSON.stringify({{t:{json.dumps(T.tok(uid))},r:'r',u:'{uid}',exp:Date.now()+3e6}}))")
    ctx = await b.new_context(viewport={'width': 390, 'height': 800})
    await ctx.add_init_script(js)
    pg = await ctx.new_page()
    await pg.route('**/identitytoolkit.googleapis.com/**', fake_signup(uid + 'x'))
    await pg.route('**/securetoken.googleapis.com/**', lambda r: r.abort())
    await pg.route(PROD + '/**', to_emu())
    await pg.goto('http://localhost:8765/mano/'); await pg.wait_for_timeout(3500)
    r = await pg.evaluate(f"[localStorage.getItem('el3azy_mano_g_{day}_easy'),localStorage.getItem('el3azy_mano_sub_{day}_easy'),!!document.querySelector('#gIn')]")
    await ctx.close()
    return [json.loads(r[0]) if r[0] else None, json.loads(r[1]) if r[1] else None, r[2]]


async def main():
    T.load_rules(1794859200000, []); T.reset()
    if E:
        requests.put(T.url('q'), data=json.dumps({str(i + 1): x for i, x in enumerate(E)}), headers=T.OWNER)
    print(f'— رحلة منو اللاعب (اليوم {day}) —')
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        win2 = {'guesses': [E[5], E[day - 1]], 'done': True, 'win': True}
        st = await play(b, 'ua1', 'wahda', win2)
        T.check('لاعب اليوم من محاولتين: الجهاز يسجل إنه انحفظ', st[0], {'g': 2, 'c': 'wahda'})
        T.check('السيرفر: سجل المشجع', {k: v for k, v in T.get(f'p/{day}/easy/ua1').json().items() if k != 't'}, {'c': 'wahda', 'd': day, 'g': 2, 'h': win2['guesses']})
        T.check('السيرفر: نقاط الوحدة = 5', T.get(f'c/{day}/easy/wahda').json(), {'n': 1, 't': 5})
        # التلفون ضيّع حفظ اللعبة (سكّر التطبيق بسرعة) بس البطاقة نفسها: اللعبة ترجع من السيرفر وما يقدر يعيدها
        rs = await restore(b, 'ua1', 'wahda')
        T.check('ضاع الحفظ: اللعبة ترجع من السيرفر (خلصانة بنفس التخمينات)', rs[0], {'guesses': win2['guesses'], 'done': True, 'win': True})
        T.check('ضاع الحفظ: نفس النتيجة المحسوبة وما يقدر يكتب', (rs[1], rs[2]), ({'g': 2, 'c': 'wahda'}, False))
        prof = {'guesses': [E[3]] * 5 + [P[0]], 'done': True, 'win': True}
        st = await play(b, 'ua2', 'ain', win2, prof)
        T.check('لاعب اليوم + الخبير من 6 محاولات', st, [{'g': 2, 'c': 'ain'}, {'g': 6, 'c': 'ain'}])
        T.check('السيرفر: نقاط العين في الخبير = 1', T.get(f'c/{day}/pro/ain').json(), {'n': 1, 't': 1})
        st = await play(b, 'ua3', 'wasl', win2, lose=True)
        T.check('انقطع الرد بعد الحفظ: الجهاز يتأكد ويعتمد المحفوظ', st[0], {'g': 2, 'c': 'wasl'})
        T.check('ما انحسبت مرتين', T.get(f'c/{day}/easy/wasl').json(), {'n': 1, 't': 5})
        lose6 = {'guesses': [E[3]] * 6, 'done': True, 'win': False}
        st = await play(b, 'ua4', 'nasr', lose6)
        T.check('ما عرفه: ينحسب لعبة بدون نقاط', (st[0], T.get(f'c/{day}/easy/nasr').json()), ({'g': 0, 'c': 'nasr'}, {'n': 1}))
        T.check('عداد اللاعبين اليوم = 4 والعارفين = 3', (T.get(f's/{day}/easy').json().get('n'), T.get(f's/{day}/easy').json().get('w')), (4, 3))
        t0 = 1794859200000 + (day - 1) * 86400000 + 3600000
        st = await play(b, 'ua5', 'kalba', win2, extra={f'st_{day}_easy': t0, f'fin_{day}_easy': t0 + 83000})
        T.check('وقت الحل ينرسل (83 ثانية) والسيرفر يقبله', (st[0], T.get(f'p/{day}/easy/ua5').json().get('sec')), ({'g': 2, 'c': 'kalba'}, 83))
        # سجل نهاية اللعبة الخاص (رصد الكشّاف): ينكتب لحظة ما تخلص اللعبة، حتى بدون نادي
        wrong = [x for x in E[3:] if x != E[day - 1]]   # تخمينات غلط أكيد (مب لاعب اليوم، أياً كان اليوم)
        five = {'guesses': wrong[:5], 'done': False, 'win': False}
        await play(b, 'ua6', '', five, act=wrong[5])
        adm = T.get(f'r/{day}/easy/ua6', 'Vt7pBIwn9jhQCI2LSORFpnU3aCa2').json() or {}
        T.check('خسارة كاملة تنسجل في السجل الخاص مع البصمة', (adm.get('g'), len(adm.get('dv') or ''), bool(adm.get('t'))), (0, 12, True))
        await play(b, 'ua7', '', {'guesses': [], 'done': False, 'win': False}, act=E[day - 1])
        adm2 = T.get(f'r/{day}/easy/ua7', 'Vt7pBIwn9jhQCI2LSORFpnU3aCa2').json() or {}
        T.check('فوز من أول محاولة ينسجل وبنفس بصمة التلفون', (adm2.get('g'), adm2.get('dv')), (1, adm.get('dv')))
        # إعادة الخبير (3 ديسمبر): خسر الخبير ولاعبه السري انشال، والمدير كتب rp/<uid>/<اليوم> ومسح نتيجته ← يلعب الخبير مرة ثانية
        lostp = {'guesses': wrong[:6], 'done': True, 'win': False}
        requests.put(T.url(f'rp/ur1/{day}'), data='true', headers=T.OWNER)
        ctx = await b.new_context(viewport={'width': 390, 'height': 800})
        seed = {f'g_{day}_easy': win2, f'g_{day}_pro': lostp, f'pa_{day}': 'mohamad-baker-ali-el-housseini', 'seenHow': True, 'mode': 'pro'}
        await ctx.add_init_script(';'.join(f"localStorage.setItem('el3azy_mano_{k}',{json.dumps(json.dumps(v))})" for k, v in seed.items()) + ";localStorage.setItem('el3azy_club',JSON.stringify('ain'))" + f";localStorage.setItem('el3azy_fb',JSON.stringify({{t:{json.dumps(T.tok('ur1'))},r:'r',u:'ur1',exp:Date.now()+3e6}}))")
        pg = await ctx.new_page()
        await pg.route('**/identitytoolkit.googleapis.com/**', fake_signup('ur1'))
        await pg.route('**/securetoken.googleapis.com/**', lambda r: r.abort())
        await pg.route(PROD + '/**', to_emu())
        await pg.goto('http://localhost:8765/mano/'); await pg.wait_for_timeout(3500)
        r = await pg.evaluate(f"[localStorage.getItem('el3azy_mano_g_{day}_pro'),localStorage.getItem('el3azy_mano_pa_{day}'),localStorage.getItem('el3azy_mano_rp_{day}'),!!document.querySelector('#gIn')]")
        g = json.loads(r[0]) if r[0] else None
        T.check('إعادة الخبير: الخسارة انمسحت والصفحة جاهزة للتخمين بلاعب ثاني', (bool(g and g.get('done')), json.loads(r[1] or 'null') not in (None, 'mohamad-baker-ali-el-housseini'), r[2], r[3]), (False, True, '1', True))
        await pg.reload(); await pg.wait_for_timeout(2500)
        r2 = await pg.evaluate(f"localStorage.getItem('el3azy_mano_rp_{day}')")
        T.check('الإعادة مرة وحدة بس', r2, '1')
        await ctx.close()
        lostme = {'guesses': wrong[:6], 'done': True, 'win': False}
        ctx = await b.new_context(viewport={'width': 390, 'height': 800})
        await ctx.add_init_script(';'.join(f"localStorage.setItem('el3azy_mano_{k}',{json.dumps(json.dumps(v))})" for k, v in {f'g_{day}_easy': win2, f'g_{day}_pro': lostme, 'seenHow': True, 'mode': 'pro'}.items()))
        pg = await ctx.new_page()
        await pg.route('**/identitytoolkit.googleapis.com/**', fake_signup('ur2'))
        await pg.route('**/securetoken.googleapis.com/**', lambda r: r.abort())
        await pg.route(PROD + '/**', to_emu())
        await pg.goto('http://localhost:8765/mano/'); await pg.wait_for_timeout(3000)
        g2 = json.loads(await pg.evaluate(f"localStorage.getItem('el3azy_mano_g_{day}_pro')") or 'null')
        T.check('مشجع بدون إذن إعادة: خسارته تظل', bool(g2 and g2.get('done')), True)
        await ctx.close()
        await b.close()
    print(f'\nالنتيجة: {T.ok} نجح · {T.fail} فشل')
    sys.exit(1 if T.fail else 0)

if __name__ == '__main__':
    asyncio.run(main())

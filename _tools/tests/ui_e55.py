"""«أول 55» ليلة عيد الاتحاد: الصفحة الرئيسية مع المحاكي (قواعد السيرفر الحقيقية) — أول بطاقات تاخذ 1، 2، 3 بالترتيب،
نفس البطاقة ترجع لنفس رقمها، بعد الـ55 «خلصت»، والشارة تطلع في ملف المشجع، وقبل 12 ما ينكتب شي.
يحتاج المحاكي + http.server 8765 + Chrome.   python3 _tools/tests/ui_e55.py  (PAGE=eidtest.html لنسخة ثانية)"""
import asyncio, datetime, json, os, sys, time
import requests
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(__file__))
import test_rules as T
from ui_mano import fake_signup, to_emu, PROD

PAGE = 'http://localhost:8765/' + os.environ.get('PAGE', '')
U = datetime.timezone.utc
AFTER = datetime.datetime(2026, 12, 1, 20, 0, 3, tzinfo=U)
ok = fail = 0
def check(n, g, w):
    global ok, fail
    r = g == w; ok += r; fail += (not r); print(('✅' if r else '❌'), n, '→', g, '' if r else f'(المتوقع {w})')

async def page(b, uid, t=AFTER, w=390, shot=None, nm='إبراهيم'):
    ctx = await b.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=2)
    await ctx.add_init_script("localStorage.setItem('el3azy_club',JSON.stringify('wahda'));"+(f";localStorage.setItem('el3azy_name',JSON.stringify('{nm}'))" if nm else ''))
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.clock.install(time=t)
    await pg.route('**/identitytoolkit.googleapis.com/**', fake_signup(uid))
    await pg.route('**/securetoken.googleapis.com/**', lambda r: r.abort())
    await pg.route('**/gc.zgo.at/**', lambda r: r.abort())
    await pg.route(PROD + '/**', to_emu())
    await pg.goto(PAGE); await pg.clock.run_for(1500); await pg.wait_for_timeout(2500)
    txt = await pg.evaluate("(()=>{const b=document.querySelector('#e55 .gc .n b');return b?'رقم '+b.textContent:((document.getElementById('e55')||{}).innerText||'')})()")
    if shot: await pg.screenshot(path=shot)
    return ctx, pg, txt, errs

def srv(p): return requests.get(T.url(p), headers=T.OWNER).json()

async def main():
    os.environ['E55'] = str(int(time.time() * 1000) - 60000)
    T.load_rules(1794859200000, []); T.reset({})
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c, pg, t, e = await page(b, 'f1', shot='/tmp/e55_win_390.png'); check('أول بطاقة رقم 1', 'رقم 1' in t, True); check('بدون أخطاء', e, [])
        # الشارة في ملف المشجع
        check('لحظة الفوز طلعت', await pg.evaluate("!!document.querySelector('.e55rv .gc')"), True)
        await pg.screenshot(path='/tmp/e55_reveal_390.png')
        await pg.click('.e55rv .x'); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/tmp/e55_after_390.png', full_page=True)
        await pg.evaluate("EL3FAN.open()"); await pg.wait_for_timeout(600)
        check('الشارة في البطاقة', await pg.evaluate("(document.querySelector('.pf-55')||{}).textContent||''"), '✦البطاقة الذهبية · رقم 1 من أول 55✦')
        await pg.screenshot(path='/tmp/e55_card_390.png'); await c.close()
        c, pg, t, e = await page(b, 'f2', w=360, shot='/tmp/e55_win_360.png'); check('الثانية رقم 2', 'رقم 2' in t, True); await c.close()
        c, pg, t, e = await page(b, 'f1'); check('نفس البطاقة من تلفون ثاني ترجع رقم 1', 'رقم 1' in t, True); await c.close()
        check('السيرفر: 2 أرقام', srv('e55/u'), {'f1': 1, 'f2': 2})
        # بدون اسم: ما ياخذ، ويطلع له الطلب، وأول ما يكتب اسمه ياخذ
        c, pg, t, e = await page(b, 'f3', nm=None, shot='/tmp/e55_need_390.png'); check('بدون اسم ما ياخذ', 'f3' in (srv('e55/u') or {}), False)
        check('يطلع له «اكتب اسمك»', await pg.evaluate("!!document.querySelector('#e55 .e55p')"), True)
        await pg.evaluate("localStorage.setItem('el3azy_name',JSON.stringify('سالم'))"); await pg.clock.run_for(5000); await pg.wait_for_timeout(3000)
        check('بعد ما كتب اسمه ياخذ رقم 3', (srv('e55/u') or {}).get('f3'), 3); await c.close()
        # قبل 12 ما ينكتب شي
        c, pg, t, e = await page(b, 'f9', t=datetime.datetime(2026, 12, 1, 19, 59, 0, tzinfo=U)); check('قبل 12 العداد 55 بدون رقم', '55' in t and 'رقم' not in t, True); await c.close()
        check('قبل 12 ما انكتب', 'f9' in (srv('e55/u') or {}), False)
        # تعبي لين 55
        for i in range(4, 56):
            cz = ['ain','wasl','sharjah','wahda','jazira','nasr'][i % 6]; requests.put(T.url(f'f/z{i}'), data=json.dumps({'c': cz, 'n': 'سالم', 't': 1}), headers=T.OWNER)
            r = requests.patch(T.url('', f'z{i}'), data=json.dumps({f'e55/u/z{i}': i, f'e55/s/{i}': {'t': {'.sv': 'timestamp'}, 'c': cz}}))
            assert r.status_code == 200, (i, r.text)
        c, pg, t, e = await page(b, 'late', shot='/tmp/e55_full_390.png'); check('بعد الـ55 خلصت', 'خلصت' in t, True); await c.close()
        check('ما في رقم 56', 'late' in (srv('e55/u') or {}), False)
        await b.close()
    print(f'النتيجة: {ok} نجح · {fail} فشل'); sys.exit(1 if fail else 0)

asyncio.run(main())

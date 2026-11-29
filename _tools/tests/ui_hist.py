"""«إحصائياتي» في «منو اللاعب؟» ترجع من السيرفر لبطاقة رجعت (رمز استرجاع، تلفون جديد، أو رجوع آلي) — 29 نوفمبر.
قبل: الإحصائيات والسجل في التلفون بس، فتطلع أصفار. الحين: مرة وحدة لكل بطاقة نبنيها من p/<اليوم>/<التحدي>/<البطاقة>.
  python3 _tools/tests/ui_hist.py   (يحتاج http.server على 8765؛ طلبات Firebase مزيّفة)"""
import asyncio, json, os, time
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = 'http://localhost:8765'
ok = fail = 0


def chk(c, m):
    global ok, fail
    ok += bool(c); fail += (not c)
    if not c:
        print('❌', m)


P = [p['id'] for p in json.load(open(os.path.join(ROOT, 'mano/data.json'), encoding='utf8'))['players']]
DAY = int((time.time() * 1000 - 1794859200000) // 864e5) + 1
# أيام 1..DAY-1: لاعب اليوم = P[d]، فاز من محاولة 2 في الأيام الزوجية، خسر في الفردية. الخبير: فاز من 3 في يوم 2 بس
def srv(d, m):
    if m == 'easy':
        return {'d': d, 'g': 2, 'c': 'ain', 'h': [P[100 + d], P[d]]} if d % 2 == 0 else {'d': d, 'g': 0, 'c': 'ain', 'h': [P[100 + d]] * 6}
    return {'d': d, 'g': 3, 'c': 'ain', 'h': [P[200], P[201], P[300]]} if d == 2 else None


async def main():
    print('— إحصائياتي من السيرفر —')
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 390, 'height': 844})
        await pg.add_init_script("localStorage.setItem('el3azy_mano_seenHow','true');localStorage.setItem('el3azy_club','\"ain\"');"
                                 "localStorage.setItem('el3azy_fb',JSON.stringify({t:'t',r:'r',u:'U1',exp:Date.now()+36e5}));")

        async def db(r):
            u = r.request.url.split('?')[0]
            if r.request.method != 'GET':
                return await r.abort()
            if '/p/' in u and u.endswith('/U1.json'):
                _, d, m, _ = u.rsplit('/', 3)
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps(srv(int(d), m) if int(d) < DAY else None))
            if '/q/' in u:
                d = int(u.rsplit('/', 1)[1].split('.')[0])
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps(P[d]))
            await r.fulfill(status=200, content_type='application/json', body='null')
        await pg.route('**/*firebasedatabase.app/**', db)
        await pg.route('**/*googleapis.com/**', lambda r: r.abort())
        await pg.goto(B + '/mano/'); await pg.wait_for_timeout(5000)
        st = await pg.evaluate("[localStorage.getItem('el3azy_mano_stats_easy'),localStorage.getItem('el3azy_mano_stats_pro'),localStorage.getItem('el3azy_mano_hist_u')]")
        e = json.loads(st[0] or '{}'); pr = json.loads(st[1] or '{}')
        n = DAY - 1; wins = n // 2
        chk(e.get('played') == n and e.get('wins') == wins, f'لاعب اليوم: لعب {n} وفاز {wins} ({e})')
        chk((e.get('dist') or [0, 0])[1] == wins, f'توزيع المحاولات: من 2 = {wins} ({e.get("dist")})')
        chk(pr.get('played') == 1 and pr.get('wins') == 1, f'الخبير: لعب 1 وفاز 1 ({pr})')
        chk(json.loads(st[2] or 'null') == 'U1', 'ما نعيد القراءة لنفس البطاقة')
        g2 = json.loads(await pg.evaluate("localStorage.getItem('el3azy_mano_g_2_easy')") or '{}')
        chk(g2.get('done') and g2.get('win') and len(g2.get('guesses') or []) == 2, f'سجل يوم 2 رجع ({g2})')
        pts = 5 * wins + 4      # 7-2 لكل فوز + الخبير 7-3
        got = await pg.evaluate("(()=>{let a=0;for(let d=1;d<%d;d++)['easy','pro'].forEach(m=>{const g=JSON.parse(localStorage.getItem('el3azy_mano_g_'+d+'_'+m)||'null');if(g&&g.win)a+=7-g.guesses.length});return a})()" % DAY)
        chk(got == pts, f'نقاطك من البداية = {pts} ({got})')
        await b.close()
    print(f'النتيجة: {ok} نجح · {fail} فشل')

asyncio.run(main())

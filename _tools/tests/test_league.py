"""ترتيب الدوري (_tools/league/build.py): النتيجة تنزل حتى لو موقع الاتحاد علّق حالة المباراة (31 ديسمبر)."""
import json, os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'league'))
import build as B

ok = fail = 0
def check(name, got, exp):
    global ok, fail
    good = got == exp
    ok += good; fail += not good
    print(('✓ ' if good else '✗ ') + name + ('' if good else f'  (طلع {got!r} والمفروض {exp!r})'))

def t(h_ago):
    from datetime import datetime
    d = datetime.fromtimestamp(time.time() - h_ago * 3600, B.UAE)
    h = d.hour % 12 or 12
    return d.strftime('%Y-%m-%d ') + f'{h}:{d.minute:02d} ' + ('م' if d.hour >= 12 else 'ص')

def it(mid, c1, c2, st, s1, s2, h_ago):
    return {'match_id': str(mid), 'week_no': '1', 'time': t(h_ago), 'club1_id': c1, 'club2_id': c2,
            'status_id': st, 'team1_score': s1, 'team2_score': s2, 'playground_shortname': 'x'}

items = [it(1, '4', '12', '6', '2', '1', 30),     # منتهية رسمياً
         it(2, '8', '21', '4', '2', '0', 12),     # عالقة «جارية» من 12 ساعة، ونتيجتها في صفحات الرابطة
         it(3, '31', '3', '5', '1', '1', 6),      # عالقة وما في صفحات الرابطة: بعد 4 ساعات تنحسب
         it(4, '2', '464', '4', '0', '0', 1),     # جارية فعلاً: ما تنحسب
         it(5, '11', '6', '1', '', '', -24)]      # ما بدت
tmp = tempfile.mkdtemp()
B.ROOT = tmp
B.load = lambda: {'matches': [{'items': items}]}
B.official = lambda: {2: [3, 0]}                   # الرابطة: 3-0 (تغلب رقم الاتحاد العالق)
KO5 = int((time.time() + 24 * 3600 + 900) * 1000) // 60000 * 60000
B.kickoff = lambda: {5: KO5}                       # موعد الرابطة يغلب موعد الاتحاد
B.main()
d = json.load(open(os.path.join(tmp, 'league', 'data.json')))
fx = {f[0]: f for f in d['fx']}
check('المنتهية رسمياً لها نتيجة', fx[1][6:], [[2, 1]])
check('العالقة تاخذ نتيجة صفحات الرابطة', fx[2][6:], [[3, 0]])
check('العالقة بعد 4 ساعات تنحسب بنتيجة الاتحاد', fx[3][6:], [[1, 1]])
check('الجارية فعلاً بدون نتيجة', fx[4][6:], [])
check('اللي ما بدت بدون نتيجة', fx[5][6:], [])
check('موعد الرابطة يغلب موعد الاتحاد', fx[5][2], KO5)
tab = {r[0]: r for r in d['tab']}
check('الترتيب يحسب 3 مباريات', sum(r[1] for r in d['tab']), 6)
check('الوحدة فازت (3 نقاط)', tab['wahda'][8], 3)
print(f'النتيجة: {ok} نجح · {fail} فشل')
sys.exit(1 if fail else 0)

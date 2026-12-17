"""شبكة الدوري v4.1 (قرار إبراهيم 17 ديسمبر «طبق»): شروط جديدة، خانات أضيق، و«شبكة الخبير» الخميس والجمعة والسبت.
  python3 _tools/tests/test_grid_v2.py"""
import json, os, random, re, sys
from collections import Counter
R = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, f'{R}/_tools/grid')
import build as B

ok = bad = 0


def check(name, cond, info=''):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
        print('❌', name, info)


P = B.players()
C = B.catalog(P)
PM = {p['id']: p for p in P}
cfg = json.load(open(f'{R}/grid/config.json', encoding='utf8'))
check('النظام الجديد من اليوم 34 (الأحد 20 ديسمبر)', cfg.get('v2') == 34 and B.V2 == 34)

# الأيام: اليوم 1 ثلاثاء ← 34 الأحد عادي، 38 الخميس / 39 الجمعة / 40 السبت خبير، 41 الأحد عادي، و32 و33 على النظام الأول
check('الأيام والنظام', [B.mode(d) for d in (31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41)] ==
      ['old', 'old', 'old', 'v2', 'v2', 'v2', 'v2', 'x', 'x', 'x', 'v2'])

# الشروط الجديدة موجودة، وما تطلع في النظام الأول
new = [k for k in C if C[k].get('v') == 2]
for k in ('k:أوروبا', 'k:أمريكا الجنوبية', 'k:عربي', 'ap:10', 'a:25', 'gl:2'):
    check('شرط جديد ' + k, k in new)

# معنى كل شرط جديد
br = next(p for p in P if p.get('nat') == 'البرازيل')
check('البرازيل من أمريكا الجنوبية', C['k:أمريكا الجنوبية']['f'](br) and not C['k:أوروبا']['f'](br))
both = [p for p in P if p.get('nat2') and B.incont(p, 'أوروبا') and p.get('nat') not in B.CONT['أوروبا']]
check('القارة تقبل الجنسية الثانية (مثل كورونادو: إيطاليا)', bool(both) and all(C['k:أوروبا']['f'](p) for p in both), len(both))
check('«عربي» بدون الإماراتي', not any('الإمارات' in v for v in B.CONT.values()))
check('بدون أفريقيا وآسيا (17 ديسمبر: يلخبطون)', set(B.CONT) == {'أوروبا', 'أمريكا الجنوبية', 'عربي'})
for n in ('المغرب', 'مصر', 'سوريا', 'الأردن', 'تونس', 'فلسطين'):
    check('عربي: ' + n, n in B.CONT['عربي'])
for n in ('السنغال', 'إيران', 'مالي'):
    check('مب عربي: ' + n, not any(n in v for v in B.CONT.values()))
check('10 مباريات', all(C['ap:10']['f'](p) == ((p.get('ap') or 0) >= 10) for p in P))
check('العمر 25–29', all(C['a:25']['f'](p) == (25 <= (p.get('a') or 0) <= 29) for p in P))
check('هدفين', all(C['gl:2']['f'](p) == ((p.get('gl') or 0) >= 2) for p in P))
# ما في جنسية في مجموعتين
seen = [n for v in B.CONT.values() for n in v]
check('كل جنسية في مجموعة وحدة بس', len(seen) == len(set(seen)))

# الصفحة: نفس قائمة القارات، وتفهم كل الشروط الجديدة
html = open(f'{R}/grid/index.html', encoding='utf8').read()
m = re.search(r"const KONT=Object\.fromEntries\(Object\.entries\((\{.*?\})\)\.map", html, re.S)
js = json.loads(m.group(1).replace("'", '"')) if m else {}
check('قارات الصفحة = المولّد', {k: {x.replace('_', ' ') for x in v.split()} for k, v in js.items()} == B.CONT)
check('الصفحة تكتب «مب عربي»', "'مب عربي'" in html)
for t in ("t==='k'", "t==='ap'", "t==='a'&&v==='25'", "const n=+v||1"):
    check('الصفحة تفهم ' + t, t in html)
check('الصفحة تعرض «شبكة الخبير»', 'شبكة الخبير' in html and 'G.x' in html)

# البناء: 4 أسابيع من اليوم 30 بعدة بذور — حدود الخانات والأعمدة لكل نظام
for seed in (1, 2, 3):
    g = B.fill({}, 30, 58, P, random.Random(seed))
    for d, x in g.items():
        d = int(d); md = B.mode(d); mn, mx, mall = B.LIM[md]
        ids = [c['id'] for c in x['c']]
        if md == 'old':
            check(f'اليوم {d}: النظام الأول بدون شروط جديدة', not any(C[k].get('v') for k in ids), ids)
        check(f'اليوم {d}: علامة الخبير', bool(x.get('x')) == (md == 'x'))
        mix = sum(1 for k in ids if C[k]['t'] == 'mix')
        check(f'اليوم {d}: المركّبة', mix <= (2 if md == 'x' else 1), ids)
        check(f'اليوم {d}: الأعمدة صالحة', B.ok_cols(ids, C, md), ids)
        for i, r in enumerate(x['r']):
            for j, k in enumerate(ids):
                a = x['a'][f'{i}{j}']
                played = sum(1 for pid in a if (PM[pid].get('ap') or 0) > 0)
                check(f'اليوم {d} خانة {i}{j}: الحجم', mn <= played <= mx and len(a) <= mall, (md, played, len(a)))
                check(f'اليوم {d} خانة {i}{j}: الأجوبة صح', all(PM[pid]['c'] == r and C[k]['f'](PM[pid]) for pid in a))
    xs = [x for d, x in g.items() if B.mode(int(d)) == 'x']
    check('الخبير أغلبه عمودين مركّبين', sum(1 for x in xs if sum(1 for c in x['c'] if C[c['id']]['t'] == 'mix') == 2) >= len(xs) // 2, len(xs))

print(f'النتيجة: {ok} نجح · {bad} فشل')
sys.exit(1 if bad else 0)

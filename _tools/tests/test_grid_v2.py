"""شبكة الدوري v4.1 (قرار إبراهيم 17 ديسمبر «طبق» و«نبغي تنوع»): اليمين يتغير (أندية · إمارات · جنسيات)،
شروط جديدة بدون مجموعات جنسيات، خانات أضيق، و«شبكة الخبير» الخميس والجمعة والسبت.
  python3 _tools/tests/test_grid_v2.py"""
import json, os, random, re, sys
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

# الأيام (اليوم 1 ثلاثاء): النظام والنوع
D = (31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41)
check('النظام لكل يوم', [B.mode(d) for d in D] == ['old', 'old', 'old', 'v2', 'v2', 'v2', 'v2', 'x', 'x', 'x', 'v2'])
check('نوع اليمين لكل يوم', [B.kind(d) for d in D] == ['club', 'club', 'club', 'club', 'nat', 'em', 'nat', 'club', 'em', 'club', 'club'],
      [B.kind(d) for d in D])

# بدون مجموعات جنسيات (قرار إبراهيم: «مب نوع في جنسية اللاعب»)
check('ما في أوروبا/أفريقيا/عربي', not any(k.startswith('k:') or '+k:' in k for k in C) and not hasattr(B, 'CONT'))
for k in ('ap:10', 'ap:1-4', 'a:25', 'gl:2', 'gl:3', 'no:30+', 'gl:1+st:cit', 'p:DF+gl:1', 'p:MD+gl:1', 'em:دبي', 'club:ain'):
    check('شرط جديد ' + k, k in C and C[k].get('v') == 2)
check('10 مباريات', all(C['ap:10']['f'](p) == ((p.get('ap') or 0) >= 10) for p in P))
check('1–4 مباريات', all(C['ap:1-4']['f'](p) == (1 <= (p.get('ap') or 0) <= 4) for p in P))
check('العمر 25–29', all(C['a:25']['f'](p) == (25 <= (p.get('a') or 0) <= 29) for p in P))
check('3 أهداف', all(C['gl:3']['f'](p) == ((p.get('gl') or 0) >= 3) for p in P))
check('رقم 30+', all(C['no:30+']['f'](p) == (str(p.get('no') or '').isdigit() and int(p['no']) >= 30) for p in P))
check('أندية دبي', all(C['em:دبي']['f'](p) == (p['c'] in ('wasl', 'shababahli', 'nasr', 'hatta', 'united')) for p in P))
check('عجمان مب إمارة في الشبكة (نادي واحد)', 'em:عجمان' not in C)
check('المجموعات: اليمين وفوق ما يتشاركون', B.grp('em:دبي') == B.grp('ain') == B.grp('club:ain') == {'place'}
      and B.grp('n:فرنسا') == B.grp('st:cit') == {'nat'} and B.grp('p:DF+gl:1') == {'pos', 'gl'})

# الصفحة تفهم كل الشروط الجديدة واليمين الجديد
html = open(f'{R}/grid/index.html', encoding='utf8').read()
for t in ("t==='club'", "t==='em'", "t==='ap'", "t==='no'&&v==='30+'", "t==='a'&&v==='25'", "const n=+v||1", "ic.startsWith('club:')",
          "ic==='em'", "ic==='shirt30'", 'G.rl', 'شبكة الإمارات', 'شبكة الجنسيات', 'شبكة الخبير'):
    check('الصفحة: ' + t, t in html)
check('الصفحة بدون القارات', 'KONT' not in html and "'dad'" not in html)
m = re.search(r"const EMG=(\{.*?\});", html)
emg = dict(re.findall(r"(\w+):'([^']+)'", m.group(1))) if m else {}
check('إمارات الصفحة = المولّد', all(emg.get(c) == e for c, e in B.EMC.items()) and emg.get('ajman') == 'عجمان', emg)
studio = open(f'{R}/admin/studio/index.html', encoding='utf8').read()
check('الاستوديو يعرف اليمين الجديد', 'q.rl' in studio)

# البناء: 4 أسابيع من اليوم 30 بعدة بذور
for seed in (1, 2, 3):
    g = B.fill({}, 30, 58, P, random.Random(seed))
    for d, x in g.items():
        d = int(d); md = B.mode(d); kd = B.kind(d)
        mn, mx, mall = B.LIM[md + ('w' if kd != 'club' else '')]
        ids = [c['id'] for c in x['c']]
        if md == 'old':
            check(f'اليوم {d}: النظام الأول بدون شروط جديدة', not any(C[k].get('v') for k in ids) and 'rl' not in x, ids)
        check(f'اليوم {d}: علامة الخبير', bool(x.get('x')) == (md == 'x'))
        check(f'اليوم {d}: نوع اليمين', (x.get('k') or 'club') == kd and (('rl' in x) == (kd != 'club')))
        if kd == 'club':
            check(f'اليوم {d}: أندية على اليمين', all(':' not in r for r in x['r']))
        elif kd == 'em':
            check(f'اليوم {d}: الإمارات الثلاث', sorted(x['r']) == sorted('em:' + e for e in B.EMI))
        else:
            check(f'اليوم {d}: جنسيات على اليمين', all(r.startswith('n:') for r in x['r']))
        rg = set().union(*(B.grp(r) for r in x['r']))
        check(f'اليوم {d}: اليمين وفوق من مجموعات مختلفة', not any(B.grp(k) & rg for k in ids), (x['r'], ids))
        mix = sum(1 for k in ids if C[k]['t'] == 'mix')
        check(f'اليوم {d}: المركّبة', mix <= (2 if md == 'x' else 1), ids)
        check(f'اليوم {d}: الأعمدة صالحة', B.ok_cols(ids, C, md), ids)
        for i, r in enumerate(x['r']):
            f = B.rowf(r, C)
            for j, k in enumerate(ids):
                a = x['a'][f'{i}{j}']
                played = sum(1 for pid in a if (PM[pid].get('ap') or 0) > 0)
                check(f'اليوم {d} خانة {i}{j}: الحجم', mn <= played <= mx and len(a) <= mall, (md, kd, played, len(a)))
                every = sorted(p['id'] for p in P if f(p) and C[k]['f'](p))
                check(f'اليوم {d} خانة {i}{j}: الأجوبة = كل اللي يحققون الاثنين', a == every)
    for kd in ('em', 'nat'):
        check(f'في أسبوعين على الأقل يومين {kd}', sum(1 for d in g if B.kind(int(d)) == kd and int(d) >= 34) >= 2)

# إضافة الأجوبة بعد تصحيح البيانات تشتغل لليمين الجديد بعد
g = B.fill({}, 36, 36, P, random.Random(9))['36']
g2 = json.loads(json.dumps(g)); g2['a']['00'] = g2['a']['00'][:-1]
check('add_answers يرجّع الجواب الناقص (يمين إمارات)', B.add_answers(g2, P)['a']['00'] == g['a']['00'])

print(f'النتيجة: {ok} نجح · {bad} فشل')
sys.exit(1 if bad else 0)

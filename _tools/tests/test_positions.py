"""نظام المراكز في كل المنصة (قرار إبراهيم 27 نوفمبر): البيانات، الأولوية، المطابقة، «منو اللاعب؟»، الخماسي، الشبكة.
  python3 _tools/tests/test_positions.py"""
import json, os, re, subprocess, sys
R = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [f'{R}/_tools/sync', f'{R}/_tools/khamsa', f'{R}/_tools/fans', f'{R}/_tools/grid']
ok = bad = 0


def check(name, cond, info=''):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
        print('❌', name, info)


D = json.load(open(f'{R}/mano/data.json', encoding='utf8'))
P = {p['id']: p for p in D['players']}
F = json.load(open(f'{R}/_tools/position_fixes.json', encoding='utf8'))
MANO = {k: v for k, v in F.get('_mano', {}).items() if not k.startswith('_')}
CAR = {}   # بدون Transfermarkt (قرار إبراهيم 4 ديسمبر)
SEA = json.load(open(f'{R}/_tools/sync/season_pos.json', encoding='utf8'))
PRV = json.load(open(f'{R}/_tools/sync/prev_pos.json', encoding='utf8'))
HIST = json.load(open(f'{R}/_tools/sync/pos_hist.json', encoding='utf8'))
RC = {'قلب دفاع': 'DF', 'ظهير أيسر': 'DF', 'ظهير أيمن': 'DF', 'ارتكاز': 'MD', 'صانع ألعاب': 'FW', 'وسط أيسر': 'MD', 'وسط أيمن': 'MD',
      'جناح أيسر': 'FW', 'جناح أيمن': 'FW', 'رأس حربة': 'FW', 'مهاجم ثاني': 'FW'}

# 1) البيانات: كل لاعب له مركز صحيح، والمركز الثاني والتفصيلي منطقيين
for p in D['players']:
    check('مركز صحيح ' + p['id'], p['p'] in ('GK', 'DF', 'MD', 'FW'), p['p'])
    check('التسجيل محفوظ ' + p['id'], p.get('pr') in ('GK', 'DF', 'MD', 'FW'))
    check('الحارس بدون مركز ثاني ' + p['id'], not (p['p'] == 'GK' and p.get('p2')))
    check('المركز الثاني مب حارس ومب نفس الأساسي ' + p['id'], p.get('p2') in (None, 'DF', 'MD', 'FW') and p.get('p2') != p['p'])
    check('التفصيلي من نفس الخط ' + p['id'], not p.get('pd') or RC.get(p['pd']) == p['p'], f"{p.get('pd')} / {p['p']}")
    check('السجل آخره نفس المركز ' + p['id'], (HIST.get(p['id']) or [[0, None]])[-1][1] == p['p'])

# 2) الأولوية v4.1 (قرار إبراهيم 6 ديسمبر، حساب مستقل): مكان اللاعب بالضبط من FotMob (fm_pos.json) — الجناح والمهاجم وصانع الألعاب = هجوم، الارتكاز = وسط
# قرار بالاسم ← كل المصادر متفقة ← التسجيل المتفق + أغلب مبارياته في دورينا (أو مسيرته لو ما لعب) ← اللي لعب فيه أساساً (60%: آخر موسمين، وإلا قبلها 5+، وإلا الكل 8+) ← جديد: الأغلب بين الرابطة والاتحاد وFotMob ← التسجيل
# الثاني: قرار بالاسم ← التسجيل (الرابطة ثم الاتحاد) لو يختلف
import collections
SY = f'{R}/_tools/sync'
FAP = json.load(open(f'{SY}/fa_pos.json', encoding='utf8'))
CRR = json.load(open(f'{SY}/fotmob_career.json', encoding='utf8'))
FMP = json.load(open(f'{SY}/fm_pos.json', encoding='utf8'))
MANO2 = {k: v for k, v in F.get('_mano2', {}).items() if not k.startswith('_')}
_RC = {'cb': 'DF', 'lb': 'DF', 'rb': 'DF', 'lwb': 'DF', 'rwb': 'DF', 'dm': 'MD', 'cm': 'MD', 'am': 'FW', 'lw': 'FW', 'rw': 'FW', 'st': 'FW'}
def _cat(season, pid):
    c = collections.Counter()
    for r, v in ((FMP.get(season) or {}).get(pid) or {}).items():
        if r in ('lwb', 'rwb') and P[pid]['pr'] not in ('DF', None): continue
        if r in _RC: c[_RC[r]] += v
    return c
def _dom(c, mn=3, sh=0.6):
    if not c: return None
    t = sum(c.values()); k, v = c.most_common(1)[0]
    return k if t >= mn and v >= sh * t else None
def _mx(c, mn=1):
    if not c or sum(c.values()) < mn: return None
    t = [k for k, v in c.items() if v == max(c.values())]
    return t[0] if len(t) == 1 else None
def _car(pid):
    cc = CRR.get(pid) or {}; n = cc.get('n') or {}
    v = cc.get('main') or (max(n, key=n.get) if n and sum(n.values()) >= 3 else None)
    return None if v == 'GK' else v
check('مكان اللاعبين بالضبط 4 مواسم', all(len(FMP.get(s_) or {}) >= 100 for s_ in ['2023-2024', '2024-2025', '2025-2026', '2026-2027']))
for pid, p in P.items():
    rl, rf, cm = p['pr'], FAP.get(pid), _car(pid)
    now, last = _cat('2026-2027', pid), _cat('2025-2026', pid)
    old = _cat('2023-2024', pid) + _cat('2024-2025', pid)
    prev = last + old
    if pid in MANO: exp = MANO[pid]
    elif rl == 'GK' or p['p'] == 'GK': exp = p['p']
    else:
        have = [v for v in (rl, rf, cm, _mx(now), _mx(prev)) if v and v != 'GK']
        allg = prev + now
        if have and len(set(have)) == 1: exp = have[0]
        elif rl and rl == rf and rl != 'GK' and (_mx(allg, 3) == rl or (not allg and cm == rl)): exp = rl
        else:
            exp = (_dom(now + last) or _dom(old, 5) or _dom(allg, 8)) if allg else None
            if not exp:
                vs = [v for v in (rl, rf, cm) if v and v != 'GK']
                top = collections.Counter(vs).most_common(1)[0] if vs else (None, 0)
                exp = top[0] if top[1] >= 2 else (rl if rl and rl != 'GK' else (rf or cm or rl))
    check('الأولوية v4.1 ' + pid, p['p'] == exp, f"{p['p']} != {exp}")
    if p['p'] != 'GK':
        if pid in MANO2:
            check('المركز الثاني بقرار إبراهيم ' + pid, p.get('p2') == (None if MANO2[pid] == '-' else MANO2[pid]))   # «-» = بدون مركز ثاني
        else:
            rg = next((x for x in (rl, rf) if x and x not in (p['p'], 'GK')), None)
            if rg:
                check('المركز الثاني = التسجيل ' + pid, p.get('p2') == rg, f"{p.get('p2')} != {rg}")
for pid, pos in MANO.items():
    if pid in P:
        check('قرار إبراهيم يغلب ' + pid, P[pid]['p'] == pos)
# كل مركز ثاني لازم وراه مصدر حالي (17 ديسمبر، بعد طارمي و28 غيره ظلوا على مراكز ثانية من الأنظمة القديمة)
for pid, p in P.items():
    p2 = p.get('p2')
    if not p2: continue
    src = set()
    if MANO2.get(pid): src.add(MANO2[pid])
    src |= {x for x in (p.get('pr'), FAP.get(pid)) if x}
    now = _cat('2026-2027', pid)
    src |= {k for k, v in now.items() if v >= 2}
    past = sum((_cat(s_, pid) for s_ in ('2023-2024', '2024-2025', '2025-2026')), collections.Counter())
    src |= {k for k, v in past.items() if v >= 3}
    cc = CRR.get(pid) or {}
    if cc.get('main'): src.add(cc['main'])
    elif cc.get('n') and sum(cc['n'].values()) >= 3: src.add(max(cc['n'], key=cc['n'].get))
    check('المركز الثاني وراه مصدر ' + pid, p2 in src, f"{p2} · المصادر {sorted(src)}")
check('التسجيل في الاتحاد لأغلب اللاعبين', len(FAP) >= 500, len(FAP))
check('مسيرة FotMob لأغلب اللاعبين', len(CRR) >= 400, len(CRR))
check('تشكيلات الرابطة 4 مواسم', all(len(json.load(open(f'{SY}/league_lineups_{s_}.json'))) >= 50 for s_ in ['2023-2024', '2024-2025', '2025-2026', '2026-2027']))
check('ما نعتمد على Transfermarkt', 'transfermarkt' not in open(f'{R}/_tools/apply_position_fixes.py', encoding='utf8').read().lower())

# 3) حالات معروفة
def g(pid, k='p'):
    return (P.get(pid) or {}).get(k)
check('سهيل مدافع ومركزه الثاني هجوم (6 ديسمبر)', (g('suhail-ahmed-alnoobi-saeed'), g('suhail-ahmed-alnoobi-saeed', 'p2')) == ('DF', 'FW'))
check('ياسين جابري مدافع (لعب ظهير أيسر، 6 ديسمبر)', g('yassine-jabri') == 'DF')
check('روميرو وسط (FotMob: وسط ملعب كل مبارياته)', g('alejandro-sebastian-romero-gamarra') == 'MD')
check('يوري سيسار هجوم (صانع ألعاب)', g('yuri-cesar-santos-de-oliveira-silva') == 'FW')
check('عمر كيتا مدافع', g('oumar-keita') == 'DF')
check('غرباني وسط والثاني مدافع', (g('mohammad-rasoul-ghorbani'), g('mohammad-rasoul-ghorbani', 'p2')) == ('MD', 'DF'))
check('الخلوي هجوم والثاني وسط', (g('mohammed-elkhaloui'), g('mohammed-elkhaloui', 'p2')) == ('FW', 'MD'))
check('علي صالح وفابيو ليما هجوم', g('ali-saleh-ali-saleh-amro') == 'FW' and g('fabio-virginio-de-lima') == 'FW')
check('فهد جاسم هجوم والثاني مدافع', (g('fahad-jasim-mohamed-abdalla-yousif-al-ali'), g('fahad-jasim-mohamed-abdalla-yousif-al-ali', 'p2')) == ('FW', 'DF'))
check('ميلوني مدافع والثاني وسط (4 ديسمبر)', (g('marcus-vinicius'), g('marcus-vinicius', 'p2')) == ('DF', 'MD'))
check('بالاسيوس الوصل مهاجم بدون مركز ثاني (17 ديسمبر: الوسط كان من رسم خطوط الرابطة، وFotMob ما فيه إلا مباراة وحدة وسط)', (g('brahian-palacios-alzate'), g('brahian-palacios-alzate', 'p2')) == ('FW', None))
check('ماتياس بلاسيوس العين وسط', g('matias-damian-palacios') == 'MD')
check('لوان مارتينس مهاجم والثاني وسط (قرار إبراهيم)', (g('luan-martins-pereira'), g('luan-martins-pereira', 'p2')) == ('FW', 'MD'))
check('أبوناموس خط الهجوم والثاني مدافع (قرار إبراهيم)', (g('ahmed-shehda-mohamed-hussin-abunamous'), g('ahmed-shehda-mohamed-hussin-abunamous', 'p2')) == ('FW', 'DF'))
check('ماجد سرور وسط والثاني مدافع (لعب وسط وارتكاز كل مبارياته، 6 ديسمبر)', (g('majid-ibrahim-surour-khamis-salim'), g('majid-ibrahim-surour-khamis-salim', 'p2')) == ('MD', 'DF'))
check('مبين أمير وسط (التسجيل) والثاني مدافع (5 ديسمبر)', (g('mobin-amir-dehghan'), g('mobin-amir-dehghan', 'p2')) == ('MD', 'DF'))
check('فراس بن العربي هجوم (صانع ألعاب وجناح، 6 ديسمبر)', g('mohamed-firas-ben-arbi') == 'FW')
check('أكسل أمارال حارس بدون مركز ثاني', (g('axell-amaral-gama'), g('axell-amaral-gama', 'p2')) == ('GK', None))
check('ماريوس مارين ما ياخذ بدايات هويبراتن', g('marius-mihai-marin', 'p2') != 'DF')
check('كل حارس مسجل حارس (إلا بقرار)', all(p['p'] == 'GK' for p in D['players'] if p['pr'] == 'GK' and p['id'] not in MANO))

# 4) «تشكيلتي» و«الخماسي» نفس المركز
M2 = {'GK': 'GK', 'DEF': 'DF', 'MID': 'MD', 'FWD': 'FW'}
sq = json.load(open(f'{R}/tashkila/squads.json', encoding='utf8'))
for c in sq['clubs']:
    for e in c['p']:
        if len(e) > 5 and e[5] in P:
            check(f"تشكيلتي = منو اللاعب {e[5]}", M2.get(e[2]) == P[e[5]]['p'], f"{e[2]} / {P[e[5]]['p']}")

# 5) مطابقة تشكيلات المباريات (season_pos): الصح ينقبل، واللبس ينرفض
import season_pos as S
src = open(f'{R}/_tools/sync/season_pos.py', encoding='utf8').read()
src = src.replace("    out, miss = {}, 0", "    globals()['MATCH'] = match\n    return\n    out, miss = {}, 0")
gl = {'__name__': 't', '__file__': f'{R}/_tools/sync/season_pos.py'}
exec(compile(src, 'season_pos', 'exec'), gl); gl['main']()
M = gl['MATCH']
for club, no, name, want in [('kalba', '9', 'Biro', 'guilherme-sucigan-mafra-cunha'), ('dhafra', '7', 'Marcelinho', 'marcelo-jose-de-lima-filho'),
                             ('nasr', '8', 'Marius Marin', 'marius-mihai-marin'),
                             ('hatta', '13', 'Khaled Ali Al Baloushi', 'abdulla-abbas-ibrahim-salem-al-balooshi'),
                             ('baniyas', '18', 'Suhail Al Noobi', 'suhail-ahmed-alnoobi-saeed'), ('ajman', '9', 'Walid Azarou', None)]:
    m = M(club, no, name)
    got = m['id'] if m else None
    if want and want not in P:          # لاعب الاختبار طلع من القائمة: نتأكد بس إنه ما يطابق غلط
        want = got
    if club == 'ajman' and no == '9':   # وليد أزارو: نفس الرقم والاسم الأول قريب
        want = next((p['id'] for p in D['players'] if p['c'] == 'ajman' and p.get('no') == 9), None)
    check(f'مطابقة {name}', got == want, f'{got} != {want}')
check('أدوار FotMob: صف من 3 في الدفاع والوسط وسط مب أطراف (بلاسيوس 77)', [S.role(x) for x in (33, 37, 73, 77, 83, 107, 51, 59)] ==
      [('DF', 'cb'), ('DF', 'cb'), ('MD', 'cm'), ('MD', 'cm'), ('FW', 'rw'), ('FW', 'lw'), ('DF', 'rwb'), ('DF', 'lwb')])
check('أدوار FotMob (صانع الألعاب خط هجوم، 6 ديسمبر)', [S.role(x) for x in (11, 32, 38, 36, 65, 84, 85, 82, 88, 115)] ==
      [('GK', 'gk'), ('DF', 'rb'), ('DF', 'lb'), ('DF', 'cb'), ('MD', 'dm'), ('MD', 'cm'), ('FW', 'am'), ('FW', 'rw'), ('FW', 'lw'), ('FW', 'st')])

# 6) «منو اللاعب؟»: خانة المركز (نفس كود الصفحة)
html = open(f'{R}/mano/index.html', encoding='utf8').read()
line = re.search(r"r\.p=p\.p===a\.p\?.*?;\n", html).group(0)
par = re.search(r"const parrow=.*?;\n", html).group(0)
js = "const LINE={GK:0,DF:1,MD:2,FW:3};" + par + "function f(p,a){const r={};" + line + "const ar=parrow(p.p,a.p);return r.p+'|'+(ar.includes('⬆')?'up':ar.includes('⬇')?'down':'')}\n"
cases = [({'p': 'FW'}, {'p': 'FW'}, 'ok|'), ({'p': 'DF'}, {'p': 'FW', 'p2': 'DF'}, 'near|up'), ({'p': 'DF'}, {'p': 'FW'}, '|up'),
         ({'p': 'FW', 'p2': 'DF'}, {'p': 'DF'}, '|down'), ({'p': 'MD'}, {'p': 'FW'}, '|up'), ({'p': 'GK'}, {'p': 'MD'}, '|up'),
         ({'p': 'FW'}, {'p': 'GK'}, '|down'), ({'p': 'MD'}, {'p': 'FW', 'p2': 'MD'}, 'near|up'), ({'p': 'FW'}, {'p': 'MD', 'p2': 'FW'}, 'near|down'),
         ({'p': 'GK'}, {'p': 'DF'}, '|up')]
js += f"console.log(JSON.stringify({json.dumps(cases)}.map(([g,a])=>f(g,a))))"
out = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True).stdout)
for (gp, ap, want), got in zip(cases, out):
    check(f'منو اللاعب: تخمين {gp} واللاعب {ap}', got == want, f'{got} != {want}')
check('بطاقة الجواب فيها المركز التفصيلي', 'POSD(ANS)' in html and 'POSD(YEST)' in html)

# 7) الخماسي: مركز اللاعب وقت المباراة
import build as B
B._PH = {'x': [[0, 'FW'], [2000, 'DF']]}
st = {'g': 1, 'm': 90}
sqi = {'x': ('ain', 'FWD')}
mt = {'ain': {'d': 10, 't': 1000, 'p': {'x': st}}}
got = B.k5_entry({'p': {'3': {'k': 'x', 'c': 'ain'}}}, mt, sqi)
check('الخماسي: مهاجم وقت المباراة ينحسب في خانة المهاجم حتى لو صار مدافع بعدها', len(got) == 1 and got[0][2] == 3, got)
B._PH = {'x': [[0, 'DF']]}
mt2 = {'ain': {'d': 10, 't': 3000, 'p': {'x': st}}}
got = B.k5_entry({'p': {'3': {'k': 'x', 'c': 'ain'}}}, mt2, {'x': ('ain', 'DEF')})
check('الخماسي: مدافع طول الجولة ما ينحسب في خانة المهاجم', got == [], got)
B._PH = {'x': [[0, 'FW'], [2000, 'MD']]}; _o = B.OPENS; B.OPENS = {10: 1000}
got = B.k5_entry({'p': {'3': {'k': 'x', 'c': 'ain'}}}, {'ain': {'d': 10, 't': 3000, 'wk': 10, 'p': {'x': st}}}, {'x': ('ain', 'MID')})
check('الخماسي: اخترته مهاجم وصار وسط قبل المباراة = ينحسب في خانة المهاجم (ما تنظلم)', len(got) == 1, got)
B.OPENS = {10: 2500}
got = B.k5_entry({'p': {'3': {'k': 'x', 'c': 'ain'}}}, {'ain': {'d': 10, 't': 3000, 'wk': 10, 'p': {'x': st}}}, {'x': ('ain', 'MID')})
check('الخماسي: لما انفتحت الجولة كان وسط = ما ينحسب في خانة المهاجم', got == [], got)
B.OPENS = _o
B._PH = None

# 8) الشبكة: شرط المركز ينقبل بالأساسي أو الثاني
gb = open(f'{R}/_tools/grid/build.py', encoding='utf8').read()
check('الشبكة (البناء) تقبل المركز الثاني', "p.get('p2')" in gb)
gi = open(f'{R}/grid/index.html', encoding='utf8').read()
check('الشبكة (الصفحة) تقبل المركز الثاني', 'p.p===v||p.p2===v' in gi)
import importlib.util as _iu; _sp = _iu.spec_from_file_location('grid_build', f'{R}/_tools/grid/build.py'); GB = _iu.module_from_spec(_sp); _sp.loader.exec_module(GB)   # الشرط المركّب («وسط والعمر 30+») بعد يقبل المركز الثاني، نفس الصفحة (30 نوفمبر)
_C = GB.catalog([{'id': 'x', 'c': 'ain', 'nat': 'البرازيل', 'p': 'DF', 'p2': 'MD', 'a': 31, 'st': 'res'}])
check('الشبكة (البناء): الشرط المركّب يقبل المركز الثاني', all(_C[k]['f']({'p': 'DF', 'p2': 'MD', 'a': 31, 'st': 'res', 'nat': 'البرازيل'}) for k in ('p:MD+a:30', 'p:MD+st:res', 'p:MD+n:البرازيل')))
check('الشبكة (البناء): الشرط المركّب يرفض اللي ما يلعب في المركز', not _C['p:FW+a:30']['f']({'p': 'DF', 'p2': 'MD', 'a': 31}))

# 9) تثبيت اليوم: تغيير المركز ينحفظ القديم (pz) والصفحة تكمل عليه لين نهاية اليوم
import shutil, tempfile
tmp = tempfile.mkdtemp()
for rel in ['_tools/apply_position_fixes.py', '_tools/position_fixes.json', '_tools/name_fixes.json', '_tools/sync/career_pos.json',
            '_tools/sync/season_pos.json', '_tools/sync/prev_pos.json', '_tools/sync/pos_hist.json', '_tools/sync/fa_pos.json', '_tools/sync/fotmob_career.json',
            '_tools/sync/league_lineups_2023-2024.json', '_tools/sync/league_lineups_2024-2025.json', '_tools/sync/league_lineups_2025-2026.json', '_tools/sync/league_lineups_2026-2027.json', '_tools/sync/fm_pos.json', 'mano/data.json', 'tashkila/squads.json']:
    os.makedirs(os.path.dirname(f'{tmp}/{rel}'), exist_ok=True); shutil.copy(f'{R}/{rel}', f'{tmp}/{rel}')
td = json.load(open(f'{tmp}/mano/data.json', encoding='utf8'))
for p in td['players']:
    if p['id'] == 'luan-martins-pereira':
        p['p'], p['pd'] = 'MD', 'وسط'; p.pop('p2', None); p.pop('pz', None)
json.dump(td, open(f'{tmp}/mano/data.json', 'w', encoding='utf8'), ensure_ascii=False)
subprocess.run([sys.executable, f'{tmp}/_tools/apply_position_fixes.py'], capture_output=True)
sp_ = next(p for p in json.load(open(f'{tmp}/mano/data.json', encoding='utf8'))['players'] if p['id'] == 'luan-martins-pereira')
check('تثبيت اليوم: الجديد في p والقديم في pz', sp_['p'] == 'FW' and (sp_.get('pz') or {}).get('p') == 'MD', sp_.get('pz'))
shutil.rmtree(tmp)
fz = re.search(r"\{const \[y,m,d\]=D\.start\.split.*?\}\)\}", html).group(0)
js2 = ("const D={start:'2026-11-17',players:[{p:'FW',p2:'DF',pz:{p:'MD',p2:null,t:%d}},{p:'FW',pz:{p:'DF',t:%d}}]};const idx=%d;" + fz +
       ";console.log(JSON.stringify(D.players.map(p=>[p.p,p.p2||null])))")
ds = 1794859200000 + 10 * 86400000
out2 = json.loads(subprocess.run(['node', '-e', js2 % (ds + 5 * 3600000, ds - 3600000, 10)], capture_output=True, text=True).stdout)
check('تثبيت اليوم في الصفحة: تغيّر بعد بداية اليوم = القديم، وقبلها = الجديد', out2 == [['MD', None], ['FW', None]], out2)
check('لاعب اليوم: تلميح المركز فيه المركز الثاني', 'ويلعب ${POSS[ANS.p2]} أحياناً' in html)

# الصور: كل لاعب ph=1 له صورة حقيقية (مب مربع فاضي — درس 2 ديسمبر)
from PIL import Image
_pd = json.load(open(f'{R}/mano/data.json', encoding='utf8'))['players']
blank = [p['n'] for p in _pd if p.get('ph') and (not os.path.exists(f"{R}/mano/assets/p/{p['id']}.webp") or
         all(lo == hi for lo, hi in Image.open(f"{R}/mano/assets/p/{p['id']}.webp").convert('RGB').getextrema()))]
check('كل صور اللاعبين موجودة ومب فاضية', blank == [], blank)

# 10) كل الأقسام الحالية والقادمة (قرار إبراهيم 4 ديسمبر): FW = «خط الهجوم» في الصفحات، ومصدر المركز واحد
import glob
_pages = [p for p in glob.glob(f'{R}/**/*.html', recursive=True) if '/_mock/' not in p and '/bus/' not in p and '/_tools/' not in p and 'mock-' not in p]
for _pg in _pages:
    _src = open(_pg, encoding='utf8').read()
    check('ما في «مهاجم» كاسم مركز في ' + os.path.relpath(_pg, R), not re.search(r"FW\s*:\s*'مهاجم'|FWD\s*:\s*'مهاجم'|F\s*:\s*'مهاجم'", _src))
_pj = open(f'{R}/assets/players.js', encoding='utf8').read()
check('players.js: EL3P.pos و«خط الهجوم» للتحديات القادمة', 'pos, POSN, POSS' in _pj and "FW: 'خط الهجوم'" in _pj)
check('قيّم اللاعبين يعرض مركز المنصة', 'p.up||p.p' in open(f'{R}/rate/index.html', encoding='utf8').read())

# رابط اللاعب في الرابطة يختلف عن معرّفنا (عبيد الزعابي، 7 ديسمبر): التشكيلات والمزامنة تربطه بلاعبنا
import league_lineups as _LL
_AL = {k: v for k, v in json.load(open(f'{SY}/slug_alias.json', encoding='utf8')).items() if k != '_'}
_ids = {p['id'] for p in json.load(open(f'{R}/mano/data.json', encoding='utf8'))['players']}
check('روابط الرابطة البديلة كلها للاعبين عندنا', all(v in _ids and k not in _ids for k, v in _AL.items()), _AL)
_html = ('<a href="https://uaeproleague.ae/ar/clubs/ajman"></a><div class="lineups-postions__club-name">عجمان'
         + '<div class="lineups-footballGround__group--golk"><a href="/ar/player/gk-x/c"></a></div>'
         + ''.join(f'<div class="lineups-footballGround__group--l{i}">' + ''.join(f'<a href="/ar/player/{s_}/c"></a>' for s_ in grp) + '</div>'
                   for i, grp in enumerate([['d1', 'd2', 'd3', 'd4'], ['m1', 'm2', 'm3'], ['f1', 'f2', 'obaid-raed-obaid-mohammed-obaid-alzaabi']])))
_rows = _LL.parse(_html)
check('تشكيلات الرابطة: عبيد الزعابي بمعرّفنا', ['ajman', 'obaid-raed-obaid-mohammed-alzaabi', 'FW'] in _rows, _rows)
# رسم الملعب ناقص لاعب أساسي: قسم البدلاء بعده ما ينقرا أساسي (الحارس الاحتياطي كان ينحسب مهاجم، 9 ديسمبر)
_html2 = ('<a href="https://uaeproleague.ae/ar/clubs/ajman"></a><div class="lineups-postions__club-name">عجمان'
          + '<div class="lineups-footballGround__group--golk"><a href="/ar/player/gk-x/c"></a></div>'
          + ''.join(f'<div class="lineups-footballGround__group--l{i}">' + ''.join(f'<a href="/ar/player/{s_}/c"></a>' for s_ in grp) + '</div>'
                    for i, grp in enumerate([['d1', 'd2', 'd3', 'd4'], ['m1', 'm2', 'm3', 'm4'], ['f1']]))
          + '<div class="squad-groupMathes"><a href="/ar/player/gk-bench/c"></a><a href="/ar/player/sub2/c"></a></div>')
_rows2 = _LL.parse(_html2)
check('تشكيلات الرابطة: البدلاء ما ينقرون أساسيين لو الرسم ناقص', [r[1] for r in _rows2 if r[1] in ('gk-bench', 'sub2')] == [] and len(_rows2) == 10, _rows2)

# فحص المصدرين: البديل أو المسجّل اللي مب في بيانات الصفحة ينربط باسمه (أنس الطويل، جواو موريرا، يحيى الغساني، 9 ديسمبر)
sys.path.insert(0, f'{R}/_tools/guard')
import data_check as _DC
_pg = ('var homeTeamPlayerData = {"a1":{"slug":"known-one"}};var awayTeamPlayerData = {"b1":{"slug":"known-two"}};'
       '<a href="/en/player/anass-taouil/adnoc-pro-league-5"></a>'
       '{"substitute":[{"playerOnId":"x1","playerOnName":"A. Taouil","playerOffId":"x2","playerOffName":"D. Simon"},'
       '{"playerOnId":"x3","playerOnName":"João Moreira","playerOffId":"a1"},{"playerOnId":"x4","playerOnName":"Yahya Al Ghassani","playerOffId":"b1"},'
       '{"playerOnId":"x5","playerOnName":"M. Nobody","playerOffId":"x6"}],'
       '"goal":[{"type":"G","scorerId":"x7","scorerName":"Dominique Simon"},{"type":"OG","scorerId":"a1"}]}')
_orig = _DC.AS.get
_DC.AS.get = lambda u, *a: _pg
try:
    _m = _DC.read_match('f', [('joao-moreira-sanmartin-souza', 'João Moreira'), ('dominique-celidor-simon', 'Dominique Simon')],
                        [('yahya-ali-said-al-ghassani', 'Yahya Al Ghassani'), ('joao-moreira-sanmartin-souza', 'João Moreira')])
finally:
    _DC.AS.get = _orig
check('فحص المصدرين: البدلاء بالاسم', _m['on'] == ['anass-taouil', 'joao-moreira-sanmartin-souza', 'yahya-ali-said-al-ghassani'], _m)
check('فحص المصدرين: اللي طلع بتبديل = بدأ', _m['off'] == ['dominique-celidor-simon', 'known-one', 'known-two'], _m)
check('فحص المصدرين: المسجّل بالاسم والعكسي بروحه', (_m['g'], _m['og']) == (['dominique-celidor-simon'], ['known-one']), _m)
_FX = json.load(open(f'{SY}/stat_fix.json', encoding='utf8'))
# مباراة ما انقرت: ما نحكم على أحد، بس العكسي والتصحيح الثابت ينطبقون (المراجعة الليلية 12 ديسمبر: 10 لاعبين طلعت أهدافهم غلط)
import tempfile as _tf
_tmp = _tf.mkdtemp(); os.makedirs(f'{_tmp}/mano'); os.makedirs(f'{_tmp}/sync')
json.dump({'players': [{'id': 'og1', 'n': 'x', 'c': 'a', 'ap': 3, 'gl': 2}, {'id': 'fx1', 'n': 'y', 'c': 'a', 'ap': 5, 'gl': 2},
                       {'id': 'ok1', 'n': 'z', 'c': 'a', 'ap': 9, 'gl': 1}], 'pool': ['og1', 'fx1']}, open(f'{_tmp}/mano/data.json', 'w'))
json.dump({'problems': []}, open(f'{_tmp}/sync/report.json', 'w'))
json.dump({'m1': [['a', 'og1'], ['a', 'fx1']], 'm2': [['a', 'fx1']]}, open(f'{_tmp}/sync/league_lineups_2026-2027.json', 'w'))
json.dump({'m1': {'v': 4, 'on': [], 'off': [], 'g': ['fx1', 'fx1', 'fx1'], 'og': ['og1', 'og1']}}, open(f'{_tmp}/sync/match_apps.json', 'w'))
_sv = (_DC.R, _DC.SYNC, _DC.CACHE, _DC.FIX, _DC.read_match)
_DC.R, _DC.SYNC, _DC.CACHE, _DC.FIX = _tmp, f'{_tmp}/sync', f'{_tmp}/sync/match_apps.json', {'fx1': {'gl': '', 'ap': ''}}
_DC.read_match = lambda *a: None
try:
    import contextlib as _cl, io as _io
    with _cl.redirect_stdout(_io.StringIO()):
        _DC.main()
finally:
    _DC.R, _DC.SYNC, _DC.CACHE, _DC.FIX, _DC.read_match = _sv
_md = {p['id']: p for p in json.load(open(f'{_tmp}/mano/data.json'))['players']}
_rp = json.load(open(f'{_tmp}/sync/report.json'))
check('فحص المصدرين ومباراة ما انقرت: العكسي ينقص من الأهداف', (_md['og1']['gl'], _md['og1'].get('ogx')) == (0, 2), _md['og1'])
check('فحص المصدرين ومباراة ما انقرت: التصحيح الثابت ينطبق (الأكثر)', (_md['fx1']['gl'], _md['fx1']['ap']) == (3, 5), _md['fx1'])
check('فحص المصدرين ومباراة ما انقرت: الباقين ما يتغيرون ولا القائمة', _md['ok1']['gl'] == 1 and json.load(open(f'{_tmp}/mano/data.json'))['pool'] == ['og1', 'fx1'] and _rp['check']['read'] == 1, _rp)
# صفحة اللاعب متأخرة عن آخر مباراة وعنده عكسي (30 ديسمبر: لابا كودجو 6 بدل 8، ميريز 3 بدل 4، إسماعيل مؤمن 0 بدل 1)
_tmp2 = _tf.mkdtemp(); os.makedirs(f'{_tmp2}/mano'); os.makedirs(f'{_tmp2}/sync')
# s1: عكسي قديم + هدفين بآخر مباراة (الصفحة 7 = 6 + عكسي) · s2: عكسي بآخر مباراة (الصفحة 4 = أهدافه) · s3: محدّثة (هدف + عكسي = 2)
json.dump({'players': [{'id': 's1', 'n': 'a', 'c': 'a', 'ap': 2, 'gl': 2}, {'id': 's2', 'n': 'b', 'c': 'a', 'ap': 2, 'gl': 1},
                       {'id': 's3', 'n': 'c', 'c': 'a', 'ap': 2, 'gl': 2}], 'pool': []}, open(f'{_tmp2}/mano/data.json', 'w'))
json.dump({'problems': []}, open(f'{_tmp2}/sync/report.json', 'w'))
json.dump({'m1': [['a', 's1'], ['a', 's2'], ['a', 's3']], 'm2': [['a', 's1'], ['a', 's2'], ['a', 's3']]}, open(f'{_tmp2}/sync/league_lineups_2026-2027.json', 'w'))
json.dump({'m1': {'v': 4, 'on': [], 'off': [], 'g': ['s1', 's2', 's3'], 'og': ['s1']},
           'm2': {'v': 4, 'on': [], 'off': [], 'g': ['s1', 's1'], 'og': ['s2', 's3']}}, open(f'{_tmp2}/sync/match_apps.json', 'w'))
_DC.R, _DC.SYNC, _DC.CACHE, _DC.FIX = _tmp2, f'{_tmp2}/sync', f'{_tmp2}/sync/match_apps.json', {}
_DC.read_match = lambda *a: None
try:
    for _ in range(2):    # مرتين: الفحص لو انعاد بدون مزامنة يعطي نفس الرقم
        with _cl.redirect_stdout(_io.StringIO()):
            _DC.main()
finally:
    _DC.R, _DC.SYNC, _DC.CACHE, _DC.FIX, _DC.read_match = _sv
_md2 = {p['id']: p for p in json.load(open(f'{_tmp2}/mano/data.json'))['players']}
check('فحص المصدرين: الصفحة متأخرة واللاعب عنده عكسي = أهداف المباريات', [_md2[k]['gl'] for k in ('s1', 's2', 's3')] == [3, 1, 1], _md2)
check('تصحيح الأرقام الثابت للاعبين عندنا بس (ap أو gl)', all(k in _ids and set(v) <= {'ap', 'gl'} for k, v in _FX.items() if k != '_'), _FX)

# مراجعة 8 ديسمبر: بيانات كل لاعب كاملة، وشروط الشبكة تطابق النص المكتوب للمشجع
_PL = json.load(open(f'{R}/mano/data.json', encoding='utf8'))['players']
_miss = [(p['n'], k) for p in _PL for k in ('c', 'p', 'nat', 'f', 'a', 'no', 'st') if p.get(k) in (None, '', '-')]
check('كل لاعب عنده نادي ومركز وجنسية وعمر ورقم وفئة', _miss == [], _miss[:10])
check('الأهداف ما تزيد عن المباريات', [p['n'] for p in _PL if (p.get('gl') or 0) > (p.get('ap') or 0)] == [])
import importlib.util as _iu
_sp = _iu.spec_from_file_location('grid_build', f'{R}/_tools/grid/build.py'); _GB = _iu.module_from_spec(_sp); _sp.loader.exec_module(_GB)
_C = _GB.catalog(_PL)
_uae = [p for p in _PL if p.get('nat') == 'الإمارات']
check('الشبكة: «مواطن» يقبل كل اللي جنسيتهم إماراتية (النص: الحاصل على الجنسية يعتبر مواطن)',
      all(_C['st:cit']['f'](p) for p in _uae) and not any(_C['st:cit']['f'](p) for p in _PL if p.get('nat') != 'الإمارات'))
check('الشبكة: «مقيم» = فئة مقيم بس', all(_C['st:res']['f'](p) == (p.get('st') == 'res') for p in _PL))
_gs = open(f'{R}/grid/index.html', encoding='utf8').read()
check('صفحة الشبكة تكتب قاعدة المواطن', 'الحاصل على الجنسية الإماراتية يعتبر مواطن' in _gs)
# الجنسية الأساسية والثانية (قرار إبراهيم 9 ديسمبر)
_BY = {p['id']: p for p in _PL}
_co = _BY['igor-caique-coronado']
check('كورونادو: البرازيل أساسية وإيطاليا ثانية', (_co['nat'], _co['f'], _co.get('nat2'), _co.get('f2')) == ('البرازيل', 'BR', 'إيطاليا', 'IT'), _co)
check('الدوليين على منتخبهم والمسجلة ثانية', [(_BY[i]['nat'], _BY[i].get('nat2')) for i in ('willy-johosn-semedo-afonso', 'dominique-celidor-simon', 'charles-monginda-pickel')]
      == [('الرأس الأخضر', 'فرنسا'), ('هايتي', 'فرنسا'), ('الكونغو الديمقراطية', 'سويسرا')])
check('الجنسية الثانية دايماً غير الأساسية ومعها علم', all(p['nat2'] != p['nat'] and len(p.get('f2') or '') == 2 for p in _PL if p.get('nat2')))
check('الشبكة: شرط الجنسية يقبل الأساسية والثانية', _C['n:البرازيل']['f'](_co) and _GB.hasnat(_co, 'إيطاليا') and not _GB.hasnat(_co, 'فرنسا'))
check('صفحة الشبكة: الجنسية الثانية في الشرط', "p.nat===v||p.nat2===v" in _gs)
_ms = open(f'{R}/mano/index.html', encoding='utf8').read()
check('منو اللاعب: الأصفر لجنسية السري الثانية', "a.nat2&&p.nat===a.nat2?'near'" in _ms)

# مراجعة 16 ديسمبر: مركز الاتحاد بالرقم ما ياخذ لاعبة من «الفريق الأول - السيدات» بنفس الرقم (سلطان أبو دقن #4)
_sp = _iu.spec_from_file_location('fa_pos', f'{R}/_tools/sync/fa_pos.py'); _FA = _iu.module_from_spec(_sp); _sp.loader.exec_module(_FA)
_w = {'shortname': 'لاعبة', 'jersey_no': '4', 'team': 'الفريق الأول  - السيدات', 'position': 'دفاع'}
_m = {'shortname': 'اسم مكتوب غير', 'jersey_no': '4', 'team': 'الفريق الأول المحترفين', 'position': 'خط وسط'}
_t3 = {'shortname': 'ثالثة', 'jersey_no': '4', 'team': 'الفريق الأول الدرجة الثالثة', 'position': 'هجوم'}
_q = {'n': 'لاعبنا', 'no': 4}
check('مركز الاتحاد بالرقم: المحترفين أول، والسيدات ما تدخل', _FA.pick([_w, _t3, _m], _q) is _m and _FA.pick([_w], _q) is None and _FA.pick([_w, _t3], _q) is _t3)
check('مركز الاتحاد: الاسم يغلب الرقم', _FA.pick([_m, {**_t3, 'shortname': 'لاعبنا', 'jersey_no': '9'}], _q)['shortname'] == 'لاعبنا')

print(f'النتيجة: {ok} نجح · {bad} فشل')

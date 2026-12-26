"""«دوري الجماهير» — آلية الترتيب الموحدة لكل تحديات المنصة (القوانين v2، _tools/rules/README.md).

التشغيل من جذر المستودع: python3 _tools/fans/build.py   (rate.yml وقت المباريات، fans-live.yml، fans-week.yml)

الآلية (نفسها لكل تحدي، الحالي والياي):
  المشجع: النقاط ← الأقل أخطاء ← الأكثر لعب ← الأسرع (ثواني) ← نفس المركز.
  النادي: نقاط أفضل 11 مشجع عنده (التشكيلة) ← الأقل أخطاء في التشكيلة ← الأسرع ← نفس المركز.
  اللوحات: «كل التحديات» + لوحة لكل تحدي، كل أسبوع (الثلاثاء–الإثنين، يتثبت الثلاثاء 00:40) وفي الموسم.
  الموسم: المشجع = مجموع نقاطه · النادي = مجموع نقاط تشكيلته في كل أسبوع (مثل جدول الدوري).
  عدد المسجلين في النادي ما يدخل في أي حسبة.

إضافة تحدي يديد: دالة تجمع لكل مشجع {pts, mis, plays, sec, c, ct} وتنضاف لـ CHALLENGES — اللوحات والصفحة تطلع بروحها.
البيانات: fans/data.json (اللوحات) · fans/acc.json (تراكم الأسابيع النهائية) · fans/ranks.json (مركز كل مشجع uid12).
نتايج المشجعين (p) والأسماء (f) تنقرا بمفتاح FIREBASE_SA بس. fans/hide.json يخفي أي اسم.
"""
import json, os, sys, time, urllib.request, urllib.parse
from collections import defaultdict
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DB = os.environ.get('FBDB', 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app')
NS = os.environ.get('FBNS', '')
UAE = timezone(timedelta(hours=4))
START = 1794859200000          # يوم 1 = الثلاثاء 17 نوفمبر 2026 00:00 الإمارات
DAYMS, WEEK = 86400000, 7
CLUBS = ['ain', 'wahda', 'jazira', 'shababahli', 'sharjah', 'wasl', 'nasr', 'baniyas', 'ajman', 'kalba', 'khorfakkan', 'dhafra', 'hatta', 'united']
NAME = {'ain': 'العين', 'wahda': 'الوحدة', 'jazira': 'الجزيرة', 'shababahli': 'شباب الأهلي', 'sharjah': 'الشارقة', 'wasl': 'الوصل', 'nasr': 'النصر',
        'baniyas': 'بني ياس', 'ajman': 'عجمان', 'kalba': 'كلباء', 'khorfakkan': 'خورفكان', 'dhafra': 'الظفرة', 'hatta': 'حتا', 'united': 'يونايتد'}
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def hdrs():
    if os.environ.get('TOKEN'):
        return {'Authorization': 'Bearer ' + os.environ['TOKEN']}
    sa = os.environ.get('FIREBASE_SA', '').strip()
    if not sa:
        return None
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    cr = service_account.Credentials.from_service_account_info(json.loads(sa), scopes=[
        'https://www.googleapis.com/auth/firebase.database', 'https://www.googleapis.com/auth/userinfo.email'])
    cr.refresh(Request())
    return {'Authorization': 'Bearer ' + cr.token}


def fb(path, q=None, h=None):
    qs = dict(q or {})
    if NS:
        qs['ns'] = NS
    u = f'{DB}/{path}.json' + ('?' + urllib.parse.urlencode(qs) if qs else '')
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=h or {}), timeout=40) as r:
                return json.loads(r.read().decode('utf8'))
        except Exception as e:
            if k == 2:
                # ما نكمل ببيانات ناقصة: لو انحسب الأسبوع على أصفار وانقفل، يظل غلط للأبد
                raise RuntimeError(f'Firebase {path}: {e}')
            time.sleep(3)


def day_of(ms):
    return (ms - START) // DAYMS + 1


def week_of_day(d):
    return (d - 1) // WEEK + 1


def dlabel(ms):
    t = datetime.fromtimestamp(ms / 1000, UAE)
    return f'{t.day} {MONTHS[t.month - 1]}'


def avg2(t, n):
    """المعدل لخانتين بتقريب نص لفوق، بحساب أعداد صحيحة (نفس الصفحات: Math.floor((200t+n)/(2n))/100)"""
    return (200 * t + n) // (2 * n) / 100 if n else 0


def final_at(w):
    """الأسبوع w يصير نهائي بعد نهايته بـ40 دقيقة (مهلة الـ15 دقيقة للنتايج + مباريات الإثنين المتأخرة)"""
    return START + w * WEEK * DAYMS + 40 * 60000



TOP = 11      # أول 11 مركز تطلع أسماءهم (مثل نخبة الجمهور 11، قرار إبراهيم 16 ديسمبر)
XI = 11       # تشكيلة النادي
CHALLENGES = [{'id': 'mano', 'name': 'منو اللاعب؟', 'icon': '🕵️'},
              {'id': 'pred', 'name': 'دوري التوقعات', 'icon': '🔮'}]
# «شبكة الدوري» تدخل الدوري من يوم انطلاقها (grid/config.json → start = رقم يوم المنصة، 0 = ما انطلقت)
try:
    GRID_START = int(json.load(open(os.path.join(ROOT, 'grid', 'config.json'), encoding='utf8')).get('start') or 0)
except Exception:
    GRID_START = 0
GRID_START = int(os.environ.get('GRID_START') or GRID_START)
if GRID_START:
    CHALLENGES.append({'id': 'grid', 'name': 'شبكة الدوري', 'icon': '🔢'})
# «باص الفريق»: من يوم انطلاقه (bus/config.json → start). «تحدي الجولة»: سباق واحد في يوم مباراة نادي المشجع، والنقاط من النجوم
try:
    BUS_START = int(json.load(open(os.path.join(ROOT, 'bus', 'config.json'), encoding='utf8')).get('start') or 0)
except Exception:
    BUS_START = 0
BUS_START = int(os.environ.get('BUS_START') or BUS_START)
if BUS_START:
    CHALLENGES.append({'id': 'bus', 'name': 'باص الفريق', 'icon': '🚌'})
BUS_PTS = {0: 0, 1: 3, 2: 6, 3: 9}   # ★ 3 · ★★ 6 · ★★★ 9 (v3.2، قاعدة الوزن)
# «توقّع تشكيلة ناديك» (صفحة تشكيلتي): من يوم انطلاقه (tashkila/config.json → start). كل لاعب صح من التشكيلة الأساسية = نقطة
try:
    TP_START = int(json.load(open(os.path.join(ROOT, 'tashkila', 'config.json'), encoding='utf8')).get('start') or 0)
except Exception:
    TP_START = 0
TP_START = int(os.environ.get('TP_START') or TP_START)
if TP_START:
    CHALLENGES.append({'id': 'tp', 'name': 'توقّع تشكيلة ناديك', 'icon': '🧩'})
# «خماسي الفانتازي» و«منو بيسجل؟» (قرار إبراهيم 20 نوفمبر): khamsa/config.json → start (يوم دخول الخماسي الدوري) و launch (يشتغلون في الجولات اللي تنفتح منه)
try:
    _K5 = json.load(open(os.path.join(ROOT, 'khamsa', 'config.json'), encoding='utf8'))
except Exception:
    _K5 = {}
K5_START = int(os.environ.get('K5_START') or _K5.get('start') or 0)
LAUNCH5 = int(os.environ.get('LAUNCH5') or _K5.get('launch') or 0) if (os.environ.get('LAUNCH5') or _K5.get('launch')) else 10 ** 15
try:
    OPENS = {int(k): int(v) for k, v in json.load(open(os.path.join(ROOT, 'predict', 'open.json'), encoding='utf8')).items()}
    MOPEN = json.load(open(os.path.join(ROOT, 'predict', 'mopen.json'), encoding='utf8')) if os.path.exists(os.path.join(ROOT, 'predict', 'mopen.json')) else {}
except Exception:
    OPENS, MOPEN = {}, {}
try:   # رقم جولة كل مباراة (عشان الجولة المؤجلة تنحسب بمبارياتها المؤجلة بس، حتى قبل ما تنلعب)
    PWK = {str(m['id']): str(m['wk']) for m in json.load(open(os.path.join(ROOT, 'predict', 'data.json'), encoding='utf8'))['matches']}
except Exception:
    PWK = {}


def k5_postponed(wk):
    """مباريات الجولة المؤجلة اللي تدخل الخماسي (predict/mopen.json). فاضية = كل مباريات الجولة.
    قرار إبراهيم 23 نوفمبر: الوصل والظفرة ما تدخل خماسي الجولة 7."""
    return {k for k in MOPEN if PWK.get(str(k)) == str(wk)}
if K5_START and int(os.environ.get('NOW') or time.time() * 1000) >= max(LAUNCH5 if LAUNCH5 < 10 ** 15 else 0, START + (K5_START - 1) * DAYMS):   # اللوحة تطلع من الإطلاق (الإثنين 8 المسا)
    CHALLENGES.append({'id': 'k5', 'name': 'خماسي الفانتازي', 'icon': '🖐️'})
# «قيّم اللاعبين» (قرار إبراهيم 3 ديسمبر، v3.7): نقطتين لكل مباراة ناديه يقيّم فيها 11 لاعب أو أكثر، في أسبوع المباراة. rate/config.json → start = رقم يوم المنصة
try:
    RATE_START = int(json.load(open(os.path.join(ROOT, 'rate', 'config.json'), encoding='utf8')).get('start') or 0)
except Exception:
    RATE_START = 0
RATE_START = int(os.environ.get('RATE_START') or RATE_START)
RATE_PTS, RATE_MIN = 2, 11
if RATE_START:
    CHALLENGES.append({'id': 'rate', 'name': 'قيّم اللاعبين', 'icon': '⭐'})
K5_POS = ['GK', 'DEF', 'MID', 'FWD', None]     # الخانات: حارس · مدافع · وسط · مهاجم · حر (أي مركز غير الحارس)
GRID_THR, GRID_RARE = 30, 10   # النسب بعد 30 حل للخانة · النادر أقل من 10% (v3.2)
BOARDS = ['all'] + [c['id'] for c in CHALLENGES]
FAIL_MIS = 6  # منو اللاعب: ما عرفه = 6 أخطاء
APPROVE = int(os.environ.get('APPROVE') or 3)   # «المشجع المعتمد»: يدخل تشكيلة ناديه بعد ما يلعب في 3 أيام مختلفة (v3.1، قرار إبراهيم 17 نوفمبر)


def need(as_of):
    """كم يوم لعب يحتاج المشجع عشان يعتمد لين اليوم as_of. أول يومين من الموسم أقل (ما في أحد يقدر يكمل 3)."""
    return max(1, min(APPROVE, as_of))


def approved(act, as_of):
    """act = {uid12: set(أيام اللعب)} ⇒ المعتمدين لين as_of."""
    k = need(as_of)
    return {u for u, ds in act.items() if sum(1 for d in ds if d <= as_of) >= k}


def stat():
    return {'pts': 0, 'mis': 0, 'plays': 0, 'sec': 0, 'c': '', 'ct': 0, 'nm': ''}


def add_stat(a, b):
    for k in ('pts', 'mis', 'plays', 'sec'):
        a[k] += b.get(k, 0)
    if b.get('ct', 0) >= a.get('ct', 0) and b.get('c'):
        a['c'], a['ct'] = b['c'], b['ct']
    a['nm'] = b.get('nm') or a.get('nm', '')


def ukey(x):
    """ترتيب المشجعين: النقاط ← الأقل أخطاء ← الأكثر لعب ← الأسرع."""
    return (-x['pts'], x['mis'], -x['plays'], x['sec'])


def ckey(x):
    """ترتيب الأندية: نقاط التشكيلة ← الأقل أخطاء ← الأسرع."""
    return (-x['pts'], x['mis'], x['sec'])


def rank(rows, key):
    """رتّب، والمتساويين بالكامل ياخذون نفس المركز. يرجع [(مركز، صف)]."""
    rows = sorted(rows, key=lambda r: (key(r), r.get('nm', ''), r.get('c', ''), r.get('u', '')))
    out, rk = [], 0
    for i, r in enumerate(rows):
        if i == 0 or key(r) != key(rows[i - 1]):
            rk = i + 1
        out.append((rk, r))
    return out


# ── جامعين النقاط لكل تحدي: {uid12: stat} ──
def collect_mano(p_all, d0, d1, act=None):
    users = defaultdict(stat)
    for d, v in (p_all or {}).items():
        if not v or not (d0 <= int(d) <= d1):
            continue
        for m in ('easy', 'pro'):
            for u, x in (v.get(m) or {}).items():
                x = x or {}
                g = x.get('g') or 0
                s = users[u[:12]]
                if act is not None:
                    act.setdefault(u[:12], set()).add(int(d))
                s['plays'] += 1
                s['pts'] += 7 - g if g else 0
                s['mis'] += g - 1 if g else FAIL_MIS
                s['sec'] += min(int(x.get('sec') or 0), 3600)        # حد ساعة للتحدي الواحد
                t = x.get('t') or START + (int(d) - 1) * DAYMS
                if t >= s['ct']:
                    s['c'], s['ct'] = x.get('c') or s['c'], t
    return users


def collect_pred(rds, pred_t, last_t, act=None):
    users = defaultdict(stat)
    for r in rds:
        for row in pred_t.get('rounds', {}).get(r, []):
            u, nm, c, pt = row[:4]
            s = users[u]
            if act is not None and last_t.get(int(r)):
                act.setdefault(u, set()).add(day_of(last_t[int(r)]))     # جولة توقعات انحسبت = يوم لعب (يوم آخر مباراة فيها)
            s['pts'] += pt
            s['plays'] += row[5] if len(row) > 5 else 0
            s['mis'] += row[7] if len(row) > 7 else 0
            s['nm'] = s['nm'] or nm
            t = last_t.get(int(r), 0)
            if t >= s['ct'] and c in NAME:
                s['c'], s['ct'] = c, t
    return users


def pred_pts(ph, pa, sh, sa):
    """نفس نقاط دوري التوقعات (_tools/predict/build.py points): بالضبط 10 · الفائز والفارق 6 · الفائز بس 4."""
    if ph == sh and pa == sa:
        return 10
    sg = lambda x: (x > 0) - (x < 0)
    if sg(ph - pa) != sg(sh - sa):
        return 0
    return 6 if ph - pa == sh - sa else 4


def collect_pred_split(r, mids, pred_t, users, act=None):
    """الجولة المؤجلة (قرار إبراهيم 29 نوفمبر): كل مباراة تنحسب في أسبوعها، مب أسبوع أغلب المباريات.
    mids = مباريات الجولة اللي في هالأسبوع وخلصت {المعرّف: (h, a, t)}. التوقعات من predict/picks/<الجولة>.json
    (تنكتب بعد الصافرة، '*' = المضاعفة)، والاسم والنادي من جدول الجولة."""
    try:
        picks = json.load(open(os.path.join(ROOT, 'predict', 'picks', f'{r}.json'), encoding='utf8'))
    except Exception:
        return users
    meta = {row[0]: row for row in pred_t.get('rounds', {}).get(str(r), [])}
    for u, P in (picks or {}).items():
        for mid, (sh, sa, t) in mids.items():
            v = (P or {}).get(str(mid))
            if not v:
                continue
            try:
                ph, pa = map(int, v.rstrip('*').split('-'))
            except Exception:
                continue
            pt = pred_pts(ph, pa, sh, sa) * (2 if v.endswith('*') else 1)
            s = users[u]
            s['pts'] += pt; s['plays'] += 1; s['mis'] += 0 if pt else 1
            row = meta.get(u)
            if row:
                s['nm'] = s['nm'] or row[1]
                if t >= s['ct'] and row[2] in NAME:
                    s['c'], s['ct'] = row[2], t
            if act is not None:
                act.setdefault(u, set()).add(day_of(t))
    return users


def grid_points(attempts, q, gc, gn):
    """محاولات مشجع واحد في يوم (مرتبة 1..9) ⇒ (نقاط، أخطاء، [خانات صح]).
    الصح: اللاعب في أجوبة الخانة، والخانة فاضية، واللاعب ما انستخدم. النادر: الخانة حلها 30+ واختاره أقل من 10%."""
    pts = mis = 0; filled, used, good = set(), set(), []
    for x in attempts[:9]:
        k, p = (x or {}).get('k'), (x or {}).get('p')
        if k in (q.get('a') or {}) and p in q['a'][k] and k not in filled and p not in used:
            filled.add(k); used.add(p); good.append(k)
            ck = (gc or {}).get(k) or {}
            n = sum(ck.get(x) or 0 for x in q['a'][k])   # «اللي حلوا الخانة» = الاختيارات الصح بس (gn يعد الغلط بعد)
            c = ck.get(p) or 0
            pts += 2 if n >= GRID_THR and 100 * c / n < GRID_RARE else 1
        else:
            mis += 1
    return pts, mis, good


try:   # «النادر يتثبت 12 بالليل»: لو تصحيح عدادات بعدين نقّص نقاط مشجع في أسبوع مقفول، تظل نقاطه الأولى (8 ديسمبر)
    GRID_FLOOR = json.load(open(os.path.join(ROOT, '_tools', 'fans', 'grid_floor.json'), encoding='utf8'))
except Exception:
    GRID_FLOOR = {}


try:   # تعويض بقرار إبراهيم: نقاط زيادة في يوم معيّن لمشجع لعب الشبكة ذاك اليوم (27 ديسمبر)
    GRID_BONUS = {k: v for k, v in json.load(open(os.path.join(ROOT, '_tools', 'fans', 'grid_bonus.json'), encoding='utf8')).items() if k != '_'}
except Exception:
    GRID_BONUS = {}


def collect_grid(g_all, d0, d1, act=None):
    """g_all = {يوم: {'q': الشبكة، 'p': {uid: سجل}, 'c': gc، 'n': gn}}."""
    users = defaultdict(stat)
    users = _collect_grid(users, g_all, d0, d1, act)
    wk = str((d0 - 1) // 7 + 1)
    for u, f in GRID_FLOOR.items():
        if u in users and wk in f and d1 - d0 == 6 and users[u]['pts'] < f[wk]:
            users[u]['pts'] = f[wk]
    return users


def _collect_grid(users, g_all, d0, d1, act=None):
    for d, v in (g_all or {}).items():
        d = int(d)
        if not v or not (d0 <= d <= d1) or d < GRID_START or not v.get('q'):
            continue
        for u, x in (v.get('p') or {}).items():
            a = (x or {}).get('a') or {}
            L = [y for y in a if y] if isinstance(a, list) else [a[k] for k in sorted(a, key=int) if a[k]]
            if not L:
                continue
            pts, mis, _ = grid_points(L, v['q'], v.get('c'), v.get('n'))
            s = users[u[:12]]
            if act is not None:
                act.setdefault(u[:12], set()).add(d)
            pts += (GRID_BONUS.get(u[:12]) or {}).get(str(d), 0)
            s['plays'] += 1; s['pts'] += pts; s['mis'] += mis
            s['sec'] += min(int(x.get('s') or 0), 3600)
            t = min(int((y or {}).get('t') or 0) for y in L) or START + (d - 1) * DAYMS
            if t >= s['ct'] and x.get('c'):
                s['c'], s['ct'] = x['c'], t
    return users


def collect_bus(bv_all, d0, d1, act=None):
    """bv_all = {يوم: {uid: نتيجة المُعيد}} ⇒ «تحدي الجولة»: سباق واحد في يوم مباراة نادي المشجع.
    الأخطاء = الاصطدامات · اللعب = 1 · الوقت = مدة السباق."""
    users = defaultdict(stat)
    for d, v in (bv_all or {}).items():
        d = int(d)
        if not v or not (d0 <= d <= d1) or d < BUS_START:
            continue
        for u, rs in v.items():
            rs = [rs] if isinstance(rs, dict) and 'ok' in rs else [x for x in (rs if isinstance(rs, list) else (rs or {}).values()) if isinstance(x, dict)]
            rs = [x for x in rs if x and x.get('ok')]
            if not rs:
                continue
            best = max(rs, key=lambda x: (x.get('rt') or 0, x.get('sc') or 0, -(x.get('sec') or 0)))
            s = users[u[:12]]
            if act is not None:
                act.setdefault(u[:12], set()).add(d)
            s['plays'] += 1; s['pts'] += BUS_PTS.get(best.get('rt') or 0, 0); s['mis'] += best.get('cr') or 0
            s['sec'] += min(int(best.get('sec') or 0), 3600)
            t = best.get('t') or START + (d - 1) * DAYMS
            if t >= s['ct'] and best.get('c'):
                s['c'], s['ct'] = best['c'], t
    return users


def scorer_pts(x, L, c):
    """«منو بيسجل؟» (توقع مستقل عن الـ11): بعد ما تخلص المباراة بس.
    سجّل (أساسي أو بديل، الجزاء ينحسب، العكسي لا) = 3 · كل هدف زيادة +1 · صاحب أول هدف في المباراة +2 · ما سجّل = 0."""
    s = (x or {}).get('s')
    if not s or not L.get('fin') or OPENS.get(int(L.get('wk') or 0), 0) < LAUNCH5:
        return 0
    g = int(((L.get('hg') if c == L['h'] else L.get('ag')) or {}).get(s) or 0)
    return 3 + (g - 1) + (2 if L.get('fg') == s else 0) if g > 0 else 0


K5_GOAL = {'GK': 6, 'DEF': 6, 'MID': 5, 'FWD': 4}
K5_CS = {'GK': 4, 'DEF': 4, 'MID': 1, 'FWD': 0}


def k5_points(d, pos):
    """نقاط لاعب في مباراة (v3.4، على طريقة فانتازي الدوري الإنجليزي). d من khamsa/stats.json:
    لعب +1 (60 دقيقة أو أكثر +2) · هدف: حارس/مدافع +6، وسط +5، مهاجم +4 · صناعة +3 (ومنها جزاء كسبه وتسجل)
    · شباك نظيفة (60 دقيقة وما دخل هدف وهو في الملعب): حارس/مدافع +4، وسط +1 · الحارس: كل 3 تصديات +1، صد جزاء +5
    · حارس/مدافع: كل هدفين دخلوا وهو في الملعب −1 · جزاء ضايع −2 · إنذار −1 · طرد −3 · عكسي −2 · نجم المباراة +3/+2/+1"""
    g = lambda k: int(d.get(k) or 0)
    m = g('m')
    p = 2 if m >= 60 else 1
    p += K5_GOAL.get(pos, 4) * g('g') + 3 * (g('a') + g('pw'))
    if m >= 60 and g('gc') == 0:
        p += K5_CS.get(pos, 0)
    if pos == 'GK':
        p += g('sv') // 3 + 5 * g('ps')
    if pos in ('GK', 'DEF'):
        p -= g('gc') // 2
    p -= 2 * g('pm') + g('y') + 3 * g('r') + 2 * g('og')
    return p + g('b')


def squad_index():
    """مفتاح اللاعب ← (ناديه، مركزه) من tashkila/squads.json (المراكز موحدة مع «منو اللاعب؟»)"""
    try:
        sq = json.load(open(os.path.join(ROOT, 'tashkila', 'squads.json'), encoding='utf8'))
    except Exception:
        return {}
    fix = {'shabab': 'shababahli'}
    return {(p[5] or f"{'' if p[0] is None else p[0]}|{p[1]}"): (fix.get(c['id'], c['id']), p[2]) for c in sq.get('clubs', []) for p in c.get('p', [])}


_PH = None


def pos_at(pid, t):
    """مركز اللاعب وقت المباراة (t بالملي ثانية) من سجل المراكز، أو None لو ما في سجل. نظام المراكز لكل المنصة (27 نوفمبر)."""
    global _PH
    if _PH is None:
        try:
            _PH = json.load(open(os.path.join(ROOT, '_tools', 'sync', 'pos_hist.json'), encoding='utf8'))
        except Exception:
            _PH = {}
    cur = None
    for ts, p in _PH.get(pid) or []:
        if ts <= t:
            cur = p
    return {'GK': 'GK', 'DF': 'DEF', 'MD': 'MID', 'FW': 'FWD'}.get(cur)


def pos_window(pid, t0, t1):
    """كل المراكز اللي كان فيها اللاعب من انفتاح الجولة (t0) لين بداية مباراته (t1). فاضية = ما في سجل."""
    pos_at(pid, 0)
    M = {'GK': 'GK', 'DF': 'DEF', 'MD': 'MID', 'FW': 'FWD'}
    out, cur = set(), None
    for ts, p in _PH.get(pid) or []:
        if ts <= t0:
            cur = p
        elif ts <= t1:
            out.add(M.get(p))
    if cur:
        out.add(M.get(cur))
    return out


def k5_entry(x, stats_by_club, sqi):
    """خماسي مشجع واحد في جولة ⇒ [(يوم المباراة، نقاط الخانة)] للخانات اللي خلصت مبارياتها.
    الخانة ما تنحسب (صفر) لو: المركز غلط، نادي اللاعب مب ناديه الحقيقي، اللاعب مكرر، أو ثالث لاعب من نفس النادي."""
    p = (x or {}).get('p') or {}
    if isinstance(p, list):
        p = {str(i): v for i, v in enumerate(p) if v}
    cap = (x or {}).get('cap')
    seen, per_club, out = set(), defaultdict(int), []
    for i in range(5):
        sl = p.get(str(i)) or {}
        k, c = sl.get('k'), sl.get('c')
        real = sqi.get(k)
        if not k or not real or real[0] != c or k in seen:
            continue
        seen.add(k); per_club[c] += 1
        if per_club[c] > 2:
            continue
        m = stats_by_club.get(c)
        if not m:
            continue                     # مباراته ما خلصت لين الحين
        # المركز: الخانة تنقبل لو اللاعب كان بمركزها في أي وقت من انفتاح الجولة لين بداية مباراته،
        # فلو تغيّر مركزه بعد ما اخترته (قبل المباراة أو بعدها) ما تنظلم. ونقاطه بمركز الخانة (الحر: مركزه وقت المباراة)
        t1 = int(m['t']) if m.get('t') else 0
        win = pos_window(k, OPENS.get(int(m.get('wk') or 0), 0), t1) if t1 else set()
        pos = (pos_at(k, t1) if t1 else None) or real[1]
        if K5_POS[i]:
            if K5_POS[i] not in (win or {pos}):
                continue
            pos = K5_POS[i]
        elif pos == 'GK' and (win or {pos}) == {'GK'}:
            continue
        st = m['p'].get(k)
        if not isinstance(st, dict):
            out.append((m['d'], 0, i)); continue   # ما لعب
        pts = k5_points(st, pos)
        out.append((m['d'], pts * (2 if cap == i else 1), i))
    return out


def collect_k5(k5_all, stats, d0, d1, act=None, sqi=None):
    """k5_all = {جولة: {uid: {c, p, cap, w}}} · stats = khamsa/stats.json.
    النقاط تنحسب في يوم مباراة كل لاعب (الجولة المؤجلة تتوزع على أسابيعها). اللعب = 1 في أسبوع أول مباراة خلصت للجولة."""
    sqi = sqi if sqi is not None else squad_index()
    users = defaultdict(stat)
    for wk, entries in (k5_all or {}).items():
        byc = {}
        det = k5_postponed(wk)   # جولة مؤجلة متفرقة: المباريات المنفصلة بس
        for mid, m in (stats or {}).items():
            if str(m.get('wk')) == str(wk) and (not det or mid in det):      # الصناعة تنضاف أول ما تنزل (عادة مع نهاية المباراة)
                d = (int(m['t']) - START) // DAYMS + 1
                for c in (m['h'], m['a']):
                    byc[c] = {**m, 'd': d}
        if not byc:
            continue
        first = min(v['d'] for v in byc.values())
        for u, x in (entries or {}).items():
            got = k5_entry(x, byc, sqi)
            s = users[u[:12]]
            pts = sum(p for d, p, i in got if d0 <= d <= d1)
            if d0 <= first <= d1:
                s['plays'] += 1
                if act is not None:
                    act.setdefault(u[:12], set()).add(first)
            s['pts'] += pts
            c = (x or {}).get('c')
            t = int((x or {}).get('w') or 0)
            if c and c != 'none' and t >= s['ct']:
                s['c'], s['ct'] = c, t
        for u in [u for u, s in users.items() if not s['plays'] and not s['pts']]:
            users.pop(u)
    return users


def collect_tp(tp_all, lineups, d0, d1, act=None):
    """tp_all = {مباراة: {uid: {c, x, w}}} · lineups = tashkila/lineups.json.
    النقاط = كم لاعب من الـ11 اللي توقعهم بدا أساسي مع ناديه · الأخطاء = الباقي · اللعب = 1 لكل مباراة."""
    users = defaultdict(stat)
    for mid, preds in (tp_all or {}).items():
        L = (lineups or {}).get(str(mid))
        if not L or not preds:
            continue
        d = (int(L['t']) - START) // DAYMS + 1
        if not (d0 <= d <= d1) or d < TP_START:
            continue
        for u, x in preds.items():
            c = (x or {}).get('c')
            if c not in (L['h'], L['a']):
                continue
            real = set(L['hs'] if c == L['h'] else L['as'])
            mine = list(dict.fromkeys(((x or {}).get('x') or '').split('~')))[:11]
            hits = sum(1 for k in mine if k in real)
            s = users[u[:12]]
            if act is not None:
                act.setdefault(u[:12], set()).add(d)
            s['plays'] += 1; s['pts'] += hits + scorer_pts(x, L, c); s['mis'] += 11 - hits
            t = int(x.get('w') or 0)
            if t >= s['ct']:
                s['c'], s['ct'] = c, t
    return users


def collect_rate(rv_all, clubs_of, d0, d1, act=None):
    """rv_all = {مفتاح المباراة: {'h','a','t', 'v': {uid: {t, r, st}}}} · clubs_of = {uid: نادي المشجع}.
    نقطتين لكل مباراة لناديه قيّم فيها 11 لاعب أو أكثر (v3.7). مباراة نادي ثاني أو أقل من 11 = ما تنحسب. اللعب = 1 لكل مباراة."""
    users = defaultdict(stat)
    for k, M in (rv_all or {}).items():
        d = (int(M['t']) - START) // DAYMS + 1
        if not (d0 <= d <= d1) or d < RATE_START:
            continue
        for u, x in (M.get('v') or {}).items():
            c = clubs_of.get(u)
            if c not in (M['h'], M['a']) or max(len((x or {}).get('r') or {}), int(((x or {}).get('z') or {}).get('n') or 0)) < RATE_MIN:   # z = كلها نفس الرقم (ما يدخل المعدل، والنقاط تنحسب)
                continue
            s = users[u[:12]]
            s['plays'] += 1; s['pts'] += RATE_PTS
            if act is not None:
                act.setdefault(u[:12], set()).add(d)
            if int(M['t']) >= s['ct']:
                s['c'], s['ct'] = c, int(M['t'])
    return users


def boards(per, names, hide, ok=None):
    """per = {challenge: {uid12: stat}} ⇒ اللوحات (أندية + أول 10 مشجعين) + مراكز الكل + تشكيلة كل نادي."""
    allu = defaultdict(stat)
    for ch in per.values():
        for u, s in ch.items():
            add_stat(allu[u], s)
    src = {'all': allu, **per}
    out, ranks = {}, {}
    for b in BOARDS:
        users = src.get(b, {})
        pool = [dict(s, u=u) for u, s in users.items() if s['plays'] > 0]
        full = rank(pool, ukey)
        for rk, x in full:
            if x['pts'] > 0:
                ranks.setdefault(x['u'], {})[b] = [rk, x['pts'], len(full), x['c'] if x['c'] in NAME else '']
        if b == 'all':
            # مركز المشجع بين جمهور ناديه (كل اللي لعبوا للنادي، معتمدين ولا لا): [.., مركزه في ناديه، كم لعبوا للنادي]
            byclub = defaultdict(list)
            for rk, x in full:
                if x['c'] in NAME:
                    byclub[x['c']].append(x)
            for c, L in byclub.items():
                for crk, x in rank(L, ukey):
                    if x['pts'] > 0 and x['u'] in ranks and 'all' in ranks[x['u']]:
                        ranks[x['u']]['all'] += [crk, len(L)]
        # الأندية: تشكيلة كل نادي = أفضل 11 مشجع «معتمد» لعبوا له (ok=None يعني الكل)
        byc, pend = defaultdict(list), defaultdict(int)
        for rk, x in full:
            if x['c'] in NAME:
                if ok is None or x['u'] in ok:
                    byc[x['c']].append(x)
                elif x['pts'] > 0:
                    pend[x['c']] += 1
        crow = []
        for c in CLUBS:
            xi = byc.get(c, [])[:XI]
            crow.append({'c': c, 'pts': sum(x['pts'] for x in xi), 'mis': sum(x['mis'] for x in xi), 'sec': sum(x['sec'] for x in xi),
                         'xi': len(xi), 'n': len(byc.get(c, []))})
        clubs = [[x['c'], rk, x['pts'], x['xi'], x['n'], x['mis'], x['sec']] for rk, x in rank(crow, ckey)]
        # التشكيلة نفسها (عشان المشجع يشوف من وين جا رقم ناديه): [الاسم أو ''، النقاط، معرف مختصر]
        def nm_of(x):
            if x['u'] in hide:
                return ''
            n = ((names.get(x['u']) or {}).get('n') or '') if names else x['nm']
            n = n.strip()[:16]
            return n if len(n) >= 2 else ''      # حرف واحد مب اسم: يطلع «مشجع»
        def xi_list(L):
            # أفضل 11 + أي مشجع متعادل تماماً مع رقم 11 (يطلع «متعادل»، والنادي ياخذ نفس النقاط أياً منهم انحسب)
            k = min(XI, len(L))
            while 0 < k < len(L) and ukey(L[k]) == ukey(L[XI - 1]):
                k += 1
            out, pos = [], 0
            for i, x in enumerate(L[:min(k, XI)]):
                if i == 0 or ukey(x) != ukey(L[i - 1]):
                    pos = i + 1
                tie = (i > 0 and ukey(x) == ukey(L[i - 1])) or (i + 1 < k and ukey(x) == ukey(L[i + 1]))
                out.append([nm_of(x), x['pts'], x['u'], pos, 1 if tie else 0])
            return out, [x['u'] for x in L[XI:k]]
        xi_out, xi_tie = {}, {}
        for c in CLUBS:
            if byc.get(c):
                xi_out[c], extra = xi_list(byc[c])
                if extra:
                    xi_tie[c] = extra      # متعادلين بالكامل مع رقم 11 وبرا القائمة: يطلع عددهم، والمشجع منهم يشوف إنه متعادل
        # أعلى المشجعين: الكل بالترتيب بدون فراغات (قرار 19 نوفمبر). اللي ما كتب اسمه يطلع «مشجع»، واللي ما اختار نادي بدون شعار
        named = []
        for rk, x in full:
            if x['pts'] <= 0:
                continue
            named.append([nm_of(x), x['c'] if x['c'] in NAME else '', x['pts'], rk, x['u']])
        top = [r for r in named if r[3] <= named[min(TOP, len(named)) - 1][3]] if named else []
        out[b] = {'clubs': clubs, 'fans': top[:TOP], 'more': max(0, len(top) - TOP), 'xi': xi_out, 'xt': xi_tie, 'pend': dict(pend)}
    return out, ranks


def tp_summary(pred_d, lineups, tp_all, now, H, read=None):
    """ملخص «توقّع تشكيلة ناديك» للوحة الإحصائيات (fans/tp.json، أرقام مجمعة بس، بدون توقعات أي أحد):
    لكل مباراة مفتوحة أو لعبت من بداية التحدي: كم توقع وكم من جمهور كل فريق، وبعد التشكيلة الرسمية: متوسط الصح وتوزيعه."""
    read = read or (lambda mid: fb(f'tp/{mid}', None, H))
    try:
        op = json.load(open(os.path.join(ROOT, 'predict/open.json'), encoding='utf8'))
    except Exception:
        op = {}
    out = {}
    for m in pred_d.get('matches', []):
        mid, t = str(m['id']), int(m['t'])
        if t < START + (TP_START - 1) * DAYMS or int(op.get(str(m['wk'])) or 0) > now or t > now + 8 * DAYMS:
            continue
        v = tp_all.get(mid)
        if v is None:
            v = read(mid) or {}
        row = {'t': t, 'wk': m['wk'], 'h': m['h'], 'a': m['a'], 'n': 0, m['h']: 0, m['a']: 0}
        L = (lineups or {}).get(mid)
        dist = [0] * 12
        locked = now >= t - 2 * 3600000   # بعد القفل (قبل المباراة بساعتين) محد يقدر يغيّر، فنطلّع «تشكيلة الجمهور» (كم واحد اختار كل لاعب)
        pick = {m['h']: defaultdict(int), m['a']: defaultdict(int)}
        for x in v.values():
            c = (x or {}).get('c')
            if c not in (m['h'], m['a']):
                continue
            row['n'] += 1; row[c] += 1
            if locked:
                for k in dict.fromkeys(((x or {}).get('x') or '').split('~')):
                    if k:
                        pick[c][k] += 1
            if L and t <= now:
                real = set(L['hs'] if c == L['h'] else L['as'])
                dist[sum(1 for k in dict.fromkeys(((x or {}).get('x') or '').split('~')) if k in real)] += 1
        if L and t <= now and row['n']:
            row['d'] = dist
        if locked:
            for c in (m['h'], m['a']):
                if row[c]:
                    row['x_' + c] = dict(sorted(pick[c].items(), key=lambda kv: -kv[1])[:24])
        out[mid] = row
    return out


# المنطقة الزمنية للتلفون → الدولة (للأرقام المجمعة بس في لوحة الإحصائيات)
TZC = {'Asia/Dubai': 'AE', 'Asia/Muscat': 'OM', 'Asia/Riyadh': 'SA', 'Asia/Qatar': 'QA', 'Asia/Bahrain': 'BH', 'Asia/Kuwait': 'KW',
       'Africa/Cairo': 'EG', 'Asia/Amman': 'JO', 'Asia/Baghdad': 'IQ', 'Asia/Beirut': 'LB', 'Asia/Damascus': 'SY', 'Asia/Aden': 'YE',
       'Africa/Casablanca': 'MA', 'Africa/Algiers': 'DZ', 'Africa/Tunis': 'TN', 'Africa/Khartoum': 'SD', 'Asia/Karachi': 'PK',
       'Asia/Kolkata': 'IN', 'Asia/Calcutta': 'IN', 'Europe/London': 'GB', 'Europe/Istanbul': 'TR', 'Asia/Tehran': 'IR'}


def play_summary(g_all, k5_all, k5_stats, sqi, now):
    """أرقام مجمعة للوحة الإحصائيات (fans/play.json) بدون أي معرّف أو اختيار مشجع:
    الشبكة: لكل يوم كم لعب، كم خلّص 9 محاولات، ومتوسط الصح.
    الخماسي: لكل جولة كم مشجع اختار، وكم حط قائد، ومتوسط ونقاط أعلى واحد بعد المباريات،
    وأكثر اللاعبين اختياراً **بس اللي بدت مباراتهم** (عشان محد ينسخ قبل القفل)."""
    out = {'t': now, 'grid': {}, 'k5': {}}
    for d, v in sorted((g_all or {}).items(), key=lambda x: int(x[0]))[-14:]:
        if not v or not v.get('q'):
            continue
        n = fin = good = 0
        for u, x in (v.get('p') or {}).items():
            a = (x or {}).get('a') or {}
            L = [y for y in a if y] if isinstance(a, list) else [a[k] for k in sorted(a, key=int) if a[k]]
            if not L:
                continue
            n += 1; fin += len(L) >= 9
            good += len(grid_points(L, v['q'], v.get('c'), v.get('n'))[2])
        out['grid'][str(d)] = {'n': n, 'fin': fin, 'avg': round(good / n, 1) if n else 0}
    def counts(mid, m, wk=None):   # نفس قاعدة الحساب: الجولة المؤجلة تنحسب بمبارياتها المؤجلة بس (MOPEN)
        w = str(m.get('wk'))
        det = k5_postponed(w)
        return (not det or mid in det) and (wk is None or w == str(wk))
    started = {}
    for mid, m in (k5_stats or {}).items():
        if int(m.get('t') or 0) <= now and counts(mid, m):
            for c in (m.get('h'), m.get('a')):
                started[(str(m.get('wk')), c)] = True
    for wk, entries in (k5_all or {}).items():
        n = cap = 0; cnt = defaultdict(int); pts = []
        byc = {}
        for mid, m in (k5_stats or {}).items():
            if counts(mid, m, wk) and int(m.get('t') or 0) <= now:
                for c in (m['h'], m['a']):
                    byc[c] = {**m, 'd': 0}
        for u, x in (entries or {}).items():
            P = (x or {}).get('p') or {}
            if not P:
                continue
            n += 1; cap += bool((x or {}).get('cap') is not None)
            for slot in (P.values() if isinstance(P, dict) else P):
                if slot and started.get((str(wk), slot.get('c'))):
                    cnt[slot.get('k')] += 1
            if byc:
                pts.append(sum(p for d, p, i in k5_entry(x, byc, sqi)))
        top = sorted(cnt.items(), key=lambda kv: -kv[1])[:5]
        out['k5'][str(wk)] = {'n': n, 'cap': cap, 'top': top,
                              'avg': round(sum(pts) / len(pts), 1) if pts else None, 'best': max(pts) if pts else None}
    return out


def geo_summary(f_all, g_all, now):
    """fans/geo.json: كم صاحب بطاقة داخل الإمارات وكم برا (من المنطقة الزمنية للتلفون). أرقام مجمعة بس، بدون أسماء."""
    tot = {'ae': 0, 'out': 0, 'unk': 0}
    named = {'ae': 0, 'out': 0, 'unk': 0}
    clubs, ctry = {}, defaultdict(int)
    for u, v in (f_all or {}).items():
        if not isinstance(v, dict) or not v.get('c'):
            continue
        z = (g_all or {}).get(u)
        cc = TZC.get(z) if isinstance(z, str) else None
        if isinstance(z, str) and not cc:
            cc = 'Z:' + z.split('/')[0]
        k = 'unk' if not cc else 'ae' if cc == 'AE' else 'out'
        tot[k] += 1
        if (v.get('n') or '').strip():
            named[k] += 1
        if v['c'] != 'none':
            clubs.setdefault(v['c'], {'ae': 0, 'out': 0, 'unk': 0})[k] += 1
        if k == 'out':
            ctry[cc] += 1
    return {'t': now, 'all': tot, 'named': named, 'clubs': clubs, 'out': dict(sorted(ctry.items(), key=lambda kv: -kv[1]))}


def main():
    now = int(os.environ.get('NOW') or time.time() * 1000)
    today = max(1, day_of(now))
    cur = week_of_day(today) if now >= START else 0
    H = hdrs()
    pred_t = json.load(open(os.path.join(ROOT, 'predict/table.json'), encoding='utf8'))
    pred_d = json.load(open(os.path.join(ROOT, 'predict/data.json'), encoding='utf8'))
    hide = set()
    try:
        hide = set(json.load(open(os.path.join(ROOT, 'fans/hide.json'), encoding='utf8')))
    except Exception:
        pass
    # جولات التوقعات → الأسبوع اللي فيه أكثر مبارياتها (لو تساوى أسبوعين: المتأخر)
    last_t = defaultdict(int)
    per_week = defaultdict(lambda: defaultdict(int))
    for m in pred_d.get('matches', pred_d if isinstance(pred_d, list) else []):
        if m.get('t', 0) >= START:
            last_t[m['wk']] = max(last_t[m['wk']], m['t'])
            per_week[m['wk']][week_of_day(day_of(m['t']))] += 1
    round_week = {str(r): max(ws.items(), key=lambda kv: (kv[1], kv[0]))[0] for r, ws in per_week.items()}
    # الجولة المؤجلة (فيها مباريات في predict/mopen.json): كل مباراة في أسبوعها (قرار 29 نوفمبر)
    SPLIT = {str(r) for r in per_week if k5_postponed(r)}
    split_m = defaultdict(dict)   # (الجولة، الأسبوع) ⇒ {مباراة: (h, a, t)} للي خلصت
    for m in pred_d.get('matches', pred_d if isinstance(pred_d, list) else []):
        if str(m.get('wk')) in SPLIT and m.get('t', 0) >= START and m.get('st') == 6 and 'sh' in m:
            split_m[(str(m['wk']), week_of_day(day_of(m['t'])))][m['id']] = (m['sh'], m['sa'], m['t'])
    round_week = {r: w for r, w in round_week.items() if r not in SPLIT}

    path, acc_path = os.path.join(ROOT, 'fans/data.json'), os.path.join(ROOT, 'fans/acc.json')
    empty_acc = lambda: {'v': 3, 'weeks': [], 'rds': [], 'users': {}, 'clubs': {}, 'act': {}}
    prev_out, acc = {}, empty_acc()
    try:
        prev_out = json.load(open(path, encoding='utf8'))
    except Exception:
        pass
    try:
        acc = json.load(open(acc_path, encoding='utf8')) if not os.environ.get('FULL') else acc
    except Exception:
        pass
    if prev_out.get('v') != 3 or acc.get('v') != 3:      # أول تشغيل بالآلية الموحدة: نبدا من الصفر
        prev_out, acc = {}, empty_acc()
    kept = [w for w in prev_out.get('weeks', []) if w['w'] in acc['weeks']]
    first = max(acc['weeks'] or [0]) + 1
    counted = set(acc.get('rds', []))
    q = {'orderBy': '"$key"', 'startAt': '"' + str((first - 1) * WEEK + 1) + '"', 'endAt': '"' + str(max(first, cur) * WEEK) + '"'}
    p_all = (fb('p', q, H) or {}) if H and cur else {}
    if isinstance(p_all, list):
        p_all = {str(i): v for i, v in enumerate(p_all) if v}
    g_all = {}
    if GRID_START and H and cur:
        for d in range(max(GRID_START, (first - 1) * WEEK + 1), min(today, max(first, cur) * WEEK) + 1):
            q = fb(f'gq/{d}', None, H)
            if q:
                g_all[str(d)] = {'q': q, 'p': fb(f'gp/{d}', None, H) or {}, 'c': fb(f'gc/{d}', None, H) or {}, 'n': fb(f'gn/{d}', None, H) or {}}
    bv_all = {}
    if BUS_START and H and cur:
        for d in range(max(BUS_START, (first - 1) * WEEK + 1), min(today, max(first, cur) * WEEK) + 1):
            v = fb(f'bv/{d}', None, H)
            if v:
                bv_all[str(d)] = v
    tp_all, lineups = {}, {}
    if TP_START and H and cur:
        lp = os.path.join(ROOT, 'tashkila', 'lineups.json')
        lineups = json.load(open(lp, encoding='utf8')) if os.path.exists(lp) else {}
        lo, hi = START + (max(TP_START, (first - 1) * WEEK + 1) - 1) * DAYMS, START + min(today, max(first, cur) * WEEK) * DAYMS
        for mid, L in lineups.items():
            if lo <= int(L['t']) < hi:
                v = fb(f'tp/{mid}', None, H)
                if v:
                    tp_all[mid] = v
    tp_sum = tp_summary(pred_d, lineups, tp_all, now, H) if TP_START and H else None
    k5_all, k5_stats = {}, {}
    if any(c['id'] == 'k5' for c in CHALLENGES) and H and cur:
        sp = os.path.join(ROOT, 'khamsa', 'stats.json')
        k5_stats = json.load(open(sp, encoding='utf8')) if os.path.exists(sp) else {}
        for w, t in OPENS.items():
            if t >= LAUNCH5 and t <= now:
                v = fb(f'k5/{w}', None, H)
                if v:
                    k5_all[str(w)] = v
    names = (fb('f', None, H) or {}) if H else {}
    rv_all, clubs_of = {}, {}
    if RATE_START and H and cur:
        clubs_of = {u: v.get('c') for u, v in names.items() if isinstance(v, dict) and v.get('c') and v.get('c') != 'none'}
        rd = json.load(open(os.path.join(ROOT, 'rate', 'data.json'), encoding='utf8')) if os.path.exists(os.path.join(ROOT, 'rate', 'data.json')) else {}
        lo = START + (max(RATE_START, (first - 1) * WEEK + 1) - 1) * DAYMS
        for m in rd.get('matches') or []:
            if m.get('st') == 6 and lo <= int(m['t']) <= now:
                k = f"{m['id']}_{m['t']}"
                v = fb(f'rv/{k}', None, H)
                if v:
                    rv_all[k] = {'h': m['h']['c'], 'a': m['a']['c'], 't': m['t'], 'v': v}
    geo = geo_summary(names, fb('g', None, H) or {}, now) if H else None
    names = {u[:12]: v for u, v in names.items() if isinstance(v, dict)}

    # أيام اللعب لكل مشجع (للاعتماد): المحفوظة من الأسابيع النهائية + اللي نقراها الحين
    act = {u: set(ds) for u, ds in acc.get('act', {}).items()}
    weeks = list(kept)
    live = {ch['id']: defaultdict(stat) for ch in CHALLENGES}           # الأسابيع اللي ما صارت نهائية (للموسم)
    live_clubs = {b: {} for b in BOARDS}
    week_ranks = {}
    for w in range(first, cur + 1):
        d0, d1 = (w - 1) * WEEK + 1, w * WEEK
        rds = sorted(r for r, wk in round_week.items() if wk == w and r not in counted)
        per = {'mano': collect_mano(p_all, d0, d1, act), 'pred': collect_pred(rds, pred_t, last_t, act)}
        for r in sorted(SPLIT):
            if split_m.get((r, w)):
                collect_pred_split(r, split_m[(r, w)], pred_t, per['pred'], act)
                rds.append(f'{r}@{w}')
        if GRID_START:
            per['grid'] = collect_grid(g_all, d0, d1, act)
        if BUS_START:
            per['bus'] = collect_bus(bv_all, d0, d1, act)
        if TP_START:
            per['tp'] = collect_tp(tp_all, lineups, d0, d1, act)
        if any(c['id'] == 'k5' for c in CHALLENGES):
            per['k5'] = collect_k5(k5_all, k5_stats, d0, d1, act)
        if RATE_START:
            per['rate'] = collect_rate(rv_all, clubs_of, d0, d1, act)
        final = now >= final_at(w) and w < cur
        as_of = d1 if final else min(today, d1)
        ok_set = approved(act, as_of)
        bd, ranks = boards(per, names, hide, ok_set)
        # ترتيب الأندية لكل جولة بروحها (لصفحة التوقعات «هالجولة»): نفس القانون (أفضل 11 مشجع معتمد) على نقاط الجولة بس
        prd = {}
        for rk in rds:
            if '@' in str(rk):
                r0 = str(rk).split('@')[0]
                one = collect_pred_split(r0, split_m[(r0, w)], pred_t, defaultdict(stat))
            else:
                one = collect_pred([rk], pred_t, last_t)
            prd[str(rk)] = boards({'pred': one}, names, hide, ok_set)[0]['pred']['clubs']
        for u, ds in act.items():          # المشجع يشوف كم يوم لعب (للاعتماد)
            if u in ranks:
                ranks[u]['act'] = [sum(1 for d in ds if d <= as_of), need(as_of)]
        weeks.append({'w': w, 'from': dlabel(START + (d0 - 1) * DAYMS), 'to': dlabel(START + (d1 - 1) * DAYMS),
                      'live': w == cur, 'final': final, 'pred': bool(rds), 'rds': rds, 'prd': prd, 'boards': bd})
        target_u = acc['users'] if (final and H) else None
        for ch, users in per.items():
            for u, s in users.items():
                if target_u is not None:
                    add_stat(target_u.setdefault(ch, {}).setdefault(u, stat()), s)
                else:
                    add_stat(live[ch][u], s)
        for b in BOARDS:   # الموسم للأندية = مجموع نقاط التشكيلة في كل أسبوع
            for c, rk, pts, xi, n, mis, sec in bd[b]['clubs']:
                dst = acc['clubs'].setdefault(b, {}) if (final and H) else live_clubs[b]
                x = dst.setdefault(c, {'pts': 0, 'mis': 0, 'sec': 0, 'wk': 0})
                x['pts'] += pts; x['mis'] += mis; x['sec'] += sec; x['wk'] += 1 if pts else 0
        if final and H:
            acc['weeks'].append(w); acc['rds'] = sorted(set(acc['rds']) | set(rds))
            acc['act'] = {u: sorted(d for d in ds if d <= d1)[:APPROVE] for u, ds in act.items()}   # يكفي نحفظ أول 3 أيام
        if w == cur:
            week_ranks = ranks
    # الموسم: المشجعين = مجموع نقاطهم · الأندية = مجموع نقاط تشكيلتهم كل أسبوع
    s_per = {}
    for ch in CHALLENGES:
        d = defaultdict(stat)
        for src in (acc['users'].get(ch['id'], {}), live[ch['id']]):
            for u, s in src.items():
                add_stat(d[u], s)
        s_per[ch['id']] = d
    season, s_ranks = boards(s_per, names, hide)
    for b in BOARDS:
        tot = {c: {'c': c, 'pts': 0, 'mis': 0, 'sec': 0, 'wk': 0} for c in CLUBS}
        for src in (acc['clubs'].get(b, {}), live_clubs[b]):
            for c, x in src.items():
                if c in tot:
                    for k in ('pts', 'mis', 'sec', 'wk'):
                        tot[c][k] += x[k]
        season[b]['clubs'] = [[x['c'], rk, x['pts'], x['wk'], 0, x['mis'], x['sec']] for rk, x in rank(list(tot.values()), ckey)]
        season[b].pop('xi', None); season[b].pop('xt', None)
    # القصة (لصورة الأسبوع): من آخر أسبوع نهائي
    story = ''
    done = [x for x in weeks if x.get('final')]
    if done:
        L = done[-1]
        # الموسم لين آخر أسبوع نهائي بس (بدون الأسبوع الشغال) عشان يطابق جدول الصورة
        fin = acc['clubs'].get('all', {}) if H else {}
        ranked = rank([{'c': c, **x} for c, x in fin.items()], ckey) if fin else []
        tops = [x['c'] for rk, x in ranked if rk == 1]          # المتعادلين في الصدارة كلهم
        pts1 = ranked[0][1]['pts'] if ranked else 0
        wtops = [r[0] for r in L['boards']['all']['clubs'] if r[1] == 1 and r[2] > 0]
        names_ = lambda cs: ' و'.join(NAME[c] for c in cs)
        if pts1 > 0:
            story = (f"جمهور {names_(tops)} يتصدر الموسم بـ{pts1:,} نقطة" if len(tops) == 1
                     else f"{names_(tops)} متعادلين في صدارة الموسم بـ{pts1:,} نقطة")
            if wtops and set(wtops) != set(tops):
                story += f"، و{names_(wtops)} {'أقوى نخبة جمهور' if len(wtops) == 1 else 'أقوى نخب'} في الأسبوع {L['w']}"
    out = {'v': 3, 'challenges': CHALLENGES, 'gstart': GRID_START, 'xi': XI, 'updated': datetime.fromtimestamp(now / 1000, UAE).strftime('%Y-%m-%d %H:%M'),
           'approve': APPROVE, 'cur': cur, 'done': len(done), 'ends': START + cur * WEEK * DAYMS if cur else START,
           'weeks': weeks, 'season': season, 'story': story, 'names': bool(H)}
    os.makedirs(os.path.join(ROOT, 'fans'), exist_ok=True)
    new = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    old = open(path, encoding='utf8').read() if os.path.exists(path) else ''
    strip = lambda s: s.split(',"cur"', 1)[-1] if s else ''
    if strip(old) != strip(new):   # ما نكتب الملف لو تغير وقت التحديث بس
        open(path, 'w', encoding='utf8').write(new)
        print('fans/data.json ✓', 'الأسبوع', cur, 'نهائي', len(done))
    else:
        print('fans/data.json ما تغير')
    if H and cur:
        try:
            write_ring(cur, now, H, pred_d, p_all, g_all, k5_all, rv_all, bv_all, names)
        except Exception as e:
            print('ring.json:', e)
    if H:
        json.dump(acc, open(acc_path, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        if geo is not None:
            old_g = None
            try:
                old_g = json.load(open(os.path.join(ROOT, 'fans/geo.json'), encoding='utf8'))
            except Exception:
                pass
            if not old_g or {k: v for k, v in old_g.items() if k != 't'} != {k: v for k, v in geo.items() if k != 't'}:
                json.dump(geo, open(os.path.join(ROOT, 'fans/geo.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        try:   # أرقام مجمعة للوحة الإحصائيات (الشبكة والخماسي)
            json.dump(play_summary(g_all, k5_all, k5_stats, squad_index(), now), open(os.path.join(ROOT, 'fans/play.json'), 'w', encoding='utf8'),
                      ensure_ascii=False, separators=(',', ':'))
        except Exception as e:
            print('play.json:', e)
        if tp_sum is not None:
            json.dump(tp_sum, open(os.path.join(ROOT, 'fans/tp.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        json.dump({'w': cur, 'week': week_ranks, 'season': s_ranks}, open(os.path.join(ROOT, 'fans/ranks.json'), 'w', encoding='utf8'),
                  ensure_ascii=False, separators=(',', ':'))


def write_ring(cur, now, H, pred_d, p_all, g_all, k5_all, rv_all, bv_all, names):
    """حلقة الأسبوع (fans/ring.json): شكل بس، ما تدخل النقاط. التفاصيل في _tools/fans/ring.py"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ring import collect_events, build_ring
    d0, d1 = (cur - 1) * WEEK + 1, cur * WEEK
    lo = START + (d0 - 1) * DAYMS
    pr_all, tp_all = {}, {}
    for m in pred_d.get('matches', []):       # الحفظ ما يصير بعد الصافرة، فيكفي مباريات من بداية الأسبوع
        if lo <= int(m.get('t') or 0) <= lo + 28 * DAYMS:
            v = fb(f'pr/{m["id"]}', None, H)
            if v:
                pr_all[str(m['id'])] = v
            if TP_START:
                v = fb(f'tp/{m["id"]}', None, H)
                if v:
                    tp_all[str(m['id'])] = v
    club_of = {u[:12]: (v or {}).get('c') for u, v in names.items() if isinstance(v, dict)}
    ev = collect_events(d0, d1, START, DAYMS, p_all=p_all, g_all=g_all, pr_all=pr_all, tp_all=tp_all,
                        k5_all=k5_all, rv_all=rv_all, bv_all=bv_all, rate_min=RATE_MIN, club_of=club_of)
    path = os.path.join(ROOT, 'fans/ring.json')
    try:
        old = json.load(open(path, encoding='utf8'))
    except Exception:
        old = None
    out = build_ring(cur, d0, now, ev, club_of, old)
    if not old or {k: v for k, v in old.items() if k != 't'} != {k: v for k, v in out.items() if k != 't'}:
        json.dump(out, open(path, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        print('fans/ring.json ✓', len(out['u']), 'مشجع')


if __name__ == '__main__':
    main()

"""حلقة الأسبوع (قرار إبراهيم 10 ديسمبر): شكل بس، ما تعطي نقاط ولا تغير ترتيب.
- الحلقة 14 قطعة (قطع شعار المنصة). كل تحدي يلعبه المشجع في يوم = قطعة، والتحدي الواحد مرة وحدة في اليوم.
- أقصى شي قطعتين في اليوم، فالحلقة ما تكمل إلا لو لعب الأيام السبعة كلها (الأسبوع من الثلاثاء لين الإثنين).
- يوم اللعب = يوم ما لعب أو حفظ (مب يوم المباراة): منو اللاعب والخبير والشبكة يوم التحدي، التوقعات والتشكيلة
  والخماسي وقت الحفظ، والتقييم يوم المباراة (11 لاعب أو أكثر، نفس شرط دوري الجماهير).
- اللي يكمل حلقته ياخذ شارة ذهبية جنب اسمه في الترتيب طول الأسبوع اللي بعده.

الناتج fans/ring.json:
  {w, d0, t, u: {uid12: ["mg","pe",...7 أيام]}, clubs: {نادي: كم كمّل}, prev: {w, done: [uid12...]}}
رموز التحديات: m منو اللاعب · e الخبير · g الشبكة · p التوقعات · t التشكيلة · k الخماسي · r التقييم · b الباص
"""
from collections import defaultdict

PER_DAY, PIECES, DAYS = 2, 14, 7
CODES = {'m': 'منو اللاعب؟', 'e': 'تحدي الخبير', 'g': 'شبكة الدوري', 'p': 'دوري التوقعات',
         't': 'توقّع تشكيلة ناديك', 'k': 'خماسي الفانتازي', 'r': 'قيّم اللاعبين', 'b': 'باص الفريق'}


def _day(ms, start, dayms):
    return (int(ms) - start) // dayms + 1


def ring_days(ev, d0):
    """ev = {uid12: [(يوم، وقت، رمز)]} ⇒ {uid12: [7 نصوص]}: لكل يوم أول تحديين مختلفين بالوقت."""
    out = {}
    for u, L in ev.items():
        days = [''] * DAYS
        for d, t, c in sorted(L, key=lambda x: (x[0], x[1])):
            i = d - d0
            if 0 <= i < DAYS and c not in days[i] and len(days[i]) < PER_DAY:
                days[i] += c
        if any(days):
            out[u] = days
    return out


def pieces(days):
    return sum(len(x) for x in days)


def collect_events(d0, d1, start, dayms, p_all=None, g_all=None, pr_all=None, tp_all=None, k5_all=None,
                   rv_all=None, bv_all=None, rate_min=11, club_of=None):
    ev = defaultdict(list)
    lo, hi = start + (d0 - 1) * dayms, start + d1 * dayms

    def add(u, d, t, c):
        if d0 <= d <= d1:
            ev[u[:12]].append((d, int(t or 0), c))

    for d, v in (p_all or {}).items():                         # منو اللاعب: p/<يوم>/<easy|pro>/<uid>
        if not v:
            continue
        for mode, c in (('easy', 'm'), ('pro', 'e')):
            for u, x in (v.get(mode) or {}).items():
                if x:
                    add(u, int(d), (x or {}).get('t') or start + (int(d) - 1) * dayms, c)
    for d, v in (g_all or {}).items():                         # الشبكة: اختيار واحد على الأقل
        for u, x in ((v or {}).get('p') or {}).items():
            a = (x or {}).get('a') or {}
            L = [y for y in a if y] if isinstance(a, list) else [a[k] for k in a if a[k]]
            if L:
                add(u, int(d), min(int((y or {}).get('t') or 0) for y in L), 'g')
    for src, c in ((pr_all, 'p'), (tp_all, 't')):             # التوقعات والتشكيلة: وقت الحفظ (w)
        for mid, preds in (src or {}).items():
            for u, x in (preds or {}).items():
                w = int((x or {}).get('w') or 0)
                if lo <= w < hi:
                    add(u, _day(w, start, dayms), w, c)
    for wk, entries in (k5_all or {}).items():                 # الخماسي: وقت الحفظ (w)
        for u, x in (entries or {}).items():
            w = int((x or {}).get('w') or 0)
            if lo <= w < hi:
                add(u, _day(w, start, dayms), w, 'k')
    for k, M in (rv_all or {}).items():                        # التقييم: 11 لاعب أو أكثر، يوم المباراة (rv ما فيه وقت التقييم)
        for u, x in ((M or {}).get('v') or {}).items():
            x = x or {}
            if max(len(x.get('r') or {}), int((x.get('z') or {}).get('n') or 0)) < rate_min:
                continue
            if club_of is not None and club_of.get(u[:12]) not in (M.get('h'), M.get('a')):   # مباراة ناديه بس (نفس دوري الجماهير)
                continue
            t = int(x.get('t') or M.get('t') or 0)
            if lo <= t < hi:
                add(u, _day(t, start, dayms), t, 'r')
    for d, v in (bv_all or {}).items():                        # الباص: يوم السباق
        for u, x in (v or {}).items():
            add(u, int(d), (x or {}).get('t') or 0, 'b')
    return ev


def build_ring(cur, d0, now, ev, club_of, prev_file=None):
    u = ring_days(ev, d0)
    clubs = defaultdict(int)
    for k, days in u.items():
        c = club_of.get(k)
        if pieces(days) >= PIECES and c and c != 'none':
            clubs[c] += 1
    prev = (prev_file or {}).get('prev') or {}
    if prev_file and prev_file.get('w') and prev_file['w'] < cur:   # بدا أسبوع جديد: اللي كملوا الأسبوع اللي فات ياخذون الشارة
        prev = {'w': prev_file['w'], 'done': sorted(k for k, d in (prev_file.get('u') or {}).items() if pieces(d) >= PIECES)}
    return {'w': cur, 'd0': d0, 't': now, 'u': u, 'clubs': dict(clubs), 'prev': prev}

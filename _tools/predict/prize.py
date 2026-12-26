"""جائزة ROVE لدوري التوقعات (v3.9، قرار إبراهيم 6 ديسمبر · _tools/rules/README.md القسم 3أ)

يشتغل في آخر _tools/predict/build.py. لكل جولة من FROM لين TO (وبطل الموسم بعد آخر جولة):
  - ترتيب الجائزة: مباريات الجولة اللي انلعبت في أسبوعها (أسبوع أغلب مبارياتها، الثلاثاء ← الإثنين)
    بنفس قانون الترتيب: النقاط ← الأقل أخطاء ← الأكثر توقعات ← الأبكر في آخر توقع ← الأبكر في أول توقع.
  - الشروط: 3 جولات مشاركة (الجولة منهم) · اسم حرفين أو أكثر · ما فاز (استلم) قبل في الموسم · مب مستبعد.
  - الإعلان بعد 24 ساعة من آخر مباراة انلعبت في الأسبوع (وكل مباريات الأسبوع خلصت أو الأسبوع خلص).
  - العرض للفايز 7 أيام؛ ما استلم أو استبعده المدير ← اللي بعده بمهلة جديدة.
المخرجات: predict/prize.json (عام: أول 12 حرف من المعرّف بس) و prize/win/<الجولة> في Firebase (خاص: المعرّف الكامل
والمهلة، تعتمد عليه قاعدة السيرفر للاستلام). الاستلام والاستبعاد يتقرون من Firebase بحساب الخدمة (بدون أي بيانات شخصية).
"""
import copy, json, os, time, urllib.request, urllib.error
from collections import defaultdict

DAY1 = 1794859200000          # اليوم 1 = الثلاثاء 17 نوفمبر 2026 00:00 الإمارات
DAYMS, WEEKMS = 86400000, 7 * 86400000
ANNOUNCE_AFTER = 26 * 3600000  # المباراة ساعتين تقريباً + 24 ساعة
CLAIM_MS = 7 * 86400000
MIN_ROUNDS = 3
FINISHED = 6


def week_of(t):
    return (t - DAY1) // WEEKMS + 1


def round_weeks(ms):
    per = defaultdict(lambda: defaultdict(int))
    for m in ms:
        per[m['wk']][week_of(m['t'])] += 1
    return {r: max(ws.items(), key=lambda kv: (kv[1], kv[0]))[0] for r, ws in per.items()}


def points(ph, pa, sh, sa):
    if ph == sh and pa == sa:
        return 10
    sg = lambda x: (x > 0) - (x < 0)
    if sg(ph - pa) != sg(sh - sa):
        return 0
    return 6 if ph - pa == sh - sa else 4


def valid(p, m):
    try:
        return (isinstance(p, dict) and isinstance(p.get('h'), int) and isinstance(p.get('a'), int)
                and 0 <= p['h'] <= 20 and 0 <= p['a'] <= 20 and isinstance(p.get('w'), (int, float)) and p['w'] < m['t'])
    except Exception:
        return False


def good_name(n):
    n = (n or '').strip()
    return len(n) >= 2


def rank_rows(ms, picks, dbl):
    """ms: مباريات خلصت. يرجع [(uid, row)] مرتبة. row: p z n w f nm"""
    R = defaultdict(lambda: {'p': 0, 'z': 0, 'n': 0, 'w': 0, 'f': 1 << 62, 'nm': '', 'ct': 0})
    for m in ms:
        for u, p in (picks.get(m['id']) or {}).items():
            if not valid(p, m):
                continue
            r = R[u]
            pt = points(p['h'], p['a'], m['sh'], m['sa'])
            if dbl.get((m['wk'], u)) == m['id']:
                pt *= 2
            r['p'] += pt; r['n'] += 1; r['z'] += 0 if pt else 1
            r['w'] = max(r['w'], p['w']); r['f'] = min(r['f'], p['w'])
            if p['w'] >= r['ct']:
                r['nm'], r['ct'] = (p.get('n') or '')[:16], p['w']
    return sorted(R.items(), key=lambda kv: (-kv[1]['p'], kv[1]['z'], -kv[1]['n'], kv[1]['w'], kv[1]['f'], kv[0]))


def compute(ms, picks, now, prev, cfg, claims, dq):
    """prev: predict/prize.json القديم · claims/dq: {مفتاح الجولة: set(uid)} من Firebase.
    يرجع (pub, wins) — wins: {مفتاح: {u, d}} للعروض المفتوحة (للسيرفر)."""
    lo, hi = cfg.get('from', 11), cfg.get('to', 26)
    rw = round_weeks(ms)
    dbl = {}
    for m in sorted(ms, key=lambda m: (m['t'], m['id'])):
        for u, p in (picks.get(m['id']) or {}).items():
            if p.get('x') is True and valid(p, m) and (m['wk'], u) not in dbl:
                dbl[(m['wk'], u)] = m['id']
    # المشاركة: الجولات اللي فيها توقع صحيح واحد على الأقل، في مباريات بدت قبل إعلان الجولة
    # (الجولات اللي بعدها ما تنحسب لها، فاللي شارك في جولتين وقت إعلان الجولة 11 يظل «جولتين» — 26 ديسمبر)
    def part_at(at):
        part = defaultdict(set)
        for m in ms:
            if m['t'] >= at:
                continue
            for u, p in (picks.get(m['id']) or {}).items():
                if valid(p, m):
                    part[u].add(m['wk'])
        return part
    old = copy.deepcopy((prev or {}).get('r', {}))
    out, wins = {}, {}
    won = set()   # اللي استلموا (أو عرضهم مفتوح) في أي جولة: كاب واحد بالموسم
    for k, v in old.items():
        for o in v.get('ch', []):
            if o.get('st') in ('claimed', 'open'):
                won.add(o.get('fu') or o.get('u'))

    def advance(key, order, at, allow_won=False):
        ent = old.get(key) or {'at': at, 'ch': []}
        ch = ent['ch']
        part = part_at(ent.get('at') or at) if key != 'S' else defaultdict(set)
        # تحديث آخر عرض
        if ch and ch[-1]['st'] == 'open':
            o = ch[-1]
            if o['fu'] in claims.get(key, set()):
                o['st'] = 'claimed'
            elif o['fu'] in dq.get(key, set()):
                o['st'] = 'dq'; won.discard(o['fu'])
            elif now > o['d']:
                o['st'] = 'expired'; won.discard(o['fu'])
        for o in ch:   # استبعاد بعد الاستلام (بيانات مكررة)
            if o['st'] == 'claimed' and o['fu'] in dq.get(key, set()):
                o['st'] = 'dq'; won.discard(o['fu'])
        if not ch or ch[-1]['st'] in ('expired', 'dq'):
            tried = {o['fu'] for o in ch}
            for u, r in order:
                if u in tried or u in dq.get(key, set()) or (not allow_won and u in won):
                    continue
                if not good_name(r['nm']) or (key != 'S' and len(part[u]) < MIN_ROUNDS):
                    continue
                start = max(now, at)
                ch.append({'fu': u, 'u': u[:12], 'nm': r['nm'], 'p': r['p'], 'st': 'open', 's': start, 'd': start + CLAIM_MS})
                won.add(u)
                break
        ent['ch'] = ch
        if ch and ch[-1]['st'] == 'open':
            wins[key] = {'u': ch[-1]['fu'], 'd': ch[-1]['d']}
        ent['top'] = [[u[:12], r['nm'], r['p'], r['z'], r['n'], r['w'], len(part[u]) if key != 'S' else 0] for u, r in order[:5]]
        out[key] = ent

    for wk in range(lo, hi + 1):
        if wk not in rw:
            continue
        wkno = rw[wk]
        inweek = [m for m in ms if m['wk'] == wk and week_of(m['t']) == wkno]
        done = [m for m in inweek if m.get('st') == FINISHED and 'sh' in m]
        week_end = DAY1 + wkno * WEEKMS
        if not done or (len(done) < len(inweek) and now < week_end):
            continue
        at = max(m['t'] for m in done) + ANNOUNCE_AFTER
        if now < at:
            continue
        order = rank_rows(done, picks, dbl)
        advance(str(wk), order, at)
        out[str(wk)]['wkno'] = wkno
        out[str(wk)]['m'] = len(done)

    # بطل الموسم: بعد إعلان آخر جولة، من ترتيب الموسم (كل المباريات اللي خلصت)
    if str(hi) in out and cfg.get('season', True):
        allm = [m for m in ms if m.get('st') == FINISHED and 'sh' in m]
        order = rank_rows(allm, picks, dbl)
        advance('S', order, out[str(hi)]['at'], allow_won=True)
    return out, wins


def public(out, cfg):
    pub = {'cfg': {k: cfg.get(k) for k in ('from', 'to', 'on', 'season')}, 'r': {}}
    for k, v in out.items():
        e = dict(v)
        e['ch'] = [{kk: vv for kk, vv in o.items() if kk != 'fu'} for o in v['ch']]
        pub['r'][k] = e
    return pub


# ───────────── Firebase بحساب الخدمة ─────────────
def _token():
    sa = os.environ.get('FIREBASE_SA', '').strip()
    if not sa:
        return None
    from google.oauth2 import service_account
    import google.auth.transport.requests as gtr
    cr = service_account.Credentials.from_service_account_info(json.loads(sa), scopes=[
        'https://www.googleapis.com/auth/userinfo.email', 'https://www.googleapis.com/auth/firebase.database'])
    cr.refresh(gtr.Request())
    return cr.token


def _req(db, path, tok, method='GET', body=None, q=''):
    # PUT بقيمة فاضية (None) = حذف: Firebase يرفض PUT بدون بيانات (400)، وهذا اللي كان يفشّل الحساب لما ما في فايز مفتوح
    if method == 'PUT' and body is None:
        method = 'DELETE'
    url = f'{db}/{path}.json' + (('?' + q.lstrip('&')) if q else '')
    data = None if body is None else json.dumps(body).encode()
    r = urllib.request.Request(url, data=data, method=method,
                               headers={'content-type': 'application/json', 'Authorization': 'Bearer ' + tok})
    try:
        with urllib.request.urlopen(r, timeout=30) as f:
            return json.loads(f.read() or b'null')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'prize {method} {path}: {e.code} {e.read()[:200]!r}')


def run(db, out_dir, ms, picks, now):
    cfg_p = os.path.join(out_dir, 'prize_cfg.json')
    cfg = json.load(open(cfg_p, encoding='utf8')) if os.path.exists(cfg_p) else {}
    if not cfg:
        return
    tok = _token()
    if not tok:
        print('prize: ما في حساب الخدمة، ما انحسبت الجائزة')
        return
    state = _req(db, 'prize/state', tok) or {}
    state = {k: v for k, v in state.items() if isinstance(v, dict)}
    for v in state.values():
        v['ch'] = v.get('ch') or []
    claims, dq = defaultdict(set), defaultdict(set)
    for k, v in (_req(db, 'prize/claim', tok, q='&shallow=true') or {}).items():
        sub = _req(db, f'prize/claim/{k}', tok, q='&shallow=true') or {}
        claims[k] = set(sub.keys())
    for k, v in (_req(db, 'prize/dq', tok) or {}).items():
        dq[k] = set((v or {}).keys())
    out, wins = compute(ms, picks, now, {'r': state}, cfg, claims, dq)
    _req(db, 'prize/state', tok, 'PUT', out)        # الحالة الكاملة (فيها المعرّف الكامل): للمدير بس
    _req(db, 'prize/win', tok, 'PUT', wins or None)  # العروض المفتوحة: تعتمد عليها قاعدة الاستلام
    pub = public(out, cfg)
    json.dump(pub, open(os.path.join(out_dir, 'prize.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('prize: جولات', len(out), 'مفتوحة', len(wins))

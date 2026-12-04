"""صناعة الأهداف لـ«خماسي الفانتازي» (قرار إبراهيم 20 نوفمبر).
بيانات الاتحاد ما فيها صانع الهدف، فناخذه من صفحة المباراة في موقع رابطة المحترفين (بيانات Opta الرسمية).
قارنّاها بـ FotMob في الجولات 1-9: نفس الصانع في 133 من 135 هدف. ما نذكر أي مصدر في الصفحات.

assists(wk, h, a, players_h, players_a) → {'H': {key: عدد}, 'A': {...}} أو None لو الصفحة مب جاهزة.
players_* = لاعبين الفريق اللي لعبوا: [{'k': مفتاحنا، 'f': الاسم الكامل بالعربي، 'en': الاسم الإنجليزي}].
"""
import json, re, unicodedata, urllib.request

SEASON_COMP = 'b8785e20-745f-11f1-82d0-f556dfffd44c'   # دوري أدنوك 2026/2027 في موقع الرابطة
BASE = 'https://www.uaepl.ae/en/'
SLUG = {'ajman': 'ajman', 'al-ain': 'ain', 'al-dhafra': 'dhafra', 'al-jazira': 'jazira', 'al-nasr': 'nasr', 'al-wahda': 'wahda',
        'al-wasl': 'wasl', 'bani-yas': 'baniyas', 'hatta': 'hatta', 'kalba': 'kalba', 'khorfakkan': 'khorfakkan',
        'shabab-alahli': 'shababahli', 'sharjah': 'sharjah', 'united': 'united'}
_week = {}


def get(u, xhr=False):
    h = {'User-Agent': 'Mozilla/5.0 el3azy'}
    if xhr:
        h['X-Requested-With'] = 'XMLHttpRequest'
    with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=40) as r:
        return r.read().decode('utf8')


def fixture_url(wk, h, a):
    if wk not in _week:
        d = json.loads(get(f'{BASE}fixtures/matches?seasonCompetitionId={SEASON_COMP}&weekNumber={wk}&teamId=', True))
        out, cl = {}, []
        for c, f in re.findall(r'clubs/([a-z-]+)"|fixtures/([0-9a-f-]{36})', d.get('html', '')):
            if c:
                cl.append(SLUG.get(c, c))
            elif f and len(cl) >= 2:
                out[(cl[-2], cl[-1])] = BASE + 'fixtures/' + f
                cl = []
        _week[wk] = out
    return _week[wk].get((h, a))


def find_url(wk, h, a):
    """المباراة في جولتها، ولو انتقلت (تأجيل أو ترقيم ثاني) ندوّرها في الجولات الثانية"""
    u = fixture_url(wk, h, a)
    for w in [x for x in range(1, 27) if x != wk] if not u else []:
        try:
            u = fixture_url(w, h, a)
        except Exception:
            u = None
        if u:
            break
    return u


def _arr(s, key):
    i = s.find(f'"{key}":[')
    if i < 0:
        return None
    j = i + len(key) + 3; dep = 0
    for k in range(j, len(s)):
        if s[k] == '[':
            dep += 1
        elif s[k] == ']':
            dep -= 1
            if dep == 0:
                return json.loads(s[j:k + 1])
    return None


def _obj(s, var):
    m = re.search(r'var ' + var + r'\s*=\s*(\{.*?\});', s, re.S)
    try:
        return json.loads(m.group(1)) if m else {}
    except Exception:
        return {}


def toks(x):
    x = str(x or '').translate(str.maketrans({'ø': 'o', 'Ø': 'O', 'æ': 'ae', 'Æ': 'AE', 'ß': 'ss', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'đ': 'd'}))
    x = unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
    return {t for t in re.split(r'[^a-z]+', x) if len(t) >= 3 and t not in ('al', 'bin', 'ben', 'abdulla', 'abdullah', 'mohamed', 'mohammed', 'ahmed', 'ali')}


def match_player(name, slug, cands):
    """أحسن لاعب من اللي لعبوا بنفس الفريق (بالإنجليزي ومفتاحنا). لو في تعادل أو ما في تطابق: None (ما نخمّن)."""
    q = toks(name) | toks(slug.replace('-', ' ') if slug else '')
    if not q:
        return None
    sc = sorted(((len(q & (toks(p.get('en')) | toks((p.get('k') or '').replace('-', ' ')))), p['k']) for p in cands if p.get('k')), reverse=True)
    if not sc or sc[0][0] == 0 or (len(sc) > 1 and sc[1][0] == sc[0][0]):
        return None
    return sc[0][1]


def assists(wk, h, a, players_h, players_a):
    u = find_url(wk, h, a)
    if not u:
        return None
    s = get(u)
    goals = _arr(s, 'goal')
    cont = _arr(s, 'contestant') or []
    if goals is None or not cont:
        return None
    home = next((c['id'] for c in cont if c.get('position') == 'home'), None)
    pd = {**_obj(s, 'homeTeamPlayerData'), **_obj(s, 'awayTeamPlayerData')}
    out = {'H': {}, 'A': {}}
    out['gap'] = {'H': 0, 'A': 0}     # أهداف (مب جزاء ولا عكسي) الرابطة ما كتبت صناعتها ⇒ نسدها من FotMob (قرار إبراهيم 3 ديسمبر)
    for g in goals:
        if g.get('type') == 'G' and not g.get('assistPlayerId'):
            out['gap']['H' if g.get('contestantId') == home else 'A'] += 1
        if g.get('type') != 'G' or not g.get('assistPlayerId'):     # الجزاء: الصناعة لكاسبها لو تسجلت (من fotmob.py)
            continue
        side = 'H' if g.get('contestantId') == home else 'A'
        info = pd.get(g['assistPlayerId']) or {}
        k = match_player(info.get('name') or g.get('assistPlayerName'), info.get('slug'), players_h if side == 'H' else players_a)
        if k:
            out[side][k] = out[side].get(k, 0) + 1
        else:
            out.setdefault('miss', []).append(g.get('assistPlayerName'))
    return out


def _sec(x):
    """الدقيقة بالثواني من timeMinSec (مثل 59:38) ← 59.6"""
    try:
        mm, ss = str(x.get('timeMinSec') or '').split(':')
        return int(mm) + int(ss) / 60
    except Exception:
        return float(x.get('timeMin') or 0)


def events(wk, h, a, players_h, players_a, starters):
    """الدقايق والكروت والأهداف اللي دخلت وهو في الملعب من صفحة المباراة في الرابطة (Opta)، قرار إبراهيم 4 ديسمبر «الرابطة أول».
    starters = {مفتاح اللاعب: True/False} من تشكيلة المباراة. يرجع {مفتاح: {m, y, r, gc}} أو None لو الصفحة ما ردت.
    الإنذار الثاني = طرد (ما ينحسب معه الإنذار الأول). الهدف العكسي في Opta على فريق اللي سجله."""
    u = find_url(wk, h, a)
    if not u:
        return None
    s = get(u)
    cont = _arr(s, 'contestant') or []
    goals, cards, subs = _arr(s, 'goal'), _arr(s, 'card'), _arr(s, 'substitute')
    if not cont or (goals is None and subs is None):
        return None           # الصفحة ما فيها أحداث المباراة للحين
    goals, cards, subs = goals or [], cards or [], subs or []     # مباراة بدون كروت أو أهداف
    home = next((c['id'] for c in cont if c.get('position') == 'home'), None)
    pd = {**_obj(s, 'homeTeamPlayerData'), **_obj(s, 'awayTeamPlayerData')}
    cands = {'H': players_h, 'A': players_a}
    side = lambda c: 'H' if c == home else 'A'

    def key(pid, name, sd):
        info = pd.get(pid) or {}
        return match_player(info.get('name') or name, info.get('slug'), cands[sd])
    end = max([90.0] + [_sec(x) for x in goals + cards + subs]) + 1     # بعد آخر حدث (الهدف في آخر ثانية ينحسب)
    on, off, y, r = {}, {}, {}, {}
    mon, moff = {}, {}       # الدقيقة الرسمية (timeMin مثل Opta وFotMob: التبديل في 59:38 = الدقيقة 60) للدقايق، والثواني لترتيب الأهداف
    for sb in subs:
        sd = side(sb.get('contestantId'))
        k_on, k_off = key(sb.get('playerOnId'), sb.get('playerOnName'), sd), key(sb.get('playerOffId'), sb.get('playerOffName'), sd)
        if k_on: on[k_on] = _sec(sb); mon[k_on] = int(sb.get('timeMin') or 0)
        if k_off: off[k_off] = _sec(sb); moff[k_off] = int(sb.get('timeMin') or 0)
    for c in cards:
        if not (c.get('playerId') or c.get('playerName')):
            continue          # كرت للجهاز الفني
        k = key(c.get('playerId'), c.get('playerName'), side(c.get('contestantId')))
        if not k:
            continue
        if c.get('type') == 'YC':
            y[k] = y.get(k, 0) + 1
        else:                 # Y2C أو RC
            r[k] = 1; off[k] = min(off.get(k, 999), _sec(c)); moff[k] = min(moff.get(k, 999), int(c.get('timeMin') or 0))
            if c.get('type') == 'Y2C':
                y[k] = max(0, y.get(k, 0) - 1)
    conceded = []             # (الفريق اللي دخل عليه الهدف، الدقيقة)
    for g in goals:
        sd = side(g.get('contestantId'))
        conceded.append((sd if g.get('type') == 'OG' else ('A' if sd == 'H' else 'H'), _sec(g)))
    out = {}
    for sd, pl in cands.items():
        for p in pl:
            k = p.get('k')
            if not k:
                continue
            st = 0.0 if starters.get(k) else on.get(k)
            if st is None:
                continue      # ما نزل حسب الرابطة
            fin = off.get(k, end)
            m0, m1 = (0 if starters.get(k) else mon.get(k, 0)), min(moff.get(k, 90), 90)
            out[k] = {'m': max(1, m1 - m0),     # نزل الملعب = دقيقة على الأقل
                      'y': min(y.get(k, 0), 1), 'r': r.get(k, 0),
                      'gc': sum(1 for csd, t in conceded if csd == sd and st <= t < fin)}
    return out

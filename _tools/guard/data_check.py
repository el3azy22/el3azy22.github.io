"""فحص يومي: أرقام كل لاعب من مصدرين مستقلين (قرار إبراهيم 9 ديسمبر «سو»، بعد روبرت لارتي).
  1) صفحة اللاعب في الرابطة (جدول الدوري): ap المباريات، gl الأهداف — من sync.py.
  2) صفحات مباريات الدوري نفسها: منو بدأ (تشكيلات الرابطة) ومنو نزل بديل، ومنو سجّل (بدون العكسي).
النتيجة في mano/data.json: apm و glm لكل لاعب، وحماية:
  - قائمة تحدي الخبير: اللاعب يدخل بس لو المصدرين متفقين إنه لعب 1–4 مباريات.
  - الأهداف (gl): صفحة اللاعب ناقص الأهداف العكسية (الصفحة تحسبها له، و«سجّل هدف» بدون العكسي).
  - أي اختلاف ينكتب في التقرير (check.diffs) عشان المراجعة الليلية تحله قبل اليوم الجديد (مب تنبيه لإبراهيم).
الصفحات اللي انقرت تنحفظ في _tools/sync/match_apps.json (المباراة اللي خلصت ما تتغير)."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, '_tools', 'khamsa'))
import assists as AS

SYNC = os.path.join(R, '_tools', 'sync')
CACHE = os.path.join(SYNC, 'match_apps.json')
ALIAS = {k: v for k, v in json.load(open(os.path.join(SYNC, 'slug_alias.json'), encoding='utf8')).items() if k != '_'}
# صفحة اللاعب رقمها غلط وصفحات المباريات وFotMob متفقين: الرقم المنشور من صفحات المباريات (المراجعة الليلية تضيف هني)
FIX = {k: v for k, v in json.load(open(os.path.join(SYNC, 'stat_fix.json'), encoding='utf8')).items() if k != '_'}


def read_match(f, ours=None, everyone=None):
    """{'on': [روابط اللي نزلوا بديل], 'g': [روابط المسجلين]} أو None لو الصفحة ما فيها أحداث."""
    try:
        s = AS.get(AS.BASE + 'fixtures/' + f)
        s = s if isinstance(s, str) else s.decode('utf8')
    except Exception:
        return None
    pd = {**AS._obj(s, 'homeTeamPlayerData'), **AS._obj(s, 'awayTeamPlayerData')}
    goals, subs = AS._arr(s, 'goal'), AS._arr(s, 'substitute')
    if not pd or (goals is None and subs is None):
        return None
    # بيانات اللاعبين في الصفحة أحياناً ناقصها لاعبين (أنس الطويل ودومينيك سيمون في كل مباريات حتا)، أو معرّفه في التبديل غير
    # (صالح مالكوتش أوغلو)، أو ما له رابط في الصفحة أبداً (جواو موريرا)، فالبديل أو المسجّل ما كان ينقرا (9 ديسمبر).
    # نربطه باسمه («A. Taouil») مع روابط اللاعبين في نفس الصفحة ولاعبين الناديين عندنا، بشرط يطلع لاعب واحد بس.
    links = set(re.findall(r'/player/([a-z0-9-]+)/adnoc', s))
    cand = {}
    for x in links:
        cand.setdefault(ALIAS.get(x, x), set()).update(AS.toks(x.replace('-', ' ')))
    for i, e in ours or []:
        cand.setdefault(i, set()).update(AS.toks(i.replace('-', ' ')) | AS.toks(e))

    # لاعب انتقل بعدها لنادي ثالث (يحيى الغساني لعب مع شباب الأهلي وبعدين الشارقة): لو ما لقيناه، ندوّر في كل لاعبين الدوري
    allc = {i: AS.toks(i.replace('-', ' ')) | AS.toks(e) for i, e in everyone or []}

    def slug(pid, name=None):
        sl = (pd.get(pid) or {}).get('slug')
        if sl or not name:
            return sl
        t = AS.toks(name)
        for pool in (cand, allc):
            c = [x for x, ts in pool.items() if t and t <= ts]
            if c:
                return c[0] if len(c) == 1 else None
        return None
    on = {slug(x.get('playerOnId'), x.get('playerOnName')) for x in subs or []}
    off = {slug(x.get('playerOffId'), x.get('playerOffName')) for x in subs or []}
    return {'v': 4, 'on': sorted(x for x in on if x),
            # اللي طلع بتبديل وما نزل بديل = بدأ المباراة (بعض الصفحات ناقص من رسم الملعب لاعب أساسي)
            'off': sorted(x for x in off - on if x),
            'g': [y for x in goals or [] if x.get('type') != 'OG' and (y := slug(x.get('scorerId'), x.get('scorerName')))],
            'og': [y for x in goals or [] if x.get('type') == 'OG' and (y := slug(x.get('scorerId'), x.get('scorerName')))],
            # قائمة المباراة كاملة (الأساسيين والدكة): اللي فيها = مع الفريق الأول (sync.py، قرار إبراهيم 9 ديسمبر)
            'sq': sorted({v['slug'] for v in pd.values() if v.get('slug')} | links)}


def read_pages():
    """يقرا صفحات المباريات الجديدة ويحفظها (match_apps.json). ينشغل قبل sync.py بعد ليالي المباريات (`--pages`)،
    عشان «الفريق الأول بس» يلقى قائمة كل مباراة (قبل كانت المزامنة تسبق الصفحات فما ينفحص أحد ذاك اليوم — 24 ديسمبر)."""
    lineups = json.load(open(os.path.join(SYNC, 'league_lineups_2026-2027.json'), encoding='utf8'))
    cache = json.load(open(CACHE, encoding='utf8')) if os.path.exists(CACHE) else {}
    todo = [f for f in lineups if f not in cache or cache[f].get('v') != 4]
    club_pl = {}
    for p in json.load(open(os.path.join(R, 'mano', 'data.json'), encoding='utf8'))['players']:
        club_pl.setdefault(p['c'], []).append((p['id'], p.get('e') or ''))
    ours = lambda f: [x for c in {r[0] for r in lineups[f]} for x in club_pl.get(c, [])]
    with ThreadPoolExecutor(8) as ex:
        for f, r in zip(todo, ex.map(lambda f: read_match(f, ours(f), [x for v in club_pl.values() for x in v]), todo)):
            if r is not None:
                cache[f] = r
    json.dump(cache, open(CACHE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return lineups, cache


def main():
    lineups, cache = read_pages()
    missing = [f for f in lineups if f not in cache]
    apps, goals, ogs = {}, {}, {}
    for f, st in lineups.items():
        if f not in cache:
            continue
        played = {x[1] for x in st} | set(cache[f]['on']) | set(cache[f].get('off') or [])
        for sl in played:
            k = ALIAS.get(sl, sl); apps[k] = apps.get(k, 0) + 1
        for sl in cache[f]['g']:
            k = ALIAS.get(sl, sl); goals[k] = goals.get(k, 0) + 1
        for sl in cache[f].get('og') or []:
            k = ALIAS.get(sl, sl); ogs[k] = ogs.get(k, 0) + 1

    # آخر مباراة لكل نادي: صفحة اللاعب في الرابطة تتأخر أحياناً أيام عن آخر مباراة (ويليان روشا ومالكوم وميلوني صفحاتهم 9
    # بعد الجزيرة × الظفرة 25 ديسمبر، وصفحات المباريات والاتحاد 10). لو الفرق كله من آخر مباراة لناديه، الرقم المنشور من المباريات.
    last = {}
    for f, st in lineups.items():
        if f in cache:
            for c in {x[0] for x in st}:
                last[c] = f
    def recent(pid, club):
        f = last.get(club)
        if not f:
            return 0, 0, 0
        st, cf = lineups[f], cache[f]
        played = {ALIAS.get(x, x) for x in {y[1] for y in st} | set(cf['on']) | set(cf.get('off') or [])}
        return ((1 if pid in played else 0), sum(1 for x in cf['g'] if ALIAS.get(x, x) == pid),
                sum(1 for x in cf.get('og') or [] if ALIAS.get(x, x) == pid))

    mp = os.path.join(R, 'mano', 'data.json')
    md = json.load(open(mp, encoding='utf8'))
    diff_ap, diff_gl = [], []
    for p in md['players']:
        p['apm'], p['glm'] = apps.get(p['id'], 0), goals.get(p['id'], 0)
        fx = FIX.get(p['id']) or {}
        if missing:
            # مباراة ما انقرت: ما نحكم على أحد ولا نلمس القائمة، بس التصحيحات المعروفة تنطبق
            # (المزامنة ترجّع الأهداف لرقم الصفحة، فلو ما نقصنا العكسي هني يطلع للجمهور غلط — المراجعة الليلية 12 ديسمبر)
            raw = (p.get('gl') or 0) + (p.pop('ogx', 0) or 0)
            if 'ap' in fx:
                p['ap'] = max(p.get('ap') or 0, p['apm'])
            p['gl'] = max(raw, p['glm']) if 'gl' in fx else max(0, raw - ogs.get(p['id'], 0))
            if raw - p['gl']:
                p['ogx'] = raw - p['gl']
            continue
        ra, rg, rog = recent(p['id'], p['c'])
        if 'ap' in fx or (ra and p['apm'] - (p.get('ap') or 0) == ra):   # stat_fix.json، أو صفحته متأخرة عن آخر مباراة
            p['ap'] = p['apm']
        if (p.get('ap') or 0) != p['apm']:
            diff_ap.append(f"{p['n']} ({p['c']}) صفحته {p.get('ap') or 0} · المباريات {p['apm']}")
        # صفحة اللاعب تحسب الهدف العكسي هدف له (هوجو نيتو، ناجورو داو). «سجّل هدف» = بدون العكسي، فالأهداف من المباريات
        # صفحة اللاعب تحسب الهدف العكسي هدف له (هوجو نيتو، ناجورو داو)، و«سجّل هدف» بدون العكسي: ننقصه.
        # صفحات المباريات أحياناً ناقصها حدث (هدف يونايتد أمام النصر)، فما تغلب الصفحة؛ الاختلاف ينكتب للمراجعة.
        # مرة وحدة بس: لو الفحص انعاد بدون مزامنة جديدة، رقم الصفحة = الحالي + اللي انقص قبل (ogx)
        raw = (p.get('gl') or 0) + (p.pop('ogx', 0) or 0)
        og = ogs.get(p['id'], 0)
        p['gl'] = p['glm'] if 'gl' in fx else max(0, raw - og)
        # سجّل (أو سجّل عكسي) في آخر مباراة وصفحته ما تحدثت: رقم الصفحة = أهداف قبلها + عكسي قبلها.
        # قبل كانت تنحسب بس للي ما عنده عكسي بالموسم (لابا كودجو ورامون ميريز وإسماعيل مؤمن، 30 ديسمبر)
        if (rg or rog) and raw == (p['glm'] - rg) + (og - rog):
            p['gl'] = p['glm']
        if raw != p['gl']:
            p['ogx'] = raw - p['gl']   # ممكن بالسالب (الصفحة متأخرة)، عشان لو الفحص انعاد بدون مزامنة يرجع نفس رقم الصفحة
        if (p.get('gl') or 0) != p['glm']:
            diff_gl.append(f"{p['n']} ({p['c']}) صفحته {p.get('gl') or 0} · المباريات {p['glm']}")
    by = {p['id']: p for p in md['players']}
    before = len(md.get('pool') or [])
    if not missing:
        md['pool'] = [i for i in md.get('pool') or [] if i in by and 1 <= by[i]['apm'] <= 8 and 1 <= (by[i].get('ap') or 0) <= 8]   # v4.2: 1–8 مباريات
    json.dump(md, open(mp, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

    rp = os.path.join(SYNC, 'report.json')
    rep = json.load(open(rp, encoding='utf8'))
    rep['check'] = {'matches': len(lineups), 'read': len(lineups) - len(missing), 'diff_apps': len(diff_ap), 'diff_goals': len(diff_gl),
                    'pool_removed': before - len(md.get('pool') or [])}
    if missing:
        rep['problems'].append(f'فحص المصدرين: {len(missing)} مباراة ما انقرت صفحتها، فما انفحص أحد اليوم')
    rep['check']['diffs'] = ['مباريات: ' + x for x in diff_ap] + ['أهداف: ' + x for x in diff_gl]
    json.dump(rep, open(rp, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep['check'], ensure_ascii=False))
    for x in diff_ap[:40]: print('مباريات:', x)
    for x in diff_gl[:40]: print('أهداف:', x)


if __name__ == '__main__':
    read_pages() if '--pages' in sys.argv else main()

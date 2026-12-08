"""فحص يومي: أرقام كل لاعب من مصدرين مستقلين (قرار إبراهيم 9 ديسمبر «سو»، بعد روبرت لارتي).
  1) صفحة اللاعب في الرابطة (جدول الدوري): ap المباريات، gl الأهداف — من sync.py.
  2) صفحات مباريات الدوري نفسها: منو بدأ (تشكيلات الرابطة) ومنو نزل بديل، ومنو سجّل (بدون العكسي).
النتيجة في mano/data.json: apm و glm لكل لاعب، وحماية:
  - قائمة تحدي الخبير: اللاعب يدخل بس لو المصدرين متفقين إنه لعب 1–4 مباريات.
  - الأهداف (gl): صفحة اللاعب ناقص الأهداف العكسية (الصفحة تحسبها له، و«سجّل هدف» بدون العكسي).
  - أي اختلاف ينكتب في التقرير (check.diffs) عشان المراجعة الليلية تحله قبل اليوم الجديد (مب تنبيه لإبراهيم).
الصفحات اللي انقرت تنحفظ في _tools/sync/match_apps.json (المباراة اللي خلصت ما تتغير)."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, '_tools', 'khamsa'))
import assists as AS

SYNC = os.path.join(R, '_tools', 'sync')
CACHE = os.path.join(SYNC, 'match_apps.json')
ALIAS = {k: v for k, v in json.load(open(os.path.join(SYNC, 'slug_alias.json'), encoding='utf8')).items() if k != '_'}


def read_match(f):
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
    slug = lambda pid: (pd.get(pid) or {}).get('slug')
    return {'on': sorted({slug(x.get('playerOnId')) for x in subs or [] if slug(x.get('playerOnId'))}),
            'g': [slug(x.get('scorerId')) for x in goals or [] if x.get('type') != 'OG' and slug(x.get('scorerId'))],
            'og': [slug(x.get('scorerId')) for x in goals or [] if x.get('type') == 'OG' and slug(x.get('scorerId'))],
            # قائمة المباراة كاملة (الأساسيين والدكة): اللي فيها = مع الفريق الأول (sync.py، قرار إبراهيم 9 ديسمبر)
            'sq': sorted({v['slug'] for v in pd.values() if v.get('slug')})}


def main():
    lineups = json.load(open(os.path.join(SYNC, 'league_lineups_2026-2027.json'), encoding='utf8'))
    cache = json.load(open(CACHE, encoding='utf8')) if os.path.exists(CACHE) else {}
    todo = [f for f in lineups if f not in cache or 'sq' not in cache[f]]
    with ThreadPoolExecutor(8) as ex:
        for f, r in zip(todo, ex.map(read_match, todo)):
            if r is not None:
                cache[f] = r
    json.dump(cache, open(CACHE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    missing = [f for f in lineups if f not in cache]
    apps, goals, ogs = {}, {}, {}
    for f, st in lineups.items():
        if f not in cache:
            continue
        played = {x[1] for x in st} | set(cache[f]['on'])
        for sl in played:
            k = ALIAS.get(sl, sl); apps[k] = apps.get(k, 0) + 1
        for sl in cache[f]['g']:
            k = ALIAS.get(sl, sl); goals[k] = goals.get(k, 0) + 1
        for sl in cache[f].get('og') or []:
            k = ALIAS.get(sl, sl); ogs[k] = ogs.get(k, 0) + 1

    mp = os.path.join(R, 'mano', 'data.json')
    md = json.load(open(mp, encoding='utf8'))
    diff_ap, diff_gl = [], []
    for p in md['players']:
        p['apm'], p['glm'] = apps.get(p['id'], 0), goals.get(p['id'], 0)
        if missing:
            continue                      # مباراة ما انقرت: ما نحكم على أحد هالمرة
        if (p.get('ap') or 0) != p['apm']:
            diff_ap.append(f"{p['n']} ({p['c']}) صفحته {p.get('ap') or 0} · المباريات {p['apm']}")
        # صفحة اللاعب تحسب الهدف العكسي هدف له (هوجو نيتو، ناجورو داو). «سجّل هدف» = بدون العكسي، فالأهداف من المباريات
        # صفحة اللاعب تحسب الهدف العكسي هدف له (هوجو نيتو، ناجورو داو)، و«سجّل هدف» بدون العكسي: ننقصه.
        # صفحات المباريات أحياناً ناقصها حدث (هدف يونايتد أمام النصر)، فما تغلب الصفحة؛ الاختلاف ينكتب للمراجعة.
        if ogs.get(p['id']):
            p['gl'] = max(0, (p.get('gl') or 0) - ogs[p['id']])
        if (p.get('gl') or 0) != p['glm']:
            diff_gl.append(f"{p['n']} ({p['c']}) صفحته {p.get('gl') or 0} · المباريات {p['glm']}")
    by = {p['id']: p for p in md['players']}
    before = len(md.get('pool') or [])
    if not missing:
        md['pool'] = [i for i in md.get('pool') or [] if i in by and 1 <= by[i]['apm'] <= 4 and 1 <= (by[i].get('ap') or 0) <= 4]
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
    main()

"""تشكيلات البداية من صفحات المباريات في موقع الرابطة (بيانات Opta الرسمية): الخطة + خطوط الملعب + رابط اللاعب (= معرّفنا).
قرار إبراهيم 4 ديسمبر: المركز من المباريات اللي لعبها في الدوري، والمصدر الرابطة.
الخط → المركز: line_pos (قرار إبراهيم 6 ديسمبر: الجناح والمهاجم وصانع الألعاب خط الهجوم، والارتكاز وسط)."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'khamsa'))
import assists as AS
HERE = os.path.dirname(os.path.abspath(__file__))
ALIAS = {k: v for k, v in json.load(open(os.path.join(HERE, 'slug_alias.json'), encoding='utf8')).items() if k != '_'}   # رابط الرابطة ← معرّفنا (عبيد الزعابي، 7 ديسمبر)
SEASONS = {'2023-2024': 'b657ff00-0f33-11ee-9af7-a3b983d62145', '2024-2025': '4191a490-3c62-11ef-9586-1d1cfcc58710', '2025-2026': '5c8e6ba0-5728-11f0-9b1f-e3f62e1405e2', '2026-2027': AS.SEASON_COMP}


def fixtures(comp):
    out = {}
    for wk in range(1, 27):
        try:
            d = json.loads(AS.get(f'{AS.BASE}fixtures/matches?seasonCompetitionId={comp}&weekNumber={wk}&teamId=', True))
        except Exception:
            continue
        for f in re.findall(r'fixtures/([0-9a-f-]{36})', d.get('html', '')):
            out[f] = wk
    return out


def line_pos(outf, i, j):
    """مركز اللاعب من مكانه في الخطة (قرار إبراهيم 6 ديسمبر): الجناح والمهاجم وصانع الألعاب = خط الهجوم، والارتكاز (6 و8) = وسط.
    أول خط مدافعين · آخر خط هجوم · الخط الثاني: أطرافه أظهرة لو الدفاع 3 (3-5-2، 3-4-3)، وأجنحة لو بعده الهجوم مباشرة (4-4-2، 4-5-1)، وغيره وسط
    · الخطوط اللي بعده (منطقة صانع الألعاب): لاعب واحد أو 3 قبل مهاجم واحد (4-2-3-1) أو 2 قبل الهجوم (3-4-2-1) = هجوم، وخط من 4 أو 5 أطرافه أجنحة ووسطه ارتكاز (4-1-4-1)، وغيره وسط."""
    n, L = len(outf), len(outf[i])
    end = j in (0, L - 1) and L >= 3
    if i == 0:
        return 'DF'
    if i == n - 1:
        return 'FW'
    if i == 1:
        if len(outf[0]) == 3 and L in (4, 5):
            return 'DF' if end else 'MD'
        if L in (4, 5) and n == 3:   # 4-4-2 و4-5-1: الأطراف أجنحة
            return 'FW' if end else 'MD'
        return 'MD'
    nxt = len(outf[i + 1])
    if L == 1 or (L == 3 and nxt == 1) or (L == 2 and i == n - 2):
        return 'FW'
    if L >= 4:
        return 'FW' if end else 'MD'
    return 'MD'


def parse(s):
    """[[نادي، معرّف اللاعب، المركز]] للأساسيين في الفريقين"""
    rows = []
    parts = re.split(r'lineups-postions__club-name">', s)[1:]
    for part in parts[:2]:
        club = None
        m = re.search(r'clubs/([a-z-]+)"', s[:s.find(part)][-600:])
        if m:
            club = AS.SLUG.get(m.group(1), m.group(1))
        groups = re.findall(r'lineups-footballGround__group--(\w+)">(.*?)(?=lineups-footballGround__group--|lineups-postions__club-name|$)', part, re.S)
        # آخر خط في الملعب يلحقه قسم البدلاء (squad-groupMathes): ننقص قبله. بعض الصفحات ناقص من رسمها لاعب أساسي،
        # وكان العدد يكمل من البدلاء فينقرا الحارس الاحتياطي مهاجم أساسي (إبراهيم عيسى وعلي خصيف وأمجد السيد، 9 ديسمبر)
        groups = [(g, body.split('squad-groupMathes')[0]) for g, body in groups]
        lines = [(g, [ALIAS.get(x, x) for x in re.findall(r'/player/([a-z0-9-]+)/', body)]) for g, body in groups]
        lines = [(g, ps) for g, ps in lines if ps]
        if not lines:
            continue
        outf, left = [], 10      # 10 لاعبين برا الحارس بالضبط (آخر خط يلحقه باقي الصفحة: البدلاء وغيرهم)
        for g, ps in lines:
            if g == 'golk' or left <= 0:
                continue
            ps = ps[:left]; left -= len(ps); outf.append(ps)
        if left > 2:          # الرسم ناقص لاعب أو اثنين: ناخذ اللي فيه بس (فحص المصدرين يكمّل من التبديلات)
            continue
        for g, ps in lines:
            if g == 'golk':
                rows += [[club, x, 'GK'] for x in ps[:1]]
        for i, ps in enumerate(outf):
            for j, x in enumerate(ps):
                pos = line_pos(outf, i, j)
                rows.append([club, x, pos])
    return rows


def main(season='2025-2026'):
    path = os.path.join(HERE, f'league_lineups_{season}.json')
    cache = json.load(open(path, encoding='utf8')) if os.path.exists(path) else {}
    for f in fixtures(SEASONS[season]):
        if f in cache:
            continue
        try:
            rows = parse(AS.get(AS.BASE + 'fixtures/' + f))
            if len(rows) >= 20:
                cache[f] = rows
        except Exception as e:
            print('skip', f, e)
    json.dump(cache, open(path, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(season, 'matches', len(cache))
    return cache


if __name__ == '__main__':
    main(*(sys.argv[1:] or []))

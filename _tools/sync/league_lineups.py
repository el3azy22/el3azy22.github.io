"""تشكيلات البداية من صفحات المباريات في موقع الرابطة (بيانات Opta الرسمية): الخطة + خطوط الملعب + رابط اللاعب (= معرّفنا).
قرار إبراهيم 4 ديسمبر: المركز من المباريات اللي لعبها في الدوري، والمصدر الرابطة.
الخط → المركز: الحارس GK · أول خط DF · آخر خط FW · اللي بينهم MD، مع:
  خط من 5 بعد دفاع من 3 (3-5-2): أطرافه أظهرة = DF (4-5-1: وسط) · خط من 3 قبل مهاجم واحد (4-2-3-1): أطرافه أجنحة = FW."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'khamsa'))
import assists as AS
HERE = os.path.dirname(os.path.abspath(__file__))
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
        lines = [(g, re.findall(r'/player/([a-z0-9-]+)/', body)) for g, body in groups]
        lines = [(g, ps) for g, ps in lines if ps]
        if not lines:
            continue
        outf, left = [], 10      # 10 لاعبين برا الحارس بالضبط (آخر خط يلحقه باقي الصفحة: البدلاء وغيرهم)
        for g, ps in lines:
            if g == 'golk' or left <= 0:
                continue
            ps = ps[:left]; left -= len(ps); outf.append(ps)
        if left:
            continue
        for g, ps in lines:
            if g == 'golk':
                rows += [[club, x, 'GK'] for x in ps[:1]]
        for i, ps in enumerate(outf):
            last = i == len(outf) - 1
            for j, x in enumerate(ps):
                end = j in (0, len(ps) - 1) and len(ps) >= 3
                if i == 0:
                    pos = 'DF'
                elif last:
                    pos = 'FW'
                elif len(ps) == 5 and i == 1 and len(outf[0]) == 3:     # 3-5-2: الأطراف أظهرة
                    pos = 'DF' if end else 'MD'
                elif len(ps) == 3 and i == len(outf) - 2 and len(outf[-1]) == 1:
                    pos = 'FW' if end else 'MD'
                else:
                    pos = 'MD'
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

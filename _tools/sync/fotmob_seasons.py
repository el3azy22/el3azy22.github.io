"""مكان كل لاعب بالضبط في تشكيلات البداية من FotMob لكل المواسم (قرار 6 ديسمبر: رسم خطوط الرابطة مب دقيق للمراكز).
الكاش: _tools/sync/fm_lineups_<موسم>.json = {مباراة: [[رقم اللاعب في FotMob، positionId], ...]} (المباريات اللي خلصت ما تتغير).
المخرج: _tools/sync/fm_pos.json = {موسم: {معرّف لاعبنا: {الدور: عدد}}}، والمطابقة برقم FotMob من fotmob_career.json وتشكيلات هالموسم."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'khamsa'))
from fotmob import page, LEAGUE
HERE = os.path.dirname(os.path.abspath(__file__))
SEASONS = ['2023-2024', '2024-2025', '2025-2026', '2026-2027']


def season_lineups(season):
    path = f'{HERE}/fm_lineups_{season}.json'
    cache = json.load(open(path, encoding='utf8')) if os.path.exists(path) else {}
    d = page(f'https://www.fotmob.com/leagues/{LEAGUE}/fixtures/pro-league?season={season}')
    todo = [m for m in (d.get('fixtures') or {}).get('allMatches') or [] if (m.get('status') or {}).get('finished') and str(m['id']) not in cache]

    def one(m):
        for _ in range(3):
            try:
                md = page(f"https://www.fotmob.com/match/{m['id']}")   # رابط المباراة برقمها (رابط pageUrl بدون الرقم يفتح آخر مواجهة بين الناديين)
                if str((md.get('general') or {}).get('matchId')) != str(m['id']):
                    continue
                lu = (md.get('content') or {}).get('lineup') or {}
                rows = [[p.get('id'), p.get('positionId')] for side in ('homeTeam', 'awayTeam') for p in ((lu.get(side) or {}).get('starters') or [])]
                return str(m['id']), rows if len(rows) >= 20 else None
            except Exception:
                pass
        return str(m['id']), None
    with ThreadPoolExecutor(6) as ex:
        for mid, rows in ex.map(one, todo):
            if rows:
                cache[mid] = rows
    json.dump(cache, open(path, 'w', encoding='utf8'), separators=(',', ':'))
    print(season, 'matches', len(cache), 'missing', sum(1 for m in todo if str(m['id']) not in cache))
    return cache


def main():
    sys.path.insert(0, HERE)
    from season_pos import role
    car = json.load(open(f'{HERE}/fotmob_career.json', encoding='utf8'))
    fm2pid = {str(v['fm']): k for k, v in car.items() if v.get('fm')}
    # اللي ما عنده صفحة مسيرة: رقم FotMob من تشكيلات هالموسم (نفس النادي ونفس رقم القميص)
    data = json.load(open(f'{HERE}/../../mano/data.json', encoding='utf8'))
    byno = {(x['c'], str(x.get('no'))): x['id'] for x in data['players']}
    sl = f'{HERE}/season_lineups.json'
    for rows in (json.load(open(sl, encoding='utf8')) if os.path.exists(sl) else {}).values():
        for club, no, name, fid, pos in rows:
            pid = byno.get((club, str(no)))
            if fid and pid and str(fid) not in fm2pid and pid not in fm2pid.values():
                fm2pid[str(fid)] = pid
    out = {}
    for s in SEASONS:
        try:
            lu = season_lineups(s)
        except Exception as e:
            print('skip', s, e)
            lu = json.load(open(f'{HERE}/fm_lineups_{s}.json')) if os.path.exists(f'{HERE}/fm_lineups_{s}.json') else {}
        o = out.setdefault(s, {})
        for rows in lu.values():
            for fid, pos in rows:
                pid = fm2pid.get(str(fid)); r = role(pos)
                if pid and r and r[0] != 'GK':
                    o.setdefault(pid, {})[r[1]] = o.setdefault(pid, {}).get(r[1], 0) + 1
        print(s, 'players', len(o))
    if all(len(out.get(s, {})) >= 100 for s in SEASONS):
        json.dump(out, open(f'{HERE}/fm_pos.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)


if __name__ == '__main__':
    main()

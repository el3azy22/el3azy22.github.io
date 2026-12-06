"""مركز اللاعب هالموسم (قرار إبراهيم 27 نوفمبر): من تشكيلات البداية في مباريات دوري أدنوك المنتهية.
لكل لاعب: كم مرة بدا في كل خط (GK/DF/MD/FW) وفي كل دور تفصيلي (ظهير أيمن، جناح أيسر...).
المخرج: _tools/sync/season_pos.json {pid: {"n": عدد مرات البداية, "cat": {...}, "role": {...}}}
الكاش: _tools/sync/season_lineups.json (تشكيلات المباريات اللي خلصت ما تتغير، فما نعيد تحميلها).
الجناح = هجوم (قرار إبراهيم).
"""
import json, os, sys, difflib, unicodedata, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'khamsa'))
from fotmob import page, TEAM, LEAGUE   # صفحات FotMob (واجهة api/data صارت ترد 401، 3 ديسمبر)

R = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
CACHE = f'{R}/_tools/sync/season_lineups.json'
OUT = f'{R}/_tools/sync/season_pos.json'


def role(pid):
    """positionId من FotMob: العشرات = الخط، الآحاد = الجهة (2 يمين، 8 يسار)."""
    if pid is None:
        return None
    if pid == 11:
        return 'GK', 'gk'
    row, side = pid // 10, pid % 10
    # الآحاد: صف من 4 = 2،4،6،8 (2 و8 على الأطراف) · صف من 3 = 3،5،7 · الأظهرة الجناحية 1 و9.
    # صف من 3 في الدفاع (33/35/37) = قلوب دفاع، وفي الوسط (73/75/77) = لاعبين وسط؛ أطرافه بس في الهجوم (83/87، 103/107) أجنحة.
    # (درس 29 نوفمبر: بلاسيوس 77 في 3-5-2 = وسط أيسر مب جناح)
    wide = side in (1, 2, 8, 9) or (side in (3, 7) and row >= 8)
    s = ('r' if side <= 3 else 'l') if wide else 'c'
    if row <= 4:
        return 'DF', {'r': 'rb', 'l': 'lb', 'c': 'cb'}[s]
    if row == 5:
        return ('DF', 'rwb' if s == 'r' else 'lwb') if s != 'c' else ('MD', 'dm')
    if row == 6:
        return 'MD', 'dm' if s == 'c' else ('rm' if s == 'r' else 'lm')
    if row == 7:
        return ('MD', 'cm') if s == 'c' else ('FW', 'rw' if s == 'r' else 'lw')
    if row == 8:   # صانع الألعاب (85 في 4-2-3-1) = خط الهجوم، ووسط صف من 4 (84/86 في 4-1-4-1) = ارتكاز وسط (قرار إبراهيم 6 ديسمبر)
        if s == 'c':
            return ('FW', 'am') if side == 5 else ('MD', 'cm')
        return ('FW', 'rw' if s == 'r' else 'lw')
    return ('FW', 'st') if s == 'c' else ('FW', 'rw' if s == 'r' else 'lw')


def nrm(s):
    s = unicodedata.normalize('NFD', s or '').lower()
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return re.sub(r'[^a-z ]', ' ', s).split()


def sim(a, b):
    ta, tb = nrm(a), nrm(b)
    if not ta or not tb:
        return 0
    return max(difflib.SequenceMatcher(None, x, y).ratio() for x in ta for y in tb if len(x) > 2 and len(y) > 2) if any(len(x) > 2 for x in ta) and any(len(y) > 2 for y in tb) else 0


def lineups():
    cache = json.load(open(CACHE, encoding='utf8')) if os.path.exists(CACHE) else {}
    d = page(f'https://www.fotmob.com/leagues/{LEAGUE}/fixtures/pro-league')
    for m in (d.get('fixtures') or {}).get('allMatches') or []:
        if not (m.get('status') or {}).get('finished') or str(m['id']) in cache:
            continue
        try:
            md = page(f"https://www.fotmob.com/match/{m['id']}")   # برقم المباراة (pageUrl بدون الرقم يفتح آخر مواجهة بين الناديين)
            lu = (md.get('content') or {}).get('lineup') or {}
            rows = []
            for side in ('homeTeam', 'awayTeam'):
                t = lu.get(side) or {}
                club = TEAM.get(str(t.get('id')))
                for p in t.get('starters') or []:
                    rows.append([club, p.get('shirtNumber'), p.get('name'), p.get('id'), p.get('positionId')])
            if len(rows) >= 20:
                cache[str(m['id'])] = rows
        except Exception as e:
            print('skip', m['id'], e)
    json.dump(cache, open(CACHE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return cache


PREV_SEASON = '2025-2026'
PREV_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prev_lineups.json')
PREV_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prev_pos.json')


def lineups_prev():
    """تشكيلات البداية للموسم اللي طاف (قرار 4 ديسمبر: اللاعب المعروف مركزه من الموسم اللي طاف). تنسحب مرة وحدة وتنحفظ."""
    cache = json.load(open(PREV_CACHE, encoding='utf8')) if os.path.exists(PREV_CACHE) else {}
    if len(cache) >= 170:
        return cache
    d = page(f'https://www.fotmob.com/leagues/{LEAGUE}/fixtures/pro-league?season={PREV_SEASON}')
    for m in (d.get('fixtures') or {}).get('allMatches') or []:
        if not (m.get('status') or {}).get('finished') or str(m['id']) in cache:
            continue
        try:
            md = page(f"https://www.fotmob.com/match/{m['id']}")   # برقم المباراة (pageUrl بدون الرقم يفتح آخر مواجهة بين الناديين)
            lu = (md.get('content') or {}).get('lineup') or {}
            rows = []
            for side in ('homeTeam', 'awayTeam'):
                t = lu.get(side) or {}
                for p in t.get('starters') or []:
                    rows.append([TEAM.get(str(t.get('id'))), p.get('shirtNumber'), p.get('name'), p.get('id'), p.get('positionId')])
            if len(rows) >= 20:
                cache[str(m['id'])] = rows
        except Exception as e:
            print('skip', m['id'], e)
    json.dump(cache, open(PREV_CACHE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return cache


# أسماء غلط في تشكيلات المصدر ← لاعبنا الصح (قرار إبراهيم 2 ديسمبر: «خالد علي البلوشي» #13 في حتا = عبدالله البلوشي)
FIX = {('hatta', 'Khaled Ali Al Baloushi'): 'abdulla-abbas-ibrahim-salem-al-balooshi'}


def main():
    data = json.load(open(f'{R}/mano/data.json', encoding='utf8'))
    alias = json.load(open(f'{R}/mano/aliases.json', encoding='utf8')) if os.path.exists(f'{R}/mano/aliases.json') else {}
    by_club = {}
    for p in data['players']:
        by_club.setdefault(p['c'], []).append(p)

    def names(p):
        out = [p.get('e') or '']
        a = alias.get(p['id'])
        if isinstance(a, list):
            out += [x for x in a if re.search('[A-Za-z]', x)]
        elif isinstance(a, str) and re.search('[A-Za-z]', a):
            out.append(a)
        return out

    def toks(p):
        """كلمات اسم لاعبنا: الاسم الإنجليزي + الاسم الكامل في المعرّف + الأسماء المعروفة."""
        out = set()
        for x in names(p) + [p['id'].replace('-', ' ')]:
            out |= {t for t in nrm(x) if len(t) > 2}
        return out

    def tm(t, ct, r=0.7):
        return any(difflib.SequenceMatcher(None, t, c).ratio() >= r or (r < 0.8 and len(t) >= 5 and len(c) >= 4 and t[:4] == c[:4]) for c in ct)

    def match(club, no, name, strict=False):
        """مطابقة صارمة بنفس النادي:
        - نفس الرقم + الاسم الأول يطابق (أو الاسم الوحيد مثل «ماركينيو»)
        - أو بدون رقم: كل كلمات الاسم تطابق ولاعب واحد بس."""
        ps = by_club.get(club) or []
        if (club, name) in FIX:
            return next((p for p in ps if p['id'] == FIX[(club, name)]), None)
        ft = [t for t in nrm(name) if len(t) > 2]
        if not ft:
            return None
        for p in ps:
            if no is not None and str(p.get('no')) == str(no) and tm(ft[0], toks(p)):
                return p
        if strict:
            return None
        full = [p for p in ps if len(ft) >= 2 and all(tm(t, toks(p), 0.85) for t in ft) and tm(ft[-1], toks(p), 0.9)]   # اسم العايلة لازم يطابق بقوة
        return full[0] if len(full) == 1 else None

    out, miss = {}, 0
    for mid, rows in lineups().items():
        for club, no, name, fmid, pos in rows:
            r = role(pos)
            p = match(club, no, name) if club and r else None
            if not p:
                miss += 1
                continue
            o = out.setdefault(p['id'], {'n': 0, 'cat': {}, 'role': {}})
            o['n'] += 1
            o['cat'][r[0]] = o['cat'].get(r[0], 0) + 1
            o['role'][r[1]] = o['role'].get(r[1], 0) + 1
    print('players', len(out), 'unmatched starts', miss)
    if len(out) < 150:
        print('too few, keep old file')
        return
    json.dump(out, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)

    # الموسم اللي طاف: نطابق برقم FotMob للاعب (من مباريات هالموسم)، وإذا ما لقيناه بنفس النادي والاسم
    fm = {}
    for rows in lineups().values():
        for club, no, name, fmid, pos in rows:
            p = match(club, no, name) if club else None
            if p and fmid:
                fm[fmid] = p
    try:
        prev = lineups_prev()
    except Exception as e:
        print('prev season fail', e); return
    po, pm = {}, 0
    for rows in prev.values():
        for club, no, name, fmid, pos in rows:
            r = role(pos)
            p = fm.get(fmid) or (match(club, no, name, True) if club and r else None)   # نفس الرقم والاسم بس: بدون رقم كان يطابق لاعب ثاني بنفس الاسم (سلطان الزعابي #24 الظهير ≠ سلطان عمر #55 الحارس)
            if not (p and r):
                pm += 1
                continue
            o = po.setdefault(p['id'], {'n': 0, 'cat': {}, 'role': {}})
            o['n'] += 1
            o['cat'][r[0]] = o['cat'].get(r[0], 0) + 1
            o['role'][r[1]] = o['role'].get(r[1], 0) + 1
    print('prev players', len(po), 'unmatched', pm)
    if len(po) >= 80:
        json.dump(po, open(PREV_OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == '__main__':
    main()

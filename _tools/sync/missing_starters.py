"""لاعبين بدوا مباريات في الدوري هالموسم ومب في قائمة الفريق في موقع الدوري (قرار إبراهيم 2 ديسمبر).
مثل جونيور فليمينغز (خورفكان) وسيمون بانزا (الجزيرة): صفحة الفريق في موقع الدوري ناقصتهم، بس عندهم صفحة لاعب.
نلقى صفحتهم من اسمهم في التشكيلة (أو اسمهم الكامل في الاتحاد لنفس النادي)، ونتأكد من الرقم، ونضيفهم
لـ mano/data.json و tashkila/squads.json بنفس بيانات باقي اللاعبين، ونحفظهم في lineup_only.json عشان المزامنة ما تشيلهم.
المركز يحسبه apply_position_fixes.py بنفس القاعدة (قرار ← هالموسم ← المسيرة ← التسجيل).
تشغيل: بعد season_pos.py وقبل sync.py.  python3 _tools/sync/missing_starters.py
"""
import io, json, os, re, sys, textwrap, unicodedata, urllib.request
from collections import Counter

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync as S
import season_pos as SP

CUR = 'adnoc-pro-league-5'   # صفحات اللاعبين في موسم 2026/2027
ONLY = os.path.join(R, '_tools', 'sync', 'lineup_only.json')
POS4 = {'GK': 'GK', 'DF': 'DEF', 'MD': 'MID', 'FW': 'FWD'}


def slug(x):
    for a, b in (('ø', 'o'), ('Ø', 'O'), ('æ', 'ae'), ('ß', 'ss'), ('ł', 'l'), ('đ', 'd')):
        x = x.replace(a, b)
    x = unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', x).strip('-')


# لاعبين صفحتهم في موقع الدوري باسم ما نقدر نوصله من التشكيلة (قرار إبراهيم 2 ديسمبر)
SLUGS = {}
# أسماء في التشكيلات ما نضيفها (قرار إبراهيم 2 ديسمبر: خالد علي البلوشي مب مسجل في الفريق الأول لحتا، والاسم في المصدر غلط)
SKIP = {('hatta', 'Khaled Ali Al Baloushi')}


def page(sl, lang):
    for comp in (CUR, 'adnoc-pro-league-4'):   # لو ما له صفحة هالموسم (مثل خالد علي البلوشي): صفحته في الموسم اللي قبل
        r = page1(sl, lang, comp)
        if r:
            r['old'] = comp != CUR
            return r
    return None


def page1(sl, lang, comp):
    try:
        h = S.fetch(f'https://uaeproleague.ae/{lang}/player/{sl}/{comp}').decode('utf8', 'replace')
    except Exception:
        return None
    h = re.sub(r'\s+', ' ', h)
    m = re.search(r'player-hero__player-position">(.*?)</span>.*?/flags/([A-Z]{2})\.png.*?country-name">(.*?)</span>.*?player-hero__name">(.*?)</h1>'
                  r'.*?player-hero__status">(.*?)</span>.*?(?:Age|العمر):?</strong>\s*(\d*).*?(?:Position|المركز)\s*:?\s*<strong>(.*?)</strong>', h)
    if not m:
        return None
    no, fl, nat, nm, st, age, pos = [x.strip() for x in m.groups()]
    img = re.search(r'player-hero__img-round"> <img src="([^"]+)"', h)
    return dict(no=no, flag=fl, nat=nat, name=nm, status=st, age=age, pos=pos, img=img.group(1) if img else '')


def matcher(md):
    """نفس مطابقة season_pos.py (عشان نعرف منو برا القائمة بالضبط)."""
    src = open(os.path.join(R, '_tools', 'sync', 'season_pos.py'), encoding='utf8').read()
    alias = json.load(open(os.path.join(R, 'mano', 'aliases.json'), encoding='utf8'))
    by = {}
    for p in md['players']:
        by.setdefault(p['c'], []).append(p)
    g = {**SP.__dict__, 'alias': alias, 'by_club': by, 're': re}
    exec(textwrap.dedent(src[src.index('    def names(p):'):src.index('    out, miss = {}, 0')]), g)
    return g['match']


def main():
    md = json.load(open(os.path.join(R, 'mano', 'data.json'), encoding='utf8'))
    tk = json.load(open(os.path.join(R, 'tashkila', 'squads.json'), encoding='utf8'))
    L = json.load(open(os.path.join(R, '_tools', 'sync', 'season_lineups.json'), encoding='utf8'))
    only = json.load(open(ONLY, encoding='utf8')) if os.path.exists(ONLY) else []
    match = matcher(md)
    have = {p['id'] for p in md['players']}
    miss, nos = Counter(), {}
    for rows in L.values():
        for club, no, name, fmid, pos in rows:
            if club and SP.role(pos) and not match(club, no, name):
                miss[(club, name)] += 1
                nos[(club, name)] = no
    fa = {}
    added, unresolved = [], []
    for (club, name), n in miss.most_common():
        if (club, name) in SKIP:
            continue
        no = str(nos[(club, name)] or '')
        cands = [slug(name)]
        if club not in fa:
            try:
                fa[club] = json.loads(S.fetch(f'https://www.uaefa.ae/api/players?club_id={S.FA_CLUB[club]}&lang=en')).get('players', [])
            except Exception:
                fa[club] = []
        last = slug(name).split('-')[-1]
        cands += [slug(p['name']) for p in fa[club] if last and last in slug(p['name'] + ' ' + p['shortname']).split('-')]
        cands += [slug(p['name']) for p in fa[club] if no and str(p.get('jersey_no') or '') == no]   # نفس الرقم في الاتحاد (الحسيني = Elhousseini)
        if (club, name) in SLUGS:
            cands.insert(0, SLUGS[(club, name)])
        got = None
        for sl in dict.fromkeys(cands):
            if sl in have:
                got = 'have'; break
            en = page(sl, 'en')
            if en and ((club, name) in SLUGS or (not no or en['no'] == no or en['old']) and (last in slug(en['name']).split('-') or en['no'] == no)):
                got = (sl, en); break
        if got == 'have':
            continue
        if not got:
            unresolved.append(f'{name} ({club} #{no}, {n} مباريات أساسي)')
            continue
        sl, en = got
        ar = page(sl, 'ar') or {}
        na = S.clean_ar(ar.get('name') or '') or S.clean_en(en['name'])
        nat = S.NATFIX.get(ar.get('nat'), S.NATFIX.get(en['nat'], ar.get('nat') or en['nat']))
        pos = en['pos'] if en['pos'] in POS4 else 'MD'
        nn = int(no) if en['old'] and no.isdigit() else (int(en['no']) if en['no'].isdigit() else None)   # صفحة موسم قديم: الرقم من التشكيلة
        m = dict(id=sl, n=na, e=S.clean_en(en['name']), c=club, p=pos, pr=pos, nat=nat, f=en['flag'], a=int(en['age']) if en['age'] else None,
                 no=nn, ap=n, gl=0, st=S.ST.get(en['status'], ''))
        f = os.path.join(S.PH, sl + '.webp')
        if os.path.exists(f):
            m['ph'] = 1
        elif en['img'] and 'dummy' not in en['img']:
            try:
                from PIL import Image
                Image.open(io.BytesIO(S.fetch(en['img']))).convert('RGBA').resize((240, 240), Image.LANCZOS).save(f, 'WEBP', quality=82)
                m['ph'] = 1
            except Exception as ex:
                print('   صورة ما نزلت:', na, ex)
        md['players'].append(m); have.add(sl)
        c = next((c for c in tk['clubs'] if c['id'] == S.TK_ID.get(club, club)), None)
        if c is not None and nn is not None and not any(e[5] == sl for e in c['p']):
            c['p'].append([nn, na, POS4[pos], '', 0, sl, na])
        if sl not in only:
            only.append(sl)
        added.append(f'{na} ({club} #{nn})')
    json.dump(md, open(os.path.join(R, 'mano', 'data.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(tk, open(os.path.join(R, 'tashkila', 'squads.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(sorted(only), open(ONLY, 'w', encoding='utf8'), ensure_ascii=False)
    print('انضافوا:', len(added), *added, sep='\n   ')
    if unresolved:
        print('ما لقينا صفحتهم في موقع الدوري (نشيكهم يدوي):', *unresolved, sep='\n   ')


if __name__ == '__main__':
    main()

"""مسيرة اللاعب في FotMob: المراكز اللي لعبها في كل مسيرته (عدد المباريات في كل مركز) — قرار إبراهيم 4 ديسمبر.
المطابقة: نفس النادي + نفس رقم القميص + الاسم يشبه (مثل fotmob_roles.py).
الناتج fotmob_career.json = {معرّف لاعبنا: {"fm": رقم FotMob, "main": المركز الأساسي, "n": {DF: عدد، MD: عدد، ...}}}.
الأجنحة (RW/LW) والمهاجمين وصانع الألعاب (AM) = FW · الظهير والجناح الدفاعي = DF · الوسط بكل أنواعه (ومنها RM/LM) = MD."""
import json, os, re, sys, difflib, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'khamsa'))
import fotmob as FM
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fotmob_career.json')
G = {'keeper': 'GK', 'centerback': 'DF', 'rightback': 'DF', 'leftback': 'DF', 'rightwingback': 'DF', 'leftwingback': 'DF',
     'defensivemidfielder': 'MD', 'centermidfielder': 'MD', 'rightmidfielder': 'MD', 'leftmidfielder': 'MD',
     'centerattackingmidfielder': 'FW', 'rightwinger': 'FW', 'leftwinger': 'FW', 'striker': 'FW', 'centerforward': 'FW'}


def nrm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return [t for t in re.split(r'[^a-z]+', s) if len(t) > 2]


def grp(k):
    k = (k or '').replace('_short', '')
    if k in G: return G[k]
    if 'keeper' in k: return 'GK'
    if 'back' in k: return 'DF'
    if 'wing' in k or 'striker' in k or 'forward' in k: return 'FW'
    if 'mid' in k: return 'MD'
    return None


def career(fid):
    d = FM.page(f'https://www.fotmob.com/players/{fid}/x')['data']
    pd = d.get('positionDescription') or {}
    n, main = {}, None
    for x in pd.get('positions') or []:
        g = grp((x.get('strPos') or {}).get('key'))
        if not g: continue
        n[g] = n.get(g, 0) + (x.get('occurences') or 0)
        if x.get('isMainPosition'): main = g
    if not main: main = grp((pd.get('primaryPosition') or {}).get('key'))
    return {'fm': fid, 'main': main, 'n': n}


def main():
    data = json.load(open(f'{R}/mano/data.json', encoding='utf8'))
    ids = {}
    for tid, club in FM.TEAM.items():
        try:
            s = urllib.request.urlopen(urllib.request.Request(f'https://www.fotmob.com/teams/{tid}/squad/x', headers={'User-Agent': FM.UA}), timeout=40).read().decode()
        except Exception as e:
            print('skip', club, e); continue
        sq = {}
        for fid, nm, no in re.findall(r'\{"id":(\d+),"name":"([^"]+)","shirtNumber":(\d+)', s):
            sq.setdefault(no, []).append((fid, nm))
        for p in data['players']:
            if p['c'] != club: continue
            mine = set(nrm((p.get('e') or '') + ' ' + p['id'].replace('-', ' ')))
            for fid, nm in sq.get(str(p.get('no')), []):
                if any(difflib.SequenceMatcher(None, t, m).ratio() >= .8 for t in nrm(nm) for m in mine):
                    ids[p['id']] = fid; break
    out = {}
    def one(kv):
        try: return kv[0], career(kv[1])
        except Exception as e: return kv[0], None
    with ThreadPoolExecutor(6) as ex:
        for pid, c in ex.map(one, ids.items()):
            if c: out[pid] = c
    print('fotmob career', len(ids), len(out))
    if len(out) >= 150:
        json.dump(out, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == '__main__':
    main()

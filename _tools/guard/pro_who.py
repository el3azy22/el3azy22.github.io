"""فحص مؤقت: كم مشجع طلع له لاعب معيّن في تحدي الخبير (اليوم PRO_DAY، اللاعب PRO_ID). أعداد بس.
الفايز = آخر تخمين له هو اللاعب. اللي خسر: نستنتج لاعبه من تخميناته (كل تخمين يطابق ألوان التخمينات اللي قبله)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_fix as F
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = json.load(open(os.path.join(R, 'mano', 'data.json'), encoding='utf8'))
B = {p['id']: p for p in d['players']}
EM = {'ain': 'AD', 'wahda': 'AD', 'jazira': 'AD', 'baniyas': 'AD', 'dhafra': 'AD', 'wasl': 'DU', 'shababahli': 'DU', 'nasr': 'DU', 'hatta': 'DU', 'united': 'DU', 'sharjah': 'SH', 'khorfakkan': 'SH', 'kalba': 'SH', 'ajman': 'AJ'}
OR = {'GK': 0, 'DF': 1, 'MD': 2, 'FW': 3}
def fb(g, x):
    g, x = B.get(g), B.get(x)
    if not g or not x: return None
    sg = lambda a, b: (a > b) - (a < b)
    return (g['c'] == x['c'] and 'g' or (EM.get(g['c']) == EM.get(x['c']) and 'y' or 'x'),
            g['p'] == x['p'] and 'g' or (g['p'] == x.get('p2') and 'y' or 'x'), sg(OR.get(x['p'], 0), OR.get(g['p'], 0)),
            g.get('nat') == x.get('nat'),
            (g.get('a') == x.get('a') and 'g' or (abs((g.get('a') or 0) - (x.get('a') or 0)) <= 2 and 'y' or 'x')), sg(x.get('a') or 0, g.get('a') or 0),
            (g.get('no') == x.get('no') and 'g' or (abs((g.get('no') or 0) - (x.get('no') or 0)) <= 3 and 'y' or 'x')), sg(x.get('no') or 0, g.get('no') or 0))
def score(h, x):
    F_ = [fb(g, x) for g in h]
    return sum(1 for j in range(1, len(h)) if all(fb(h[i], h[j]) == F_[i] for i in range(j)))
day, pid = os.environ['PRO_DAY'], os.environ['PRO_ID']
P = F.req('GET', f'p/{day}/pro', F.G.hdrs()) or {}
pool = list(set(d.get('pool') or []) | {pid})
win = lose = sure = likely = tied = 0
for u, r in P.items():
    h = [x for x in (r or {}).get('h') or [] if x]
    if (r or {}).get('g'):
        win += 1
        if h and h[-1] == pid: sure += 1
        continue
    lose += 1
    print('  خسر: تخمينات', len(h), '· من الجزيرة', sum(1 for g in h if (B.get(g) or {}).get('c') == 'jazira'), '· أفضل مرشح يطابق', max(score(h, x) for x in pool) if len(h) > 1 else '-', '· لارتي يطابق', score(h, pid) if len(h) > 1 else '-')
    if len(h) < 6: continue
    sc = {x: score(h, x) for x in pool}
    best = max(sc.values()); top = [x for x, v in sc.items() if v == best]
    if pid in top and len(top) == 1: likely += 1
    elif pid in top: tied += 1
print(f'اليوم {day}: لعبوا {len(P)} (فازوا {win}، خسروا {lose}) · فازوا وهو لاعبهم: {sure} · خسروا وعلى الأغلب هو لاعبهم: {likely} · ممكن (مع غيره): {tied}')

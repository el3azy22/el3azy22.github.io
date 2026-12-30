"""ترتيب دوري أدنوك وروزنامة الدوري (قرار إبراهيم 28 ديسمبر): يسحب مباريات الموسم كلها ويحسب الترتيب.

التشغيل من جذر المستودع: python3 _tools/league/build.py   (أو SRC=ملف.json للتجربة بدون نت)
يشتغل في GitHub Actions مع «قيّم اللاعبين» (rate.yml).

الناتج league/data.json:
  fx  كل المباريات: [id, الجولة, الموعد ms, المستضيف, الضيف, الملعب, [أهداف المستضيف, أهداف الضيف] لو خلصت]
  tab الترتيب: [النادي, لعب, فاز, تعادل, خسر, له, عليه, الفارق, النقاط]
كسر التعادل في النقاط (لائحة الرابطة): نقاط المواجهات المباشرة ← فارقها ← أهدافها ← فارق الأهداف العام ← الأهداف العامة.
"""
import json, os, re, time, urllib.request
from datetime import datetime, timedelta, timezone
from itertools import groupby

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
API = 'https://www.uaefa.ae/api/matches?lang=ar&competition_id=' + os.environ.get('COMP', '2571')
CLUB = {'4': 'nasr', '12': 'kalba', '8': 'wahda', '21': 'ajman', '31': 'dhafra', '3': 'sharjah', '2': 'wasl',
        '464': 'united', '11': 'khorfakkan', '6': 'shababahli', '20': 'hatta', '9': 'jazira', '5': 'baniyas', '1': 'ain'}
UAE = timezone(timedelta(hours=4))


def load():
    if os.environ.get('SRC'):
        return json.load(open(os.environ['SRC']))
    for k in range(3):
        try:
            req = urllib.request.Request(API, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
            return json.loads(urllib.request.urlopen(req, timeout=40).read().decode())
        except Exception:
            if k == 2:
                raise
            time.sleep(4)


def ms(t):
    y, mo, d, h, mi, ap = re.match(r'(\d+)-(\d+)-(\d+) (\d+):(\d+) (ص|م)', t).groups()
    h = int(h) % 12 + (12 if ap == 'م' else 0)
    return int(datetime(int(y), int(mo), int(d), h, int(mi), tzinfo=UAE).timestamp() * 1000)


def main():
    items = load()['matches'][0]['items']
    fx = []
    for it in items:
        h, a = CLUB.get(it['club1_id']), CLUB.get(it.get('club2_ld') or it.get('club2_id'))
        if not h or not a:
            continue
        f = [int(it['match_id']), int(it['week_no']), ms(it['time']), h, a, it.get('playground_shortname') or '']
        if it['status_id'] == '6' and it['team1_score'] != '':
            f.append([int(it['team1_score']), int(it['team2_score'])])
        fx.append(f)
    fx.sort(key=lambda f: (f[2], f[0]))
    T = {c: [0] * 8 for c in CLUB.values()}   # لعب فاز تعادل خسر له عليه الفارق النقاط
    for f in fx:
        if len(f) < 7:
            continue
        for c, x, y in ((f[3], f[6][0], f[6][1]), (f[4], f[6][1], f[6][0])):
            r = T[c]; r[0] += 1; r[4] += x; r[5] += y
            if x > y: r[1] += 1; r[7] += 3
            elif x == y: r[2] += 1; r[7] += 1
            else: r[3] += 1
    for r in T.values():
        r[6] = r[4] - r[5]

    def h2h(g):
        m = {c: [0, 0, 0] for c in g}
        for f in fx:
            if len(f) > 6 and f[3] in g and f[4] in g:
                for c, x, y in ((f[3], f[6][0], f[6][1]), (f[4], f[6][1], f[6][0])):
                    m[c][0] += 3 if x > y else 1 if x == y else 0; m[c][1] += x - y; m[c][2] += x
        return m
    order = []
    for _, g in groupby(sorted(T, key=lambda c: -T[c][7]), key=lambda c: T[c][7]):
        g = list(g); m = h2h(g)
        order += sorted(g, key=lambda c: (-m[c][0], -m[c][1], -m[c][2], -T[c][6], -T[c][4]))
    out = {'u': datetime.now(UAE).strftime('%Y-%m-%d %H:%M'), 'fx': fx, 'tab': [[c] + T[c] for c in order]}
    os.makedirs(os.path.join(ROOT, 'league'), exist_ok=True)
    s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    p = os.path.join(ROOT, 'league', 'data.json')
    old = open(p).read() if os.path.exists(p) else ''
    if re.sub(r'"u":"[^"]*",', '', old) != re.sub(r'"u":"[^"]*",', '', s):
        open(p, 'w').write(s)
        print('league: كتبت', len(fx), 'مباراة')
    else:
        print('league: ما تغير شي')


if __name__ == '__main__':
    main()

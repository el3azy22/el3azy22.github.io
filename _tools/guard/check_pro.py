"""فحص (قراءة بس): «تحدي الخبير» أيام 15–17 للاعبين اللي انشالوا 3 ديسمبر (طلعوا من أنديتهم).
السر ما ينحفظ في السيرفر، فنشوف تخمينات المشجع (h) ونتيجته (g). السجل: المعرّف المختصر (موجود أصلاً في fans/data.json) وأسامي لاعبين بس."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import heal as H
R = os.path.join(os.path.dirname(__file__), '..', '..')
GONE = {'mohamad-baker-ali-el-housseini', 'simon-bokote-banza', 'regi-lushkja', 'marius-hoibraten'}
WHO = os.environ.get('WHO', 'reKZQf556nhg')
info, cr = H.creds(); h = {'Authorization': 'Bearer ' + cr.token}
P = json.load(open(os.path.join(R, 'mano', 'data.json'), encoding='utf8'))['players']
old = json.loads(os.popen('git show 8bf7bb34:mano/data.json').read())['players']
N = {p['id']: f"{p['n']} ({p['c']})" for p in old + P}
for d in (15, 16, 17):
    v = H.req(f'{H.DB}/p/{d}/pro.json', h=h) or {}
    lost = sum(1 for x in v.values() if not (x or {}).get('g'))
    tail_g = sum(1 for x in v.values() if any(g in GONE for g in ((x or {}).get('h') or [])))
    print(f'يوم {d}: لعبوا {len(v)} · خسروا {lost} · خمّنوا لاعب من اللي طلعوا {tail_g}')
    for u, x in v.items():
        if u.startswith(WHO):
            hh = x.get('h') or []
            if isinstance(hh, dict): hh = [hh[k] for k in sorted(hh)]
            print(f'  {WHO}: g={x.get("g")} sec={x.get("sec")} تخمينات=', ' ← '.join(N.get(i, i) for i in hh))

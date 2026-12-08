"""شبكة الدوري: أجوبة ناقصة بسبب بيانات غلط (مثل أهداف محمود داوود، 8 ديسمبر).
يفحص كل شبكة من يوم انطلاقها لين اليوم: أي لاعب صار يحقق شرط الخانة وما كان في أجوبتها.
ويعد كم اختيار للمشجعين (من التسع الأولى) كان غلط وصار صح. السجل أعداد بس، بدون أي معرّف.
APPLY=1 يضيف الأجوبة الناقصة في gq (إضافة بس، ما نشيل أحد)."""
import json, os, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, '_tools', 'grid'))
import build as G

DB = 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'


def req(method, path, h, body=None):
    r = urllib.request.Request(f'{DB}/{path}.json', method=method, headers=h,
                               data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(r, timeout=40) as x:
        return json.loads(x.read() or b'null')


def main():
    h = G.hdrs()
    P = G.players()
    C = G.catalog(P)
    start = G.GRID_START or 1
    total = 0
    for d in range(start, G.today() + 1):
        g = req('GET', f'gq/{d}', h)
        if not g:
            continue
        g2 = G.add_answers(g, P)
        if g2 == g:
            continue
        new = {k: set(g2['a'][k]) - set(g['a'][k]) for k in g2['a'] if set(g2['a'][k]) != set(g['a'][k])}
        gp = req('GET', f'gp/{d}', h) or {}
        n_pick, n_fan = 0, 0
        for u, x in gp.items():
            a = (x or {}).get('a') or {}
            L = [y for y in a if y] if isinstance(a, list) else [a[k] for k in sorted(a, key=int) if a[k]]
            hit = sum(1 for y in L[:9] if (y or {}).get('k') in new and (y or {}).get('p') in new[y['k']])
            n_pick += hit
            n_fan += 1 if hit else 0
        total += n_pick
        print(f'اليوم {d}: خانات {len(new)} · لاعبين انضافوا {sum(len(v) for v in new.values())} · اختيارات صارت صح {n_pick} · مشجعين {n_fan}')
        if os.environ.get('APPLY') == '1':
            req('PATCH', f'gq/{d}/a', h, {k: g2['a'][k] for k in new})
            back = req('GET', f'gq/{d}/a', h)
            assert all(set(back[k]) >= set(g2['a'][k]) for k in new), 'ما انكتب'
            print(f'  gq/{d} ✓')
    print('المجموع: اختيارات صارت صح', total)


if __name__ == '__main__':
    main()

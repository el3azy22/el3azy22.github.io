"""شبكة الدوري: أجوبة ناقصة بسبب بيانات غلط أو ناقصة (محمود داوود وحامد يحيى، 8 ديسمبر).
لكل شبكة من يوم انطلاقها لين الباجر:
  1) أي لاعب صار يحقق شرط الخانة وما كان في أجوبتها ينضاف (إضافة بس، ما نشيل أحد).
  2) عدادات النسب (gc/gn) تتصحح: الصفحة تزيدها بس لما الاختيار صح في التلفون، فالاختيار اللي صار صح بعدين
     ما كان محسوب، ونسبة «النادر» تطلع غلط. العداد ياخذ عدد الاختيارات الصح الحقيقي من gp لو أكبر (زيادة بس).
السجل أعداد بس، بدون أي معرّف. APPLY=1 يكتب. لو تأثر يوم من أسبوع انقفل في دوري الجماهير ينكتب «أسبوع مقفول».
"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, '_tools', 'grid'))
import build as G

DB = 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'


def req(method, path, h, body=None):
    r = urllib.request.Request(f'{DB}/{path}.json', method=method, headers=h,
                               data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(r, timeout=40) as x:
        return json.loads(x.read() or b'null')


def picks(x):
    a = (x or {}).get('a') or {}
    L = [y for y in a if y] if isinstance(a, list) else [a[k] for k in sorted(a, key=int) if a[k]]
    return L[:9]


def closed_weeks():
    try:
        return set(json.load(open(os.path.join(ROOT, 'fans', 'acc.json'), encoding='utf8')).get('weeks') or [])
    except Exception:
        return set()


def main():
    h = G.hdrs()
    P = G.players()
    apply = os.environ.get('APPLY') == '1'
    closed = closed_weeks()
    start = G.GRID_START or 1
    total = 0
    for d in range(start, G.today() + 2):   # وشبكة الباجر بعد: أجوبتها تكتمل قبل ما تبدا (إضافة بس) — 31 ديسمبر
        g = req('GET', f'gq/{d}', h)
        if not g or not g.get('a'):
            continue
        g2 = G.add_answers(g, P)
        new = {k: set(g2['a'][k]) - set(g['a'][k]) for k in g2['a'] if set(g2['a'][k]) != set(g['a'][k])}
        gp = req('GET', f'gp/{d}', h) or {}
        # كم اختيار صار صح (من التسع الأولى)
        n_pick = n_fan = 0
        for x in gp.values():
            hit = sum(1 for y in picks(x) if (y or {}).get('k') in new and (y or {}).get('p') in new[y['k']])
            n_pick += hit; n_fan += 1 if hit else 0
        # العدادات الحقيقية من الأجوبة بعد الإضافة
        true = {}
        for x in gp.values():
            for y in picks(x):
                k, p = (y or {}).get('k'), (y or {}).get('p')
                if k in g2['a'] and p in g2['a'][k]:
                    true.setdefault(k, {}); true[k][p] = true[k].get(p, 0) + 1
        gc = req('GET', f'gc/{d}', h) or {}
        gn = req('GET', f'gn/{d}', h) or {}
        fix_c = {f'{k}/{p}': v for k, m in true.items() for p, v in m.items() if v > ((gc.get(k) or {}).get(p) or 0)}
        tot = {k: sum(max(v, (gc.get(k) or {}).get(p) or 0) for p, v in m.items()) for k, m in true.items()}
        fix_n = {k: v for k, v in tot.items() if v > (gn.get(k) or 0)}
        if not new and not fix_c and not fix_n:
            continue
        wk = (d - 1) // 7 + 1
        total += n_pick
        print(f'اليوم {d} (الأسبوع {wk}{" · أسبوع مقفول" if wk in closed and n_pick else ""}): '
              f'خانات {len(new)} · لاعبين انضافوا {sum(len(v) for v in new.values())} · اختيارات صارت صح {n_pick} · مشجعين {n_fan}'
              f' · عدادات تصححت {len(fix_c)}')
        if apply:
            if new:
                req('PATCH', f'gq/{d}/a', h, {k: g2['a'][k] for k in new})
            if fix_c:
                req('PATCH', f'gc/{d}', h, fix_c)
            if fix_n:
                req('PATCH', f'gn/{d}', h, fix_n)
            back = req('GET', f'gq/{d}/a', h)
            assert all(set(back[k]) >= set(g2['a'][k]) for k in new), 'ما انكتب'
            print(f'  ✓ انكتب')
    print('المجموع: اختيارات صارت صح', total)


if __name__ == '__main__':
    main()

"""إعادة شبكة اليوم لمشجع (قرار إبراهيم 8 ديسمبر: مشجع انرفض له حامد يحيى ومحمود داوود في شبكة اليوم 22).
يمسح محاولاته (gp/<يوم>/<uid>)، وينقص عدادات النسب (gc/gn) بعدد اختياراته الصح، ويكتب rg/<uid>/<يوم> = true
فالصفحة تمسح الشبكة من تلفونه ويلعبها من جديد. نقاطه في الشبكة لهاليوم تنحسب من اللعبة الجديدة بس.
GRID_REPLAY="<يوم>:<المعرّف كامل>,..." · السجل أعداد بس."""
import json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_fix as F

h = F.G.hdrs()
done = 0
for item in filter(None, os.environ.get('GRID_REPLAY', '').split(',')):
    d, u = item.split(':')
    x = F.req('GET', f'gp/{d}/{u}', h)
    if not x:
        print(f'اليوم {d}: ما في محاولات للمشجع'); continue
    q = F.req('GET', f'gq/{d}', h) or {}
    ok = [(y['k'], y['p']) for y in F.picks(x) if y and y.get('p') in (q.get('a') or {}).get(y.get('k'), [])]
    for k, p in ok:
        c = F.req('GET', f'gc/{d}/{k}/{p}', h) or 0
        if c > 0: F.req('PUT', f'gc/{d}/{k}/{p}', h, c - 1)
        n = F.req('GET', f'gn/{d}/{k}', h) or 0
        if n > 0: F.req('PUT', f'gn/{d}/{k}', h, n - 1)
    F.req('PUT', f'rg/{u}/{d}', h, True)
    F.req('DELETE', f'gp/{d}/{u}', h)
    assert F.req('GET', f'gp/{d}/{u}', h) is None and F.req('GET', f'rg/{u}/{d}', h) is True
    done += 1
    print(f'اليوم {d}: انمسحت {len(F.picks(x))} محاولات ({len(ok)} صح) وانكتبت الإعادة')
print('إعادة الشبكة:', done)

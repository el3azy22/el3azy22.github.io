"""عد مؤقت: كم مشجع اختار لاعبين انضافوا لخانات «مواطن» (8 ديسمبر). أعداد بس."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_fix as F
G = F.G
h = G.hdrs()
for d, k, pid in [(15, '21', 'rashid-ahmed-mohamed-ahmed-abdulla-abdulrahman'), (16, '01', 'ghanem-ahmed-saeed-ahmed-alrashedi'), (22, '12', 'hamid-yahya-mohammed-aljabri')]:
    gp = F.req('GET', f'gp/{d}', h) or {}
    n = 0
    for u, x in gp.items():
        a = (x or {}).get('a') or {}
        L = [y for y in a if y] if isinstance(a, list) else [a[q] for q in sorted(a, key=int) if a[q]]
        n += sum(1 for y in L[:9] if (y or {}).get('k') == k and (y or {}).get('p') == pid)
    print(f'اليوم {d} الخانة {k}: اختيارات {n}')

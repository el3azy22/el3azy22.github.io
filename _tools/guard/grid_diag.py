"""قراءة بس، السجل أعداد بس: اليوم 41، خانة الجزيرة × لعب 10+ (27 ديسمبر).
5 لاعبين انضافوا للأجوبة بعد تصحيح أرقامهم. لكل مشجع اختار واحد منهم في الخانة: هل كمّل الخانة بلاعب صح بعدها
(خسر محاولة)، ولا ظلت الخانة فاضية (انحسب له الحين)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_fix as F
D, K = 41, '01'
ADDED = {'willyan-da-silva-rocha', 'malcom-filipe-silva-de-oliveira', 'marcus-vinicius'}
h = F.G.hdrs()
q = F.req('GET', f'gq/{D}', h) or {}
A = q.get('a') or {}
gp = F.req('GET', f'gp/{D}', h) or {}
lost = filled_now = left = 0
LOST = []
for u, x in gp.items():
    L = F.picks(x)
    i = next((n for n, y in enumerate(L) if (y or {}).get('k') == K and (y or {}).get('p') in ADDED - (set(A.get(K, [])) - set(A.get(K, [])))), None)
    if i is None or (L[i] or {}).get('p') not in set(A.get(K, [])):
        continue
    later = [y for y in L[i + 1:] if (y or {}).get('k') == K and (y or {}).get('p') in A.get(K, [])]
    if later:
        lost += 1
        LOST.append(u[:12])
    else:
        filled_now += 1
    left += 9 - len(L)
print('للتعويض (grid_bonus.json):', ' '.join(LOST))
print(f'اختاروا لاعب من اللي انضافوا في الخانة: {lost + filled_now} · كمّلوا الخانة بلاعب ثاني (خسروا محاولة): {lost} · الخانة ظلت فاضية (انحسبت لهم): {filled_now}')

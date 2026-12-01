"""البطاقة الذهبية لأول 55: يطلّع fans/e55.json = [{k: الرقم، n: الاسم، c: النادي، t: الوقت}] بدون أي معرّف.
الأسماء أصلاً تطلع للكل في ترتيب دوري الجماهير. السجل عدد بس (المستودع عام).
تشغيل: FIREBASE_SA=... python3 _tools/e55/export.py
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'guard'))
import heal as H

info, cr = H.creds(); h = {'Authorization': 'Bearer ' + cr.token}
u = H.req(f'{H.DB}/e55/u.json', h=h) or {}
s = H.req(f'{H.DB}/e55/s.json', h=h) or {}
if isinstance(s, list): s = {str(i): v for i, v in enumerate(s) if v}
out = []
for uid, k in u.items():
    f = H.req(f'{H.DB}/f/{uid}.json', h=h) or {}
    x = s.get(str(k)) or {}
    out.append({'k': k, 'n': (f.get('n') or '').strip(), 'c': x.get('c') or f.get('c'), 't': x.get('t')})
out.sort(key=lambda r: r['k'])
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', '..', 'fans', 'e55.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('بطاقات:', len(out))

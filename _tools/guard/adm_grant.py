"""ربط تلفون إبراهيم بلوحة الإحصائيات (جوائز ROVE، v3.9).
اللوحة تكتب admq/<uid> وتعرض «رمز الربط» (أول 8 حروف من المعرّف). إبراهيم يطرّش الرمز لـClaude،
وClaude يكتبه في _tools/guard/adm.json ويرفع، وهالسكربت يعطي adm/<uid> = true لطلب واحد بس يطابق الرمز
(وينكتب خلال آخر 3 أيام). السجل ما فيه أي معرّف. "revoke" يشيل الصلاحية بنفس الطريقة."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'predict'))
import prize as Z

DB = 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'adm.json'), encoding='utf8'))
tok = Z._token()
if not tok:
    sys.exit('يحتاج FIREBASE_SA')
now = time.time() * 1000
for code in cfg.get('grant', []):
    q = Z._req(DB, 'admq', tok) or {}
    hit = [u for u, v in q.items() if u.startswith(code) and len(code) >= 8 and now - (v or {}).get('t', 0) < 3 * 86400000]
    if len(hit) != 1:
        print('grant: ما انطابق طلب واحد بالضبط', len(hit)); continue
    Z._req(DB, f'adm/{hit[0]}', tok, 'PUT', True); Z._req(DB, f'admq/{hit[0]}', tok, 'DELETE')
    print('grant: تم')
for code in cfg.get('revoke', []):
    a = Z._req(DB, 'adm', tok) or {}
    for u in [u for u in a if u.startswith(code) and len(code) >= 8]:
        Z._req(DB, f'adm/{u}', tok, 'DELETE'); print('revoke: تم')

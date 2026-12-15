"""رمز استرجاع جديد لبطاقة مشجع ضاعت من تلفونه ونسى رمزه (طلب إبراهيم 15 ديسمبر).

ما نقدر نطلع الرمز القديم (مشفّر بالرمز نفسه)، فنسوي رمز جديد للبطاقة نفسها بنفس طريقة assets/fan.js (newRk):
  rk/<sha256('el3azy-rk|'+الرمز)> = {u، c: {r، u} مشفّرة AES-GCM بمفتاح sha256('el3azy-rkk|'+الرمز)، i}
والدخول للبطاقة من رمز مخصص موقّع بحساب الخدمة (نفس heal.py).
الرمز ما يطلع في السجل (المستودع عام): ينكتب في rkq/<أول 12 حرف> ويقراه إبراهيم بس من لوحة الإحصائيات.

التشغيل (workflow restore.yml): PREFIX = أول 12 حرف من البطاقة (من جداول الترتيب العامة)، NAME و CLUB للتأكد.
"""
import base64, hashlib, json, os, secrets, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from heal import DB, creds, req, refresh_for
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

AB = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'


def main():
    pre, name, club = os.environ['PREFIX'].strip(), os.environ['NAME'].strip(), os.environ['CLUB'].strip()
    if len(pre) != 12: sys.exit('PREFIX لازم 12 حرف')
    info, cr = creds()
    H = {'Authorization': 'Bearer ' + cr.token}
    from urllib.parse import quote
    f = req(f'{DB}/f.json?orderBy=%22%24key%22&startAt={quote(json.dumps(pre))}&endAt={quote(json.dumps(pre + chr(0xf8ff)))}', h=H) or {}
    hits = [u for u in f if u.startswith(pre)]
    if len(hits) != 1: sys.exit(f'بطاقات بهالبداية: {len(hits)} (لازم وحدة)')
    uid = hits[0]; card = f[uid] or {}
    if (card.get('n') or '').strip() != name or card.get('c') != club:
        sys.exit('الاسم أو النادي ما يطابق البطاقة — ما سوينا شي')
    code = ''.join(AB[secrets.randbelow(len(AB))] for _ in range(8))
    h = hashlib.sha256(('el3azy-rk|' + code).encode()).hexdigest()
    k = hashlib.sha256(('el3azy-rkk|' + code).encode()).digest()
    iv = secrets.token_bytes(12)
    ct = AESGCM(k).encrypt(iv, json.dumps({'r': refresh_for(uid, info), 'u': uid}, separators=(',', ':')).encode(), None)
    b64 = lambda b: base64.b64encode(b).decode()
    req(f'{DB}/rk/{h}.json', {'u': uid, 'c': b64(ct), 'i': b64(iv)}, h=H, method='PUT')
    req(f'{DB}/rkq/{pre}.json', {'k': code, 'n': name, 'c': club, 't': int(time.time() * 1000)}, h=H, method='PUT')
    print('تم: رمز استرجاع جديد للبطاقة، وموجود في لوحة الإحصائيات')


if __name__ == '__main__':
    main()

"""حذف الحسابات (قرار إبراهيم 30 ديسمبر): زر «حذف الحساب» في بطاقة المشجع يكتب dl/<uid> = وقت الطلب.

هالسكربت (workflow purge.yml كل ساعة) لكل طلب:
  1. ينقص عدد جمهور ناديه في fc/<النادي>.
  2. يمسح كل بياناته: كل مسار في القواعد ينتهي بـ $u (p/…/<uid>، f/<uid>، fv/<uid>، rv/…/<uid>، pr/…/<uid> …).
     المسارات تنقرا من rules.json نفسها، فأي تحدي جديد فيه $u ينمسح بدون تعديل هني.
  3. يمسح حسابه من Firebase Auth (فيرجع حساب Apple أو Google حر لو حب يسجل من جديد).
  4. يمسح الطلب.
الأعداد المجمّعة (s/ و c/ و ra/ …) ما فيها شي يدل عليه فتظل. الترتيب العام يتحدث في التحديث الجاي بدونه.
السجل يطلع أعداد بس (المستودع عام).

تشغيل: FIREBASE_SA=... python3 _tools/firebase/purge.py [--dry]
"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'guard'))
from heal import DB, req

PROJECT = 'el3azy-3b64e'
HERE = os.path.dirname(os.path.abspath(__file__))
DRY = '--dry' in sys.argv


def creds():
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    cr = service_account.Credentials.from_service_account_info(json.loads(os.environ['FIREBASE_SA']), scopes=[
        'https://www.googleapis.com/auth/firebase.database', 'https://www.googleapis.com/auth/userinfo.email',
        'https://www.googleapis.com/auth/identitytoolkit', 'https://www.googleapis.com/auth/cloud-platform'])
    cr.refresh(Request())
    return cr


def templates():
    """كل مسار في القواعد آخره $u (بطاقة المشجع)."""
    rules = json.load(open(os.path.join(HERE, 'rules.json'), encoding='utf8'))['rules']
    out = []

    def walk(node, path):
        for k, v in node.items():
            if k.startswith('.') or not isinstance(v, dict) or k in ('$other', '$o'):
                continue
            if k == '$u':
                out.append(path)
            else:
                walk(v, path + [k])
    walk(rules, [])
    return out


def expand(path, H):
    """يبدّل كل متغير ($d، $m، $k …) بالمفاتيح الموجودة فعلاً."""
    outs = ['']
    for seg in path:
        nxt = []
        for pre in outs:
            if seg.startswith('$'):
                keys = req(f'{DB}/{pre}.json?shallow=true', h=H) if pre else None
                if isinstance(keys, dict):
                    nxt += [f'{pre}/{k}' for k in keys]
            else:
                nxt.append(f'{pre}/{seg}' if pre else seg)
        outs = nxt
    return outs


def main():
    cr = creds()
    H = {'Authorization': 'Bearer ' + cr.token}
    todo = req(f'{DB}/dl.json', h=H) or {}
    if not todo:
        print('ما في طلبات حذف'); return
    bases = []
    for t in templates():
        bases += expand(t, H)
    done = auth_ok = 0
    for uid in list(todo):
        f = req(f'{DB}/f/{uid}.json', h=H) or {}
        c = f.get('c') if isinstance(f, dict) else None
        upd = {f'{b}/{uid}': None for b in bases if not b.startswith('dl')}
        if DRY:
            print(f'(تجربة) بطاقة: {len(upd)} مسار'); continue
        if c and c != 'none':
            n = req(f'{DB}/fc/{c}.json', h=H)
            if isinstance(n, (int, float)) and n > 0:
                req(f'{DB}/fc/{c}.json', n - 1, h=H, method='PUT')
        keys = list(upd)
        for i in range(0, len(keys), 400):
            req(f'{DB}/.json', {k: None for k in keys[i:i + 400]}, h=H, method='PATCH')
        try:
            req(f'https://identitytoolkit.googleapis.com/v1/projects/{PROJECT}/accounts:delete', {'localId': uid},
                h={'Authorization': 'Bearer ' + cr.token, 'x-goog-user-project': PROJECT}, method='POST')
            auth_ok += 1
        except Exception as e:
            code = getattr(e, 'code', '')
            try:
                msg = json.loads(e.read().decode('utf8'))['error']['message']
            except Exception:
                msg = str(e)[:120]
            if 'USER_NOT_FOUND' in msg:
                auth_ok += 1
            else:
                print(f'تنبيه: ما انمسح الحساب من Auth ({code} {msg})')
        req(f'{DB}/dl/{uid}.json', h=H, method='DELETE')
        done += 1
    print(f'انحذفت {done} بطاقة · من Auth: {auth_ok}')


if __name__ == '__main__':
    main()

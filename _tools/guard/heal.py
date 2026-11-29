"""رجوع البطاقات اللي ضاعت بسبب غلط تجديد الدخول (إصلاح 29 نوفمبر).

قبل الإصلاح: لو تجديد الدخول ما رد، الصفحة كانت تسوي حساب جديد مكان حساب المشجع. الاسم والنادي محفوظين في التلفون،
فتطلع بطاقة جديدة بنفس الاسم والنادي ونقاطها صفر، والقديمة تظل في السيرفر بدون ما يقدر يوصلها.

هالسكربت يلقى هالحالات ويكتب rb/<البطاقة الجديدة> = {u: القديمة، r: دخول القديمة}. ما يقراه إلا صاحب البطاقة الجديدة،
والصفحة (assets/fan.js → heal) ترجّعه لبطاقته القديمة آلياً وتطلّع له «رجّعنا بطاقتك ونقاطك».
(اللي عنده رمز استرجاع في التلفون ترجع بطاقته بدون هالسكربت.)

شروط المطابقة (صارمة، عشان ما نعطي أحد بطاقة غيره):
  - نفس الاسم بالضبط (حرفين أو أكثر) ونفس النادي في f/.
  - البطاقتين ما لعبوا في نفس الوقت: آخر لعب للقديمة قبل أول لعب للجديدة (r/ = وقت كل لعبة وبصمة التلفون dv).
  - نفس بصمة التلفون بين آخر لعبة للقديمة وأول لعبة للجديدة. لو وحدة منهم ما لها بصمة (قبل 19 نوفمبر)
    نقبل بس لو الاسم ما يتكرر في المنصة كلها غير في هالبطاقتين.
  - الجديدة انسوت قبل الإصلاح، وفيها لعب أقل من القديمة (ما نرجّع أحد لبطاقة أقل من اللي يلعب فيها).
السجل يطلع أعداد بس (المستودع عام): ولا معرف ولا اسم.

تشغيل: FIREBASE_SA=... python3 _tools/guard/heal.py [--dry]
"""
import json, os, sys, time, urllib.request, urllib.error
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'fans'))
DB = 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'
KEY = 'AIzaSyCJVYgLTqvj2k1KnvLYo6Z1feOS4E8fj94'          # مفتاح Firebase العام (نفس اللي في الصفحات)
FIX_T = 1795906800000                                   # 29 نوفمبر 3:00 الفجر (الإمارات): رفع الإصلاح
CLUBS = {'ajman', 'ain', 'dhafra', 'jazira', 'nasr', 'wahda', 'wasl', 'baniyas', 'hatta', 'kalba', 'khorfakkan', 'shababahli', 'sharjah', 'united'}


def creds():
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    info = json.loads(os.environ['FIREBASE_SA'])
    cr = service_account.Credentials.from_service_account_info(info, scopes=[
        'https://www.googleapis.com/auth/firebase.database', 'https://www.googleapis.com/auth/userinfo.email'])
    cr.refresh(Request())
    return info, cr


def req(url, data=None, h=None, method=None):
    for k in range(3):
        try:
            r = urllib.request.Request(url, data=None if data is None else json.dumps(data).encode(), method=method,
                                       headers={'content-type': 'application/json', **(h or {})})
            with urllib.request.urlopen(r, timeout=60) as x:
                return json.loads(x.read().decode('utf8') or 'null')
        except urllib.error.HTTPError as e:
            if e.code < 500 or k == 2:
                raise
        except Exception:
            if k == 2:
                raise
        time.sleep(3)


def norm(n):
    return ' '.join((n or '').split()).casefold()      # «Issam» و«issam» نفس الاسم


def items(tree):
    """{day: {mode: {uid: {...}}}} (أو قائمة لو الأيام أرقام متتالية) ⇒ (day, mode, uid, x)."""
    if isinstance(tree, list):
        tree = {str(i): v for i, v in enumerate(tree) if v}
    for d, v in (tree or {}).items():
        for m, us in (v or {}).items():
            for u, x in (us or {}).items():
                if isinstance(x, dict):
                    yield d, m, u, x


def match(f, p_all, r_all, fix_t=FIX_T):
    """f = {uid: {c, n, t}} · p_all = نتايج «منو اللاعب؟» (فيها وقت السيرفر t) · r_all = نفسها مع بصمة التلفون dv (من 19 نوفمبر)
    ⇒ ({جديدة: قديمة}, عدادات)."""
    dv = {(d, m, u): x.get('dv') or '' for d, m, u, x in items(r_all)}
    plays = defaultdict(list)                       # uid ⇒ [(t, dv)]
    for d, m, u, x in items(p_all):
        if x.get('t'):
            plays[u].append((x['t'], dv.get((d, m, u), '')))
    for u in plays:
        plays[u].sort()
    names = defaultdict(int)
    for u, x in f.items():
        if isinstance(x, dict) and len(norm(x.get('n'))) >= 2:
            names[norm(x['n'])] += 1
    grp = defaultdict(list)
    for u, x in f.items():
        if isinstance(x, dict) and x.get('c') in CLUBS and len(norm(x.get('n'))) >= 2 and plays.get(u):
            grp[(norm(x['n']), x['c'])].append(u)
    out, cnt = {}, defaultdict(int)
    import hashlib
    probes = set(os.environ.get('PROBE', '').split())
    for (nm, c), us in grp.items():
        hk = hashlib.sha256(f'{nm}|{c}'.encode()).hexdigest()[:10]
        if hk in probes:
            print(f'فحص {hk}: بطاقات={len(us)} · لعب={[len(plays[u]) for u in sorted(us, key=lambda u: plays[u][0][0])]}'
                  f' · تداخل={[plays[a][-1][0] >= plays[b][0][0] for a, b in zip(sorted(us, key=lambda u: plays[u][0][0]), sorted(us, key=lambda u: plays[u][0][0])[1:])]}'
                  f' · بصمة={[bool(plays[a][-1][1] and plays[a][-1][1] == plays[b][0][1]) for a, b in zip(sorted(us, key=lambda u: plays[u][0][0]), sorted(us, key=lambda u: plays[u][0][0])[1:])]}'
                  f' · نفس الاسم في المنصة={names[nm]}')
            probes.discard(hk)
        if len(us) < 2:
            continue
        us.sort(key=lambda u: plays[u][0][0])
        cnt['groups'] += 1
        # سلسلة: كل بطاقة تبدا بعد ما خلصت اللي قبلها، ومن نفس التلفون
        chain_ok = True
        for a, b in zip(us, us[1:]):
            if plays[a][-1][0] >= plays[b][0][0]:
                chain_ok = False; cnt['skip_overlap'] += 1; break
            da, db = plays[a][-1][1], plays[b][0][1]
            if da and db:
                if da != db:
                    chain_ok = False; cnt['skip_device'] += 1; break
            elif names[nm] != len(us) or len(us) != 2:
                chain_ok = False; cnt['skip_nodv'] += 1; break
        if not chain_ok:
            continue
        cur = us[-1]                                   # البطاقة اللي يلعب فيها الحين
        if plays[cur][0][0] >= fix_t:
            cnt['skip_after_fix'] += 1; continue
        best = max(us[:-1], key=lambda u: len(plays[u]))
        if len(plays[best]) <= len(plays[cur]):
            cnt['skip_new_bigger'] += 1; continue
        out[cur] = best
        cnt['matched'] += 1
    for hk in probes:      # ما لقينا بطاقتين فيهم لعب: كم بطاقة بهالاسم والنادي أصلاً، وكم منها لعبت
        allc = [u for u, x in f.items() if isinstance(x, dict) and hashlib.sha256(f"{norm(x.get('n'))}|{x.get('c')}".encode()).hexdigest()[:10] == hk]
        print(f'فحص {hk}: بطاقات بالاسم والنادي={len(allc)} · منها لعبت منو اللاعب={sum(1 for u in allc if plays.get(u))}')
    return out, dict(cnt)


def refresh_for(uid, info):
    """دخول للبطاقة القديمة: رمز مخصص موقّع بحساب الخدمة ⇒ refresh token لنفس المعرف."""
    from google.auth import jwt, crypt
    now = int(time.time())
    tok = jwt.encode(crypt.RSASigner.from_service_account_info(info), {
        'iss': info['client_email'], 'sub': info['client_email'], 'uid': uid, 'iat': now, 'exp': now + 3600,
        'aud': 'https://identitytoolkit.googleapis.com/google.identity.identitytoolkit.v1.IdentityToolkit'})
    r = req('https://identitytoolkit.googleapis.com/v1/accounts:signInWithCustomToken?key=' + KEY,
            {'token': tok.decode() if isinstance(tok, bytes) else tok, 'returnSecureToken': True})
    import base64
    try:      # الرد ما فيه localId: المعرف من idToken نفسه
        seg = (r or {}).get('idToken', '').split('.')[1]
        got = json.loads(base64.urlsafe_b64decode(seg + '=' * (-len(seg) % 4))).get('user_id')
    except Exception:
        got = None
    if got != uid or not r.get('refreshToken'):
        raise RuntimeError('custom token mismatch')
    return r['refreshToken']


def main():
    dry = '--dry' in sys.argv
    info, cr = creds()
    H = {'Authorization': 'Bearer ' + cr.token}
    f = req(f'{DB}/f.json', h=H) or {}
    p_all = req(f'{DB}/p.json', h=H) or {}
    r_all = req(f'{DB}/r.json', h=H) or {}
    pairs, cnt = match(f, p_all, r_all)
    # طلب لمشجع معيّن (REQ = بصمة رمز الاسترجاع حق بطاقته الجديدة، rk/<h>): ندور بطاقته القديمة بنفس النادي
    # ونفس بصمة التلفون، وانتهى لعبها قبل ما تبدا الجديدة. لو وحدة بس ⇒ ترجع له. السجل أعداد بس.
    for h in os.environ.get('REQ', '').split():
        new = (req(f'{DB}/rk/{h}.json', h=H) or {}).get('u')
        if not new or new not in f:
            print('طلب: البطاقة الجديدة ما لها بيانات بعد'); continue
        pl = sorted((x for d, m, u, x in items(p_all) if u == new and x.get('t')), key=lambda x: x['t'])
        dvn = {v for (d, m, u), v in ((k, v) for k, v in {(d, m, u): (x.get('dv') or '') for d, m, u, x in items(r_all)}.items()) if u == new and v}
        first = pl[0]['t'] if pl else 10 ** 15
        cand = []
        for u, x in f.items():
            if u == new or not isinstance(x, dict) or x.get('c') != f[new].get('c'):
                continue
            mine = [y for d, m, uu, y in items(r_all) if uu == u and y.get('dv') in dvn]
            if mine and max(y['t'] for y in mine) < first:
                cand.append((u, sum(1 for d, m, uu, y in items(p_all) if uu == u)))
        print(f'طلب: لعب الجديدة={len(pl)} · بصمات تلفونها={len(dvn)} · بطاقات قديمة من نفس التلفون والنادي={len(cand)} · لعبها={[c[1] for c in cand]}')
        for u, _ in cand:      # تأكيد: هل اسم القديمة يشبه اسم الجديدة؟ (نعم/لا بس، بدون الاسم)
            on, nn = norm((f.get(u) or {}).get('n')), norm(f[new].get('n'))
            toks = {t for t in nn.split() if len(t) >= 3}
            print(f'طلب: اسم القديمة فاضي={not on} · فيه كلمة من اسم الجديدة={any(t in on for t in toks)} · يشبه «عصام/عثماني»={any(k in on for k in ("عصام", "عثمان", "issam", "athman"))}'
                  f' · آخر لعب لها قبل أول لعب للجديدة بـ{round((first - max(y["t"] for d, m, uu, y in items(r_all) if uu == u)) / 36e5, 1)} ساعة')
        if len(cand) == 1 and cand[0][1] > len(pl):
            pairs[new] = cand[0][0]; print('طلب: انطابقت')
    done = req(f'{DB}/rb.json?shallow=true', h=H) or {}
    wrote = fail = 0
    for new, old in pairs.items():
        if new in done:
            continue
        if dry:
            continue
        try:
            req(f'{DB}/rb/{new}.json', {'u': old, 'r': refresh_for(old, info), 't': int(time.time() * 1000)}, h=H, method='PUT')
            wrote += 1
        except urllib.error.HTTPError as e:
            fail += 1
            try:
                msg = json.loads(e.read().decode()).get('error', {}).get('message', '')
            except Exception:
                msg = ''
            print(f'فشل: HTTP {e.code} {str(msg)[:80]}')          # رسالة الخطأ بس، بدون معرفات
        except Exception as e:
            fail += 1
            print('فشل:', type(e).__name__, str(e)[:80])
    print(f'بطاقات بنفس الاسم والنادي: {cnt.get("groups", 0)} مجموعة · مطابقة مؤكدة: {cnt.get("matched", 0)}'
          f' · انكتب الحين: {wrote} · فشل: {fail} · كانت مكتوبة: {sum(1 for n in pairs if n in done)}')
    print('ما انطابقت: ' + ' · '.join(f'{k}={v}' for k, v in sorted(cnt.items()) if k.startswith('skip')))


if __name__ == '__main__':
    main()

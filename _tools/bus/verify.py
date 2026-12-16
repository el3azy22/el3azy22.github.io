"""«باص الفريق» — المُعيد: يعيد كل سباق في «مرحلة اليوم» من حركات اللاعب، ويكتب النتيجة الحقيقية في bv.

التحدي: «تحدي الجولة» — باص نادي المشجع باتجاه ملعب مباراته، في يوم المباراة، محاولة وحدة (قرار إبراهيم 17 نوفمبر).

ليش المُعيد؟ النتيجة تنحسب في تلفون اللاعب، فأي أحد يقدر يرسل «3 نجوم» بدون ما يلعب. اللعبة حتمية (نفس الحركات =
نفس النتيجة بالضبط)، فالمُعيد يشغّل محرك اللعبة نفسه (bus/index.html#qa) ويعيد السباق، والنتيجة اللي تنحسب
في دوري الجماهير هي اللي طلعت من الإعادة بس.

  b/<يوم>/<uid> = {m, s, r, k, c, d, t}   (يكتبها التلفون، القواعد في make_rules.py)
  bv/<يوم>/<uid> = {ok, w, rt, np, st, cr, fn, tl, sc, sec, c, t}   (يكتبها هالملف بحساب الخدمة)
  bv/g/<يوم>/<مباراة>/<نادي> = {p, r, rt, tl}   أفضل سباق صالح لجمهور كل نادي في المباراة: p = مسار الباص (موقع ومكان كل 6 خطوات) لـ«شبح الخصم» في الصفحة

  python3 _tools/bus/verify.py            # اليوم وأمس
  FBDB=http://127.0.0.1:9000 FBNS=demo-el3 TOKEN=owner python3 _tools/bus/verify.py   # المحاكي
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DB = os.environ.get('FBDB', 'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app')
NS = os.environ.get('FBNS', '')
START = 1794859200000
DAYMS = 86400000
UAE = timezone(timedelta(hours=4))
PORT = int(os.environ.get('BUS_PORT') or 8799)


def hdrs():
    if os.environ.get('TOKEN'):
        return {'Authorization': 'Bearer ' + os.environ['TOKEN']}
    sa = os.environ.get('FIREBASE_SA', '').strip()
    if not sa:
        sys.exit('يحتاج FIREBASE_SA')
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    cr = service_account.Credentials.from_service_account_info(json.loads(sa), scopes=[
        'https://www.googleapis.com/auth/firebase.database', 'https://www.googleapis.com/auth/userinfo.email'])
    cr.refresh(Request())
    return {'Authorization': 'Bearer ' + cr.token}


def req(method, path, h, body=None):
    u = f'{DB}/{path}.json' + (f'?ns={NS}' if NS else '')
    r = urllib.request.Request(u, method=method, headers={**h, 'Content-Type': 'application/json'},
                               data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(r, timeout=40) as x:
        return json.loads(x.read().decode() or 'null')


def decode(k):
    """«b:n,b:n» (b = أزرار اليمين/اليسار/الفرامل/النيترو بالهكس، n = عدد الخطوات) ⇒ قائمة خطوات."""
    out = []
    for part in (k or '').split(','):
        if not part:
            continue
        b, n = part.split(':')
        out += [int(b, 16)] * min(int(n), 20000)
        if len(out) > 20000:
            break
    return out[:20000]


def encode(steps):
    out, prev, n = [], None, 0
    for b in steps:
        if b == prev:
            n += 1
        else:
            if prev is not None:
                out.append(f'{prev:x}:{n}')
            prev, n = b, 1
    if prev is not None:
        out.append(f'{prev:x}:{n}')
    return ','.join(out)


def ymd(d):
    t = datetime.fromtimestamp((START + (d - 1) * DAYMS) / 1000, UAE)
    return t.year * 10000 + t.month * 100 + t.day


REPLAY = """([day, stage, r, steps]) => {
  const B = window.__bus;
  // يحتاج من اللعبة (bus/index.html → window.__bus): sim() يرجّع np (اللاعبين اللي ركبوا)، و STAR3
  if (r.split('_')[0] !== stage) return {ok: 0, why: 'مب ملعب المباراة'};
  if (!B.routes().includes(r)) return {ok: 0, why: 'طريق غير معروف'};
  B.day = day; B.setRoute(r);
  const s = B.sim(steps);
  const nP = s.np, w = s.state === 'finish' && s.timeLeft > 0 ? 1 : 0;
  const tl = Math.max(0, s.timeLeft);
  const rt = w ? (tl >= B.STAR3 && s.fines === 0 && nP === 3 ? 3 : nP >= 2 ? 2 : 1) : 0;
  const sc = w ? Math.max(0, Math.round(tl * 10) * 10 + s.stars * 50 + nP * 300 - s.crashes * 30) : 0;
  return {ok: 1, w, rt, np: nP, st: s.stars, cr: s.crashes, fn: s.fines, tl: Math.round(tl * 100) / 100, sc, sec: Math.round(s.steps / 60), gp: (B.path || []).slice(0, 8000)};
}"""
BUS_ID = {'shababahli': 'shabab'}   # رموز الأندية في اللعبة


def match_stage(fix, d, c, mid):
    """ملعب مباراة نادي المشجع في يوم d (الملعب = ملعب صاحب الأرض). None = ما عنده مباراة هاليوم."""
    for m in fix:
        if str(m.get('id')) == str(mid) and (m.get('t', 0) - START) // DAYMS + 1 == d and c in (m.get('h'), m.get('a')):
            return BUS_ID.get(m['h'], m['h'])
    return None


def better(a, b):
    """هل السباق a أحسن من b؟ النجوم أول، وبعدها الوقت المتبقي."""
    return b is None or (a.get('rt', 0), a.get('tl', 0)) > (b.get('rt', 0), b.get('tl', 0))


def ghosts(h, todo, out, paths):
    """«شبح الخصم»: أفضل سباق صالح لجمهور كل نادي في كل مباراة، مع حركاته، في bv/g (مقروء للكل)."""
    best = {}
    for d, u, x in todo:
        v = out.get(f'{d}/{u}') or {}
        if not (v.get('ok') and v.get('w')):
            continue
        key = (d, str(x.get('m', '')), x.get('c', ''))
        p = paths.get(f'{d}/{u}')
        if not p:
            continue
        cand = {'p': p, 'r': x.get('r', ''), 'rt': v.get('rt', 0), 'tl': v.get('tl', 0)}
        if better(cand, best.get(key)):
            best[key] = cand
    patch = {}
    for (d, m, c), cand in best.items():
        if not (m and c):
            continue
        cur = req('GET', f'bv/g/{d}/{m}/{c}', h)  # يرجّع المسار كامل، بس مرة وحدة لكل نادي في الدورة
        if better(cand, cur):
            patch[f'{d}/{m}/{c}'] = cand
    if patch:
        req('PATCH', 'bv/g', h, patch)
        print(f'bus verify: {len(patch)} شبح جديد')


def main():
    h = hdrs()
    now = int(os.environ.get('NOW') or time.time() * 1000)
    today = max(1, (now - START) // DAYMS + 1)
    days = [d for d in (today - 1, today) if d >= 1]
    fix = json.load(open(os.environ.get('BUS_FIX') or os.path.join(ROOT, 'predict', 'data.json'), encoding='utf8')).get('matches', [])
    todo = []
    for d in days:
        runs = req('GET', f'b/{d}', h) or {}
        done = req('GET', f'bv/{d}', h) or {}
        for u, x in (runs or {}).items():
            if x and not (done or {}).get(u):
                todo.append((d, u, x))
    if not todo:
        print('bus verify: ما في سباقات يديدة')
        return
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            exe = os.environ.get('CHROME') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
            b = p.chromium.launch(**({'executable_path': exe} if exe else {}))
            pg = b.new_page(viewport={'width': 390, 'height': 800})
            pg.route('**/*.mp3', lambda r: r.abort())
            pg.goto(f'http://127.0.0.1:{PORT}/bus/?2d#qa')   # ?2d: المُعيد ما يحتاج العرض الثلاثي الأبعاد
            pg.wait_for_function('window.__bus && window.__bus.routes().length > 0', timeout=60000)
            out, paths = {}, {}
            for d, u, x in todo:
                stage = match_stage(fix, d, x.get('c', ''), x.get('m', ''))
                if not stage:
                    res = {'ok': 0, 'why': 'ما في مباراة لنادي المشجع في هاليوم'}
                else:
                    try:
                        res = pg.evaluate(REPLAY, [ymd(d), stage, x.get('r', ''), decode(x.get('k', ''))])
                    except Exception as e:
                        res = {'ok': 0, 'why': 'خطأ في الإعادة: ' + str(e)[:80]}
                gp = res.pop('gp', None)
                if gp:
                    paths[f'{d}/{u}'] = gp
                res.update({'c': x.get('c', ''), 't': x.get('t', 0), 'm': x.get('m', '')})
                out[f'{d}/{u}'] = res
            b.close()
        req('PATCH', 'bv', h, out)
        ghosts(h, todo, out, paths)
        good = sum(1 for v in out.values() if v.get('ok'))
        print(f'bus verify: {len(out)} سباق انعاد ({good} صالح)')
    finally:
        srv.terminate()


if __name__ == '__main__':
    main()

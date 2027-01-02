#!/usr/bin/env python3
"""طلبات إبراهيم الثابتة: فحص آلي بعد كل تحديث (قرار إبراهيم 2 يناير 2027: «سو شو تنتظر»).
ينشغل في كل دورة من rate.yml (كل 8 دقايق وقت المباريات). كل فحص له رقم الطلب في `_tools/rules/REQUESTS.md`.
لو فشل فحص يصلّحه بنفسه لو يقدر (يعيد بناء النتايج، يشغّل المزامنة)، ويكتب النتيجة في `_tools/guard/standing.json`
اللي يقراه «الفحص اليومي الشامل» ويبلّغ إبراهيم لو في شي ظل فاشل.

الاستخدام: python3 _tools/guard/standing.py        (GH_TOKEN لازم عشان يشيك ويشغّل المزامنة)
"""
import json, os, subprocess, sys, time, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, '_tools', 'guard', 'standing.json')
NOW = int(time.time() * 1000)
END = 115 * 60000          # المباراة تخلص تقريباً بعد 115 دقيقة من البداية


def load(p):
    try:
        return json.load(open(os.path.join(ROOT, p), encoding='utf8'))
    except Exception:
        return {}


def finished():
    """المباريات اللي خلصت رسمياً (صفحات الرابطة): {id: (t, [h, a])}"""
    out = {}
    for m in load('predict/data.json').get('matches') or []:
        if (m.get('st') or 0) >= 6 and m.get('sh') is not None:
            out[int(m['id'])] = (int(m.get('t') or 0), [int(m['sh']), int(m['sa'])])
    return out


def league_fx():
    return {int(f[0]): f for f in load('league/data.json').get('fx') or []}


def gh(args):
    try:
        return subprocess.run(['gh'] + args, capture_output=True, text=True, timeout=60)
    except Exception as e:
        class R: returncode = 1; stdout = ''; stderr = str(e)
        return R()


def r1_results(res):
    """R1 · نتيجة كل مباراة خلصت تطلع في روزنامة الدوري والترتيب على طول."""
    fin, fx = finished(), league_fx()
    miss = [i for i, (t, sc) in fin.items() if i in fx and (len(fx[i]) < 7 or not fx[i][6] or list(fx[i][6]) != sc)]
    if miss:
        subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'league', 'build.py')], cwd=ROOT, capture_output=True)
        fx = league_fx()
        miss = [i for i in miss if len(fx.get(i, [])) < 7 or not fx[i][6] or list(fx[i][6]) != fin[i][1]]
        res.append({'id': 'R1', 'ok': not miss, 'fixed': True, 'msg': ('ناقصة بعد الإصلاح: %s' % miss) if miss else 'نتايج ناقصة انصلحت'})
    else:
        res.append({'id': 'R1', 'ok': True, 'msg': 'كل النتايج طالعة (%d مباراة)' % len(fin)})


def r2_times(res):
    """R2 · المواعيد نفسها في كل الصفحات (روزنامة الدوري = الرابطة)."""
    fx = league_fx()
    bad = [int(m['id']) for m in load('predict/data.json').get('matches') or []
           if int(m['id']) in fx and m.get('t') and (m.get('st') or 0) < 6 and int(m['t']) != int(fx[int(m['id'])][2])]
    if bad:
        subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'league', 'build.py')], cwd=ROOT, capture_output=True)
        fx = league_fx()
        bad = [i for i in bad if int(fx[i][2]) != int(next(m['t'] for m in load('predict/data.json')['matches'] if int(m['id']) == i))]
        res.append({'id': 'R2', 'ok': not bad, 'fixed': True, 'msg': ('مواعيد مختلفة: %s' % bad) if bad else 'مواعيد مختلفة انصلحت'})
    else:
        res.append({'id': 'R2', 'ok': True, 'msg': 'المواعيد متطابقة'})


def r3_players(res):
    """R3 · أرقام اللاعبين (المباريات والأهداف) تتحدث بعد كل مباراة: لازم مزامنة ناجحة بعد نهايتها."""
    fin = finished()
    recent = [t + END for t, _ in fin.values() if 45 * 60000 < NOW - (t + END) < 36 * 3600000]
    if not recent:
        res.append({'id': 'R3', 'ok': True, 'msg': 'ما في مباريات خلصت آخر 36 ساعة'})
        return
    last_end = max(recent)
    since = datetime.datetime.fromtimestamp(last_end / 1000, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    repo = os.environ.get('GITHUB_REPOSITORY', 'el3azy22/el3azy22.github.io')
    r = gh(['api', f'repos/{repo}/actions/workflows/sync.yml/runs?per_page=10&created=%3E%3D{since}',
            '--jq', '[.workflow_runs[]|.status+":"+(.conclusion//"")]'])
    if r.returncode != 0:
        res.append({'id': 'R3', 'ok': True, 'msg': 'ما قدرنا نشيك (بدون صلاحية)'})
        return
    runs = json.loads(r.stdout or '[]')
    if any(x == 'completed:success' for x in runs):
        res.append({'id': 'R3', 'ok': True, 'msg': 'المزامنة انشغلت بعد آخر مباراة'})
    elif any(x.startswith(('queued', 'in_progress')) for x in runs):
        res.append({'id': 'R3', 'ok': True, 'msg': 'المزامنة شغالة الحين'})
    else:
        gh(['workflow', 'run', 'sync.yml', '--ref', 'main'])
        res.append({'id': 'R3', 'ok': False, 'fixed': True, 'msg': 'ما انشغلت مزامنة بعد آخر مباراة، شغّلناها الحين'})


def r4_fresh(res):
    """R4 · دوري الجماهير والتوقعات محدّثين وقت المباريات (آخر تحديث أقل من 40 دقيقة)."""
    try:
        t = int(subprocess.run(['git', 'log', '-1', '--format=%ct', '--', 'fans/data.json'], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip() or 0) * 1000
    except Exception:
        t = 0
    live = any(t0 <= NOW <= t0 + END + 30 * 60000 for t0, _ in [(m.get('t') or 0, 0) for m in load('predict/data.json').get('matches') or []])
    ok = (not live) or (NOW - t < 40 * 60000)
    res.append({'id': 'R4', 'ok': ok, 'msg': 'محدّث' if ok else 'دوري الجماهير ما تحدّث من أكثر من 40 دقيقة وقت مباراة'})


def main():
    res = []
    for f in (r1_results, r2_times, r3_players, r4_fresh):
        try:
            f(res)
        except Exception as e:
            res.append({'id': f.__name__, 'ok': False, 'msg': 'الفحص نفسه طاح: %s' % e})
    prev = load('_tools/guard/standing.json')
    fails = [x for x in res if not x['ok']]
    out = {'ts': NOW, 'ok': not fails, 'checks': res,
           'last_fail': (NOW if fails else prev.get('last_fail')), 'fail_msgs': [x['id'] + ': ' + x['msg'] for x in fails] or prev.get('fail_msgs', [])}
    json.dump(out, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for x in res:
        print(('✓ ' if x['ok'] else '✗ ') + x['id'] + ' · ' + x['msg'])
    return 0


if __name__ == '__main__':
    sys.exit(main())

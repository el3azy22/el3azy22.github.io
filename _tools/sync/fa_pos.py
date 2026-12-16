"""مركز كل لاعب المسجل في موقع اتحاد الكرة (قرار إبراهيم 4 ديسمبر: التسجيل في الرابطة والاتحاد من مصادر المركز).
المطابقة: نفس النادي + الاسم (بعد توحيد الإملاء)، ولو ما لقيناه: نفس رقم القميص في الفريق الأول.
فريق السيدات ما يدخل أبداً، و«الفريق الأول المحترفين» قبل الدرجة الثانية والثالثة
(16 ديسمبر: سلطان أبو دقن #4 في يونايتد كان ياخذ مركز لاعبة في «الفريق الأول - السيدات» بنفس الرقم).
الناتج fa_pos.json = {معرّف لاعبنا: GK/DF/MD/FW}."""
import json, os, re, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'fa_pos.json')
FA_CLUB = {'nasr': '4', 'kalba': '12', 'wahda': '8', 'ajman': '21', 'dhafra': '31', 'sharjah': '3', 'wasl': '2', 'united': '464',
           'khorfakkan': '11', 'shababahli': '6', 'hatta': '20', 'jazira': '9', 'baniyas': '5', 'ain': '1'}
PM = {'خط وسط': 'MD', 'دفاع': 'DF', 'هجوم': 'FW', 'حارس مرمى': 'GK'}
NF = json.load(open(os.path.join(R, '_tools', 'name_fixes.json'), encoding='utf8'))


def fx(x):
    for a, b in NF.get('phrases', {}).items(): x = x.replace(a, b)
    return ' '.join(NF['words'].get(w, w) for w in x.split(' '))


def nk(x):
    x = re.sub(r'[ً-ْـ]', '', x or ''); x = re.sub('[أإآ]', 'ا', x).replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'\s+', '', x)


def pick(fa, p):
    """سجل لاعبنا p في قائمة النادي في الاتحاد، أو None."""
    team = lambda f: f.get('team') or ''
    same = lambda f: str(f.get('jersey_no')) == str(p.get('no'))
    fa = sorted((f for f in fa if 'السيدات' not in team(f)), key=lambda f: 'المحترفين' not in team(f))   # المحترفين أول
    cand = [f for f in fa if nk(fx(f.get('shortname') or '')) == nk(p['n'])]
    if len(cand) > 1: cand = [f for f in cand if same(f)] or cand
    if not cand: cand = [f for f in fa if 'الأول' in team(f) and same(f)]
    return cand[0] if cand else None


def main():
    D = json.load(open(os.path.join(R, 'mano', 'data.json'), encoding='utf8'))['players']
    cache, out = {}, {}
    for club, cid in FA_CLUB.items():
        try:
            req = urllib.request.Request(f'https://www.uaefa.ae/api/players?club_id={cid}&lang=ar', headers={'User-Agent': 'Mozilla/5.0'})
            cache[club] = json.loads(urllib.request.urlopen(req, timeout=60).read().decode()).get('players', [])
        except Exception as e:
            print('skip', club, e)
    for p in D:
        fa = cache.get(p['c'])
        if not fa: continue
        f = pick(fa, p)
        if f and f.get('position') in PM: out[p['id']] = PM[f['position']]
    print('fa positions', len(out))
    if len(out) >= 300:   # لو موقع الاتحاد طايح نخلي الملف القديم
        json.dump(out, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == '__main__':
    main()

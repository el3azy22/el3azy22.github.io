"""«خماسي الفانتازي» (قرار إبراهيم 20 نوفمبر، جدول النقاط على طريقة فانتازي الدوري الإنجليزي):
التصديات وركلات الجزاء (كسبها، ضيّعها، صدّها) وتقييم اللاعب في المباراة (لنجم المباراة) من FotMob.
لو FotMob ما رد أو المباراة مب موجودة: الحساب يكمل بالنقاط الأساسية (الأهداف والدقايق والكروت الرسمية). ما نذكر أي مصدر في الصفحات.

match_stats(h, a) → {'H': {رقم القميص: {...}}, 'A': {...}} أو None.
"""
import json, re, urllib.request

LEAGUE = 538      # دوري أدنوك للمحترفين في FotMob
TEAM = {'102101': 'jazira', '102111': 'wasl', '102113': 'hatta', '102117': 'ain', '102118': 'dhafra', '102119': 'shababahli',
        '102122': 'wahda', '102123': 'nasr', '102124': 'sharjah', '149993': 'khorfakkan', '149994': 'ajman', '1552577': 'united',
        '182933': 'baniyas', '209190': 'kalba'}
_ids = None


UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36'


def page(u):
    """بيانات الصفحة نفسها (__NEXT_DATA__). واجهة api/data صارت ترد 401 من 3 ديسمبر تقريباً، والصفحات تشتغل."""
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=40) as r:
        s = r.read().decode('utf8')
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    return json.loads(m.group(1))['props']['pageProps'] if m else {}


def match_id(h, a):
    global _ids
    if _ids is None:
        d = page(f'https://www.fotmob.com/leagues/{LEAGUE}/fixtures/pro-league')
        _ids = {}
        for m in (d.get('fixtures') or {}).get('allMatches') or []:
            _ids[(TEAM.get(str(m['home']['id'])), TEAM.get(str(m['away']['id'])))] = (m.get('pageUrl') or m['id'], bool((m.get('status') or {}).get('finished')))
    return _ids.get((h, a))


def _val(p, name):
    for st in p.get('stats') or []:
        v = (st.get('stats') or {}).get(name)
        if v is not None:
            return (v.get('stat') or {}).get('value') or 0
    return 0


def match_stats(h, a):
    mid = match_id(h, a)
    if not mid or not mid[1]:
        return None
    d = page('https://www.fotmob.com' + str(mid[0]).split('#')[0]) if str(mid[0]).startswith('/') else {}
    teams = (d.get('header') or {}).get('teams') or []
    ps = (d.get('content') or {}).get('playerStats') or {}
    if len(teams) < 2 or not ps:
        return None
    home = str(teams[0]['id'])
    out = {'H': {}, 'A': {}}
    # الكروت (4 ديسمبر): صوت ثالث مع الرابطة والاتحاد. الإنذار الثاني = طرد، وما ينحسب معه الإنذار الأول
    cy, cr = {}, {}
    for e in ((((d.get('content') or {}).get('matchFacts') or {}).get('events') or {}).get('events') or []):
        if e.get('type') != 'Card':
            continue
        pid = str((e.get('player') or {}).get('id') or '')
        if e.get('card') == 'Yellow':
            cy[pid] = cy.get(pid, 0) + 1
        elif e.get('card') in ('Red', 'YellowRed'):
            cr[pid] = 1
            if e.get('card') == 'YellowRed':
                cy[pid] = cy.get(pid, 0) - 1
    for p in ps.values():
        side = 'H' if str(p.get('teamId')) == home else 'A'
        out[side][str(p.get('shirtNumber'))] = {
            'name': p.get('name') or '',
            'sv': int(_val(p, 'Saves') or 0), 'pw': int(_val(p, 'Penalties won') or 0), 'pm': int(_val(p, 'Missed penalty') or 0),
            'ps': int(_val(p, 'Saved penalties') or 0), 'rt': float(_val(p, 'FotMob rating') or 0),
            'as': int(_val(p, 'Assists') or 0),
            'y': max(0, min(cy.get(str(p.get('id')), 0), 1)), 'r': cr.get(str(p.get('id')), 0)}
    return out

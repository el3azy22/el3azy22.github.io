"""«يوم المباراة» (el3azy.com/match): يبني match/data.json وتقويم كل نادي match/cal/<club>.ics
المصدر: جدول المباريات predict/data.json (من الرابطة)، والملعب من صفحة مباريات الرابطة لو توفر، وإلا ملعب المستضيف.
يشتغل في rate.yml بعد predict/build.py."""
import json, os, re, time, datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
P = lambda *a: os.path.join(ROOT, *a)
CL = {'ain': 'العين', 'wahda': 'الوحدة', 'jazira': 'الجزيرة', 'shababahli': 'شباب الأهلي', 'sharjah': 'الشارقة', 'wasl': 'الوصل', 'nasr': 'النصر',
      'baniyas': 'بني ياس', 'ajman': 'عجمان', 'kalba': 'كلباء', 'khorfakkan': 'خورفكان', 'dhafra': 'الظفرة', 'hatta': 'حتا', 'united': 'يونايتد'}
EN = {'al ain': 'ain', 'al wahda': 'wahda', 'al jazira': 'jazira', 'shabab alahli': 'shababahli', 'shabab al ahli': 'shababahli', 'sharjah': 'sharjah',
      'al wasl': 'wasl', 'al nasr': 'nasr', 'bani yas': 'baniyas', 'baniyas': 'baniyas', 'ajman': 'ajman', 'kalba': 'kalba', 'khorfakkan': 'khorfakkan',
      'al dhafra': 'dhafra', 'hatta': 'hatta', 'united': 'united'}
ST = json.load(open(P('match', 'stadiums.json')))['st']
HOME = {c: k for k, v in ST.items() for c in v['home']}
ALIAS = {a.lower(): k for k, v in ST.items() for a in v['alias'] + [v['en']]}
VF = P('_tools', 'match', 'venues.json')
VEN = json.load(open(VF)) if os.path.exists(VF) else {}

def league_venues():
    """ملعب كل مباراة من صفحة مباريات الرابطة (الجولة الحالية). أي خطأ = نكمل بملعب المستضيف."""
    try:
        import requests
        h = os.environ.get('LEAGUE_HTML') and open(os.environ['LEAGUE_HTML']).read() or requests.get('https://www.uaeproleague.ae/en/fixtures', timeout=25, headers={'User-Agent': 'Mozilla/5.0'}).text
    except Exception as e:
        print('venues: ما قدرنا نقرا صفحة الرابطة', e); return {}
    out = {}
    # كل مباراة في الصفحة: رابطين الناديين (المستضيف ثم الضيف) وبعدهم اسم الملعب (upcomingMatches__stadium-name)
    prev = 0
    for mk in re.finditer(r'stadium-name">\s*([^<]{3,80}?)\s*<', h):
        cl = re.findall(r'/en/clubs/([a-z-]+)"', h[prev:mk.start()]); prev = mk.end()
        if len(cl) < 2: continue
        hc, ac = EN.get(cl[-2].replace('-', ' ')), EN.get(cl[-1].replace('-', ' '))
        st = ALIAS.get(mk.group(1).strip().lower())
        if hc and ac and st: out[(hc, ac)] = st
        elif hc and ac: print('venues: ملعب مب معروف', mk.group(1).strip())
    print('venues: من الرابطة', len(out)); return out

def main():
    d = json.load(open(P('predict', 'data.json')))
    now = int(time.time() * 1000)
    lv = league_venues()
    ms = sorted(d['matches'], key=lambda m: m['t'])
    for m in ms:
        if (m['h'], m['a']) in lv: VEN[m['id']] = lv[(m['h'], m['a'])]
    json.dump(VEN, open(VF, 'w'), ensure_ascii=False, indent=0)
    rec = lambda m: {'id': m['id'], 'wk': m['wk'], 't': m['t'], 'h': m['h'], 'a': m['a'], 'st': VEN.get(m['id'], HOME.get(m['h']))}
    day0 = (now + 4 * 3600e3) // 86400000 * 86400000 - 4 * 3600e3      # بداية اليوم بتوقيت الإمارات
    up = [m for m in ms if m['t'] >= day0 and m.get('st') not in (8, 9)]   # مباريات اليوم وبعده
    if not up: print('ما في مباريات قادمة'); return
    live = [m for m in ms if m['t'] + 3 * 3600e3 > now]
    wk = (live or up)[0]['wk']
    cur = [rec(m) for m in ms if m['wk'] == wk]
    nxt = {}
    for m in up:
        for c in (m['h'], m['a']):
            if len(nxt.setdefault(c, [])) < 6: nxt[c].append(rec(m))
    json.dump({'updated': time.strftime('%Y-%m-%d %H:%M'), 'wk': wk, 'matches': cur, 'next': nxt,
               'tickets': 'https://dubai.platinumlist.net/uae-pro-league'}, open(P('match', 'data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    # تقويم كل نادي (اشتراك يتحدث بروحه)
    os.makedirs(P('match', 'cal'), exist_ok=True)
    f = lambda t: datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    stamp = f(now)
    for c in CL:
        ev = []
        for m in ms:
            if c not in (m['h'], m['a']) or m['t'] < now - 30 * 86400000: continue
            s = ST[VEN.get(m['id'], HOME[m['h']])]
            ev += ['BEGIN:VEVENT', f"UID:{m['id']}@el3azy.com", f'DTSTAMP:{stamp}', f"DTSTART:{f(m['t'])}", f"DTEND:{f(m['t'] + 2 * 3600000)}",
                   f"SUMMARY:{CL[m['h']]} × {CL[m['a']]} · دوري أدنوك", f"LOCATION:{s['ar']}، {s['city']}",
                   'DESCRIPTION:توقع نتيجة المباراة قبل الصافرة: https://el3azy.com/predict/\\nتفاصيل المباراة: https://el3azy.com/match/',
                   'URL:https://el3azy.com/match/', 'BEGIN:VALARM', 'TRIGGER:-PT2H', 'ACTION:DISPLAY', 'DESCRIPTION:المباراة بعد ساعتين', 'END:VALARM', 'END:VEVENT']
        cal = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//el3azy//match//AR', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
               f'X-WR-CALNAME:مباريات {CL[c]} · منصة العازي', 'X-WR-TIMEZONE:Asia/Dubai', 'REFRESH-INTERVAL;VALUE=DURATION:PT6H', 'X-PUBLISHED-TTL:PT6H'] + ev + ['END:VCALENDAR']
        open(P('match', 'cal', f'{c}.ics'), 'w', newline='').write('\r\n'.join(cal) + '\r\n')
    print('match: الجولة', wk, '·', len(cur), 'مباريات · تقاويم', len(CL))

if __name__ == '__main__':
    main()

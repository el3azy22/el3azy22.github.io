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

PL = {'al-ain': 'ain', 'al-dhafra': 'dhafra', 'al-jazira': 'jazira', 'al-nasr': 'nasr', 'al-wahda': 'wahda', 'al-wasl': 'wasl', 'ajman': 'ajman',
      'bani-yas': 'baniyas', 'hatta': 'hatta', 'kalba': 'kalba', 'khorfakkan': 'khorfakkan', 'shabab-alahli': 'shababahli', 'sharjah': 'sharjah', 'united': 'united'}
PLST = {'nahyan': 'alnahyan', 'hatta': 'hbr'}
TF = P('_tools', 'match', 'tickets.json')
TK = json.load(open(TF)) if os.path.exists(TF) else {}

def platinum():
    """تذاكر كل مباراة + ملعبها من موقع تذاكر الرابطة الرسمي في Platinumlist (يقرا جدول الرابطة نفسه).
    يرجع {(مستضيف، ضيف): (رابط التذكرة أو ''، الملعب)}"""
    try:
        import requests
        j = json.load(open(os.environ['PL_JSON'])) if os.environ.get('PL_JSON') else requests.get('https://uaeproleague.platinumlist.net/api/fixtures', timeout=25, headers={'User-Agent': 'Mozilla/5.0'}).json()
    except Exception as e:
        print('tickets: ما قدرنا نقرا Platinumlist', e); return {}
    out = {}
    for f in j.get('fixtures', []):
        if f.get('comp') != 'adnoc': continue
        h, a = PL.get(f.get('home')), PL.get(f.get('away'))
        st = PLST.get(f.get('st'), f.get('st'))
        if h and a: out[(h, a)] = ((f.get('url') or '').split('/ticket-office')[0], st if st in ST else None)
    print('tickets: من Platinumlist', len(out), '· بتذاكر', sum(1 for v in out.values() if v[0])); return out

def main():
    d = json.load(open(P('predict', 'data.json')))
    now = int(time.time() * 1000)
    lv = league_venues()
    ms = sorted(d['matches'], key=lambda m: m['t'])
    pl = platinum()
    for m in ms:
        if (m['h'], m['a']) in lv: VEN[m['id']] = lv[(m['h'], m['a'])]
        k = (m['h'], m['a'])
        if k in pl:
            if pl[k][1]: VEN[m['id']] = pl[k][1]
            if pl[k][0].startswith('https://') and 'platinumlist.net/event-tickets/' in pl[k][0]: TK[m['id']] = pl[k][0]
    json.dump(VEN, open(VF, 'w'), ensure_ascii=False, indent=0)
    json.dump(TK, open(TF, 'w'), ensure_ascii=False, indent=0)
    rec = lambda m: {'id': m['id'], 'wk': m['wk'], 't': m['t'], 'h': m['h'], 'a': m['a'], 'st': VEN.get(m['id'], HOME.get(m['h'])), **({'tk': TK[m['id']]} if m['id'] in TK else {})}
    day0 = (now + 4 * 3600e3) // 86400000 * 86400000 - 4 * 3600e3      # بداية اليوم بتوقيت الإمارات
    up = [m for m in ms if m['t'] >= day0 and m.get('st') not in (8, 9)]   # مباريات اليوم وبعده
    if not up: print('ما في مباريات قادمة'); return
    live = [m for m in ms if m['t'] + 3 * 3600e3 > now]
    wk = (live or up)[0]['wk']
    last = max(m['t'] for m in ms if m['wk'] == wk)
    cur = [rec(m) for m in ms if m['wk'] == wk and m['t'] >= last - 10 * 86400000]   # الجولة المؤجلة: مبارياتها اللي انلعبت قبل بأسابيع ما تطلع ويا الباقي (الجولة 7: الوصل × الظفرة 28 نوفمبر)
    nxt = {}
    for m in up:
        for c in (m['h'], m['a']):
            nxt.setdefault(c, []).append(rec(m))   # كل المباريات المعلنة (قرار إبراهيم 21 ديسمبر)
    json.dump({'updated': time.strftime('%Y-%m-%d %H:%M'), 'wk': wk, 'matches': cur, 'next': nxt}, open(P('match', 'data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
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
                   'DESCRIPTION:' + (f"التذاكر: {TK[m['id']]}\\n" if m['id'] in TK else '') + 'توقع نتيجة المباراة قبل الصافرة: https://el3azy.com/predict/\\nتفاصيل المباراة: https://el3azy.com/match/',
                   'URL:https://el3azy.com/match/', 'BEGIN:VALARM', 'TRIGGER:-PT2H', 'ACTION:DISPLAY', 'DESCRIPTION:المباراة بعد ساعتين', 'END:VALARM', 'END:VEVENT']
        cal = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//el3azy//match//AR', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
               f'X-WR-CALNAME:مباريات {CL[c]} · منصة العازي', 'X-WR-TIMEZONE:Asia/Dubai', 'REFRESH-INTERVAL;VALUE=DURATION:PT6H', 'X-PUBLISHED-TTL:PT6H'] + ev + ['END:VCALENDAR']
        open(P('match', 'cal', f'{c}.ics'), 'w', newline='').write('\r\n'.join(cal) + '\r\n')
    print('match: الجولة', wk, '·', len(cur), 'مباريات · تقاويم', len(CL))

if __name__ == '__main__':
    main()

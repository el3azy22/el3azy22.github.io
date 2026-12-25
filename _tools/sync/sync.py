"""مزامنة يومية لقوائم الأندية من موقع رابطة المحترفين (واتحاد الكرة للاعبين اللي مب في قوائم الرابطة).
التشغيل من جذر المستودع: python3 _tools/sync/sync.py   (GitHub Actions كل يوم الصبح)

اللي يسويه بروحه:
  - لاعب يديد في قائمة نادي → ينضاف لـ«اختار تشكيلتك» و«منو اللاعب؟» (البحث)، وصورته من الرابطة لو موجودة
  - انتقال لاعب بين ناديين، أو تغيير رقمه → ينعدل في القسمين
  - لاعب طلع من الدوري → ينشال من «اختار تشكيلتك». ولو كان في جدول «منو اللاعب؟» الياي، ينبدل بلاعب ثاني (الأيام اللي طافت ما تتغير)
  - بعدها يعيد تطبيق تصحيحات المراكز والجنسيات (_tools/position_fixes.json)
اللي يحتاج تدخّل يكتبه في _tools/sync/report.json (problems): صورة ناقصة، فشل السحب، جدول بدون بديل...
الحماية: لو أي نادي رجع فاضي أو أقل من 15 لاعب، أو التغييرات أكثر من 60 في يوم، ما يطبّق شي ويبلّغ.
"""
import html, io, json, os, re, subprocess, sys, time, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
UAE = timezone(timedelta(hours=4))
PH = os.path.join(ROOT, 'mano', 'assets', 'p')
REPORT = os.path.join(ROOT, '_tools', 'sync', 'report.json')
UAEFA_ONLY = os.path.join(ROOT, '_tools', 'sync', 'uaefa_only.json')  # لاعبين مسجلين في الاتحاد بس (فرق تحت 21/23)
PL_CLUBS = {'ajman': 'ajman', 'al-ain': 'ain', 'al-dhafra': 'dhafra', 'al-jazira': 'jazira', 'al-nasr': 'nasr', 'al-wahda': 'wahda',
            'al-wasl': 'wasl', 'bani-yas': 'baniyas', 'hatta': 'hatta', 'kalba': 'kalba', 'khorfakkan': 'khorfakkan',
            'shabab-alahli': 'shababahli', 'sharjah': 'sharjah', 'united': 'united'}
TK_ID = {'shababahli': 'shabab'}  # اسم النادي في tashkila/squads.json
FA_FIRST = 'الفريق الأول المحترفين'  # اسم فريق دوري المحترفين في موقع الاتحاد
FA_CLUB = {'nasr': '4', 'kalba': '12', 'wahda': '8', 'ajman': '21', 'dhafra': '31', 'sharjah': '3', 'wasl': '2', 'united': '464',
           'khorfakkan': '11', 'shababahli': '6', 'hatta': '20', 'jazira': '9', 'baniyas': '5', 'ain': '1'}
KNOWN_NO_PHOTO = set()  # ما له صورة لا في الرابطة ولا في الاتحاد (نشيكه لو تغيّر: نشيله من هني)
POS4 = {'GK': 'GK', 'DF': 'DEF', 'MD': 'MID', 'FW': 'FWD'}
COMP = 'b8785e20-745f-11f1-82d0-f556dfffd44c'; PRO = 'd304d980-e5e8-11ea-a63c-112a991a4e3f'
# دوال التنظيف نفسها اللي في _tools/mano/build_data.py
NATFIX={"Cote d'Ivoire":'ساحل العاج','Gambia':'غامبيا','جمهورية صربيا':'صربيا','كاميرون':'الكاميرون','أورغواي':'الأوروغواي','أوزباكستان':'أوزبكستان','غينيا-بيساو':'غينيا بيساو','عُمان':'عمان'}
NAMEFIX={'سفيان راحمي':'سفيان رحيمي','بونو دي اوليفيرا':'برونو دي أوليفيرا','ماكلوم اوليفيرا':'مالكوم أوليفيرا','لوكس بيمينتا':'لوكاس بيمينتا'}
def clean_ar(s):
  s=re.sub(r'^[ً-ْ]+','',s.strip());s=re.sub(r'\s+',' ',s);return NAMEFIX.get(s,s)
def clean_en(s):
  s=re.sub(r'\s+',' ',s.strip())
  if s.isupper() or s[:1].islower() or any(w[:1].islower() for w in s.split() if len(w)>3 and w.lower() not in('da','de','do','dos','al','bin','el')): s=' '.join(w if w.lower() in('da','de','do','dos') else w[:1].upper()+w[1:].lower() if w.isupper() else w[:1].upper()+w[1:] for w in s.split())
  return s
def ap(p):
  try:return int(p['apps'][1])
  except:return 0
def gl(p):   # الأهداف في الدوري هالموسم (العمود الرابع في بطاقة اللاعب؛ الثالث = البطاقات الصفرا)
  try:return int(p['apps'][3])
  except:return 0
# وضع اللاعب في قائمة الدوري: cit مواطن · res مقيم · born مواليد · kid أبناء مواطنات · for أجنبي
ST={'UAE Citizen':'cit','Residence':'res','UAE Born':'born','Citizen Child':'kid','Foreign':'for','Passport Holders':'pass'}



def fetch(u, xhr=False, tries=3):
    for k in range(tries):
        try:
            h = {'User-Agent': 'Mozilla/5.0 el3azy-sync'}
            if xhr: h['X-Requested-With'] = 'XMLHttpRequest'
            with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=40) as r:
                return r.read()
        except Exception:
            if k == tries - 1: raise
            time.sleep(4 + 6 * k)


ALIAS = {k: v for k, v in json.load(open(os.path.join(ROOT, '_tools', 'sync', 'slug_alias.json'), encoding='utf8')).items() if k != '_'}   # رابط الرابطة ← معرّفنا (7 ديسمبر)
UNALIAS = {v: k for k, v in ALIAS.items()}


def other_photo(slug):
    """صورة اللاعب من صفحته في أي مسابقة ثانية (مثل محمد ناصر: صورته في دوري تحت 21 بس)."""
    slug = UNALIAS.get(slug, slug)
    for comp in ('adnoc-pro-league', 'pro-league-u23-1', 'pro-league-u23', 'pro-league-u21-2', 'pro-league-u21', 'arabian-gulf-league-u21', 'arabian-gulf-league-u23'):
        try:
            h = fetch(f'https://www.uaeproleague.ae/ar/player/{slug}/{comp}', tries=1).decode('utf8', 'replace')
        except Exception:
            continue
        if slug not in h:   # تحويل لصفحة ثانية (ممكن فيها صور لاعبين غيره)
            continue
        m = re.search(r'player-hero__img-round">\s*<img src="(https://[^"]+/uploads/person/small/[^"]+)"', h)
        if m and 'dummy' not in m.group(1):
            return m.group(1)
    return None


def parse(h):  # نفس محلل _tools/mano/scrape.py
    out = []
    for blk in re.split(r'(?=<a href="https://uaeproleague\.ae/(?:en|ar)/player/)|(?=<h\d[^>]*class="[^"]*title)', h):
        m = re.match(r'<a href="(https://uaeproleague\.ae/(?:en|ar)/player/([^/]+)/[^"]+)"', blk)
        if not m: continue
        t = lambda p: (re.search(p, blk, re.S) or [None, None])[1]
        nat = re.search(r'countrySubWrap.*?<div class="left">(.*?)<span class="citizen-info">\s*(.*?)\s*</span>', blk, re.S)
        flag = re.search(r'/flags/([A-Z]{2,3})\.png', blk)
        out.append(dict(slug=m.group(2), num=(t(r'jerseyNum">\s*([^<]*?)\s*<') or '').strip(), img=t(r'profileWrap.*?<img src="([^"]+)"'),
                        flag=flag.group(1) if flag else '', nat=html.unescape(re.sub(r'<[^>]+>', '', nat.group(1)).strip()) if nat else '',
                        age=t(r'(?:Age|العمر)\s*:?\s*(\d+)'), pos=(t(r'class="position">\s*(.*?)\s*<') or '').strip(),
                        name=html.unescape((t(r'class="fullname">\s*(.*?)\s*<') or '').strip()),
                        apps=re.findall(r'<div class="right">\s*([^<]*?)\s*</div>', blk)))
    return out


STATS = {'page': 0, 'list': 0}   # كم لاعب أرقامه من صفحته وكم من القائمة (لو الصفحة ما ردت)


def season_label(now=None):
    t = time.gmtime(now or time.time())
    y = t.tm_year if t.tm_mon >= 7 else t.tm_year - 1
    return f'{y}/{y + 1}'


def page_stats(slug):
    """أرقام اللاعب في الدوري هالموسم من صفحته في الرابطة ⇒ (مباريات، أهداف، إنذارات، فئته) أو None.
    الفئة (مواطن/مقيم/أبناء مواطنات…) من الصفحة بعد: القائمة أحياناً ما تكتبها (كاوي ريكاردو، 8 ديسمبر)."""
    try:
        h = fetch(f'https://uaeproleague.ae/en/player/{slug}/adnoc-pro-league-5').decode('utf8')
    except Exception:
        return None
    txt = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x)))
    t = txt(re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S))
    sm = re.search(r'(' + '|'.join(map(re.escape, ST)) + r') Weight:', t)
    status = sm.group(1) if sm else None
    # كل مسابقة لها جدول بروحها (statsclub-result-<رقم المسابقة>)، ودوري أدنوك = 1. الجداول الثانية كأس وتحت 23:
    # روبرت لارتي (الجزيرة) ما لعب دوري، ومبارياته تحت 23 كانت تنقرا دوري (9 ديسمبر).
    if 'statsclub-result-' not in h:
        return (None, None, None, status) if status else None
    m = re.search(r'id="statsclub-result-1"(.*?)</table>', h, re.S)
    if not m:
        return (0, 0, 0, status)          # ما لعب في الدوري أبداً
    r = re.search(re.escape(season_label()) + r' (\d+) (\d+) (\d+) (\d+) (\d+)', txt(m.group(1)))
    return (int(r.group(1)), int(r.group(2)), int(r.group(4)), status) if r else (0, 0, 0, status)


def scrape_pl():
    data = {}
    for pc, c in PL_CLUBS.items():
        page = fetch(f'https://uaeproleague.ae/en/clubs/{pc}').decode('utf8')
        uid = re.search(r'clubs/([0-9a-f-]{36})/content/squad', page).group(1)
        res = {}
        for lang in ('en', 'ar'):
            j = json.loads(fetch(f'https://uaeproleague.ae/{lang}/clubs/{uid}/content/squad?seasonCompetition={COMP}&person_status_id={PRO}', xhr=True))
            res[lang] = parse(j['squad']); time.sleep(1)
        ar = {p['slug']: p for p in res['ar']}
        for p in res['en']:
            a = ar.get(p['slug'], {}); p['name_ar'] = a.get('name', ''); p['nat_ar'] = a.get('nat', '')
        # أرقام كل لاعب (مباريات، أهداف، إنذارات) من صفحته في الرابطة كل يوم، مب من قائمة الفريق:
        # القائمة أحياناً تكتب «-» أو تتأخر (محمود داوود، 8 ديسمبر · قرار إبراهيم: «يومياً تدخل على صفحة اللاعبين كلهم»).
        # لو الصفحة ما ردت: يظل رقم القائمة.
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(8) as ex:
            for p, st in zip(res['en'], ex.map(lambda q: page_stats(q['slug']), res['en'])):
                if st and st[3] and not ST.get(p.get('status')):
                    p['status'] = st[3]
                if st and st[0] is not None:
                    p['apps'] = [(p['apps'] or [''])[0], str(st[0]), str(st[2]), str(st[1])]
                    p['_pg'] = True
                    STATS['page'] += 1
                else:
                    STATS['list'] += 1
        for p in res['en']:
            p['slug'] = ALIAS.get(p['slug'], p['slug'])   # رابط الرابطة ← معرّفنا (slug_alias.json)
        data[c] = res['en']
    return data


def main():
    import types; B = types.SimpleNamespace(clean_ar=clean_ar, clean_en=clean_en, NATFIX=NATFIX, ap=ap, gl=gl, ST=ST)
    now = datetime.now(UAE)
    rep = {'date': now.strftime('%Y-%m-%d %H:%M'), 'changes': [], 'problems': []}
    ch, pr = rep['changes'], rep['problems']
    try:
        pl = scrape_pl()
    except Exception as e:
        pr.append(f'فشل السحب من موقع الرابطة: {e}'); return finish(rep, False)
    small = [c for c, v in pl.items() if len(v) < 15]
    if small:
        pr.append('قائمة ناقصة من الرابطة (ما طبقنا شي): ' + '، '.join(small)); return finish(rep, False)
    rep['stats'] = dict(STATS)
    nost = [f"{q['name']} ({c})" for c, v in pl.items() for q in v if not ST.get(q.get('status'))]
    if nost:
        pr.append(f'لاعبين بدون فئة (مواطن/مقيم…) حتى في صفحتهم: {len(nost)}: ' + '، '.join(nost[:10]))   # أرقام اللاعبين: من صفحاتهم / من القائمة
    if STATS['list'] > 30:
        pr.append(f"أرقام {STATS['list']} لاعب من قائمة الفريق لأن صفحاتهم ما ردت (الباقي {STATS['page']} من صفحاتهم)")

    tk = json.load(open(os.path.join(ROOT, 'tashkila', 'squads.json'), encoding='utf8'))
    md = json.load(open(os.path.join(ROOT, 'mano', 'data.json'), encoding='utf8'))
    fa_only = set(json.load(open(UAEFA_ONLY))) if os.path.exists(UAEFA_ONLY) else set()
    clubs = {c['id']: c for c in tk['clubs']}
    where = {p[5]: (cid, p) for cid, c in clubs.items() for p in c['p'] if p[5]}
    mp = {p['id']: p for p in md['players']}
    # لاعبين لعبوا في تشكيلة رسمية وما كانوا في قوائمنا: تحديث «قيّم اللاعبين» يكتبهم في _tools/rate/added.json،
    # وهني نضيفهم مرة وحدة لكل لاعب (المنضافين في _tools/sync/added_done.json). كل تشغيل يكتب في ملفاته بس (9 ديسمبر).
    _AD = os.path.join(ROOT, '_tools', 'rate', 'added.json')
    _DN = os.path.join(ROOT, '_tools', 'sync', 'added_done.json')
    done = set(json.load(open(_DN, encoding='utf8'))) if os.path.exists(_DN) else set()
    P2 = {'GK': 'GK', 'DEF': 'DF', 'MID': 'MD', 'FWD': 'FW'}
    for x in (json.load(open(_AD, encoding='utf8')) if os.path.exists(_AD) else []):
        club, e = x['club'], x['e']
        if e[5] in done or club not in clubs:
            continue
        done.add(e[5])
        if e[5] not in where:
            clubs[club]['p'].append(e); where[e[5]] = (club, e)
            fa_only.add(e[5])
            ch.append(f'انضاف من التشكيلة الرسمية لقائمة {club}: {e[1]} #{e[0]}')
        if e[5] not in mp:
            p = dict(id=e[5], n=e[1], e=' '.join(w.capitalize() for w in e[5].split('-')[:2]), c='shababahli' if club == 'shabab' else club,
                     p=P2.get(e[2], 'MD'), nat='', f='', a=None, no=e[0], ap=1, ph=0, gl=0, st=None)
            md['players'].append(p); mp[e[5]] = p
    json.dump(sorted(done), open(_DN, 'w', encoding='utf8'), ensure_ascii=False)
    seen = set()
    # مراكز مقصودة (مركز المسيرة + قرارات إبراهيم): الرابطة ما تغيّرها يومياً، و apply_position_fixes يثبّتها
    _F = json.load(open(os.path.join(ROOT, '_tools', 'position_fixes.json'), encoding='utf8')).get('_mano', {})
    _C = os.path.join(ROOT, '_tools', 'sync', 'career_pos.json')
    KEEP_POS = set(_F) | set(json.load(open(_C, encoding='utf8')) if os.path.exists(_C) else {})

    for c, players in pl.items():
        tid = TK_ID.get(c, c)
        for q in players:
            s = q['slug']; seen.add(s)
            no = int(q['num']) if q['num'].isdigit() else None
            na = B.clean_ar(q['name_ar']) or B.clean_en(q['name'])
            nat = B.NATFIX.get(q['nat_ar'], B.NATFIX.get(q['nat'], q['nat_ar']))
            age = int(q['age']) if q['age'] else None
            # «منو اللاعب؟»
            m = mp.get(s)
            if m is None:
                m = dict(id=s, n=na, e=B.clean_en(q['name']), c=c, p=q['pos'], pr=q['pos'], nat=nat, f=q['flag'], a=age, no=no, ap=B.ap(q), gl=B.gl(q), st=B.ST.get(q.get('status'), ''))
                md['players'].append(m); mp[s] = m; ch.append(f'لاعب يديد: {na} ({tid} #{no})')
            else:
                if m['c'] != c: ch.append(f"انتقال: {m['n']} من {m['c']} إلى {c}"); m['c'] = c
                if no and m.get('no') != no: ch.append(f"رقم {m['n']}: {m.get('no')} ← {no}"); m['no'] = no
                if age and m.get('a') != age: m['a'] = age
                # لو صفحة اللاعب ما ردت، رقم القائمة أحياناً قديم (محمد ناصر حارس عجمان: القائمة 1 وهو لاعب 9، 9 ديسمبر):
                # الأرقام في الموسم ما تنقص، فنظل على آخر رقم من صفحته لو أكبر
                if q.get('_pg'):
                    m['ap'] = B.ap(q); m['gl'] = B.gl(q); m.pop('ogx', None)   # ogx: الأهداف العكسية اللي نقصها data_check من رقم الصفحة
                else:
                    m['ap'] = max(B.ap(q), m.get('ap') or 0); m['gl'] = max(B.gl(q), (m.get('gl') or 0) + (m.pop('ogx', 0) or 0))
                if B.ST.get(q.get('status')): m['st'] = B.ST[q['status']]
                # المركز المسجل محلياً ينحفظ في pr دايماً؛ المركز الأساسي p يحسبه apply_position_fixes.py (قرار إبراهيم 27 نوفمبر)
                if q.get('pos') in POS4: m['pr'] = q['pos']
                if q.get('pos') in POS4 and m.get('p') != q['pos'] and s not in KEEP_POS: ch.append(f"مركز {m['n']}: {m.get('p')} ← {q['pos']}"); m['p'] = q['pos']
            # «اختار تشكيلتك»
            if s in where:
                cid, e = where[s]
                if cid != tid:
                    clubs[cid]['p'].remove(e); clubs[tid]['p'].append(e); where[s] = (tid, e)
                if no and e[0] != no: e[0] = no
            elif no is not None and (e := next((x for x in clubs[tid]['p'] if not x[5] and x[0] == no), None)):
                e[5] = s; where[s] = (tid, e)  # لاعب كان عندنا بدون رابط في الرابطة: نربطه بس
            elif no is not None and q['pos'] in POS4:
                e = [no, na, POS4[q['pos']], '', 0, s, na]
                clubs[tid]['p'].append(e); where[s] = (tid, e)
            # الصورة
            f = os.path.join(PH, s + '.webp')
            if os.path.exists(f): m['ph'] = 1
            else:
                if not q['img'] or 'dummy' in q['img']:   # قائمة الفريق الأول بدون صورة: ندوّر في صفحاته في المسابقات الثانية (تحت 21/23)
                    q['img'] = other_photo(s) or q['img']
                if q['img'] and 'dummy' not in q['img']:
                    try:
                        from PIL import Image
                        im = Image.open(io.BytesIO(fetch(q['img']))).convert('RGBA').resize((240, 240), Image.LANCZOS)
                        # الرابطة أحياناً تعطي مربع أبيض فاضي بدل الصورة (درس 2 ديسمبر: 11 لاعب): نعتبره ناقص
                        if all(lo == hi for lo, hi in im.convert('RGB').getextrema()):
                            raise ValueError('صورة فاضية من الرابطة — تنجاب من الاتحاد (fa_photo.py)')
                        im.save(f, 'WEBP', quality=82); m['ph'] = 1; ch.append(f'صورة يديدة: {na}')
                    except Exception as ex:
                        pr.append(f'صورة {na} ({s}) ما نزلت: {ex}')
                elif s not in KNOWN_NO_PHOTO:
                    pr.append(f'صورة ناقصة: {na} ({tid} #{no}) — الرابطة ما عندها، تنجاب من الاتحاد')

    # اللي طلعوا من قوائم الرابطة: لاعبين الاتحاد بس نتأكد منهم في موقع الاتحاد
    fa_names = {}
    # مقارنة الأسماء بدون الهمزات والتاء المربوطة والألف المقصورة (أسماءنا موحدة الإملاء في _tools/name_fixes.json)
    def nk(x):
        x = re.sub(r'[\u064B-\u0652\u0640]', '', x)
        x = re.sub('[أإآ]', 'ا', x).replace('ة', 'ه').replace('ى', 'ي')
        return re.sub(r'\s+', '', x)
    def fa_has(club, slug, name):
        if club not in fa_names:
            try:
                d = json.loads(fetch(f'https://www.uaefa.ae/api/players?club_id={FA_CLUB[club]}&lang=ar'))
                # أسماءنا متصححة (_tools/name_fixes.json)، فنصحح أسماء الاتحاد بنفس الطريقة قبل المقارنة (وإلا ينحذف اللاعب)
                NF = json.load(open(os.path.join(ROOT, '_tools', 'name_fixes.json'), encoding='utf8'))
                def fx(x):
                    for a_, b_ in NF.get('phrases', {}).items(): x = x.replace(a_, b_)
                    return ' '.join(NF['words'].get(w, w) for w in x.split(' '))
                # الفريق الأول بس (محترف أو هاوي مسجل فيه، قرار 7 ديسمبر): فرق تحت 23/21/19 والدرجة الثانية والثالثة ما تحسب (قرار إبراهيم 9 ديسمبر)
                fa_names[club] = {nk(fx(p.get(k) or '')) for p in d.get('players', []) if p.get('team') == FA_FIRST for k in ('shortname', 'name')}
                fa_names[club] = fa_names[club] or None   # فاضي = موقع الاتحاد تغيّر: ما نشيل أحد
            except Exception:
                fa_names[club] = None
        return None if fa_names[club] is None else nk(name) in fa_names[club]
    # لاعبين بدوا مباريات ومب في قائمة الفريق في موقع الدوري (missing_starters.py): ما نشيلهم
    _LO = os.path.join(ROOT, '_tools', 'sync', 'lineup_only.json')
    seen |= set(json.load(open(_LO, encoding='utf8'))) if os.path.exists(_LO) else set()
    rev = {v: k for k, v in TK_ID.items()}
    # الفريق الأول بس (قرار إبراهيم 9 ديسمبر: «اي واحد مب مع الفريق الأول ومب مسجل معاهم ومالعب معاهم مايحتاي يكون موجود»).
    # اللاعب يظل لو: في قائمة الفريق الأول في صفحة النادي في الرابطة (= مسجل مع الفريق الأول، تصحيح إبراهيم 9 ديسمبر: عيد الحمادي)،
    # أو لعب في الدوري هالموسم، أو كان في قائمة مباراة للفريق الأول، أو مسجل في الاتحاد «الفريق الأول المحترفين»، أو ناديه أعلنه (first_keep.json).
    # لو صفحات المباريات ناقصة أو موقع الاتحاد ما رد لنادي: ما نشيل أحد منه.
    _MA = os.path.join(ROOT, '_tools', 'sync', 'match_apps.json')
    _LL = os.path.join(ROOT, '_tools', 'sync', 'league_lineups_2026-2027.json')
    _FK = os.path.join(ROOT, '_tools', 'sync', 'first_keep.json')
    ma = json.load(open(_MA, encoding='utf8')) if os.path.exists(_MA) else {}
    ll = json.load(open(_LL, encoding='utf8')) if os.path.exists(_LL) else {}
    fkeep = set(json.load(open(_FK, encoding='utf8'))) if os.path.exists(_FK) else set()
    not_first = set()
    if ll and all('sq' in ma.get(f, {}) for f in ll):
        sq = {ALIAS.get(x, x) for f in ll for x in ma[f]['sq']}
        for p in md['players']:
            s = p['id']
            if s in seen or p.get('ap', 0) > 0 or p.get('apm', 0) > 0 or s in sq or s in fkeep:
                continue
            ok = fa_has(p['c'], s, p['n'])
            if ok is False:
                not_first.add(s)
        # شبكة اليوم أجوبتها ثابتة: اللي من أجوبتها يظل لين يخلص يومها (عشان البحث يلقاه)، وينشال من المزامنة القادمة
        try:
            dn = (now.date() - datetime.fromisoformat(md['start']).date()).days + 1
            ga = json.loads(fetch(f'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app/gq/{dn}/a.json') or b'null') or {}
            today_ans = {x for v in ga.values() for x in (v or [])}
        except Exception:
            today_ans = None
        if today_ans is None:
            pr.append('ما قدرنا نقرا أجوبة شبكة اليوم: ما شلنا أحد من «الفريق الأول بس» اليوم'); not_first = set()
        elif not_first & today_ans:
            for p in md['players']:
                if p['id'] in not_first & today_ans: p['nf'] = 1   # ما يدخل الشبكات الجديدة (_tools/grid/build.py)
            ch.append(f'يظلون لين نهاية اليوم لأنهم من أجوبة شبكة اليوم: {len(not_first & today_ans)}'); not_first -= today_ans
        if len(not_first) > 250:
            pr.append(f'«الفريق الأول بس» طلع {len(not_first)} لاعب، كثير: ما شلنا أحد. لازم مراجعة'); not_first = set()
    else:
        pr.append('صفحات المباريات ناقصة (قائمة المباراة): ما فحصنا «الفريق الأول بس» اليوم')
    if not_first:
        seen -= not_first; fa_only -= not_first
        nf_names = []
        for c in clubs.values():
            for e in list(c['p']):
                if e[5] in not_first:
                    c['p'].remove(e); nf_names.append(e[1])
        ch.append(f'مب مع الفريق الأول ({len(not_first)}، انشالوا من تشكيلتي): ' + '، '.join(nf_names))
    for cid, c in clubs.items():
        for e in list(c['p']):
            s = e[5]
            if not s or s in seen: continue
            club = rev.get(cid, cid)
            if s in fa_only:
                # يبقى لو لعب مع الفريق الأول هالموسم أو مسجل في الفريق الأول؛ غير جي ينشال من كل مكان (قرار إبراهيم 9 ديسمبر)
                if s in mp and mp[s].get('ap', 0) > 0: continue
                ok = fa_has(club, s, e[1])
                if ok is None: pr.append(f'ما قدرنا نتأكد من {e[1]} في موقع الاتحاد'); continue
                if ok: continue
                fa_only.discard(s)
            c['p'].remove(e); ch.append(f'طلع من قائمة {cid}: {e[1]} #{e[0]}')
    if fa_only != set(json.load(open(UAEFA_ONLY))):
        json.dump(sorted(fa_only), open(UAEFA_ONLY, 'w'), ensure_ascii=False)
    gone = [p for p in md['players'] if p['id'] not in seen and p['id'] not in fa_only]

    # جدول «لاعب اليوم»: في Firebase (q) ومخفي لين يومه. نبدّل اللي طلعوا من الدوري في الأيام الجاية بس
    start = datetime.fromisoformat(md['start']).replace(tzinfo=UAE)
    today = max(0, (now - start).days)  # 0 = اليوم الأول
    gone_ids = {p['id'] for p in gone}
    SC = H = None
    if 'schedule' in md:                     # قبل النقل لـ Firebase
        sched = md['schedule']
    else:
        sys.path.insert(0, os.path.join(ROOT, '_tools', 'mano'))
        import sched as SC
        try:
            H = SC.hdrs(); sched = SC.get_q(H)
        except BaseException as e:
            pr.append(f'ما قدرنا نقرا جدول لاعب اليوم من Firebase: {e}'); sched = []
    sched_before = list(sched)
    used = set(sched)
    spare = [p for p in md['players'] if p['id'] not in used and p['id'] in seen and p.get('ap', 0) >= 5 and p.get('nat') and p.get('a') and p.get('no')]
    spare.sort(key=lambda p: -p.get('ap', 0))
    for i in range(today + 1, len(sched)):  # اليوم الحالي ما يتغير
        if sched[i] in gone_ids:
            old = mp[sched[i]]['n']
            if spare:
                nw = spare.pop(0); sched[i] = nw['id']; ch.append(f'جدول منو اللاعب يوم {i + 1}: {old} ← {nw["n"]} (طلع من الدوري)')
            else:
                pr.append(f'جدول منو اللاعب يوم {i + 1}: {old} طلع من الدوري وما في بديل')
    # اللي طلع من الدوري ينشال من بيانات اللعب كلها (4 ديسمبر: هويبراتن وفليمينغز ظلوا في البحث والشبكة بعد ما طلعوا من القوائم)
    if gone_ids:
        md['players'] = [p for p in md['players'] if p['id'] not in gone_ids]
        ch.append('انشالوا من بيانات «منو اللاعب؟» والشبكة: ' + '، '.join(mp[i]['n'] for i in gone_ids))
    # «تحدي الخبير»: لاعب عشوائي لكل مشجع من هالقائمة (شاركوا 1–8 مباريات، v4.2 قرار إبراهيم 25 ديسمبر، وموجودين في قوائم الدوري الحين)
    md['pool'] = [p['id'] for p in md['players'] if p['id'] in seen and 1 <= p.get('ap', 0) <= 8 and p.get('ph') and p.get('nat') and p.get('a') and p.get('no')]
    md.pop('schedule_pro', None)
    if len(md['pool']) < 120:
        pr.append(f'قائمة لاعبين تحدي الخبير صغيرة ({len(md["pool"])} لاعب)')
    left = len(sched) - today - 1
    if sched and left < 30:
        pr.append(f'جدول لاعب اليوم باقي له {left} يوم بس، لازم نمدده قبل ما يخلص')

    if len(ch) > 60:
        pr.append(f'تغييرات كثيرة ({len(ch)}) في يوم واحد، ما طبقناها. لازم مراجعة'); rep['changes'] = ch[:80]; return finish(rep, False)
    for c in clubs.values():
        c['p'].sort(key=lambda e: (['GK', 'DEF', 'MID', 'FWD'].index(e[2]) if e[2] in POS4.values() else 9, e[0]))
    md['updated'] = now.date().isoformat()
    if SC and H and sched != sched_before:
        SC.put_q(H, sched)
    json.dump(tk, open(os.path.join(ROOT, 'tashkila', 'squads.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(md, open(os.path.join(ROOT, 'mano', 'data.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    apf = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'apply_position_fixes.py')], check=False, capture_output=True, text=True)
    # نظام المراكز v3.8: لاعب مصادره (مسيرته/تسجيله/مبارياته) مختلفة بدون أغلبية = يبقى مركزه ونبلّغ إبراهيم ياخذ القرار
    need = [l.strip() for l in (apf.stdout or '').splitlines() if 'يحتاج قرار إبراهيم' in l]
    if need:
        pr.append(f'مراكز تحتاج قرار إبراهيم ({len(need)}): ' + ' | '.join(need[:15]))
    MANO_POS = json.load(open(os.path.join(ROOT, '_tools', 'position_fixes.json'), encoding='utf8')).get('_mano', {})   # تصحيحات مقصودة
    CPF = os.path.join(ROOT, '_tools', 'sync', 'career_pos.json')
    MANO_POS = {**MANO_POS, **(json.load(open(CPF, encoding='utf8')) if os.path.exists(CPF) else {})}   # مراكز المسيرة مقصودة بعد
    # حارس (سالفة كارتابيا): مراكز «منو اللاعب» وأنديتهم لازم تطابق الرابطة بالضبط بعد كل التصحيحات
    md2 = json.load(open(os.path.join(ROOT, 'mano', 'data.json'), encoding='utf8'))
    by2 = {p['id']: p for p in (md2['players'] if isinstance(md2, dict) and 'players' in md2 else md2)}
    off = [f"{by2[q['slug']]['n']}: {by2[q['slug']]['p']}≠{q['pos']}" for c, lst in pl.items() for q in lst
           if q['slug'] in by2 and q.get('pos') in POS4 and by2[q['slug']]['p'] != q['pos'] and by2[q['slug']].get('ps', 'reg') == 'reg' and q['slug'] not in MANO_POS]
    if off:
        pr.append('مراكز في «منو اللاعب» تختلف عن الرابطة: ' + '، '.join(off[:20]))
    return finish(rep, True)


def finish(rep, applied):
    rep['applied'] = applied
    # مواعيد المباريات: لو تغيرت عن قواعد Firebase، نجهز القواعد اليديدة ونبلّغ (النشر يدوي من صفحة القواعد)
    try:
        d = json.load(open(os.path.join(ROOT, 'predict', 'data.json'), encoding='utf8'))
        L = json.load(open(os.path.join(ROOT, 'predict', 'lock.json'), encoding='utf8'))
        T = time.time() * 1000
        bad = [m for m in d['matches'] if m['t'] > T and L.get(m['id']) != m['t']]
        if bad:
            rep['problems'].append(f'مواعيد {len(bad)} مباراة تغيرت أو انضافت: لازم تحديث قواعد Firebase (صفحة القواعد)')
            rep['rules_outdated'] = len(bad)
    except Exception as e:
        rep['problems'].append(f'فحص المواعيد فشل: {e}')
    old = json.load(open(REPORT, encoding='utf8')) if os.path.exists(REPORT) else {}
    hist = (old.get('history') or [])[-29:]
    hist.append({'date': rep['date'], 'changes': len(rep['changes']), 'problems': len(rep['problems'])})
    rep['history'] = hist
    json.dump(rep, open(REPORT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'history'}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

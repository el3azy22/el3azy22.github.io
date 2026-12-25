"""قائمة تحدي الخبير v4.2 (قرار إبراهيم 25 ديسمبر «سو»): اللي لعبوا 1–8 مباريات والمصدرين متفقين،
ولو خلصت القائمة للمشجع يرجع اللي طلعوا له قبل آخر 60 لاعب. ومعها تغريدات الاستوديو (السبت 26 والإثنين 28 ديسمبر).
  python3 _tools/tests/test_pool.py"""
import json, os, re, subprocess
R = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
ok = bad = 0


def check(name, cond, info=''):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
        print('❌', name, info)


md = json.load(open(f'{R}/mano/data.json', encoding='utf8'))
by = {p['id']: p for p in md['players']}
pool = md.get('pool') or []
check('القائمة 120 لاعب أو أكثر', len(pool) >= 120, len(pool))
check('كل اللي في القائمة لعبوا 1–8 بالمصدرين', all(1 <= by[i].get('ap', 0) <= 8 and 1 <= by[i].get('apm', 0) <= 8 for i in pool if i in by))
check('كل اللي في القائمة عندهم صورة وجنسية وعمر ورقم', all(by[i].get('ph') and by[i].get('nat') and by[i].get('a') and by[i].get('no') for i in pool if i in by))
check('ما في لاعب في القائمة طلع من البيانات', all(i in by for i in pool))
sy = open(f'{R}/_tools/sync/sync.py', encoding='utf8').read()
dc = open(f'{R}/_tools/guard/data_check.py', encoding='utf8').read()
mi = open(f'{R}/mano/index.html', encoding='utf8').read()
check('المزامنة تبني القائمة 1–8', "1 <= p.get('ap', 0) <= 8" in sy)
check('فحص المصدرين يخلي 1–8', "1 <= by[i]['apm'] <= 8 and 1 <= (by[i].get('ap') or 0) <= 8" in dc)
check('الصفحة: الاحتياط 1–8', 'p.ap>=1&&p.ap<=8' in mi)
check('الصفحة: بعد ما تخلص القائمة يرجع اللي قبل آخر 60', ".slice(-60)" in mi and "store.get('pa_hist',[]).slice(-60)" in mi)
check('الشرح في الصفحة يقول 1 لين 8', 'شاركوا من 1 لين 8 مباريات' in mi and '1 لين 4' not in mi)
rd = open(f'{R}/_tools/rules/README.md', encoding='utf8').read()
check('القوانين v4.2', 'نسخة القواعد: v4.2' in rd)

# منطق «بعد ما تخلص القائمة» بنفس كود الصفحة
js = r"""
const store={d:{pa_hist:%s},get(k,d){return k in this.d?this.d[k]:d}};const proPool=()=>%s;const easyId='e';
const seen=new Set(store.get('pa_hist',[]));
let P=proPool().filter(x=>x!==easyId&&!seen.has(x));
if(!P.length){const rec=new Set(store.get('pa_hist',[]).slice(-60));P=proPool().filter(x=>x!==easyId&&!rec.has(x))}if(!P.length)P=proPool().filter(x=>x!==easyId);
console.log(JSON.stringify(P))"""
ids = [f'p{i}' for i in range(100)]
out = json.loads(subprocess.run(['node', '-e', js % (json.dumps(ids), json.dumps(ids + ['e']))], capture_output=True, text=True).stdout)
check('خلصت القائمة: يرجع اللي قبل آخر 60 بس', out == ids[:40], out[:5])

# الاستوديو: نص «صدارة الموسم» (السبت 26 ديسمبر)
st = open(f'{R}/admin/studio/index.html', encoding='utf8').read()
fn = re.search(r'function leadText\(rows,FW,LW\)\{.*?el3azy\.com/fans`\}', st, re.S).group(0)
wk = lambda pts: {'final': True, 'boards': {'all': {'clubs': [[k, 0, v] for k, v in pts.items()]}}}
def lead(rows, fw):
    j = f"const D={{clubs:{{ain:'العين',wasl:'الوصل',wahda:'الوحدة'}}}};{fn};console.log(leadText({json.dumps(rows)},{json.dumps(fw)},{{w:6}}))"
    return subprocess.run(['node', '-e', j], capture_output=True, text=True).stdout
rows = [{'k': 'ain', 'pts': 8575}, {'k': 'wasl', 'pts': 8572}, {'k': 'wahda', 'pts': 8522}]
t = lead(rows, [wk({'wahda': 100, 'ain': 90, 'wasl': 80}), wk({'wahda': 100, 'wasl': 95, 'ain': 90})])
check('العين أول مرة: «لأول مرة»', 'لأول مرة: جمهور العين يتصدر الموسم' in t, t)
check('سطر الفرق يتحسب', '3 نقاط بين الأول والثاني، و53 بين الأول والثالث' in t, t)
check('سطر الأسبوع والنقاط', 'الأسبوع 6 ينتهي الإثنين 12 بالليل، وكل نقطة تنحسب لك ولجمهور ناديك' in t, t)
rows2 = [{'k': 'wahda', 'pts': 8600}, {'k': 'ain', 'pts': 8575}, {'k': 'wasl', 'pts': 8572}]
t2 = lead(rows2, [wk({'wahda': 100, 'ain': 90, 'wasl': 80})])
check('متصدر سبق وتصدر: بدون «لأول مرة»', 'جمهور الوحدة يتصدر الموسم' in t2 and 'لأول مرة' not in t2, t2)
check('25 = نقطة', '25 نقطة بين الأول والثاني' in t2, t2)
check('السبت 26 (اليوم 40) في «انشر اليوم» 9 م بتبويب «متصدر الموسم»', "TODAY===40)P.push({k:'FL',h:21,t:'L2'" in st)
check('الجولة المؤجلة: «الجولة تبدا باجر» يتجاهل مبارياتها القديمة', 'ts.filter(t=>t>=Math.max(...ts)-10*864e5)' in st)
rdl = next(l for l in st.splitlines() if "add('RD',21" in l)
check('سطر «الجولة تبدا باجر» مب داخل تعليق', '//' not in rdl.split("add('RD',21")[0], rdl[:120])
mb = open(f'{R}/_tools/match/build.py', encoding='utf8').read()
check('«يوم المباراة»: الجولة المؤجلة بدون مبارياتها القديمة', "m['t'] >= last - 10 * 86400000" in mb)
check('الجولة القادمة: سطر فائز آخر جولة بالكاب', 'فائز الجولة ${wn.k}: ${wn.nm} بـ${wn.p} نقطة، وياخذ كاب من ROVE' in st)

print(f'النتيجة: {ok} نجح · {bad} فشل')

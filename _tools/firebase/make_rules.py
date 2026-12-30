import json
import os
L=int(os.environ.get("L","1794859200000")); DAYMS=86400000; GRACE=15*60000
CL="ajman|ain|dhafra|jazira|nasr|wahda|wasl|baniyas|hatta|kalba|khorfakkan|shababahli|sharjah|united"
R="newData.parent().parent().parent().parent()"  # root-after from s/$d/$m/$f
P=lambda base:f"{base}.child('p').child($d).child($m).child(auth.uid)"
inc="((!data.exists() && newData.val() == 1) || newData.val() == data.val() + 1)"
fresh=lambda after:f"auth != null && !root.child('p').child($d).child($m).child(auth.uid).exists() && {P(after)}.exists()"
g=lambda after:f"{P(after)}.child('g').val()"
s_after="newData.parent().parent().parent().parent()"
c_after="newData.parent().parent().parent().parent().parent()"
CA="newData.parent().parent().parent().parent().child('c').child($d).child($m).child(newData.child('c').val())"   # بعد الكتابة
CR="root.child('c').child($d).child($m).child(newData.child('c').val())"                                        # قبل الكتابة
rules={"rules":{
 ".read":False,".write":False,
 "p":{"$d":{"$m":{"$u":{
   ".read":"auth != null && auth.uid == $u",   # المشجع يتأكد إن نتيجته انحفظت (لو انقطع الاتصال قبل التأكيد)
   ".write":"auth != null && auth.uid == $u && !data.exists()",
   # «تحدي الخبير» (pro) ينفتح بعد لاعب اليوم: نتيجته ما تنقبل إلا من مشجع عنده نتيجة لاعب اليوم في نفس اليوم
   ".validate":("newData.hasChildren(['g','c','d']) && ($m == 'easy' || ($m == 'pro' && newData.parent().parent().child('easy').child($u).exists())) && $d.matches(/^[0-9]{1,4}$/)"
     " && newData.child('d').isNumber() && $d == '' + newData.child('d').val()"
     # النتيجة تنقبل في يومها بس، مع سماح 15 دقيقة بعد 12 بالليل (اللي خلّص 11:59 والطلب وصل متأخر)
     f" && now >= {L} + (newData.child('d').val() - 1) * {DAYMS} && now < {L} + newData.child('d').val() * {DAYMS} + {GRACE}"
     # نتيجة الخبير لازم تكون لنفس نادي نتيجة لاعب اليوم (عشان نقاطه تنحسب لنفس الجمهور اللي انحسبت له لعبته)
     " && ($m == 'easy' || newData.child('c').val() == newData.parent().parent().child('easy').child($u).child('c').val())"
     " && newData.child('g').isNumber() && newData.child('g').val() % 1 == 0 && newData.child('g').val() >= 0 && newData.child('g').val() <= 6"
     f" && newData.child('c').isString() && newData.child('c').val().matches(/^({CL})?$/)"
     " && newData.parent().parent().parent().parent().child('s').child($d).child($m).child('n').val() == (root.child('s').child($d).child($m).child('n').exists() ? root.child('s').child($d).child($m).child('n').val() : 0) + 1"
     # اللعبة لازم تنحسب لناديها كاملة: لعبة +1 دايماً، ونقاط +(7 − المحاولات) لو عرفه (ما يقدر يرسل الفوز ويخفي الخسارة)
     f" && (newData.child('c').val() == '' || ({CA}.child('n').val() == ({CR}.child('n').exists() ? {CR}.child('n').val() : 0) + 1"
     f" && (newData.child('g').val() == 0 || {CA}.child('t').val() == ({CR}.child('t').exists() ? {CR}.child('t').val() : 0) + 7 - newData.child('g').val())))"),
   # t (اختياري): وقت السيرفر لحظة الحل، لفك التعادل في «نجوم الأسبوع» (الأسبق)
   "d":{".validate":True},"g":{".validate":True},"c":{".validate":True},"t":{".validate":"newData.val() == now"},
   # sec (اختياري): كم ثانية أخذ من فتح التحدي لين خلّص — لكسر التعادل الأخير (الأسرع). ينقاس في التلفون
   "sec":{".validate":"newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 0 && newData.val() <= 86400"},
   # h (اختياري): تخميناته بالترتيب، عشان لو التلفون ضيّع حفظ اللعبة (سكّر التطبيق بسرعة) ترجع له نفس اللعبة من السيرفر، وما يلعبها مرة ثانية
   "h":{"$i":{".validate":"$i.matches(/^[0-5]$/) && newData.isString() && newData.val().length <= 80"}},"$other":{".validate":False}}}}},
 "s":{".read":True,"$d":{"$m":{"$f":{
   ".write":fresh(s_after),
   ".validate":f"newData.isNumber() && {inc} && ($f == 'n' || ($f == 'w' && {g(s_after)} > 0) || $f == 'g' + {g(s_after)})"}}}},
 "c":{".read":True,"$d":{"$m":{"$c":{
   "n":{".write":fresh(c_after),
        ".validate":f"newData.isNumber() && {inc} && {P(c_after)}.child('c').val() == $c"},
   "t":{".write":fresh(c_after),
        ".validate":f"newData.isNumber() && {P(c_after)}.child('c').val() == $c && {g(c_after)} > 0 && newData.val() == (data.exists() ? data.val() : 0) + 7 - {g(c_after)}"},
   "$o":{".validate":False}}}}}
}}
# ── جواب «لاعب اليوم» ── q/<day> = رقم اللاعب. كل يوم يتقرى بس من بدايته (12 بالليل الإمارات)، والكتابة لحساب الخدمة بس.
# عشان محد يعرف جواب يوم قبل ما يجي (الجدول مب في ملفات الموقع)
rules["rules"]["q"]={str(d):{".read":f"now >= {L + (d - 1) * DAYMS}"} for d in range(1,401)}
# ── «قيّم اللاعبين» ── $k = <match_id>_<kickoff ms>
# rv/$k/$u  سجل الجهاز (مقفول): {t: وقت البداية, r: {$p: 1..10} أو z: {n, v} لو كلها نفس الرقم (ما يدخل المعدل), st: نجم المباراة}
# ra/$k/$p = {n: عدد, s: مجموع}   rs/$k/$p = أصوات نجم المباراة   rn/$k = عدد المقيّمين  (كلها مقروءة)
H=3600000
RV=lambda after:f"{after}.child('rv').child($k).child(auth.uid)"
rfresh=lambda after:f"auth != null && !root.child('rv').child($k).child(auth.uid).exists() && {RV(after)}.exists()"
ra_after="newData.parent().parent().parent().parent()"
rs_after="newData.parent().parent().parent()"
rn_after="newData.parent().parent()"
PID="/^c?[0-9]{1,7}$/"
rules["rules"].update({
 "rv":{"$k":{"$u":{
   ".write":"auth != null && auth.uid == $u && !data.exists()",
   ".validate":("newData.hasChild('t') && (newData.hasChild('r') != newData.hasChild('z')) && $k.matches(/^[0-9]{3,8}_[0-9]{13}$/)"
     " && newData.child('t').isNumber() && $k.endsWith('_' + newData.child('t').val())"
     f" && now >= newData.child('t').val() + {100*60000} && now < newData.child('t').val() + {50*H}"
     f" && newData.parent().parent().parent().child('rn').child($k).val() == (root.child('rn').child($k).exists() ? root.child('rn').child($k).val() : 0) + 1"),
   "t":{".validate":True},
   # كل لاعب تقيّمه لازم يزيد عدده +1 ومجموعه بنفس التقييم (ما ينفع مجموع بدون عدد)
   "r":{"$p":{".validate":(f"$p.matches({PID}) && newData.isNumber() && newData.val() >= 1 && newData.val() <= 10 && newData.val() % 1 == 0"
     " && newData.parent().parent().parent().parent().parent().child('ra').child($k).child($p).child('n').val() == (root.child('ra').child($k).child($p).child('n').exists() ? root.child('ra').child($k).child($p).child('n').val() : 0) + 1"
     " && newData.parent().parent().parent().parent().parent().child('ra').child($k).child($p).child('s').val() == (root.child('ra').child($k).child($p).child('s').exists() ? root.child('ra').child($k).child($p).child('s').val() : 0) + newData.val()")}},
   "st":{".validate":f"newData.isString() && newData.val().matches({PID})"},
   # كل التقييمات نفس الرقم (11 أو أكثر): عدد ورقم بس، وما يدخل المعدل (قرار إبراهيم 4 ديسمبر)
   "z":{".validate":"newData.hasChildren(['n','v']) && newData.child('n').isNumber() && newData.child('n').val() >= 11 && newData.child('n').val() <= 40 && newData.child('v').isNumber() && newData.child('v').val() >= 1 && newData.child('v').val() <= 10 && newData.child('v').val() % 1 == 0",
        "n":{".validate":True},"v":{".validate":True},"$o":{".validate":False}},
   "$other":{".validate":False}}}},
 "rn":{".read":True,"$k":{".write":rfresh(rn_after),".validate":f"newData.isNumber() && {inc}"}},
 "ra":{".read":True,"$k":{"$p":{
   "n":{".write":rfresh(ra_after),".validate":f"newData.isNumber() && {inc} && {RV(ra_after)}.child('r').child($p).exists()"},
   "s":{".write":rfresh(ra_after),".validate":f"newData.isNumber() && newData.val() == (data.exists() ? data.val() : 0) + {RV(ra_after)}.child('r').child($p).val()"},
   "$o":{".validate":False}}}},
 "rs":{".read":True,"$k":{"$p":{".write":rfresh(rs_after),".validate":f"newData.isNumber() && {inc} && {RV(rs_after)}.child('st').val() == $p"}}},
})
# ── هوية المشجع ── f/$u = {c: النادي أو none, n: الاسم الاختياري}   fc/$c = عدد مشجعي النادي (مقروء)
FCL=CL+"|none"
S0=1785528000000; YMS=31557600000   # 1 أغسطس 2026 00:00 الإمارات · سنة = 365.25 يوم
KEEPX="newData.child('x').val() == data.child('x').val()"
# حساب المدير (Claude): يقرا f ويقدر يشيل حسابات وهمية ويصحح fc. الحساب مجهول ومفتاحه برا المستودع
ADMIN=os.environ.get("ADMIN","Vt7pBIwn9jhQCI2LSORFpnU3aCa2"); ISADM=f"auth != null && auth.uid == '{ADMIN}'"
rules["rules"].update({
 "f":{".read":ISADM,"$u":{
   ".read":"auth != null && auth.uid == $u",
   # المشجع ما يقدر يمسح بطاقته (كان يسمح بتغيير النادي بلا حد)؛ المسح للمدير بس
   ".write":f"(auth != null && auth.uid == $u && newData.exists()) || ({ISADM} && !newData.exists())",
   ".validate":(f"newData.hasChildren(['c','t']) && newData.child('c').isString() && newData.child('c').val().matches(/^({FCL})$/)"
     " && (data.child('c').val() == newData.child('c').val() || newData.parent().parent().child('fc').child(newData.child('c').val()).val() == (root.child('fc').child(newData.child('c').val()).exists() ? root.child('fc').child(newData.child('c').val()).val() : 0) + 1)"
     # تغيير النادي: الجديد +1 والقديم −1 مع بعض (عدد المشجعين ما يتضخم)
     " && (!data.child('c').exists() || data.child('c').val() == newData.child('c').val() || newData.parent().parent().child('fc').child(data.child('c').val()).val() == root.child('fc').child(data.child('c').val()).val() - 1)"
     # تغيير النادي: 24 ساعة تعديل بعد كل اختيار، وبعدها تغيير واحد في الموسم (x = رقم الموسم اللي غيّر فيه).
     # الموسم يبدا 1 أغسطس (S0 = 1 أغسطس 2026 بتوقيت الإمارات) ويتجدد كل سنة تلقائياً. «محايد» يختار نادي أي وقت.
     f" && (!data.child('t').exists() ? newData.child('t').val() == now && {KEEPX}"
     f" : data.child('c').val() == newData.child('c').val() ? newData.child('t').val() == data.child('t').val() && {KEEPX}"
     f" : now - data.child('t').val() < {DAYMS} ? newData.child('t').val() == data.child('t').val() && {KEEPX}"
     f" : data.child('c').val() == 'none' ? newData.child('t').val() == now && {KEEPX}"
     f" : (!data.child('x').exists() || now >= {S0} + (data.child('x').val() + 1) * {YMS}) && newData.child('t').val() == now"
     f" && newData.child('x').isNumber() && now >= {S0} + newData.child('x').val() * {YMS} && now < {S0} + (newData.child('x').val() + 1) * {YMS})"),
   "c":{".validate":True},
   "n":{".validate":"newData.isString() && newData.val().length <= 16"},
   "t":{".validate":"newData.isNumber()"},
   "x":{".validate":"newData.isNumber()"},
   "$other":{".validate":False}}},
 # التسجيل (قرار إبراهيم 29 ديسمبر): fv/$u = true لو المشجع ربط بطاقته بإيميل مأكد (Google أو رابط الإيميل).
 # السيرفر يقبلها بس لو التوكن فيه إيميل مأكد، والإيميل نفسه ما ينحفظ في القاعدة. المشجع ما يقدر يمسحها؛ المدير بس.
 "fv":{".read":ISADM,"$u":{".read":"auth != null && auth.uid == $u",
   ".write":f"(auth != null && auth.uid == $u && auth.token.email_verified == true && newData.val() == true) || ({ISADM} && !newData.exists())"}},
 # حذف الحساب (قرار إبراهيم 30 ديسمبر): dl/$u = وقت الطلب. المشجع يكتبه لنفسه بس، و_tools/firebase/purge.py
 # (كل ساعة) يمسح كل بياناته (كل مسار فيه $u) وحسابه من Firebase Auth، وبعدها يمسح الطلب.
 "dl":{".read":ISADM,"$u":{".read":"auth != null && auth.uid == $u",
   ".write":f"(auth != null && auth.uid == $u && newData.val() == now) || ({ISADM} && !newData.exists())"}},
 "fc":{".read":True,"$c":{
   ".write":"auth != null",
   ".validate":(f"$c.matches(/^({FCL})$/) && newData.isNumber() && ({ISADM} && newData.val() >= 0 || "
     "(newData.parent().parent().child('f').child(auth.uid).child('c').val() == $c && root.child('f').child(auth.uid).child('c').val() != $c && newData.val() == (data.exists() ? data.val() : 0) + 1)"
     " || (root.child('f').child(auth.uid).child('c').val() == $c && newData.parent().parent().child('f').child(auth.uid).child('c').val() != $c && newData.val() == data.val() - 1))")}},
})

# ── «دوري التوقعات» ── pr/<match_id>/<uid> = {h, a, x?, c, n, w}
# كل مباراة لها قاعدة بموعدها الرسمي (من predict/data.json): الكتابة قبل الصافرة بس، والقراية للكل بعد الصافرة.
# c و n لازم يطابقون بطاقة المشجع (f/uid)، و w = وقت السيرفر (الحساب يرفض أي توقع w فيه بعد الموعد الرسمي).
# لو تغيّر موعد مباراة أو انضافت مباريات يديدة: python3 _tools/predict/build.py ثم هالملف، وتنلصق القواعد من يديد.
_pd=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','predict','data.json')
_ms=json.load(open(_pd,encoding='utf8'))['matches'] if os.path.exists(_pd) else []
FCU="root.child('f').child($u)"
NUM="newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 0 && newData.val() <= 20"
# متى يفتح التوقع (قرار إبراهيم 17 نوفمبر: الجولة الجاية بس، مب كل الجولات):
# الجولات بترتيب أول مباراة فيها؛ الجولة تفتح بعد آخر مباراة في الجولة اللي قبلها (اللي قبل أول مباراة فيها) بساعتين.
# أول جولة في الملف مفتوحة من البداية.
def _opens(ms):
  rd={}
  for m in ms: rd.setdefault(m['wk'],[]).append(m['t'])
  order=sorted(rd,key=lambda w:(min(rd[w]),w)); op={}; prev=None
  for w in order:
    t0=min(rd[w])
    if prev is None: op[w]=0
    else:
      before=[t for t in rd[prev] if t<t0]
      op[w]=(max(before) if before else min(rd[prev]))+2*3600000
    prev=w
  return op
def _pr(T,O=0):
  return {".read":f"now >= {T}","$u":{
    ".read":"auth != null && auth.uid == $u",
    ".write":f"auth != null && auth.uid == $u && now < {T}"+(f" && now >= {O}" if O else ""),
    ".validate":"newData.hasChildren(['h','a','c','n','w'])",
    "h":{".validate":NUM},"a":{".validate":NUM},
    "x":{".validate":"newData.isBoolean()"},
    "c":{".validate":f"newData.val() == ({FCU}.child('c').exists() ? {FCU}.child('c').val() : 'none')"},
    "n":{".validate":f"newData.isString() && newData.val() == ({FCU}.child('n').exists() ? {FCU}.child('n').val() : '')"},
    "w":{".validate":"newData.val() == now"},
    "$other":{".validate":False}}}
_op=_opens(_ms)
# فتح جولة بموعد يحدده إبراهيم بدال الحساب الآلي (قرار 20 نوفمبر: الجولة 7 المؤجلة تنفتح الإثنين 23 نوفمبر 8 المسا ويا «منو بيسجل؟» و«خماسي الفانتازي»)
OPEN_FIX={7:1795449600000}
for _w,_t in OPEN_FIX.items():
  if _w in _op: _op[_w]=_t
# «منو بيسجل؟» و«خماسي الفانتازي»: يشتغلون في كل جولة ينفتح توقعها من هالموعد وطالع (محد ينظلم في جولة بدت)
try: LAUNCH5=int(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','khamsa','config.json'),encoding='utf8')).get('launch') or 0) or 1795449600000
except Exception: LAUNCH5=1795449600000
LAUNCH5=int(os.environ.get('LAUNCH5') or LAUNCH5)
# مباريات جولة مؤجلة متفرقة (قرار إبراهيم 23 نوفمبر): من الجولة 7 تنفتح الحين مباراة الوصل والظفرة بس، والست الباقية (29-30 ديسمبر)
# تنفتح مثل أي جولة: بعد آخر مباراة قبلها من الجولات الثانية بساعتين. المباراة «منفصلة» لو في جولة ثانية بدت بعد أول مباراة في جولتها وقبلها.
def _mopen(ms,op):
  rd={}
  for m in ms: rd.setdefault(m['wk'],[]).append(m['t'])
  mo={}
  for m in ms:
    w=m['wk'];t0=min(rd[w])
    mids=[x for x in rd if x!=w and t0<min(rd[x])<m['t']]
    if not mids: continue
    before=[t for x in rd if x!=w for t in rd[x] if t<m['t']]
    mo[m['id']]=max(op[w],max(before)+2*3600000)
  return mo
_mo=_mopen(_ms,_op)
OPM=lambda m:_mo.get(m['id'],_op[m['wk']])
rules["rules"]["pr"]={m['id']:_pr(m['t'],OPM(m)) for m in _ms}
# نسخة من مواعيد القفل اللي في القواعد: الصفحة تقفل على الأبكر، ولوحة التحكم تنبّه لو المواعيد تغيرت
if _ms:json.dump({m['id']:m['t'] for m in _ms},open(os.path.join(os.path.dirname(_pd),'lock.json'),'w'),separators=(',',':'))
if _ms:json.dump({str(w):t for w,t in _op.items()},open(os.path.join(os.path.dirname(_pd),'open.json'),'w'),separators=(',',':'))   # متى تفتح كل جولة (للصفحة)
if _ms:json.dump(_mo,open(os.path.join(os.path.dirname(_pd),'mopen.json'),'w'),separators=(',',':'))   # مباريات تنفتح بروحها (بعد جولات ثانية)

# ── «توقّع تشكيلة ناديك» (صفحة «تشكيلتي»، قرار إبراهيم 18 نوفمبر) ──
# tp/<مباراة>/<uid> = {c: نادي المشجع، x: 11 مفتاح لاعب مفصولة بـ ~ بترتيب الخانات، f: الخطة (اختياري)، w: وقت السيرفر}
#   يتعدل لين ساعتين قبل البداية، وينفتح مع جولة التوقعات (نفس O). النادي = بطاقة المشجع ولازم يكون طرف في المباراة.
#   النقاط يحسبها _tools/fans/build.py من التشكيلة الرسمية (tashkila/lineups.json).
TPLOCK=2*3600000
def _tp(m,O=0):
  T=m['t']-TPLOCK
  return {"$u":{
    ".read":"auth != null && auth.uid == $u",
    ".write":f"auth != null && auth.uid == $u && now < {T}"+(f" && now >= {O}" if O else ""),
    ".validate":"newData.hasChildren(['c','x','w'])",
    "c":{".validate":f"newData.isString() && newData.val() == {FCU}.child('c').val() && (newData.val() == '{m['h']}' || newData.val() == '{m['a']}')"},
    "x":{".validate":"newData.isString() && newData.val().length <= 2000 && newData.val().matches(/^[^~]+(~[^~]+){10}$/)"},
    "f":{".validate":"newData.isString() && newData.val().matches(/^[0-9]-[0-9](-[0-9]){1,3}$/)"},   # الخطة (للعرض بس، ما تأثر على النقاط)
    **({"s":{".validate":"newData.isString() && newData.val().matches(/^[^~]{1,200}$/)"}} if O>=LAUNCH5 else {}),   # «منو بيسجل؟»: مفتاح اللاعب (اختياري، توقع مستقل) من الإطلاق
    "w":{".validate":"newData.val() == now"},
    "$other":{".validate":False}}}
rules["rules"]["tp"]={m['id']:_tp(m,OPM(m)) for m in _ms}

# ── «خماسي الفانتازي» (قرار إبراهيم 20 نوفمبر): k5/<جولة>/<uid> = {c: نادي البطاقة، p: {0..4: {c: نادي اللاعب، k: مفتاح اللاعب}}، cap: 0-4، w}
# الخانات: 0 حارس · 1 مدافع · 2 وسط · 3 مهاجم · 4 حر. كل لاعب يقفل مع بداية مباراة ناديه في الجولة (ما يتبدل ولا ينشال)،
# والقائد ما يتغير لو القائد القديم أو اليديد بدت مباراته. المراكز و«2 بالكثير من نفس النادي» ونادي اللاعب الحقيقي: يتأكد منها الحساب.
def _k5(ms,O):
  T={}
  for m in ms:
    for c in (m['h'],m['a']): T[c]=min(T.get(c,m['t']),m['t'])
  K=lambda x:"("+" : ".join(f"{x} == '{c}' ? {t}" for c,t in sorted(T.items()))+" : 0)"
  END=max(T.values())
  same="newData.child('c').val() == data.child('c').val() && newData.child('k').val() == data.child('k').val()"
  oc="data.parent().parent().child('p').child(data.val() + '').child('c').val()"
  nc="newData.parent().child('p').child(newData.val() + '').child('c').val()"
  return {"$u":{
    ".read":"auth != null && auth.uid == $u",
    ".write":f"auth != null && auth.uid == $u && newData.exists() && now >= {O} && now < {END}",
    ".validate":"newData.hasChildren(['c','p','cap','w'])",
    "c":{".validate":f"newData.val() == ({FCU}.child('c').exists() ? {FCU}.child('c').val() : 'none')"},
    "p":{".validate":"newData.hasChildren(['0','1','2','3','4'])",
      "$i":{".validate":("$i.matches(/^[0-4]$/) && newData.hasChildren(['c','k'])"
        f" && (({same}) || (now < {K(chr(110)+'ewData.child(\'c\').val()')} && (!data.exists() || {K('data.child(\'c\').val()')} == 0 || now < {K('data.child(\'c\').val()')})))"),
        "c":{".validate":f"newData.isString() && newData.val().matches(/^({CL})$/)"},
        "k":{".validate":"newData.isString() && newData.val().matches(/^[^~|]{1,200}$/)"},
        "$other":{".validate":False}}},
    "cap":{".validate":("newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 0 && newData.val() <= 4"
      f" && (!data.exists() || newData.val() == data.val() || (now < {K(oc.replace('data.parent().parent()','data.parent()'))} && now < {K(nc)}))")},
    "w":{".validate":"newData.val() == now"},
    "$other":{".validate":False}}}
_rd={}
for m in _ms: _rd.setdefault(m['wk'],[]).append(m)
import time as _time
_now=int(os.environ.get('NOW') or _time.time()*1000)
# حجم القواعد: الجولات المفتوحة واللي تنفتح خلال 30 يوم بس (القواعد تنعاد وتنتشر يومياً مع sync و rate)
# الخماسي في جولة مؤجلة متفرقة (قرار 23 نوفمبر): يمشي مع المباريات «المنفصلة» بس وينفتح معها (الجولة 7: الست مباريات 29–30 ديسمبر، ينفتح 25 ديسمبر)،
# ومباراة الوصل والظفرة (28 نوفمبر) ما تدخل الخماسي: لاعبينها مقفولين (ناديين بس ما يكفون 5 لاعبين).
def _k5set(w,v):
  d=[m for m in v if m['id'] in _mo]
  return (d,min(_mo[m['id']] for m in d)) if d else (v,_op[w])
_k5r={w:_k5set(w,v) for w,v in _rd.items()}
rules["rules"]["k5"]={str(w):_k5(v,o) for w,(v,o) in _k5r.items() if o>=LAUNCH5 and o<=_now+30*DAYMS and max(m['t'] for m in v)>_now-2*DAYMS}

# ── «رمز النقل» (قرار إبراهيم 18 نوفمبر): ينقل بطاقة المشجع لتلفون أو متصفح ثاني بدون تسجيل ──
# x/<sha256(الرمز)> = {u: صاحب البطاقة، c: البيانات مشفّرة بالرمز (AES-GCM)، i: IV، e: ينتهي (10 دقايق، 15 بالكثير)}
# اللي يعرف الرمز بس يوصل للمسار ويفك التشفير. ما ينقرا بعد ما ينتهي، وما في قراءة للقائمة. ينمسح بعد ما ينستخدم.
rules["rules"]["x"]={"$h":{
  ".read":"data.child('e').val() > now",
  ".write":"auth != null && (!data.exists() || data.child('u').val() == auth.uid)",
  ".validate":"$h.matches(/^[a-f0-9]{64}$/) && newData.hasChildren(['u','c','i','e'])",
  "u":{".validate":"newData.val() == auth.uid"},
  "c":{".validate":"newData.isString() && newData.val().length <= 60000"},
  "i":{".validate":"newData.isString() && newData.val().length <= 40"},
  "e":{".validate":"newData.isNumber() && newData.val() > now && newData.val() <= now + 900000"},
  "$other":{".validate":False}}}

# ── رجوع البطاقة القديمة (إصلاح 29 نوفمبر) ── rb/<البطاقة الحالية> = {u, r}
# يكتبه السيرفر بس (_tools/guard/heal.py بمفتاح المدير): البطاقة القديمة لنفس المشجع اللي انسوت له بطاقة جديدة
# بسبب غلط تجديد الدخول. ما يقراه إلا صاحب البطاقة الحالية، والصفحة (assets/fan.js heal) ترجّعه لها.
rules["rules"]["rb"]={"$u":{".read":"auth != null && auth.uid == $u"}}
# إعادة تحدي الخبير (قرار إبراهيم 3 ديسمبر): المدير يكتب rp/<uid>/<يوم> = true لمشجع لاعبه السري انشال من الدوري. يقراه صاحبه بس
rules["rules"]["rp"]={"$u":{".read":"auth != null && auth.uid == $u"}}
# إعادة شبكة اليوم (قرار إبراهيم 8 ديسمبر): المدير يكتب rg/<uid>/<يوم> = true ويمسح gp حقه. يقراه صاحبه بس
rules["rules"]["rg"]={"$u":{".read":"auth != null && auth.uid == $u"}}

# ── «رمز الاسترجاع» (20 نوفمبر، موافقة إبراهيم) ── rk/<sha256(الرمز)> = {u, c, i}
# رمز ثابت لكل بطاقة (مب مثل رمز النقل اللي ينتهي بعد 10 دقايق): لو ضاعت البطاقة من التلفون يكتبه وترجع.
# المحتوى مشفّر بالرمز نفسه. ما ينقرا إلا اللي يعرف الرمز، وما يكتب أو يمسح إلا صاحب البطاقة.
rules["rules"]["rk"]={"$h":{
  ".read":True,
  ".write":"auth != null && (data.exists() ? data.child('u').val() == auth.uid : newData.child('u').val() == auth.uid)",
  ".validate":"$h.matches(/^[a-f0-9]{64}$/) && newData.hasChildren(['u','c','i'])",
  "u":{".validate":"newData.val() == auth.uid"},
  "c":{".validate":"newData.isString() && newData.val().length <= 4000"},
  "i":{".validate":"newData.isString() && newData.val().length <= 40"},
  "$other":{".validate":False}}}

# ── عداد الإحصائيات الخاص (موافقة إبراهيم 16 نوفمبر) ── v/<يوم>/{t,u,r,p/<قسم>,s/<أغنية>/<حدث>}
# زيادة +1 بس لكل طلب. القراءة مفتوحة مثل s و c (أرقام مجمعة بدون أي بيانات شخصية، واللوحة ما فيها تسجيل دخول Firebase).
VINC=f"newData.isNumber() && {inc}"
SECS="home|mano|predict|fans|rate|songs|tashkila|grid|khamsa|match"
rules["rules"]["v"]={".read":True,"$d":{
  ".validate":"$d.matches(/^[1-9][0-9]{0,2}$/)",
  "t":{".write":True,".validate":VINC},"u":{".write":True,".validate":VINC},"r":{".write":True,".validate":VINC},
  "p":{"$s":{".write":True,".validate":f"$s.matches(/^({SECS})$/) && {VINC}"}},
  "s":{"$id":{"$e":{".write":True,".validate":f"$id.matches(/^[a-z0-9-]{{1,20}}$/) && $e.matches(/^(play|dl|share)$/) && {VINC}"}}},
  "$other":{".validate":False}}}

# ── «شبكة الدوري» (قرار إبراهيم 17 نوفمبر) ──
# gq/<يوم> = {r: الأندية، c: الشروط، a: {خانة: [أجوبة]}، n: رقم الشبكة} — يتقرى بس من 12 بالليل حقه، والكتابة لحساب الخدمة
# gp/<يوم>/<uid> = {c: النادي، n: عدد المحاولات (1..9)، a/<1..9> = {k: الخانة، p: اللاعب، d: اليوم، t: وقت السيرفر}، s: الثواني}
#   كل محاولة تنكتب مرة وحدة وبالترتيب (ما ينمسح الغلط)، و9 بالكثير، وفي يومها بس. الصح والغلط يحسبه build من gq.
# gc/<يوم>/<خانة>/<لاعب> و gn/<يوم>/<خانة> = عدادات الاختيارات (للنسب)، +1 بس ومع محاولة يديدة لنفس الخانة واللاعب
rules["rules"]["gq"]={str(d):{".read":f"now >= {L + (d - 1) * DAYMS}"} for d in range(1,401)}
GPU="root.child('gp').child($d).child(auth.uid)"
def _gaft(levels):
  return "newData"+".parent()"*levels+f".child('gp').child($d).child(auth.uid)"
def _gentry(levels):
  a=_gaft(levels); return f"{a}.child('a').child('' + {a}.child('n').val())"
def _gfresh(levels):
  a=_gaft(levels); return f"auth != null && ({GPU}.child('n').exists() ? {GPU}.child('n').val() : 0) + 1 == {a}.child('n').val()"
rules["rules"]["gp"]={"$d":{"$u":{
  ".read":"auth != null && auth.uid == $u",
  ".validate":"$d.matches(/^[1-9][0-9]{0,2}$/)",
  "c":{".write":"auth != null && auth.uid == $u && !data.exists()",".validate":f"newData.isString() && newData.val().matches(/^({CL})?$/)"},
  "n":{".write":"auth != null && auth.uid == $u",
       ".validate":"newData.isNumber() && newData.val() >= 1 && newData.val() <= 9 && newData.val() == (data.exists() ? data.val() : 0) + 1"
                   " && newData.parent().child('a').child('' + newData.val()).exists()"},
  "a":{"$i":{".write":"auth != null && auth.uid == $u && !data.exists()",
       ".validate":("$i.matches(/^[1-9]$/) && newData.hasChildren(['k','p','d','t']) && newData.parent().parent().child('n').val() + '' == $i"
         f" && $d == '' + newData.child('d').val() && now >= {L} + (newData.child('d').val() - 1) * {DAYMS} && now < {L} + newData.child('d').val() * {DAYMS} + {GRACE}"),
       "k":{".validate":"newData.isString() && newData.val().matches(/^[0-2][0-2]$/)"},
       "p":{".validate":"newData.isString() && newData.val().matches(/^[a-z0-9-]{1,80}$/)"},
       "d":{".validate":"newData.isNumber()"},"t":{".validate":"newData.val() == now"},
       "$other":{".validate":False}}},
  "s":{".write":"auth != null && auth.uid == $u",".validate":"newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 0 && newData.val() <= 86400"},
  "$other":{".validate":False}}}}
rules["rules"]["gc"]={".read":True,"$d":{"$k":{"$p":{
  ".write":_gfresh(4),
  ".validate":f"newData.isNumber() && {inc} && {_gentry(4)}.child('k').val() == $k && {_gentry(4)}.child('p').val() == $p"}}}}
rules["rules"]["gn"]={".read":True,"$d":{"$k":{
  ".write":_gfresh(3),
  ".validate":f"newData.isNumber() && {inc} && {_gentry(3)}.child('k').val() == $k"}}}

# ── «باص الفريق» في دوري الجماهير (قرار إبراهيم 17 نوفمبر) ──
# «تحدي الجولة»: باص نادي المشجع باتجاه ملعب مباراته، في يوم المباراة بس، ومحاولة وحدة. اللعب الحر للتدريب وما ينحسب.
# b/<يوم>/<uid> = {m: رقم المباراة، s: الملعب، r: الطريق، k: حركات اللاعب (مضغوطة)، c: نادي المشجع، d: اليوم، t: وقت السيرفر}
#   ينكتب مرة وحدة، وفي يومه، والنادي لازم يطابق بطاقة المشجع (اللي ما اختار نادي ما يدخل التحدي).
#   النتيجة ما تنقبل من التلفون: المُعيد (_tools/bus/verify.py) يتأكد إن المباراة لنادي المشجع في هاليوم وإن الملعب ملعبها،
#   ويعيد السباق من الحركات، ويكتب bv (حساب الخدمة بس).
rules["rules"]["b"]={"$d":{"$u":{
  ".read":"auth != null && auth.uid == $u",
  ".write":"auth != null && auth.uid == $u && !data.exists()",
  ".validate":("$d.matches(/^[1-9][0-9]{0,2}$/) && newData.hasChildren(['m','s','r','k','c','d','t'])"
    f" && $d == '' + newData.child('d').val() && now >= {L} + (newData.child('d').val() - 1) * {DAYMS} && now < {L} + newData.child('d').val() * {DAYMS} + {GRACE}"),
  "m":{".validate":"newData.isString() && newData.val().matches(/^[0-9]{1,9}$/)"},
  "s":{".validate":"newData.isString() && newData.val().matches(/^[a-z]{2,12}$/)"},
  "r":{".validate":"newData.isString() && newData.val().matches(/^[a-z]{2,12}_[AB]$/)"},
  "k":{".validate":"newData.isString() && newData.val().length <= 30000 && newData.val().matches(/^[0-9a-f:,]*$/)"},
  "c":{".validate":f"newData.isString() && newData.val().matches(/^({CL})$/) && newData.val() == root.child('f').child($u).child('c').val()"},
  "d":{".validate":"newData.isNumber()"},"t":{".validate":"newData.val() == now"},
  "$other":{".validate":False}}}}
rules["rules"]["bv"]={".read":True}   # نتايج المُعيد (مقروءة للكل، الكتابة لحساب الخدمة بس)
# g = المنطقة الزمنية لتلفون صاحب بطاقة المشجع (مثل Asia/Dubai) — نعرف منها داخل الإمارات أو برا. القراءة للمدير بس،
# واللوحة تعرض أرقام مجمعة بس (fans/geo.json) بدون أسماء
rules["rules"]["g"]={".read":ISADM,"$u":{".write":"auth != null && auth.uid == $u",
   ".validate":"newData.isString() && newData.val().length <= 40 && newData.val().matches(/^[A-Za-z_]+(\\/[A-Za-z0-9_+-]+){0,2}$/)"}}

# r = سجل خاص بنهاية كل لعبة في «منو اللاعب» (فاز أو خسر، بنادي أو بدون) + بصمة جهاز مختصرة مجهولة (dv)
# الهدف: نرصد «الكشّاف» (حساب ثاني بنفس التلفون يخسر عشان يطلع الاسم، وبعدها فوز من أول محاولة). القراءة للمدير بس
rules["rules"]["r"]={".read":ISADM,"$d":{"$m":{"$u":{
   ".write":"auth != null && auth.uid == $u && !data.exists()",
   ".validate":("newData.hasChildren(['d','g','dv','t']) && $m.matches(/^(easy|pro)$/) && $d.matches(/^[0-9]{1,4}$/)"
     f" && newData.child('d').isNumber() && $d == '' + newData.child('d').val() && now >= {L} + (newData.child('d').val() - 1) * {DAYMS} && now < {L} + newData.child('d').val() * {DAYMS} + {GRACE}"),
   "d":{".validate":True},
   "g":{".validate":"newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 0 && newData.val() <= 6"},
   "dv":{".validate":"newData.isString() && newData.val().matches(/^[0-9a-f]{12}$/)"},
   "t":{".validate":"newData.val() == now"},
   "$other":{".validate":False}}}}}

# ── «علم الاتحاد» (صفحة عيد الاتحاد الـ55، el3azy.com/alam — مستودع مستقل) ──
# مستقل تماماً عن باقي المنصة: يقرا ويكتب تحت alam/ بس.
# alam/g/$u = {e: الإمارة، m: رقم الرسالة (من قائمة ثابتة، ما في كتابة حرة)، c: النادي (اختياري)، t: وقت السيرفر} — بصمة وحدة لكل جهاز، ما تنمسح ولا تتعدل
# alam/t = {n: عدد البصمات، e/$e: لكل إمارة، c/$c: لكل نادي} — مقروءة، وكل عداد +1 بس ويا بصمة يديدة في نفس الطلب
EM="ad|dxb|shj|ajm|uaq|rak|fuj"
AG=lambda after:f"{after}.child('g').child(auth.uid)"
afresh=lambda after:f"auth != null && !root.child('alam').child('g').child(auth.uid).exists() && {AG(after)}.exists()"
AT0="root.child('alam').child('t')"
a2="newData.parent().parent()"; a3="newData.parent().parent().parent()"
rules["rules"]["alam"]={
 "g":{".read":True,".indexOn":["t"],"$u":{
   ".write":"auth != null && auth.uid == $u && !data.exists() && now < 1796846400000",   # «بصمة وطن» تسكّرت 10 ديسمبر 2026 الساعة 12 بالليل (الإمارات)
   # بصمة يديدة: العدادات لازم تزيد ويا البصمة. تعديل لاحق: بس الاسم (n) ينضاف مرة وحدة، والباقي ما يتغير
   ".validate":("newData.hasChildren(['e','m','t']) && (data.exists() ? (newData.child('e').val() == data.child('e').val() && newData.child('m').val() == data.child('m').val() && newData.child('t').val() == data.child('t').val() && newData.child('c').val() == data.child('c').val()) : ("
     f"{a2}.child('t').child('n').val() == ({AT0}.child('n').exists() ? {AT0}.child('n').val() : 0) + 1"
     f" && {a2}.child('t').child('e').child(newData.child('e').val()).val() == ({AT0}.child('e').child(newData.child('e').val()).exists() ? {AT0}.child('e').child(newData.child('e').val()).val() : 0) + 1"
     f" && (!newData.child('c').exists() || {a2}.child('t').child('c').child(newData.child('c').val()).val() == ({AT0}.child('c').child(newData.child('c').val()).exists() ? {AT0}.child('c').child(newData.child('c').val()).val() : 0) + 1)))"),
   # الاسم (اختياري): حروف عربي أو إنجليزي ومسافات بس (ما في أرقام ولا روابط)، 2-18 حرف. ينكتب مرة وحدة، والمدير يقدر يمسحه
   "n":{".write":f"(auth != null && auth.uid == $u && !data.exists()) || ({ISADM} && !newData.exists())",
        ".validate":"newData.isString() && newData.val().matches(/^[ء-يa-zA-Z ]{2,18}$/)"},
   "e":{".validate":f"newData.isString() && newData.val().matches(/^({EM})$/)"},
   "m":{".validate":"newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 0 && newData.val() <= 11"},
   "c":{".validate":f"newData.isString() && newData.val().matches(/^({CL})$/)"},
   "t":{".validate":"newData.val() == now"},
   "$other":{".validate":False}}},
 "t":{".read":True,
   "n":{".write":afresh(a2),".validate":f"newData.isNumber() && {inc}"},
   "e":{"$e":{".write":afresh(a3),".validate":f"newData.isNumber() && {inc} && {AG(a3)}.child('e').val() == $e"}},
   "c":{"$c":{".write":afresh(a3),".validate":f"newData.isNumber() && {inc} && {AG(a3)}.child('c').val() == $c"}},
   "$o":{".validate":False}}}

# ── «أول 55» ليلة عيد الاتحاد الـ55 (قرار إبراهيم 1 ديسمبر) ── شارة في بطاقة المشجع، بدون نقاط
# e55/u/<uid> = رقمه (1..55) · e55/s/<رقم> = {t: وقت السيرفر، c: النادي}. الأرقام بالترتيب بدون فراغ (رقم n ما ينكتب إلا بعد n-1)،
# كل بطاقة رقم واحد، وكل رقم لبطاقة وحدة، وبس من 12 بالليل 2 ديسمبر لين نهاية 3 ديسمبر (وقت السيرفر).
E55=int(os.environ.get("E55","1796155200000")); E55END=E55+2*DAYMS
E55OPEN=f"now >= {E55} && now < {E55END}"
UV="newData.parent().parent().child('u').child(auth.uid).val()"
rules["rules"]["e55"]={
 "s":{".read":True,"$k":{
   ".write":f"auth != null && !data.exists() && {E55OPEN} && '' + {UV} == $k",
   # {t: وقت السيرفر، c: نادي المشجع (لسباق الجماهير)} — بدون أي معرّف
   # قرار إبراهيم: البطاقة الذهبية بس للي كاتب اسمه (حرفين أو أكثر) ومختار ناديه في بطاقة المشجع (f/<uid>)، والنادي نفسه اللي في بطاقته
   ".validate":("newData.hasChildren(['t','c']) && $k.matches(/^([1-9]|[1-4][0-9]|5[0-5])$/)"
     " && root.child('f').child(auth.uid).child('c').val() == newData.child('c').val()"
     " && root.child('f').child(auth.uid).child('n').isString() && root.child('f').child(auth.uid).child('n').val().length >= 2"),
   "t":{".validate":"newData.val() == now"},
   "c":{".validate":f"newData.isString() && newData.val().matches(/^({CL})$/)"},
   "$o":{".validate":False}}},
 "u":{"$u":{
   ".read":"auth != null && auth.uid == $u",
   ".write":f"auth != null && auth.uid == $u && !data.exists() && {E55OPEN}",
   ".validate":("newData.isNumber() && newData.val() % 1 == 0 && newData.val() >= 1 && newData.val() <= 55"
     " && !root.child('e55').child('s').child('' + newData.val()).exists()"
     " && newData.parent().parent().child('s').child('' + newData.val()).exists()"
     " && (newData.val() == 1 || root.child('e55').child('s').child('' + (newData.val() - 1)).exists())")}}}

# ── 🧢 جائزة ROVE لدوري التوقعات (قرار إبراهيم 6 ديسمبر، v3.9، README القسم 3أ) ──
# adm/<uid> = true: حساب إبراهيم في لوحة الإحصائيات (يكتبه حساب الخدمة بس: _tools/guard/adm_grant.py)
# admq/<uid> = {t}: طلب ربط تلفون إبراهيم باللوحة (يكتبه صاحبه، ما ينقرا إلا للمدير)
# prize/state, prize/win: يكتبها حساب الخدمة (_tools/predict/prize.py). prize/win/<الجولة> = {u, d} العرض المفتوح
# prize/claim/<الجولة>/<uid>: بيانات التوصيل. يكتبها الفايز بس، مرة وحدة، قبل المهلة. يقراها المدير وإبراهيم بس
# prize/st/<الجولة> و prize/dq/<الجولة>/<uid>: حالة التوصيل والاستبعاد (المدير وإبراهيم)
IBR="(auth != null && root.child('adm').child(auth.uid).val() == true)"
PADM=f"({ISADM} || {IBR})"
EMS="abudhabi|dubai|sharjah|ajman|uaq|rak|fujairah"
CAPS="1.1|1.2|1.3|1.4|1.5"
rules["rules"]["adm"]={".read":ISADM,"$u":{".read":"auth != null && auth.uid == $u"}}
rules["rules"]["admq"]={".read":ISADM,"$u":{".write":"auth != null && auth.uid == $u",
   ".validate":"newData.hasChildren(['t'])","t":{".validate":"newData.val() == now"},"$o":{".validate":False}}}
rules["rules"]["prize"]={
 "state":{".read":PADM},
 "win":{".read":PADM},
 "claim":{".read":PADM,"$r":{"$u":{
   ".write":(f"(auth != null && auth.uid == $u && !data.exists()"
             " && root.child('prize').child('win').child($r).child('u').val() == auth.uid"
             " && now <= root.child('prize').child('win').child($r).child('d').val())"
             f" || ({PADM} && data.exists())"),
   ".validate":"newData.hasChildren(['nm','em','cap','t']) && $r.matches(/^([0-9]{1,2}|S)$/) && (data.exists() || newData.hasChildren(['ph','ad','ok']))",
   "nm":{".validate":"newData.isString() && newData.val().length >= 2 && newData.val().length <= 40"},
   # التلفون والعنوان ينمسحون بعد التوصيل (المدير)، فمب شرط وقت التعديل
   "ph":{".validate":"newData.isString() && newData.val().matches(/^05[0-9]{8}$/)"},
   "em":{".validate":f"newData.isString() && newData.val().matches(/^({EMS})$/)"},
   "ad":{".validate":"newData.isString() && newData.val().length >= 6 && newData.val().length <= 200"},
   "cap":{".validate":f"newData.isString() && newData.val().matches(/^({CAPS})$/)"},
   "col":{".validate":"newData.isString() && newData.val().length <= 20"},
   "ok":{".validate":"newData.val() == true"},
   "t":{".validate":"data.exists() ? newData.val() == data.val() : newData.val() == now"},
   "$o":{".validate":False}}}},
 "st":{".read":PADM,"$r":{".write":PADM,".validate":"newData.isString() && newData.val().matches(/^(sent|done)$/)"}},
 "dq":{".read":PADM,"$r":{"$u":{".write":PADM,".validate":"newData.val() == true"}}},
}

# ── «يوم المباراة» · أنا رايح الملعب (15 ديسمبر) — خدمة بدون نقاط ──
# mdv/$m/$u = {c: نادي المشجع, t: وقت السيرفر}  مرة وحدة لكل مشجع لكل مباراة (مقفول، صاحبه بس يقراه)
# mdc/$m/$c = عدد اللي أكدوا حضورهم من جمهور النادي (مقروء للكل) — يزيد +1 مع mdv بنفس الطلب
GV=lambda after:f"{after}.child('mdv').child($m).child(auth.uid)"
gfresh=lambda after:f"auth != null && !root.child('mdv').child($m).child(auth.uid).exists() && {GV(after)}.exists()"
rules["rules"].update({
 "mdv":{"$m":{"$u":{
   ".read":"auth != null && auth.uid == $u",
   ".write":"auth != null && auth.uid == $u && !data.exists()",
   ".validate":f"$m.matches(/^[0-9]{{3,8}}$/) && newData.hasChildren(['c','t']) && newData.parent().parent().parent().child('mdc').child($m).child(newData.child('c').val()).val() == (root.child('mdc').child($m).child(newData.child('c').val()).exists() ? root.child('mdc').child($m).child(newData.child('c').val()).val() : 0) + 1",
   "c":{".validate":f"newData.isString() && newData.val().matches(/^({CL})$/)"},
   "t":{".validate":"newData.val() == now"},
   "$o":{".validate":False}}}},
 "mdc":{".read":True,"$m":{"$c":{".write":gfresh("newData.parent().parent().parent()"),
   ".validate":f"newData.isNumber() && {inc} && $c.matches(/^({CL})$/) && "+GV("newData.parent().parent().parent()")+".child('c').val() == $c"}}},
})

# ── رموز استرجاع يسويها السيرفر لمشجع ضاعت بطاقته (_tools/guard/restore.py، 15 ديسمبر) ──
# rkq/<أول 12 حرف من البطاقة> = {k: الرمز، n: الاسم، c: النادي، t}  يقراها إبراهيم بس من لوحة الإحصائيات، ويمسحها بعد ما يسلّم الرمز
rules["rules"]["rkq"]={".read":PADM,"$k":{".write":f"{PADM} && !newData.exists()"}}

json.dump(rules,open('rules.json','w'),ensure_ascii=False,separators=(',',':'))

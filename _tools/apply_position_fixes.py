# يطبّق _tools/position_fixes.json على قوائم «اختار تشكيلتك» (المراكز)، والجنسية الرياضية على «منو اللاعب؟»
import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=json.load(open(f'{R}/_tools/position_fixes.json'))
t=json.load(open(f'{R}/tashkila/squads.json'));m=json.load(open(f'{R}/mano/data.json'))
M2={'GK':'GK','DEF':'DF','MID':'MD','FWD':'FW'};CLUBMAP={'shabab':'shababahli'}
byid={p['id']:p for p in m['players']};log=[]
for c in [t['national']]+t['clubs']:
  fx=F.get(c['id'],{})
  for p in c['p']:
    new=fx.get(str(p[0])) if not any(k.startswith('name:') for k in fx) else next((v for k,v in fx.items() if k.startswith('name:') and p[1].startswith(k[5:])),None)
    if not new or p[2]==new: continue
    log.append(f"{c['id']} #{p[0]} {p[1]}: {p[2]} -> {new}");p[2]=new
    if c['id']=='uae_nt': continue
    mc=CLUBMAP.get(c['id'],c['id'])
    mp=byid.get(p[5]) if p[5] else None
    if not mp: mp=next((x for x in m['players'] if x['c']==mc and str(x.get('no'))==str(p[0])),None)
    # «منو اللاعب؟» والشبكة يستخدمون المركز المسجل في الرابطة (اللي يشوفه المشجع في موقعها)، فالتصحيح هني لـ«اختار تشكيلتك» بس
# نظام المراكز v4.0 (قرار إبراهيم 6 ديسمبر 2026) — يحل محل v3.8 تحت للمركز الأساسي والثاني (التفاصيل في decide و second):
#   قرار إبراهيم ← كل المصادر متفقة ← أكثر مركز بدأ فيه هالموسم ← المواسم اللي طافت ← مسيرته ← التسجيل · الثاني = التسجيل لو يختلف
# (القديم) نظام المراكز v3.8 (قرار إبراهيم 4 ديسمبر 2026):
# المركز الأساسي p = قرار إبراهيم (_mano) ← وإلا ثلاث أصوات: مسيرته (FotMob، كل أنديته) + تسجيله (الرابطة، ولو ناقص الاتحاد)
#   + مبارياته في الدوري قبل هالموسم (تشكيلات الرابطة 2023-2026، الأغلبية من مباراتين أو أكثر). اللاعب الجديد على الدوري: مبارياته هالموسم بدالها.
#   كلهم متفقين أو اثنين من ثلاثة = نعتمد. اختلاف بدون أغلبية = يبقى مركزه الحالي وينكتب في السجل «يحتاج قرار إبراهيم».
#   مباريات هالموسم ما تغيّر المركز الأساسي للاعب اللي لعب في الدوري قبل.
# المركز الثاني p2 = قرار إبراهيم (_mano2) ← مركز ثاني بدأ فيه هالموسم مباراتين أو أكثر ← المركز الثاني الموجود ← مركزه الأساسي القديم لو تغيّر وبدأ فيه 3+ قبل هالموسم. الحارس ما له مركز ثاني
# المركز التفصيلي pd (ظهير أيسر، جناح أيمن...) من هالموسم أو الموسم اللي طاف، بشرط يكون من نفس الخط
# لا نعتمد على ترانسفير ماركت أبداً (قرار إبراهيم 4 ديسمبر)
import collections
SY=f'{R}/_tools/sync'
CAR={}
SEA=json.load(open(f'{SY}/season_pos.json',encoding='utf8')) if os.path.exists(f'{SY}/season_pos.json') else {}
PRV=json.load(open(f'{SY}/prev_pos.json',encoding='utf8')) if os.path.exists(f'{SY}/prev_pos.json') else {}
FAP=json.load(open(f'{SY}/fa_pos.json',encoding='utf8')) if os.path.exists(f'{SY}/fa_pos.json') else {}
CRR=json.load(open(f'{SY}/fotmob_career.json',encoding='utf8')) if os.path.exists(f'{SY}/fotmob_career.json') else {}
PREV_SEASONS=['2023-2024','2024-2025','2025-2026'];NOW_SEASON='2026-2027'
def lineups(seasons):
  o={}
  for s_ in seasons:
    fp=f'{SY}/league_lineups_{s_}.json'
    if not os.path.exists(fp): continue
    for rows in json.load(open(fp,encoding='utf8')).values():
      for c_,pid_,pos_ in rows:
        if pos_!='GK': o.setdefault(pid_,collections.Counter())[pos_]+=1
  return o
LPREV=lineups(PREV_SEASONS);LNOW=lineups([NOW_SEASON])
def maj(c,mn=2):
  if not c or sum(c.values())<mn: return None
  top=max(c.values());t=[k for k,v in c.items() if v==top];return t[0] if len(t)==1 else None
def career(pid):
  cc=CRR.get(pid) or {};n=cc.get('n') or {}
  v=cc.get('main') or (max(n,key=n.get) if n and sum(n.values())>=3 else None)
  return None if v=='GK' else v
def decide(pid,reg,cur):
  """(المركز، المصدر) · v4.0 (قرار إبراهيم 6 ديسمبر):
  كل المصادر المتوفرة متفقة (الرابطة، الاتحاد، FotMob، هالموسم، المواسم اللي طافت) = هذا مركزه.
  غير كذا: المركز اللي بدأ فيه أكثر هالموسم ← لو ما لعب هالموسم (أو تعادل): المواسم اللي طافت ← لو لاعب جديد: مسيرته في FotMob ← التسجيل.
  التسجيل (الرابطة والاتحاد) يصير مركزه الثاني (second)."""
  if MANO.get(pid): return MANO[pid],'mano'
  if reg=='GK' or cur=='GK' and not LNOW.get(pid) and not LPREV.get(pid): return ('GK' if reg=='GK' else cur),'reg'
  now=maj(LNOW.get(pid),1);prev=maj(LPREV.get(pid),1);cm=career(pid)
  have=[v for v in (REGL.get(pid),FAP.get(pid),cm,now,prev) if v and v!='GK']
  if have and len(set(have))==1: return have[0],'agree'
  if now: return now,'season'
  if prev: return prev,'prev'
  if cm: return cm,'career'
  return reg,'reg'
def second(pid,p,old,oldp=None):
  if p=='GK': return None
  if MANO2.get(pid) and MANO2[pid]!=p: return MANO2[pid]
  # v4.0 (قرار إبراهيم 6 ديسمبر): التسجيل في الرابطة والاتحاد = المركز الثاني لو يختلف عن الأساسي
  rg=REGL.get(pid) or FAP.get(pid)
  if rg and rg not in (p,'GK'): return rg
  oth=sorted(((v,k) for k,v in (LNOW.get(pid) or {}).items() if k!=p and v>=2),reverse=True)
  if oth: return oth[0][1]
  LP=LPREV.get(pid) or {};tot=sum(LP.values())
  pr=sorted(((v,k) for k,v in LP.items() if k not in (p,'GK') and v>=3 and v>=0.2*tot),reverse=True)
  if pr: return pr[0][1]   # بدأ بمركز ثاني في المواسم اللي طافت: 3 مباريات أو أكثر وخُمس مبارياته على الأقل (قرار إبراهيم 5 ديسمبر)
  cm=career(pid)
  if cm and cm not in (p,'GK'): return cm   # مسيرته في FotMob بمركز ثاني (قرار إبراهيم 5 ديسمبر)
  if old and old not in (p,'GK'): return old
  # المركز الأساسي تغيّر: القديم يصير الثاني لو بدأ فيه 3 مباريات أو أكثر في المواسم اللي طافت
  if oldp and oldp not in (p,'GK') and (LPREV.get(pid) or {}).get(oldp,0)>=3: return oldp
  return None
MANO={k:v for k,v in F.get('_mano',{}).items() if not k.startswith('_')}
MANO2={k:v for k,v in F.get('_mano2',{}).items() if not k.startswith('_')}
TMR={}
RC={'cb':'DF','lb':'DF','rb':'DF','lwb':'DF','rwb':'DF','dm':'MD','cm':'MD','am':'MD','lm':'MD','rm':'MD','lw':'FW','rw':'FW','st':'FW','ss':'FW'}
RAR={'cb':'قلب دفاع','lb':'ظهير أيسر','rb':'ظهير أيمن','lwb':'ظهير أيسر','rwb':'ظهير أيمن','dm':'ارتكاز','am':'صانع ألعاب','lm':'وسط أيسر','rm':'وسط أيمن',
     'lw':'جناح أيسر','rw':'جناح أيمن','st':'رأس حربة','ss':'مهاجم ثاني'}
plog=collections.Counter()
import time as _t
NOW=int(_t.time()*1000)
NOFREEZE=os.environ.get('POS_NOW')=='1'   # تطبيق فوري بقرار إبراهيم (4 ديسمبر: «نطبقه الحين مب باجر»)
REGL={x['id']:x.get('pr') for x in m['players']}
for mp in m['players']:
  OLD=(mp.get('p'),mp.get('p2'),mp.get('pd'))
  pid=mp['id'];reg=mp.get('pr') or FAP.get(pid) or mp['p'];mp['pr']=reg
  se=SEA.get(pid) or {'n':0,'cat':{},'role':{}}
  pv=PRV.get(pid) or {'n':0,'cat':{},'role':{}}
  p,src=decide(pid,reg,mp['p'])
  plog[src]+=1
  if src=='conflict': log.append(f"   يحتاج قرار إبراهيم {pid}: مسيرته {career(pid)} · تسجيله {reg} · مبارياته {dict(LPREV.get(pid) or LNOW.get(pid) or {})}")
  if mp['p']!=p: log.append(f"   {src} {pid}: {mp['p']} -> {p}")
  mp['p']=p;mp['ps']=src
  p2=second(pid,p,OLD[1],OLD[0])
  if p2: mp['p2']=p2
  else: mp.pop('p2',None)
  rl=None
  if p!='GK':
    rs=sorted(((v,k) for k,v in se['role'].items() if RC.get(k)==p),reverse=True)
    if se['n']>=3 and rs: rl=rs[0][1]
    elif pv['n']>=3 and sorted(((v,k) for k,v in pv['role'].items() if RC.get(k)==p),reverse=True): rl=sorted(((v,k) for k,v in pv['role'].items() if RC.get(k)==p),reverse=True)[0][1]
  if rl in RAR: mp['pd']=RAR[rl]
  else: mp.pop('pd',None)
  # تثبيت اليوم (قرار إبراهيم 27 نوفمبر): لو المركز تغيّر، اليوم الحالي يكمل على القديم ويتغيّر من بداية اليوم القادم
  # (صفحة «منو اللاعب؟» تقرا pz لو وقت التغيير بعد بداية اليوم)، عشان التلميح والألوان ما يتغيرون وسط اليوم
  NEW=(mp.get('p'),mp.get('p2'),mp.get('pd'))
  if NEW!=OLD and OLD[0] and not NOFREEZE:
    pz=mp.get('pz')
    if not (pz and NOW-pz['t']<86400000):   # تغيير ثاني بنفس اليوم: نخلي أول نسخة
      mp['pz']={'p':OLD[0],'p2':OLD[1],'pd':OLD[2],'t':NOW}
  elif mp.get('pz') and NOW-mp['pz']['t']>2*86400000:
    mp.pop('pz')
log.append(f'   main position sources: {plog}')
# سجل المراكز (قرار إبراهيم 27 نوفمبر: النظام لكل التحديات): كل تغيير ينحفظ بوقته، عشان التحدي يحسب
# بمركز اللاعب وقت المباراة، فمحد ينظلم لو تغيّر مركز لاعبه بعد ما اختاره (الخماسي وأي تحدي قادم)
import time
HP=f'{R}/_tools/sync/pos_hist.json'
H=json.load(open(HP,encoding='utf8')) if os.path.exists(HP) else {}
now=int(time.time()*1000)
for mp in m['players']:
  h=H.setdefault(mp['id'],[])
  if not h: h.append([0,mp['p']])
  elif h[-1][1]!=mp['p']: h.append([now,mp['p']])
json.dump(H,open(HP,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
for pid,(nat,cc) in {k:v for k,v in F.get('_nat',{}).items() if not k.startswith('_')}.items():
  mp=byid.get(pid)
  if mp and (mp['nat'],mp['f'])!=(nat,cc): log.append(f"   mano {pid}: {mp['nat']} -> {nat}");mp['nat'],mp['f']=nat,cc
# توحيد إملاء الأسماء (_tools/name_fixes.json): كلمة كاملة بكلمة، في الاسم الكامل والاسم القصير
# اسم لاعب معيّن بالمعرف (ids في name_fixes.json): لما يكون الاسم العربي المسجل غلط كله (مثلاً أحمد فوزي مسجل «أحمد عبدالله»)
for pid,nm in json.load(open(f'{R}/_tools/name_fixes.json')).get('ids',{}).items():
  mp=byid.get(pid)
  if mp and mp['n']!=nm: log.append(f"   mano name {pid}: {mp['n']} -> {nm}");mp['n']=nm
NF=json.load(open(f'{R}/_tools/name_fixes.json'));W=NF['words'];SKIP=set(NF.get('_skip',[]))
PH=NF.get('phrases',{})
def fixw(s):
  if not isinstance(s,str): return s
  for a,b in PH.items(): s=s.replace(a,b)   # عبارة كاملة (مثلاً «عبد الله» ← «عبدالله») قبل الكلمات
  return ' '.join(W.get(w,w) for w in s.split(' '))
skip_ids=set();nlog=0
for c in [t['national']]+t['clubs']:
  for p in c['p']:
    if f"{c['id']}#{p[0]}" in SKIP:
      if p[5]: skip_ids.add(p[5])
      continue
    for i in (1,6):
      if len(p)>i:
        v=fixw(p[i])
        if v!=p[i]: p[i]=v;nlog+=1
for mp in m['players']:
  if mp['id'] in skip_ids: continue
  v=fixw(mp['n'])
  if v!=mp['n']: mp['n']=v;nlog+=1
log.append(f'   names: {nlog}')
# مركز واحد لكل لاعب في كل المنصة: «تشكيلتي» تاخذ مركز «منو اللاعب؟» (الرابطة + إعلانات الأندية + قرارات إبراهيم)
R2={v:k for k,v in M2.items()};ulog=0
for c in t['clubs']:
  for p in c['p']:
    mp=byid.get(p[5]) if len(p)>5 and p[5] else None
    if mp and R2.get(mp['p']) and p[2]!=R2[mp['p']]: p[2]=R2[mp['p']];ulog+=1
log.append(f'   tashkila<-mano: {ulog}')
# الاسم بعد: «منو اللاعب؟» فيه تصحيحات الأسماء (ماكلوم ← مالكوم، راحمي ← رحيمي…). نفس الاسم في «تشكيلتي» والخماسي وقيّم اللاعبين
nl=0
for c in t['clubs']:
  for p in c['p']:
    mp=byid.get(p[5]) if len(p)>5 and p[5] else None
    if mp and p[1]!=mp['n']:
      ow,nw=p[1].split(),mp['n'].split()
      if len(p)>6 and p[6]:
        for a,b in zip(ow,nw):
          if a!=b: p[6]=p[6].replace(a,b)
      p[1]=mp['n'];nl+=1
log.append(f'   tashkila names<-mano: {nl}')
json.dump(t,open(f'{R}/tashkila/squads.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(m,open(f'{R}/mano/data.json','w'),ensure_ascii=False,separators=(',',':'))
print('\n'.join(log));print(len([l for l in log if not l.startswith('   ')]),'fixes')

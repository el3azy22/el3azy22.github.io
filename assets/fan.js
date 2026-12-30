/* آيفون (تطبيق الشاشة الرئيسية): لو الكيبورد تسكر والصفحة تحركت، الصفحة تعلق ومحد يقدر يطلع لأعلاها. نرجعها بعد ما يتسكر الكيبورد */
(()=>{const re=()=>setTimeout(()=>{try{window.scrollTo(window.scrollX,window.scrollY)}catch(e){}},120);
  document.addEventListener('focusout',e=>{const t=e.target;if(t&&/^(INPUT|TEXTAREA)$/.test(t.tagName))re()},true);
  const v=window.visualViewport;if(v){let h=v.height;v.addEventListener('resize',()=>{if(v.height>h+80)re();h=v.height})}})();
/* منصة العازي · هوية المشجع (نادي + اسم اختياري) — مشتركة بين كل الصفحات
   - المحلي: el3azy_club (رمز النادي، '' = ما يشجع نادي معيّن، null = ما اختار)، el3azy_name، el3azy_fb (الحساب المجهول)
   - السيرفر: f/{uid} = {c, n} و fc/{club} = عدد مشجعي كل نادي (يقراه أي أحد) */
(()=>{
const SRC=document.currentScript&&document.currentScript.src;const ROOT=SRC?new URL('../',SRC).href:'/';
const FB={key:'AIzaSyCJVYgLTqvj2k1KnvLYo6Z1feOS4E8fj94',db:'https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app'};
const CL={ain:'العين',wahda:'الوحدة',jazira:'الجزيرة',shababahli:'شباب الأهلي',sharjah:'الشارقة',wasl:'الوصل',nasr:'النصر',baniyas:'بني ياس',ajman:'عجمان',kalba:'كلباء',khorfakkan:'خورفكان',dhafra:'الظفرة',hatta:'حتا',united:'يونايتد'};
const ORDER=Object.keys(CL);
const CREST={jazira:[1,1],sharjah:[.979,1.133],dhafra:[.92,1.106],ain:[.83,1.197],nasr:[1,1],wahda:[.91,1.176],wasl:[.973,1.165],baniyas:[1.234,.681],hatta:[.989,1.122],khorfakkan:[1.048,1.069],shababahli:[1.037,1.074],ajman:[1.154,1.016],kalba:[.995,1],united:[.995,.995]};
const crest=(c,s)=>{const f=CREST[c]||[1,1];return `<img src="${ROOT}mano/assets/${c}.png" alt="" style="width:${Math.round(s*f[0])}px;height:${Math.round(s*f[1])}px;object-fit:contain">`};
const PID={get(k,old){try{const v=localStorage.getItem('el3azy_'+k);if(v!=null)return JSON.parse(v);const o=old&&localStorage.getItem(old);return o!=null?JSON.parse(o):null}catch(e){return null}},set(k,v){try{localStorage.setItem('el3azy_'+k,JSON.stringify(v))}catch(e){}}};
const club=()=>PID.get('club','el3azy_mano_club');           // null = ما اختار
const name=()=>PID.get('name')||'';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const BAD=/(كلب|حمار|زق|خرا|منيو|شرموط|قحب|عاهر|fuck|shit|bitch)/i;
const cleanName=s=>{s=(s||'').replace(/[<>"'`\\]/g,'').replace(/\s+/g,' ').trim().slice(0,16);return BAD.test(s)?'':s};
const gc=n=>{try{window.goatcounter&&goatcounter.count({path:n,title:n,event:true})}catch(e){}};

async function tok(){
  let a=PID.get('fb','el3azy_mano_fb')||PID.get('fb','el3azy_rate_fb');
  if(a&&a.exp>Date.now()+6e4)return a;
  let r=null;
  if(a&&a.r){for(let i=0;i<3;i++){if(i)await new Promise(z=>setTimeout(z,800*i));r=await fetch('https://securetoken.googleapis.com/v1/token?key='+FB.key,{method:'POST',headers:{'content-type':'application/x-www-form-urlencoded'},body:'grant_type=refresh_token&refresh_token='+encodeURIComponent(a.r)}).then(x=>x.ok?x.json():x.status===400?x.text().then(j=>({dead:/USER_NOT_FOUND|USER_DISABLED|INVALID_REFRESH_TOKEN|TOKEN_EXPIRED/.test(j)})):null).catch(()=>null);if(r&&(r.id_token||r.dead))break}
    if(r&&r.id_token)a={t:r.id_token,r:r.refresh_token,u:r.user_id,exp:Date.now()+r.expires_in*1e3};else{if(!(r&&r.dead))throw new Error('auth-refresh');r=null}}
  if(!r){r=await fetch('https://identitytoolkit.googleapis.com/v1/accounts:signUp?key='+FB.key,{method:'POST',headers:{'content-type':'application/json'},body:'{"returnSecureToken":true}'}).then(x=>x.json());
    if(!r.idToken)throw new Error('auth');a={t:r.idToken,r:r.refreshToken,u:r.localId,exp:Date.now()+r.expiresIn*1e3}}
  PID.set('fb',a);return a;
}
/* يسجل اختيار المشجع في قاعدة البيانات، والسيرفر هو الحَكَم:
   - بعد كل اختيار نادي: 24 ساعة يقدر يعدّل فيها
   - وبعدها تغيير واحد في الموسم (x = الموسم اللي غيّر فيه). الموسم يبدا 1 أغسطس
   - «محايد» يقدر يختار نادي أي وقت. الاسم يتغير بحرية */
const DAY=864e5,S0=1785528000000,YMS=31557600000;
const season=t=>Math.floor((t-S0)/YMS);
function lock(){const s=PID.get('fan_srv');const now=Date.now();
  if(!s||!s.t||s.c==='none')return{free:true,first:!s||s.c==='none'};
  if(now-s.t<DAY)return{free:true,grace:s.t+DAY};
  if(s.x==null||s.x<season(now))return{free:true,left:true};
  return{free:false};
}
let syncing=null;
// المنطقة الزمنية للتلفون (داخل الإمارات أو برا) — تنرسل مرة، وتتحدث لو تغيرت
async function sendTz(){try{let z='';try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
  if(!z||!/^[A-Za-z_]+(\/[A-Za-z0-9_+-]+){0,2}$/.test(z)||z.length>40||PID.get('tz_sent')===z)return;
  const a=await tok(),r=await fetch(FB.db+'/g/'+a.u+'.json?auth='+a.t,{method:'PUT',body:JSON.stringify(z)});if(r.ok)PID.set('tz_sent',z)}catch(e){}}
async function sync(){
  const c=club();if(c===null)return;sendTz();
  const cv=c||'none',n=name(),srv=PID.get('fan_srv');
  if(srv&&srv.t&&srv.c===cv&&srv.n===n)return;
  if(syncing)return syncing;
  syncing=(async()=>{try{
    const a=await tok();const U=FB.db+'/f/'+a.u+'.json?auth='+a.t;
    const cur=await fetch(U).then(r=>r.ok?r.json():null).catch(()=>null);
    if(cur&&cur.c===cv&&cur.n===n&&cur.t){PID.set('fan_srv',cur);return}
    const now=Date.now(),TS={'.sv':'timestamp'};let t=TS,x=cur?cur.x:undefined;
    if(cur&&cur.t){
      if(cur.c===cv||now-cur.t<DAY)t=cur.t;            // نفس النادي أو خلال مهلة الـ24 ساعة
      else if(cur.c!=='none')x=season(now);             // التغيير الوحيد في هالموسم
    }
    const b={};b['f/'+a.u]={c:cv,n,t,x};
    if(!cur||cur.c!==cv){b['fc/'+cv]={'.sv':{increment:1}};if(cur&&cur.c)b['fc/'+cur.c]={'.sv':{increment:-1}}}
    const r=await fetch(FB.db+'/.json?auth='+a.t,{method:'PATCH',body:JSON.stringify(b)});
    if(r.ok){const v=await fetch(U).then(r=>r.ok?r.json():null).catch(()=>null);PID.set('fan_srv',v||{c:cv,n,t:typeof t==='number'?t:now,x})}
    else if(cur&&cur.c&&cur.c!==cv){ // السيرفر رفض تغيير النادي: نرجع للنادي المسجل
      PID.set('club',cur.c==='none'?'':cur.c);PID.set('fan_srv',cur);render();window.dispatchEvent(new Event('el3fan'))}
  }catch(e){}finally{syncing=null}})();
  return syncing;
}
function set(c,n){const old=club();PID.set('club',c);if(n!==undefined)PID.set('name',cleanName(n));if(old!==c)gc('club-'+(c||'none'));sync();render();window.dispatchEvent(new Event('el3fan'))}


/* ---------- «رمز النقل»: ينقل البطاقة لتلفون أو متصفح ثاني بدون تسجيل (قرار إبراهيم 18 نوفمبر) ----------
   التلفون القديم يسوي رمز من 8 حروف، صالح 10 دقايق ومرة وحدة. البيانات (الحساب المجهول + بيانات اللعب المحلية)
   تنشفّر بالرمز نفسه (AES-GCM) وتنحفظ في x/<sha256(الرمز)>، فاللي ما عنده الرمز ما يوصل لها ولا يقدر يقراها. */
const AB='ABCDEFGHJKMNPQRSTUVWXYZ23456789',TE=new TextEncoder();
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const b64=b=>{const u=new Uint8Array(b);let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)};
const ub64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const normCode=s=>(s||'').toUpperCase().replace(/[^A-Z0-9]/g,'');
const fmtCode=c=>c.slice(0,4)+'-'+c.slice(4);
// يقبل الرمز أو رابط النقل كامل (لو لصق الرابط في خانة الرمز)
const pickCode=v=>{v=v||'';const m=v.match(/nql=([A-Za-z0-9]{4}-?[A-Za-z0-9]{4})/)||v.match(/\b([A-Za-z0-9]{4}-[A-Za-z0-9]{4})\b/);return normCode(m?m[1]:v).slice(0,8)};
async function kd(code){const h=hex(await crypto.subtle.digest('SHA-256',TE.encode('el3azy-x|'+code)));
  const k=await crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',TE.encode('el3azy-k|'+code)),'AES-GCM',false,['encrypt','decrypt']);return{h,k}}
const MOVE=k=>/^el3azy_/.test(k)&&!/^el3azy_(fb|mano_fb|rate_fb|gc_key|adm_range)$/.test(k);
async function makeCode(){
  await sync();const a=await tok();
  const code=Array.from(crypto.getRandomValues(new Uint8Array(8)),v=>AB[v%AB.length]).join('');
  const ls={};try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(MOVE(k))ls[k]=localStorage.getItem(k)}}catch(e){}
  const {h,k}=await kd(code),iv=crypto.getRandomValues(new Uint8Array(12));
  const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},k,TE.encode(JSON.stringify({r:a.r,u:a.u,ls})));
  const e=Date.now()+10*60e3;
  const r=await fetch(`${FB.db}/x/${h}.json?auth=${a.t}`,{method:'PUT',body:JSON.stringify({u:a.u,c:b64(ct),i:b64(iv),e})});
  if(!r.ok)throw new Error('save');gc('move-make');return{code,e};
}
async function useCode(input){
  const code=normCode(input);if(code.length!==8)throw new Error('bad');
  let {h,k}=await kd(code);
  let d=await fetch(`${FB.db}/x/${h}.json`).then(r=>r.ok?r.json():null).catch(()=>null),rk=false;
  if(!d||!d.c){({h,k}=await kdR(code));d=await fetch(`${FB.db}/rk/${h}.json`).then(r=>r.ok?r.json():null).catch(()=>null);rk=true}   // رمز الاسترجاع الثابت
  if(!d||!d.c)throw new Error('bad');
  const p=JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:ub64(d.i)},k,ub64(d.c))));
  const r=await fetch('https://securetoken.googleapis.com/v1/token?key='+FB.key,{method:'POST',headers:{'content-type':'application/x-www-form-urlencoded'},body:'grant_type=refresh_token&refresh_token='+encodeURIComponent(p.r)}).then(x=>x.ok?x.json():null).catch(()=>null);
  if(!r||!r.id_token||r.user_id!==p.u)throw new Error('net');
  const a={t:r.id_token,r:r.refresh_token,u:r.user_id,exp:Date.now()+r.expires_in*1e3};
  try{const old=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(MOVE(k)||/^el3azy_(mano_fb|rate_fb)$/.test(k))old.push(k)}old.forEach(k=>localStorage.removeItem(k));
    Object.entries(p.ls||{}).forEach(([k,v])=>{if(MOVE(k))localStorage.setItem(k,v)})}catch(e){}
  PID.set('fb',a);if(rk)PID.set('rk',code);
  const f=await fetch(`${FB.db}/f/${a.u}.json?auth=${a.t}`).then(x=>x.ok?x.json():null).catch(()=>null);
  if(f&&f.c){PID.set('fan_srv',f);PID.set('club',f.c==='none'?'':f.c);PID.set('name',f.n||'')}
  if(!rk)fetch(`${FB.db}/x/${h}.json?auth=${a.t}`,{method:'DELETE'}).catch(()=>{});
  gc(rk?'rk-use':'move-use');return f;
}
/* ---------- «رمز الاسترجاع» (قرار إبراهيم 20 نوفمبر): رمز ثابت لكل بطاقة، لو ضاعت من التلفون (مثلاً متصفح X مسحها) يكتبه في «عندي رمز نقل» وترجع.
   فيه الحساب المجهول بس (مشفّر بالرمز) في rk/<sha256>. النقاط والنادي والاسم يرجعون من السيرفر. ما ينتهي، وصاحبه يقدر يغيّره */
async function kdR(code){const h=hex(await crypto.subtle.digest('SHA-256',TE.encode('el3azy-rk|'+code)));
  const k=await crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',TE.encode('el3azy-rkk|'+code)),'AES-GCM',false,['encrypt','decrypt']);return{h,k}}
async function newRk(){
  const a=await tok(),code=Array.from(crypto.getRandomValues(new Uint8Array(8)),v=>AB[v%AB.length]).join('');
  const {h,k}=await kdR(code),iv=crypto.getRandomValues(new Uint8Array(12));
  const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},k,TE.encode(JSON.stringify({r:a.r,u:a.u})));
  const r=await fetch(`${FB.db}/rk/${h}.json?auth=${a.t}`,{method:'PUT',body:JSON.stringify({u:a.u,c:b64(ct),i:b64(iv)})});
  if(!r.ok)throw new Error('save');return code}
async function myRk(){const c=PID.get('rk');if(c)return c;const n=await newRk();PID.set('rk',n);gc('rk-make');return n}
async function swapRk(){const old=PID.get('rk'),n=await newRk();PID.set('rk',n);
  if(old){const a=await tok(),{h}=await kdR(old);fetch(`${FB.db}/rk/${h}.json?auth=${a.t}`,{method:'DELETE'}).catch(()=>{})}gc('rk-swap');return n}
/* ---------- رجوع البطاقة القديمة آلياً (إصلاح 29 نوفمبر) ----------
   قبل الإصلاح، لو تجديد الدخول ما رد كانت تنسوى بطاقة جديدة مكان بطاقة المشجع (بنفس الاسم والنادي) ونقاطه تضيع منه.
   1) رمز الاسترجاع المحفوظ في التلفون يظل تابع للبطاقة القديمة: لو طلع لبطاقة غير الحالية نرجّع القديمة.
   2) rb/<البطاقة الحالية> (يكتبه السيرفر بس، _tools/guard/heal.py): البطاقة القديمة لنفس المشجع لو ما عنده رمز.
   بعد ما نتأكد إن البطاقة سليمة ما نعيد الفحص (heal = معرفها). */
async function heal(){try{
  const a=PID.get('fb');if(!a||!a.u)return;
  let old=null,code=PID.get('rk');
  if(PID.get('heal')===a.u){const t=PID.get('heal_t')||0;if(Date.now()-t<36e5)return;code=null}   // الرمز تأكدنا منه؛ السيرفر نفحصه كل ساعة بس
  if(code){const {h,k}=await kdR(code);const d=await fetch(`${FB.db}/rk/${h}.json`).then(r=>r.ok?r.json():Promise.reject());
    if(d&&d.u&&d.u!==a.u&&d.c){const p=JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:ub64(d.i)},k,ub64(d.c))));if(p&&p.u===d.u&&p.r)old={u:p.u,r:p.r}}}
  if(!old){code=null;const t=await tok();const s=await fetch(`${FB.db}/rb/${t.u}.json?auth=${t.t}`).then(r=>r.ok?r.json():Promise.reject());
    if(s&&s.u&&s.r&&s.u!==t.u)old={u:s.u,r:s.r}}
  if(!old){PID.set('heal',a.u);PID.set('heal_t',Date.now());return}
  const r=await fetch('https://securetoken.googleapis.com/v1/token?key='+FB.key,{method:'POST',headers:{'content-type':'application/x-www-form-urlencoded'},body:'grant_type=refresh_token&refresh_token='+encodeURIComponent(old.r)}).then(x=>x.ok?x.json():x.status===400?{dead:1}:null).catch(()=>null);
  if(!r)return;                                   // الشبكة: نحاول المرة الجاية
  if(r.dead||r.user_id!==old.u){PID.set('heal',a.u);return}
  const b={t:r.id_token,r:r.refresh_token,u:r.user_id,exp:Date.now()+r.expires_in*1e3};
  const f=await fetch(`${FB.db}/f/${b.u}.json?auth=${b.t}`).then(x=>x.ok?x.json():null).catch(()=>null);
  try{const ks=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(MOVE(k)||/^el3azy_(mano_fb|rate_fb)$/.test(k))ks.push(k)}ks.forEach(k=>localStorage.removeItem(k))}catch(e){}
  PID.set('fb',b);PID.set('heal',b.u);if(code)PID.set('rk',code);
  if(f&&f.c){PID.set('fan_srv',f);PID.set('club',f.c==='none'?'':f.c);PID.set('name',f.n||'')}
  PID.set('healed',1);gc(code?'heal-rk':'heal-rs');location.reload();
}catch(e){}}
function healedNote(){if(!PID.get('healed'))return;try{localStorage.removeItem('el3azy_healed')}catch(e){}
  const d=document.createElement('div');d.setAttribute('role','status');
  d.style.cssText="position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:99999;max-width:92vw;background:#0f2e40;color:#F6E3AE;border:1px solid rgba(215,180,101,.6);border-radius:14px;padding:12px 16px;font:600 14px 'Readex Pro',system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.45);text-align:center;line-height:1.7";
  d.textContent='✅ رجّعنا بطاقتك ونقاطك';document.body.appendChild(d);setTimeout(()=>d.remove(),6000)}
/* رسالة لمشجع معيّن (تعويض وغيره، قرار إبراهيم 27 ديسمبر): assets/notices.json = {أول 12 حرف من البطاقة: {id, m, to}}.
   تطلع مرة وحدة لين يسكرها، وبعد «to» ما تطلع. الملف فيه أول 12 حرف بس (نفس اللي في ملفات دوري الجماهير) */
async function noticeNote(){try{const a=PID.get('fb'),u=a&&a.u?a.u.slice(0,12):null;if(!u)return;
  const N=await fetch('/assets/notices.json?v='+Math.floor(Date.now()/3e5)).then(r=>r.ok?r.json():{});const n=N[u];
  if(!n||!n.m||(n.to&&Date.now()>n.to)||PID.get('nt_'+n.id))return;
  const d=document.createElement('div');d.setAttribute('role','status');
  d.style.cssText="position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:99999;width:max-content;max-width:min(360px,92vw);background:#0f2e40;color:#F6E3AE;border:1px solid rgba(215,180,101,.6);border-radius:14px;padding:12px 16px 10px;font:600 14px 'Readex Pro',system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.45);text-align:center;line-height:1.7";
  d.innerHTML='<div></div><button style="margin-top:8px;background:#D7B465;color:#071D2B;border:0;border-radius:10px;padding:5px 18px;font:700 13px \'Readex Pro\',system-ui,sans-serif">تمام</button>';
  d.firstChild.textContent=n.m;d.querySelector('button').onclick=()=>{PID.set('nt_'+n.id,1);d.remove()};document.body.appendChild(d);gc('notice-'+n.id)}catch(e){}}
/* ---------- الواجهة ---------- */
const css=`
.fz-chip{display:inline-flex!important;align-items:center;gap:7px;width:auto!important;height:38px!important;padding:0 11px 0 9px!important;border:1px solid rgba(215,180,101,.45)!important;border-radius:12px!important;background:rgba(215,180,101,.07)!important;color:#F6E3AE!important;font:600 13px 'Readex Pro',system-ui,sans-serif!important;white-space:nowrap;cursor:pointer;text-decoration:none;max-width:62vw;min-width:0;flex:0 1 auto;overflow:hidden;-webkit-tap-highlight-color:transparent}
.fz-chip img{flex-shrink:0}
.fz-chip span{overflow:hidden;text-overflow:ellipsis}
.topnav>*:not(.fz-chip){flex-shrink:0}
.fz-chip small{color:#FFF5E5;opacity:.6;font-weight:400;overflow:hidden;text-overflow:ellipsis;min-width:0}
.fz-top{display:flex;justify-content:flex-end;padding:2px 0 4px}
.fz-card{margin-top:22px;cursor:pointer}
.fz-bg{position:fixed;inset:0;z-index:9998;background:rgba(3,14,22,.82);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);display:grid;place-items:center;padding:calc(14px + env(safe-area-inset-top)) 14px calc(14px + env(safe-area-inset-bottom))}
.fz-x{position:sticky;top:8px;float:left;margin:-8px -8px -22px 0;z-index:3;width:30px;height:30px;padding:0;border-radius:50%;border:1px solid rgba(215,180,101,.22);background:rgba(7,29,43,.38);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);color:rgba(242,221,164,.8);display:grid;place-items:center;cursor:pointer}
.fz-x svg{width:11px;height:11px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round}
.fz-x:active{background:rgba(215,180,101,.18)}
@supports (-webkit-touch-callout:none){@media (display-mode:standalone){.fz-bg{padding-top:calc(38px + env(safe-area-inset-top))}.fz-sh{max-height:calc(100dvh - 52px - env(safe-area-inset-top) - env(safe-area-inset-bottom))!important}}}
.fz-sh{background:linear-gradient(165deg,#14384F,#071D2B);border:1px solid rgba(215,180,101,.4);border-radius:24px;padding:16px 16px 12px;max-width:390px;width:100%;max-height:90vh;max-height:calc(100dvh - 28px - env(safe-area-inset-top) - env(safe-area-inset-bottom));overflow-y:auto;overscroll-behavior:contain;position:relative;color:#FFF5E5;font-family:'Readex Pro',system-ui,sans-serif;text-align:center;animation:fzpop .3s}
@keyframes fzpop{from{transform:scale(.94);opacity:0}to{transform:none;opacity:1}}
.fz-tile{width:58px;height:58px;margin:0 auto 6px;border-radius:17px;display:grid;place-items:center;background:linear-gradient(160deg,rgba(215,180,101,.22),rgba(215,180,101,.05));border:1px solid rgba(215,180,101,.55)}
.fz-tile svg{width:32px;height:32px}
.fz-sh h2{color:#D7B465;font-size:21px;margin:4px 0 6px;display:block!important;text-align:center}
.fz-sh h2:before,.fz-sh h2:after{display:none!important}
.fz-sh .fz-why{font-size:13px;opacity:.8;line-height:1.8;margin-bottom:12px}
.fz-sh .fz-why b{color:#D7B465;font-weight:600}
.fz-sh [hidden]{display:none!important}
.pf{text-align:center}
.pf-rkc{margin:6px 0 0;padding:7px 12px;border-radius:12px;background:#071D2B;border:1px solid rgba(215,180,101,.3);text-align:right}
.rk-l{display:flex;align-items:center;gap:8px}.rk-l span{font-size:12.5px;color:#F1DDAE;white-space:nowrap}
.rk-l b{flex:1;text-align:center;font-size:15px;letter-spacing:1.5px;color:#F6E3AE;white-space:nowrap;user-select:all;-webkit-user-select:all}
.rk-l .fz-link{font-weight:700;padding:2px;text-decoration:underline}
.pf-rkc small{display:block;font-size:10.5px;opacity:.65;margin-top:1px}.pf-rkc small .fz-link{font-size:11px;padding:0}
.pf-55{display:inline-flex;align-items:center;gap:6px;margin-top:6px;font-style:normal;font-size:11.5px;font-weight:700;letter-spacing:.2px;white-space:nowrap;background:linear-gradient(90deg,#F6E3AE,#D7B465 50%,#F6E3AE);-webkit-background-clip:text;background-clip:text;color:transparent}.pf-55 i{font-style:normal;color:#F6E3AE;-webkit-text-fill-color:#F6E3AE;font-size:9px}.fz-sh:has(.pf-55){position:relative;border:1.5px solid transparent;background:linear-gradient(165deg,#1b2f3f,#0a1620 55%,#15100a) padding-box,linear-gradient(140deg,#F6E3AE,#9c7a35 30%,#F6E3AE 55%,#7d5f27 80%,#F6E3AE) border-box;box-shadow:0 18px 60px rgba(215,180,101,.22)}.fz-sh:has(.pf-55)::before{content:'';position:absolute;top:0;left:28px;right:28px;height:4px;border-radius:0 0 4px 4px;background:linear-gradient(90deg,#00843D 0 33.3%,#fff 33.3% 66.6%,#111 66.6%)}.fz-sh:has(.pf-55) .pf-cz{box-shadow:0 0 0 2px #D7B465,0 0 18px rgba(246,227,174,.35)}
.pf-head{display:flex;align-items:center;gap:10px;text-align:right;margin:0 0 10px;padding-left:34px;position:relative}
.pf-cz{flex:none;width:50px;height:50px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 50% 35%,rgba(255,245,229,.12),rgba(7,29,43,.6));border:1.5px solid rgba(215,180,101,.55)}
.pf-nm{flex:1;min-width:0}.pf-nm b{display:block;font-size:17px;line-height:1.4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pf-nm span{display:block;font-size:12px;line-height:1.4;color:#D7B465}
.pf-ed{flex:none;font:600 12px 'Readex Pro';color:#D7B465;background:none;border:1px solid rgba(215,180,101,.45);border-radius:20px;padding:5px 11px;cursor:pointer}
.pf-seg{display:flex;background:rgba(7,29,43,.7);border:1px solid rgba(215,180,101,.25);border-radius:12px;padding:3px;margin-bottom:8px}
.pf-seg button{flex:1;border:0;background:none;color:#FFF5E5;opacity:.7;font:600 12.5px 'Readex Pro';padding:6px;border-radius:9px;cursor:pointer}
.pf-seg button.on{background:#D7B465;color:#071D2B;opacity:1}
.pf-big{margin:0 0 8px;display:flex;align-items:baseline;justify-content:center;gap:8px}
.pf-big b{display:block;font-size:40px;font-weight:700;line-height:1.15;background:linear-gradient(180deg,#FFFBF2 25%,#F1DDAE 70%,#D7B465);-webkit-background-clip:text;background-clip:text;color:transparent}
.pf-big span{font-size:12.5px;opacity:.75}
.pf-rks{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}
.pf-rks>div{background:rgba(7,29,43,.7);border:1px solid rgba(215,180,101,.28);border-radius:14px;padding:6px 6px 7px}
.pf-rks small{display:block;font-size:10.5px;opacity:.75;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pf-rks b{display:block;font-size:21px;color:#F6E3AE;line-height:1.3}
.pf-rks span{display:block;font-size:10.5px;line-height:1.3;opacity:.65}
.pf-xi{margin:0 0 8px;font-size:12px;line-height:1.6;text-wrap:balance;background:rgba(7,29,43,.6);border:1px solid rgba(215,180,101,.28);border-radius:12px;padding:6px 10px 7px}
.pf-xi.in{background:rgba(111,209,155,.1);border-color:rgba(111,209,155,.45)}
.pf-xi b{color:#F6E3AE}.pf-xi.in b{color:#9EE6BE}
.pf-pg{height:4px;border-radius:3px;background:rgba(255,245,229,.1);margin-top:5px;overflow:hidden}.pf-pg i{display:block;height:100%;background:linear-gradient(90deg,#B08A3E,#F6E3AE);border-radius:3px}
.pf-bd{text-align:right;margin-bottom:6px}
.pf-bd h4{font-size:11.5px;font-weight:600;opacity:.7;margin:0 2px 1px}
.pf-r{display:flex;align-items:center;gap:8px;padding:4px 2px;border-bottom:1px solid rgba(215,180,101,.12)}
.pf-r:last-of-type{border:0}
.pf-r i{font-style:normal;font-size:15px;width:22px;text-align:center}
.pf-r span{font-size:12.5px;min-width:86px}
.pf-r u{flex:1;height:5px;border-radius:3px;background:rgba(255,245,229,.08);overflow:hidden;text-decoration:none}.pf-r u i{display:block;width:auto;height:100%;background:linear-gradient(90deg,#B08A3E,#F6E3AE);border-radius:3px}
.pf-r b{font-size:13.5px;min-width:30px;text-align:left}
.pf-more{font:600 11.5px 'Readex Pro';color:#D7B465;background:none;border:0;padding:3px 6px 0;cursor:pointer}
.pf-x{position:absolute;top:-6px;left:-4px}
.pf-em{font-size:13px;opacity:.8;line-height:1.8;margin:6px 0 14px}
.pf .fz-ok{text-decoration:none;margin-bottom:4px;padding:10px;font-size:14.5px;border-radius:13px}
.pf .fz-row{margin-top:2px}.pf .fz-row .fz-link{padding:5px 6px 2px;font-size:12px}
.pf .rg{gap:12px;margin:0 0 8px;padding:8px 12px;border-radius:16px}.pf .rg-v,.pf .rg-v svg{width:86px;height:86px}.pf .rg-c b{font-size:20px}.pf .rg-c span{font-size:9px;margin-top:1px}
.pf .rg-t>b{font-size:14px}.pf .rg-t>small{font-size:12px;line-height:1.5;margin-top:1px;text-wrap:pretty}.pf .rg-d{margin:6px 0 3px}.pf .rg-h{font-size:10px!important;line-height:1.4!important;margin-top:0!important}
.fz-grid{display:flex;flex-wrap:wrap;justify-content:center;gap:7px;margin-bottom:12px}
.fz-grid button{position:relative;width:calc(25% - 6px);height:76px;background:rgba(7,29,43,.75);border:1.5px solid rgba(215,180,101,.18);border-radius:14px;display:grid;justify-items:center;align-content:center;gap:5px;color:#FFF5E5;font:500 11px 'Readex Pro';cursor:pointer;transition:.15s}
.fz-grid button.on{border-color:#D7B465;background:rgba(215,180,101,.14);transform:translateY(-2px);box-shadow:0 6px 18px rgba(215,180,101,.2)}
.fz-grid button.on:after{content:'✓';position:absolute;top:-7px;left:-7px;width:20px;height:20px;border-radius:50%;background:#D7B465;color:#071D2B;font-size:12px;font-weight:700;display:grid;place-items:center}
@font-face{font-family:'Readex In';src:url(/tashkila/assets/ReadexPro.ttf);font-weight:160 700;font-display:swap;ascent-override:100%;descent-override:50%}
.fz-name{display:block;width:100%;box-sizing:border-box;background:#071D2B;border:1px solid rgba(215,180,101,.4);border-radius:12px;padding:11px 12px;color:#FFF5E5;font:500 15px 'Readex In','Readex Pro';text-align:center;margin-bottom:4px;outline:none}
.fz-name:focus{border-color:#D7B465}
.fz-hint{font-size:12px;opacity:.8;line-height:1.6;margin:0 2px 12px}.fz-hint b{color:#D7B465;font-weight:600}
.fz-ok{display:block;width:100%;border:0;border-radius:14px;padding:13px;font:700 15px 'Readex Pro';background:linear-gradient(180deg,#F6E3AE,#B08A3E);color:#071D2B;cursor:pointer}
.fz-ok:disabled{opacity:.4}
.fz-row{display:flex;justify-content:space-between;margin-top:8px}
.fz-grid button:disabled{opacity:.3;cursor:default}
.fz-lock{font-size:11.5px;color:#D7B465;opacity:.85;margin:-4px 2px 12px;line-height:1.7}
.fz-mv{display:flex;justify-content:center;gap:4px;flex-wrap:wrap;margin-top:10px;padding-top:10px;border-top:1px solid rgba(215,180,101,.18)}
.fz-code{direction:ltr;font:700 34px 'Readex Pro';letter-spacing:4px;color:#F6E3AE;background:#071D2B;border:1.5px dashed rgba(215,180,101,.6);border-radius:16px;padding:12px 8px;margin:4px 0 8px;user-select:all;-webkit-user-select:all}
.fz-in{direction:ltr;text-transform:uppercase;letter-spacing:3px;font-weight:700!important;font-size:20px!important}
.fz-err{font-size:12.5px;color:#ef8f86;min-height:20px;margin:2px 0 8px}
.fz-link{background:none;border:0;color:#D7B465;font:400 12.5px 'Readex Pro';text-decoration:underline;padding:6px;cursor:pointer}
`;
/* «ملف المشجع»: أول ما يفتح بطاقته يشوف نقاطه (هالأسبوع/الموسم) ومكانه في نخبة جمهور ناديه. تعديل البطاقة تحت */
const PTN={mano:['🕵️','منو اللاعب؟'],pred:['🔮','التوقعات'],grid:['🔢','الشبكة'],k5:['🖐️','الخماسي'],tp:['🧩','التشكيلة'],bus:['🚌','الباص'],rate:['⭐','قيّم اللاعبين']};
async function profile(bg,close){const box=bg.querySelector('#pf');if(!box)return;try{await Promise.all([pzLoad(),ringLoad()])}catch(e){}
  const nf=n=>Number(n||0).toLocaleString('en-US'),sh=bg.querySelector('.fz-sh'),ed=bg.querySelector('.fz-ed');
  const top=[sh.querySelector('.fz-tile'),sh.querySelector('h2')];top.forEach(e=>e&&(e.hidden=true));
  const toEdit=()=>{box.hidden=true;ed.hidden=false;top.forEach(e=>e&&(e.hidden=false));sh.scrollTop=0};
  let R=null,D=null;
  try{[R,D]=await Promise.all(['ranks','data'].map(f=>fetch(ROOT+'fans/'+f+'.json?v='+Math.floor(Date.now()/6e4)).then(r=>r.ok?r.json():null).catch(()=>null)))}catch(e){}
  const a=PID.get('fb'),u=a&&a.u?a.u.slice(0,12):null,c=club(),n=(name()||'').trim();
  let T='week';
  let more=false;
  const draw=()=>{
    const M=(R&&u&&R[T]&&R[T][u])||{},all=M.all,ks=Object.keys(PTN).filter(k=>(D&&D.challenges||[]).some(x=>x.id===k)||M[k]);
    let xi='',xin=false,pg=-1;
    if(T==='week'&&D&&c&&c!=='none'&&all){const W=(D.weeks||[]).find(w=>w.live)||(D.weeks||[])[D.weeks.length-1],B=W&&W.boards&&W.boards.all,L=((B&&B.xi)||{})[c]||[],X=D.xi||11,k=L.findIndex(x=>x[2]===u),ac=M.act;
      if(k>=0){xin=true;xi=`⚽ أنت رقم <b>${nf(L[k][3]||k+1)}</b> في نخبة جمهور <b>${CL[c]}</b>`}
      else if(ac&&ac[0]<ac[1])xi=`⏳ نقاطك تدخل نخبة جمهور <b>${CL[c]}</b> لما تلعب في <b>${ac[1]}</b> أيام مختلفة (لعبت ${ac[0]===1?'يوم واحد':ac[0]===2?'يومين':ac[0]+' أيام'})`;
      else if(L.length>=X){const tg=L[X-1][1]+1,need=tg-all[1];xi=`تحتاج <b>${need===1?'نقطة وحدة':need===2?'نقطتين':nf(need)+(need<=10?' نقاط':' نقطة')}</b> وتدخل نخبة جمهور <b>${CL[c]}</b> (أفضل ${X} مشجع)`;pg=Math.max(4,Math.min(96,Math.round(all[1]/tg*100)))}}
    if(!c||c==='none')xi='اختار ناديك عشان نقاطك تنحسب لجمهوره';
    const sum=all?all[1]:0,per=T==='week'?'هذا الأسبوع':'في الموسم',PT=v=>v===1?'نقطة':v===2?'نقطتين':v>=3&&v<=10?'نقاط':'نقطة';
    const rows=ks.map(k=>[k,M[k]?M[k][1]:0]).sort((a,b)=>b[1]-a[1]),top=rows.filter(r=>r[1]>0).slice(0,3),show=more?rows:(top.length?top:rows.slice(0,3));
    const tiles=all?`<div class="pf-rks">${c&&c!=='none'&&all[4]?`<div><small>بين جمهور ${CL[c]}</small><b>${nf(all[4])}</b><span>من ${nf(all[5])} مشجع</span></div>`:''}<div${c&&c!=='none'&&all[4]?'':' style="grid-column:1/-1"'}><small>في المنصة</small><b>${nf(all[0])}</b><span>من ${nf(all[2])} مشجع</span></div></div>`:'';
    box.innerHTML=`${pzRow()}<div class="pf-head"><div class="pf-cz">${c&&c!=='none'?crest(c,42):'<span style="font-size:28px">⚽</span>'}</div>
      <div class="pf-nm"><b>${n?esc(n):'مشجع'}</b><span>${c&&c!=='none'?'جمهور '+CL[c]:'ما يشجع نادي معيّن'}</span>${b55()}</div>
      <button class="pf-ed" type="button">✏️ تعديل</button></div>
     ${ringH()}
     <div class="pf-seg"><button type="button" data-t="week" class="${T==='week'?'on':''}">هذا الأسبوع</button><button type="button" data-t="season" class="${T==='season'?'on':''}">الموسم</button></div>
     ${all?`<div class="pf-big"><b>${nf(sum)}</b><span>${PT(sum)} ${per}</span></div>${tiles}
       ${xi?`<div class="pf-xi${xin?' in':''}">${xi}${pg>=0?`<div class="pf-pg"><i style="width:${pg}%"></i></div>`:''}</div>`:''}
       <div class="pf-bd"><h4>نقاطك من كل تحدي</h4>${show.map(([k,v])=>`<div class="pf-r"><i>${PTN[k][0]}</i><span>${PTN[k][1]}</span><u><i style="width:${sum?Math.round(v/sum*100):0}%"></i></u><b>${nf(v)}</b></div>`).join('')}
       ${rows.length>(more?3:show.length)?`<button class="pf-more" type="button">${more?'أقل ▴':'شوف كل التحديات ▾'}</button>`:''}</div>`
      :`<div class="pf-em">ما عندك نقاط ${per} لين الحين.<br>العب أي تحدي، ونقاطك تطلع هني خلال 15 دقيقة تقريباً.</div>`}
     <a class="fz-ok" href="${ROOT}fans/">🏆 الترتيب كامل</a>
     <div class="pf-reg" hidden></div>
     <div class="pf-rkc" hidden></div>
     <div class="fz-row">${PID.get('reg')?'<span class="pf-mh">📲 بتلفون ثاني؟ ادخل بنفس حسابك</span>':'<button class="fz-link pf-mk" type="button">📲 انقل بطاقتك لتلفون ثاني</button>'}<button class="fz-link pf-x2" type="button" style="opacity:.7">إغلاق</button></div>`;
    rkRow(box.querySelector('.pf-rkc'));
    {const rg=box.querySelector('.pf-reg'),go=()=>window.EL3REG&&EL3REG.row(rg);if(window.EL3REG)go();else{let n=0;const iv=setInterval(()=>{if(window.EL3REG||++n>40){clearInterval(iv);go()}},150)}}
    const pzb=box.querySelector('.pz-row .pz-go');pzb&&(pzb.onclick=()=>{const m=pzMine();m&&pzForm(m)});
    box.querySelectorAll('.pf-seg button').forEach(b=>b.onclick=()=>{T=b.dataset.t;draw()});
    const mb=box.querySelector('.pf-more');mb&&(mb.onclick=()=>{more=!more;draw()});
    const rgs=box.querySelector('.rg-sh');rgs&&(rgs.onclick=()=>ringShare());
    box.querySelector('.pf-ed').onclick=toEdit;box.querySelector('.pf-x2').onclick=close;{const mk=box.querySelector('.pf-mk');mk&&(mk.onclick=()=>moveOut(bg))}
  };
  draw();
}
function rkRow(el){if(!el||!crypto.subtle)return;
  const paint=c=>{el.hidden=false;el.innerHTML=`<div class="rk-l"><span>🔐 رمز الاسترجاع</span><b dir="ltr">${fmtCode(c)}</b><button class="fz-link rk-cp" type="button">انسخ</button></div>
    <small>صوّره واحفظه، يرجّع بطاقتك لو ضاعت · <button class="fz-link rk-sw" type="button">غيّره</button></small>`;
    el.querySelector('.rk-cp').onclick=async e=>{try{await navigator.clipboard.writeText(fmtCode(c));e.target.textContent='✓ انسخ'}catch(_){prompt('انسخ:',fmtCode(c))}};
    el.querySelector('.rk-sw').onclick=async e=>{if(!confirm('نسوي لك رمز جديد، والقديم ما يشتغل بعدها. أكيد؟'))return;e.target.textContent='...';try{paint(await swapRk())}catch(_){e.target.textContent='غيّره'}}};
  // المسجّل: حسابه هو الطريقة الأساسية، والرمز يظل احتياط مطوي (قرار إبراهيم 29 ديسمبر)
  const R=PID.get('reg'),vis=window.EL3REG&&EL3REG.visible&&EL3REG.visible();
  const draw=c=>{if(R){el.hidden=false;el.innerHTML=`<details class="rk-d"><summary>🔐 رمز احتياطي</summary><div class="rk-l"><b dir="ltr">${fmtCode(c)}</b><button class="fz-link rk-cp" type="button">انسخ</button></div><small>لو ما قدرت تدخل بحسابك، هالرمز يرجّع بطاقتك · <button class="fz-link rk-sw" type="button">غيّره</button></small></details>`;
      el.querySelector('.rk-cp').onclick=async e=>{try{await navigator.clipboard.writeText(fmtCode(c));e.target.textContent='✓ انسخ'}catch(_){prompt('انسخ:',fmtCode(c))}};
      el.querySelector('.rk-sw').onclick=async e=>{if(!confirm('نسوي لك رمز جديد، والقديم ما يشتغل بعدها. أكيد؟'))return;e.target.textContent='...';try{draw(await swapRk())}catch(_){e.target.textContent='غيّره'}};return}
    paint(c);if(vis)el.insertAdjacentHTML('beforeend','<small class="rk-n">سجّل بحسابك فوق، وترجع بطاقتك من أي تلفون بدون رمز.</small>')};
  const c=PID.get('rk');if(c)return draw(c);myRk().then(draw).catch(()=>{})}
function addCss(){if(document.getElementById('fz-css'))return;const s=document.createElement('style');s.id='fz-css';s.textContent=css+RCSS;document.head.appendChild(s)}

// «أول 55» ليلة عيد الاتحاد الـ55 (1 ديسمبر): شارة في البطاقة. الرقم من السيرفر (e55/u/<uid>)، ونسخة في التلفون
const b55=()=>{const n=+PID.get('e55')||0;return n>0?`<br><em class="pf-55"><i>✦</i>البطاقة الذهبية · رقم ${n} من أول 55<i>✦</i></em>`:''};
async function chk55(){if(PID.get('e55')||Date.now()<1796155200000||sessionStorage.getItem('el3azy_e55c'))return;
  try{sessionStorage.setItem('el3azy_e55c','1');const a=await tok();const n=await fetch(`${FB.db}/e55/u/${a.u}.json?auth=${a.t}`).then(r=>r.ok?r.json():null);
    if(n>0){PID.set('e55',n);const e=document.querySelector('.pf-nm');if(e&&!e.querySelector('.pf-55'))e.insertAdjacentHTML('beforeend',b55())}}catch(e){}}
function open(){
  chk55();addCss();const cur=club(),edit=cur!==null;let pick=cur||null;
  const L=edit?lock():{free:true},locked=!L.free;
  const hrs=t=>{const h=Math.max(1,Math.ceil((t-Date.now())/36e5));return h===1?'ساعة':h===2?'ساعتين':h<=10?h+' ساعات':h+' ساعة'};
  const note=locked?`🔒 غيّرت ناديك هالموسم، تقدر تغيره الموسم القادم`
    :L.grace?`تقدر تعدل خلال ${hrs(L.grace)}، وبعدها تغيير واحد في الموسم`
    :L.left?`تقدر تغير ناديك مرة وحدة في الموسم`
    :`عندك 24 ساعة تعدل، وبعدها تغيير واحد في الموسم`;
  const bg=document.createElement('div');bg.className='fz-bg';
  bg.innerHTML=`<div class="fz-sh" role="dialog" aria-modal="true">${edit?'<button class="fz-x" type="button" aria-label="إغلاق"><svg viewBox="0 0 12 12"><path d="M1.5 1.5l9 9M10.5 1.5l-9 9"/></svg></button>':''}
    <div class="fz-tile"><svg viewBox="2.6 2.6 26.8 26.8" fill="none" stroke="#D7B465" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 5.6q5.3-1.9 10.5 0t10.5 0v4.6q-5.3 1.9-10.5 0t-10.5 0z" fill="rgba(215,180,101,.25)"/><path d="M10.8 4.7v4.5M16 5.6v4.6M21.2 6.6v4.5" stroke-width="1.3"/><path d="M5.5 6.6H3.4M5.5 9.2H3.4M26.5 6.6h2.1M26.5 9.2h2.1" stroke-width="1.2"/><circle cx="16" cy="16.3" r="2.7"/><path d="M11.6 21.2 7.6 10.6M20.4 21.2l4-10.6"/><path d="M10.6 28v-3.2a5.4 5.4 0 0 1 10.8 0V28"/></svg></div>
    <h2>${edit?'بطاقة المشجع':'تشجع أي نادي أنت؟'}</h2>
    ${edit?'<div class="pf" id="pf"><div class="pf-em">لحظة...</div></div>':''}<div class="fz-ed"${edit?' hidden':''}>
    <p class="fz-why">نتيجتك في كل أقسام المنصة تنحسب لـ<b>جمهور ناديك</b>،<br>وكل ما لعبت تساعده يتصدر منافسة الجماهير.</p>
    <div class="fz-grid">${ORDER.map(k=>`<button type="button" data-c="${k}" class="${k===pick?'on':''}"${locked&&k!==cur?' disabled':''}>${crest(k,34)}<span>${CL[k]}</span></button>`).join('')}</div>
    <p class="fz-lock">${note}</p>
    <input class="fz-name" maxlength="16" placeholder="اسمك (اختياري)" value="${esc(name())}">
    <p class="fz-hint">اكتب اسمك عشان يطلع في <b>نخبة جمهور ناديك</b> وفي <b>أعلى المشجعين</b>. مب تسجيل، وإذا خليته فاضي يطلع «مشجع».</p>
    <button class="fz-ok" type="button"></button>
    <div class="fz-row"><button class="fz-link fz-none" type="button"${locked||cur===''?' style="visibility:hidden"':''}>ما أشجع نادي معيّن</button><button class="fz-link fz-close" type="button" style="opacity:.7">${edit?'إغلاق':'بعدين'}</button></div>
    <div class="fz-mv">${edit?'<button class="fz-link fz-mk" type="button">📲 انقل بطاقتك لتلفون ثاني</button>':''}<button class="fz-link fz-gt" type="button">${edit?'عندي رمز نقل':'📲 عندي رمز نقل من تلفون ثاني'}</button></div></div></div>`;
  document.body.appendChild(bg);
  const ok=bg.querySelector('.fz-ok');
  const upd=()=>{ok.disabled=!pick;ok.textContent=pick?(edit&&pick===cur?'حفظ':'أنا مع جمهور '+CL[pick]+' 💪'):'اختار ناديك'};upd();
  bg.querySelectorAll('.fz-grid button').forEach(b=>b.onclick=()=>{if(b.disabled)return;pick=b.dataset.c;bg.querySelectorAll('.fz-grid button').forEach(x=>x.classList.toggle('on',x===b));upd();try{navigator.vibrate&&navigator.vibrate(12)}catch(e){}});
  const close=()=>bg.remove();
  bg.onclick=e=>{if(e.target===bg)close()};
  bg.querySelector('.fz-close').onclick=close;const fx=bg.querySelector('.fz-x');fx&&(fx.onclick=close);
  bg.querySelector('.fz-none').onclick=()=>{set('',bg.querySelector('.fz-name').value);close()};
  ok.onclick=()=>{if(!pick)return;set(pick,bg.querySelector('.fz-name').value);close()};
  const mk=bg.querySelector('.fz-mk');if(mk)mk.onclick=()=>moveOut(bg);
  bg.querySelector('.fz-gt').onclick=()=>moveIn(bg);
  if(edit)profile(bg,close);
}
const TILE='<div class="fz-tile"><svg viewBox="0 0 32 32" fill="none" stroke="#D7B465" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="5" width="11" height="20" rx="2.5" fill="rgba(215,180,101,.25)"/><rect x="17" y="7" width="11" height="20" rx="2.5"/><path d="M12 15h8m-2.5-2.5L20 15l-2.5 2.5"/></svg></div>';
async function moveOut(bg){
  const sh=bg.querySelector('.fz-sh');sh.innerHTML=TILE+'<h2>انقل بطاقتك</h2><p class="fz-why">لحظة، نجهز الرمز...</p>';
  let m;try{m=await makeCode()}catch(e){sh.innerHTML=TILE+'<h2>انقل بطاقتك</h2><p class="fz-err">ما قدرنا نسوي الرمز، تأكد من الإنترنت وجرب مرة ثانية.</p><button class="fz-link fz-close" type="button">إغلاق</button>';sh.querySelector('.fz-close').onclick=()=>bg.remove();return}
  const link=location.origin+'/#nql='+m.code;
  sh.innerHTML=TILE+`<h2>انقل بطاقتك</h2>
    <p class="fz-why">في التلفون الثاني (أو المتصفح الثاني) افتح <b>el3azy.com</b>،<br>واضغط بطاقة المشجع ← <b>«عندي رمز نقل»</b> واكتب:</p>
    <div class="fz-code">${fmtCode(m.code)}</div>
    <p class="fz-lock">⏳ ينتهي بعد <b class="fz-t"></b> · ينستخدم مرة وحدة · لا ترسله لأحد</p>
    <button class="fz-ok fz-cc" type="button">انسخ الرمز</button>
    <p class="fz-hint" style="margin-top:10px">تنقل من X إلى سفاري في نفس التلفون؟ <button class="fz-link fz-cp" type="button" style="padding:2px;font-size:12px">انسخ رابط النقل</button><br>والصقه في سفاري، وينفتح الرمز جاهز.</p>
    <p class="fz-hint">نقاطك وناديك وتوقعاتك تنتقل كلها، وتقدر تلعب من الثنين.</p>
    <div class="fz-row" style="justify-content:center"><button class="fz-link fz-close" type="button">تم</button></div>`;
  const t=sh.querySelector('.fz-t'),tk=()=>{const s=Math.max(0,Math.round((m.e-Date.now())/1e3));if(!document.body.contains(t)){clearInterval(iv);return}t.textContent=`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;if(!s){clearInterval(iv);t.textContent='انتهى'}},iv=setInterval(tk,1000);tk();
  const cp=async(t,btn,done)=>{try{await navigator.clipboard.writeText(t);btn.textContent=done}catch(_){prompt('انسخ:',t)}};
  sh.querySelector('.fz-cc').onclick=e=>cp(fmtCode(m.code),e.target,'✓ تم نسخ الرمز');
  sh.querySelector('.fz-cp').onclick=e=>cp(link,e.target,'✓ تم نسخ الرابط');
  sh.querySelector('.fz-close').onclick=()=>bg.remove();
}
function moveIn(bg,pre,rkMode){
  if(!bg){addCss();bg=document.createElement('div');bg.className='fz-bg';bg.innerHTML='<div class="fz-sh" role="dialog" aria-modal="true"></div>';document.body.appendChild(bg);bg.onclick=e=>{if(e.target===bg)bg.remove()}}
  const sh=bg.querySelector('.fz-sh'),had=club()!==null;
  sh.innerHTML=TILE+`<h2>${rkMode?'رجّع بطاقتك':'عندي رمز نقل'}</h2>
    <p class="fz-why">${rkMode?'اكتب <b>رمز الاسترجاع</b> اللي في بطاقتك<br>(أو رمز نقل من تلفونك الثاني)':'اكتب الرمز اللي طلع لك في تلفونك الثاني<br>(بطاقة المشجع ← «انقل بطاقتك لتلفون ثاني»)'}.</p>
    <input class="fz-name fz-in" placeholder="XXXX-XXXX" autocomplete="off" autocapitalize="characters" spellcheck="false" value="${pre?fmtCode(pickCode(pre)):''}">
    <p class="fz-err"></p>
    ${had?'<p class="fz-hint">البطاقة اللي في هالتلفون بتتبدل بالبطاقة اللي تنقلها.</p>':''}
    <button class="fz-ok fz-go" type="button">${rkMode?'رجّع بطاقتي':'انقل البطاقة'}</button>
    <div class="fz-row" style="justify-content:center"><button class="fz-link fz-close" type="button" style="opacity:.7">${rkMode?'رجوع':'إلغاء'}</button></div>`;
  const inp=sh.querySelector('.fz-in'),go=sh.querySelector('.fz-go'),err=sh.querySelector('.fz-err');
  inp.oninput=()=>{const c=pickCode(inp.value);inp.value=c.length>4?fmtCode(c):c;err.textContent=''};
  sh.querySelector('.fz-close').onclick=()=>rkMode?iconAsk(bg):bg.remove();
  go.onclick=async()=>{if(pickCode(inp.value).length!==8){err.textContent='الرمز 8 حروف وأرقام';return}
    go.disabled=true;go.textContent='لحظة...';
    try{const f=await useCode(pickCode(inp.value));
      sh.innerHTML=TILE+`<h2>رجعت لك بطاقتك ✅</h2><p class="fz-why">${f&&f.c&&f.c!=='none'?`جمهور <b>${CL[f.c]||''}</b>${f.n?' · '+esc(f.n):''}<br>`:''}نقاطك وتوقعاتك كلها هني.</p>`;
      setTimeout(()=>location.reload(),1400)}
    catch(e){go.disabled=false;go.textContent=rkMode?'رجّع بطاقتي':'انقل البطاقة';err.textContent=e.message==='net'?'ما قدرنا نكمل، تأكد من الإنترنت وجرب مرة ثانية':'الرمز غلط أو انتهى. سو رمز جديد من تلفونك الثاني'}};
  if(!pre)setTimeout(()=>inp.focus(),50);
}

function chipHTML(){const c=club(),n=name();
  if(c===null)return '';
  return (c?crest(c,24)+`<span>${CL[c]}</span>`:`<span class="fz-ball">⚽</span><span>محايد</span>`)+(n?`<small>· ${esc(n)}</small>`:'')}
function render(){
  addCss();const c=club();try{banner()}catch(e){}
  // الشعار فوق: في شريط الأقسام، أو أعلى الصفحة الرئيسية
  document.querySelectorAll('.fz-chip').forEach(e=>e.remove());document.querySelectorAll('.fz-top').forEach(e=>e.remove());
  if(c!==null){
    const chip=document.createElement('a');chip.className='fz-chip';chip.setAttribute('role','button');chip.setAttribute('aria-label','بطاقة المشجع');chip.innerHTML=chipHTML();chip.onclick=e=>{e.preventDefault();open()};
    const nav=document.querySelector('.topnav');
    if(nav){nav.style.justifyContent='space-between';nav.insertBefore(chip,nav.firstChild);
      requestAnimationFrame(()=>{const cut=[...chip.querySelectorAll('span,small')].some(e=>e.scrollWidth>e.clientWidth+1);const sm=chip.querySelector('small');if(cut&&sm)sm.style.display='none'})} // المساحة ضيقة: اسم النادي أولى من اسم المشجع
    else{const w=document.querySelector('.wrap');if(w){let h=w.querySelector('.fz-top');if(!h){h=document.createElement('div');h.className='fz-top';w.insertBefore(h,w.firstChild)}h.appendChild(chip)}}
  }
  // بطاقة «تشجع أي نادي انت؟» فوق «منو اللاعب؟» في الصفحة الرئيسية
  const feat=document.getElementById('fanSlot')||document.getElementById('feat');let card=document.querySelector('.fz-card');
  if(c===null&&feat){if(!card){card=document.createElement('a');card.className='tool fz-card';card.setAttribute('role','button');card.href='#';
      card.innerHTML=`<div class="ic">${'<svg viewBox="2.6 2.6 26.8 26.8" fill="none" stroke="url(#gg)" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 5.6q5.3-1.9 10.5 0t10.5 0v4.6q-5.3 1.9-10.5 0t-10.5 0z" class="s"/><path d="M10.8 4.7v4.5M16 5.6v4.6M21.2 6.6v4.5" stroke-width="1.3"/><path d="M5.5 6.6H3.4M5.5 9.2H3.4M26.5 6.6h2.1M26.5 9.2h2.1" stroke-width="1.2"/><circle cx="16" cy="16.3" r="2.7"/><path d="M11.6 21.2 7.6 10.6M20.4 21.2l4-10.6"/><path d="M10.6 28v-3.2a5.4 5.4 0 0 1 10.8 0V28"/></svg>'}</div><div><b>تشجع أي نادي انت؟</b><span class="d">اختار ناديك، ونتيجتك في التحديات تنحسب لجمهوره</span></div><div class="go">‹</div>`;
      card.onclick=e=>{e.preventDefault();open()};feat.parentNode.insertBefore(card,feat)}}
  else if(card)card.remove();
}
/* ---------- تنبيه المكان (قرار إبراهيم 20 نوفمبر) ----------
   داخل متصفح X وغيره: البطاقة ممكن تنمسح لما يسكّر التطبيق → «داخل X ممكن تضيع بطاقتك» (يختفي لين باجر لو سكّره).
   سفاري الآيفون: يمسح بيانات الموقع لو ما انفتح 7 أيام → «حط المنصة على شاشتك» (يختفي شهر). من الأيقونة ما يطلع شي */
const UA=navigator.userAgent||'';
const INAPP=[[/Twitter/i,'X'],[/Instagram/,'انستقرام'],[/Snapchat/,'سناب'],[/musical_ly|TikTok|BytedanceWebview/,'تيك توك'],[/FBAN|FBAV|FB_IAB/,'فيسبوك']].find(([r])=>r.test(UA));
const IOSSAF=!INAPP&&/iP(hone|ad|od)/.test(UA)&&/Safari\//.test(UA)&&!/CriOS|FxiOS|EdgiOS|OPiOS|GSA\//.test(UA)&&!navigator.standalone&&!(window.matchMedia&&matchMedia('(display-mode: standalone)').matches);
const wbCss=`.fz-wb{margin:8px 0 2px;padding:7px 12px;border-radius:12px;border:1px solid rgba(215,180,101,.4);background:rgba(11,34,50,.85);display:flex;gap:8px;align-items:center;font:400 12.5px 'Readex Pro',system-ui,sans-serif;color:#FFF5E5;white-space:nowrap;direction:rtl}
.fz-wb>span{flex:1;overflow:hidden;text-overflow:ellipsis}.fz-wb .fz-link{font-weight:700;padding:2px 4px;font-size:12.5px}.fz-wb .wb-x{background:none;border:0;color:#FFF5E5;opacity:.45;font-size:16px;padding:0 2px;cursor:pointer}
.fz-steps{text-align:right;font-size:13.5px;line-height:1.8;margin:4px 0 12px;padding:0;list-style:none;counter-reset:s}
.fz-steps li{counter-increment:s;display:flex;gap:10px;align-items:flex-start;padding:7px 0;border-bottom:1px solid rgba(215,180,101,.12)}
.fz-steps li:before{content:counter(s);flex:none;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;background:#D7B465;color:#0B2232;font-weight:700;font-size:13px;margin-top:2px}`;
function wbHow(){addCss();const bg=document.createElement('div');bg.className='fz-bg';const has=club()!==null;
  const op=`اضغط <b>⋯</b> أو <b>🧭</b> فوق، واختار <b>«فتح في المتصفح»</b>`,st=INAPP?(has?[`اضغط <b>«انقل بطاقتك»</b> تحت، وانسخ الرمز`,op,`في سفاري: <b>بطاقة المشجع</b> ← <b>«عندي رمز نقل»</b> والصق الرمز`]:[op,`في سفاري: <b>مشاركة</b> ← <b>«إضافة إلى الشاشة الرئيسية»</b>`])
    :[...(has?[`<b>صوّر رمز الاسترجاع</b> اللي تحت واحفظه`]:[]),`اضغط <b>مشاركة</b> تحت`,`اختار <b>«إضافة إلى الشاشة الرئيسية»</b> ← <b>إضافة</b>`,has?`افتح المنصة من الأيقونة، واضغط <b>«هيه، رجّع بطاقتي»</b> واكتب <b>رمز الاسترجاع</b>`:`افتح المنصة من الأيقونة`];
  bg.innerHTML=`<div class="fz-sh" role="dialog" aria-modal="true"><h2>${INAPP?'افتحها برا '+INAPP[1]:'حط المنصة على شاشتك'}</h2>
    <p class="fz-why">${INAPP?'المتصفح اللي داخل التطبيق ممكن يمسح بطاقتك ونقاطك لما تسكّره':'تفتحها بضغطة وحدة، وبطاقتك تظل محفوظة'}</p>
    <ol class="fz-steps">${st.map(x=>`<li><span>${x}</span></li>`).join('')}</ol>
    ${has&&!INAPP?'<div class="pf-rkc" hidden style="margin:0 0 12px"></div>':has?'<button class="fz-ok wb-mv" type="button">📲 انقل بطاقتك</button>':''}<div class="fz-row" style="justify-content:center"><button class="fz-link fz-close" type="button">تم</button></div></div>`;
  document.body.appendChild(bg);bg.onclick=e=>{if(e.target===bg)bg.remove()};bg.querySelector('.fz-close').onclick=()=>bg.remove();
  const mv=bg.querySelector('.wb-mv');if(mv)mv.onclick=()=>moveOut(bg);rkRow(bg.querySelector('.pf-rkc'));gc(INAPP?'wb-how-app':'wb-how-saf')}
function banner(){
  if(!(INAPP||IOSSAF)||/\/(bus|admin)\//.test(location.pathname)||document.querySelector('.fz-wb'))return;
  const K=INAPP?'wb_app':'wb_saf',v=PID.get(K);if(v&&Date.now()<v)return;
  if(!document.getElementById('fz-wbcss')){const c=document.createElement('style');c.id='fz-wbcss';c.textContent=wbCss;document.head.appendChild(c)}
  const b=document.createElement('div');b.className='fz-wb';b.setAttribute('role','note');
  b.innerHTML=`<span>${INAPP?`🔐 داخل <bdi>${INAPP[1]}</bdi> ممكن تضيع بطاقتك`:'📲 حط المنصة على شاشتك'}</span><button class="fz-link wb-how" type="button">كيف؟</button><button class="wb-x" type="button" aria-label="إغلاق">×</button>`;
  b.querySelector('.wb-how').onclick=wbHow;
  b.querySelector('.wb-x').onclick=()=>{const t=new Date(Date.now()+4*36e5);PID.set(K,INAPP?Date.UTC(t.getUTCFullYear(),t.getUTCMonth(),t.getUTCDate()+1)-4*36e5:Date.now()+30*864e5);b.remove();gc(INAPP?'wb-x-app':'wb-x-saf')};
  const slot=document.getElementById('fanSlot'),nav=document.querySelector('.wrap>.topnav');
  if(slot)slot.parentNode.insertBefore(b,slot);else if(nav)nav.after(b);else return;
  gc(INAPP?'wb-show-app':'wb-show-saf')}

/* ---------- 🧢 جائزة ROVE لدوري التوقعات (v3.9، القسم 3أ) ----------
   predict/prize.json (عام: أول 12 حرف من المعرّف). الفايز يطلع له تنبيه ثابت في كل الصفحات + سطر في بطاقته لين يستلم أو تخلص المهلة.
   الاستلام: prize/claim/<الجولة>/<uid> (السيرفر يقبله من الفايز بس، مرة وحدة، قبل المهلة). المسودة تنحفظ في التلفون */
const PZ_EM={abudhabi:'أبوظبي',dubai:'دبي',sharjah:'الشارقة',ajman:'عجمان',uaq:'أم القيوين',rak:'رأس الخيمة',fujairah:'الفجيرة'};
const PZ_CAP={'1.1':"Let's Rove Together",'1.2':'Free Bird','1.3':'Rooted in Abu Dhabi','1.4':'Still a Kid with Dreams','1.5':'Lost in Life'};
let PZ=null,PZp=null;
const pzLoad=()=>PZp||(PZp=fetch(ROOT+'predict/prize.json?v='+Math.floor(Date.now()/6e4)).then(r=>r.ok?r.json():{}).catch(()=>({})).then(d=>PZ=d||{}));
const pzLbl=k=>k==='S'?'بطل الموسم':'الجولة '+k;
function pzMine(){const a=PID.get('fb'),u=a&&a.u?a.u.slice(0,12):null;if(!u||!PZ||!PZ.cfg||!PZ.cfg.on)return null;
  for(const [k,v] of Object.entries(PZ.r||{})){const o=(v.ch||[])[(v.ch||[]).length-1];if(o&&o.u===u&&(o.st==='open'||o.st==='claimed'))
    return {k,o,sent:o.st==='claimed'||!!PID.get('pz_sent_'+k),late:o.st==='open'&&Date.now()>o.d}}return null}
const pzLeft=d=>{const h=Math.max(1,Math.ceil((d-Date.now())/36e5));if(h<24)return h===1?'ساعة':h===2?'ساعتين':h<=10?h+' ساعات':h+' ساعة';const n=Math.ceil(h/24);return n===1?'يوم':n===2?'يومين':n<=10?n+' أيام':n+' يوم'};
const pzCss=`.pz-b{margin:8px 0 2px;padding:10px 12px;border-radius:14px;border:1px solid #D7B465;background:linear-gradient(135deg,rgba(215,180,101,.24),rgba(11,34,50,.92));display:flex;gap:10px;align-items:center;font:400 13px 'Readex Pro',system-ui,sans-serif;color:#FFF5E5;direction:rtl}
.pz-b>span{flex:1;line-height:1.5}.pz-b b{color:#F6E3AE}.pz-b small{display:block;opacity:.8;font-size:11.5px}
.pz-go{flex:none;background:linear-gradient(180deg,#F6E3AE,#D7B465);color:#0B2232;border:0;border-radius:10px;padding:8px 12px;font:700 12.5px 'Readex Pro';cursor:pointer}
.pz-b .pz-x{background:none;border:0;color:#FFF5E5;opacity:.45;font-size:17px;padding:0 2px;cursor:pointer}
.pz-row{margin:0 0 12px;padding:10px 12px;border-radius:12px;border:1px solid rgba(215,180,101,.55);background:rgba(215,180,101,.1);font-size:13px;line-height:1.6;text-align:right;display:flex;gap:8px;align-items:center}
.pz-row>span{flex:1}
.pz-f{display:grid;gap:9px;text-align:right;margin:6px 0 4px}.pz-f label{font-size:12.5px;opacity:.85;display:grid;gap:4px}
.pz-f input,.pz-f select,.pz-f textarea{width:100%;box-sizing:border-box;background:rgba(255,255,255,.06);border:1px solid rgba(215,180,101,.35);border-radius:10px;color:#FFF5E5;font:400 14px 'Readex Pro';padding:9px 10px;direction:rtl}
.pz-f select option{color:#0B2232}.pz-f textarea{min-height:64px;resize:vertical}
.pz-ck{display:flex!important;grid-template-columns:none!important;gap:8px!important;align-items:flex-start;opacity:1!important;font-size:12.5px;line-height:1.6}
.pz-ck input{width:18px!important;height:18px;flex:none;margin-top:2px;accent-color:#D7B465}
.pz-top{display:flex;gap:10px;align-items:center;justify-content:center;margin:2px 0 6px}.pz-top img{width:52px;height:52px;border-radius:50%}`;
function pzCssOn(){if(!document.getElementById('pz-css')){const c=document.createElement('style');c.id='pz-css';c.textContent=pzCss;document.head.appendChild(c)}}
function pzForm(m){addCss();pzCssOn();
  const K='pz_draft_'+m.k,d=PID.get(K)||{nm:name()||''},bg=document.createElement('div');bg.className='fz-bg';
  const opt=(o,v)=>Object.entries(o).map(([k,t])=>`<option value="${k}"${k===v?' selected':''}>${esc(t)}</option>`).join('');
  bg.innerHTML=`<div class="fz-sh" role="dialog" aria-modal="true"><div class="pz-top"><img src="${ROOT}assets/sponsors/rove/badge.webp" alt="ROVE"></div>
    <h2>🧢 مبروك! فزت بكاب ROVE</h2><p class="fz-why">${pzLbl(m.k)} في دوري التوقعات · باقي <b>${pzLeft(m.o.d)}</b> على الاستلام<br>يوصلك من ROVE داخل الإمارات بدون رسوم</p>
    <div class="pz-f">
     <label>الاسم<input name="nm" maxlength="40" value="${esc(d.nm||'')}" autocomplete="name"></label>
     <label>رقم التلفون<input name="ph" inputmode="tel" dir="ltr" placeholder="05xxxxxxxx" value="${esc(d.ph||'')}" autocomplete="tel"></label>
     <label>الإمارة<select name="em"><option value="">اختار</option>${opt(PZ_EM,d.em)}</select></label>
     <label>العنوان<textarea name="ad" maxlength="200" placeholder="المنطقة، الشارع، رقم البيت أو الشقة">${esc(d.ad||'')}</textarea></label>
     <label>الكاب (الإصدار الأول)<select name="cap"><option value="">اختار</option>${opt(PZ_CAP,d.cap)}</select></label>
     <label>اللون (حسب المتوفر)<input name="col" maxlength="20" value="${esc(d.col||'')}"></label>
     <label class="pz-ck"><input type="checkbox" name="ok"${d.ok?' checked':''}><span>أوافق إن بياناتي تستخدم للتوصيل بس، وتنحذف بعد ما يوصلني الكاب</span></label>
    </div><p class="fz-err"></p>
    <button class="fz-ok pz-send" type="button" disabled>أرسل بياناتي</button>
    <div class="fz-row" style="justify-content:center"><button class="fz-link fz-close" type="button">بعدين</button></div></div>`;
  document.body.appendChild(bg);const $=n=>bg.querySelector(`[name="${n}"]`),go=bg.querySelector('.pz-send'),err=bg.querySelector('.fz-err');
  const val=()=>{const ph=$('ph').value.replace(/[\s-]/g,'').replace(/^(\+|00)971/,'0');return{nm:$('nm').value.replace(/[<>"'`\\]/g,'').trim(),ph,em:$('em').value,ad:$('ad').value.replace(/[<>"'`\\]/g,'').trim(),cap:$('cap').value,col:$('col').value.replace(/[<>"'`\\]/g,'').trim(),ok:$('ok').checked}};
  const upd=()=>{const v=val();PID.set(K,v);go.disabled=!v.ok;};
  bg.querySelectorAll('input,select,textarea').forEach(e=>{e.oninput=upd;e.onchange=upd});upd();
  bg.onclick=e=>{if(e.target===bg)bg.remove()};bg.querySelector('.fz-close').onclick=()=>bg.remove();
  go.onclick=async()=>{const v=val();
    const bad=v.nm.length<2?'اكتب اسمك':!/^05[0-9]{8}$/.test(v.ph)?'رقم التلفون لازم يبدا بـ05 ويكون 10 أرقام':!v.em?'اختار الإمارة':v.ad.length<6?'اكتب العنوان':!v.cap?'اختار الكاب':'';
    if(bad){err.textContent=bad;return}
    go.disabled=true;go.textContent='...';err.textContent='';
    try{const a=await tok();const body={nm:v.nm.slice(0,40),ph:v.ph,em:v.em,ad:v.ad.slice(0,200),cap:v.cap,ok:true,t:{'.sv':'timestamp'},...(v.col?{col:v.col.slice(0,20)}:{})};
      const r=await fetch(`${FB.db}/prize/claim/${m.k}/${a.u}.json?auth=${a.t}`,{method:'PUT',body:JSON.stringify(body)});
      if(!r.ok)throw new Error(r.status===401?'deny':'net');
      PID.set('pz_sent_'+m.k,1);try{localStorage.removeItem('el3azy_'+K)}catch(e){}gc('prize-claim');
      bg.querySelector('.fz-sh').innerHTML=`<div class="pz-top"><img src="${ROOT}assets/sponsors/rove/badge.webp" alt=""></div><h2>✅ استلمنا بياناتك</h2><p class="fz-why">الكاب في الطريق، ونتواصل وياك على رقمك قبل التوصيل.</p><button class="fz-ok fz-close" type="button">تم</button>`;
      bg.querySelector('.fz-close').onclick=()=>{bg.remove();pzPaint()}}
    catch(e){go.disabled=false;go.textContent='أرسل بياناتي';err.textContent=e.message==='deny'?'ما قدرنا نرسل: المهلة انتهت أو هذي مب البطاقة الفايزة':'ما قدرنا نرسل، تأكد من الإنترنت وجرب مرة ثانية'}};
}
function pzRow(){const m=pzMine();if(!m)return '';pzCssOn();
  return m.sent?`<div class="pz-row"><span>✅ <b>كاب ROVE</b> (${pzLbl(m.k)}): استلمنا بياناتك، والكاب في الطريق</span></div>`
    :m.late?`<div class="pz-row"><span>انتهت مهلة استلام كاب ROVE (${pzLbl(m.k)})</span></div>`
    :`<div class="pz-row"><span>🧢 عندك جائزة ما استلمتها: <b>كاب ROVE</b> (${pzLbl(m.k)}) · باقي ${pzLeft(m.o.d)}</span><button class="pz-go" type="button">استلم</button></div>`}
function pzPaint(){document.querySelectorAll('.pz-b').forEach(e=>e.remove());const m=pzMine();if(!m||m.sent||m.late)return;
  if(/\/admin\//.test(location.pathname))return;
  const X='pz_x_'+m.k,v=PID.get(X);if(v&&Date.now()<v)return;
  pzCssOn();
  const b=document.createElement('div');b.className='pz-b';b.setAttribute('role','status');
  b.innerHTML=`<span>🧢 <b>مبروك! فزت بكاب ROVE</b><small>${pzLbl(m.k)} في دوري التوقعات · باقي ${pzLeft(m.o.d)} على الاستلام</small></span><button class="pz-go" type="button">استلم جائزتك</button><button class="pz-x" type="button" aria-label="إغلاق">×</button>`;
  b.querySelector('.pz-go').onclick=()=>pzForm(m);
  b.querySelector('.pz-x').onclick=()=>{PID.set(X,Date.now()+12*36e5);b.remove();gc('prize-x')};
  const slot=document.getElementById('fanSlot'),nav=document.querySelector('.wrap>.topnav'),w=document.querySelector('.wrap');
  if(slot)slot.parentNode.insertBefore(b,slot);else if(nav)nav.after(b);else if(w)w.insertBefore(b,w.firstChild);else return;
  if(!sessionStorage.getItem('el3azy_pzs')){sessionStorage.setItem('el3azy_pzs','1');gc('prize-show')}}
pzLoad().then(()=>{if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',pzPaint);else pzPaint()});

/* ── حلقة الأسبوع (قرار إبراهيم 10 ديسمبر): شكل بس، ما تعطي نقاط ولا تغير ترتيب ──
   14 قطعة (قطع شعار المنصة). كل تحدي تلعبه في يوم = قطعة، والتحدي الواحد مرة في اليوم، وأقصى شي قطعتين في اليوم.
   السيرفر: fans/ring.json (_tools/fans/ring.py) · التلفون: EL3FAN.mark(رمز) تنور القطعة على طول لين يثبتها السيرفر */
const RT=[[300,20,422,48,346,138],[422,48,412,174,346,138],[422,48,519,125,412,174],[519,125,455,235,412,174],[519,125,573,238,455,235],[573,238,468,309,455,235],[573,238,573,362,468,309],[573,362,447,381,468,309],[573,362,519,475,447,381],[519,475,398,437,447,381],[519,475,422,552,398,437],[422,552,328,466,398,437],[422,552,300,580,328,466],[300,580,254,462,328,466],[300,580,178,552,254,462],[178,552,188,426,254,462],[178,552,81,475,188,426],[81,475,145,365,188,426],[81,475,27,362,145,365],[27,362,132,291,145,365],[27,362,27,238,132,291],[27,238,153,219,132,291],[27,238,81,125,153,219],[81,125,202,163,153,219],[81,125,178,48,202,163],[178,48,272,134,202,163],[178,48,300,20,272,134],[300,20,346,138,272,134]],RC=["#D8232A","#910C15","#952C49","#5E0224","#6EC1F0","#4691BA","#FFFFFF","#CECECE","#D7A93B","#A47C05","#FFD21F","#C6A31E","#1E5FC2","#013681","#683C9F","#3F106B","#F28C1E","#B3650C","#C2571A","#853400","#1FA055","#006E35","#12A89D","#0D766E","#C4CAD0","#969BA0","#525961","#2C3138"];
const RS=1794859200000,RDY=864e5,RPER=2,RN=14,RDN=['الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد','الإثنين'];
const RCH={m:['🕵️','منو اللاعب؟'],e:['🧠','تحدي الخبير'],g:['🔢','شبكة الدوري'],p:['🔮','التوقعات'],t:['🧩','التشكيلة'],k:['🖐️','الخماسي'],r:['⭐','قيّم اللاعبين'],b:['🚌','الباص']};
const rDay=t=>Math.floor(((t||Date.now())-RS)/RDY)+1,rWk=d=>Math.ceil(d/7);
let RING=null,RINGP=null;
function ringLoad(){return RINGP||(RINGP=fetch(ROOT+'fans/ring.json?v='+Math.floor(Date.now()/6e4)).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>(RING=j,j)))}
function mark(c,t){const d=rDay(t),w=rWk(d);if(d<1||!RCH[c])return;let L=PID.get('ring');if(!L||L.w!==w||!Array.isArray(L.d))L={w,d:['','','','','','','']};
  const i=(d-1)%7;if(!L.d[i].includes(c)&&L.d[i].length<RPER){L.d[i]+=c;PID.set('ring',L)}}
function myU(){const a=PID.get('fb');return a&&a.u?a.u.slice(0,12):null}
function myRing(){const d=rDay(),w=rWk(d),u=myU(),S=RING&&RING.w===w&&u&&RING.u&&RING.u[u]||null,L=PID.get('ring'),loc=L&&L.w===w?L.d:null;
  const days=[0,1,2,3,4,5,6].map(i=>{let s=(S&&S[i])||'';for(const c of (loc&&loc[i])||'')if(!s.includes(c)&&s.length<RPER)s+=c;return s});
  return {w,days,n:days.reduce((a,s)=>a+s.length,0),today:(d-1)%7}}
const hasBadge=u=>!!(RING&&RING.prev&&(RING.prev.done||[]).includes(String(u||'').slice(0,12)));
const RBG='conic-gradient(from -13deg,'+RC.filter((c,i)=>i%2===0).join(',')+','+RC[0]+')';
function badge(u){return hasBadge(u)?`<i class="rg-bd" title="كمّل حلقة الأسبوع ${RING.prev.w}" aria-label="كمّل حلقة الأسبوع" style="display:inline-block;width:13px;height:13px;border-radius:50%;vertical-align:-1px;margin:0 5px;background:${RBG};-webkit-mask:radial-gradient(circle,transparent 44%,#000 47%);mask:radial-gradient(circle,transparent 44%,#000 47%);flex:none"></i>`:''}
function ringSVG(n,sz){let h='';for(let i=0;i<RN;i++)for(const j of [2*i,2*i+1]){const p=RT[j],on=i<n;
    h+=`<path d="M${p[0]} ${p[1]}L${p[2]} ${p[3]}L${p[4]} ${p[5]}Z" fill="${on?RC[j]:'rgba(255,245,229,.05)'}" stroke="${on?'#071D2B':'rgba(215,180,101,.32)'}" stroke-width="${on?3.4:2.4}" stroke-linejoin="round"/>`}
  return `<svg viewBox="0 0 600 600" width="${sz}" height="${sz}" aria-hidden="true">${h}</svg>`}
function ringH(){const R=myRing(),full=R.n>=RN,left=RPER-R.days[R.today].length,miss=R.days.slice(0,R.today).some(s=>s.length<RPER),me=myU();
  const msg=full?'🎉 كمّلت حلقتك! شارتك الذهبية تطلع جنب اسمك في الترتيب الأسبوع القادم'
    :miss?'فاتك يوم هالأسبوع، فالحلقة ما بتكمل. حلقة جديدة تبدا الثلاثاء'
    :left>0?`باقي لك اليوم <b>${left===2?'قطعتين':'قطعة'}</b>: العب أي ${left===2?'تحديين':'تحدي'}`:'✅ خلّصت قطعتين اليوم، ارجع باجر وكمّل';
  const pips=R.days.map((s,i)=>`<span class="${i===R.today?'td':''}${i>R.today?' ft':''}" title="${RDN[i]}"><i class="${s.length>0?'on':''}"></i><i class="${s.length>1?'on':''}"></i><small>${'ثرخجسحن'[i]}</small></span>`).join('');
  return `<div class="rg"><div class="rg-v">${ringSVG(R.n,104)}<div class="rg-c"><b>${R.n}</b><span>من 14</span></div></div>
   <div class="rg-t"><b>حلقة الأسبوع ${hasBadge(me)?badge(me):''}</b><small>${msg}</small><div class="rg-d">${pips}</div>
   <small class="rg-h">كل تحدي تلعبه قطعة، وقطعتين في اليوم</small>${full?'<button class="fz-ok rg-sh" type="button">شارك حلقتك</button>':''}</div></div>`}
async function ringShare(){const R=myRing(),n=(name()||'').trim(),c=club(),W=1080,H=1350,cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d');
  try{await document.fonts.load("700 40px 'Readex Pro'")}catch(e){}
  let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0C2638');g.addColorStop(.55,'#071D2B');g.addColorStop(1,'#051521');x.fillStyle=g;x.fillRect(0,0,W,H);
  x.strokeStyle='rgba(215,180,101,.55)';x.lineWidth=3;x.beginPath();x.roundRect(28,28,W-56,H-56,40);x.stroke();
  x.direction='rtl';x.textAlign='center';x.textBaseline='middle';
  if(!window.EL3CARD)await new Promise(ok=>{const sc=document.createElement('script');sc.src='/assets/card.js';sc.onload=sc.onerror=ok;document.head.append(sc)});
  if(window.EL3CARD){await EL3CARD.ready();EL3CARD.head(x,W,{title:'كمّلت حلقة الأسبوع',ts:70})}   // الشعار الكامل (assets/card.js)
  x.direction='rtl';x.textAlign='center';x.textBaseline='middle';
  const s=600/1.15,ox=(W-s)/2,oy=290;x.save();x.translate(ox,oy);x.scale(s/600,s/600);
  RT.forEach((p,j)=>{x.beginPath();x.moveTo(p[0],p[1]);x.lineTo(p[2],p[3]);x.lineTo(p[4],p[5]);x.closePath();x.fillStyle=RC[j];x.fill();x.strokeStyle='#071D2B';x.lineWidth=3.4;x.lineJoin='round';x.stroke()});x.restore();
  x.fillStyle='#FFF5E5';x.font="700 120px 'Readex Pro'";x.fillText('14',W/2,oy+s/2-14);x.fillStyle='#D7B465';x.font="600 32px 'Readex Pro'";x.fillText('قطعة في 7 أيام',W/2,oy+s/2+62);
  x.fillStyle='#FFF5E5';x.font="700 52px 'Readex Pro'";x.fillText(n||(c&&c!=='none'?'مشجع '+CL[c]:'مشجع'),W/2,880);
  if(c&&c!=='none'){x.fillStyle='#D7B465';x.font="500 34px 'Readex Pro'";x.fillText('جمهور '+CL[c],W/2,940)}
  const used=[...new Set(R.days.join(''))].map(k=>RCH[k]).filter(Boolean);
  x.font="56px 'Readex Pro'";const gp=96,x0=W/2+(used.length-1)*gp/2;used.forEach((u,i)=>x.fillText(u[0],x0-i*gp,1050));
  x.fillStyle='rgba(255,245,229,.75)';x.font="500 30px 'Readex Pro'";x.fillText('كل يوم تحديين، 7 أيام بدون ما يفوتني يوم',W/2,1140);
  if(window.EL3CARD)EL3CARD.foot(x,W,1272,'كمّل حلقتك أنت بعد','el3azy.com');
  const blob=await new Promise(ok=>cv.toBlob(ok,'image/png')),txt=`كمّلت حلقة الأسبوع في منصة العازي 🔘\n14 قطعة في 7 أيام، كل يوم تحديين\n\nكمّل حلقتك أنت بعد 👇\nel3azy.com\n#منصة_العازي`;
  gc('ring-share');
  try{const f=new File([blob],'el3azy-ring.png',{type:'image/png'});if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f],text:txt});return}}catch(e){if(e&&e.name==='AbortError')return}
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='el3azy-ring.png';a.click();window.open('https://x.com/intent/post?text='+encodeURIComponent(txt),'_blank')}
const RCSS=`.rk-d summary{cursor:pointer;font-size:12.5px;color:rgba(255,245,229,.6);list-style:none;padding:4px 0}.rk-d summary::-webkit-details-marker{display:none}.rk-d[open] summary{color:#F6E3AE}.rk-n{display:block;margin-top:6px;color:#F6E3AE;opacity:.85}.pf-mh{white-space:nowrap;font-size:12px;color:rgba(255,245,229,.6);line-height:1.6}
.rg{display:flex;gap:14px;align-items:center;margin:4px 0 14px;padding:12px;border-radius:18px;background:linear-gradient(180deg,rgba(215,180,101,.10),rgba(215,180,101,.03));border:1px solid rgba(215,180,101,.28);text-align:right}
.rg-v{position:relative;flex:none;width:104px;height:104px}.rg-c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1}
.rg-c b{font:700 26px 'Readex Pro';color:#FFF5E5}.rg-c span{font:500 10.5px 'Readex Pro';color:#D7B465;margin-top:3px}
.rg-t{flex:1;min-width:0}.rg-t>b{display:flex;align-items:center;font:700 15px 'Readex Pro';color:#F2DDA4}.rg-t>small{display:block;font-size:12.5px;line-height:1.6;opacity:.9;margin-top:2px}.rg-t>small b{color:#F2DDA4}
.rg-d{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;margin:8px 0 4px}.rg-d span{display:flex;flex-direction:column;align-items:center;gap:2px}
.rg-d i{display:block;width:12px;height:5px;border-radius:3px;background:rgba(255,245,229,.12)}.rg-d i.on{background:#D7B465}.rg-d .ft i{opacity:.5}
.rg-d small{font-size:9.5px;opacity:.6;margin-top:1px}.rg-d .td small{opacity:1;color:#F2DDA4;font-weight:700}
.rg-h{display:block;font-size:10.5px!important;opacity:.6!important}.rg-sh{margin-top:8px!important;padding:9px!important;font-size:14px!important}`;
/* ---------- أول فتح من أيقونة الشاشة الرئيسية (قرار إبراهيم 18 ديسمبر) ----------
   أيقونة الآيفون تطبيق منفصل عن سفاري وما تشوف بطاقته، فكانت المنصة تسوي له بطاقة جديدة بدون ما تسأله.
   الحين: لو انفتحت من الأيقونة وما في بطاقة في التلفون، نسأله «عندك بطاقة قبل؟» قبل ما يلعب */
const STAND=!!(navigator.standalone||(window.matchMedia&&matchMedia('(display-mode: standalone)').matches));
const hasCard=()=>!!(PID.get('fb','el3azy_mano_fb')||PID.get('fb','el3azy_rate_fb'))||club()!==null;
function iconAsk(bg){
  if(!bg){addCss();bg=document.createElement('div');bg.className='fz-bg fz-ia';bg.innerHTML='<div class="fz-sh" role="dialog" aria-modal="true"></div>';document.body.appendChild(bg)}
  const sh=bg.querySelector('.fz-sh');
  sh.innerHTML=TILE+`<h2>عندك بطاقة مشجع قبل؟</h2>
    <p class="fz-why">لو كنت تلعب في المنصة من المتصفح قبل، رجّع بطاقتك ونقاطك برمز الاسترجاع</p>
    <button class="fz-ok ia-y" type="button">🔐 هيه، رجّع بطاقتي</button>
    <div class="fz-row" style="justify-content:center"><button class="fz-link ia-n" type="button">لا، أنا مشجع جديد</button></div>`;
  sh.querySelector('.ia-y').onclick=()=>{gc('icon-ask-yes');moveIn(bg,null,true)};
  sh.querySelector('.ia-n').onclick=()=>{PID.set('ia_new',1);gc('icon-ask-new');bg.remove()};
}
function iconFirst(){if(!STAND||hasCard()||PID.get('ia_new')||/\/admin\//.test(location.pathname)||/nql=/.test(location.hash)||document.querySelector('.fz-ia'))return;gc('icon-ask');iconAsk()}
window.EL3FAN={club,name,set,open,render,sync,tok,lock,pzForm,pzMine,pzLoad,mark,ring:ringLoad,badge,hasBadge,myRing};
window.EL3FAN._i={PID,FB,tok,makeCode,useCode,addCss,esc,gc,CL};
/* التسجيل (Google والإيميل): ملف منفصل ينحمل بعد البطاقة */
(()=>{if(window.EL3REG||document.querySelector('script[data-reg]'))return;const s=document.createElement('script');s.src=ROOT+'assets/reg.js?v=3';s.async=true;s.dataset.reg='1';document.head.appendChild(s)})();
ringLoad();
const go=()=>{healedNote();noticeNote();render();sync();heal();iconFirst();
  const m=location.hash.match(/nql=([A-Za-z0-9-]{8,9})/);if(m){history.replaceState(null,'',location.pathname+location.search);moveIn(null,m[1])}};
document.readyState==='loading'?document.addEventListener('DOMContentLoaded',go):go();
})();

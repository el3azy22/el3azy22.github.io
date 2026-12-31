/* منصة العازي · التسجيل (قرار إبراهيم 29 ديسمبر): مجاني بس — Google والإيميل برابط دخول.
   - التحديات كلها تظل بدون تسجيل. التسجيل يربط بطاقة المشجع الحالية (الحساب المجهول) بحسابه، فنقاطه ونادِيه ما يتغيرون.
   - fv/<uid> = true: المشجع مسجّل بإيميل مأكد (السيرفر يقبلها بس لو الإيميل مأكد في التوكن). ما ننحفظ الإيميل في القاعدة.
   - لو الحساب (Google أو الإيميل) مربوط ببطاقة ثانية: ندخله على بطاقته المسجلة بعد ما يوافق (البطاقة اللي في التلفون تتبدل). */
(()=>{
const F=window.EL3FAN;if(!F||!F._i)return;
const {PID,FB,tok,makeCode,useCode,addCss,esc,gc,CL}=F._i;
const IT='https://identitytoolkit.googleapis.com/v1/accounts:';
const UA=navigator.userAgent||'';
const INAPP=/Twitter|Instagram|Snapchat|musical_ly|TikTok|BytedanceWebview|FBAN|FBAV|FB_IAB|; wv\)/i.test(UA);
const post=(m,b)=>fetch(IT+m+'?key='+FB.key,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(b)}).then(async r=>{const j=await r.json().catch(()=>({}));if(!r.ok||j.error)throw new Error((j.error&&j.error.message)||'net');return j});
const claims=t=>{try{return JSON.parse(decodeURIComponent(escape(atob(t.split('.')[1].replace(/-/g,'+').replace(/_/g,'/')))))}catch(e){return{}}};
const mask=e=>{const [a,b]=(e||'').split('@');return a&&b?(a.length<=2?a[0]+'•':a.slice(0,2)+'•••')+'@'+b:''};
const reg=()=>PID.get('reg');                         // {e, p:'google'|'apple'|'email'}
const CSS=`.rg-r{margin:10px 0 6px;padding:14px;border-radius:18px;background:linear-gradient(160deg,rgba(23,64,90,.9),rgba(11,36,53,.9));border:1px solid rgba(215,180,101,.3);text-align:center}
.rg-r h4{margin:0 0 4px;font:700 15px 'Readex Pro';color:#FFF5E5}.rg-r p{margin:0 0 12px;font:400 12px 'Readex Pro';color:rgba(255,245,229,.65);line-height:1.7}
.rg-b{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;box-sizing:border-box;height:46px;border-radius:23px;border:1px solid rgba(255,245,229,.18);background:#FFF5E5;color:#071D2B;font:600 14.5px 'Readex Pro',system-ui,-apple-system,sans-serif;cursor:pointer;margin-bottom:8px;white-space:nowrap}
.rg-b.a{background:#000;color:#fff;border-color:rgba(255,255,255,.25)}.rg-b.a svg{width:19px;height:19px;margin-top:-2px}
.rg-b.e{background:none;color:#F6E3AE;border-color:rgba(215,180,101,.45)}.rg-b svg{width:20px;height:20px;flex:none}
.rg-g{display:flex;justify-content:center;min-height:46px;margin-bottom:8px}
.rg-ok{display:flex;align-items:center;justify-content:center;gap:8px;font:600 13px 'Readex Pro';color:#F6E3AE}.rg-ok small{color:rgba(255,245,229,.55);font-weight:400;direction:ltr}
.rg-n{font:400 11px 'Readex Pro';color:rgba(255,245,229,.5);margin-top:4px;line-height:1.6}
.rg-in{direction:ltr;text-align:center}
.rg-x{display:flex;justify-content:center;gap:8px;margin-top:12px}.rg-x button{flex:1;max-width:150px;height:36px;border-radius:18px;background:none;border:1px solid rgba(215,180,101,.4);color:#F6E3AE;font-size:12.5px;font-weight:600;cursor:pointer;white-space:nowrap;text-decoration:none}.rg-x .rg-del{border-color:rgba(255,140,130,.35);color:rgba(255,170,160,.9)}
.rg-r,.rg-r *{font-family:'Readex Pro',system-ui,-apple-system,sans-serif}
.rg-cd{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:center;text-align:right;padding:11px 14px;margin:0 0 8px;border-radius:16px;background:rgba(255,245,229,.05);border:1px solid rgba(215,180,101,.28);font-family:'Readex Pro',system-ui,sans-serif}
.rg-cd b{grid-column:1/-1;font-size:11.5px;font-weight:500;color:rgba(255,245,229,.6)}.rg-cd span{font-size:14px;font-weight:600;color:#FFF5E5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rg-cd em{font-style:normal;font-size:14px;font-weight:700;color:#D7B465;white-space:nowrap}`;
function css(){if(document.getElementById('rg-css'))return;const s=document.createElement('style');s.id='rg-css';s.textContent=CSS;document.head.appendChild(s)}
const GI='<svg viewBox="0 0 48 48"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>';
const EI='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/></svg>';

/* بعد ما ينربط: نخزن التوكن الجديد ونكتب fv */
async function done(j,p,email){
  const a={t:j.idToken,r:j.refreshToken,u:j.localId,exp:Date.now()+(+j.expiresIn||3600)*1e3};PID.set('fb',a);
  const e=email||j.email||claims(j.idToken).email||'';PID.set('reg',{e,p});
  try{await fetch(`${FB.db}/fv/${a.u}.json?auth=${a.t}`,{method:'PUT',body:'true'})}catch(x){}
  gc('reg-'+p);return a}
/* الحساب مربوط ببطاقة ثانية: ندخله عليها (بعد موافقته) */
async function switchTo(j,p,email){
  const a=await done(j,p,email);
  const f=await fetch(`${FB.db}/f/${a.u}.json?auth=${a.t}`).then(x=>x.ok?x.json():null).catch(()=>null);
  try{const ks=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^el3azy_/.test(k)&&!/^el3azy_(fb|reg|club|name|fan_srv|tz_sent)$/.test(k))ks.push(k)}ks.forEach(k=>localStorage.removeItem(k))}catch(x){}
  if(f&&f.c){PID.set('fan_srv',f);PID.set('club',f.c==='none'?'':f.c);PID.set('name',f.n||'')}
  ['rk','heal','heal_t'].forEach(k=>{try{localStorage.removeItem('el3azy_'+k)}catch(x){}});
  return f}
const SWQ='هالحساب مسجّل ببطاقة ثانية ونقاطها محفوظة فيها.\nندخلك عليها؟ البطاقة اللي في هالتلفون بتتبدل فيها.';
/* الحساب مربوط ببطاقة ثانية: نعرض البطاقتين (الاسم والنادي والنقاط) والمشجع يختار (طلب إبراهيم 31 ديسمبر: محد يضيّع نقاطه بالغلط).
   'switch' = ادخل على البطاقة المسجلة · 'keep' = خلّ بطاقة هالتلفون (البطاقة الثانية تنحذف، بس لو نقاطها أقل أو نفس) · 'cancel' */
async function cardInfo(u,t){
  const f=await fetch(`${FB.db}/f/${u}.json?auth=${t}`).then(x=>x.ok?x.json():null).catch(()=>null);
  let pts=0;try{const A=await fetch('/fans/acc.json?v='+Math.floor(Date.now()/6e4)).then(x=>x.ok?x.json():{});const k=u.slice(0,12);   // users = {التحدي: {uid12: {pts}}}: المجموع من كل التحديات
    Object.values((A&&A.users)||{}).forEach(g=>{pts+=((g||{})[k]||{}).pts||0})}catch(e){}
  return {n:(f&&f.n)||'',c:(f&&f.c&&f.c!=='none')?f.c:'',pts}}
function pickCard(a,k){return new Promise(async res=>{
  addCss();css();const bg=document.createElement('div');bg.className='fz-bg';bg.style.zIndex='100000';
  bg.innerHTML='<div class="fz-sh" role="dialog" aria-modal="true"><h2>عندك بطاقتين</h2><p class="fz-why">لحظة...</p></div>';document.body.appendChild(bg);
  const [me,ot]=await Promise.all([cardInfo(a.u,a.t),cardInfo(k.localId,k.idToken)]);
  const row=(t,x)=>`<div class="rg-cd"><b>${t}</b><span>${esc(x.n||'بدون اسم')}${x.c?' · جمهور '+(CL[x.c]||''):''}</span><em>${x.pts} نقطة</em></div>`;
  const keep=ot.pts<=me.pts;
  bg.querySelector('.fz-sh').innerHTML=`<h2>عندك بطاقتين</h2><p class="fz-why">هالحساب مسجّل ببطاقة ثانية. اختار البطاقة اللي تبا تكمل فيها.</p>
   ${row('البطاقة المسجلة بحسابك',ot)}${row('بطاقة هالتلفون',me)}
   ${(()=>{const sw=(c)=>`<button class="${c}" data-v="switch" type="button"${c==='fz-ok'?'':' style="margin-top:8px"'}>ادخل على بطاقتي المسجلة</button>`,
     kp=(c)=>`<button class="${c}" data-v="keep" type="button"${c==='fz-ok'?'':' style="margin-top:8px"'}>خلّ بطاقة هالتلفون وسجّلها بحسابي</button><p class="rg-n">${ot.pts?'نقاط البطاقة الثانية ('+ot.pts+') بتنحذف.':'البطاقة الثانية فاضية وبتنحذف.'}</p>`;
     return !keep?sw('fz-ok')+'<p class="rg-n">بطاقتك المسجلة فيها نقاط أكثر، فتقدر تدخل عليها بس.</p>':me.pts>ot.pts?kp('fz-ok')+sw('rg-b e'):sw('fz-ok')+kp('rg-b e')})()}
   <button class="rg-b e" data-v="cancel" type="button" style="margin-top:8px;border-color:transparent;color:rgba(255,245,229,.6)">إلغاء</button>`;
  bg.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{const v=b.dataset.v;if(v==='keep'&&!confirm('متأكد؟ البطاقة الثانية بتنحذف نهائي، وحسابك بيرتبط ببطاقة هالتلفون.'))return;bg.remove();res(v)})})}
/* حذف البطاقة الثانية بتوكنها: طلب حذف بياناتها (dl، purge.yml يمسحها) وحذف حسابها على طول عشان الحساب يتحرر */
async function dropOther(k){
  try{await fetch(`${FB.db}/dl/${k.localId}.json?auth=${k.idToken}`,{method:'PUT',body:JSON.stringify({'.sv':'timestamp'})})}catch(e){}
  await post('delete',{idToken:k.idToken});gc('reg-drop')}

/* ---------- Google (Google Identity Services) ---------- */
let GID=null;
async function gClient(){if(GID)return GID;try{GID=localStorage.getItem('el3azy_gid')||null}catch(e){}if(GID)return GID;
  // معرّف Google من إعدادات المشروع (يتبدل لو انعادت إعدادات Google في Firebase)
  try{const j=await post('createAuthUri',{providerId:'google.com',continueUri:location.origin+'/'});GID=new URL(j.authUri).searchParams.get('client_id')}catch(e){}
  GID=GID||'31493646841-k3m9qkptcbkgdnrmkgu7m3ault91jk1q.apps.googleusercontent.com';try{localStorage.setItem('el3azy_gid',GID)}catch(e){}return GID}
function gLib(){return window.google&&google.accounts&&google.accounts.id?Promise.resolve():new Promise((ok,no)=>{const s=document.createElement('script');s.src='https://accounts.google.com/gsi/client';s.async=1;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
/* ربط حساب خارجي (Google أو Apple) بالبطاقة الحالية، أو الدخول على بطاقته المسجلة */
async function idp(cred,pv,msg,nonce){
  msg('لحظة...');const a=await tok();
  const b={postBody:'id_token='+encodeURIComponent(cred)+'&providerId='+pv+'.com'+(nonce?'&nonce='+nonce:''),requestUri:location.origin,returnSecureToken:true,returnIdpCredential:true};
  let j;try{j=await post('signInWithIdp',Object.assign({idToken:a.t},b))}catch(e){
    if(!/FEDERATED_USER_ID_ALREADY_LINKED|EMAIL_EXISTS|CREDENTIAL_ALREADY_IN_USE/.test(e.message))throw e;j=null}
  if(j&&j.localId===a.u&&!j.errorMessage){await done(j,pv);return 'linked'}
  const k=await post('signInWithIdp',b);
  const v=await pickCard(a,k);if(v==='cancel')return 'cancel';
  if(v==='switch'){await switchTo(k,pv);return 'switched'}
  msg('لحظة...');await dropOther(k);
  try{const j2=await post('signInWithIdp',Object.assign({idToken:(await tok()).t},b));if(j2.localId===a.u){await done(j2,pv);return 'linked'}}catch(e){}
  alert('البطاقة الثانية انحذفت. اضغط زر التسجيل مرة ثانية عشان نربط حسابك ببطاقة هالتلفون.');return 'cancel'}
const gCred=(c,msg)=>idp(c,'google',msg);

/* ---------- Apple (Sign in with Apple JS · معرّف الموقع ae.el3azy.web) ---------- */
const AP={id:'ae.el3azy.web',ret:'https://el3azy.com/'};
const AI='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.03-1.5-2.62-1.7-3.18-1.73-1.35-.14-2.64.8-3.33.8-.69 0-1.74-.78-2.87-.76-1.47.02-2.83.86-3.59 2.18-1.53 2.66-.39 6.6 1.1 8.76.73 1.06 1.6 2.24 2.73 2.2 1.1-.04 1.51-.71 2.84-.71 1.32 0 1.7.71 2.86.69 1.18-.02 1.93-1.07 2.65-2.13.84-1.22 1.18-2.41 1.2-2.47-.03-.01-2.27-.87-2.29-3.52zM14.2 6.13c.6-.73 1.01-1.74.9-2.75-.87.04-1.92.58-2.54 1.31-.56.64-1.05 1.68-.92 2.67.97.08 1.96-.49 2.56-1.23z"/></svg>';
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
let aRaw='';
function aLib(){return window.AppleID&&AppleID.auth?Promise.resolve():new Promise((ok,no)=>{const s=document.createElement('script');s.src='https://appleid.cdn-apple.com/appleauth/static/jsapi/appleid/1/ar_SA/appleid.auth.js';s.async=1;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
/* نجهزها قبل الضغط: سفاري يمنع النافذة لو انفتحت بعد انتظار */
async function aPrep(){await aLib();aRaw=hex(crypto.getRandomValues(new Uint8Array(16)));
  const n=hex(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(aRaw)));
  AppleID.auth.init({clientId:AP.id,scope:'email',redirectURI:AP.ret,usePopup:true,nonce:n})}
async function aSign(msg){
  let r;try{r=await AppleID.auth.signIn()}catch(e){if(/popup_closed|user_cancel/i.test((e&&e.error)||''))return 'cancel';throw e}
  const raw=aRaw;aPrep().catch(()=>{});
  return idp(r.authorization.id_token,'apple',msg,raw)}

/* ---------- الإيميل برابط دخول ---------- */
async function sendLink(email){
  let code='';try{code=(await makeCode()).code}catch(e){}           // عشان لو فتح الرابط في متصفح ثاني (مثلاً من X لسفاري) ترجع بطاقته
  const u=new URL(location.origin+'/');u.searchParams.set('reg','1');if(code)u.searchParams.set('rc',code);
  await post('sendOobCode',{requestType:'EMAIL_SIGNIN',email,continueUrl:u.href,canHandleCodeInApp:true});
  PID.set('reg_p',{e:email,t:Date.now()});gc('reg-mail-send')}
async function landing(){
  const q=new URLSearchParams(location.search);if(q.get('mode')!=='signIn'||!q.get('oobCode'))return;
  const oob=q.get('oobCode'),rc=q.get('rc');history.replaceState(null,'',location.pathname);
  addCss();css();const bg=document.createElement('div');bg.className='fz-bg';bg.innerHTML='<div class="fz-sh" role="dialog" aria-modal="true"><h2>التسجيل</h2><p class="fz-why">لحظة، نكمل تسجيلك...</p></div>';document.body.appendChild(bg);
  const sh=bg.querySelector('.fz-sh'),fin=(t,ok)=>{sh.innerHTML=`<h2>${ok?'سجّلت ✅':'ما كمل التسجيل'}</h2><p class="fz-why">${t}</p><button class="fz-ok" type="button">تم</button>`;sh.querySelector('.fz-ok').onclick=()=>ok?location.reload():bg.remove()};
  try{
    let p=PID.get('reg_p');
    if(!p&&rc){try{await useCode(rc)}catch(e){}}                    // متصفح ثاني: نرجّع بطاقته أول
    let email=p&&p.e;
    if(!email){email=(prompt('اكتب إيميلك اللي وصلك عليه الرابط:')||'').trim();if(!email)return fin('لازم تكتب نفس الإيميل عشان نكمل.')}
    const a=await tok();let j=null;
    try{j=await post('signInWithEmailLink',{email,oobCode:oob,idToken:a.t,returnSecureToken:true})}catch(e){
      if(/INVALID_OOB_CODE|EXPIRED_OOB_CODE/.test(e.message))return fin('الرابط انتهى أو انستخدم قبل. افتح بطاقة المشجع وأرسل رابط جديد.');
      if(!/EMAIL_EXISTS|CREDENTIAL_ALREADY_IN_USE/.test(e.message))throw e}
    try{localStorage.removeItem('el3azy_reg_p')}catch(e){}
    if(j&&j.localId===a.u){await done(j,'email',email);return fin(p?'بطاقتك صارت مربوطة بإيميلك، ونقاطك محفوظة فيها.':'بطاقتك صارت مربوطة بإيميلك، ونقاطك محفوظة فيها.<br>لو كنت فاتح المنصة من أيقونة على شاشتك، ارجع لها وبتلقى بطاقتك نفسها مسجّلة.',true)}
    // الرابط يظل صالح للدخول لو انرفض الربط
    const k=await post('signInWithEmailLink',{email,oobCode:oob,returnSecureToken:true});
    bg.style.display='none';const v=await pickCard(a,k);bg.style.display='';
    if(v==='cancel')return fin('خليناك على البطاقة اللي في هالتلفون.');
    if(v==='keep'){await dropOther(k);await sendLink(email);return fin('البطاقة الثانية انحذفت. أرسلنا لك رابط جديد على إيميلك، افتحه عشان نربط إيميلك ببطاقة هالتلفون.')}
    const f=await switchTo(k,'email',email);fin(`رجعت لبطاقتك${f&&f.c&&f.c!=='none'?' · جمهور '+(CL[f.c]||''):''}.`,true)
  }catch(e){fin(navigator.onLine?'صار خطأ، جرّب ترسل رابط جديد من بطاقة المشجع.':'ما في إنترنت، افتح الرابط مرة ثانية لما يرجع النت.')}
}

/* ---------- الصف اللي في بطاقة المشجع ---------- */
/* لين يعتمد إبراهيم الشكل: الصف يطلع بس للتجربة (?regtest مرة وحدة تحفظ في التلفون) */
const TEST=(()=>{try{if(/[?&]regtest\b/.test(location.search))localStorage.setItem('el3azy_regtest','1');return localStorage.getItem('el3azy_regtest')==='1'}catch(e){return false}})();
/* نجهز زر Google قبل ما يفتح بطاقة المشجع، عشان ما يتأخر في الظهور (ملاحظة إبراهيم 31 ديسمبر) */
if(TEST&&!reg()){const pre=()=>{gClient().catch(()=>{});gLib().catch(()=>{})};(window.requestIdleCallback||setTimeout)(pre,1200)}
function row(el){if(!el)return;if(!TEST&&!reg()){el.hidden=true;return}css();const r=reg();el.hidden=false;
  if(r){el.innerHTML=`<div class="rg-r"><div class="rg-ok">✅ مسجّل ${r.p==='google'?'بحساب Google':r.p==='apple'?'بحساب Apple':'بالإيميل'}${/privaterelay\.appleid\.com$/i.test(r.e||'')?'':`<small>${esc(mask(r.e))}</small>`}</div><div class="rg-n">بطاقتك مربوطة بحسابك، وتقدر ترجعها من أي تلفون بالدخول بنفس الحساب.</div><div class="rg-x"><button class="rg-out" type="button">تسجيل الخروج</button><button class="rg-del" type="button">حذف الحساب</button></div></div>`;
    el.querySelector('.rg-out').onclick=signOut;el.querySelector('.rg-del').onclick=delAcct;return}
  el.innerHTML=`<div class="rg-r"><h4>سجّل وادخل منافسة دوري الجماهير</h4><p>التحديات كلها تقدر تلعبها بدون تسجيل.<br>التسجيل عشان تنحسب في ترتيب الجماهير ونخبة ناديك، ونقاطك الحالية ما تضيع.</p>
    ${INAPP?'':`<button class="rg-b a rg-a" type="button">${AI}<span>المتابعة باستخدام Apple</span></button><div class="rg-g"></div>`}<button class="rg-b e rg-m" type="button">${EI}<span>سجّل بالإيميل</span></button>
    <div class="rg-n">${INAPP?'التسجيل بحساب Apple أو Google ما يشتغل داخل هالتطبيق. سجّل بالإيميل، أو افتح المنصة في المتصفح.':'مجاني · ما نطلب كلمة سر · إيميلك ما يطلع لأحد'}</div><p class="fz-err rg-e" style="margin:6px 0 0"></p></div>`;
  const err=el.querySelector('.rg-e'),msg=t=>{err.style.color='rgba(255,245,229,.7)';err.textContent=t},bad=t=>{err.style.color='';err.textContent=t};
  el.querySelector('.rg-m').onclick=()=>mailForm(el);
  const ab=el.querySelector('.rg-a');
  if(ab){aPrep().catch(()=>{ab.disabled=true;ab.style.opacity=.5});
    ab.onclick=async()=>{if(!window.AppleID||!aRaw)return;try{const s=await aSign(msg);if(s!=='cancel')location.reload();else msg('')}catch(e){bad(e.message==='net'?'تأكد من الإنترنت وجرب مرة ثانية':'ما قدرنا نكمل التسجيل، جرّب مرة ثانية')}}}
  const gb=el.querySelector('.rg-g');
  if(gb)(async()=>{try{gLib().catch(()=>{});const id=await gClient();if(!id){gb.innerHTML=`<button class="rg-b" type="button" disabled style="opacity:.5">${GI}<span>Google · قريباً</span></button>`;return}
    await gLib();google.accounts.id.initialize({client_id:id,ux_mode:'popup',auto_select:false,callback:async r=>{try{const s=await gCred(r.credential,msg);if(s!=='cancel')location.reload();else msg('')}catch(e){bad(e.message==='net'?'تأكد من الإنترنت وجرب مرة ثانية':'ما قدرنا نكمل التسجيل، جرّب مرة ثانية')}}});
    gb.innerHTML='';google.accounts.id.renderButton(gb,{type:'standard',theme:'filled_black',size:'large',shape:'pill',text:'continue_with',locale:'ar',width:Math.min(320,gb.clientWidth||300)})}
    catch(e){gb.innerHTML=`<button class="rg-b" type="button" disabled style="opacity:.5">${GI}<span>Google ما اشتغل هني</span></button>`}})();
}
function mailForm(el){const p=PID.get('reg_p');
  el.innerHTML=`<div class="rg-r"><h4>سجّل بالإيميل</h4><p>نرسل لك رابط، تضغطه وتكون سجّلت. بدون كلمة سر.</p>
    <input class="fz-name rg-in" type="email" inputmode="email" autocomplete="email" placeholder="name@example.com" value="${esc(p&&p.e||'')}">
    <button class="fz-ok rg-s" type="button">أرسل الرابط</button><p class="fz-err rg-e" style="margin:6px 0 0"></p>
    <button class="fz-link rg-c" type="button">رجوع</button></div>`;
  const i=el.querySelector('.rg-in'),s=el.querySelector('.rg-s'),e=el.querySelector('.rg-e');
  el.querySelector('.rg-c').onclick=()=>row(el);
  s.onclick=async()=>{const v=i.value.trim();if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)){e.textContent='اكتب إيميل صحيح';return}
    s.disabled=true;s.textContent='لحظة...';
    try{await sendLink(v);el.innerHTML=`<div class="rg-r"><h4>📩 شيك إيميلك</h4><p>أرسلنا رابط التسجيل على<br><b dir="ltr" style="color:#F6E3AE">${esc(v)}</b><br>افتحه من هالتلفون خلال 10 دقايق. لو ما لقيته، شيك الرسائل غير المرغوب فيها.</p><button class="fz-link rg-c" type="button">غيّر الإيميل</button></div>`;el.querySelector('.rg-c').onclick=()=>mailForm(el)}
    catch(x){s.disabled=false;s.textContent='أرسل الرابط';e.textContent=/OPERATION_NOT_ALLOWED|UNAUTHORIZED_DOMAIN/.test(x.message)?'التسجيل بالإيميل يفتح قريباً':/TOO_MANY/.test(x.message)?'جرّبت وايد، انتظر شوي وجرب':'ما قدرنا نرسل الرابط، تأكد من الإنترنت'}}}


/* ---------- الخروج وحذف الحساب ---------- */
function wipe(){try{const ks=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^el3azy_/.test(k)&&k!=='el3azy_regtest')ks.push(k)}ks.forEach(k=>localStorage.removeItem(k))}catch(e){}}
function signOut(){if(!confirm('تبا تسجّل خروج من هالتلفون؟\nبطاقتك ونقاطك محفوظة، وترجع لك يوم تدخل بنفس الحساب.'))return;gc('reg-out');wipe();location.reload()}
async function delAcct(){
  if(!confirm('حذف الحساب نهائي: بطاقتك ونقاطك واسمك ونتائجك كلها بتنمسح، وما نقدر نرجعها.\nمتأكد؟'))return;
  if(!confirm('آخر تأكيد: نحذف حسابك؟'))return;
  try{const a=await tok();const r=await fetch(`${FB.db}/dl/${a.u}.json?auth=${a.t}`,{method:'PUT',body:JSON.stringify({'.sv':'timestamp'})});if(!r.ok)throw new Error('net');
    gc('reg-del');wipe();alert('انحذف حسابك من هالتلفون، وباقي بياناتك تنمسح من عندنا خلال ساعة.');location.reload()}
  catch(e){alert(navigator.onLine?'ما قدرنا نحذف الحساب الحين، جرّب بعد شوي.':'ما في إنترنت، جرّب لما يرجع النت.')}}

/* رجع من رابط الإيميل في متصفح ثاني (مثلاً من الأيقونة اللي على الشاشة لسفاري): البطاقة نفسها انربطت في السيرفر،
   فهنا نتأكد من حسابه ونطلّعه مسجّل بدون ما يسوي شي (بس لو عنده طلب تسجيل بالإيميل لين يومين) */
let chkT=0;
async function sync(){if(reg())return;const p=PID.get('reg_p');if(!p||Date.now()-p.t>2*864e5)return;if(Date.now()-chkT<15e3)return;chkT=Date.now();
  try{const a=await tok();const j=await post('lookup',{idToken:a.t});const u=(j.users||[])[0];if(!u)return;
    const pr=(u.providerUserInfo||[]).map(x=>x.providerId);if(!u.emailVerified&&!pr.length)return;
    const pv=pr.includes('apple.com')?'apple':pr.includes('google.com')?'google':(u.email&&(pr.includes('password')||u.emailLinkSignin||u.emailVerified))?'email':'';if(!pv)return;
    PID.set('reg',{e:u.email||'',p:pv});try{localStorage.removeItem('el3azy_reg_p')}catch(e){}
    document.querySelectorAll('.pf-reg').forEach(el=>row(el));gc('reg-sync')}catch(e){}}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')sync()});

window.EL3REG={row,reg,landing,visible:()=>TEST||!!reg()};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>{landing();sync()});else{landing();sync()}
})();

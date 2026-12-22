/* قفل الزوم في كل المنصة (قرار إبراهيم 20 ديسمبر): الآيفون يتجاهل user-scalable=no، فنوقف التكبير بالإصبعين، وtouch-action يوقف تكبير الضغطتين بدون ما يأخر الضغط. لوحة الإحصائيات والاستوديو يظلون يقبلون زوم */
(function(){if(/\/admin\//.test(location.pathname))return;var p=function(e){e.preventDefault()};document.addEventListener('gesturestart',p,{passive:false});document.addEventListener('gesturechange',p,{passive:false});document.documentElement.style.touchAction='manipulation'})();
/* عداد الإحصائيات الخاص بمنصة العازي (Firebase v/<يوم>): زيارات، زوار، الزوار العائدون، زيارات كل قسم، وأحداث الأغاني.
   ما يرسل أي بيانات شخصية: زيادة +1 بس على أرقام مجمعة. اليوم بتوقيت الإمارات (اليوم 1 = 17 نوفمبر 2026).
   ما يعد في الاختبارات الآلية (navigator.webdriver) إلا مع ?stattest. */
/* iOS 26 في تطبيق الشاشة الرئيسية يحط ضباب خفيف تحت شريط الساعة (حوالي 38px تحت المنطقة الآمنة)،
   وكان يغطي أزرار فوق في كل الأقسام. ننزل المحتوى تحت الضباب (كل الأزرار تبدا من 38px تحت المنطقة الآمنة)،
   والشريط الثابت في الصفحات يوقف تحته. يشتغل بس في iOS ولما المنصة مفتوحة من الشاشة الرئيسية. */
(()=>{try{
  const sg=location.pathname.split('/').filter(Boolean)[0]||'',g=!sg?16:/^(grid|khamsa|tashkila)$/.test(sg)?22:38;   // صفحات فيها مسافة فوق أصلاً تنزل أقل
  const st=document.createElement('style');st.id='el3-fog';
  st.textContent=`@supports (-webkit-touch-callout:none){@media (display-mode:standalone){body{border-top:${g}px solid transparent!important}.seg{top:calc(${g}px + env(safe-area-inset-top))!important}}}`;
  document.head.appendChild(st)}catch(e){}})();
(()=>{
  const DB='https://el3azy-3b64e-default-rtdb.europe-west1.firebasedatabase.app',S=1794859200000,DAY=864e5;
  const day=Math.floor((Date.now()-S)/DAY)+1;
  const test=/[?&]stattest\b/.test(location.search);
  const on=day>=1&&day<=999&&(test||!navigator.webdriver);
  const inc=p=>{if(!on)return;try{fetch(`${DB}/v/${day}/${p}.json`,{method:'PUT',body:'{".sv":{"increment":1}}',keepalive:true}).catch(()=>{})}catch(e){}};
  window.el3stat=(id,ev)=>{if(/^[a-z0-9-]{1,20}$/.test(id)&&/^(play|dl|share)$/.test(ev))inc(`s/${id}/${ev}`)};
  if(!on)return;
  const seg=(location.pathname.split('/').filter(Boolean)[0]||'home').toLowerCase();
  const sec=['mano','predict','fans','rate','songs','tashkila','grid','khamsa','match'].includes(seg)?seg:(seg==='home'||seg==='index.html'?'home':null);
  if(!sec)return;
  let ls=null;try{ls=window.localStorage}catch(e){}
  const get=k=>{try{return ls?ls.getItem(k):null}catch(e){return null}},put=(k,v)=>{try{ls&&ls.setItem(k,v)}catch(e){}};
  inc('t');inc('p/'+sec);
  if(get('el3_vd')!==String(day)){            // أول زيارة لهالتلفون اليوم
    const f0=get('el3_first');let first=f0===null?NaN:+f0;
    // اللي زار المنصة قبل العداد (عنده بطاقة مشجع أو بيانات لعب) ينحسب زار في يوم قبل
    if(isNaN(first)&&ls){for(let i=0;i<ls.length;i++){if(/^el3azy/.test(ls.key(i)||'')){first=day-1;break}}}
    if(isNaN(first))first=day;
    put('el3_first',String(first));put('el3_vd',String(day));
    inc('u');if(first<day)inc('r');
  }
})();

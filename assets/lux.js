/* منصة العازي · اللغة الجديدة (قرار إبراهيم 28 ديسمبر): شريط عائم بنفس التطبيق + تركيز التحديات */
(function(){
const LP=[["M300.0 20.0 L421.5 47.7 L346.1 138.5Z", "#D8232A"], ["M421.5 47.7 L411.7 174.5 L346.1 138.5Z", "#910C15"], ["M421.5 47.7 L518.9 125.4 L411.7 174.5Z", "#952C49"], ["M518.9 125.4 L455.1 235.4 L411.7 174.5Z", "#5E0224"], ["M518.9 125.4 L573.0 237.7 L455.1 235.4Z", "#6EC1F0"], ["M573.0 237.7 L467.8 309.0 L455.1 235.4Z", "#4691BA"], ["M573.0 237.7 L573.0 362.3 L467.8 309.0Z", "#FFFFFF"], ["M573.0 362.3 L447.2 380.9 L467.8 309.0Z", "#CECECE"], ["M573.0 362.3 L518.9 474.6 L447.2 380.9Z", "#D7A93B"], ["M518.9 474.6 L397.5 436.8 L447.2 380.9Z", "#A47C05"], ["M518.9 474.6 L421.5 552.3 L397.5 436.8Z", "#FFD21F"], ["M421.5 552.3 L328.5 465.6 L397.5 436.8Z", "#C6A31E"], ["M421.5 552.3 L300.0 580.0 L328.5 465.6Z", "#1E5FC2"], ["M300.0 580.0 L253.9 461.5 L328.5 465.6Z", "#013681"], ["M300.0 580.0 L178.5 552.3 L253.9 461.5Z", "#683C9F"], ["M178.5 552.3 L188.3 425.5 L253.9 461.5Z", "#3F106B"], ["M178.5 552.3 L81.1 474.6 L188.3 425.5Z", "#F28C1E"], ["M81.1 474.6 L144.9 364.6 L188.3 425.5Z", "#B3650C"], ["M81.1 474.6 L27.0 362.3 L144.9 364.6Z", "#C2571A"], ["M27.0 362.3 L132.2 291.0 L144.9 364.6Z", "#853400"], ["M27.0 362.3 L27.0 237.7 L132.2 291.0Z", "#1FA055"], ["M27.0 237.7 L152.8 219.1 L132.2 291.0Z", "#006E35"], ["M27.0 237.7 L81.1 125.4 L152.8 219.1Z", "#12A89D"], ["M81.1 125.4 L202.5 163.2 L152.8 219.1Z", "#0D766E"], ["M81.1 125.4 L178.5 47.7 L202.5 163.2Z", "#C4CAD0"], ["M178.5 47.7 L271.5 134.4 L202.5 163.2Z", "#969BA0"], ["M178.5 47.7 L300.0 20.0 L271.5 134.4Z", "#525961"], ["M300.0 20.0 L346.1 138.5 L271.5 134.4Z", "#2C3138"]];
const $=s=>document.querySelector(s);
const IC={match:'<path d="M3 20h18M5 20V9l7-4 7 4v11"/><path d="M9 20v-5h6v5M8 9.5h.01M12 9.5h.01M16 9.5h.01"/>',
 fans:'<path d="M8 21h8M12 16.5V21M7 3.5h10V9a5 5 0 0 1-10 0z"/><path d="M17 5h2.5a.5.5 0 0 1 .5.5V7a3 3 0 0 1-3 3M7 5H4.5a.5.5 0 0 0-.5.5V7a3 3 0 0 0 3 3"/>',
 tools:'<rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/>',
 card:'<rect x="3" y="5" width="18" height="14" rx="3"/><circle cx="9" cy="11" r="2.2"/><path d="M14 10h4M14 14h3M6 16c.6-1.3 1.7-2 3-2s2.4.7 3 2"/>'};
const p=location.pathname.replace(/index\.html$/,'');
const cur=/^\/match\//.test(p)?'match':/^\/fans\//.test(p)?'fans':/^\/(tools|table|calendar|songs)\//.test(p)||/^\/tashkila\/$/.test(p)&&!/[?&]tp/.test(location.search)?'tools':p==='/'?'home':'';
function tab(k,href,n){return `<a class="lx-tab ${cur===k?'on':''}" href="${href}" data-k="${k}"><svg viewBox="0 0 24 24">${IC[k]}</svg><span>${n}</span></a>`}
function build(){if(document.body.dataset.nodock!=null||$('.lx-dock'))return;
 const d=document.createElement('nav');d.className='lx-dock';d.setAttribute('aria-label','التنقل');
 d.innerHTML=tab('match','/match/','يوم المباراة')+tab('fans','/fans/','دوري الجماهير')+
  `<a class="lx-medal ${cur==='home'?'on':''}" href="/" aria-label="الرئيسية"><span class="lx-ring"><svg viewBox="0 0 600 600">${LP.map(([d,f])=>`<path d="${d}" data-f="${f}"/>`).join('')}</svg></span><i class="lx-left"></i><b>الرئيسية</b></a>`+
  tab('tools','/tools/','أدوات المنصة')+`<a class="lx-tab" href="#" data-k="card"><svg viewBox="0 0 24 24">${IC.card}</svg><span>بطاقة المشجع</span></a>`;
 document.body.appendChild(d);document.body.classList.add('lx');
 d.querySelector('[data-k="card"]').onclick=e=>{e.preventDefault();if(window.EL3FAN&&EL3FAN.open)EL3FAN.open();else location.href='/?card'};
 d.querySelector('.lx-medal').onclick=e=>{if(cur==='home'){e.preventDefault();if(window.EL3LUX.onMedal)EL3LUX.onMedal();else scrollTo({top:0,behavior:'smooth'})}};
 ring();back()}
/* زر الرجوع (طلب إبراهيم 29 ديسمبر): في كل صفحة غير أقسام الشريط الأربعة.
   يرجعك للصفحة اللي جيت منها، ولو انفتحت من رابط مباشر: الأدوات ← أدوات المنصة، وغيرها ← الرئيسية */
function back(){if(/^\/(match|fans|tools)?\/?$/.test(p)||$('.lx-bkr'))return;
 const up=cur==='tools'?'/tools/':'/';
 const r=document.createElement('div');r.className='lx-bkr';
 r.innerHTML=`<a class="lx-bk" href="${up}" aria-label="رجوع"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></a>`;
 document.body.insertBefore(r,document.body.firstChild);document.body.classList.add('lx-sub');
 r.querySelector('a').onclick=e=>{let same=false;try{same=!!document.referrer&&new URL(document.referrer).origin===location.origin}catch(_){}
  if(same&&history.length>1){e.preventDefault();history.back()}}}
/* الحلقة: كم تحدي خلصت اليوم من تحديات اليوم (تكتبها الرئيسية) */
function ring(){const r=$('.lx-ring svg');if(!r)return;let t=null;try{t=JSON.parse(localStorage.getItem('el3azy_today')||'null')}catch(e){}
 const day=Math.floor((Date.now()+4*3600e3-Date.UTC(2026,10,17))/864e5)+1,ok=t&&t.day===day&&t.total;
 const n=ok?Math.round(14*t.done/t.total)*2:0,left=ok?t.total-t.done:null;
 [...r.children].forEach((x,i)=>{const on=i<n;x.classList.toggle('on',on);x.style.fill=on?x.dataset.f:''});
 const L=$('.lx-left');if(L){L.textContent=left||'';L.style.display=left?'grid':'none'}
 $('.lx-medal').classList.toggle('full',!!ok&&t.done>=t.total)}
/* التركيز: العنصر اللي في نص الشاشة يبرز، والضغط على السطر يبرزه بس (الفتح من الزر) */
function focusList(box,sel,keyOf,onChange){let key=null,user=false,T=null;
 function apply(k,anim){key=k;box.querySelectorAll(sel).forEach(el=>el.classList.toggle('lx-on',keyOf(el)===k));onChange&&onChange(k)}
 box.addEventListener('click',e=>{const it=e.target.closest(sel);if(!it||e.target.closest('a.lx-go,button.lx-go'))return;if(keyOf(it)===key)return;e.preventDefault();e.stopPropagation();user=true;apply(keyOf(it))},true);
 addEventListener('scroll',()=>{clearTimeout(T);T=setTimeout(()=>{const L=[...box.querySelectorAll(sel)];if(!L.length)return;
  if(scrollY<40){user=false;return refresh()}
  const line=innerHeight*.42;let b=null,bd=1e9;L.forEach(el=>{const q=el.getBoundingClientRect(),d=Math.abs((q.top+q.bottom)/2-line);if(d<bd){bd=d;b=el}});
  if(b&&keyOf(b)!==key){user=true;apply(keyOf(b))}},120)},{passive:true});
 function refresh(def){const L=[...box.querySelectorAll(sel)];if(!L.length)return;const has=L.some(el=>keyOf(el)===key);
  if(!user||!has){const d=def!=null?def:(box._def||keyOf(L[0]));apply(d)}else apply(key)}
 return {refresh(def){box._def=def;refresh(def)},set(k){user=true;apply(k)},get key(){return key}}}
window.EL3LUX={ring,focusList,onMedal:null};
if(!window.EL3I&&!document.querySelector('script[data-el3i]')){const s=document.createElement('script');s.src='/assets/icons.js?v=1';s.dataset.el3i='1';document.head.appendChild(s)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',build);else build();
addEventListener('storage',e=>{if(e.key==='el3azy_today')ring()});addEventListener('pageshow',ring);
})();

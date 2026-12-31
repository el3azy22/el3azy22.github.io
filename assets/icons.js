/* منصة العازي · أيقونات موحدة (طلب إبراهيم 30 ديسمبر: «الأيقونات في المنصة كاملة احترافية ومبتكرة»)
   نفس أسلوب أيقونات التحديات في الرئيسية: خط ذهبي متدرج + تعبئة خفيفة (s) + نقاط مصمتة (f)، والميداليات بالذهبي والفضي والبرونزي.
   - EL3I.svg(name) يرجع الأيقونة.
   - الإيموجي في نصوص الصفحات (حتى اللي تنضاف بعدين) تتبدل بروحها بأيقونات، إلا داخل الحقول والسكربت و[data-raw].
     نصوص المشاركة في X ما تتأثر لأنها مب في الصفحة. */
(()=>{
if(window.EL3I)return;
const G=(id,a,b,c)=>`<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="32" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="${a}"/><stop offset=".55" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>`;
const DEFS=`<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${G('el3g','#F6E3AE','#D7B465','#B08A3E')}${G('el3s','#FFFFFF','#C9D3DC','#8E9BA6')}${G('el3b','#F3C9A0','#C98A52','#8A5428')}${G('el3r','#FFB3A8','#E8705F','#B4402F')}${G('el3e','#C9F5DD','#5FD39A','#2E9E66')}</defs></svg>`;
const medal=(n,g)=>`<g style="--c:url(#${g})"><path class="s" d="M10 3h4.5l2 6.5h-6Zm12 0h-4.5l-2 6.5h6Z" style="stroke:var(--c);fill:var(--c)"/><circle class="s" cx="16" cy="19.5" r="9" style="stroke:var(--c);fill:var(--c)"/><circle cx="16" cy="19.5" r="6.2" style="stroke:var(--c)"/><text x="16" y="23.4" text-anchor="middle" style="fill:var(--c);stroke:none;font:800 10.5px 'Readex Pro',system-ui,sans-serif">${n}</text></g>`;
const I={
 star:'<polygon class="s" points="16,4.5 19.3,12.2 27.5,12.9 21.2,18.4 23.2,26.5 16,22.2 8.8,26.5 10.8,18.4 4.5,12.9 12.7,12.2"/>',
 check:'<circle class="s" cx="16" cy="16" r="12"/><path d="M10.5 16.3l3.8 3.8 7.4-8"/>',
 tick:'<path d="M7 16.5l5.5 5.5L25 9.5"/>',
 x:'<circle class="s" cx="16" cy="16" r="12"/><path d="M11.5 11.5l9 9M20.5 11.5l-9 9"/>',
 ball:'<circle class="s" cx="16" cy="16" r="12"/><path class="f" d="M16 10.5l4.8 3.5-1.8 5.6h-6l-1.8-5.6Z"/><path d="M16 10.5V4.5M20.8 14l5.6-1.8M19 19.6l3.5 4.8M13 19.6l-3.5 4.8M11.2 14l-5.6-1.8"/>',
 trophy:'<path class="s" d="M10 5h12v6.5a6 6 0 0 1-12 0Z"/><path d="M10 7H6.5v1.8A4.2 4.2 0 0 0 10.7 13M22 7h3.5v1.8A4.2 4.2 0 0 1 21.3 13M16 17.5V22M13 22h6l1 5h-8Z"/>',
 detective:'<path class="s" d="M6 13.5c0-4.4 4.5-8 10-8s10 3.6 10 8Z"/><path d="M3.5 13.5h25M11 5.8l1 3.2M21 5.8l-1 3.2"/><circle cx="11.5" cy="20.5" r="3.6"/><circle cx="20.5" cy="20.5" r="3.6"/><path d="M15.1 20.5h1.8M23.2 23.2l3.3 3.3"/>',
 brain:'<path class="s" d="M16 6.5c-1.6-2-5.2-1.8-6.2.8-2.6.1-4 2.6-3.1 4.8-2 1.2-2.2 4.2-.3 5.6-.7 2.4 1.2 4.7 3.6 4.4.6 2.4 3.6 3.4 6 1.7 2.4 1.7 5.4.7 6-1.7 2.4.3 4.3-2 3.6-4.4 1.9-1.4 1.7-4.4-.3-5.6.9-2.2-.5-4.7-3.1-4.8-1-2.6-4.6-2.8-6.2-.8Z"/><path d="M16 6.5v17.3M16 12c-2 0-3.5-1.2-4-2.8M16 17.5c2 0 3.6 1.2 4.1 2.8M16 14c1.8 0 3.2-1 3.7-2.6"/>',
 lock:'<rect class="s" x="7" y="14" width="18" height="13" rx="3"/><path d="M11 14v-3.5a5 5 0 0 1 10 0V14"/><circle class="f" cx="16" cy="20.5" r="1.8"/>',
 unlock:'<rect class="s" x="7" y="14" width="18" height="13" rx="3"/><path d="M11 14v-3.5a5 5 0 0 1 9.6-2"/><circle class="f" cx="16" cy="20.5" r="1.8"/>',
 key:'<rect class="s" x="7" y="14" width="18" height="13" rx="3"/><path d="M11 14v-3.5a5 5 0 0 1 10 0V14"/><circle cx="16" cy="19.5" r="1.8"/><path d="M16 21.3v2.4"/>',
 cap:'<path class="s" d="M5 19c0-6 4.9-11 11-11s11 5 11 11Z"/><path d="M3 19h19.5c3 0 5.2 1 6 2.6M16 8v-2"/><circle class="f" cx="16" cy="6" r="1.4"/>',
 music:'<path d="M12.5 23V8.5l13-3V20"/><path class="s" d="M12.5 13.2l13-3V5.5l-13 3Z"/><ellipse class="s" cx="9" cy="23" rx="3.6" ry="3"/><ellipse class="s" cx="22" cy="20" rx="3.6" ry="3"/>',
 down:'<circle class="s" cx="16" cy="16" r="12"/><path d="M16 9.5v13M10.5 17l5.5 5.5 5.5-5.5"/>',
 people:'<circle class="s" cx="12" cy="11" r="4.2"/><path class="s" d="M4 25c.8-4.6 4-7.3 8-7.3s7.2 2.7 8 7.3Z"/><circle cx="22" cy="10.5" r="3.4"/><path d="M21 17.4c3.6-.4 6.4 2 7 6.1"/>',
 crown:'<path class="s" d="M5 11l5.5 5 5.5-9 5.5 9 5.5-5-2.5 13H7.5Z"/><path d="M7.5 24h17"/><circle class="f" cx="5" cy="11" r="1.5"/><circle class="f" cx="16" cy="7" r="1.5"/><circle class="f" cx="27" cy="11" r="1.5"/>',
 target:'<circle class="s" cx="15" cy="17" r="11"/><circle cx="15" cy="17" r="6.3"/><circle class="f" cx="15" cy="17" r="2"/><path d="M15 17 26.5 5.5M23 5l3.5.5.5 3.5"/>',
 search:'<circle class="s" cx="14" cy="14" r="8.5"/><path d="M20.3 20.3l6.2 6.2M10.5 12a4 4 0 0 1 3.5-2.4"/>',
 flame:'<path class="s" d="M16 28c-5.2 0-9-3.6-9-8.6 0-4.4 3-7 4.6-10.6.6 2.2 1.8 3.4 3.2 4 .2-4.4 2.6-7.6 5.6-9.3-.6 4 1.2 6.6 3 9 1 1.4 1.6 3.4 1.6 5.6 0 5.4-3.8 9.9-9 9.9Z"/><path d="M16 28c-2.4 0-4-1.7-4-4 0-2.4 2.2-3.6 3-6 1.4 1.4 5 3.2 5 6.2 0 2.2-1.6 3.8-4 3.8Z"/>',
 phone:'<rect class="s" x="9" y="3.5" width="14" height="25" rx="3.5"/><path d="M14 24.5h4M5 12l3 3-3 3M27 12l-3 3 3 3"/>',
 stadium:'<ellipse class="s" cx="16" cy="18" rx="12.5" ry="7.5"/><ellipse cx="16" cy="18" rx="7" ry="3.6"/><path d="M3.5 18v3.5c0 4 5.6 7 12.5 7s12.5-3 12.5-7V18M16 14.4v7.2"/>',
 pin:'<path class="s" d="M16 28.5s9-8.4 9-15.5a9 9 0 0 0-18 0c0 7.1 9 15.5 9 15.5Z"/><circle cx="16" cy="13" r="3.4"/>',
 refresh:'<path d="M25.5 11A10.5 10.5 0 0 0 6.3 12.2M6.5 21a10.5 10.5 0 0 0 19.2-1.2"/><path d="M25.8 5v6h-6M6.2 27v-6h6"/>',
 bolt:'<path class="s" d="M18 3.5 7.5 18H15l-1.5 10.5L24.5 14H17Z"/>',
 eye:'<path class="s" d="M3 16s4.8-8.5 13-8.5S29 16 29 16s-4.8 8.5-13 8.5S3 16 3 16Z"/><circle cx="16" cy="16" r="4.2"/><circle class="f" cx="16" cy="16" r="1.6"/>',
 puzzle:'<path class="s" d="M6 9h5.2a2.8 2.8 0 1 1 5.6 0H22v5.2a2.8 2.8 0 1 1 0 5.6V25h-5.2a2.8 2.8 0 1 0-5.6 0H6v-5.2a2.8 2.8 0 1 0 0-5.6Z"/>',
 bus:'<rect class="s" x="5" y="5" width="22" height="19" rx="4"/><path d="M5 15h22M9 9h14M10 24v3M22 24v3"/><circle class="f" cx="10" cy="20" r="1.6"/><circle class="f" cx="22" cy="20" r="1.6"/>',
 party:'<path class="s" d="M4.5 27.5 10 10l12 12Z"/><path d="M13.5 6.5c1.5-1.5 1.5-3 0-4M21 9.5c2-1 4-.5 5 1M24.5 17c1.5-.4 2.8.2 3.5 1.5"/><circle class="f" cx="18" cy="5" r="1.3"/><circle class="f" cx="27" cy="5.5" r="1.3"/><circle class="f" cx="27.5" cy="12.5" r="1.3"/>',
 chart:'<rect class="s" x="5" y="15" width="5.5" height="12" rx="1.5"/><rect class="s" x="13.3" y="9" width="5.5" height="18" rx="1.5"/><rect class="s" x="21.5" y="4.5" width="5.5" height="22.5" rx="1.5"/>',
 hash:'<rect class="s" x="4.5" y="4.5" width="23" height="23" rx="5"/><path d="M13 9.5l-2 13M21 9.5l-2 13M9.5 13.5h14M8.5 18.5h14"/>',
 pen:'<path class="s" d="M21.5 5.5l5 5L12 25l-6.5 1.5L7 20Z"/><path d="M18.5 8.5l5 5"/>',
 mega:'<path class="s" d="M5 13.5v5h4l11 6.5v-18L9 13.5Z"/><path d="M9 18.5l1.6 6.5h3.4L12.5 19M24 12.5a4.5 4.5 0 0 1 0 7"/>',
 ticket:'<path class="s" d="M4 10V7.5A1.5 1.5 0 0 1 5.5 6h21A1.5 1.5 0 0 1 28 7.5V10a4 4 0 0 0 0 8v2.5a1.5 1.5 0 0 1-1.5 1.5h-21A1.5 1.5 0 0 1 4 20.5V18a4 4 0 0 0 0-8Z" transform="translate(0 2)"/><path d="M19.5 8v2.5M19.5 14.5v3M19.5 21.5V24"/>',
 ring:'<circle class="s" cx="16" cy="16" r="12"/><circle cx="16" cy="16" r="7.5" stroke-dasharray="3.2 2.4"/><circle class="f" cx="16" cy="16" r="2.4"/>',
 card5:'<rect class="s" x="7" y="4" width="18" height="24" rx="3"/><circle cx="16" cy="12.6" r="3.4"/><path d="M10.4 23.5c.6-3.6 2.9-5.6 5.6-5.6s5 2 5.6 5.6"/>',
 sparkle:'<path class="s" d="M16 3.5c.9 6.4 2.4 7.9 8.8 8.8-6.4.9-7.9 2.4-8.8 8.8-.9-6.4-2.4-7.9-8.8-8.8 6.4-.9 7.9-2.4 8.8-8.8Z"/><path d="M25 20.5c.4 2.6 1 3.2 3.5 3.5-2.5.4-3.1 1-3.5 3.5-.4-2.5-1-3.1-3.5-3.5 2.5-.3 3.1-.9 3.5-3.5Z"/>',
 gift:'<rect class="s" x="5" y="12" width="22" height="15" rx="2.5"/><path d="M3.5 12h25v-4h-25ZM16 8v19M16 8c-1.4-4-6.5-5-6.5-1.8C9.5 8 13 8 16 8Zm0 0c1.4-4 6.5-5 6.5-1.8C22.5 8 19 8 16 8Z"/>',
 chat:'<path class="s" d="M5 7.5A2.5 2.5 0 0 1 7.5 5h17A2.5 2.5 0 0 1 27 7.5v11a2.5 2.5 0 0 1-2.5 2.5H13l-6 5v-5H7.5A2.5 2.5 0 0 1 5 18.5Z"/><circle class="f" cx="11" cy="13" r="1.4"/><circle class="f" cx="16" cy="13" r="1.4"/><circle class="f" cx="21" cy="13" r="1.4"/>',
 camera:'<path class="s" d="M4 10.5A2.5 2.5 0 0 1 6.5 8h3.5l2-3h8l2 3h3.5a2.5 2.5 0 0 1 2.5 2.5V24a2.5 2.5 0 0 1-2.5 2.5h-19A2.5 2.5 0 0 1 4 24Z"/><circle cx="16" cy="16.5" r="5"/>',
 image:'<rect class="s" x="4" y="6" width="24" height="20" rx="3"/><path d="M4 22l7-7 5 5 4-4 8 8"/><circle class="f" cx="21" cy="11.5" r="2"/>',
 folder:'<path class="s" d="M4 9.5A2.5 2.5 0 0 1 6.5 7h6l2.5 3h10.5a2.5 2.5 0 0 1 2.5 2.5V23a2.5 2.5 0 0 1-2.5 2.5h-19A2.5 2.5 0 0 1 4 23Z"/>',
 note:'<rect class="s" x="6.5" y="4" width="19" height="24" rx="3"/><path d="M11 11h10M11 16h10M11 21h6"/>',
 flag:'<path d="M7 28V4.5"/><path class="s" d="M7 5.5c4-2 7 .8 10.5.8 2.6 0 5-1 7.5-2v12c-2.5 1-4.9 2-7.5 2-3.5 0-6.5-2.8-10.5-.8Z"/>',
 clip:'<rect class="s" x="6.5" y="6" width="19" height="22" rx="3"/><rect x="11.5" y="3.5" width="9" height="5" rx="1.5"/><path d="M11 15h10M11 20h7"/>',
 hand:'<path class="s" d="M4 17.5l6-5.5h5l3.5 2.8a2 2 0 0 1-2.4 3.2l-2.6-1.8M28 17.5l-6-5.5"/><path d="M8.5 21.5l5 4.5a2 2 0 0 0 2.8 0l7.5-7M11 23.8l1.6-1.6M14 25.5l1.4-1.4"/>',
 thumb:'<path class="s" d="M11 14.5 16 4.5c1.8 0 3 1.4 3 3.2L18.2 12H25a2.5 2.5 0 0 1 2.4 3.1l-2.3 9A2.5 2.5 0 0 1 22.7 26H11Z"/><rect x="4.5" y="14" width="6.5" height="12.5" rx="1.5"/>',
 arena:'<path class="s" d="M3 25V12.5L16 5l13 7.5V25Z"/><path d="M3 25h26M10 25v-6h12v6M8 13h.01M12 11h.01M16 10h.01M20 11h.01M24 13h.01"/>',
 book:'<path class="s" d="M16 8.5c-3-2.4-7.2-2.8-11-1.6v18c3.8-1.2 8-.8 11 1.6 3-2.4 7.2-2.8 11-1.6v-18c-3.8-1.2-8-.8-11 1.6Z"/><path d="M16 8.5v18"/>',
 cal:'<rect class="s" x="4.5" y="6.5" width="23" height="21" rx="3.5"/><path d="M4.5 13h23M10.5 3.5v5M21.5 3.5v5"/><circle class="f" cx="11" cy="18.5" r="1.4"/><circle class="f" cx="16" cy="18.5" r="1.4"/><circle class="f" cx="21" cy="18.5" r="1.4"/><circle class="f" cx="11" cy="23" r="1.4"/>',
 m1:medal(1,'el3g'),m2:medal(2,'el3s'),m3:medal(3,'el3b')
};
const MAP={'⭐':'star','★':'star','✅':'check','✓':'tick','✔':'tick','❌':'x','⚽':'ball','🏆':'trophy','🕵':'detective','🧠':'brain','🔒':'lock','🔓':'unlock','🔐':'key',
 '🧢':'cap','🎵':'music','🎶':'music','♪':'music','👇':'down','👥':'people','👑':'crown','🔮':'target','🎯':'target','🔎':'search','🔍':'search','🔥':'flame','📲':'phone',
 '🏟':'stadium','📍':'pin','🔄':'refresh','🔁':'refresh','💪':'bolt','⚡':'bolt','👀':'eye','🧩':'puzzle','🚌':'bus','🎉':'party','📊':'chart','🔢':'hash','✍':'pen',
 '📣':'mega','🎟':'ticket','🔘':'ring','🖐':'card5','✦':'sparkle','🎁':'gift','💬':'chat','📷':'camera','📸':'camera','🖼':'image','📁':'folder','📝':'note','🏳':'flag',
 '📋':'clip','🤝':'hand','👍':'thumb','🥇':'m1','🥈':'m2','🥉':'m3','📩':'chat','🏅':'m1','📘':'book','📖':'book','📚':'book','🗓':'cal','📅':'cal','📆':'cal'};
const tone={x:'el3r',check:'el3g'};
const svg=(n,c)=>I[n]?`<svg class="el3i${c?' '+c:''}" viewBox="0 0 32 32" aria-hidden="true"${tone[n]==='el3r'?' style="--el3c:url(#el3r)"':''}>${I[n]}</svg>`:'';
const CSS=`.el3i{display:inline-block;width:1.25em;height:1.25em;vertical-align:-.28em;margin:0 .08em;fill:none;stroke:var(--el3c,url(#el3g));stroke-width:2.1;stroke-linecap:round;stroke-linejoin:round;overflow:visible;flex:none}
.el3i .s{fill:var(--el3c,url(#el3g));fill-opacity:.2}.el3i .f{fill:var(--el3c,url(#el3g));stroke:none}.el3i text{stroke:none}`;
function boot(){if(document.getElementById('el3i-defs'))return;const d=document.createElement('div');d.id='el3i-defs';d.innerHTML=DEFS;d.style.cssText='position:absolute;width:0;height:0;overflow:hidden';document.body.prepend(d);
 const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st)}
const keys=Object.keys(MAP).sort((a,b)=>b.length-a.length).map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'));
const RE=new RegExp('('+keys.join('|')+')\\uFE0F?','g');
const SKIP=/^(SCRIPT|STYLE|TEXTAREA|INPUT|SELECT|OPTION|NOSCRIPT|TITLE|svg|text|CODE|PRE)$/i;
function conv(root){if(!root)return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(t){RE.lastIndex=0;if(!RE.test(t.data))return 2;let p=t.parentNode;while(p&&p!==document.body){if(p.nodeType===1&&(SKIP.test(p.nodeName)||p.hasAttribute('data-raw')||p.isContentEditable))return 2;p=p.parentNode}return 1}});
 const ts=[];while(w.nextNode())ts.push(w.currentNode);
 ts.forEach(t=>{const sp=document.createElement('span');sp.innerHTML=t.data.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'})[c]).replace(RE,(m,k)=>svg(MAP[k]));const f=document.createDocumentFragment();while(sp.firstChild)f.appendChild(sp.firstChild);t.parentNode.replaceChild(f,t)})}
function start(){boot();conv(document.body);let q=false;new MutationObserver(ms=>{if(q)return;q=true;requestAnimationFrame(()=>{q=false;conv(document.body)})}).observe(document.body,{childList:true,subtree:true,characterData:true})}
window.EL3I={svg,I,conv};
if(document.body)start();else document.addEventListener('DOMContentLoaded',start);
})();

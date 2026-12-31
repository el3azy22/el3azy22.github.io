/* منصة العازي · دخلة الرئيسية (قرار إبراهيم 29 ديسمبر): نفس فيديو «EL3AZY Logo Motion»
   المثلثات ترسم الحلقة ← الحلقة تصغر وتطلع فوق ← «3» ذهبي ينقلب «ع» ← «العازي» حواليها ← «منصة» ← EL3AZY.COM حرف حرف.
   مرة وحدة في كل زيارة (sessionStorage)، وأي ضغطة تتخطاها. */
(function(){
const box=document.getElementById('intro');if(!box)return;
let seen=false;try{seen=sessionStorage.getItem('el3_intro')==='1'}catch(e){}
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
function end(fast){if(box._done)return;box._done=1;try{sessionStorage.setItem('el3_intro','1')}catch(e){}
  document.documentElement.classList.remove('intro-on');
  box.animate([{opacity:1},{opacity:0}],{duration:fast?220:400,easing:'ease',fill:'forwards'}).onfinish=()=>box.remove()}
if(seen||RM){box.remove();document.documentElement.classList.remove('intro-on');return}
box.addEventListener('click',()=>end(true));
setTimeout(()=>end(false),6000); // احتياط
const NS='http://www.w3.org/2000/svg';
fetch('/assets/brand/logo-v.svg').then(r=>r.text()).then(t=>{
  const tmp=document.createElement('div');tmp.innerHTML=t;const svg=tmp.querySelector('svg');if(!svg)return end(true);
  svg.removeAttribute('width');svg.removeAttribute('height');svg.setAttribute('class','in-svg');svg.style.overflow='visible';
  box.appendChild(svg);
  const kids=[...svg.children];
  const wrap=(els,cls)=>{const g=document.createElementNS(NS,'g');if(cls)g.setAttribute('class',cls);els[0].before(g);els.forEach(e=>g.appendChild(e));return g};
  const ringEls=kids.filter(e=>e.tagName==='path'&&e.getAttribute('stroke')==='#071D2B');
  const tri=ringEls.map(e=>wrap([e]));
  const ring=wrap(tri,'in-ring');
  const rest=kids.filter(e=>!ringEls.includes(e));
  // ترتيب الملف: «العازي» (5 مسارات + خطين + مجموعة ع) · «منصة» (4) · EL3AZY.COM (2 + مجموعة 3 + 7)
  const az=rest.slice(0,8),ainG=rest[7],mn=rest.slice(8,12),url=rest.slice(12);
  const ain=wrap([ainG]);const azOthers=wrap(az.slice(0,7));const azAll=wrap([azOthers,ain]);
  const mnG=wrap(mn);const urlG=url.map(e=>wrap([e]));
  const W=svg.viewBox.baseVal,cx=W.x+W.width/2,cy=W.y+W.height/2;
  const rb=ring.getBBox(),rcx=rb.x+rb.width/2,rcy=rb.y+rb.height/2;
  const ab=ain.getBBox(),acx=ab.x+ab.width/2,acy=ab.y+ab.height/2;
  const zb=azAll.getBBox(),zcx=zb.x+zb.width/2;
  const A=(el,kf,o)=>el.animate(kf,Object.assign({fill:'both',easing:'cubic-bezier(.2,.8,.2,1)'},o));
  [ring,ain,azOthers,azAll,mnG,...tri,...urlG].forEach(g=>{g.style.transformBox='view-box'});
  // 1) المثلثات: رأس الحلقة يدور مع عقارب الساعة من فوق، وكل مثلث يطيح في مكانه
  tri.forEach((g,i)=>{g.style.transformOrigin=`${rcx}px ${rcy}px`;
    A(g,[{opacity:0,transform:'rotate(-34deg) scale(1.08)',filter:'brightness(.45)'},{opacity:.85,offset:.55,filter:'brightness(.7)'},{opacity:1,transform:'none',filter:'none'}],{delay:i*18,duration:300})});
  // 2) الحلقة في نص الشاشة وأكبر، وبعدها تصغر وتطلع لمكانها
  ring.style.transformOrigin=`${rcx}px ${rcy}px`;
  A(ring,[{transform:`translate(0px,${cy-rcy}px) scale(1.32)`},{transform:`translate(0px,${cy-rcy}px) scale(1.32)`,offset:.0001},{transform:'none'}],{delay:760,duration:380,easing:'cubic-bezier(.6,0,.2,1)'});
  // 3) «3» ذهبي كبير تحت الحلقة ← ينقلب «ع» ← يصغر ويروح مكانه في «العازي»
  ain.style.transformOrigin=`${acx}px ${acy}px`;
  const dx=zcx-acx; // «ع» يبدا في نص «العازي»، و«العازي» نفسها في نص الشاشة
  A(ain,[{opacity:0,transform:`translate(${dx}px,-6px) scale(-1.9,1.9)`},
         {opacity:1,transform:`translate(${dx}px,0px) scale(-1.9,1.9)`,offset:.14},
         {opacity:1,transform:`translate(${dx}px,0px) scale(-1.9,1.9)`,offset:.5},
         {opacity:1,transform:`translate(${dx}px,0px) scale(0.06,1.9)`,offset:.6,easing:'ease-in'},
         {opacity:1,transform:`translate(${dx}px,0px) scale(1.9,1.9)`,offset:.7},
         {opacity:1,transform:`translate(${dx}px,0px) scale(1.9,1.9)`,offset:.8},
         {opacity:1,transform:'none'}],{delay:1050,duration:1100,easing:'linear'});
  // «العازي» تطلع حوالين «ع» من النص للأطراف
  azOthers.style.transformOrigin=`${acx}px ${acy}px`;
  A(azOthers,[{opacity:0,transform:'scaleX(.35)'},{opacity:1,transform:'none'}],{delay:1960,duration:340});
  // 4) الكلمة كلها في النص، وبعدين تتزحزح لمكانها و«منصة» تدخل من اليمين
  A(azAll,[{transform:`translateX(${cx-zcx}px)`},{transform:`translateX(${cx-zcx}px)`,offset:.0001},{transform:'none'}],{delay:2260,duration:380,easing:'cubic-bezier(.6,0,.2,1)'});
  A(mnG,[{opacity:0,transform:'translateX(26px)'},{opacity:1,transform:'none'}],{delay:2470,duration:360});
  // 5) EL3AZY.COM حرف حرف
  urlG.forEach((g,i)=>A(g,[{opacity:0,transform:'translateY(5px)'},{opacity:1,transform:'none'}],{delay:2760+i*45,duration:200}));
  setTimeout(()=>end(false),3750);
}).catch(()=>end(true));
})();

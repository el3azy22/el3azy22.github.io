/* منصة العازي · ألعاب نارية لرأس السنة (طلب إبراهيم 1 يناير 2027): تطلع للي يفتح الرئيسية يومي 1 و2 يناير (توقيت الإمارات)،
   مرة وحدة في اليوم لكل تلفون، بعد الدخلة. أي ضغطة تسكّرها، وتختفي بروحها بعد 6 ثواني. */
(function(){
const now=Date.now(),FROM=1798747200000,TO=1798920000000;           // 1 يناير 00:00 → 3 يناير 00:00 (الإمارات)
const q=/[?&]ny\b/.test(location.search);
if(!q&&(now<FROM||now>=TO))return;
const day='el3_ny_'+new Date(now+4*3600e3).toISOString().slice(0,10);
try{if(!q&&localStorage.getItem(day))return;localStorage.setItem(day,'1')}catch(e){}
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;

function start(){
  const wrap=document.createElement('div');wrap.id='ny';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-label','Happy New Year 2027');
  wrap.innerHTML='<canvas></canvas><div class="ny-t"><b>HAPPY NEW YEAR</b><span>2027</span><small>كل عام وأنتم بخير</small></div>';
  const st=document.createElement('style');
  st.textContent=`#ny{position:fixed;inset:0;z-index:2147483000;background:radial-gradient(120% 90% at 50% 30%,rgba(12,34,52,.97),rgba(3,10,16,.985));display:grid;place-items:center;opacity:0;transition:opacity .5s;cursor:pointer;-webkit-tap-highlight-color:transparent}
#ny.on{opacity:1}#ny canvas{position:absolute;inset:0;width:100%;height:100%}
#ny .ny-t:before{content:'';position:absolute;left:50%;top:50%;width:150%;height:150%;transform:translate(-50%,-50%);background:radial-gradient(closest-side,rgba(3,10,16,.78),rgba(3,10,16,0));z-index:-1}
#ny .ny-t{position:relative;z-index:1;text-align:center;direction:ltr;pointer-events:none;transform:scale(.8);opacity:0;transition:transform 1s cubic-bezier(.2,1.4,.4,1),opacity .8s;padding:0 16px}
#ny.on .ny-t{transform:scale(1);opacity:1;transition-delay:.9s}
#ny .ny-t b{display:block;font:800 clamp(30px,9vw,58px)/1.1 'Readex Pro',system-ui,sans-serif;letter-spacing:.06em;white-space:nowrap;background:linear-gradient(180deg,#FFF3CF,#E9C77B 45%,#B58A3A);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 4px 18px rgba(233,199,123,.35))}
#ny .ny-t span{display:block;margin-top:6px;font:800 clamp(56px,20vw,120px)/1 'Readex Pro',system-ui,sans-serif;color:#FFF5E5;letter-spacing:.04em;text-shadow:0 0 30px rgba(233,199,123,.5)}
#ny .ny-t small{display:block;margin-top:14px;direction:rtl;font:500 clamp(15px,4.4vw,20px) 'Readex Pro',system-ui,sans-serif;color:rgba(255,245,229,.8)}`;
  document.head.appendChild(st);document.body.appendChild(wrap);
  const cv=wrap.querySelector('canvas'),cx=cv.getContext('2d');let W,H,dpr;
  const size=()=>{dpr=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;cv.width=W*dpr;cv.height=H*dpr;cx.setTransform(dpr,0,0,dpr,0,0)};size();addEventListener('resize',size);
  const COL=['#E9C77B','#FFF3CF','#F4A340','#E2463E','#3FA9F5','#6BD48E','#C27BFF','#FFFFFF'];
  const rockets=[],parts=[];let t0=performance.now(),last=t0,alive=true,launched=0;
  function launch(){const x=W*(Math.random()<.5?.08+Math.random()*.32:.6+Math.random()*.32);rockets.push({x,y:H+10,vx:(Math.random()-.5)*1.2,vy:-(H*.0105+Math.random()*H*.004),c:COL[Math.random()*COL.length|0],ty:H*(Math.random()<.6?.1+Math.random()*.22:.62+Math.random()*.16)});launched++}
  function burst(r){const n=RM?40:90,sp=2.2+Math.random()*2.2,c2=Math.random()<.4?COL[Math.random()*COL.length|0]:r.c;
    for(let i=0;i<n;i++){const a=Math.PI*2*i/n,s=sp*(.6+Math.random()*.5);parts.push({x:r.x,y:r.y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,life:1,c:i%3?r.c:c2,tw:Math.random()<.3})}}
  function frame(ts){if(!alive)return;const dt=Math.min(3,(ts-last)/16.7);last=ts;const el=ts-t0;
    if(el<4800&&Math.random()<(el<600?.18:.09)*dt)launch();
    cx.globalCompositeOperation='destination-out';cx.fillStyle='rgba(0,0,0,.22)';cx.fillRect(0,0,W,H);cx.globalCompositeOperation='lighter';
    for(let i=rockets.length-1;i>=0;i--){const r=rockets[i];r.x+=r.vx*dt;r.y+=r.vy*dt;r.vy+=.12*dt;
      cx.fillStyle=r.c;cx.beginPath();cx.arc(r.x,r.y,2,0,7);cx.fill();
      if(r.y<=r.ty||r.vy>=0){burst(r);rockets.splice(i,1)}}
    for(let i=parts.length-1;i>=0;i--){const p=parts[i];p.vx*=Math.pow(.985,dt);p.vy=p.vy*Math.pow(.985,dt)+.045*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.life-=.0105*dt;
      if(p.life<=0){parts.splice(i,1);continue}
      cx.globalAlpha=Math.max(0,p.life)*(p.tw&&Math.random()<.5?.35:1);cx.fillStyle=p.c;cx.beginPath();cx.arc(p.x,p.y,1.8,0,7);cx.fill()}
    cx.globalAlpha=1;requestAnimationFrame(frame)}
  for(let i=0;i<3;i++)setTimeout(launch,i*180);
  requestAnimationFrame(()=>{wrap.classList.add('on');requestAnimationFrame(frame)});
  let closed=false;const close=()=>{if(closed)return;closed=true;wrap.classList.remove('on');setTimeout(()=>{alive=false;wrap.remove();st.remove();removeEventListener('resize',size)},550)};
  wrap.addEventListener('click',close);setTimeout(close,6500);
  try{window.goatcounter&&goatcounter.count&&goatcounter.count({path:'ny-2027',event:true})}catch(e){}
}
/* بعد الدخلة: ننطر لين تخلص (أو 7 ثواني بالكثير) */
function wait(){const t=Date.now();(function chk(){const i=document.getElementById('intro');if(!i||!i.isConnected||getComputedStyle(i).display==='none'||Date.now()-t>7000)return setTimeout(start,250);setTimeout(chk,200)})()}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',wait);else wait();
})();

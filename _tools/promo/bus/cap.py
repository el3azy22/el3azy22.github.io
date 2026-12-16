# يصوّر لقطات لعب حقيقية من الصفحة بوقت مُتحكم فيه (30 إطار/ث)
from playwright.sync_api import sync_playwright
import sys,os
route,club,frames,out,startPos=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],float(sys.argv[5]) if len(sys.argv)>5 else -1
os.makedirs(out,exist_ok=True)
INIT="""localStorage.setItem('bus_how1','1');localStorage.setItem('bus_tut3','1');localStorage.setItem('bus_seen',JSON.stringify({station:1,round:1,light:1,bump:1,works:1,dust:1,camel:1,fog:1,exit:1,hairpin:1,tunnel:1,amb:1,buslane:1,highway4:1}));localStorage.setItem('bus_club_id','%s');
window.__rafq=[];window.__vt=0;const _now=performance.now.bind(performance);performance.now=()=>window.__vt;
window.requestAnimationFrame=cb=>{window.__rafq.push(cb);return 1};
window.__step=()=>{window.__vt+=1000/30;const q=window.__rafq;window.__rafq=[];for(const cb of q)cb(window.__vt);};"""%club
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required'])
    ctx=b.new_context(viewport={'width':360,'height':640},device_scale_factor=3)
    ctx.add_init_script(INIT)
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://localhost') and not r.request.url.endswith('.mp3') else r.abort())
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/bus/preview/#qa')
    for _ in range(60):pg.evaluate("__step()")
    pg.wait_for_function('window.__bus&&__bus.routes().length>0');pg.wait_for_timeout(3000)
    for _ in range(30):pg.evaluate("__step()")
    pg.evaluate(f"__bus.setRoute('{route}')");pg.wait_for_timeout(1500)
    pg.evaluate("__bus.carN=7;bStart.click()")
    pg.add_style_tag(content='#fcard,#tip{visibility:hidden!important}'+(sys.argv[6] if len(sys.argv)>6 else ''))
    for _ in range(120):pg.evaluate("__step()")   # العد التنازلي
    if startPos>=0:pg.evaluate(f"__bus.pos=__bus.finishZ*{startPos}")
    AP="""(()=>{const B=__bus,k=B.keys,pz=B.pz;let tgt=window.__tg??0;const lanes=[-.66,0,.66];
      const busy=L=>B.cars().some(c=>Math.abs(c.offset-L)<.45&&(c.z-pz)/200>-2&&(c.z-pz)/200<14);
      const cur=lanes.reduce((a,L)=>Math.abs(L-B.x)<Math.abs(a-B.x)?L:a,lanes[0]);
      if(busy(cur)){const f=lanes.filter(L=>!busy(L)).sort((a,b)=>Math.abs(a-B.x)-Math.abs(b-B.x));if(f.length)tgt=f[0];}else if(Math.abs(tgt-cur)>.3&&!busy(tgt))tgt=tgt;
      let lim=200;for(let i=0;i<45;i++){const sg=B.seg(pz+i*200);if(sg){if(sg.limit&&sg.limit<lim)lim=sg.limit;if(sg.radar&&sg.radar<lim)lim=sg.radar;}}const pi=Math.floor(pz/200);let stop=false;for(const st of B.st){if(B.picked[st.i])continue;const d=st.at-pi;if(d>-12&&d<70){tgt=B.right;if(d<24)stop=true;}}window.__tg=tgt;k.left=B.x>tgt+.05;k.right=B.x<tgt-.05;k.brake=B.speed>(stop?34:lim-3);})()"""
    for i in range(frames):
        pg.evaluate(AP);pg.evaluate("__step()")
        pg.screenshot(path=f'{out}/f{i:04d}.jpg',type='jpeg',quality=92)
    print('done',route,errs[:3],pg.evaluate("[__bus.state,__bus.crashes]"))

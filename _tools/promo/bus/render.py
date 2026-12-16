from playwright.sync_api import sync_playwright
import sys,os
out=sys.argv[1];ts=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8766/promo_bus/stage.html');pg.evaluate("ready");pg.wait_for_timeout(500)
    D=pg.evaluate("DUR");T=ts or [i/30 for i in range(int(D*30))]
    for i,t in enumerate(T):
        pg.evaluate("""async t=>{seek(t);const f=frameFor(t);const g=document.getElementById('gp');if(f){const s='/promo_bus/'+f[0]+'/f'+String(f[1]).padStart(4,'0')+'.jpg';if(!g.src.endsWith(s)){g.src=s;await g.decode().catch(()=>0);}}}""",t)
        pg.screenshot(path=f'{out}/{i:05d}.jpg' if not ts else f'{out}/t{t:05.2f}.jpg',type='jpeg',quality=92)
    print('frames',len(T),errs[:3])

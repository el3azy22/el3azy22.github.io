import json
from playwright.sync_api import sync_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
T=1798113480
OUT='/home/claude/mdv/cap/'
import sys
OFF=int(sys.argv[1]) if len(sys.argv)>1 else 95
def ctx(b,mdc={'sharjah':238,'ain':312},h=844):
  c=b.new_context(user_agent=UA,viewport={'width':390,'height':h},device_scale_factor=3,is_mobile=True,has_touch=True)
  c.add_init_script("try{localStorage.setItem('el3azy_club','\"sharjah\"');localStorage.setItem('el3azy_name','\"سالم\"');localStorage.setItem('el3azy_wb_saf',String(9e15));localStorage.setItem('el3azy_wb_app',String(9e15))}catch(e){}")
  def fb(r):
    if r.request.method!='GET': return r.fulfill(status=200,content_type='application/json',body='{}')
    if '/mdc/' in r.request.url: return r.fulfill(status=200,content_type='application/json',body=json.dumps(mdc))
    return r.continue_()
  c.route('**/*firebasedatabase.app/**',fb)
  c.route('**/*',lambda r:r.abort() if any(x in r.request.url for x in ['googleapis','gc.zgo','goatcounter']) else r.fallback())
  pg=c.new_page();pg.clock.install(time=T);return c,pg
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  # countdown frames (top of match page)
  c,pg=ctx(b);pg.goto('http://localhost:8765/match/');pg.wait_for_timeout(2500);pg.clock.pause_at(T+60)
  for i in range(8):
    pg.clock.run_for(1000);pg.wait_for_timeout(150);pg.screenshot(path=OUT+f'cd{i}.png')
  # picker on hero button
  btn=pg.locator('a.go.nav');btn.scroll_into_view_if_needed();pg.evaluate("window.scrollTo(0,0)")
  pg.screenshot(path=OUT+'hero.png')
  pg.evaluate("document.querySelector('a.go.nav').click()");pg.wait_for_timeout(500);pg.screenshot(path=OUT+'picker.png')
  pg.evaluate("document.querySelector('.mpbg').remove()")
  # tickets/dock region: scroll so dock+stand visible
  pg.evaluate("document.querySelector('.dock').scrollIntoView({block:'start'});window.scrollBy(0,-%d)"%OFF);pg.wait_for_timeout(300);pg.screenshot(path=OUT+'dock.png')
  print('dock',pg.evaluate("(()=>{const r=document.querySelector('.dock a,.dock span.off,.dock [href*=platinum]');const t=[...document.querySelectorAll('.dock > *')].map(e=>{const b=e.getBoundingClientRect();return [e.textContent.trim(),b.x,b.y,b.width,b.height]});return t})()"))
  # round list + roznama
  pg.evaluate("document.querySelector('#lv').scrollIntoView({block:'start'});window.scrollBy(0,-90)");pg.wait_for_timeout(300);pg.screenshot(path=OUT+'list.png')
  pg.evaluate("[...document.querySelectorAll('h2,h3,div')].find(e=>e.textContent.trim().startsWith('روزنامة الشارقة')&&e.children.length<4).scrollIntoView({block:'center'})");pg.wait_for_timeout(300);pg.screenshot(path=OUT+'rozn.png')
  # another match sheet: shabab ahli x wahda
  pg.evaluate("[...document.querySelectorAll('.lr')].find(e=>e.textContent.includes('الوحدة')).click()");pg.wait_for_timeout(800);pg.screenshot(path=OUT+'sheet.png')
  c.close()
  # stand counts rising
  for i,(s,a) in enumerate([(220,301),(224,304),(228,306),(231,308),(235,310),(238,312)]):
    c,pg=ctx(b,{'sharjah':s,'ain':a});pg.goto('http://localhost:8765/match/');pg.wait_for_timeout(2200)
    pg.evaluate("document.querySelector('.dock').scrollIntoView({block:'start'});window.scrollBy(0,-%d)"%OFF);pg.wait_for_timeout(200);pg.screenshot(path=OUT+f'stand{i}.png');c.close()
  c,pg=ctx(b);pg.goto('http://localhost:8765/');pg.wait_for_timeout(2500);pg.clock.pause_at(T+60);pg.screenshot(path=OUT+'home.png');c.close()
  b.close()

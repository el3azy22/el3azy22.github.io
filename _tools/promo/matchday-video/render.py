import os,subprocess
from playwright.sync_api import sync_playwright
os.makedirs('fr',exist_ok=True)
N=int(round((51.2-7.0)*30))
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
  pg=b.new_page(viewport={'width':1080,'height':1920})
  pg.goto('file:///home/claude/mdv/st/stage.html');pg.wait_for_function('window.ready===true')
  for i in range(N):
    t=7.0+i/30
    pg.evaluate(f'seek({t})');pg.screenshot(path=f'fr/{i:05d}.jpg',type='jpeg',quality=92)
  b.close()
print(N)

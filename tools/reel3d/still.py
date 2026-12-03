import os
import json,sys,asyncio
from playwright.async_api import async_playwright
spec=sys.argv[1]; ts=[float(x) for x in sys.argv[2].split(',')]
sc=json.load(open(spec)); t=0
for s in sc: s['t0']=t; t+=s['d']; s['t1']=t
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':1080,'height':1920})
    pg.on('console',lambda m:print('CONSOLE',m.text))
    pg.on('pageerror',lambda e:print('ERR',e))
    await pg.add_init_script('window.SCENES='+json.dumps(sc))
    await pg.goto('http://127.0.0.1:8765/'+os.environ.get('PAGE','scene.html')); await pg.wait_for_function('window.READY===true',timeout=20000)
    import time
    for x in ts:
      t0=time.time(); await pg.evaluate(f'window.renderAt({x})'); await pg.screenshot(path=f'still_{x}.jpg',type='jpeg',quality=85); print(x,round(time.time()-t0,2))
    await b.close()
asyncio.run(main())

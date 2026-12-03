import json,sys,subprocess,os,asyncio
from playwright.async_api import async_playwright
spec=sys.argv[1]; out=sys.argv[2]; only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
FPS=30
sc=json.load(open(spec)); t=0
for s in sc: s['t0']=t; t+=s['d']; s['t1']=t
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':1080,'height':1920})
    await pg.add_init_script('window.SCENES='+json.dumps(sc))
    await pg.goto('http://127.0.0.1:8765/'+os.environ.get('PAGE','scene.html')); await pg.wait_for_function('window.READY===true')
    await pg.evaluate('document.fonts.ready')
    for i,s in enumerate(sc):
      if only and i not in only: continue
      n=round(s['d']*FPS); tmp=f'{out}/s{i:02d}.tmp.mp4'
      ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
      for f in range(n):
        await pg.evaluate(f'window.renderAt({s["t0"]+f/FPS+1e-4})')
        ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
      ff.stdin.close(); ff.wait()
      if ff.returncode==0: os.replace(tmp,f'{out}/s{i:02d}.mp4')
      print('scene',i,'done',flush=True)
    await b.close()
asyncio.run(main())

"""End-to-end browser checks without the test flag. Exercise the WE listener,
the normal animation clock and file: loader, not the still capture hooks."""
from view import *
from urllib.parse import urlparse
def diagnostics(pg):
    return pg.evaluate('''() => {
      const p=Prism,m=p.motion,v=p.portrait.model.parameters,gl=p.gl;
      const l=p.view,f=p.portrait.face;
      return {frames:p.frames,t:m.t,expression:m.index,night:m.night,gaze:m.pointer,
        params:Object.fromEntries(v.ids.map((id,i)=>[id.slice(5),v.values[i]])),
        hit:[(l.x+l.s*f.x)*innerWidth/l.w,(l.y+l.s*f.y)*innerHeight/1080],
        dims:[gl.drawingBufferWidth,gl.drawingBufferHeight],size:p.portrait.size,
        err:gl.getError(),paused:p.options.paused,options:p.options}
    }''')
def live(hardware=False):
    with browser(1920,1080,opts='',hardware=hardware) as pg:
        a=diagnostics(pg)
        assert a['expression']==0
        assert pg.evaluate('Prism.test===undefined')
        x,y=a['hit']
        pg.mouse.move(126,127)
        pg.wait_for_function('Prism.motion.pointer[0]<-.38',timeout=8000)
        trace=diagnostics(pg)
        pg.mouse.move(x,y)
        t=time.monotonic()
        pg.mouse.click(x,y)
        pg.wait_for_function('Prism.motion.index!==0')
        b=diagnostics(pg)
        pg.wait_for_function('Prism.motion.index===0',timeout=18000)
        dt=time.monotonic()-t
        c=diagnostics(pg)
        assert c['t']-b['t']>3.49 and c['t']-b['t']<4.6,(c['t'],b['t'])
        print('wall time',round(dt,3),'fps',round((c['frames']-b['frames'])/dt,1),flush=True)
        pg.evaluate('wallpaperPropertyListener.applyUserProperties({theme:{value:"night"},expression:{value:"4"}})')
        pg.wait_for_function('Prism.motion.night>.97',timeout=9000)
        assert diagnostics(pg)['expression']==0
        pg.evaluate('wallpaperPropertyListener.setPaused(true)')
        off=diagnostics(pg)
        pg.wait_for_timeout(550)
        assert off['frames']==diagnostics(pg)['frames']
        pg.evaluate('wallpaperPropertyListener.setPaused(false)')
        pg.keyboard.press('t')
        pg.wait_for_function('Prism.motion.night<.03')
        pg.evaluate('wallpaperPropertyListener.applyGeneralProperties({fps:15})')
        pg.wait_for_timeout(400)
        start=diagnostics(pg)
        pg.wait_for_timeout(1300)
        end=diagnostics(pg)
        fps=(end['frames']-start['frames'])/max(.01,end['t']-start['t'])
        assert 0<fps<17.5
        assert all(x['err']==0 for x in (a,b,c,off,end))
        assert end['params']['TwinPearl']!=a['params']['TwinPearl']
        assert end['params']['Breath']!=a['params']['Breath']
        pg.evaluate('wallpaperPropertyListener.applyGeneralProperties({fps:60})')
        pg.set_viewport_size(dict(width=2560,height=1440))
        pg.wait_for_function('Prism.portrait.size===4096')
        pg.evaluate('wallpaperPropertyListener.applyUserProperties({quality:{value:"eco"},gaze:{value:false},strength:{value:50}})')
        pg.wait_for_function('Prism.portrait.size===2048')
        eco=diagnostics(pg)
        assert eco['dims']==[1920,1080],eco['dims']
        pg.evaluate('wallpaperPropertyListener.applyUserProperties({quality:{value:"native"}})')
        pg.wait_for_function('Prism.portrait.size===4096')
        hi=diagnostics(pg)
        assert hi['dims']==[2560,1440]
        result=dict(start=a,tracking=trace,clicked=b,returnToRest=c,elapsed=dt,paused=off,
            limit15=fps,eco=eco,high=hi)
        print('WE properties, clock, pause, tracking and quality valid',flush=True)
        (out/('live_gpu.json' if hardware else 'live.json')).write_text(json.dumps(result,indent=1))
def demo(base=root):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
        pg=b.new_page(viewport={'width':1600,'height':900})
        errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:315]))
        pg.on('request',lambda r:errs.append(str(r.url)[:178]) if urlparse(r.url).scheme in ['http','https'] else None)
        pg.set_default_timeout(35000)
        pg.goto((base/'预览.html').as_uri())
        pg.wait_for_function('ready===true')
        inner=pg.frames[1]
        assert diagnostics(inner)['expression']==0
        pg.screenshot(path=out/'demo.png')
        pg.locator('button[data-theme=night]').click()
        inner.wait_for_function('Prism.motion.night>.91')
        pg.locator('select').select_option(label='32:9')
        inner.wait_for_function('Math.abs(Prism.view.w-3840)<5')
        pg.locator('.hide').click()
        box=pg.locator('iframe').bounding_box()
        x,y=diagnostics(inner)['hit']
        pg.mouse.click(box['x']+x,box['y']+y)
        inner.wait_for_function('Prism.motion.index!==0')
        pg.mouse.move(804,899)
        pg.wait_for_function('!document.querySelector("nav").inert')
        pg.locator('select').select_option(label='4:3')
        inner.wait_for_function('Math.abs(Prism.view.w-1440)<3')
        pg.locator('button[data-theme=day]').click()
        inner.wait_for_function('Prism.motion.night<.02')
        pg.locator('select').select_option(value='0')
        inner.wait_for_function('Math.abs(Prism.view.w-1920)<3')
        inner.wait_for_function('Prism.motion.index===0')
        assert not errs,errs
        assert diagnostics(inner)['err']==0
        print('Offline preview, day/night, virtual 32:9, 4:3 and back, controls, and face clicks valid',flush=True)
        b.close()
if __name__=='__main__':
    if 'live' in sys.argv:live()
    if 'gpu' in sys.argv:live(True)
    if 'demo' in sys.argv:demo()

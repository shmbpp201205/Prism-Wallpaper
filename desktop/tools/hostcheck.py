"""Integration checks on real Edge GPU and on localhost with an unwrapped moc."""
from livecheck import *
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial

class LocalFiles(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def local_http():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(LocalFiles,directory=str(root/'Prism')))
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with browser(1280,720,opts='',base='http://127.0.0.1:%d/index.html'%server.server_port) as pg:
            names=pg.evaluate('performance.getEntriesByType("resource").map(r=>r.name.split("/").pop())')
            assert 'Prism.moc3' in names and 'binary.js' not in names,names
            d=diagnostics(pg)
            pg.mouse.click(*d['hit'])
            assert diagnostics(pg)['expression']>0
            assert d['err']==0
            print('Direct moc3 load and interaction valid',flush=True)
    finally:
        server.shutdown()
        thread.join()
        server.server_close()

def recovery():
    log={}
    with browser(1440,900,opts='?theme=night',hardware=True) as pg:
        def await_ready():
            pg.wait_for_function('Prism.ready&&Prism.frames>1')
            assert not pg.evaluate('Prism.error')
        await_ready()
        pg.evaluate('''()=>{
          window.was=Prism.portrait.model;
          window.resourcesLost=Prism.gl.getExtension("WEBGL_lose_context");
          resourcesLost.loseContext();
        }''')
        pg.wait_for_function('!Prism.ready')
        pg.wait_for_timeout(370)
        pg.evaluate('resourcesLost.restoreContext()')
        await_ready()
        restored=diagnostics(pg)
        assert pg.evaluate('Prism.portrait.model===was') and restored['night']==1 and restored['err']==0
        pg.mouse.click(*restored['hit'])
        assert diagnostics(pg)['expression']!=0
        print('WebGL restoration valid, model reused, theme retained',flush=True)
        log['restore']=restored
        for w,h in [(1920,1080),(3440,1440),(3840,2160),(5120,1440),(7680,2160),(7680,4320)]:
            pg.set_viewport_size(dict(width=w,height=h))
            pg.wait_for_function('Prism.gl.drawingBufferWidth===innerWidth && Prism.gl.drawingBufferHeight===innerHeight && Prism.portrait.size===(innerHeight>=1400?4096:2048)')
            pg.wait_for_timeout(620)
            a=diagnostics(pg)
            pg.wait_for_timeout(2300)
            b=diagnostics(pg)
            assert a['err']==b['err']==0 and b['frames']>a['frames']
            fps=round((b['frames']-a['frames'])/(b['t']-a['t']),1)
            log[str(w)+'x'+str(h)]=dict(frames=b['frames']-a['frames'],fps=fps,texture=b['size'],error=b['err'],dimensions=b['dims'])
            print(w,h,'native GPU',fps,'fps',flush=True)
            (out/'hardware.json').write_text(json.dumps(log,indent=1))
        for quality in ('native','eco','auto'):
            pg.evaluate('v=>wallpaperPropertyListener.applyUserProperties({quality:{value:v}})',quality)
            pg.wait_for_function('q=>Prism.portrait.size===(q==="eco"?2048:4096)&&Prism.scene.size===(q==="eco"?2048:4096)',arg=quality)
            pg.wait_for_timeout(720)
            a=diagnostics(pg)
            pg.wait_for_timeout(3100)
            b=diagnostics(pg)
            assert a['err']==b['err']==0
            assert b['dims']==([1920,1080] if quality=='eco' else [7680,4320])
            fps=round((b['frames']-a['frames'])/(b['t']-a['t']),1)
            target=pg.evaluate('()=>Prism.scene.target?[Prism.scene.target.pw,Prism.scene.target.ph]:null')
            print('8K',quality,fps,b['dims'],'sky',target,flush=True)
            log['8K_'+quality]=dict(fps=fps,texture=b['size'],error=b['err'],dimensions=b['dims'],distantPass=target)
            (out/'hardware.json').write_text(json.dumps(log,indent=1))
if __name__=='__main__':
    local_http()
    recovery()

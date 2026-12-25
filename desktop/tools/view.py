"""Render the actual WebGL / Cubism project in a local Chromium instance."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
from contextlib import contextmanager
import base64,sys,json,io,os,time,math
root=Path(__file__).resolve().parents[1]
os.chdir(root)
out=root/'work/checks'
out.mkdir(exist_ok=True,parents=True)
preview=root/'Preview'
preview.mkdir(exist_ok=True)
url=(root/'Prism/index.html').as_uri()
@contextmanager
def browser(w=1920,h=1080,opts='?test&quality=native',base=url,hardware=False):
    with sync_playwright() as p:
        args=['--disable-background-timer-throttling','--disable-renderer-backgrounding']
        if not hardware:args+=['--use-angle=swiftshader','--enable-unsafe-swiftshader']
        b=p.chromium.launch(channel='msedge',headless=True,args=args)
        pg=b.new_page(viewport={'width':w,'height':h})
        pg.set_default_timeout(90000)
        pg.on('pageerror',lambda err:print('page error',str(err)[:224],flush=True))
        pg.on('console',lambda msg: print(msg.type,msg.text[:212],flush=True) if msg.type in ['error','log'] else None)
        pg.goto(base+opts,timeout=90000)
        pg.wait_for_function('Prism.ready||Prism.error',timeout=60000)
        assert pg.evaluate('!Prism.error'),pg.evaluate('Prism.error')
        driver=pg.evaluate('''()=>{const g=Prism.gl,e=g.getExtension("WEBGL_debug_renderer_info");
            return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)}''')
        print('WebGL',driver[:140],flush=True)
        try:yield pg
        finally:b.close()
def snap(pg,rect=None,format='png'):
    # Canvas readback, not desktop capture. This also works at 8K on a 1080p panel.
    data=pg.evaluate('''([r,fmt])=>{
      let c=document.querySelector('canvas');
      if(r){
        let d=document.createElement('canvas');
        d.width=r[2];d.height=r[3];
        d.getContext('2d').drawImage(c,...r,0,0,r[2],r[3]);c=d;
      }
      return c.toDataURL('image/'+fmt,.98).split(',')[1]
    }''',[rect,format])
    return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')
def status(pg):return pg.evaluate('Prism.test.status()')
def still(pg,i=0,d=None,n=0):
    pg.evaluate('a=>Prism.test.still(...a)',[i,d or {},n])
def resize(pg,w,h):
    pg.set_viewport_size(dict(width=w,height=h))
    pg.evaluate('()=>{Prism.test.resize();Prism.test.render()}')
    pg.wait_for_function('!Prism.test.status().pending')
    pg.evaluate('Prism.test.render()')
def sheet(images,n):
    w,h=images[0].size
    result=Image.new('RGB',(n*w,h*math.ceil(len(images)/n)),'#24203d')
    for j,im in enumerate(images):result.paste(im,(j%n*w,j//n*h))
    return result
def face_tests():
    with browser(3840,2160) as pg:
        s=status(pg)
        x,y=[round(t) for t in s['face']]
        faces=[]
        for i in range(6):
            still(pg,i)
            faces.append(snap(pg,[x-256,y-229,512,470]))
        sheet(faces,3).save(out/'expressions.png')
        eyes=[]
        for v in [1,.83,.7,.5,.33,.16,.08,0]:
            still(pg,0,dict(EyeLOpen=v,EyeROpen=v))
            eyes.append(snap(pg,[x-193,y-126,384,238]))
        sheet(eyes,4).save(out/'blink.png')
        print('WebGL errors',status(pg)['err'])
def scene_tests():
    with browser() as pg:
        for w,h in [(1920,1080),(2560,1080),(3200,900),(1280,1024),(900,1440)]:
            resize(pg,w,h)
            for i in [0,1]:
                still(pg,0 if not i else 1,{},i)
                im=snap(pg)
                im.save(out/f'scene_{w}_{i}.png')
                im.thumbnail((1480,886),Image.Resampling.LANCZOS)
                im.save(out/f'scene_{w}_{i}_sm.png')
            print(w,h,'error',status(pg)['err'],flush=True)
if __name__=='__main__':
    if 'face' in sys.argv:face_tests()
    if 'sky' in sys.argv:scene_tests()

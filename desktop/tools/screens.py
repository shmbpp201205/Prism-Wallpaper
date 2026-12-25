"""Inspect layout, hit areas and day/night backbuffers at real pixel counts."""
from view import *
import hashlib
def ratio_checks():
    rows=[]
    with browser(1920,1080,'?test') as pg:
        for name,w,h in [('16x9',1920,1080),('16x10',1920,1200),('3x2',2160,1440),
             ('4x3',1600,1200),('5x4',1280,1024),('21x9',3440,1440),
             ('32x10',3840,1200),('32x9',5120,1440),('9x16',1080,1920),
             ('8x5',2560,1600),('1x1',1280,1280),('4K',3840,2160),('32x9_8K',7680,2160),('8K',7680,4320)]:
            resize(pg,w,h)
            if name=='8K':
                pg.evaluate('Prism.set({quality:"native"})')
                resize(pg,w,h)
            still(pg)
            s=status(pg)
            assert (s['w'],s['h'],s['err'])==(w,h,0),s
            L=s['layout']
            assert s['texture']==(4096 if L['s']*h>=1100 else 2048),s
            bounds=[(L['x']+67*L['s'])*h/1080,(L['x']+1842*L['s'])*h/1080,(L['y']-94*L['s'])*h/1080]
            assert bounds[0]>=-.5 and bounds[1]<=w+.5 and bounds[2]>=-.5,bounds
            def click(x,y):pg.mouse.click(x,y)
            click(*s['face'])
            res=status(pg)['expression']
            assert res in range(1,6),res
            click(w*.1,h*.25)
            assert status(pg)['expression']==res
            row={'name':name,'size':[w,h],'bounds':[round(a,1) for a in bounds],'hit':res,
                'texture':s['texture'],'error':s['err'],'face':[round(z,1) for z in s['face']]}
            if name not in ['8x5','1x1','32x10']:
                for n in [0,1]:
                    # All composition captures use the initial expression.
                    pg.evaluate('()=>{Prism.motion.fx=0;Prism.motion.lastClick=-100;}')
                    still(pg,0,{},n)
                    theme=['day','night'][n]
                    r=status(pg)
                    assert r['err']==0 and r['w']==w and r['h']==h
                    if w>=6400:
                        im=snap(pg,format='jpeg')
                    else:im=snap(pg)
                    assert im.size==(w,h)
                    img=im.resize((min(w,1664),round(h*min(w,1664)/w)),Image.Resampling.LANCZOS)
                    img.save(out/f'{name}_{theme}.jpg',quality=96,subsampling=0)
                    if name in ['4K','21x9','8K','32x9','16x10','4x3','9x16']:
                        dest=preview/f'{name}_{theme}.jpg'
                        im.save(dest,quality=96,subsampling=0)
                    if name=='16x9':
                        im.save(out/f'new_{theme}.png')
                    if name=='8K':
                        x,y=[round(k) for k in s['face']]
                        im.crop((x-626,y-593,x+590,y+808)).save(out/f'8k_detail_{theme}.png')
                    row[theme]=list(im.getpixel((w//4,h//3)))
                    del im
                assert row['day']!=row['night']
            rows.append(row)
            (out/'resolutions.json').write_text(json.dumps(rows,indent=1))
            print(name,w,h,'atlas',s['texture'],'face',res,flush=True)
if __name__=='__main__':ratio_checks()

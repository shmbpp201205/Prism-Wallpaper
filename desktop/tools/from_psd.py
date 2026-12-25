"""Read the independent, editable Photoshop layers back into the rig.

The default is a round-trip check. --apply updates input PNGs with backup
copies of previous versions. Positions are in the full 8192 px artboard.
"""
from plates import *
from psd_tools import PSDImage
from masters import assets,character
from datetime import datetime
import shutil,argparse

def transfer(job,staging):
    name=job['title']
    src=root/'art/PSD'/(name+'.psd')
    doc=PSDImage.open(src)
    if doc.size!=(job['width'],job['height']):raise ValueError('Canvas size changed in '+name)
    layers=[p for p in doc.descendants() if not p.is_group()]
    byname={p.name:p for p in layers}
    items=job['items']
    if len(layers)!=len(items) or len(byname)!=len(layers):
        raise ValueError('Preserve layer names and counts. Expected '+str(len(items))+' unique pixel layers.')
    changed=[]
    for item in items:
        key=item['id']
        layer=byname[key]
        if layer.kind!='pixel' or layer.has_mask() or layer.has_effects():
            raise ValueError('Apply the mask or rasterize styles for '+key)
        prev=Image.open(root/'art/painted'/(key+'.png')).convert('RGBA')
        local=layer.topil()
        if not local:raise ValueError('No pixel data in '+key)
        local=local.convert('RGBA')
        x=layer.left-item['left'];y=layer.top-item['top']
        if x<0 or y<0 or x+local.width>prev.width or y+local.height>prev.height:
            raise ValueError('Layer exceeds its part rectangle. Update art/paths/'+key+'.json and rig geometry before importing.')
        result=Image.new('RGBA',prev.size)
        result.paste(local,(x,y))
        del local
        # Empty RGB below completely transparent pixels has no visual meaning.
        a=np.asarray(prev)
        b=np.asarray(result)
        delta=0
        for j in range(0,prev.height,128):
            before=a[j:j+128];after=b[j:j+128]
            mask=(before[:,:,3]!=0)|(after[:,:,3]!=0)
            delta+=int((np.any(before!=after,axis=-1)&mask).sum())
        if delta:
            print('changed',key,delta,'pixels',flush=True)
            result.save(staging/(key+'.png'),compress_level=4)
            changed.append(key)
        del prev, result, a,b
    print(name,len(items),'layers checked',len(changed),'changed',flush=True)
    return changed

def run():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--apply',action='store_true')
    cli.add_argument('--only',choices=['character','sky','both'],default='both')
    args=cli.parse_args()
    folder=root/'work/psd-import'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    temp=folder/'new'
    temp.mkdir(parents=True)
    names=[]
    if args.only!='sky':names+=transfer(character(),temp)
    if args.only!='character':names+=transfer(assets(),temp)
    if not names:
        print('All visible RGBA values match the Photoshop exports.')
        return
    if not args.apply:
        print('Check only. No inputs changed.')
        return
    backup=folder/'before'
    backup.mkdir()
    for key in names:shutil.copy2(root/'art/painted'/(key+'.png'),backup/(key+'.png'))
    for key in names:shutil.copy2(temp/(key+'.png'),root/'art/painted'/(key+'.png'))
    print('Updated',len(names),'inputs. Backup:',backup)
if __name__=='__main__':run()

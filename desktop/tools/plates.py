"""Read the plates saved by Photoshop and assemble the master at source scale."""
from pathlib import Path
from types import SimpleNamespace
from PIL import Image,ImageChops,ImageFilter
import numpy as np
import json,os,sys
root=Path(__file__).resolve().parents[1]
os.chdir(root)
S=4
def getplates(bg=False):
    pieces=[]
    for path in Path('art/paths').glob('*.json'):
        info=json.loads(path.read_text(encoding='utf8'))['info']
        if info['part']=='Test' or (info['part']=='Sky')!=bg:continue
        x,y,u,v=info['box']
        name=info['name']
        pieces.append(SimpleNamespace(id=name,info=info,part=info['part'],mode=info['mode'],x=x,y=y,w=u-x,h=v-y,z=info['z'],image=Path('art/painted')/(name+'.png')))
    return sorted(pieces,key=lambda p:(p.z,p.id))

def assemble(group,box,bg=None,show=(),skip=(),scale=4):
    ox,oy,u,v=box
    pic=Image.new('RGBA',((u-ox)*scale,(v-oy)*scale),bg)
    masks={}
    for p in group:
        if p.info.get('hidden') and p.id not in show or p.id in skip:continue
        if p.x>u or p.y>v or p.x+p.w<ox or p.y+p.h<oy:continue
        im=Image.open(p.image).convert('RGBA')
        assert im.size==(p.w*S,p.h*S),p.id
        if p.mode=='white':
            masks[p.id]=(im.getchannel('A'),p.x,p.y)
        if 'mask' in p.info:
            mask,x,y=masks[p.info['mask']]
            dx=(p.x-x)*S;dy=(p.y-y)*S
            im.putalpha(ImageChops.multiply(im.getchannel('A'),mask.crop((dx,dy,dx+im.width,dy+im.height))))
        if scale!=S:im=im.resize((p.w*scale,p.h*scale),Image.Resampling.LANCZOS)
        pic.alpha_composite(im,((p.x-ox)*scale,(p.y-oy)*scale))
    return pic
def test():
    g=getplates()
    print(len(g),'layers')
    all=assemble(g,(0,-105,2048,1080),scale=2)
    for color,name in [('#e4e8f4','ps_day'),('#131331','ps_night')]:
        b=Image.new('RGBA',all.size,color)
        b.alpha_composite(all)
        b.resize((2048,1185),Image.Resampling.LANCZOS).convert('RGB').save(f'work/checks/{name}.png')
    head=assemble(g,(1200,134,1568,549),'#d6dcec')
    head.convert('RGB').save('work/checks/ps_face.png')
    all.crop((2100,860,3400,1780)).save('work/checks/ps_trim.png')
    print('Painted coverage',all.getbbox())
if __name__=='__main__':test()

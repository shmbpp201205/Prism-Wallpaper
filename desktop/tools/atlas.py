"""Pack the actual Photoshop exports into four 4096-square atlases.
Also derive WebP copies for file:// preview and GPU-size selection."""
from plates import *
from rectpack import newPacker
import base64,io,time
import cv2
from PIL import Image

model=root/'Prism/model'
dest=model/'Prism.4096'
dest.mkdir(parents=True,exist_ok=True)
atlasW=4096
pad=16
slop=5

def geometry(group,save=True):
    packer=newPacker(rotation=False)
    meta={}
    for p in group:
        im=Image.open(p.image)
        x,y,u,v=im.getbbox()
        x-=slop;y-=slop;u+=slop;v+=slop
        meta[p.id]=dict(crop=[x,y,u,v],size=[u-x,v-y],pos=[p.x+x/4,p.y+y/4])
        packer.add_rect(u-x+pad*2,v-y+pad*2,p.id)
    packer.add_bin(atlasW,atlasW,count=8)
    packer.pack()
    assert len(packer.rect_list())==len(group)
    for index,x,y,w,h,id in packer.rect_list():
        meta[id].update(tex=index,uv=[x+pad,y+pad])
    if save:
        (root/'work/atlas.json').write_text(json.dumps(meta,indent=1),encoding='utf8')
    return meta

def texture_js(out,im,sz,index,quality=94):
    if im.size[0]!=sz:im=im.resize((sz,sz),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    if sz==4096:
        im.save(buf,format='WEBP',method=3,quality=78,lossless=True,exact=True)
    else:
        im.save(buf,format='WEBP',method=4,quality=quality,alpha_quality=100)
    by=base64.b64encode(buf.getvalue())
    name='atlas'+str(sz)+'_'+str(index)
    (out/(name+'.js')).write_bytes(b'PrismTexture('+str(index).encode()+b',"data:image/webp;base64,'+by+b'");\n')
    print(name,len(by),flush=True)

def save_textures(meta,group):
    t=time.monotonic()
    for idx in range(1+max(r['tex'] for r in meta.values())):
        sheet=Image.new('RGBA',(atlasW,atlasW))
        for p in group:
            r=meta[p.id]
            if idx!=r['tex']:continue
            im=Image.open(p.image).convert('RGBA').crop(tuple(r['crop']))
            sheet.paste(im,r['uv'])
        # Extrude RGB only into transparent texels. The alpha remains untouched.
        a=np.array(sheet); mask=a[:,:,3]
        rgb=a[:,:,:3].copy()
        rgb[mask==0]=0
        level=mask.copy()
        for i in range(6):
            k=np.ones((3,3),np.uint8)
            outer=cv2.dilate(level,k)
            q=(level==0)&(outer!=0)
            rgb[q]=cv2.dilate(rgb,k)[q]
            level=outer
        a[:,:,:3]=rgb
        sheet=Image.fromarray(a)
        sheet.save(dest/f'texture_{idx:02d}.png',compress_level=5)
        texture_js(model,sheet,4096,idx,96)
        texture_js(model,sheet,2048,idx,95)
        sheet.resize((768,768),Image.Resampling.LANCZOS).save(f'work/checks/atlas{idx}.png')
        print('sheet',idx,'finished in',time.monotonic()-t,flush=True)

if __name__=='__main__':
    g=getplates()
    meta=geometry(g)
    print('Textures',max(r['tex'] for r in meta.values())+1,'layers',len(g),flush=True)
    if 'dry' not in sys.argv:save_textures(meta,g)

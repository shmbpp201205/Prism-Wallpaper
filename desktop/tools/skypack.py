"""Build responsive material sheets from the transparent PS exports."""
from plates import *
from rectpack import newPacker
import io,base64
dest=root/'Prism/art'
dest.mkdir(parents=True,exist_ok=True)
def pack(im,id,name,q=96):
    buf=io.BytesIO()
    im.save(buf,format='WEBP',method=5,quality=q,alpha_quality=100)
    data=base64.b64encode(buf.getvalue())
    (dest/(name+'.js')).write_bytes(b'PrismTexture('+str(id).encode()+b',"data:image/webp;base64,'+data+b'");\n')
    print(id,name,im.size,len(data),flush=True)
def compose():
    sprites=[]
    sizes={'Iolite':3,'Ice':3,'Needle':3,'Mist':1.75,'Feather':1.75,'Satin':2,
           'Firefly':3,'Dust':2.5,'ForegroundGem':3}
    padding=20
    size=4096
    packer=newPacker(rotation=False)
    for p in getplates(True):
        if p.id in ['StarSky','MorningSky']:
            if 'dry' in sys.argv:continue
            im=Image.open(p.image).convert('RGB').resize((2048,1200),Image.Resampling.LANCZOS)
            im.resize((1024,600)).save(root/'work/checks'/(p.id+'.png'))
            pack(im,10+int(p.id=='StarSky'),p.id,97)
        else:
            k=sizes.get(p.id,4)
            w,h=round(k*p.w),round(k*p.h)
            packer.add_rect(w+2*padding,h+2*padding,p.id)
            sprites.append(p)
    packer.add_bin(size,size,count=1)
    packer.pack()
    assert len(packer.rect_list())==len(sprites),set(p.id for p in sprites)-{i[-1] for i in packer.rect_list()}
    if 'dry' in sys.argv:
        print('All sprites placed')
        return
    sheet=Image.new('RGBA',(size,size))
    coords={}
    for idx,x,y,w,h,id in packer.rect_list():
        p=next(k for k in sprites if k.id==id)
        x+=padding;y+=padding
        w-=2*padding;h-=2*padding
        im=Image.open(p.image).convert('RGBA')
        if im.size!=(w,h):im=im.resize((w,h),Image.Resampling.LANCZOS)
        sheet.paste(im,(x,y))
        coords[p.id]=[x/size,y/size,w/size,h/size,p.w,p.h]
    sheet.resize((1024,1024),Image.Resampling.LANCZOS).save(root/'work/checks/materials.png')
    (dest/'coords.js').write_text('window.PRISM_PROPS='+json.dumps(coords)+';\n',encoding='utf8')
    pack(sheet,12,'props4096')
    pack(sheet.resize((2048,2048),Image.Resampling.LANCZOS),12,'props2048')
if __name__=='__main__':compose()

"""Contact sheets and library thumbnail – none are loaded by the wallpaper."""
from view import *
def font(px,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if bold else 'msyh.ttc'),px)
def thumb():
    art=Image.open(preview/'4K_day.jpg')
    cut=art.crop((1632,0,3592,1960)).resize((512,512),Image.Resampling.LANCZOS)
    cut.save(root/'Prism/preview.jpg',quality=95,subsampling=0)
def before():
    full=Image.new('RGB',(1440,1624),'#14132c')
    for i,t in enumerate(['day','night']):
        im=Image.open(preview/('4K_'+t+'.jpg')).resize((1440,810),Image.Resampling.LANCZOS)
        full.paste(im,(0,814*i))
    full.save(preview/'昼夜对照.jpg',quality=96,subsampling=0)
    faces=Image.open(out/'expressions.png')
    width,height=faces.width//3,faces.height//2
    montage=Image.new('RGB',(3*(width+18)+18,2*(height+87)+18),'#141528')
    draw=ImageDraw.Draw(montage)
    for i,name in enumerate(['初见','浅笑','俏皮','星眸','羞怯','安眠']):
        j=i%3;k=i//3
        face=faces.crop((j*width,k*height,(j+1)*width,(k+1)*height))
        x,y=18+(width+18)*j,18+(height+87)*k
        montage.paste(face,(x,y))
        draw.text((x+width/2,y+height+35),name,font=font(28,True),anchor='mm',fill='#f3eeff')
    montage.save(preview/'表情一览.jpg',quality=97,subsampling=0)
def displays():
    h=432
    im=Image.new('RGB',(1536+80,3*(h+97)+16),'#121529')
    d=ImageDraw.Draw(im)
    def panel(x,y,width,height,name,t,caption):
        pic=Image.open(preview/(name+'_'+t+'.jpg')).resize((width,height),Image.Resampling.LANCZOS)
        im.paste(pic,(x,y))
        d.text((x,y+height+14),caption,font=font(23,True),fill='#e9e5ff')
    panel(40,40,768,432,'4K','day','16 ∶ 9    ·    3840 × 2160')
    panel(885,40,691,432,'16x10','night','16 ∶ 10    ·    1920 × 1200')
    panel(40,562,997,417,'21x9','night','21 ∶ 9    ·    3440 × 1440')
    panel(1056,562,520,390,'4x3','day','4 ∶ 3    ·    1600 × 1200')
    panel(40,1084,1536,432,'32x9','night','32 ∶ 9    ·    5120 × 1440')
    im.save(preview/'屏幕适配.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    thumb()
    before()
    displays()

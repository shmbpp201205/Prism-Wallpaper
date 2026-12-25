from PIL import Image,ImageChops,ImageFilter,ImageOps
from pathlib import Path
r=Path(__file__).resolve().parents[1]; a=r/'app/assets/prism'; out=r/'app/res/drawable'; art=r/'Artwork'
W,H=2160,648
im=ImageOps.fit(Image.open(a/'sky.webp'),(W,H),centering=(.5,.76))
def place(name,x,y,w,opacity=1,optical=False):
 global im
 t=Image.open(a/name).convert('RGBA'); t=t.resize((w,round(t.height*w/t.width)),Image.Resampling.LANCZOS); pos=(round(x-w/2),round(y-t.height/2));
 if optical:
  screen=Image.new('RGB',im.size);screen.paste(t,pos);im=Image.blend(im,ImageChops.screen(im,screen),opacity)
 else: im.paste(t,pos,t)
X=1370;D=1610;E=522;Y=E-D/2
place('lunarFan.png',X,E,D,.88,True);place('lunarLines.png',X,E,D,1,True)
place('moon.webp',X,Y,D)
place('lunarBloom.png',X,E,D,.92,True);place('lunarFlare.png',X,E,D,1,True)
shade=Image.new('L',(W,1));shade.putdata([int(222*min(1,max(.0,(950-i)/615))**1.3) for i in range(W)]);im.paste((11,13,27),(0,0,W,H),shade.resize((W,H)))
for name,y,w in [('title.png',218,965),('credit.png',366,346)]:
 glyph=Image.open(a/name);glyph=glyph.resize((w,round(glyph.height*w/glyph.width)),Image.Resampling.LANCZOS);mask=Image.new('L',im.size);mask.paste(glyph.getchannel('A'),(X-w//2,y-glyph.height//2));
 for rad in (22,8): im.paste((16,14,32),(0,0,W,H),mask.filter(ImageFilter.GaussianBlur(rad)).point(lambda v:min(225,v*4)))
 im.paste((255,254,252),(0,0,W,H),mask)
im.resize((1080,324),Image.Resampling.LANCZOS).save(out/'prism_banner.webp',quality=96)

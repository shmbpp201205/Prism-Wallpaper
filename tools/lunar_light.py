"""Build the moon-relative optical passes in units of lunar radius (R)."""
from pathlib import Path
import numpy as np
from PIL import Image
assets = Path(__file__).resolve().parents[1]/'app/assets/prism'
R=1200
x=(np.arange(2*R,dtype='f')+.5)/R-1
y=(np.arange(R,dtype='f')[:,None]+.5)/R+.5
r=np.hypot(x,y);t=np.arctan2(x,y);h=r-1
rng=np.random.default_rng(111)
def gauss(n):return np.exp(-n*n)
def rgb(v,c):return v[...,None]*np.array(c,dtype='f')
def export(name,v):
    mask=np.clip((1-abs(x))*7,0,1)*np.clip((.5-abs(y-1))*14,0,1)
    image=Image.fromarray(np.uint8(np.clip(255*v*mask[...,None]+.5,0,255)))
    if name!="lunarLines":image=image.resize((R,R//2),Image.Resampling.LANCZOS)
    image.save(assets/(name+'.png'))
# Broad scattering, thin glints and the central solar disc are independent.
fan=0;streak=0
for sign in [-1,1]:
    for center,width,length in [(.255,.032,.14),(.368,.046,.19),(.49,.063,.21),(.61,.028,.16),(.74,.053,.18)]:
        center+=rng.uniform(-.026,.026)
        angle=t-center*sign
        fan+=gauss(angle/width)*gauss(h/length)*rng.uniform(.45,.83)
        for j in range(4):
            offset=rng.uniform(-width,width);w=rng.uniform(.0009,.003) if j else rng.uniform(.006,.017)
            end=rng.uniform(.105,.315)
            q=angle-offset
            streak+=(gauss(q/w)+.2*gauss(q/(5*w)))*gauss(h/end)*np.clip((end*1.35-h)*12,0,1)*rng.uniform(.4,.88)
    for v in [.121,.176,.298,.415,.545,.72]:
        streak+=gauss((t-sign*v)/.0011)*gauss(h/.196)*.58
sides=gauss((abs(t)-.43)/.34)
export('lunarFan',rgb(fan,(.51,.79,.97))+rgb(sides*gauss(h/.185),(.14,.31,.52))+rgb(gauss(h/.023),(.34,.49,.55)))
export('lunarLines',rgb(streak,(.58,.74,.84)))
export('lunarBloom',rgb(gauss(x/.36)*gauss((y-1.078)/.184),(.425,.28,.20))+rgb(gauss(x/.185)*gauss((y-1.024)/.16),(.59,.70,.79))+rgb(gauss(h/.036)*gauss(t/.57),(.3,.51,.71)))
export('lunarFlare',rgb(gauss(x/.44)*gauss((y-1.088)/.015),(.40,.405,.44))+rgb(gauss(x/.146)*gauss((y-1.068)/.087),(.49,.50,.55)))
# The moving sunrise and highlight have their own tight bounds so scaling the
# glint doesn't scale the surface or the background beams. Black = no emission.
def lens(name,w,h,paint):
    x=np.linspace(-1,1,w,dtype='f');y=np.linspace(-1,1,h,dtype='f')[:,None]
    fade=np.clip((1-abs(x))*9,0,1)*np.clip((1-abs(y))*9,0,1)
    Image.fromarray(np.uint8(np.clip(255*paint(x,y)*fade[...,None]+.5,0,255))).save(assets/('lunar'+name+'.png'))
def sunrise(x,y):
    d=x*x+y*y
    return (rgb(gauss(x/.53)*gauss(y/.56),(.55,.30,.19))+
            rgb(np.exp(-d*22),(.96,.94,.9))+rgb(np.exp(-d*95),(.9,.93,1))+
            rgb(gauss(y/.044)*gauss(x/.76),(.19,.125,.10)))
def horizontal(x,y):
    return (rgb(gauss(y/.105)*gauss(x/.69),(.57,.67,1))+
            rgb(gauss(y/.35)*gauss(x/.34),(.97,.96,1))+
            rgb(gauss(y/.79)*gauss(x/.22),(.99,.85,.65)))
def ghosts(x,y):
    return (rgb(gauss(x/.29)*gauss((y+.4)/.24),(.22,.136,.108))+
            rgb(gauss(x/.072)*gauss((y-.11)/.088),(.27,.19,.143))+
            rgb(gauss(x/.035)*gauss((y-.39)/.047),(.25,.13,.09))+
            rgb(gauss(x/.021)*gauss((y+.04)/.35),(.064,.052,.041)))
lens('Sun',640,640,sunrise)
lens('Pulse',1280,320,horizontal)
lens('Ghosts',512,400,ghosts)
# Day unlock: modulate exposure in the lit parts, retaining dark ink contours.
def dawn(x,y):
    return rgb(gauss(x/.76)*gauss(y/.68),(1,.92,.855))+rgb(gauss((x-.27)/.4)*gauss((y+.2)/.37),(.42,.39,.61))
lens('Dawn',768,1024,dawn)

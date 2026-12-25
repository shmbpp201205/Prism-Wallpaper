"""Drawing notation for the Photoshop master.

All artwork is authored as cubic outlines, variable-width pen strokes,
colours and gradients. Only numerical paint instructions go to Photoshop.
The exported transparent layers are used by the Cubism rig and the PSD.
"""
import os,math,json,re,subprocess
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageChops,ImageFilter,ImageDraw
from svgpathtools import parse_path,Line,QuadraticBezier,CubicBezier,Arc
import aggdraw
root=Path(__file__).resolve().parents[1]
os.chdir(root)
todo=root/'work/ps'
art=root/'art/painted'
srcdir=root/'art/paths'
for d in [todo,art,srcdir,root/'work/checks',root/'art/PSD']:d.mkdir(parents=True,exist_ok=True)
S=4
def el(cx,cy,rx,ry,angle=0):
    a=np.deg2rad(angle)
    ans=[]
    k=0.55228475
    for i,(u,v) in enumerate([(1,0),(1,k),(k,1),(0,1),(-k,1),(-1,k),(-1,0),(-1,-k),(-k,-1),(0,-1),(k,-1),(1,-k),(1,0)]):
        x=cx+rx*u*math.cos(a)-ry*v*math.sin(a)
        y=cy+rx*u*math.sin(a)+ry*v*math.cos(a)
        ans.append(('M' if i==0 else 'C' if i%3==1 else '')+f'{x:.5f} {y:.5f}')
    return ' '.join(ans)+'Z'

def colors(t):
    if isinstance(t,str):t=t.split()
    if isinstance(t[0],str):t=[(k,v) for k,v in zip(np.linspace(0,1,len(t)),t)]
    return [[round(float(v[0]),5),v[1].lstrip('#'),v[2] if len(v)>2 else 1] for v in t]

def G(x1,y1,x2,y2,t):return ['lin',x1,y1,x2,y2,colors(t)]
def R(x,y,r,t):return ['rad',x,y,x+r,y,colors(t)]
def D(x,y,r,col,alpha=1):return R(x,y,r,[(0,col,alpha),(.48,col,alpha*.5),(1,col,0)])

def cubic_points(s):
    # Explicitly handle two-segment closed curved regions.
    contour=[]
    for seg in s:
        if isinstance(seg,Line):
            l,r=seg.start,seg.end
        elif isinstance(seg,QuadraticBezier):
            l,r=seg.start/3+seg.control*(2/3),seg.end/3+seg.control*(2/3)
        elif isinstance(seg,CubicBezier):l,r=seg.control1,seg.control2
        else:raise ValueError(seg)
        if not contour: contour.append([seg.start,seg.start,l])
        else:contour[-1][2]=l
        contour.append([seg.end,r,seg.end])
    if len(contour)>1 and abs(contour[-1][0]-contour[0][0])<0.0001:
        contour[0][1]=contour.pop()[1]
    return contour

def pen_shape(s,w,tip):
    points=[]
    for seg in s:
        xs=np.linspace(0,1,max(4,min(500,math.ceil(seg.length()/1.1)))+1)
        sample=[seg.point(t) for t in xs]
        if not points:points.append(sample[0])
        points.extend(p for p in sample[1:] if abs(points[-1]-p)>0.001)
    v=np.array(points,complex)
    delta=np.abs(np.diff(v))
    u=np.r_[0,np.cumsum(delta)]/np.sum(delta)
    if isinstance(w,(tuple,list)):wid=np.interp(u,np.linspace(0,1,len(w)),w)
    else:wid=w*(1-tip+tip*np.power(np.sin(np.pi*u).clip(0,1),.68))
    normal=np.gradient(v)
    normal=normal*1j/np.maximum(np.abs(normal),.0001)
    a=v-.5*wid*normal
    b=v+.5*wid*normal
    loop=np.concatenate((a,b[::-1]))
    samples=np.stack([loop.real,loop.imag],1).astype('float32')
    samples=cv2.approxPolyDP(samples,.057,True).reshape(-1,2)
    return [[complex(a,b)] for a,b in samples]

def shapes(d,w=None,tip=.72):
    if isinstance(d,(tuple,list)):
        return [v for i in d for v in shapes(i,w,tip)]
    if not d.startswith('M'):d='M '+d+'Z'
    if w is not None:d=d.replace('Z','')
    out=[]
    for sub in parse_path(d).continuous_subpaths():
        if len(sub)==0: continue
        result=pen_shape(sub,w,tip) if w is not None else cubic_points(sub)
        if len(result)>=2:out.append(result)
    return out

def box_path(x,y,u,v):return f'M{x} {y}L{u} {y} {u} {v} {x} {v}Z'

class Plate:
    def __init__(self,id,part,z,box,mode,**metadata):
        self.id,self.box,self.part,self.mode,self.z=id,list(box),part,mode,z
        self.info=dict(name=id,part=part,z=z,box=box,mode=mode,**metadata)
        self.x,self.y,self.x1,self.y1=box
        self.w=(self.x1-self.x)*S
        self.h=(self.y1-self.y)*S
        self.ops=[]
        self.transform=None
    def pt(self,p):
        x,y=p.real,p.imag
        if self.transform is not None:x,y=self.transform(x,y)
        return [round(float((x-self.x)*S),2),round(float((y-self.y)*S),2)]
    def fill(self,path,col,op=1,soft=0,width=None,tip=.72):
        points=shapes(path,width,tip)
        if not points:raise ValueError('No area for '+str(path))
        vec=[[sum([self.pt(p) for p in vertex],[]) for vertex in sub] for sub in points]
        if isinstance(col,list):paint=[col[0],*self.pt(complex(col[1],col[2])),*self.pt(complex(col[3],col[4])),col[5]]
        elif col is None:paint=None
        else:
            paint=col.lstrip('#')
            assert re.fullmatch('[a-fA-F0-9]{6}',paint),paint
        self.ops.append(['fill' if col else 'erase',vec,paint,op,round(S*soft,2)])
        return self
    f=fill
    def stroke(self,p,c,w=.88,op=1,soft=0,tip=.72):return self.fill(p,c,op,soft,w,tip)
    l=stroke
    def clip(self,on=True):
        self.ops.append(['lock',on])
        return self
    def grain(self,amount=.52):
        self.ops.append(['grain',amount])
        return self
    def wash(self,x,y,rx,ry,c,op=.3,rot=0,f=.46):
        return self.fill(el(x,y,rx,ry,rot),c,op,min(rx,ry)*f)
    def light(self,x,y,r,c,op=.6):
        return self.fill(box_path(x-r,y-r,x+r,y+r),D(x,y,r,c,op))
    def star(self,x,y,w,h,c,op=1,angle=0):
        def q(i,j):
            a=math.radians(angle)
            return f'{x+i*w*math.cos(a)-j*h*math.sin(a):.4f} {y+i*w*math.sin(a)+j*h*math.cos(a):.4f} '
        return self.f('M'+q(-1,0)+'Q'+q(-.09,-.07)+q(0,-1)+q(.09,-.07)+q(1,0)+q(.09,.07)+q(0,1)+q(-.09,.07)+q(-1,0)+'Z',c,op)
    def defn(self):
        return dict(id=self.id,w=self.w,h=self.h,ops=self.ops,info=self.info)
    def preview(self):
        # Fast paint study only, never used in the delivered atlas.
        layer=Image.new('RGBA',(self.w,self.h))
        locked=False
        for op in self.ops:
            if op[0]=='lock':
                locked=op[1]
                continue
            if op[0]=='grain': continue
            paths,fill,alpha,soft=op[1:]
            vs=[v[k:k+2] for path in paths for v in path for k in range(0,len(v),2)]
            pad=4+3*soft
            xs=[p[0] for p in vs]
            ys=[p[1] for p in vs]
            x0=max(0,math.floor(min(xs)-pad));y0=max(0,math.floor(min(ys)-pad))
            u=min(self.w,math.ceil(max(xs)+pad));v=min(self.h,math.ceil(max(ys)+pad))
            if u<=x0 or v<=y0: continue
            mask=Image.new('L',(u-x0,v-y0))
            a=aggdraw.Draw(mask)
            for path in paths:
                w=aggdraw.Path()
                w.moveto(path[0][0]-x0,path[0][1]-y0)
                prev=path[0]
                for cur in path[1:]+[path[0]]:
                    if len(prev)>2:
                        w.curveto(prev[4]-x0,prev[5]-y0,cur[2]-x0,cur[3]-y0,cur[0]-x0,cur[1]-y0)
                    else:w.lineto(cur[0]-x0,cur[1]-y0)
                    prev=cur
                w.close()
                a.path(w,None,aggdraw.Brush('white'))
            a.flush()
            if soft:mask=mask.filter(ImageFilter.GaussianBlur(soft*.62))
            if alpha!=1:mask=mask.point(lambda n:n*alpha)
            if not fill:
                local=layer.crop((x0,y0,u,v))
                local.putalpha(ImageChops.multiply(local.getchannel('A'),ImageChops.invert(mask)))
                layer.paste(local,(x0,y0))
                continue
            if isinstance(fill,str): ink=Image.new('RGBA',mask.size,'#'+fill)
            else:
                kind,x,y,k,j,pal=fill
                xx,yy=np.arange(x0,u,dtype=np.float32)[None,:]-x,np.arange(y0,v,dtype=np.float32)[:,None]-y
                den=(k-x)**2+(j-y)**2
                if kind=='lin':q=(xx*(k-x)+yy*(j-y))/den
                else:q=np.sqrt((xx*xx+yy*yy)/den)
                vec=np.clip(q*1023,0,1023).astype(np.int32)
                xp=[v[0] for v in pal]
                rgba=np.array([list(bytes.fromhex(c))+[int(t*255)] for _,c,t in pal])
                lookup=np.stack([np.interp(np.linspace(0,1,1024),xp,col) for col in rgba.T],1).round().astype(np.uint8)
                ink=Image.fromarray(lookup[vec])
                mask=ImageChops.multiply(mask,ink.getchannel('A'))
            ink.putalpha(mask)
            if locked:
                old=layer.crop((x0,y0,u,v))
                m=old.getchannel('A')
                old.paste(ink,mask=mask)
                old.putalpha(m)
                layer.paste(old,(x0,y0))
            else:layer.alpha_composite(ink,(x0,y0))
        return layer

def rgba_preview(group,box,out,scale=1,bg='#181431',actual=False,include=()):
    ox,oy,u,v=box
    canvas=Image.new('RGBA',((u-ox)*S,(v-oy)*S),bg)
    masks={}
    for p in sorted(group,key=lambda a:a.z):
        if p.info.get('hidden') and p.id not in include:continue
        img=Image.open(art/(p.id+'.png')).convert('RGBA') if actual else p.preview()
        if p.mode=='white':masks[p.id]=(img.getchannel('A'),p.x,p.y)
        if 'mask' in p.info:
            mask,x,y=masks[p.info['mask']]
            u0=(p.x-x)*S;v0=(p.y-y)*S
            img.putalpha(ImageChops.multiply(img.getchannel('A'),mask.crop((u0,v0,u0+img.width,v0+img.height))))
        canvas.alpha_composite(img,((p.x-ox)*S,(p.y-oy)*S))
    if scale!=S:canvas=canvas.resize((int((u-ox)*scale),int((v-oy)*scale)),Image.Resampling.LANCZOS)
    canvas.convert('RGB').save('work/checks/'+out+'.png')
    return canvas

def save_job(group,title,only=None):
    items=[]
    for p in group:
        d=p.defn()
        if only and p.id not in only:continue
        (srcdir/(p.id+'.json')).write_text(json.dumps(d,separators=(',',':')),encoding='utf-8')
        items.append(d)
    path=todo/(title+'.jsxinc')
    path.write_text('('+json.dumps(dict(title=title,items=items),ensure_ascii=True,separators=(',',':'))+');',encoding='utf-8')
    print(title,len(items),'plates',sum(len(p['ops']) for p in items),'paths',flush=True)

def ps(title,entry='render'):
    subprocess.run(['powershell.exe','-NoProfile','-File',str(root/'tools/ps/run.ps1'),'-Job',title,'-Entry',entry],check=True)

if __name__=='__main__':
    p=Plate('BrushTest','Test',1,(0,0,128,100),'test')
    p.f(el(55,50,45,38,-30),G(28,18,87,83,'e5d0ba c4829f 623988 1a1e48'))
    p.clip().wash(28,38,21,5,'ffe6ea',.84,-35,.66)
    p.f('M 12 49 C 38 55 42 39 61 19 Q 46 58 22 92 Z','381348',.58)
    p.l('M 4 25 Q 35 73 60 14','110b26',2.5).clip(False)
    p.light(89,52,35,'ffe1dc',.83)
    p.star(89,52,11,26,'fff9fd',1,27)
    save_job([p],'test')
    rgba_preview([p],p.box,'paint_trial',4)

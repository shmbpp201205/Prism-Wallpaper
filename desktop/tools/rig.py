"""Prism. Parameter keyforms built directly from the individual PS plates.

In model space each eye has its own sclera clip, a sliding upper lash, a
moving waterline and an additional relaxed lash for the closed drawing.
The head, contact points on the hands, and hems have different pivots.
"""
from pathlib import Path
import sys,math,json,base64,time
import numpy as np
import cv2
from PIL import Image
from plates import root,getplates
from atlas import geometry,model
sys.path.insert(0,str(root/'tools/vendor'))
from autorig.build import RigBuilder,ArtMeshSpec
from autorig.mesh import Mesh

scale=600
ox=1024
oy=490
cos=math.cos(math.radians(20));sin=math.sin(math.radians(20))
clip=np.clip
def smooth(x):
    t=clip(x,0,1)
    return t*t*(3-2*t)
def ramp(x,a,b): return smooth((x-a)/(b-a))
def norm(x,y):return np.column_stack([(x-ox)/scale,(oy-y)/scale]).astype(np.float32)
def ellipse(x,y,a,b):return np.exp(-((x/a)**2+(y/b)**2)*1.18)
def local(x,y):return (x-1390)*cos-(y-300)*sin,(y-300)*cos+(x-1390)*sin
def world(x,y):return x*cos+y*sin+1390,y*cos-x*sin+300

parameters={
    # key values, default, Chinese label
    'AngleX':([-30,30],0,'头部左右'),
    'AngleY':([-30,30],0,'头部俯仰'),
    'AngleZ':([-30,30],0,'侧倾'),
    'Breath':([0,1],.5,'呼吸'),
    'EyeLOpen':([0,.046,.115,1,1.18],1,'左眼开合'),
    'EyeROpen':([0,.046,.115,1,1.18],1,'右眼开合'),
    'EyeBallX':([-1,1],0,'视线左右'),
    'EyeBallY':([-1,1],0,'视线上下'),
    'EyeSmile':([0,1],0,'笑眼'),
    'BrowLY':([-1,1],0,'左眉高低'),
    'BrowRY':([-1,1],0,'右眉高低'),
    'BrowForm':([-1,1],0,'眉形'),
    'MouthOpenY':([0,1],.62,'张嘴'),
    'MouthForm':([0,.52,1],0,'微笑'),
    'Cheek':([0,1],0,'脸颊红晕'),
    'EyeStars':([0,1],0,'星光'),
    'EyeWet':([0,1],0,'眼角微光'),
    'TwinPearl':([-1,1],0,'浅发根部'),
    'PearlTip':([-1,1],0,'浅发末梢'),
    'TwinInk':([-1,1],0,'深发根部'),
    'InkTip':([-1,1],0,'深发末梢'),
    'Fringe':([-1,1],0,'刘海'),
    'Cap':([-1,1],0,'头巾'),
    'Sleeve':([-1,1],0,'捧珠'),
    'Skirt':([-1,1],0,'裙摆'),
    'Ribbon':([-1,1],0,'蝴蝶结'),
    'Glint':([0,1],.61,'晶体反光')
}
poses=[
    ('Still','初见',{}),
    ('Bloom','浅笑',dict(EyeLOpen=.83,EyeROpen=.84,EyeSmile=.88,BrowLY=.29,BrowRY=.27,Cheek=.58,MouthForm=1,MouthOpenY=.13,AngleZ=-5)),
    ('Wink','俏皮',dict(EyeROpen=0,EyeLOpen=1.07,EyeSmile=.98,BrowLY=.55,BrowRY=-.09,BrowForm=.29,Cheek=.71,EyeStars=.61,MouthForm=.99,MouthOpenY=.16,AngleZ=14)),
    ('Wonder','星眸',dict(EyeLOpen=1.15,EyeROpen=1.16,BrowLY=.81,BrowRY=.85,BrowForm=.1,EyeStars=1,EyeBallY=.18,MouthOpenY=.96,Cheek=.26,AngleY=8)),
    ('Bashful','羞怯',dict(EyeLOpen=.68,EyeROpen=.71,EyeBallX=-.63,EyeBallY=-.47,BrowLY=-.13,BrowRY=-.06,BrowForm=-.78,EyeWet=.85,MouthForm=.66,MouthOpenY=.4,Cheek=1,AngleZ=6,AngleY=-13)),
    ('Reverie','安眠',dict(EyeLOpen=0,EyeROpen=0,EyeSmile=.04,BrowLY=-.64,BrowRY=-.62,BrowForm=-.21,MouthForm=.79,MouthOpenY=.15,Cheek=.19,AngleY=-13,AngleZ=8))
]
face_modes={'head','cheek','temple','fringe','pins','cowlick','cap','ribbon','butterfly','crown','fringeGlow',
            'blush','lip','smile','white','iris','shine','wonder','lower','upper','brow','restLid','tear'}
eye_modes={'white','iris','shine','wonder','lower','upper','brow','restLid'}
grip_modes={'handR','handL','glass','fire','glint','cuffR','cuffL','ruby','sleeveR','sleeveL'}
pearl_modes={'pearl','mist','filament','loop','braid'}
ink_modes={'ink','inkBack','inkTip','inkCurl'}

def bindings(p):
    m=p.mode
    side=p.info.get('side','')
    if m in face_modes:
        k=['AngleX','AngleY','AngleZ','Breath']
    elif m in pearl_modes:
        k=['AngleX','AngleY','AngleZ','Breath','TwinPearl','PearlTip']
    elif m in ink_modes:
        k=['AngleX','AngleY','AngleZ','Breath','TwinInk','InkTip']
    elif m in grip_modes:k=['Breath','AngleX','AngleY','Sleeve']
    elif m in ('train','lining','lap','pleat','fold','foldEdge','lace'):
        k=['Skirt','Breath']
    elif m in ('bow','bowTip','laceTip','flounce','cape'):
        k=['AngleX','Breath','Skirt','Ribbon']
    elif m in ('neck','body','shoulderL','shoulderR'):
        k=['AngleX','Breath','AngleY','Sleeve']
        if m.startswith('shoulder'):k+=['Ribbon']
    else:raise KeyError(m)
    if m in ('white','upper','lower','restLid'):k+=['Eye'+side+'Open','EyeSmile']
    if m in ('iris','shine','wonder'):k+=['EyeBallX','EyeBallY']
    if m in ('wonder','shine'):k+=['EyeStars']
    if m=='brow':k+=['Brow'+side+'Y','BrowForm']
    if m=='blush':k+=['Cheek']
    if m=='tear':k+=['EyeWet']
    if m in ('lip','smile'):k+=['MouthOpenY','MouthForm']
    if m in ('cheek','temple','fringe','pins','cowlick','fringeGlow'):k+=['Fringe']
    if m in ('cap','butterfly','ribbon'):k+=['Cap']
    if m in ('glint','fire'):k+=['Glint']
    return k

def tri_grid(p,r):
    """Use a regular topology inside a sparse alpha contour.
    The vertex density varies by painted part. Pixels outside the alpha
    envelope are omitted except for the 1px edge required for antialiasing."""
    mode=p.mode
    steps={'train':48,'lining':39,'lap':47,'lace':29,'pleat':33,'fold':24,'foldEdge':21,'laceTip':15,
           'neck':19,'body':19,'cap':23,'head':13,'fringe':12,'cheek':10,'temple':11,'pins':13,
           'cowlick':8,'handL':11,'handR':11,'glass':14,'bow':13,'bowTip':11,'lip':3.5,'smile':4,
           'white':2.35,'upper':2.18,'lower':2.8,'restLid':2.6,'iris':6,'wonder':5,'brow':4.5,
           'filament':13,'pearl':17,'mist':18,'loop':13,'braid':14,'inkTip':14,'inkCurl':10,'ink':17,'inkBack':15}
    step=steps.get(mode,19)
    w,h=r['size']
    nx=max(3,math.ceil(w/(step*4)))
    ny=max(3,math.ceil(h/(step*4)))
    uu=np.linspace(0,w,nx+1); vv=np.linspace(0,h,ny+1)
    x,y=np.meshgrid(uu,vv)
    grid=np.arange(x.size).reshape(x.shape)
    mask=np.asarray(Image.open(p.image).getchannel('A').crop(tuple(r['crop'])))
    mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
    cell=np.maximum.reduceat(np.maximum.reduceat(mask,np.floor(vv[:-1]).astype(int),axis=0),np.floor(uu[:-1]).astype(int),axis=1)
    ii,jj=np.nonzero(cell>0)
    a=grid[ii,jj]; b=a+1;c=a+nx+1;d=c+1
    even=((ii+jj)%2==0)[:,None]
    faces=np.where(even,np.stack([a,c,b,b,c,d],axis=-1),np.stack([a,c,d,a,d,b],axis=-1)).ravel()
    used,ix=np.unique(faces,return_inverse=True)
    sx=x.ravel()[used];sy=y.ravel()[used]
    px=sx/4+r['pos'][0];py=sy/4+r['pos'][1]
    uv=np.column_stack([(r['uv'][0]+sx)/4096,1-(r['uv'][1]+sy)/4096]).astype(np.float32)
    return Mesh(norm(px,py),uv,ix.astype(np.uint16).ravel()),px,py

def warp(p,rx,ry,t):
    m=p.mode
    x=rx.copy();y=ry.copy()
    a=t.get('AngleX',0)/30; b=t.get('AngleY',0)/30; c=t.get('AngleZ',0)/30
    h=t.get('Breath',.5)-.5
    op=1.
    # Eye and mouth keyforms are sculpted in the inclined facial coordinates.
    if m in eye_modes or m in ['lip','smile','tear']:
        u,v=local(x,y)
        side=p.info.get('side','')
        center=51 if side=='L' else -55
        span=30 if side=='L' else 26
        z=(u-center)/span
        smile=t.get('EyeSmile',0)
        opened=t.get('Eye'+side+'Open',1)
        if m in ('iris','shine','wonder'):
            gain={'shine':.76,'wonder':.87,'iris':1}[m]
            u+=gain*t.get('EyeBallX',0)*5.65
            v-=gain*t.get('EyeBallY',0)*4.24
            if m=='shine':op=.84+.16*t['EyeStars']
            if m=='wonder':op=t['EyeStars']
        elif m=='brow':
            alt=t['Brow'+side+'Y']
            v+=-alt*5.55+(1 if side=='L' else -1)*(-t['BrowForm']*z)*5.25
            v-=alt*.81*(1-z*z)
            u+=alt*.68
        elif m in ('lip','smile'):
            f=t['MouthForm'];q=t['MouthOpenY']
            if m=='smile':
                op=ramp(f,.14,.8)
                v-=5.5*f+2.2*(1-q)
                u=-5+(u+5)*(1+.11*f)
            else:
                op=1-ramp(f,.0,.52)
                v=59+(v-59)*(.35+q*1.04)*(1-.74*f)-q*.75-f*5
                u=-4+(u+4)*(.74+.4*q)
        elif m=='tear':
            op=t['EyeWet']
        else:
            # Tangent continuation keeps the first derivative continuous at
            # each canthus, even for the transparent padding around the eye.
            z2=np.where(np.abs(z)<1,z*z,2*np.abs(z)-1)
            basal=15.4-5.6*z2
            happy=smile*(-13.2+15.7*z2)
            meet=basal+happy
            if side=='L':
                knots=[-1.08,-.94,-.73,-.46,-.19,.1,.4,.66,.91,1.1]
                heights=[-11,-12,-15,-18.8,-21,-20.5,-18.7,-15.9,-11,-5]
                floor=[11,17,20,22.9,23,23.5,22.8,20,13,6]
            else:
                knots=[-1.1,-.87,-.66,-.34,-.07,.17,.44,.7,.9,1.1]
                heights=[-9,-15,-19.8,-23,-22.4,-20.5,-16.5,-11,-4,2]
                floor=[-5,9,14.5,19.1,19.5,20.4,22,22.5,20,18]
            near=np.interp(z,knots,heights)
            far=np.interp(z,knots,floor)
            if m=='white':
                v=meet+max(.064,opened)*(v-meet)
                op=ramp(opened,.046,.115)
            if m=='upper':
                # Curl the tips into the closing lid instead of shearing the
                # inner corner into a vertical line at the end of a blink.
                pinch=(1-opened)*ramp(np.abs(z),.66,1.04)*.44
                v+=(1-opened)*(meet-near)-pinch*(v-near)
                op=min(1.,(opened/.115)**1.42)
            if m=='lower':
                v+=(1-opened)*(meet-far)
                op=min(1.,opened*2.7)
            if m=='restLid':
                v+=happy+min(opened,.115)*(near-meet)-.49*ramp(opened,0,.046)
                op=1-ramp(opened,.046,.115)
        x,y=world(u,v)
    if m=='blush':op=t['Cheek']
    if m in face_modes or m in pearl_modes|ink_modes:
        # Angular change about the base of the skull. The nose moves slightly
        # farther than the far cheek; the base of the collar remains fixed.
        k=np.ones_like(x)
        if m in pearl_modes:k=.41+.59*ramp(x,907,1285)
        elif m in ink_modes:k=1-.48*ramp(x,1510,1797)
        qx=x-1417; qy=y-389
        turn=(.034*c-.004*a)*k
        xt=x-turn*qy;yt=y+turn*qx
        zf=ellipse(x-1382,y-316,135,126)
        if m in pearl_modes|ink_modes or m in ('cap','ribbon','butterfly'):zf*=.3
        x=xt+(5.4*a+1.5*b+2.5*h)*k+3.3*a*zf
        y=yt+(-4.3*b-.8*a-6.4*h)*k-2.0*b*zf
        if m in ('temple','cheek','fringe','fringeGlow','pins','cowlick'):
            f=t['Fringe']
            gain=ramp(ry,158,301)
            if m=='cowlick':gain=(1-ramp(ry,94,153))*1.73
            if m=='cheek':gain=ramp(ry,240,380)*1.4
            if m=='pins':gain*=.49
            x+=f*gain*2.62
            y+=f*gain*(.48+(rx-1400)*.005)
        if m in ('cap','ribbon','butterfly'):
            q=t['Cap']*(.16+.84*ramp(rx,1410,1738))
            x+=q*3.6*(1-ramp(ry,0,280));y+=q*6.85
            if m=='butterfly':y+=q*(ry-151)*.067
        if m in pearl_modes:
            weight=ramp(rx,1310,852); wind=t['TwinPearl'];end=t['PearlTip']
            phase={'pearl':.15,'filament':1.24,'mist':-.2,'braid':.75,'loop':-.51}[m]
            factor={'pearl':1,'filament':1.24,'mist':.91,'braid':1.26,'loop':1.16}[m]
            q=(rx-1100)/229+phase
            dy=(np.cos(.82*q)*wind*12.3+np.sin(.81*q)*end*11.1+end*4.2)
            dx=wind*(ry-348)*.022+end*7.5*np.cos(1.11*q)
            if m=='braid':
                weight=ramp(rx,1294,1041)
                dy+=end*3.95*ramp(ry,444,581)
            x+=weight*factor*dx
            y+=weight*factor*dy
        if m in ink_modes:
            u=ramp(rx,1488,1753)*.62+ramp(ry,300,552)*.38
            wind=t['TwinInk'];tip=t['InkTip']
            x+=u*(5.17*wind+tip*(ry-318)*.033)
            y+=u*(8.6*wind+tip*6.25*np.sin((rx-1603)/88))
            if m in ('inkTip','inkBack'):
                y+=ramp(rx,1548,1800)*tip*(5.75 if m=='inkTip' else -4)
    elif m in grip_modes:
        grip=t['Sleeve']
        f=np.ones_like(x)
        if m in ('sleeveR','sleeveL'):f=1-.84*ramp(ry,559,703)
        if m=='ruby':f*=.75
        x+=f*(2.9*a+1.1*b+2.7*h+1.21*grip)
        y+=f*(-3*b-.64*a-6.61*h-4.3*grip)
        if m=='glint':
            op=.23+.70*t['Glint']
            x+=(t['Glint']-.5)*1.82
            y+=(t['Glint']-.5)*1.06
        if m=='fire':op=.38+.59*t['Glint']
    else:
        # The torso breathes around the diaphragm. Weight falls off to zero
        # over the lap, and the lower frame is completely stable.
        k=1-ramp(ry,412,840)
        x+=(a*2.78+b*1.18+h*(2.55+(rx-1389)*.016))*k
        y+=(-h*9.5-b*2.5-a)*k
        wind=t.get('Skirt',0)
        loop=t.get('Ribbon',0)
        if m in ('neck','shoulderL','shoulderR','body'):
            x+=t['Sleeve']*k*.53
            y-=t['Sleeve']*k*1.74
            if m.startswith('shoulder'):
                x+=loop*ramp(np.abs(rx-1390),110,245)*1.35
                y+=loop*1.64
        if m in ('flounce','bow','bowTip','cape','laceTip'):
            f=.26+.74*ramp(ry,755,1010)
            x+=f*(4.3*wind+.93*loop)
            y+=f*(wind*1.73-.43*loop)
            if m in ('bow','bowTip'):
                x+=loop*(ry-780)*.024
                y-=loop*(rx-1400)*.034
            if m=='cape':
                x+=loop*5.46*ramp(rx,1490,1715)
                y+=loop*2.96*ramp(rx,1500,1690)
        if m in ('train','lining','lace','lap','pleat','fold','foldEdge'):
            f=ramp(rx,1024,444)
            fac=1-ramp(ry,933,1082)
            x+=wind*2.94*f
            y+=wind*(2.21+f*4.81)*fac*np.cos((rx-710)/173)
    return norm(x,y),float(op)

def cdi(group,parts):
    meta={"Version":3,"Parameters":[],"ParameterGroups":[],"Parts":[]}
    for key,(_,_,label) in parameters.items():meta['Parameters'].append(dict(Id='Param'+key,GroupId='',Name=label))
    for part in parts:meta['Parts'].append(dict(Id='Part'+part,Name=part))
    write('Prism.cdi3.json',meta)
def write(name,obj):
    f=model/name
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')

def extra(g,parts,tex):
    cdi(g,parts)
    expressions=[]
    for eng,ch,values in poses:
        name='expressions/'+eng+'.exp3.json'
        d=dict(Type='Live2D Expression',FadeInTime=.32,FadeOutTime=.26,Parameters=[])
        for k in ('EyeLOpen','EyeROpen','EyeSmile','BrowLY','BrowRY','BrowForm','MouthForm','MouthOpenY','Cheek','EyeStars','EyeWet'):
            d['Parameters'].append(dict(Id='Param'+k,Value=values.get(k,parameters[k][1]),Blend='Overwrite'))
        for k in ('AngleY','AngleZ','EyeBallX','EyeBallY'):
            if k in values:d['Parameters'].append(dict(Id='Param'+k,Value=values[k],Blend='Add'))
        write(name,d)
        expressions.append(dict(Name=eng,File=name))
    # Ready-to-play motion for other Cubism hosts. The desktop uses its own
    # non-looping physical controllers and spontaneous blinks.
    duration=16
    curves=[]
    def motion(k,values):
        flat=[values[0][0],values[0][1]]
        for (a,b),(c,d) in zip(values,values[1:]):flat+=[1,round(a+(c-a)/3,5),b,round(c-(c-a)/3,5),d,c,d]
        curves.append(dict(Target='Parameter',Id='Param'+k,Segments=flat))
    for k,n,phase,amp in [('AngleX',2,1,5),('AngleY',3,2,4),('AngleZ',2,-1,4),('Breath',4,0,.45),
                           ('TwinPearl',3,.4,.67),('PearlTip',3,-.65,.76),('TwinInk',3,-.43,.71),('InkTip',3,-1.31,.63),
                           ('Cap',3,-.95,.38),('Skirt',2,-.38,.44),('Fringe',4,.62,.48),('Sleeve',4,-.56,.44),('Ribbon',3,.75,.54),('Glint',7,-.5,.33)]:
        times=np.linspace(0,duration,n*4+1)
        motion(k,[(round(float(t),4),round(float(parameters[k][1]+amp*math.sin(t*n*2*math.pi/duration+phase)),4)) for t in times])
    for k in ('EyeLOpen','EyeROpen'):
        motion(k,[(0,1),(2.38,1),(2.46,.01),(2.5,.01),(2.65,1),(7.41,1),(7.49,0),(7.53,0),(7.69,1),(11.96,1),(12.05,.02),(12.1,.02),(12.25,1),(duration,1)])
    count=sum((len(c['Segments'])-2)//7 for c in curves)
    write('motions/Idle.motion3.json',dict(Version=3,Meta=dict(Duration=duration,Fps=60,Loop=True,AreBeziersRestricted=True,CurveCount=len(curves),TotalSegmentCount=count,TotalPointCount=len(curves)+count*3,UserDataCount=0,TotalUserDataSize=0),Curves=curves))
    refs=dict(Moc='Prism.moc3',Textures=[f'Prism.4096/texture_{i:02d}.png' for i in range(tex)],DisplayInfo='Prism.cdi3.json',
              Expressions=expressions,Motions=dict(Idle=[dict(File='motions/Idle.motion3.json',FadeInTime=.5,FadeOutTime=.5)]))
    write('Prism.model3.json',dict(Version=3,FileReferences=refs,Groups=[dict(Target='Parameter',Name='EyeBlink',Ids=['ParamEyeLOpen','ParamEyeROpen']),
                  dict(Target='Parameter',Name='LipSync',Ids=['ParamMouthOpenY'])],HitAreas=[dict(Id='Porcelain',Name='Face')]))
    runtime=dict(labels=[pose[1] for pose in poses],poses=[pose[2] for pose in poses],textures=tex,scale=scale,ox=ox,oy=oy)
    (model/'config.js').write_text('window.PRISM_MODEL='+json.dumps(runtime,ensure_ascii=False)+';\n',encoding='utf8')

def build():
    start=time.monotonic()
    group=getplates()
    meta=json.loads((root/'work/atlas.json').read_text())
    assert meta==geometry(group,save=False),'Atlas data out of sync; run atlas.py'
    b=RigBuilder(8192,4800,2400)
    b.canvas.canvas_width=8192;b.canvas.canvas_height=4800
    b.canvas.origin_x=4096;b.canvas.origin_y=2400
    parts={p:b.add_part('Part'+p) for p in dict.fromkeys(x.part for x in group)}
    ix={k:b.add_param('Param'+k,keys[0],keys[-1],default,keys) for k,(keys,default,_) in parameters.items()}
    def add(p,idx):
        r=meta[p.id]
        mesh,rx,ry=tri_grid(p,r)
        keys=bindings(p)
        opacity={}
        def keyform(cell):
            t={k:parameters[k][0][n] for k,n in zip(keys,cell)}
            new,op=warp(p,rx,ry,t)
            opacity[cell]=op
            return new
        spec=ArtMeshSpec(p.id,mesh,parts[p.part],texture_no=r['tex'],draw_order=idx+320,opacity=lambda cell:opacity[cell],bound_params=[ix[k] for k in keys],deform=keyform)
        b.add_mesh(spec)
    for i,p in enumerate(group):add(p,i)
    m=b.build()
    masks=[];names=[p.id for p in group]
    for i,p in enumerate(group):
        if 'mask' in p.info:
            m['art_mesh_src.mask_off'][i]=len(masks)
            m['art_mesh_src.mask_len'][i]=1
            masks.append(names.index(p.info['mask']))
    m.set_count('masks',len(masks))
    m['mask_src.art_mesh_idx']=masks
    m['art_mesh_src.drawable_flag']=[4]*len(group)
    data=m.to_bytes()
    (model/'Prism.moc3').write_bytes(data)
    (model/'binary.js').write_bytes(b'window.PRISM_BYTES="'+base64.b64encode(data)+b'";\n')
    extra(group,parts,max(v['tex'] for v in meta.values())+1)
    counts={'parts':len(parts),'parameters':len(parameters),'drawables':len(group),'vertices':sum(b.mesh.vertex_count for b in b.meshes),
            'triangles':sum(b.mesh.triangle_count for b in b.meshes),'keyforms':m.get_count('art_mesh_keyforms'),'bytes':len(data),'masks':len(masks)}
    print(json.dumps(counts,indent=1))
    (root/'work/checks/rig.json').write_text(json.dumps(counts,indent=2))
    print('built',time.monotonic()-start)
if __name__=='__main__': build()

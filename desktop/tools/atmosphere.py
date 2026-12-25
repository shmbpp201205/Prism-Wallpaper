"""Glass, cut paper and silk for the scene. Units correspond to the drawing
grid used for the character. Each object is painted on a fresh PS document."""
from pen import *
import random,sys

group=[]
def prop(name,z,w,h,x,y,category):
    p=Plate(name,'Sky',z,(0,0,w,h),'prop',left=x,top=y,category=category)
    group.append(p)
    return p

def poly(vertices):
    return 'M'+' L'.join('%.3f %.3f'%v for v in vertices)+'Z'

def jewel(name,z,left,top,kind):
    p=prop(name,z,230,230,left,top,'05 · Cut crystal')
    color=[
       ['ec8479 e6a295 feeee6 f6cfbe ffb4a5 fff7ee f9d8e9 e7cac9 fffbfd',
        'e68182 f58486 f3b4a1 fcd2ca feddd3 f5bcb7 edb8c0 fff6f4 fdf9f6',
        'f9ceb9 eaa5ac fcf4f7 f3abbf ffdbdc fffaff e692a8 f9acb4 fae9e4'],
       ['444162 242039 787394 655f8b 877895 ab85b1 d3bbdd cdb4d7 eddde5',
        '281939 4c325b 485177 9c71a7 a974be 74a3c5 555086 5a6089 f3a9dd',
        'fff4fa b295ce 7e679f eeaddd 945c99 627e99 fffdfa f8ffff d2e3fb'],
       ['705997 8584b5 9682a5 bfbadf ff9dc2 a28fb2 e1d5ec ffb2d4 cab7d9',
        'a28ec0 8e8ac4 9a7ca7 beb6e2 a6acc9 ede5fb c8daee dcdbf3 f8fafb',
        'f6bfd6 b29abb f7e6f5 8b91cc e9b4c9 878cc4 d2a7dd e9e6fb a7d2df']
    ][kind]
    pal=[x.split() for x in color]
    rand=random.Random(341+kind)
    def ring(n,r,rot,shift,adjust=0):
        temp=[]
        for i in range(n):
            a=i*math.pi*2/n+math.radians(rot)+rand.uniform(-.06,.06)
            rad=r*(1+rand.uniform(-adjust,adjust))
            temp.append((115+shift[0]+rad*math.cos(a),115+shift[1]+rad*math.sin(a)))
        return temp
    outer=ring(17,98,4+kind*8,(0,0),.016)
    mid=ring(12,80,13+kind*8,(2,-4),.093)
    inner=ring(7,48,-3+kind*8,(-3,1),.132)
    rings=[outer,mid,inner]
    p.f(poly(outer),G(97,17,134,211,[('f7a7a3 fff0de fff7e9 ffccd8'),('87779a 2e2a50 755b86 fff4f9'),('cfbce5 9689b1 dad8ec 9689c3')][kind]),[.44,.76,.74][kind])
    faces=[]
    for order,(out,inn) in enumerate(zip(rings,rings[1:])):
        d,e=len(out),len(inn)
        a,b=0,0
        while a<d or b<e:
            if (a+1)/d<(b+1)/e:
                faces.append((order,[out[a%d],inn[b%e],out[(a+1)%d]]))
                a+=1
            else:
                faces.append((order,[out[a%d],inn[b%e],inn[(b+1)%e]]))
                b+=1
    for i in range(len(inner)):
        faces.append((2,[inner[i],inner[(i+1)%len(inner)],(106,124)]))
    edges=set()
    for order,f in faces:
        mx,my=np.mean(f,axis=0)
        band=max(0,min(2,int(my/74)))
        cols=pal[band]
        sat=[.52,.44,.26][order]*rand.uniform(.22,1.6)
        if kind==0 and my<75:sat*=1.36
        if kind==1:sat*=.96
        if 57<my<154 and 60<mx<155:sat*=.69
        c1,c2=rand.choice(cols),rand.choice(cols)
        p.f(poly(f),G(*f[0],*f[1],[c1,c2]),min(1,sat))
        for a,b in zip(f,f[1:]+f[:1]):
            if a[0]>b[0]:a,b=b,a
            edges.add((a,b))
    if kind==0:
        p.f('M32 67 L68 34 L98 20 L132 28 L177 48 L192 81 L143 61 L107 59 L35 104Z',
            G(103,16,80,85,'f77e7e fff0d5 eba492 fff5ed'),.43)
        p.f('M24 144 L65 162 L102 187 L168 173 L196 153 L177 188 L126 205 L79 194Z',G(52,158,137,207,'fff1d2 ffccd9 fff4f4'),.73)
        p.f('M61 40 L80 60 L106 31 L95 21Z','ff7786',.57)
        p.f('M55 52 L64 40 L49 42 L32 62 L35 70Z','ffeaa0',.54)
        p.f('M113 24 L139 22 L161 31 L182 54 L136 42Z','ef627f',.55)
        p.f('M49 58 L135 41 L86 62 L74 88Z','fff9ed',.85)
        p.f('M35 128 L112 138 L145 176 L57 158Z','fffcf6',.42)
        p.f('M62 178 L131 175 L158 196 L95 203Z','ffeee8',.69)
        p.f('M101 165 L150 178 L142 193 L98 203Z','ff6d9c',.28)
        p.f('M188 77 L205 91 L208 109 L186 95Z','d06579',.52)
        p.f('M42 121 L71 95 L98 80 L172 77 L124 98 L82 103Z','fff9ed',.83)
    if kind==1:
        p.f('M29 75 L65 39 L108 23 L169 39 L195 63 L113 47Z',G(64,21,109,80,'d69fdd 948abc fcd9f1'),.53)
        p.f('M41 68 L93 40 L163 61 L194 92 L135 76 L74 101Z','241f45',.46)
        p.f('M24 126 L88 156 L157 152 L193 119 L161 168 L88 183Z',G(33,114,132,170,'e186aa 5b9cc1 f9dff4'),.68)
        p.f('M37 145 L80 164 L141 160 L192 133 L158 187 L99 208 L62 193Z',G(65,142,144,202,'bb88b2 fdf8fb dfc7e1'),.53)
        p.f('M80 198 L138 185 L186 173 L152 201 L111 213Z','fdf4f4',.77)
        p.f('M172 59 L196 63 L205 99 L194 143 L179 151 L191 109Z','dcafeb',.59)
        p.f('M46 82 L95 49 L67 117Z','f4d9e9',.23)
    if kind==2:
        p.f('M42 56 L89 44 L110 20 L147 26 L196 65 L158 49Z','ffe6f2',.68)
        p.f('M135 26 L180 47 L196 66 L202 123 L174 84Z',G(132,44,188,92,'ffd7ee f25ea6 dc8ab2 d1aef4'),.92)
        p.f('M129 44 L170 81 L148 76 L98 94Z','abb8d5',.74)
        p.f('M35 117 L94 64 L118 130 L62 193Z','fae8f7',.67)
        p.f('M141 127 L129 63 L177 95 L182 117Z','d9f6ff',.72)
        p.f('M139 171 L147 110 L188 118 L179 160Z',G(181,121,151,170,'b69fbd 9f6ca1 9186b0'),.92)
        p.f('M177 78 L197 88 L206 144 L187 178Z','756bc3',.75)
    # Delicate metallic seams in reflected light, with fainter internal lines.
    for a,b in sorted(edges):
        d='M %.3f %.3f L%.3f %.3f'%(*a,*b)
        av=(a[1]+b[1])/2
        if rand.random()<.14:continue
        thickness=rand.uniform(.45,1.73)
        opacity=(.95-min(.6,abs(117-av)/170))*rand.uniform(.59,1.69)
        if av<69 or av>163:opacity*=1.48
        if kind==1:opacity*=.47
        if kind==2:opacity*=.77
        p.l(d,'fffdfb' if rand.random()<.87 else 'ffe7f3',thickness,min(.97,opacity),tip=.11)
    p.l(poly(outer),'fffbfe',2.38,.83,tip=.08)
    p.l('M31 89 L56 42 L90 22 L128 17 L160 26','fffaff',2.76,.92)
    p.l('M184 54 Q214 82 211 123 Q208 161 169 190','fffaff',2.59,.83)
    p.l('M34 157 Q70 207 129 210','fffdfd',2.78,.94)
    p.light(54,59,35,'fffafb',.93).light(179,168,31,'fff3f5',.86)
    p.star(55,56,9,15,'fffcfd',.98,16)
    p.star(174,170,7,10,'fffafc',.94,29)

def wing(name,z,left,top,kind):
    p=prop(name,z,116,108,left,top,'06 · Butterflies')
    cold=kind==0
    front=['303059 544678 7575ad a7a6e2','311e45 5a4166 88649c eeafca','495ab1 738fed 9eaef9 f3dff4'][kind]
    back=['532753 876899 c0a8d6 f8f0fa','965777 ec87b1 ffb9ce f1dff8','536acf 7d9de5 b4d6fb fdfdfd'][kind]
    for sign in [-1,1]:
        p.transform=lambda x,y:(58+sign*x,y)
        f=['M.6 64 C.9 51 1 36 15 26 Q30 15 45 8 Q56 3 54 17 C53 26 49 43 35 52 Q22 61 4 64Z',
           'M.6 64 Q0 32 13 18 C17 13 31 8 38 6 Q46 3 48 14 C52 36 40 52 21 62 L6 66Z',
           'M1 63 Q0 34 17 23 Q28 18 46 16 C53 16 56 19 52 28 C41 48 22 60 5 64Z'][kind]
        b=['M2 63 C23 51 39 50 36 72 C34 81 24 86 18 93 Q9 101 5 89 Q2 85 2 63Z',
           'M2 62 C19 55 31 52 33 71 C36 88 26 99 19 98 Q12 97 8 88 Q1 79 2 62Z',
           'M1 62 Q18 55 31 64 L34 85 Q35 92 24 88 Q1 84 1 62Z'][kind]
        p.f(f,'fffdfb').l(f,'fffdfc',5.7,1,tip=.02)
        p.f(b,'fffdfd').l(b,'fffdfc',5.7,1,tip=.02)
        p.f(b,G(7,63,30,93,back))
        p.f('M3 64 Q20 67 29 62 L16 70 L9 81Z','3f2b61',.51)
        p.f('M5 71 Q12 83 20 90 L10 83Z','715190',.6)
        p.f(f,G(6,63,46,9,front))
        if kind==1:
            p.f('M3 61 L11 30 L30 11 L25 36Z','e4bad9',.62)
            p.f('M20 58 Q43 37 48 16 C46 42 37 52 20 58Z','42264c',.48)
            p.f('M17 16 L37 7 Q45 5 46 16 L30 11 L24 21Z','ffe8ee',.91)
        elif kind==0:
            p.f('M8 60 L19 31 L44 8 L25 33Z','d6cdea',.51)
            p.f('M26 19 L45 9 L50 8 L49 26 L42 21 L25 29Z','fffafc',.96)
            p.f(el(21,43,6.5,7,-17),'fffeff',.93)
            p.f(el(33,35,1.7,1.8),'fffdfc',.96)
        else:
            p.f('M8 59 L15 28 L36 17 L29 31Z','bed3fa',.73)
            p.f('M48 17 L53 18 L48 32 L38 27Z','fff0f6',.85)
            p.f(el(24,35,4.7,3.3,17),'ffffff',.8)
        p.l('M1 65 Q18 55 31 34','fff9fa',1.41,.73)
        p.l('M4 63 Q15 62 26 54','fef7fa',1.15,.77)
        p.l('M4 67 Q13 71 19 82','ffe3fa',1.05,.86)
    p.transform=None
    p.f(el(58,62,3.3,13),'322344')
    p.l('M58 69 Q57 57 57 53','ffe6e4',1.2,.68)

def crystal(name,z,left,top,shape):
    p=prop(name,z,220,434,left,top,'03 · Quartz')
    if shape==0:
        border=[(88,10),(173,67),(198,325),(144,414),(67,381),(18,134),(32,59)]
        facets=[
        ([(88,10),(32,59),(86,94),(147,46)],'e7cdfd c8addb efd4f2'),
        ([(88,10),(173,67),(148,87),(86,94)],'eadbfd fcf7ff a883cc'),
        ([(32,59),(86,94),(127,323),(67,381),(18,134)],'c1bde8 b398d9 8a80cb'),
        ([(20,128),(32,59),(79,76),(72,200)],'d8cefe bfb3e7 a69cdd'),
        ([(86,94),(148,87),(160,215),(140,360),(127,323)],'a579cf d1b7f6 d6cbf9'),
        ([(148,87),(173,67),(198,325),(140,360),(160,215)],'b696cd 655eb8 fff1ff'),
        ([(68,381),(127,323),(140,360),(144,414)],'9395e4 b9c3f8 6862bc'),
        ([(144,414),(140,360),(198,325)],'ffe7f9 a594d2 8077bd')]
        extra=[('M20 134 L45 92 L71 168 L86 263Z','fbdaff',.66),
         ('M39 211 L86 263 L153 253 L142 324 L54 307Z','675fc0',.51),
         ('M86 95 L101 198 L153 252 L127 314 L111 194Z','f9dbff',.58),
         ('M122 331 L93 304 L106 209 L88 308Z','b1bfe7',.85),
         ('M89 14 L32 59 L77 54 L121 69Z','f0e0ff',.67)]
    elif shape==1:
        border=[(103,15),(145,27),(185,97),(168,335),(116,421),(80,381),(43,319),(59,92)]
        facets=[
        ([(103,15),(145,27),(101,97),(59,92)],'f9e7fe c8caee ead6f7'),
        ([(145,27),(185,97),(124,188),(101,97)],'bfbfea d3d3f4 b6b4e0'),
        ([(185,97),(168,335),(116,421),(124,188)],'f5e4fc f9e4fc dfd3ef'),
        ([(59,92),(101,97),(124,188),(116,421),(80,381),(43,319)],'eee9fc d5bee9 d1c2f3'),
        ([(43,319),(121,247),(80,381)],'f1e7fd efecff f5e1fa'),
        ([(121,247),(168,335),(116,421),(80,381)],'d5cde9 d9ddee fbe4f8')]
        extra=[('M185 97 L124 188 L142 231Z','a5acdb',.45),
         ('M54 160 L87 155 L78 269 L49 227Z','c8c9f0',.65),
         ('M116 421 L124 188 L139 309Z','fff8ff',.69),
         ('M110 38 L141 29 L112 94Z','fffbf9',.74)]
    else:
        border=[(114,6),(150,54),(165,276),(141,385),(74,423),(59,354),(79,92)]
        facets=[
        ([(114,6),(150,54),(134,85),(79,92)],'fefcff e4c2df f8f1fd'),
        ([(114,6),(134,85),(79,92)],'ead6f7 fde8f6 f1fafc'),
        ([(79,92),(134,85),(117,317),(59,354)],'e6e2fa e3daef bdb5df'),
        ([(134,85),(150,54),(165,276),(141,385),(117,317)],'cecce4 b9bbdf f3e6fa'),
        ([(74,423),(59,354),(117,317)],'fff1fa c6b7e3 d4b5d8'),
        ([(141,385),(117,317),(74,423)],'f7e1ee eadaf7 d7c1e5')]
        extra=[('M78 147 L130 194 L124 229 L69 290Z','f8ebfc',.85),
         ('M86 79 L111 11 L91 66Z','e3b8e0',.54),
         ('M165 276 L135 254 L142 386Z','a4aacd',.45),
         ('M96 115 L116 125 L111 271Z','fffeff',.82)]
    p.f(poly(border),G(44,44,168,415,'ffe3ff f4f0ff ebdff5'),.38)
    for pts,c in facets:
        a=pts[0]; b=pts[len(pts)//2]
        p.f(poly(pts),G(*a,*b,c),.76)
    for d,c,op in extra:p.f(d,c,op)
    for pts,c in facets:
        p.l(poly(pts),'fffbff',1.07,.55,tip=.08)
    p.l(poly(border),'fefaff',2.27,.81,tip=.1)
    p.l(f'M{border[0][0]} {border[0][1]} L{border[1][0]} {border[1][1]}','ffffff',4.1,.94)
    if shape==0:p.light(136,355,54,'e6b9ff',.78)
    if shape==2:
        for j in range(32):
            p.f(el(84+((j*19)%37),96+((j*41)%166),.47+(j%4)*.11,.9),'ffffff',.86)
        p.l('M103 279 L115 121 M121 98 L118 152','fffdff',1.13,.96)
        p.light(124,121,44,'ffe2fe',.81)
    p.grain(.32)

def glass():
    crystal('Iolite',7,0,5,0)
    crystal('Ice',8,1819,292,1)
    crystal('Needle',9,198,92,2)
    jewel('SunGem',11,200,799,0)
    jewel('DuskGem',12,1561,197,1)
    jewel('ForegroundGem',13,1701,924,2)
    wing('MauveWing',15,983,362,0)
    wing('RoseWing',16,1632,58,1)
    wing('BlueWing',17,276,574,2)

if __name__=='__main__':
    glass()
    save_job(group,'glass',sys.argv[1:])

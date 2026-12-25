"""Portrait drawing. Coordinate system for eyelids follows the inclination
of the head. L/R are the character's anatomical left and right."""
from pen import *
import sys

C,SN=math.cos(math.radians(20)),math.sin(math.radians(20))
def face(x,y):
    return 1390+C*x+SN*y,300-SN*x+C*y
def facebox(coords):
    a,b,d,e=coords
    corners=[face(x,y) for x in (a,d) for y in (b,e)]
    return (math.floor(min(q[0] for q in corners))-3, math.floor(min(q[1] for q in corners))-3,
            math.ceil(max(q[0] for q in corners))+3,math.ceil(max(q[1] for q in corners))+3)

def plate(name,z,rect,mode,**kw):
    p=Plate(name,'Face',z,facebox(rect),mode,**kw)
    p.transform=face
    return p

def eye(side):
    isL=side=='L'
    def detail(label,z,box,mode,**kw):
        return plate(label+side,z,box,mode,side=side,**kw)
    base='M22.7 6 Q23.5 -19 47 -20.7 C64 -22 80 -16.7 79.5 -1.1 Q80.6 20 57.9 23.5 Q35.3 25.2 27.8 20.7 Q21.9 17.9 22.7 6Z' if isL else 'M-80.7 -8 Q-73 -23 -57 -22.5 C-43 -22.8 -29 -11 -29 .4 Q-27.7 13 -29.3 18.2 Q-33 25.3 -42 22.1 Q-49 20 -58 19.6 Q-76.3 18 -80.7 -8Z'
    upper='M24 -13 C31 -13.1 33 -20 46.8 -20.7 Q63 -21 72 -14 Q79 -11 79.6 1.3 Q80.8 -2.7 79 -6 L84 -4 Q84 -7 79 -9.7 L74 -13 Q80 -13 84 -16 C77.7 -14 73 -15 70 -17 Q73 -16.9 74 -18 Q71 -17.6 68 -18.4 L67 -20 L68 -17.9 Q58 -22 50 -23 Q46 -23.7 43 -27.5 Q44 -24 46.7 -22.9 C35 -22.6 30 -14.8 24 -13.9Z' if isL else 'M-83 -6 Q-80 -9 -78 -10.5 L-80 -5 Q-77 -6 -76 -12 C-70 -20 -63 -21.7 -55 -21.8 C-44 -21.1 -30 -11.1 -28.8 3 C-27.9 -9.2 -43 -22 -53 -24.2 Q-60 -25.6 -69 -29.6 Q-68 -27.8 -65.5 -26.9 Q-72 -25.8 -80 -18 L-74.8 -19 Q-80 -15.6 -85 -14 L-84 -12.5 Q-80 -12 -76 -15 Q-80.4 -12 -83 -6Z'
    lower='M 23.1 6 Q20.8 20 33 23 Q47 25.6 59 23.7 Q75 21.7 79.3 8 Q67.8 29.1 34 22.7 Q21.6 21.4 23.1 6Z' if isL else 'M-77 5 Q-72 18.5 -58 20 Q-52 20 -43 22 Q-31 25.5 -28.8 17.8 Q-33.7 24.7 -43 21.6 Q-52 19.5 -58 19.5 C-65 19 -71.6 14 -77 5 Z'
    x=54 if isL else -46
    rad=19.7 if isL else 16.6
    ax,bx=(13,91) if isL else (-92,-20)
    layers=[]
    w=detail('Sclera',30,(ax,-31,bx,31),'white')
    w.f(base,G(x,-20,x+1,23,'a38a8d cbb8b7 d3c2bf dacbc7 cec1c2'))
    w.clip().wash(x-8,-17,31,11,'674152',.32,-6 if isL else 13)
    w.wash(x-8,16,27,6,'ffece6',.46,-5).wash(x+12,3,8,22,'ffe5c6',.2)
    w.l(base,'6c4855',.54,.53,tip=.02).clip(False)
    layers.append(w)
    iris=detail('Iris',31,(x-26,-36,x+26,26),'iris',mask='Sclera'+side)
    iris.transform=lambda u,v:face(x+(u*rad/20),v+(.15 if isL else -.35))
    ring='M-19.3 -7 C-16 -26 -5 -31.5 8 -27 C24 -21.5 23.4 2 13.6 12 Q5 23 -8 17 C-17 13.3 -22 2 -19.3 -7Z'
    iris.f(ring,G(-3,-23,3,20,'411827 5b263d 873f55 b87669 ffcf95 6d3342'))
    iris.clip()
    iris.f('M-19 -25 L18 -23 Q28 6 5 17 Q16 5 6 -1 Q-10 -8 -19 -2Z',G(16,-18,-6,8,'42182e 6f3348 a95969 e79473'),.98)
    iris.f('M-20 -6 Q-15 -21 4 -28 Q-9 -20 -12 -3 L-15 -6 L-17 2 L-22 -2Z','361828',.42)
    iris.f('M-8 18 Q5 21 21 -6 Q21 13 8 18 Q1 21 -8 18','351827',.94)
    iris.f('M-13 -1 Q-4 -8 3 -6 Q18 -5 19 0 L16 9 Q8 18 -1 18 Q-15 10 -13 -1Z',G(-3,-5,5,17,'94495b c57b62 ffb87c ffe3ba'),.94)
    iris.f('M-6 -7 L6 -9 L16 -5 Q19 -3 18 3 L14 6 L5 4 L-4 6 L-10 1Z',G(-6,1,13,-4,'ffc151 8a4446 673346'),.66)
    iris.f('M1 16 Q5 12 5 -2 L14 -5 L17 4 Q16 10 10 12 L5 17Z',G(17,1,6,17,'95836c e6c58c ffeac8'),.92)
    iris.f('M-13 3 Q-9 6 0 3 Q-3 -1 -6 -3 Q-13 -1 -13 3Z','ffc05d' if not isL else 'd39267',.73,1)
    iris.f('M-18 1 L-8 2 L-11 4 L-13 9Z','7c3c4b',.66)
    iris.f('M-9 -8 Q-1 -12 11 -13 L4 -6 L-3 -5Z',G(-9,-6,9,-10,'ba4d78 f45aa2 8d3965'),.78,.45)
    iris.wash(-4,-10,7.1,4.8,'ee4f9a',.42,-21)
    iris.f('M-6 -3 C-2 -5 5 -4 6 1 Q6 10 3 9 Q-4 7 -6 -3Z',G(3,-5,-1,8,'702945 4a1528 250d21'),.96)
    iris.f('M-2 -2 Q4 -4 4.5 2 Q4.6 7.7 1.7 7 Q-2 5 -2 -2Z',G(0,-3,4,7,'d49381 ffe5b4 fff5d3'))
    iris.l('M-2 -1 Q-1 6.1 3.7 7.8','ffc5a2',.64,.7)
    iris.f('M-15.4 4.7 Q-6 1 7 7 Q15 9 13.8 12 Q4 19 -5 18 Q-14.2 14.7 -15.4 4.7Z',G(-11,1,-15,16,'ffeaca ffc8bc fff1de fbc0a8'),.92)
    iris.f('M-14 4 Q-8 3 -2 6 L-1 13 Q-7 10 -14 12Z','ffd6ca',.83)
    iris.f('M-16 -14 L-7 -9 L-5 -12 L0 -9 L6 -17 L0 -14 L-4 -17 L-8 -14Z','a54974',.54)
    iris.f('M5 9 L13 4 L15 7 L6 13Z','ffe2ab',.56)
    iris.l(ring,'4d2130',1.44,.96,tip=.2).clip(False)
    layers.append(iris)
    gl=detail('Catchlight',32,(x-25,-22,x+25,27),'shine',mask='Sclera'+side)
    gl.transform=iris.transform
    gl.wash(-7.9,13.9,8.9,3.7,'fff4e6',.81,-1)
    gl.f('M-14 15 C-13.5 10 -4 12 -2 14 Q6 15 10 12 Q4 16.5 -6 16.1 Q-13 17.1 -14 15 Z','fff8f0',1,.32)
    gl.f(el(-10.7,13.7,3.6,2.1),'fffefd')
    gl.f(el(-1,-6,3.6,1.2,24),'ffe4d6',.78,.49)
    gl.f(el(-9.4,-11.7,1.34,.74,-32),'ffb1ce',.78)
    gl.f(el(6.6,-11.3,.8,.55),'ffb8d8',.8)
    gl.star(1,1.5,1.5,2.55,'fff8eb',.87,11)
    gl.star(11,8.6,1.2,1.7,'ffeed7',.85)
    gl.f(el(11.8,11.6,.36,.54),'fff5ed',.93)
    layers.append(gl)
    # Extra geometric gleams belong only to the delighted expression.
    lens=detail('Wonder',33,(x-22,-23,x+23,24),'wonder',hidden=True,mask='Sclera'+side)
    lens.transform=iris.transform
    lens.light(-5,-4,14,'ffd586',.66)
    lens.star(-4,-4,7.1,10.2,'fff6c6',1,12).star(9,5,3.6,5.2,'fff7db',1,12)
    lens.star(-10,7,1.8,2.9,'fff6e3',1,-6)
    lens.f([el(9,-6,.89,.9),el(-15,-2,.9,.88)],'fffdec')
    layers.append(lens)
    under=detail('Waterline',34,(ax,-8,bx,35),'lower')
    if isL:
        under.f('M 46 23 Q73 22 80 6 Q78 30 46 23Z','a14d50',.6,1.8)
        under.l('M23 10 Q24 25 36 24','fce0cd',2.2,.8,.4)
        under.l('M32 22 Q35 22.9 39 23.3','662736',[.4,1,.27])
        under.l('M 53 24 Q73 22 79 9','662331',[.3,1.08,.2])
    else:
        under.f('M-75 8 Q-69 19 -54 20 L-46 21 Q-69 25 -75 8Z','ba6b65',.54,1.25)
        under.l('M-75 7 Q-70 17 -59 20','612334',[.28,1.25,.3])
        under.l('M-43 22 Q-35 24 -31 21','7e4552',[.21,.83,.18])
    under.f(lower,'864553',.33,.1)
    layers.append(under)
    lashes=detail('Lash',35,(ax,-36,bx,11),'upper')
    if isL:
        lashes.f('M25 -13 Q43 -33 69 -20 L77 -10 Q46 -26 25 -13Z',G(48,-24,48,-14,'a44e51 e0a495 ffcebe'),.87,1.22)
        lashes.l('M26 -15 Q46 -31 67 -20','80423e',1.08,.86)
        lashes.f(upper,G(31,-18,78,-13,'38202c 170f1c 291221 651d29 8a2e32'))
        lashes.l('M25 -13.6 Q37 -15 40 -20.5 Q53 -26 64 -18','210c14',[.16,1.57,1.43,.32])
        lashes.f('M27 -11 Q24 -9 23.5 -1.4 Q22 -7.4 25 -10Z','9b3939',.8)
        lashes.f('M69 -14 L78 -12 L81 -8Z','a03935',.75)
        lashes.f('M26 -11.1 Q28 -12.8 30 -13 L29 -11.4Z','4e1522')
    else:
        lashes.f('M-79 -16 Q-66 -39 -35 -16 L-28 -4 Q-51 -33 -79 -16Z',G(-61,-28,-65,-19,'b96665 f6c3af ffc8bc'),.85,1.38)
        lashes.l('M-74 -22 Q-55 -35 -35 -16','793538',1.02,.97)
        lashes.f(upper,G(-81,-11,-38,-22,'982530 591c25 1c0c19 1c0e1a 321526'))
        lashes.l('M-70 -25 Q-48 -26 -35 -11 Q-29 -6 -29 2','1d0816',[.3,1.41,1.16,.33])
        lashes.f('M-79 -7.4 Q-77 -13 -73 -16 Q-77 -11 -78 -5Z','ad3939',.9)
        lashes.f('M-81 -17 L-77 -18 L-84 -16Z','9a2e30',.87)
    layers.append(lashes)
    eyebrow=detail('Brow',36,((18 if isL else -87),-59,(89 if isL else -19),-23),'brow')
    if isL:
        eyebrow.f('M22 -37 Q41 -50 75 -42 Q45 -48 22 -34.6Z',G(21,-36,77,-43,'3b2533 453040 935f5a'))
        eyebrow.f('M24 -36.3 Q47 -45 57 -44.5 Q42 -44 33 -40Z','534056',.68)
    else:
        eyebrow.f('M-78 -36 Q-55 -40.7 -32 -35 L-28 -30.7 Q-61 -38.5 -78 -36Z',G(-72,-39,-30,-32,'87585c 3b3147 282034'))
        eyebrow.l('M-67 -37 Q-47 -38 -30 -33','685772',.71,.61)
    layers.append(eyebrow)
    return layers

def skin():
    b=Plate('Porcelain','Head',22,(1260,132,1526,441),'head')
    oval=('M1271 275 Q1271 183 1376 150 C1473 127 1515 207 1503 272 '
          'C1496 317 1465 367 1412 394 Q1394 405 1379 400 '
          'C1350 388 1326 348 1306 320 Q1282 302 1271 275Z')
    b.f(oval,G(1308,326,1477,266,'ffefe2 f7ccc0 dcae9f d7aa9b d4ac9e b67a74')).clip()
    b.f(oval,R(1376,338,140,[(0,'ffdfc6',.53),(.68,'f1bdac',.13),(1,'7a4f5b',.62)]),.7)
    b.f('M1264 255 L1397 144 L1502 157 L1508 283 L1458 244 Q1414 229 1403 216 L1411 275 L1382 256 Q1397 289 1419 305 L1344 289 Q1330 294 1316 309 L1310 288 L1302 316Z',G(1350,234,1401,310,'693e4e 925559 c37d71'),.36,4.25)
    b.f('M1410 225 Q1437 239 1471 245 Q1492 256 1471 321 Q1468 348 1449 361 C1500 331 1525 258 1510 211Z','945663',.29,1.1)
    b.wash(1349,335,32,14,'ffc1ba',.52,-18,.72)
    b.wash(1451,308,31,13,'f49f91',.42,-21,.75)
    b.wash(1356,312,29,22,'ffdbce',.42,-24,.78)
    b.wash(1385,357,24,17,'fad9bb',.23,12)
    b.f('M1286 273 Q1317 347 1368 394 L1331 390 L1282 324Z','fffaed',.91,1)
    b.l('M1292 297 Q1315 335 1349 373','fff9ee',3.6,.9,.6)
    b.l('M1431 382 Q1482 342 1486 302','b17776',2.55,.48,1)
    b.f('M1365 311 C1375 311 1382 321 1381 329 Q1373 335 1359 332Z',G(1378,332,1372,313,'ffe3cf f7c9b9'),.9,1.7)
    b.l('M1381 326 Q1380 332 1377.1 335.1','8f4e4a',[.13,1.02,.24],.93)
    b.l('M1378.3 328 Q1376 334 1374.2 334.6','ffefd8',1.62,.76,.58)
    b.wash(1377,329,2,1.7,'fff4d8',.7)
    b.l(oval,'673541',1.95,.97,tip=.08)
    b.clip(False)
    b.l('M1430 384 C1471 350 1483 328 1498 299','572537',1.03,.86)
    ear=Plate('Ear','Head',23,(1474,238,1521,317),'head')
    e='M1487 257 Q1498 237 1508 258 Q1521 270 1503 284 L1483 307 Q1479 288 1487 257Z'
    ear.f(e,G(1489,294,1510,253,'87505b b2706b e5a288')).clip()
    ear.f('M1491 266 C1498 242 1516 275 1502 279 Q1504 271 1495 272 Q1509 283 1490 291Z','8a545b',.83)
    ear.l('M1491 267 Q1501 246 1506 269 M1496 270 Q1509 280 1494 287','4b2838',1.14)
    ear.l(e,'24152a',2.62,tip=.12)
    blush=plate('Flush',26,(-86,-7,90,53),'blush',hidden=True)
    for x in [-54,54]:
        blush.wash(x,25,21.5,9.5,'ff6679',.45,-2,.81)
        blush.wash(x,25.5,13,4.2,'f36078',.37,-3,.68)
        for dx,t in zip([-8,-4,0,4,8],[2,3,3.5,3,2]):
            blush.l(f'M{x+dx} 24 l-1.8 {t}','c95669',.78,.67,.18)
        blush.f(el(x-7,23,2.6,.75,-13),'ffe8de',.76,.45)
    lip=plate('Mouth',27,(-20,43,18,87),'lip')
    lip.wash(-6,58,9,2.4,'b15b61',.3,0,.88)
    outline='M-14 58 C-12 51 -5 51 0 57 C4 62 9 72 7 75 Q-6 82 -11 71 Q-14 65 -14 58Z'
    lip.f(outline,G(-8,53,3,75,'4a232e 633341 a3555e f79283')).clip()
    lip.f('M-16 50 Q-6 48 0 58 L-16 59Z','ffe7d7',.84)
    lip.f(el(0,76,9,8),'efa190',.84)
    lip.l(outline,'442030',1.86,.99,tip=.02)
    lip.clip(False).l('M-16 58 Q-4 45 4 63','492332',.94,.86)
    smile=plate('LipSmile',28,(-22,42,19,77),'smile',hidden=True)
    smile.l('M-16 53 Q-5 61 7 51','7b353b',1.53,.98)
    smile.l('M-13 56 Q-6 61 2 56','e38b83',1.85,.78,.6)
    smile.wash(-6,60,4,1.1,'ffead6',.83)
    return [b,ear,blush,lip,smile]

def portrait():
    return skin()+eye('R')+eye('L')

def study(group,actual=False):
    rgba_preview(group,(1260,171,1523,401),'portrait_ps' if actual else 'portrait',4,'#252033',actual)

if __name__=='__main__':
    group=portrait()
    if 'check' in sys.argv:study(group,True)
    else:
        save_job(group,'portrait',sys.argv[1:])
        study(group)

"""Additional expression drawings and fine translucent washes."""
from pen import *
from portrait import plate
import sys

def polish():
    g=[]
    for side in ['L','R']:
        x=51 if side=='L' else -55
        w=30 if side=='L' else 26
        p=plate('RestLid'+side,35.3,(x-42,-14,x+42,33),'restLid',hidden=True,side=side)
        p.transform=(lambda fn,cx,sign,span:lambda u,v:fn(cx+sign*u*span/30,v))(p.transform,x,1 if side=='L' else -1,w)
        p.wash(0,11,26,3.6,'994d57',.35,1,.83)
        p.f('M-29 9 C-16 15 9 19 31 8 Q28 13 23 14 Q26 14 31 14 Q28 17 22 16 L25 18 L18 16 Q-14 19 -29 9Z',
            G(-29,9,30,10,'693138 321322 220e1b 7b1d29'))
        p.l('M-28 9 C-14 15 10 18 31 8','351525',[.09,1.84,1.57,.2])
        p.l('M-25 6 Q-3 15 16 10','a35855',.86,.79)
        p.l('M-20 14 Q-10 18 2 18','ffded1',1.37,.74,.48)
        p.l('M9 15 Q22 15 27 19 M23 13 Q32 12 35 9','712532',.77)
        g.append(p)
    p=plate('ShyLight',37,(-93,2,95,36),'tear',hidden=True)
    for x,y in [(72,17),(-70,13)]:
        p.wash(x,y,4,1.7,'fff0dd',.92)
        p.f(el(x,y,2.8,1.3,-6),'fffcef',.99)
        p.f(el(x+5,y+2,1,1.2),'fff8fb')
    g.append(p)
    p=Plate('WarmFringe','Hair',43.5,(1200,96,1448,341),'fringeGlow')
    p.wash(1325,206,76,13,'ffb4a0',.14,-6,.94)
    p.wash(1318,210,43,12,'ffe0c9',.16,-6,.87)
    p.wash(1292,178,10,21,'fff3e6',.19,33,.91)
    p.wash(1338,275,12,2.8,'e2a9a5',.18,39,.9)
    p.l('M1280 158 Q1300 142 1324 122 M1253 220 Q1263 202 1276 193 M1285 173 Q1278 191 1270 215','fff0eb',.88,.88)
    p.l('M1309 175 Q1304 194 1308 225 M1311 216 Q1315 245 1340 265 M1354 184 Q1360 246 1384 265','ffe6d3',.73,.51)
    p.f('M1303 231 Q1316 256 1330 264 L1318 249 L1323 252 Q1314 236 1308 218Z','28263b')
    p.l('M1301 221 Q1308 248 1339 270','211f2d',1.17)
    p.l('M1271 251 Q1274 293 1298 315 M1296 214 Q1305 267 1315 275','d79e9d',.67,.9)
    g.append(p)
    p=Plate('SilkBloom','Hair',50,(1432,-60,1742,262),'cap')
    p.wash(1546,59,50,19,'ffe5db',.19,36,.76)
    p.wash(1497,36,10,44,'fee0d7',.25,-10,.75)
    p.wash(1659,116,18,47,'ffefee',.16,-18,.83)
    p.wash(1610,166,44,11,'ffeadf',.15,-36,.76)
    p.l('M1562 112 Q1586 96 1609 92 M1605 27 Q1618 32 1619 84 M1535 56 Q1539 81 1546 90','ffefe4',.94,.81)
    p.l('M1481 -35 Q1513 -55 1567 -38 M1568 -38 Q1591 -64 1617 -45','b895a7',.69,.79)
    g.append(p)
    p=Plate('VioletBounce','Dress',59,(1187,674,1666,1119),'flounce')
    p.wash(1532,935,48,121,'afaaff',.25,26,.91)
    p.wash(1427,1034,113,36,'bab6ff',.17,-47,.86)
    p.wash(1281,988,54,15,'8d94ef',.16,-32,.64)
    p.wash(1488,826,22,82,'d8d8ff',.17,8,.87)
    p.l('M1449 852 Q1513 979 1547 998 M1352 932 Q1417 891 1393 841 M1240 961 L1295 923','d3c3ff',.89,.75)
    g.append(p)
    return g
if __name__=='__main__':
    save_job(polish(),'polish',sys.argv[1:])

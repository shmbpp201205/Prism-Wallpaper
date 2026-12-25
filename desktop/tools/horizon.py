"""Photoshop underpaintings, for the moving panorama. The celestial
background and dawn are independent colour designs."""
from atmosphere import *

def horizons():
    w=2048;h=1200
    all=box_path(0,0,w,h)
    p=prop('MorningSky',1,w,h,0,0,'01 · Horizons')
    p.f(all,G(0,0,0,h,[(0,'d5dcea'),(.24,'d7deeb'),(.425,'e2e8f0'),(.63,'fbfbff'),(.79,'fffbfc'),(1,'efebf5')]))
    p.f(all,G(0,305,w,705,[(0,'d7f3ff',.7),(.22,'def2fc',.33),(.6,'ffece1',.04),(1,'fff3e5',.39)]))
    p.light(1455,466,814,'ffffff',.914)
    p.light(253,942,786,'fffefc',.92)
    p.light(798,867,659,'fffcf9',.74)
    p.light(1940,716,750,'fffcf8',.81)
    p.light(999,13,480,'afb6cd',.16)
    p.f('M12 0 L388 0 L731 215 L521 159Z',G(209,12,489,191,'ffffff f4e6ee e5edf4'),.28,2.5)
    p.f('M0 391 L804 93 L291 400 L137 676 L0 744Z',G(161,470,470,581,'ffffff f8ece8 e6e6ed'),.21,9.2)
    p.f('M1345 572 L1992 0 L2048 0 L2048 351 L1900 405Z','ffffff',.51,12)
    p.f('M1545 534 L2048 216 L2048 342Z','ffffff',.41,1.7)
    p.f('M0 701 Q565 948 1548 521 L2048 891 L2048 1200 L0 1200Z',
        G(945,615,962,1199,[(0,'f9e8ed',.4),(.33,'fffbf8',.8),(.66,'fffefb',1),(1,'faf6fb',.72)]),.6,46)
    p.light(1882,14,348,'c9c0e7',.33)
    p.light(982,78,683,'c1cce3',.24)

    p=prop('StarSky',1.5,w,h,0,0,'01 · Horizons')
    p.info['hidden']=True
    p.f(all,G(0,0,0,h,[(0,'080d22'),(.15,'0b1029'),(.335,'171d42'),(.51,'2a2a59'),(.68,'44315b'),(.834,'2b224b'),(1,'171934')]))
    p.light(1168,371,719,'363877',.49)
    p.light(1587,552,650,'737aca',.44)
    p.light(192,411,696,'1d5981',.37)
    p.light(679,829,565,'b66893',.35)
    p.light(141,1116,816,'081932',.78)
    p.light(1196,920,668,'3c5187',.44)
    p.light(1997,1005,585,'2c1951',.74)
    p.light(1944,517,422,'a68bd4',.22)
    p.light(1464,6,529,'061127',.91)
    # Narrow gauze strokes lead from cool blue to orchid. Form is lost at
    # both ends, so extending an ultra-wide view reveals no hard endpoints.
    p.f('M0 178 C460 529 1093 578 1968 89 C1582 496 631 771 0 327Z',
        G(99,372,1855,278,[(0,'6bc9ff',.04),(.21,'8fcbfb',.36),(.57,'ac72df',.21),(.87,'e597c9',.23),(1,'9c8cde',0)]),.64,94)
    p.f('M102 529 Q590 647 1197 260 Q749 655 244 583Z',
        G(145,539,1187,267,[(0,'4783dd',0),(.31,'81ceed',.56),(.7,'a87eef',.14),(1,'ed83bb',0)]),.37,37)
    p.f('M23 668 C620 833 1134 532 1987 187 Q1248 510 1068 618 Q476 820 23 668Z',
        G(81,594,1724,385,[(0,'3777e2',.06),(.35,'f6a5db',.31),(.79,'b8a0ec',.21),(1,'95e8fd',.05)]),.73,53)
    p.wash(1598,401,472,17,'e5a0f2',.12,-26,.94)
    p.wash(956,655,636,23,'f286b5',.083,-17,.94)
    p.wash(699,432,316,19,'89eaff',.08,-17,.96)
    p.f('M574 671 Q1107 613 1264 508 Q960 671 574 671Z','e8a2cd',.11,18)
    p.f('M1367 0 L1037 702 L1104 485 L1142 0Z',G(1324,0,1101,586,'111d3d bbc5ff 5472a3'),.048,12)
    p.f('M2000 0 L1488 690 L1800 0Z',G(1824,0,1553,562,'132443 94b6ff 8673d9'),.085,48)
    p.light(1105,145,561,'0b0f24',.48)
    p.light(493,60,406,'0e1630',.46)
    p.light(1561,302,374,'d595d9',.136)

def mist():
    p=prop('Mist',2,689,305,173,581,'02 · Vapour')
    p.wash(312,159,203,48,'ffffff',.49,-7,.74)
    p.wash(400,163,205,48,'f7f6fe',.53,6,.85)
    p.wash(206,177,115,33,'fffdff',.47,-4,.66)
    p.wash(301,146,107,53,'f6f0f8',.45,-3,.76)
    p.wash(343,119,71,53,'fcfeff',.58,-2,.49)
    p.wash(353,116,43,42,'fcfcff',.37,-4,.32)
    p.wash(398,142,91,29,'ffffff',.41,2,.34)
    p.wash(262,147,58,32,'fcfdff',.26,-12,.48)
    p.wash(474,140,46,31,'fcfdff',.31,19,.49)
    p.wash(163,167,55,22,'fdfaff',.35,-6,.28)
    p.wash(120,182,68,11,'e7e9f5',.56,-18,.71)
    p.f('M61 202 C188 165 269 196 343 118 Q398 150 439 145 Q593 204 665 171 Q520 222 482 202 Q230 242 61 202Z',
        G(334,150,336,230,[(0,'fffbff',.12),(.54,'e1dfed',.69),(1,'f3f6f9',.1)]),.55,13)
    p.f('M55 178 Q139 179 214 118 Q181 162 119 175Z','fefaff',.57,4.6)
    p.f('M87 213 C206 170 272 231 364 152 Q312 216 216 204Z','fdfdff',.82,3.7)
    p.f('M277 124 C327 54 380 50 436 87 Q359 57 319 105Z','fefaff',.44,7.1)
    p.f('M119 181 Q234 139 262 116 Q235 155 119 181Z','fffbff',.74,2.6)
    p.f('M409 191 Q501 181 573 151 Q560 169 518 178Z','fdfdff',.71,3.1)
    p.wash(445,169,135,11,'fbf9ff',.55,-4,.86)
    rand=random.Random(99)
    for layer in range(6):
        strokes=[]
        for i in range(11):
            xx=rand.uniform(73,570)
            yy=167-59*math.exp(-((xx-374)/146)**2)+rand.uniform(-31,33)
            length=rand.uniform(9,55)
            height=rand.uniform(.4,2.2)
            strokes.append(el(xx,yy,length,height,-rand.uniform(5,27)))
        p.f(strokes,'fffdfc' if layer<4 else 'ecebf7',rand.uniform(.27,.55),rand.uniform(.73,2.71))
    p.grain(.7)
    q=prop('Feather',3,611,234,1309,49,'02 · Vapour')
    q.wash(312,123,180,27,'fffcfd',.39,-11,.71)
    q.wash(352,135,214,27,'fcfcff',.53,-5,.93)
    q.f('M49 158 Q286 145 562 62 Q396 135 49 158Z','f9faff',.58,11)
    q.f('M12 178 Q239 130 269 92 Q222 153 12 178Z','fdfcff',.67,4)
    q.f('M97 149 Q244 137 369 72 Q239 152 97 149Z','fdfdff',.72,3)
    for i in range(5):
        strokes=[]
        for j in range(9):
            x=rand.uniform(72,497)
            y=156-(x-106)*.16+rand.uniform(-31,35)
            l=rand.uniform(29,85)
            h=rand.uniform(2,12)
            strokes.append(f'M{x} {y} q{l*.72} {-h} {l} {-h*3} q{-l*.21} {h*2} {-l} {h*3}Z')
        q.f(strokes,'fffdff',rand.uniform(.37,.68),rand.uniform(.64,2.48))
    q.grain(.42)

def fabrics():
    p=prop('Satin',5,840,136,237,139,'04 · Silk sample')
    border=box_path(0,4,840,132)
    p.f(border,G(0,4,0,132,[(0,'8b829f'),(.025,'554d71'),(.08,'413a61'),(.3,'332e50'),(.51,'302d48'),(.85,'1d1e34'),(.962,'303043'),(1,'605a7a')]))
    p.clip()
    p.f(border,G(0,60,840,59,[(0,'262638',.3),(.29,'191e2c',.86),(.53,'362852',.26),(.77,'62557b',.53),(1,'28273d',.49)]))
    p.f('M0 13 Q413 33 838 6 Q757 18 572 29 Q314 34 0 13Z','d4bdd8',.22,1.58)
    p.f('M0 28 Q526 27 781 61 Q391 34 0 47Z','1a182d',.19)
    p.f('M33 3 Q335 100 837 106 Q371 125 33 3Z',G(129,23,739,107,'50445d 9685a8 625381'),.23)
    p.f('M160 100 Q425 115 838 61 L836 104 L495 126Z','302747',.51)
    p.f('M27 17 Q125 70 321 76 Q116 66 0 103Z','201f36',.35)
    p.f('M0 119 L504 78 L209 111 L0 130Z','927fab',.117)
    p.wash(595,103,196,11,'907cb3',.17,-4,.78)
    p.wash(630,15,186,12,'d29db9',.17,0,.65)
    p.l('M0 8 Q284 17 666 9 M288 125 Q766 111 840 115','d7cbe5',1.4,.51,.26)
    p.l('M1 37 Q310 6 545 19 M404 108 Q691 110 823 75','7d7195',.59,.38,.19)
    for i in range(4):
        paths=[]
        for j in range(11):
            a=(j*77+i*133)%576
            b=9+(j*29+i*67)%113
            paths.append(f'M{a} {b} q140 4 260 {j%12-4}')
        p.l(paths,'c4accc',.58,.093,.22)
    p.clip(False)
    p.grain(.73)

def glimmer():
    p=prop('Firefly',18,156,156,421,689,'07 · Light')
    p.light(78,78,77,'efdbfc',.118)
    p.light(78,78,41,'f5e9ff',.35)
    p.light(78,78,21,'fff7f9',.74)
    p.wash(78,78,33,2.12,'fffcff',.52,0,1.3)
    p.wash(78,78,2.33,40,'fffbff',.56,0,1.31)
    p.wash(78,78,16,1.6,'f2faff',.23,45,1.14)
    p.wash(78,78,18,1.2,'fff0fa',.26,-45,1.11)
    p.l('M10 78 L146 78','fffcff',[.1,.97,1.32,1.51,2.5,1.51,1.32,.97,.1],.81,.47)
    p.l('M78 5 L78 151','fffaff',[.1,.94,1.41,2.15,2.78,2.1,1.41,.94,.1],.89,.42)
    p.f('M44 78 C74 77 77 77 78 29 C79 77 82 77 112 78 C82 79 79 79 78 127 C77 79 74 79 44 78Z','fffffc',.98,.87)
    p.light(78,78,12.8,'ffffff',.95)
    p.wash(78,78,6.1,6.1,'ffffff',.93,0,.7)
    p=prop('Flash',19,100,100,1641,823,'07 · Light')
    p.light(50,50,49,'fff6fb',.37)
    p.wash(50,50,24,2.81,'fffbfa',.72,-1,1)
    p.wash(50,50,3.34,31,'fffcfc',.71,1,1)
    p.f('M12 50 C48 48 48 47 50 2 C52 47 52 48 88 50 C52 52 52 53 50 98 C48 53 48 52 12 50Z','fffffa',.98,.32)
    p.star(50,50,10,12,'ffefff',.51,45)
    p.f(el(50,50,4.5,4.5),'ffffff',1,.62)
    p=prop('Dust',20,78,78,121,291,'07 · Light')
    p.light(39,39,38,'ffeff8',.39)
    p.wash(39,39,21,21,'fffdf6',.69)
    p.light(39,39,12,'ffffff',.91)
    p=prop('Flake',21,67,94,425,316,'07 · Light')
    p.light(33,47,31,'ffeff8',.23)
    outline='M33 6 L45 39 L42 61 L34 85 L27 69 L20 49 L22 34Z'
    p.f(outline,G(27,11,37,82,'ffffff ecefff d3c8f2 fffaff'),.89)
    p.f('M33 6 L31 41 L45 39Z','ffffff',.87)
    p.f('M31 41 L20 49 L34 85Z','cdb2e3',.67)
    p.f('M31 41 L45 39 L34 85Z',G(32,40,34,84,'f6cedc e3cdf7 fdfbff'),.87)
    p.l(outline,'fffdfc',1.4,.85)

if __name__=='__main__':
    horizons()
    mist()
    fabrics()
    glimmer()
    save_job(group,'sky',sys.argv[1:])

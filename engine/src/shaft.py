# -*- coding: utf-8 -*-
"""Ignition drum and bridge gates • local design in metres, radial X, tangential Y.
All mesh groups editable in the host scene. Single source bays on linked rotations.
"""
from math import pi, tau, sin, cos, sqrt, atan2
from random import Random
from kit import Batch, coll, repeat, A, B, polar

STEP = pi / 14                        # 28 pressure buttresses around the drum
HALF = STEP / 2
SECTORS = [a + HALF + j * STEP for a in B for j in range(4)]
GAPS = [a + j * STEP for a in B for j in range(4)]
SIDES = [a + s * STEP for a in B for s in (-1, 1)]

def _section(b, points, a0, a1, m, axis=0):
    # A planar closed profile on YZ or XZ, swept over the remaining coordinate.
    p = list(points)
    if a0 > a1: a0,a1 = a1,a0
    n = len(p)
    area = sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))
    if (area < 0) != bool(axis): p.reverse()
    verts = [(t,x,y) if axis==0 else (x,t,y) for t in (a0,a1) for x,y in p]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    b.mesh(verts,faces,m)

def _panel(b, x, y, z, d, w, h, m, c=0):
    if c<=0:
        b.box((x,y,z),(d,w,h),m)
        return
    c=min(c,w*.49,h*.49)
    l,r=y-w*.5,y+w*.5
    bot,top=z-h*.5,z+h*.5
    _section(b, [(l+c,bot),(r-c,bot),(r,bot+c),(r,top-c),
                 (r-c,top),(l+c,top),(l,top-c),(l,bot+c)],x-d*.5,x+d*.5,m)

def _post(b, sections, m):
    """Chamfered horizontal footprints. Section tuple is (z, x, y, d, w, corner)."""
    v=[]; f=[tuple(reversed(range(8)))]
    for z,x,y,d,w,c in sections:
        x0,x1=x-d*.5,x+d*.5
        y0,y1=y-w*.5,y+w*.5
        k=len(v)
        v.extend([(i,j,z) for i,j in (
            (x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),
            (x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c))])
        if k:
            for i in range(8):
                j=(i+1)%8
                # Divide skewed loft faces only, when necessary.
                f.append((k-8+i,k-8+j,k+j,k+i))
    f.append(tuple(range(len(v)-8,len(v))))
    b.mesh(v,f,m)

def _row(b,x,y,z,width,n,rng,lit=.68,kind='window',h=4,d=2):
    # Raised banks of equipment-room glazing, with uneven groups of occupied rooms.
    step=width/n
    for i in range(n):
        if rng.random()>lit: continue
        m=kind if rng.random()<.82 else rng.choice(('ice','lamp','dim','window'))
        b.box((x,y-width*.5+step*(i+.5),z),(d,step*.67,h),m)

def _wheel(b,x,y,z,r,m='steel',lit=None):
    for a,d,rad,mat in ((-.9,.32,r*1.09,'black'),(-.64,.43,r,m),(-.23,.22,.84*r,'void'),
                        (-.05,.25,.63*r,'hull'),(.16,.08,.43*r,'dark'),(.23,.11,.33*r,'chrome')):
        b.pipe((x+a*r,y,z),(x+(a+d)*r,y,z),rad,mat,n=12)
    for i in range(8):
        a=tau*i/8+pi/8
        b.box((x+.06*r,y+.755*r*cos(a),z+.755*r*sin(a)),(.14*r,.114*r,.114*r),lit if lit and i in (0,3) else 'silver',rx=a)

def _signal(b,x,y,z,kind='beacon',size=3.3):
    b.pipe((x,y,z),(x,y,z+size*3),size*.35,'dark',n=6)
    b.pipe((x,y,z+size*2.2),(x,y,z+size*3.3),size*.78,kind,n=6)
    b.box((x,y,z+size*3.45),(size*1.5,size*1.5,size*.32),'dark')

def _hazards(b,x,y,z,w,h,step,m='ochre'):
    n=max(1,int(w/step))
    for j in range(n):
        a=y+(j-n*.5)*step
        _section(b, [(a,z-h*.5),(a+.48*step,z-h*.5),
                (a+.9*step,z+h*.5),(a+.42*step,z+h*.5)],x,x+.45,m)

def _ladder(b,x,y,z0,z1,w=5):
    for s in (-1,1):
        b.box((x,y+s*w*.5,(z0+z1)*.5),(1.2,1.2,z1-z0),'steel')
    for j in range(int((z1-z0)/5)):
        b.box((x+.4,y,z0+2+j*5),(1,w,.8),'yellow')

def _core(parent):
    shell=Batch()
    # Wrapped structural wall and the expansion seam beneath the upper housing.
    shell.pipe((0,0,0),(0,0,3310),2160,'dark',n=168)
    shell.lathe([(2110,0),(2520,0),(2520,170),(2330,340),(2330,397),(2210,504),(2210,1840),
                 (2470,2015),(2530,2090),(2530,2300),(2630,2390),(2670,3140),(2710,3220),
                 (2710,3360),(2110,3360)],'slate',n=168)
    for ri,ro,za,zb,mat in ((2470,2940,0,68,'concrete'),(2440,2880,68,94,'dark'),
            (2430,2610,94,135,'steel'),(2450,2550,140,174,'hull'),(2180,2250,530,580,'black'),
            (2170,2250,671,699,'steel'),(2190,2260,1025,1060,'steel'),
            (2170,2250,1420,1440,'copper'),(2360,2740,2000,2060,'black'),
            (2480,2730,2160,2210,'hull'),(2490,2750,2280,2330,'steel'),
            (2510,2810,2350,2390,'pale'),(2630,2780,2470,2920,'dark'),
            (2600,2960,3060,3130,'black'),(2630,2970,3138,3175,'steel')):
        shell.ring(ri,ro,za,zb,mat,n=112)
    shell.finish('01  点火井 · 连续承压壳与底座',parent)

    skin,channels,lights=Batch(),Batch(),Batch()
    rng=Random(8951)
    # Recessed base stories in the spaces between adjacent radial blades.
    for j in range(4):
        a=(j-1.5)*STEP
        skin.ring(2380,2915,94,113,'concrete' if j%2 else 'hull',n=4,a0=a-HALF+.002,a1=a+HALF-.002)
        skin.ring(2300,2510,168,237,'hull',n=4,a0=a-HALF+.002,a1=a+HALF-.002)
        for k in range(6):
            q=a-HALF+(k+.5)*STEP/6
            skin.box(polar(2500,q,240),(33,23,140),'dark',rz=q,cut=6)
            skin.box(polar(2509,q,244),(40,15,120),'steel',rz=q)
            skin.box(polar(2600,q,107),(360,6,18),'black',rz=q)
            if k%2:
                lights.box(polar(2535,q,275),(15,13,4),'amber',rz=q)
            for z in (534,1020,1440):
                channels.box(polar(2230,q,z),(71,35,89),'dark',rz=q,cut=11)
                channels.box(polar(2267,q,z),(8,18,58),'steel',rz=q)
        for z0,z1 in ((590,652),(1080,1410),(1460,1800)):
            for k in range(4):
                q=a-HALF+(k+.5)*STEP/4
                skin.box(polar(2210,q,(z0+z1)*.5),(55,117,z1-z0),rng.choice(('dark','hull','slate','steel')),rz=q,cut=13)
                for y in (-38,38):
                    channels.box(polar(2243,q+y/2210,(z0+z1)*.5),(18,11,z1-z0-11),'black',rz=q)
    repeat([skin.finish('02  环井 · 副墙和检修停坪',parent),
            channels.finish('03  环井 · 槽钢与地锚',parent),
            lights.finish('04  环井 · 低位诱导灯',parent)],A)

def _buttress(parent):
    # The 28 bay stacks are separate linked mesh groups. Keep a continuous
    # vehicle clearance wedge on either side of every stack at highway height.
    steel,armor,hyd,detail,rail,wire,lights=[Batch() for _ in range(7)]
    rng=Random(2549785)
    _post(steel,[(63,2545,0,805,296,65),(167,2545,0,805,296,65),
                 (376,2410,0,546,270,43),(525,2410,0,546,270,43),
                 (724,2360,0,390,239,40),(1825,2360,0,390,239,40),
                 (2090,2500,0,630,310,51),(2375,2500,0,630,310,51)],'dark')
    _post(armor,[(113,2750,0,406,260,50),(155,2750,0,406,260,50),
                 (307,2590,0,354,260,47),(368,2570,0,327,250,45)],'concrete')
    _post(armor,[(371,2555,0,348,251,34),(414,2555,0,348,251,34),
                 (475,2525,0,301,224,30)],'hull')
    for s in (-1,1):
        steel.beam((2830,s*94,185),(2590,s*94,390),34,64,'dark')
        for i in range(3):
            armor.box((2890-42*i,s*103,175+35*i),(89,25,20),'steel',ry=.66)
        steel.box((2425,s*115,1160),(134,66,1510),'black',cut=23)
        steel.box((2430,s*136,1640),(207,56,573),'hull',cut=25)
        steel.box((2373,s*142,1240),(147,22,630),'steel',cut=8)

    # The interior post is purposely visible between the two forward rams.
    hyd.pipe((2550,0,399),(2550,0,2016),144,'steel',n=24)
    for z0,z1,r,m in ((416,505,162,'slate'),(504,566,154,'pale'),(568,576,157,'black'),
                      (580,727,154,'hull'),(741,997,146,'chrome'),(998,1080,160,'dark'),
                      (1080,1420,158,'hull'),(1420,1461,161,'black'),(1461,1750,158,'steel'),
                      (1764,1845,166,'slate'),(1845,1950,171,'dark')):
        hyd.pipe((2550,0,z0),(2550,0,z1),r,m,n=24)
    for s in (-1,1):
        for i in range(3):
            x=2360+i*41
            y=s*(148+i*4)
            hyd.pipe((x,y,502),(x,y,1890),12,'chrome' if i==1 else 'copper',n=10)
            for z in (547,774,1110,1458,1744):
                hyd.pipe((x,y,z),(x,y,z+16),16,'dark',n=8)
        for z in (549,1110,1458,1746):
            steel.box((2430,s*135,z),(266,78,12),'dark',cut=6)
        # Large twin rams behind the thinner paired linkage struts.
        x,y=2715,s*106
        for z0,z1,r,m in ((396,510,59,'dark'),(510,587,67,'steel'),(587,864,52,'chrome'),
                        (852,890,69,'black'),(889,956,74,'slate'),(956,1227,67,'hull'),
                        (1227,1435,63,'silver'),(1435,1546,77,'steel'),
                        (1546,1810,57,'chrome'),(1810,1950,68,'dark'),(1950,2090,77,'steel')):
            hyd.pipe((x,y,z0),(x,y,z1),r,m,n=12)
        for z in (520,561,929,1182,1233,1480,1547,1827,1918):
            hyd.pipe((x,y,z),(x,y,z+12),77,'dark',n=12)
            hyd.pipe((x,y,z+13),(x,y,z+20),73,'silver',n=12)
        for i in range(3):
            x0,y0=2645+i*13,s*(159+i*5.6)
            wire.tube([(2550,y0,424+i*15),(x0-16,y0,424+i*15),(x0,y0,459+i*15),
                       (x0,y0,1670-i*19),(x0-27,y0,1704-i*19),(2480,y0,1704-i*19)],5.5,'copper' if i==0 else 'steel',n=7)
        for z in (568,1033,1378,1536):
            detail.box((2640,s*141,z),(145,72,12),'slate',cut=5)
        # Open side frames and hinged braces at the low end of each jack.
        steel.beam((2580,s*93,330),(2850,s*93,602),90,126,'steel')
        steel.beam((2575,s*93,347),(2855,s*93,627),58,120,'pale')
        _section(armor,[(2565,326),(2620,320),(2885,560),(2885,722),(2837,754),
                        (2795,694),(2795,589),(2565,382)],s*157,s*182,'slate',axis=1)
        for xa,za,r in ((2640,391,44),(2831,647,56),(2853,1685,71),(2685,1828,42)):
            for r0,r1,r2,m in ((105,181,r,'black'),(179,193,r*.82,'steel'),(193,199,r*.51,'silver')):
                detail.pipe((xa,s*r0,za),(xa,s*r1,za),r2,m,n=12)
        # Raised pad on the casing for a short service catwalk.
        steel.box((2740,s*117,1780),(465,148,61),'steel',cut=21)
        _section(armor,[(2490,1720),(2640,1630),(2920,1630),(2980,1690),(2980,1771),
                        (2750,1800),(2480,1870)],s*95,s*156,'hull',axis=1)
        _section(steel,[(2580,1725),(2665,1660),(2892,1660),(2938,1690),(2938,1748),
                        (2680,1748)],s*156,s*161,'black',axis=1)
        for j in range(5):
            x=2680+j*43
            detail.beam((x,s*164,1665),(x+37,s*164,1740),15,19,'steel')
        detail.box((2460,s*153,1390),(104,40,153),'slate',cut=15)
        for j in range(5):
            detail.box((2450,s*176,1347+j*20),(65,11,7),'void')
        # Hinged upper side links, with the chrome shaft entering a stepped sleeve.
        p=(2700,s*154,1944)
        q=(2950,s*154,1562)
        steel.beam(p,q,55,55,'dark')
        hyd.pipe(p,q,28,'chrome',n=10)
        q2=(2835,s*154,1738)
        hyd.pipe(p,q2,41,'hull',n=10)
        hyd.pipe((2826,s*154,1752),q2,47,'steel',n=10)
        steel.beam((2870,s*188,1875),(3000,s*188,1570),30,31,'slate')
        for j in range(2):
            y=s*(182+j*13)
            x=2890+j*18
            wire.tube([(2740,y,1527+j*16),(x-20,y,1484+j*16),(x,y,1447+j*16),
                       (x,y,886-j*13),(x-28,y,849-j*13),(2720,y,817-j*13)],
                      6,'black' if j==0 else 'chrome',n=7)
        for z in (944,1190,1377):
            detail.box((2890,s*178,z),(110,49,18),'dark',cut=6)

    # The long center blade changes section over its length, true sloping metal,
    # with an articulated shoulder and narrow elongated recesses.
    _post(steel,[(443,2755,0,173,151,28),(505,2775,0,251,202,38),
                 (601,2840,0,327,284,53),(824,2840,0,327,284,53),
                 (906,2815,0,305,244,36),(1450,2815,0,305,244,36),
                 (1550,2845,0,331,328,53),(1660,2845,0,331,328,53),
                 (1810,2750,0,340,253,41),(2070,2705,0,327,220,38)],'dark')
    _post(armor,[(490,2890,0,74,154,28),(630,2990,0,81,297,31),
                  (794,2990,0,81,297,31),(850,2961,0,72,235,19)],'hull')
    _panel(armor,3030,0,705,13,203,146,'slate',16)
    _panel(detail,3038,0,707,7,141,73,'void',10)
    for i in range(9):
        detail.box((3043,(i-4)*14,706),(15,7,64),'steel',ry=.11)
    for s in (-1,1):
        armor.box((2930,s*141,712),(198,42,224),'steel',cut=18)
        _panel(armor,2993,s*121,1130,79,104,592,'slate',46)
        _section(armor,[(s*45,1020),(s*45,1313),(s*77,1416),(s*140,1416),
                        (s*161,1396),(s*161,936),(s*122,893),(s*72,893)],
                 3005,3038,'hull' if s==1 else 'pale')
        _panel(detail,3038,s*109,1155,9,46,355,'steel',10)
        _panel(detail,3044,s*109,1155,6,23,317,'void',6)
        for i in range(4):
            z=1020+i*86
            detail.box((3047,s*109,z),(8,19,46),'slate')
            detail.box((3048,s*109,z+32),(8,20,5),'ochre' if i%2 else 'silver')
        for z in (930,1380):
            armor.box((2980,s*175,z),(157,29,77),'dark',cut=10)
            detail.box((2990,s*186,z),(98,18,37),'steel',cut=5)
            lights.box((3017,s*197,z+6),(30,6,4),'lamp')
        for z in (874,1447):
            armor.box((3004,s*106,z),(61,182,27),'black',cut=5)
            armor.box((3017,s*106,z+1),(42,172,13),'pale',cut=5)
            for j in range(4):
                detail.box((3041,s*(55+j*39),z+1),(7,8,8),'silver')
    _panel(steel,2975,0,1158,27,113,602,'black',24)
    for i in range(3):
        y=(i-1)*25
        hyd.pipe((2998,y,812),(2998,y,1492),10,'chrome' if i!=1 else 'copper',n=9)
        for z in (884,1025,1277,1430):
            hyd.pipe((2998,y,z),(2998,y,z+9),13,'dark',n=8)
    armor.box((2995,0,827),(92,162,64),'slate',cut=14)
    armor.box((2995,0,1484),(92,182,80),'steel',cut=18)
    _post(armor,[(1466,2920,0,116,244,32),(1543,2988,0,121,340,35),
                 (1613,2988,0,121,340,35),(1730,2935,0,118,294,32)],'hull')
    _panel(detail,3045,0,1574,22,291,112,'slate',18)
    _panel(detail,3057,0,1574,8,200,83,'dark',13)
    _wheel(detail,3057,0,1573,41)
    for s in (-1,1):
        for i in range(4):
            detail.box((3062,s*(58+i*12),1573),(10,5,56),'silver',ry=-.1)
        for z in (690,1599):
            _signal(lights,3043 if z<1000 else 3052,s*122,z,'beacon',4.2)

    # Maintenance platforms in three tiers. Their scale reads at near and far range.
    for z,x0,x1,w in ((516,2670,2980,354),(798,2890,3062,382),
                     (1441,2820,3062,392),(1810,2630,3020,405)):
        c=(x0+x1)*.5
        steel.box((c,0,z),(x1-x0,w,19),'dark',cut=19)
        armor.box((c,0,z+9),(x1-x0+2,w+1,6),'steel',cut=17)
        for s in (-1,1):
            y=s*(w*.5-4)
            for z2 in (z+19,z+28):
                rail.box((c,y,z2),(x1-x0-16,2.2,2),'steel')
            for j in range(6):
                rail.box((x0+13+(x1-x0-26)*j/5,y,z+21),(2,2,19),'pale')
            rail.beam((x0,y*.89,z-109),(x1-19,y*.89,z-9),13,21,'slate')
            lights.box((x1-12,y,z-6),(13,5,5),'ice' if s==1 else 'lamp')
            for j in range(3):
                rail.box((x1-17,y*.65+s*7*j,z-21),(18,4,30),'slate')
            if z in (798,1441):
                _hazards(detail,x1+.5,s*134,z-1,55,10,13,'ochre')
                lights.box((x1+3,s*94,z+6),(4,19,3.5),'lamp' if z<1000 else 'ice')
        if z==1810:
            for z2 in (z+19,z+28):
                rail.box((x1-3,0,z2),(2,w-34,2),'steel')
            for j in range(14):
                rail.box((x1-3,(j-6.5)*27,z+21),(2,2,19),'silver')
            for s in (-1,1):
                _signal(lights,x1-7,s*(w*.5-26),z+12,'beacon',4.8)

    # Gaps carry drooping cable loops, junction cabinets and mixed work lamps.
    for s in (-1,1):
        for j in range(4):
            a=2480+35*j
            z=1618-j*19
            y=s*(166+4*j)
            wire.tube([(a,y,1788),(a-3,y,z+83),(a+13,y,z+30),(a+54,y,z+5),
                       (a+102,y,z),(a+146,y,z+16),(a+178,y,z+57),(a+189,y,1790)],
                      3.75 if j<2 else 2.75,'black' if j%2 else 'copper',n=6)
        for z in (734,1244,1745):
            x=2741 if z<1600 else 2807
            detail.box((x,s*162,z),(157,59,87),'dark',cut=12)
            for j in range(5):
                w=rng.choice((13,18,20))
                xx=x+(j-2)*29
                detail.box((xx,s*192,z+rng.uniform(-6,6)),(w,17,rng.randint(33,70)),rng.choice(('slate','steel','hull','pale')),cut=2)
                if rng.random()<.65: lights.box((xx,s*202,z+11),(w*.66,4,5),rng.choice(('amber','dim','window','lamp')))
            for j in range(3):
                lights.box((x-37+j*37,s*188,z-42),(12,7,5),'ice' if s==-1 else 'window')
    repeat([steel.finish('05  承压肋 · 钢骨与斜撑',parent),
            armor.finish('06  承压肋 · 浮动护甲',parent),
            hyd.finish('07  承压肋 · 双联减震柱',parent),
            detail.finish('08  承压肋 · 锁销与减速器',parent),
            rail.finish('09  承压肋 · 检修走道',parent),
            wire.finish('10  承压肋 · 补偿缆与旁通管',parent),
            lights.finish('11  承压肋 · 工位照明',parent)],SECTORS)


def _gallery(parent):
    wall,frame,plumb,rail,lights=[Batch() for _ in range(5)]
    rng=Random(701123)
    # Double-sided lattice enclosure behind the expansion joint.
    wall.box((2500,0,2076),(420,455,530),'black',cut=46)
    _panel(wall,2700,0,2086,144,538,410,'slate',35)
    _panel(wall,2771,0,2086,19,524,388,'dark',25)
    for j in range(-3,4):
        y=j*72
        plumb.pipe((2800,y,1852),(2800,y,2331),26,'steel' if j%3 else 'copper',n=10)
        for z in (1895,1993,2140,2264):
            plumb.pipe((2800,y,z),(2800,y,z+12),32,'black',n=8)
            plumb.pipe((2800,y,z+12),(2800,y,z+16),29,'silver',n=8)
        for z in (1932,2168):
            wall.box((2839,y,z),(36,56,82),'slate' if (j+z)%2 else 'hull',cut=9)
            for i in range(4):
                rail.box((2860,y,z-23+16*i),(10,39,6),'void')
            if j%2: lights.box((2867,y,z+36),(9,23,3),'window' if j>0 else 'ice')
        wall.box((2757,y,2184),(63,44,175),'dark')
    for s in (-1,1):
        wall.box((2828,s*282,2065),(219,41,508),'steel',cut=18)
        # Offset sweep of coupled fluid lines with four banks of clamp collars.
        for j in range(4):
            x=2860+9*j
            z=1843+31*j
            plumb.tube([(2720,s*134,1705+16*j),(x-42,s*134,1705+16*j),
                         (x,s*134,1747+16*j),(x,s*134,z-36),(x,s*163,z),
                         (x,s*227,z),(x,s*257,z+30),(x,s*257,2297)],
                        9,'chrome' if j in (1,2) else 'black',n=8)
        for k in range(3):
            y=s*(114+k*54)
            wall.box((2751,y,1791),(118,44,195),'hull' if k%2 else 'steel',cut=12)
            _panel(rail,2819,y,1787,22,34,143,'black',8)
            for j in range(5):
                rail.box((2830,y,1751+j*15),(12,30,4),'steel')
            lights.box((2829,y,1841),(12,22,6),'lamp')
        # Sloped under-frame parts echo the elbow at the top of every buttress.
        frame.beam((2520,s*181,1624),(2981,s*181,1900),38,57,'steel')
        frame.beam((2600,s*193,1653),(2942,s*193,1867),44,18,'hull')
        frame.beam((2580,s*229,1840),(2960,s*229,1840),44,42,'slate')
        for j in range(4):
            x=2608+j*83
            frame.beam((x,s*184,1673+j*51),(x,s*184,1841+j*2),16,21,'dark')
    # Lower and upper channels of each trapezoidal cage.
    for z,w in ((1865,565),(2040,598),(2097,610),(2310,627)):
        frame.box((2924,0,z),(222,w,27),'slate',cut=15)
        frame.box((3034,0,z),(22,w-17,13),'silver')
        frame.box((3014,0,z-16),(32,w-31,10),'dark')
        if z==2097: continue
        for j in range(5):
            y=(j-2)*108
            rail.box((2995,y,z-18),(48,30,28),'steel',cut=6)
            rail.box((3035,y,z-6),(29,17,33),'steel',cut=4)
            if (j+z)%3:
                lights.box((3051,y,z-5),(7,9,7),'ice' if j==2 or z==2040 else 'lamp')
    # Full-depth lateral bracing. Front chords are built up I beams.
    for s in (-1,1):
        for y0,y1,x0,x1,z0,z1 in ((281,312,2990,2990,1856,2313),
                                  (0,276,3008,3008,1865,2044),
                                  (277,132,3008,3008,2094,2310),
                                  (14,134,3008,3008,2094,2310)):
            p=(x0,s*y0,z0)
            q=(x1,s*y1,z1)
            frame.beam(p,q,24,39,'dark',up=(1,0,0))
            frame.beam((x0+18,s*y0,z0),(x1+18,s*y1,z1),35,11,'hull',up=(1,0,0))
            frame.beam((x0-18,s*y0,z0),(x1-18,s*y1,z1),35,11,'steel',up=(1,0,0))
        for y0,y1,z0,z1 in ((0,268,2032,1867),(274,146,2310,2096),(146,0,2096,2310)):
            frame.beam((2966,s*y0,z0),(2966,s*y1,z1),15,16,'steel')
        frame.box((2964,s*279,2096),(156,27,441),'hull',cut=8)
        for z in (1880,2040,2251):
            frame.box((3035,s*276,z),(40,75,55),'steel',cut=6)
            _wheel(rail,3049,s*276,z,19)
        plumb.pipe((2918,s*222,1878),(2918,s*222,2307),22,'steel',n=10)
        for z in (1915,2147,2250):
            plumb.pipe((2918,s*222,z),(2918,s*222,z+19),27,'slate',n=10)
        frame.beam((2750,s*265,2075),(3018,s*288,2170),17,21,'steel')
        for j in range(3):
            x=2905+17*j
            y=72+j*32
            plumb.tube([(x,s*19,2265-j*14),(x,s*y,2245-j*14),
                         (x,s*(y+21),2218-j*14),(x,s*(y+21),2079),
                         (x,s*(y+40),2047),(x,s*248,2047)],6,
                        'chrome' if j==1 else 'dark',n=7)
        for y in (64,186):
            rail.box((3000,s*y,2270),(78,81,36),'dark',cut=8)
            for j in range(4):
                rail.box((3041,s*y+(j-1.5)*17,2271),(9,14,24),'glass')
                if rng.random()<.64: lights.box((3047,s*y+(j-1.5)*17,2275),(5,12,6),'window' if y==186 else 'dim')
        # Welded hand rails along the open gap between truss floors.
        for z in (2059,2074,2086):
            rail.box((3038,s*161,z),(2.4,258,2.4),'steel')
        for j in range(11):
            rail.box((3038,s*(31+j*25.5),2071),(2.8,2.8,33),'pale')
    _panel(frame,3016,0,2086,45,48,458,'steel',13)
    _panel(frame,3043,0,2090,28,32,316,'hull',10)
    for z in (1937,2001,2110,2178):
        rail.box((3056,0,z),(13,31,9),'dark')
    _wheel(rail,3052,0,2064,31,'hull','amber')
    _ladder(rail,3024,246,2104,2300,12)
    repeat([wall.finish('12  悬廊 · 机组与副墙',parent),
            frame.finish('13  悬廊 · 双层桁架',parent),
            plumb.finish('14  悬廊 · 集束母管',parent),
            rail.finish('15  悬廊 · 梯架与阀箱',parent),
            lights.finish('16  悬廊 · 机房窗带',parent)],GAPS)

def _sleeve(parent):
    skin,rails,grate,lights=[Batch() for _ in range(4)]
    rng=Random(55431)
    # A 28-panel expansion cuff and the ribbed cooling grille just under the cap.
    for z0,z1,r,m in ((2320,2388,2917,'steel'),(2402,2463,2892,'slate'),
                        (2479,2712,2887,'hull'),(2720,2852,2864,'slate'),
                        (2866,2918,2898,'steel'),(2934,3110,2870,'black')):
        skin.ring(2668,r,z0,z1,m,n=7,a0=-HALF+.0016,a1=HALF-.0016)
    for z0,z1 in ((2464,2473),(2712,2719),(2852,2866),(2918,2934)):
        skin.ring(2743,2845,z0,z1,'dark',n=7,a0=-HALF,a1=HALF)
    # Broad composite upper plates; avoid a field of equally dense detail.
    for j in range(3):
        angle=STEP/3*(j-1)
        z0=2486
        z1=2711
        skin.lathe([(2875,z0),(2908,z0),(2927,z0+20),
                    (2927,z1-23),(2908,z1),(2875,z1)],
                   'hull' if j!=1 else 'pale',n=3,
                   a0=angle-STEP/6+.0021,a1=angle+STEP/6-.0021)
        for s in (-1,1):
            for z in (2511,2680):
                rails.box(polar(2929,angle+s*.026,z),(12,13,13),'steel',rz=angle)
    for s in (-1,1):
        a=s*(HALF-.014)
        skin.box(polar(2931,a,2620),(111,52,654),'steel',rz=a,cut=11)
        skin.box(polar(2988,a,2608),(36,46,528),'hull',rz=a,cut=12)
        for z in (2366,2473,2713,2893):
            rails.box(polar(2983,a,z),(68,71,39),'slate',rz=a,cut=9)
            rails.box(polar(3021,a,z),(14,55,23),'dark',rz=a)
        lights.box(polar(3027,a,2476),(12,17,6),'beacon',rz=a)
        skin.box((2872,s*156,2784),(25,196,95),'slate',cut=9)
        _panel(rails,2890,s*155,2785,25,152,62,'steel',12)
        _panel(rails,2905,s*155,2785,18,120,46,'void',10)
        for i in range(8):
            rails.box((2920,s*155+(i-3.5)*14,2788),(16,6,38),'steel',ry=-.14)
        lights.box((2916,s*155,2762),(7,57,3.7),'dim' if s==1 else 'window')
    for j in range(20):
        a=(j-9.5)*STEP/20
        x,y,z=polar(2964,a,3024)
        grate.box((x,y,z),(180,13,186),'steel' if j%4 else 'hull',rz=a,rx=.205)
        grate.box((x+85*cos(a),y+85*sin(a),z),(17,17,178),'hull' if j%4 else 'pale',rz=a,rx=.205)
        if j%4==2: lights.box(polar(2967,a,2952),(98,14,6),'ice' if j<10 else 'window',rz=a)
    for z,m,r in ((2921,'dark',3016),(2932,'hull',3049),(3118,'steel',3053),(3137,'pale',3055)):
        skin.ring(2780,r,z,z+10,m,n=8,a0=-HALF,a1=HALF)
    skin.box((2934,0,2419),(86,495,75),'steel',cut=16)
    _panel(rails,2975,0,2420,11,452,51,'black',6)
    for z in (2410,2431):
        _row(lights,2982,0,z,424,30,rng,.7,'window' if z==2410 else 'dim',h=5,d=5)
    for i in range(13):
        rails.box((2987,(i-6)*35,2421),(18,4,58),'slate')
    repeat([skin.finish('17  偏转井 · 分片护罩',parent),
            rails.finish('18  偏转井 · 滑轨锁扣',parent),
            grate.finish('19  偏转井 · 散热百叶',parent),
            lights.finish('20  偏转井 · 状态灯',parent)],SECTORS)


def _apron(parent,main,end,width,angles,tag):
    deck,paint,rail,lights,wires=[Batch() for _ in range(5)]
    rng=Random(9367+int(main))
    w=width*.5
    half=w-2
    start=2310
    mid=(start+end)*.5
    length=end-start
    # These road seams meet the bridge radial coordinates and paint numerically.
    deck.box((mid,0,659),(length,width-18,44),'steel')
    deck.box((mid,0,689),(length,width,17),'concrete')
    deck.box((mid,0,698.75),(length,width-16,2.5),'asphalt')
    # A narrow, raised expansion plate covers the join between two rotated
    # meshes, which otherwise land on different single-precision coordinates.
    deck.box((end,0,699.89),(.64,width-16,.30),'dark')
    deck.box((mid,0,702),(length,3,4),'hull')
    for s in (-1,1):
        deck.box((mid,s*half,702.5),(length,4,5),'steel')
        deck.box((mid,s*(half-4),699),(length,4,3),'hull')
        paint.box((mid,s*3,700.035),(length,.85,.07),'yellow')
        paint.box((mid,s*(half-10 if main else half-6),700.0375),(length,1,.075),'white')
        for y in ((26,49) if main else (22.5,)):
            for k in range(int((length-20)/41)):
                x=end-27.5-k*41
                paint.box((x,s*y,700.0425),(27,1,.085),'pale')
        for j in range(int((length-22)/22)):
            x=end-11-j*22
            rail.box((x,s*half,706.5),(1.5,2,6),'silver')
            lights.box((x,s*(half-1.1),706),(2,.5,1.1),'amber' if j%5 else 'beacon')
        for z in (706,708.5):
            rail.box((mid-5.5,s*half,z),(length-11,1,1),'steel')
        for j in range(4):
            x=end-74-106*j
            rail.box((x,s*half,706),(7,6,10),'dark',cut=1)
            rail.pipe((x,s*half,706),(x,s*half,740),.9,'steel',n=7)
            rail.beam((x,s*half,740),(x,s*(half-9),747),1.7,1.5,'hull')
            rail.box((x,s*(half-12),747),(4,10,2.7),'dark',cut=.7)
            lights.box((x,s*(half-12),745.4),(3,8,.9),'ice' if j%3 else 'lamp')
            lights.box((x,s*half,743),(2.4,2.4,1.8),'beacon')
        # Suspended utility carriers below the road.
        deck.box((mid,s*(w-11),637),(length,13,41),'hull')
        deck.box((mid,s*(w-10),614),(length,19,9),'slate')
        for j in range(4):
            y=s*(w-5-j*7)
            wires.pipe((start,y,606),(end,y,606),2.6,'steel' if j%2 else 'copper',n=7)
        for j in range(9):
            x=end-36-j*(length-66)/8
            deck.box((x,s*(w-15),622),(6,45,50),'dark',cut=2)
            rail.box((x,s*(w-8),674),(11,32,9),'pale')
            if j%2==0: lights.box((x,s*(w+7),666),(12,2,3),'window')
        rail.box((mid,s*(w-1),664),(length,4,4),'steel')
        # Emergency stop chevrons and crossbar lane-control signals.
        paint.box((2475,s*(w*.47),700.24),(2.4,w*.76,.3),'white')
        for j in range(6):
            x=2510+j*9
            paint.box((x,s*(w*.46),700.23),(2.5,w*.78,.3),'ochre')
        for y in ((14.5,37.5,60) if main else (12,32)):
            paint.box((2630,s*y,700.23),(11,1.9,.3),'white')
            for k in (-1,1):
                paint.box((2632+2*s,s*y+1.55*k,700.23),(6,1.3,.3),'white',rz=-s*k*.65)
    for j in range(2):
        x=2434+271*j
        for s in (-1,1):
            deck.box((x,s*(w-26),368),(75,36,563),'concrete',cut=9)
            deck.box((x,s*(w-26),496),(81,41,69),'steel',cut=9)
            deck.box((x,s*(w-26),183),(93,52,159),'hull',cut=10)
            rail.box((x,s*(w-6),385),(37,8,391),'dark')
            rail.box((x,s*(w-2),386),(18,9,349),'steel')
            for k in (-1,1):
                deck.beam((x+25*k,s*(w-24),476),(x+115*k,s*(w-24),632),28,25,'steel')
        for z in (250,525,585):
            deck.box((x,0,z),(66,width-25,22),'dark',cut=7)
        for k in (-1,1):
            deck.beam((x,k*(w-26),256),(x,-k*(w-26),520),15,21,'slate')
        deck.box((x,0,612),(121,width-8,34),'slate',cut=10)
    for x in (2461,):
        for s in (-1,1):
            rail.box((x,s*half,724),(7,6,51),'steel',cut=1)
            rail.box((x,s*half,710),(10,8,17),'hull',cut=2)
            rail.beam((x,s*half,738),(x,s*(half-9),753),5,6,'steel')
            lights.box((x+4,s*half,720),(1.8,3,8),'amber')
        for z in (747,755):
            rail.box((x,0,z),(6,width-2,2.8),'steel')
        n=int(width/9)
        for j in range(n):
            y=(j-n*.5)*9
            rail.beam((x,y,747+j%2*8),(x,y+9,755-j%2*8),1.6,1.6,'slate')
        for s in (-1,1):
            for y in ((15,38,61) if main else (12,31)):
                rail.box((x+4.7,s*y,750),(4.3,9.4,6.5),'black',cut=.8)
                rail.box((x+7.2,s*y,750),(1.5,8,5.8),'void',cut=.25)
                for k in (-1,1):
                    lights.box((x+8.1,s*y,750),(.55,5.4,.72),'beacon' if s==1 else 'amber',rx=k*.72)
    repeat([deck.finish(tag+'  接驳墩与分隔岛',parent),
            paint.finish(tag+'  进站标线',parent),
            rail.finish(tag+'  交通门架与栏杆',parent),
            wires.finish(tag+'  桥底载流架',parent),
            lights.finish(tag+'  路灯与停驶信号',parent)],angles)

def _door(parent,main,angles,tag):
    # A recessed bi-parting gate: nested Y-shaped pressure frame matching the
    # throat of the cargo galleries, a two-storey louvred top and flanking arms.
    wall,gate,act,trim,lights=[Batch() for _ in range(5)]
    rng=Random(87513+int(main))
    w=83 if main else 52
    h=149 if main else 127
    z=700+h*.5
    top=700+h
    _panel(wall,2268,0,905,226,319,593,'dark',45)
    _panel(wall,2348,0,869,97,2*w+79,385,'hull',31)
    _panel(wall,2396,0,z,37,2*w+34,h+32,'black',15)
    _panel(wall,2410,0,z,14,2*w+17,h+17,'steel',8)
    _panel(wall,2416,0,z,7,2*w+5,h+5,'void',3)
    # The blast doors clear the road markings and the inner edges of the booths.
    for s in (-1,1):
        _panel(gate,2419,s*(w*.5+.7),z,8,w-2,h-2,'slate',3)
        _panel(gate,2424,s*(w*.5+1.2),z,4,w-6,h-6,'hull',4)
        for j in range(4):
            z1=705+(h-12)*j/4
            gate.box((2426.5,s*w*.58,z1),(1,w*.79,1.5),'dark')
        _section(gate,[(s*1.5,top-6),(s*(w-19),top-6),(s*(w*.44),z+11),
                       (s*1.5,z+11)],2426,2429,'steel')
        _section(gate,[(s*3,top-9),(s*(w-25),top-9),(s*(w*.42),z+16),
                       (s*3,z+16)],2428,2430.5,'pale')
        _section(gate,[(s*(w-11),top-10),(s*(w-5),top-10),(s*(w-5),z+10),
                       (s*(w*.59),z+10)],2426,2429,'slate')
        gate.beam((2431,s*(w-14),top-2),(2431,s*w*.42,z+4),4.3,4.3,'white')
        gate.beam((2432,s*(w-7),top-16),(2432,s*w*.58,z+10),3,3,'steel')
        _panel(gate,2430,s*w*.235,z-23,5,w*.41,48,'dark',3)
        _panel(gate,2433,s*w*.235,z-23,3,w*.37,43,'steel',3)
        _panel(gate,2435,s*w*.235,z-18,2,w*.28,16,'slate',2)
        _panel(gate,2430,s*w*.704,z-17,4,w*.41,42,'steel',3)
        gate.box((2433,s*w*.704,z-17),(3,w*.41,4),'slate')
        gate.box((2434,s*2.5,z-9),(4,2,h-22),'silver')
        for j in range(3):
            xx=2434; yy=s*(w*(.48+.142*j)); zz=713
            gate.box((xx,yy,zz),(4,6,13),'dark')
            gate.box((xx+2.4,yy,zz),(1.4,4,8),'steel')
        for j in range(4):
            y=s*(w*.62+j*w*.081)
            gate.box((2433,y,top-39),(1.6,2,12),'ochre',rx=s*-.49)
        for z1 in (top-29,top-58,712):
            lights.box((2438,s*(w-5),z1),(1.8,2.6,6),'amber' if z1<760 else 'beacon')
        # The two actuator columns pivot out from curved steel side walls.
        y=w+6
        wall.box((2410,s*(y+16),z+16),(82,41,h+85),'slate',cut=12)
        wall.box((2453,s*(y+14),z+6),(21,32,h+51),'steel',cut=4)
        for j in range(3):
            y1=y+2+j*9
            act.pipe((2467,s*y1,692),(2467,s*y1,top+67),3.5,'chrome' if j==2 else 'black',n=8)
            for z1 in (713,777,top+21):
                act.pipe((2467,s*y1,z1),(2467,s*y1,z1+5),4.8,'slate',n=8)
        wall.box((2445,s*(y+17),716),(58,45,35),'steel',cut=7)
        _panel(wall,2469,s*(y+18),724,17,34,40,'dark',5)
        _panel(wall,2478,s*(y+18),731,6,27,19,'hull',4)
        for j in range(3):
            trim.box((2482,s*(y+9+j*9),734),(2,7,7),'glass')
            lights.box((2484,s*(y+9+j*9),735),(2,5,2),'ice' if j==1 else 'window')
        # Main hoist cassettes pinned above the blast shutter.
        yp=w-4
        wall.box((2412,s*yp,top+65),(102,41,130),'dark',cut=10)
        _panel(wall,2462,s*yp,top+62,24,35,111,'hull',8)
        _panel(trim,2474,s*yp,top+52,9,26,64,'black',6)
        _wheel(act,2482,s*yp,top+85,14)
        _wheel(act,2482,s*yp,top+40,9)
        act.beam((2484,s*yp,top+83),(2484,s*(yp+3),top+41),7,6,'pale')
        for j in range(2):
            p=(2460+j*10,s*(yp-5),top+27)
            q=(2442+j*10,s*(yp-20),z-29)
            act.pipe(p,q,3.2,'chrome',n=10)
            act.pipe(p,(2451+j*10,s*(yp-12),z+35),5,'steel',n=10)
        _panel(act,2454,s*(yp-21),z-25,19,15,28,'dark',4)
        _wheel(act,2464,s*(yp-21),z-23,6,'pale')
        act.beam((2444,s*(yp-21),z-30),(2422,s*(yp-21),z-30),9,7,'steel')
        for j in range(3):
            trim.box((2481,s*(yp-5+j*5),top+12),(8,2.2,15),'silver')
    # Broad ventilation grille behind a second, much finer bolted cage.
    wv=w-18
    _panel(wall,2410,0,top+53,79,wv*2,87,'black',7)
    _panel(wall,2452,0,top+47,14,wv*2,73,'void',4)
    n=9 if main else 6
    sp=wv*2/n
    for j in range(n):
        y=(j+.5)*sp-wv
        trim.box((2461,y,top+28),(8,sp-1.3,16),'steel',cut=1.5)
        trim.box((2466,y,top+28),(4,sp-4,6),'hull')
        for k in range(2):
            z1=top+39+k*21
            for s in (-1,1):
                trim.beam((2466,y+s*(sp*.5-.6),z1),(2466,y-s*(sp*.5-.6),z1+20),1.4,1.6,'steel')
            trim.box((2467,y+sp*.5,z1+10),(3,1.1,20),'pale')
        if j%3!=1:
            lights.box((2461,y,top+47),(2,sp*.6,4.2),'window' if j%2==1 else 'dim')
    for z1 in (top+14,top+38,top+59,top+81):
        trim.box((2465,0,z1),(12,wv*2+5,3.4),'hull')
    for y in (-wv*.57,0,wv*.57):
        trim.box((2457,y,top+9),(19,14,6),'dark')
        lights.box((2460,y,top+5),(12,11,2),'lamp')
    repeat([wall.finish(tag+'  承压门框',parent),gate.finish(tag+'  对开隔绝闸',parent),
            act.finish(tag+'  举升连杆',parent),trim.finish(tag+'  进风格栅',parent),
            lights.finish(tag+'  门扇警示灯',parent)],angles)


def _vestibule(parent):
    # Three-way arrivals vary in width, but their upper shields are interchangeable.
    wall,trim,lights,cable=[Batch() for _ in range(4)]
    rng=Random(44287)
    _post(wall,[(937,2267,0,303,258,27),(1002,2296,0,349,280,31),
                (1444,2296,0,349,280,31),(1508,2296,0,385,317,35),
                (1900,2296,0,385,317,35)],'dark')
    _panel(wall,2452,0,1237,65,214,539,'slate',23)
    _panel(wall,2480,0,1250,22,185,519,'hull',18)
    for s in (-1,1):
        points=[(s*4,1008),(s*41,1008),(s*81,1048),(s*81,1331),
                (s*52,1367),(s*52,1427),(s*4,1427)]
        _section(wall,points,2490,2497,'hull' if s<0 else 'pale')
        _section(trim,[(s*75,1392),(s*116,1353),(s*116,1461),(s*75,1461)],2483,2501,'steel')
        trim.beam((2500,s*12,1012),(2500,s*78,1085),6,7,'silver')
        for j in range(3):
            trim.box((2502,s*(23+j*16),1284),(9,9,69),'dark')
        for j in range(2):
            x=2470+j*29
            y=s*(117+j*4)
            cable.pipe((x,y,888),(x,y,1680),11,'chrome' if j==0 else 'steel',n=10)
            for z in (972,1134,1430,1607):
                cable.pipe((x,y,z),(x,y,z+18),14,'dark',n=8)
        for z in (976,1137,1433,1607):
            trim.box((2457,s*118,z),(124,49,14),'steel',cut=6)
        for j in range(3):
            x=2523+j*11
            y=s*(126-j*5)
            cable.tube([(2410,y,900+j*9),(x-24,y,900+j*9),(x,y,924+j*9),
                        (x,y,1312-j*14),(x-30,y,1342-j*14),(2350,y,1342-j*14)],
                        4.6,'black' if j%2 else 'copper',n=7)
        # Glassed inspection lifts and paired vertical service ladders.
        wall.box((2399,s*136,1346),(67,34,487),'slate',cut=14)
        trim.box((2436,s*136,1347),(12,16,454),'glass')
        for i in range(16):
            z=1155+24*i
            if rng.random()<.61: lights.box((2443,s*136,z),(6,13,5),'dim' if i%2 else 'window')
        _ladder(trim,2511,s*77,1466,1647,12)
    _panel(wall,2490,0,1522,44,251,119,'steel',13)
    _panel(trim,2514,0,1524,15,225,82,'black',9)
    for i in range(4):
        _row(lights,2524,0,1496+19*i,204,16,rng,.69,'dim' if i<2 else 'window',h=6,d=10)
    for y in (-108,-54,0,54,108):
        trim.box((2527,y,1525),(16,7,88),'steel')
    for z in (1461,1588):
        wall.box((2475,0,z),(189,284,19),'slate',cut=13)
        trim.box((2569,0,z),(5,231,10),'silver')
        for y in (-97,97): lights.box((2574,y,z),(7,35,5),'lamp' if z<1500 else 'ice')
    # Outrigger support for a catwalk below the gate; truss ledges rise over
    # the road, leaving its approach free.
    for s in (-1,1):
        trim.beam((2370,s*102,1343),(2560,s*102,1460),20,21,'dark')
        trim.beam((2370,s*102,1688),(2560,s*102,1597),18,21,'hull')
        for j in range(3):
            x=2525+16*j
            y=s*(65+j*14)
            cable.tube([(2470,y,1592),(x,y,1628),(x+21,y,1694),
                        (x+57,y,1742),(2750,y,1810)],5.5,'black' if j%2 else 'steel',n=8)
    repeat([wall.finish('21  门楣 · 上封板',parent),trim.finish('22  门楣 · 观测室',parent),
            lights.finish('23  门楣 · 窗带与检修灯',parent),
            cable.finish('24  门楣 · 贯通管路',parent)],GAPS)
    # The fourth interstice behind each leg is sealed with a pump bank.
    wall,plumb,lights=[Batch() for _ in range(3)]
    _panel(wall,2326,0,647,351,285,656,'steel',39)
    _panel(wall,2510,0,692,26,247,511,'black',18)
    for j in range(-3,4):
        y=j*33
        plumb.pipe((2542,y,446),(2542,y,922),14,'chrome' if j%2==0 else 'copper',n=10)
        for z in (502,643,848):
            plumb.pipe((2542,y,z),(2542,y,z+36),16,'dark',n=9)
            plumb.pipe((2542,y,z+25),(2542,y,z+31),18,'hull',n=9)
    for z in (437,590,782,929):
        wall.box((2476,0,z),(213,283,40),'slate',cut=19)
        _panel(wall,2584,0,z,14,211,28,'dark',7)
        _row(lights,2594,0,z,183,11,rng,.65,'window')
    for s in (-1,1):
        plumb.box((2532,s*118,698),(44,25,468),'hull',cut=8)
        plumb.beam((2450,s*87,401),(2570,s*87,500),33,54,'dark')
    repeat([wall.finish('25  泵房 · 密封盲板',parent),plumb.finish('26  泵房 · 回收管束',parent),
            lights.finish('27  泵房 · 检修窗',parent)],A)

def build(parent):
    _core(coll('01 · 地下城接口与主井',parent))
    post=coll('02 · 缓冲柱组  /  28 组',parent)
    _buttress(post)
    _blade_servicing(post)
    cage=coll('03 · 双层桁架廊',parent)
    _gallery(cage)
    _gallery_detail(cage)
    _sleeve(coll('04 · 上护筒与通风环',parent))
    vestibule=coll('05 · 中控室与阀组',parent)
    _vestibule(vestibule)
    main=coll('06 · 主点火闸  /  7 道',parent)
    side=coll('07 · 分流副闸  /  14 道',parent)
    _apron(main,True,2830,168,B,'28  主桥')
    _door(main,True,B,'29  中央闸')
    _apron(side,False,2862,100,SIDES,'30  旁桥')
    _door(side,False,SIDES,'31  旁闸')
    _entry_detail(main, True, B)
    _entry_detail(side, False, SIDES)
    _access(vestibule)


# Small-scale fittings are grouped by *sector*, not by bay, to avoid a repeating
# array of identical lights or equipment in the close-up view under the engine.
def _azimuth(b,angle):
    index=len(b.v)
    def rotate():
        u,v=cos(angle),sin(angle)
        b.v[index:]=[(x*u-y*v,x*v+y*u,z) for x,y,z in b.v[index:]]
    return rotate

def _stencil(b,x,y,z,height,num,mat='white'):
    # Cut stencil strokes. No external typeface or resource to pack.
    for i,n in enumerate(str(num)):
        y0=y+(i+.5-len(str(num))*.5)*height*.71
        for seg in ('abcdef','bc','abdeg','abcdg','bcfg',
                    'acdfg','acdefg','abc','abcdefg','abcdfg')[int(n)]:
            dy,dz,w,h={'a':(0,.45,.41,.09),'b':(.234,.225,.09,.35),
                       'c':(.234,-.225,.09,.35),'d':(0,-.45,.41,.09),
                       'e':(-.234,-.225,.09,.35),'f':(-.234,.225,.09,.35),
                       'g':(0,0,.41,.09)}[seg]
            b.box((x,y0+dy*height,z+dz*height),(.52,w*height,h*height),mat)

def _blade_servicing(parent):
    boxes,trim,cable,lights,foot=[Batch() for _ in range(5)]
    rng=Random(3818521)
    for index in range(4):
        rot=[_azimuth(b,HALF+STEP*index) for b in (boxes,trim,cable,lights,foot)]
        # Replace the scale-less butt end of the anchorage by a sectioned
        # concrete ramp carrying accessible drain channels and an inset slab.
        for s in (-1,1):
            foot.beam((2916,s*78,174),(2740,s*78,320),31,16,'slate')
            for j in range(7):
                t=j/7
                x=2916-t*176
                z=174+t*146
                foot.box((x+8,s*78,z+7),(10,24,5),'steel',ry=.69)
            for j in range(3):
                foot.box((2900-j*65,s*114,194+j*52),(21,20,10),'slate',ry=.69)
            foot.box((2927,s*111,147),(71,39,28),'dark',cut=8)
            if s==1 or index%2:
                lights.box((2965,s*111,149),(7,25,4),'lamp' if index in (1,3) else 'ice')
            _signal(lights,2943,s*111,159,'beacon',3.5)
        foot.beam((2940,0,170),(2742,0,335),93,24,'dark')
        foot.beam((2946,0,175),(2748,0,340),74,18,'hull')
        for j in range(8):
            y=rng.uniform(-26,26)
            foot.box((2935-j*23,y,197+j*19),(10,rng.uniform(11,32),4),'steel',ry=.69)
        _panel(foot,2950,0,138,26,137,41,'steel',8)
        _panel(foot,2967,0,138,13,111,27,'void',5)
        for j in range(9):
            foot.box((2973,(j-4)*11,138),(11,4,24),'slate')
        for j in range(2):
            x=2770+j*20
            cable.tube([(2630,-15+j*15,337),(x,-15+j*15,337),
                       (x+22,-15+j*15,364),(x+22,-15+j*15,422),
                       (x+8,-15+j*15,461),(2710,-15+j*15,512)],6,'black',n=7)

        # Small offset runners, interrupted panel joints, recessed lift rail,
        # tangential hoses and long stretches of untouched armour.
        for s in (-1,1):
            sign=s*(-1 if index in (0,2) else 1)
            y=s*109
            for j in range(4):
                z=1020+j*86
                # Piston chamber status indicators and clamp bolts.
                trim.box((3051,y-5,z+19),(4,3,5),'silver')
                trim.box((3051,y+5,z+19),(4,3,5),'dark')
                if rng.random()<.47:
                    lights.box((3052,y,z-5),(4,11,2.4),rng.choice(('lamp','amber','dim','window')))
            for z in (944,1358):
                trim.box((3039,y,z),(3,84,2.2),'dark')
                trim.box((3041,y,z+4),(6,54,2.9),'steel')
                for j in range(3):
                    trim.box((3041,y+(j-1)*21,z+10),(5,7,5),'slate')
            trim.box((3040,s*140,1158),(4,2,386),'slate')
            trim.box((3041,s*70,1168),(6,2,302),'steel')
            for h in (1040,1227,1264):
                trim.box((3042,s*145,h),(7,26,4),'dark')
                trim.box((3042,s*73,h),(7,22,4),'dark')
            # A bolted trimmer follows the slants of the armour's inside edge.
            for y0,y1,z0,z1 in ((54,54,1026,1310),(54,79,1310,1395),(54,75,1026,909)):
                trim.beam((3040,s*y0,z0),(3040,s*y1,z1),4,5,'steel')
            for j in range(11):
                z=958+38*j
                trim.box((3043,s*154,z),(9,8,10),rng.choice(('hull','slate','steel')))
                if j%3==0: trim.box((3049,s*154,z),(4,4,4),'silver')
            # One lift cabin per alternate bank, two exposed power bus runs.
            y1=s*163
            if sign>0:
                for j in range(2):
                    trim.box((3038,s*(163+8*j),1160),(11,5,452),'dark')
                z0=(994,1093,1270,1202)[index]
                _panel(boxes,3045,y1,z0,34,38,63,'steel',8)
                _panel(boxes,3061,y1,z0+3,15,29,43,'dark',6)
                for j in range(3):
                    _row(lights,3069.5,y1,z0-13+j*14,25,4,rng,.74,'window',h=4,d=2.6)
                trim.box((3047,y1,z0+33),(45,53,6),'pale',cut=2)
                trim.box((3047,y1,z0-32),(45,53,5),'slate',cut=2)
                _signal(lights,3057,y1,z0+36,'beacon',2.4)
            else:
                for j in range(2):
                    x=3042+j*7
                    y2=s*(162+j*6)
                    cable.tube([(2989,y2,1392),(x-9,y2,1392),(x,y2,1374),
                                (x,y2,951),(x-12,y2,940),(2940,y2,940)],
                               4 if j==1 else 2.8,'chrome' if j else 'black',n=7)
                for z in (980,1100,1280,1350):
                    boxes.box((3034,s*165,z),(48,23,11),'slate',cut=4)
                    trim.box((3059,s*166,z),(7,15,6),'silver')
            # Tiny, stacked personnel galleries on alternate heights.
            for z in (850,1422):
                x=3032
                y0=s*(110 if z<900 else 102)
                boxes.box((x,y0,z),(54,135,12),'dark',cut=5)
                boxes.box((x+3,y0,z+5),(56,131,6),'hull',cut=4)
                for q in range(9):
                    trim.box((3060,y0+(q-4)*14,z+14),(1.8,1.7,14),'silver')
                for q in (14,20):
                    trim.box((3060,y0,z+q),(1.7,113,1.8),'steel')
                if rng.random()<.76:
                    for q in range(3):
                        lights.box((3059,y0-18+17*q,z-4),(4,9,2.5),'window' if index%2 else 'dim')
            if sign<0:
                _panel(boxes,3040,s*103,1384,6,64,28,'slate',5)
                _stencil(trim,3043,s*103,1384,17,'0'+str(index+1))
            else:
                _hazards(trim,3039,s*100,1385,46,11,10,'ochre')
            # A service rack with occasional warning lights:
            # three channels between main upper sleeve and its support hinge.
            for z in (1555,1580,1614):
                trim.box((3049,s*124,z),(9,45,5),'steel')
                if rng.random()<.52:
                    lights.box((3055,s*126,z),(5,12,3),'lamp' if z>1560 else 'beacon')
            for j in range(2):
                x=2954+j*17
                y3=s*(150+11*j)
                cable.tube([(2870,y3,1481),(x,y3,1481),(x+25,y3,1506),
                           (x+25,y3,1616),(x,y3,1650),(2840,y3,1665)],
                           5,'steel' if j==1 else 'dark',n=7)
            # Housed work lights below the short outriggers.
            for z in (640,724):
                _panel(boxes,3041,s*99,z,15,45,17,'dark',4)
                if z==640:
                    _row(lights,3051,s*99,z,39,4,rng,.81,'window',h=4,d=6)
                else:
                    trim.box((3051,s*99,z),(7,25,4),'silver')
            for j in range(4):
                trim.box((3038,s*108,671+j*8),(8,26,3),'steel')
            for j in range(7):
                trim.box((3044,s*136,647+j*19),(8,9,9),'slate')
            # Axial rails pin down the lightly curved ram collar.
            for k in range(4):
                z=656+k*28
                trim.box((2745,s*157,z),(35,23,4),'dark')
        # Crossing repair hoses on the lower end of the deployment blade
        # and segmented guard housing for the central exposed pipes.
        for j in range(3):
            y=(j-1)*18
            cable.tube([(2770,y,429),(2867,y,419-j*9),(2947,y,441-j*8),
                        (2989,y,481-j*9),(3009,y,547),(2970,y,578)],6.5,'copper' if j==2 else 'black',n=7)
        for z in (946,1086,1305,1393):
            boxes.box((3014,0,z),(37,103,17),'steel',cut=6)
            for j in range(5):
                trim.box((3033,(j-2)*19,z),(7,11,9),'black')
            if rng.random()<.5:
                lights.box((3038,0,z),(4,8,5),'amber')
        # Narrow access hatch with inset glazing under the top console.
        _panel(boxes,3044,0,1485,12,133,39,'slate',7)
        _panel(trim,3052,0,1485,9,108,25,'void',5)
        _row(lights,3058,0,1486,97,9,rng,.68,'dim',h=5,d=4)
        for j in range(7):
            trim.box((3059,(j-3)*16,1486),(6,2.6,23),'hull')
        for f in rot: f()
    repeat([boxes.finish('32  肋板 · 检修升降架',parent),trim.finish('33  肋板 · 阀井与副缝',parent),
            cable.finish('34  肋板 · 跨接管与弯头',parent),lights.finish('35  肋板 · 设备灯组',parent),
            foot.finish('36  肋板 · 排水槽和缓冲楔',parent)],B)


def _gallery_detail(parent):
    trim,skin,rail,cable,lights=[Batch() for _ in range(5)]
    rng=Random(18700)
    for k in range(4):
        rot=[_azimuth(b,STEP*k) for b in (trim,skin,rail,cable,lights)]
        # Cable bundles mirrored around each diagonal strut; shorter connections
        # remain behind the face of the main lattice.
        for s in (-1,1):
            for j in range(4):
                x=2916+14*j
                y=s*(58+41*j)
                z=1849+7*j
                cable.tube([(2598,y,1801),(2792,y,1740-j*15),(x-97,y,1748-j*14),
                           (x-51,y,1769-j*8),(x-15,y,1801-j*6),(x,y,z)],
                           4.6 if j%2==0 else 6.2,'black' if j<3 else 'copper',n=7)
            for j in range(2):
                x=2988+14*j
                z=1935+j*27
                y=s*(165+25*j)
                cable.tube([(x,s*236,2018),(x,y,2000),(x,y-21*s,z+8),
                           (x,s*88,z),(x,s*67,z+11),(x,s*44,2031)],
                           5.5,'black' if j==0 else 'chrome',n=7)
            # Small lit windows behind upper diagonal braces.
            for j in range(2):
                y=s*(74+j*128)
                z=2164+19*j
                skin.box((2917,y,z),(107,91,82),'slate',cut=11)
                _panel(trim,2971,y,z,13,81,56,'void',6)
                for m in range(3):
                    _row(lights,2981,y,z-15+m*15,72,7,rng,.63,'window' if m%2 else 'dim',h=5,d=7)
                for m in range(4):
                    trim.box((2984,y+(m-1.5)*19,z),(9,2.6,53),'steel')
                for m in range(2):
                    trim.box((2985,y,z-31+m*62),(13,89,7),'hull')
            # Shock mounts follow the truss diagonals, cap rails top and bottom.
            for j in range(5):
                y=s*(56+j*45)
                z=1864+abs(y)*.65
                trim.box((3036,y,z),(9,8,16),'slate',rx=s*.58)
                trim.box((3042,y,z),(5,5,5),'silver')
            for j in range(3):
                y=s*(74+j*91)
                rail.box((3008,y,1840),(49,72,24),'slate',cut=6)
                rail.box((3033,y,1841),(10,56,15),'dark')
                if rng.random()<.7:
                    _row(lights,3040,y,1840,47,4,rng,.8,'window' if k%2 else 'dim',h=4,d=5)
                else:
                    _hazards(trim,3039,y,1842,40,9,10,'ochre')
                for m in range(3):
                    trim.box((3020,y-20+m*20,1823),(17,8,11),'steel')
            # Isolated hoist station on a third of the bays.
            if (k+(s==1))%3==0:
                y=s*241
                rail.box((3038,y,1973),(38,58,132),'dark',cut=7)
                _panel(trim,3054,y,1978,16,42,95,'steel',9)
                _panel(trim,3064,y,1978,8,33,66,'void',4)
                for m in range(6):
                    trim.box((3065,y,1957+m*9),(6,31,4),'hull')
                _signal(lights,3046,y,2036,'beacon',3)
                for m in range(3):
                    lights.box((3059,y-8+m*8,1920),(6,5,4),'amber' if m==1 else 'dim')
            # Continuous but nonuniform cap rail.
            for z in (2333,2342):
                rail.box((3023,s*148,z),(2,280,2),'hull')
            for j in range(11):
                rail.box((3023,s*(11+27*j),2334),(1.9,2,19),'steel')
            for j in range(4):
                y=s*(36+71*j)
                trim.box((3025,y,2313),(35,21,14),'dark')
                trim.box((3042,y,2313),(8,8,8),'silver')
                if rng.random()<.55:
                    lights.box((3047,y,2313),(6,6,5),'dim' if k%2 else 'lamp')
        for j in range(4):
            y=(-1.5+j)*99
            skin.box((2926,y,2026),(99,65,31),'steel',cut=5)
            skin.box((2978,y,2024),(17,49,18),'void')
            _row(lights,2990,y,2024,43,4,rng,.65,'window',h=3,d=8)
        for f in rot: f()
        # The upper assembly indexes half a bay from the gallery below.
        rot=[_azimuth(b,STEP*k+HALF) for b in (trim,skin,rail,cable,lights)]
        for s in (-1,1):
            # Sandwich strips on the moving segment, brass pipes and dim pinlights.
            for j in range(3):
                x=2928+11*j
                y=s*(248+7*j)
                cable.tube([(2842,y,2481),(x-23,y,2481),(x,y,2504),
                            (x,y,2672),(x-31,y,2703),(2840,y,2703)],4.3,
                           'copper' if j==0 else ('steel' if j==1 else 'black'),n=7)
            for z in (2519,2599,2654):
                skin.box((2933,s*260,z),(51,55,13),'slate',cut=5)
                trim.box((2961,s*260,z),(11,42,8),'silver')
            for z in (2749,2820,2844):
                trim.box((2987,s*284,z),(52,35,11),'slate')
            y=s*225
            skin.box((2921,y,2570),(36,26,77),'slate',cut=6)
            trim.box((2943,y,2570),(11,17,64),'dark')
            for j in range(6):
                trim.box((2949,y,2548+j*9),(7,16,4),'steel')
            for j in range(3):
                _panel(trim,2923,s*(122+j*32),2597,17,28,12,'slate',3)
            trim.box((2928,s*170,2554),(9,101,3),'dark')
            trim.box((2928,s*170,2640),(9,101,3),'dark')
            trim.box((2929,s*122,2597),(8,3,84),'steel')
            _panel(skin,2931,s*167,2597,9,66,49,'steel',7)
            _panel(trim,2937,s*167,2597,7,51,27,'slate',5)
            for j in range(3):
                trim.box((2942,s*167,2589+j*8),(5,32,3),'dark')
            # Small vent grilles set into the narrow strip beside the ridge.
            for j in range(2):
                a=s*(.017+j*.008)
                trim.box(polar(2885,a,2782),(51,16,94),'hull',rz=a,cut=5)
                trim.box(polar(2911,a,2782),(9,11,75),'dark',rz=a)
                for m in range(3):
                    trim.box(polar(2917,a,2766+m*16),(8,10,5),'steel',rz=a)
            rail.box((2980,s*153,2462),(45,249,8),'dark',cut=4)
            for z in (2471,2477):
                rail.box((2999,s*153,z),(2,241,2.2),'steel')
            for j in range(10):
                y=s*(35+j*26)
                rail.box((2999,y,2470),(2,2,16),'pale')
                if rng.random()<.28:
                    lights.box((3004,y,2464),(8,13,5),'window' if k%3 else 'dim')
        # Stencil each travelling plate with a small press number.
        _panel(skin,2930,0,2624,13,115,75,'hull',7)
        _panel(trim,2939,0,2624,9,104,63,'slate',5)
        _stencil(trim,2944,0,2626,34,'0'+str(4-k),'pale')
        _hazards(trim,2943,-1,2603,81,5,11,'yellow')
        for s in (-1,1):
            for y in (-37,37):
                trim.box((2945,y,2626+s*23),(5,5,5),'silver')
            trim.box((2935,s*60,2551),(16,23,17),'slate')
            trim.box((2943,s*60,2551),(6,16,11),'dark')
            if k!=3: lights.box((2949,s*60,2554),(7,9,4),'amber' if s>0 else 'dim')
        for f in rot: f()
    repeat([trim.finish('37  悬廊 · 面板与检修窗',parent),
            skin.finish('38  悬廊 · 机箱与管卡',parent),
            rail.finish('39  悬廊 · 护栏与升降舱',parent),
            cable.finish('40  悬廊 · 活接管线',parent),
            lights.finish('41  悬廊 · 值班室灯组',parent)],B)


def _entry_detail(parent,main,angles):
    # Millimetre lettering is unnecessary at this scale, but safety gates,
    # removable louvres, soffit trays, seals, and door travel guides still read.
    c=Batch()
    rng=Random(80820+int(main))
    y0=83 if main else 52
    w=84 if main else 50
    h=149 if main else 127
    top=700+h
    mid=700+h*.5
    for s in (-1,1):
        # Raised covers over the hinge-side electro-hydraulic service bundle.
        for j in range(4):
            x=2494+j*6
            y=s*(y0+13+j*5)
            c.tube([(2442,y,754+j*5),(x-13,y,754+j*5),(x,y,767+j*5),
                    (x,y,top+56-j*8),(x-21,y,top+77-j*8),(2380,y,top+77-j*8)],
                   1.8,'silver' if j<2 else ('copper' if j==2 else 'black'),n=7)
        for z in (793,815,top+9,top+40):
            c.box((2481,s*(y0+20),z),(69,28,5),'steel',cut=2)
            c.box((2518,s*(y0+20),z),(6,21,2.7),'hull')
            for j in (-1,1):
                c.box((2521,s*(y0+20+j*7),z),(2.2,2.2,2.2),'silver')
        for j in range(3):
            y=s*(y0+23+j*4)
            x=2484+j*5
            c.tube([(2470,y,717),(x,y,707),(x+9,y,683),(x+10,y,611),
                    (x+6,y,589),(x-22,y,574),(2407,y,574)],1.9,
                   'black' if j%2 else 'chrome',n=7)
        # Gate jamb work platform with handrails and a tiny two-storey lift bank.
        y=s*(y0+19)
        for z in (697,744):
            c.box((2466,y,z),(130,66,7),'slate',cut=4)
            c.box((2466,y,z+3.6),(131,67,1.9),'steel',cut=4)
            for q in range(11):
                c.box((2530,y-27+5.4*q,z+7.3),(.7,.7,5.5),'silver')
            for z1 in (z+7,z+10):
                c.box((2530,y,z1),(.7,56,.7),'steel')
            for k in (-1,1):
                c.box((2526,y+k*25,z-4),(9,7,4),'black')
                c.box((2531,y+k*25,z-5),(2,5,1.8),'ice' if k==1 else 'lamp')
                c.beam((2480,y+k*19,z-32),(2524,y+k*19,z-4),4,4,'dark')
            _hazards(c,2531,y,z,32,4,5,'yellow')
        _panel(c,2492,y,722,12,40,29,'steel',4)
        _panel(c,2500,y,724,7,36,21,'black',3)
        for j in range(3):
            y1=y+(j-1)*11
            for z in (720,728):
                c.box((2504,y1,z),(3.8,8.9,6),'glass')
                if rng.random()<.82: c.box((2506.5,y1,z+1),(1.5,8,2.2),'window' if j%2 else 'dim')
            c.box((2508,y1-5,724),(2,1.3,20),'slate')
        c.box((2508,y,713),(15,39,2),'dark',cut=1)
        c.box((2509,y,735),(18,42,2),'pale',cut=1.3)
        for j in range(4):
            z=717+5*j
            c.box((2512,y+s*23,z),(13,8,2.4),'hull')
        for k in (-1,1):
            c.box((2527,y+k*26,754),(6,5,8),'slate')
            c.box((2529,y+k*26,757),(4,4,2),'beacon')
        # Reinforced guide track, cap bolts, status row and the lower stem.
        for j in range(11):
            z=710+(h-20)*j/10
            c.box((2437,s*(y0-2),z),(8,5.3,6),'steel',cut=.8)
            c.pipe((2441,s*(y0-2),z),(2443,s*(y0-2),z),1.8,'silver',n=6)
        for z in (top-26,mid-8,718):
            yy=s*(y0-17)
            c.box((2432,yy,z),(10,11,5),'slate')
            c.box((2438,yy,z),(2,8,3),'dark')
            c.box((2439,yy,z),(2,5,1.2),'amber')
        for z in (top-9,mid+15,mid-12,mid-34,717):
            y1=s*7
            c.box((2435,y1,z),(6,8,6),'steel',cut=.8)
            c.box((2439,y1,z),(2,5,3),'slate')
        # Wear strips let the tapered door profile catch grazing light.
        c.beam((2434,s*(y0-18),top-4),(2434,s*(y0*.38),mid+6),1.4,1.9,'slate')
        c.beam((2434,s*(y0*.39),mid+7),(2434,s*(y0*.39),710),1.7,2.1,'steel')
        for z in (top-10,mid+25):
            for j in range(6):
                yy=s*(8+j*(y0*.34-8)/5)
                c.box((2432,yy,z),(2,1.8,1.8),'steel')
        # Narrow warning marking on the trunnion and lower door seam.
        for j in range(4):
            yq=s*(y0*.53+j*5.8)
            c.box((2433,yq,mid+5),(2.5,2.8,5.5),'ochre',rx=-.48*s)
        for j in range(4):
            yq=s*(10+j*4.2)
            c.box((2431,yq,708),(3.2,2,4.4),'white',rx=-.48*s)
        # A dim coloured door serial on its own raised plate.
        y1=s*y0*.249
        z1=top-24
        _panel(c,2432,y1,z1,3.6,y0*.35,18,'steel',2.4)
        _panel(c,2434,y1,z1,1.7,y0*.33,15,'slate',1.6)
        _stencil(c,2435,y1,z1,10 if main else 8,'03' if s==-1 else ('01' if main else '02'),'pale')
        # Small terminal and rail crop on the overhead traffic gantry.
        y1=s*(w-2)
        c.box((2467,y1,738),(8,7,9),'dark',cut=.9)
        c.box((2471,y1,738),(3,6,7),'hull',cut=.6)
        for j in range(3):
            c.box((2473,y1,736+j*1.8),(.9,5,1),'black')
        _signal(c,2461,y1,750,'beacon',1.65)
        for y2 in ((15,38,61) if main else (12,31)):
            c.box((2468,s*y2,753.7),(6,10.5,.95),'steel',cut=.3)
            c.box((2468,s*y2,746.4),(6,10.5,.75),'slate',cut=.3)
            for k in (-1,1):
                c.box((2469,s*y2+k*4.31,750),(2.1,.69,6.3),'hull')
        # Over-road sign with measured traffic width and illuminated lane strips.
        c.box((2461,s*w*.45,759),(6,w*.6,6.5),'steel',cut=.5)
        c.box((2465,s*w*.45,759),(3,w*.6-2,5.1),'dark')
        _stencil(c,2466.6,s*w*.45,759,4.3,'03' if s==-1 else '02')
        for k in (-1,1):
            c.box((2466.6,s*w*.45+k*w*.17,759),(1.1,w*.14,1.3),'dim' if s==1 else 'window')
        # Lower road barriers and clear delineation at the point of arrival.
        for j in range(4):
            x=2483+j*12
            y=s*(w-8)
            c.box((x,y,701.2),(6,2.1,2.5),'slate',cut=.55)
            c.box((x,y,702.2),(5.4,2.2,.85),'ochre')
            c.box((x+3,y,701.3),(1.1,1.4,.7),'window')
        for j in range(6):
            x=2476+j*61
            c.box((x,s*(w-1),683),(32,4,7),'dark')
            for k in range(4):
                c.box((x+(k-1.5)*6,s*(w+1.5),683),(4,2.2,4),'steel' if k%2 else 'window')
        for j in range(4):
            x=2450+j*86
            c.tube([(x,s*(w-7),657),(x+12,s*(w-3),630),
                    (x+41,s*(w-3),612),(x+72,s*(w-4),618),(x+77,s*(w-4),657)],1.7,'black',n=6)
    repeat([c.finish('42  主闸 · 勤务舱与交通信号' if main else '43  副闸 · 勤务舱与交通信号',parent)],angles)

def _access(parent):
    c=Batch()
    rng=Random(94992)
    for j in range(4):
        orient=_azimuth(c,j*STEP)
        for s in (-1,1):
            # The vertical covers above the gates have real hatches and deep
            # relief, broken up by a suspended work station at alternate levels.
            y=s*42
            for z in (1096,1254,1347):
                c.box((2498,y,z),(4,76,3),'slate')
                c.box((2499,y,z-4),(4,55,2),'steel')
            _panel(c,2499,y,1168,6,52,113,'steel',7)
            _panel(c,2502,y,1168,4,41,101,'slate',6)
            _panel(c,2505,y,1168,4,27,79,'hull',3)
            for i in (0,1):
                y1=s*(17+i*51)
                c.box((2503,y1,1183),(8,4,147),'steel')
                for k in range(7):
                    c.box((2508,y1,1115+21*k),(6,7,5),'dark')
            _panel(c,2508,y,1195,4,20,11,'black',2)
            for i in range(3):
                c.box((2511,y+(i-1)*6,1195),(3,4,3),rng.choice(('steel','window','dim')))
            for i in range(5):
                c.box((2509,y,1147+i*7),(7,21,3),'dark')
            for i in range(5):
                z=1305-i*9
                c.box((2506,s*39,z),(5,50,4),'steel')
            # Strapped feeder pairs with natural hanging spans.
            for i in range(3):
                y1=s*(80+6*i)
                x=2526+i*14
                c.tube([(2460,y1,1459),(x,y1,1424),
                        (x+17,y1,1366),(x+17,y1,1184),
                        (x+27,y1,1096),(x+26,y1,1054),
                        (x+12,y1,1010),(2480,y1,979)],
                       3.8,'black' if i!=1 else 'chrome',n=7)
            for z in (1040,1210,1374):
                c.box((2534,s*90,z),(104,31,11),'steel',cut=3)
                c.box((2586,s*90,z),(6,19,7),'hull')
                if rng.random()<.75: c.box((2590,s*90,z),(5,11,3),'lamp' if z>1200 else 'dim')
            z=(1134,1314,1209,1278)[j]+int(s)*27
            y1=s*107
            c.box((2542,y1,z),(139,62,15),'dark',cut=6)
            c.box((2554,y1,z+7),(111,63,5),'hull',cut=5)
            _panel(c,2560,y1,z+33,78,46,49,'steel',8)
            _panel(c,2602,y1,z+32,11,41,32,'black',4)
            for i in (0,1):
                _row(c,2610,y1,z+26+11*i,32,5,rng,.72,'window' if i else 'dim',h=4,d=5)
            c.box((2567,y1,z+59),(96,61,6),'hull',cut=8)
            _signal(c,2604,y1,z+62,'beacon',2.7)
            for y2 in (y1-21,y1+21):
                c.beam((2460,y2,z-89),(2601,y2,z-6),10,13,'slate')
            for i in range(3):
                c.box((2608,y1-14+i*14,z+10),(24,5,6),'steel')
            for i in range(6):
                c.box((2560+i*11,s*136,z+19),(2,2,22),'silver')
            c.box((2585,s*136,z+29),(61,2,2),'silver')
        # Hanging cables clear the central gantry and terminate in the jambs.
        if j!=2:
            for i in range(4):
                x=2453+i*9
                z=957+i*12
                c.tube([(x,-121,z),(x,-84,z-28),(x,-36,z-42),
                         (x,18,z-47),(x,49,z-39),(x,92,z-24),(x,121,z+6)],
                        2.3,'black' if i%2 else 'steel',n=7)
        _panel(c,2490,0,1420,29,93,38,'steel',5)
        _panel(c,2507,0,1420,11,78,26,'dark',3)
        _stencil(c,2513,0,1420,15,'0'+str(j+1),'pale')
        _hazards(c,2512,-27,1420,19,6,6,'ochre')
        _hazards(c,2512,27,1420,19,6,6,'ochre')
        orient()
    repeat([c.finish('44  主井 · 悬吊缆束与登高巡检舱',parent)],B)


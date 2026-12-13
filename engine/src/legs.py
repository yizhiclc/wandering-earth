# -*- coding: utf-8 -*-
"""Seven thrust-bearing outriggers. Mesh design in station coordinates, metres."""
from math import pi, cos, sin, atan2, hypot, sqrt
from random import Random
from bisect import bisect_right

from kit import Batch, coll, repeat, A

# Stations x, half-breadth, deck, soffit. A single bearing shoe meets the ring dam.
STATIONS = [
    (3800, 1790, 4200, 3060),
    (4130, 1985, 4200, 2980),
    (4500, 2162, 4195, 2920),
    (4880, 2345, 4135, 2855),
    (5200, 2460, 4080, 2790),
    (5460, 2280, 4035, 2740),
    (5800, 2030, 3960, 2680),
    (6170, 1790, 3870, 2600),
    (6530, 1630, 3750, 2500),
    (6980, 1550, 3600, 2365),
    (7360, 1530, 3470, 2240),
    (8440, 1530, 3092, 1870),
    (9570, 1520, 2697, 1470),
    (10610, 1510, 2330, 1100),
    (11680, 1500, 1950, 730),
    (12510, 1490, 1630, 350),
    (13200, 1490, 1350, 0),
    (13680, 1500, 1160, 0),
    (14170, 1500, 973, 0),
    (14700, 1510, 780, 0),
    (15100, 1520, 674, 0),
    (15470, 1520, 655, 0),
    (15810, 1520, 655, 0),
]
XS = [e[0] for e in STATIONS]


def _value(x, i):
    j = min(len(XS)-2, max(0, bisect_right(XS, x)-1))
    a, b = STATIONS[j], STATIONS[j+1]
    return a[i] + (b[i] - a[i]) * ((x-a[0])/(b[0]-a[0]))


def W(x): return _value(x, 1)
def T(x): return _value(x, 2)
def Z(x): return _value(x, 3)
def P(x, y, h=0): return (x, y, T(x)+h)
def S(s, x, d, h): return (x, s*(W(x)+d), T(x)+h)
def K(s, x, d, h): return (x, s*(W(x)+d), Z(x)+h)


def outline(x0, x1, y0, y1, c=0):
    if c <= 0:
        return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    c = min(c, .47*abs(y1-y0), .47*abs(x1-x0))
    return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),
            (x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]


def _extrude(b, lo, hi, m):
    # lo and hi are matching cross sections. Orient the entire shell in one pass.
    n = len(lo)
    dx,dy,dz = (hi[0][j]-lo[0][j] for j in range(3))
    if sum(dx*(y-c)*(z+f)+dy*(z-f)*(x+a)+dz*(x-a)*(y+c)
           for (x,y,z),(a,c,f) in zip(lo,lo[1:]+lo[:1])) < 0:
        lo,hi = lo[::-1],hi[::-1]
    ff = [tuple(range(n-1,-1,-1)), tuple(range(n,2*n))]
    ff += [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    b.mesh(lo+hi,ff,m)


def plate(b, xy, a, h, m, s=1):
    # Split the lid at changes in slope. A single n-gon here would cut into the
    # underlying deck, causing flashes at the bearing collar and shoulder.
    x0=min(x for x,y in xy)
    x1=max(x for x,y in xy)
    breaks=XS[bisect_right(XS,x0+.00001):bisect_right(XS,x1-.00001)]
    if not breaks:
        _extrude(b, [P(x,s*y,a) for x,y in xy], [P(x,s*y,h) for x,y in xy],m)
        return
    loop=[(x,s*y) for x,y in xy]
    if sum((u-x)*(v+y) for (x,y),(u,v) in zip(loop,loop[1:]+loop[:1]))>0:
        loop=loop[::-1]
    def split(points,xmid):
        left=[];right=[]
        for (x,y),(u,v) in zip(points, points[1:]+points[:1]):
            if x<=xmid:left.append((x,y))
            if x>=xmid:right.append((x,y))
            if (x-xmid)*(u-xmid)<0:
                point=(xmid,y+(v-y)*((xmid-x)/(u-x)))
                left.append(point);right.append(point)
        return left,right
    pts={};ff=[];edges=set()
    for xmid in list(breaks)+[x1+1]:
        left,loop=split(loop,xmid)
        if len(left)<3:continue
        indices=[pts.setdefault(point,len(pts)) for point in left]
        for i,j in zip(indices,indices[1:]+indices[:1]):
            if (j,i) in edges:edges.remove((j,i))
            else:edges.add((i,j))
        ff.append(tuple(i*2 for i in reversed(indices)))
        ff.append(tuple(i*2+1 for i in indices))
    ff.extend((i*2,j*2,j*2+1,i*2+1) for i,j in sorted(edges))
    b.mesh([P(x,y,hgt) for x,y in pts for hgt in (a,h)],ff,m)


def panel(b,x0,x1,y0,y1,h,d,m,s=1,c=0):
    plate(b,outline(x0,x1,y0,y1,c),h-d,h,m,s)


def sideplate(b, s, xz, a, d, m):
    _extrude(b,[S(s,x,a,h) for x,h in xz],[S(s,x,d,h) for x,h in xz],m)


def spanel(b,s,x0,x1,h0,h1,d,depth,m,c=0):
    sideplate(b,s,outline(x0,x1,h0,h1,c),d-depth,d,m)


def deck_run(b,pts,wd,ht,m,s=1):
    for (x,y,z),(u,v,w) in zip(pts,pts[1:]):
        b.beam(P(x,s*y,z),P(u,s*v,w),wd,ht,m)


def ribsweep(b, rows, m):
    # x-stations in increasing order. yz section loops wind anticlockwise.
    n = len(rows[0])
    ff = [tuple(range(n-1,-1,-1)),tuple(range((len(rows)-1)*n, len(rows)*n))]
    for j in range(len(rows)-1):
        for i in range(n):
            k, l = j*n+i, j*n+(i+1)%n
            ff.append((k,l,l+n,k+n))
    b.mesh([pt for r in rows for pt in r],ff,m)


def step_between(x0,x1,dx):
    n=max(1,round((x1-x0)/dx))
    return [x0+(x1-x0)*(i/n) for i in range(n+1)]


def lerp(u, v, t):
    return tuple(a+(d-a)*t for a,d in zip(u,v))


def sleeve(b,p,q, intervals, sides=12):
    for t, u, r, material in intervals:
        b.pipe(lerp(p,q,t),lerp(p,q,u),r,material,n=sides)


def brace(b,p,q,w,h,m,up=(0,0,1)):
    b.beam(p,q,w,h,m,up=up)


def _textured_pipe(b,p,q,r,m,collar='steel',n=10):
    b.pipe(p,q,r,m,n=n)
    ln = max(1, sqrt(sum((a-d)**2 for a,d in zip(p,q))))
    k=min(.085, r*.78/ln)
    sleeve(b,p,q,[(0,k,r*1.22,collar),(1-k,1,r*1.22,collar)],n)


class Outrigger:
    def __init__(self,parent):
        self.parent=parent
        self.objects=[]
        self.R=Random(148232)
        self.lamps=Batch()
        self.pal=['hull','slate','steel','pale','hull','steel']
        self.inks=['dark','steel','hull','slate','pale','dark','hull']
        self.cabs=['dim','window','window','lamp','ice','dim','lamp','amber']
        self.zone=None

    def emit(self,b,name):
        ob=b.finish(name,self.zone)
        if ob is not None: self.objects.append(ob)

    def collection(self,name):
        self.zone=coll(name,self.parent)

    def body(self):
        self.collection('01  箱桁梁与底部防护')
        core,deck,liner,foot = Batch(),Batch(),Batch(),Batch()
        frames, floors, roof, belly = [],[],[],[]
        for x,w,t,z in STATIONS:
            # At the root several neighboring structural boxes meet as a fan.
            k=min(1,max(0,(x-4980)/1300))
            r=w-165-250*k
            if x>13200:
                r+= min(300,(x-13200)*.32)
            frames.append([(x,y,h) for y,h in [
                (-r+86,z+98),(r-86,z+98),(r,z+192),
                (r,t-207),(r-80,t-92),(-r+80,t-92),(-r,t-207),(-r,z+192)]])
            # The roof perimeter overhang and bottom girder are independent.
            roof.append([(x,y,h) for y,h in [
                (-w+55,t-155),(w-55,t-155),(w,t-99),(w,t-34),
                (w-27,t-16),(-w+27,t-16),(-w,t-34),(-w,t-99)]])
            u=w-76
            belly.append([(x,y,h) for y,h in [
                (-u+69,z),(u-69,z),(u,z+57),(u,z+144),
                (u-37,z+178),(-u+37,z+178),(-u,z+144),(-u,z+57)]])
            v = w - 540
            floors.append([(x,y,h) for y,h in [
                (-v,z+460),(v,z+460),(w-158,z+555),(w-163,z+613),
                (v-30,z+651),(-v+30,z+651),(-w+163,z+613),(-w+158,z+555)]])
        ribsweep(core, frames, 'dark')
        ribsweep(deck, roof, 'steel')
        ribsweep(liner, belly, 'slate')
        ribsweep(liner, floors[:-4], 'black')
        # Embed a material-rich cast base in the terrain after the arch ends.
        shoe=[]
        for x in [13200,13530,14170,14700,15100,15470,15810]:
            w,t = W(x)-26,T(x)
            shoe.append([(x,y,h) for y,h in [
                (-w+25,0),(w-25,0),(w,45),(w,t-165),(w-100,t-92),
                (-w+100,t-92),(-w,t-165),(-w,45)]])
        ribsweep(foot,shoe,'hull')
        self.emit(core,'主拱箱梁')
        self.emit(deck,'承重面板')
        self.emit(liner,'双层腹梁')
        self.emit(foot,'抗震墩')
        # Frame lines along the leading and trailing edge and alternating belly armor.
        a,c,ds,bay=Batch(),Batch(),Batch(),Batch()
        xx=step_between(4220,13120,375)
        for j,(x,y) in enumerate(zip(xx,xx[1:])):
            q,r=x+4,y-4
            wt=min(W(q),W(r))
            for i,(u,v) in enumerate([(-wt+190,-542),(-527,527),(542,wt-190)]):
                h=30 if i==1 else 16
                pts=outline(q,r,u,v,38)
                _extrude(a,[(t,l,max(0,Z(t)-h)) for t,l in pts],
                         [(t,l,Z(t)+15) for t,l in pts],['dark','slate','steel'][(j+i)%3])
            for s in (-1,1):
                for yr in (128,456):
                    c.beam(K(s,q,-yr,-8),K(s,r,-yr,-8),83 if yr==128 else 26,49,'hull')
            if j%2==0:
                c.beam((x,-wt+230,Z(x)-14),(x,wt-230,Z(x)-14),37,39,'black')
            if j%3==1:
                for f in (-1,1):
                    c.beam((q, f*103,Z(q)-16),(r,f*420,Z(r)-16),24,36,'dark')
        # Multiwall exposed edge also visible in plan, with stepped lip and cap trim.
        for s in (-1,1):
            for x,y in zip(XS[1:],XS[2:]):
                for d,h,wd,ht,m in [(-7,-50,41,51,'hull'),(-31,-120,27,34,'black'),(-65,-160,37,16,'steel')]:
                    ds.beam(S(s,x,d,h),S(s,y,d,h),wd,ht,m)
                if x < 13400:
                    for d,h,wd,ht,m in [(-92,108,70,60,'hull'),(-120,36,35,41,'dark')]:
                        ds.beam(K(s,x,d,h),K(s,y,d,h),wd,ht,m)
            for x in [5200,5480,5800,6170,6530,6980,7350,7850,8420,9000,9570,10100,
                      10610,11130,11680,12060,12510,12890,13200]:
                # Tapered supporting baffles inside the exposed truss channels.
                y=W(x)
                for edge in [x-43,x+43]:
                    pp=[(edge,s*(W(edge)-d),h) for d,h in [
                        (500,Z(edge)+128),(156,Z(edge)+128),(74,Z(edge)+253),
                        (74,T(edge)-250),(140,T(edge)-114),(500,T(edge)-114)]]
                    if edge==x-43: left=pp
                    else: _extrude(bay,left,pp,'steel')
        self.emit(a,'腹板装甲')
        self.emit(c,'底板加劲肋')
        self.emit(ds,'上下翼缘')
        self.emit(bay,'横向隔舱')


    def arcades(self):
        self.collection('02  结构腹地与检修层')
        R=self.R
        c,p,b,a,shields,power,bolts = [Batch() for _ in range(7)]
        for s in (-1,1):
            # Deep-inset double-level pressurization galleries. Broad parts create
            # horizontal reflections behind the sparse, strongly raked trusses.
            for x,y in zip(XS[4:17],XS[5:18]):
                throat=126 if x<5900 else 0
                for ht, d, wd, material in [(-262,-308,65,'slate'),(-451,-279,44,'silver'),
                                            (-778,-281,99,'dark'),(-911,-294,45,'steel'),
                                            (-534,-183,12,'copper'),(-565,-187,10,'brass'),
                                            (-989,-205,16,'copper')]:
                    u,v=S(s,x,d+throat,ht),S(s,y,d+throat,ht)
                    _textured_pipe(p,u,v,wd,material,'steel',n=10)
                for d, z, wi, he, mat in [(-135,-228,105,45,'steel'),(-142,-655,141,67,'dark'),
                                           (-72,-640,47,44,'hull'),(-110,-609,64,18,'pale'),
                                           (-122,-1030,82,57,'black'),(-118,-1002,87,20,'steel')]:
                    c.beam(S(s,x,d,z),S(s,y,d,z),wi,he,mat)
            # Each bulkhead is a service island broken up with its own hatches,
            # illuminated inspection floors and feeder plumbing.
            ends=[5270,5620,5940,6280,6570,6940,7410,7850,8340,8790,9200,9620,10110,
                  10610,11060,11590,12080,12540,13020,13450]
            for i,(x,y) in enumerate(zip(ends,ends[1:])):
                h=y-x
                d=-85 if x<6250 else -158
                spanel(b,s,x+19,y-19,-545,-278,d,130,'steel',37)
                spanel(b,s,x+43,y-43,-498,-323,d+13,26,'void',16)
                spanel(b,s,x+18,y-18,-951,-717,d-6,139,'dark',34)
                spanel(b,s,x+45,y-46,-916,-744,d+6,14,'black',14)
                for xi in (x+20,y-20):
                    # Inspection transfer lines with doubled upper flanges.
                    a.beam(S(s,xi,d+38,-530),S(s,xi,d+38,-269),42,39,'hull')
                    a.beam(S(s,xi,d+28,-984),S(s,xi,d+28,-688),36,36,'slate')
                for k in range(4):
                    t=-488+k*43
                    a.beam(S(s,x+39,d+25,t),S(s,y-39,d+25,t),20,11,
                           'steel' if k%2 else 'hull')
                for k in range(3):
                    t=-892+k*53
                    a.beam(S(s,x+41,d+27,t),S(s,y-41,d+27,t),22,18,'slate')
                # Some of these blocks are closed off with staggered blast shutters.
                closed=i%5==2
                if closed:
                    for k in range(7):
                        u=x+60+(h-120)*k/7
                        spanel(shields,s,u,u+(h-120)/7-4,-503,-323,d+41,23,
                               'hull' if k%3 else 'slate')
                else:
                    for z in [-467,-426,-384,-342]:
                        if R.random()<.28: continue
                        glow=R.choice(self.cabs)
                        for k in range(R.randint(2,4)):
                            start=R.uniform(x+52,y-115)
                            length=min(y-53-start,R.uniform(36,126))
                            for t in range(int(length/17)):
                                if R.random()<.23:continue
                                r=start+t*17
                                spanel(self.lamps,s,r,r+R.uniform(6,14),z,z+R.uniform(3.3,6.4),
                                       d+22,38,glow if R.random()<.78 else R.choice(self.cabs))
                if i%3!=1:
                    for z in (-874,-820,-767):
                        glow=R.choice(self.cabs)
                        for k in range(15):
                            if R.random()<.58:continue
                            r=x+66+(h-143)*k/15
                            spanel(self.lamps,s,r,r+R.uniform(6,15),z,z+R.uniform(3.5,7.5),
                                   d+19,39,glow)
                # Pressure doors, exterior ladder cage and balcony.
                xi=x+R.uniform(.19,.68)*h
                spanel(power,s,xi-39,xi+40,-970,-739,d+54,52,'steel',10)
                spanel(power,s,xi-32,xi+29,-957,-750,d+60,17,'dark',8)
                for u in [xi-20,xi+19]:
                    power.beam(S(s,u,d+72,-950),S(s,u,d+72,-779),10,13,'silver')
                    for z0 in (-937,-796):
                        power.beam(S(s,u,d+34,z0),S(s,u,d+73,z0),12,15,'hull')
                for j in range(9):
                    z=-939+j*20
                    power.beam(S(s,xi-22,d+77,z),S(s,xi+23,d+77,z),12,5,'pale')
                for u in [-96,-69,-42,-15]:
                    x0=y+u
                    power.tube([S(s,x0-24,d+24,-656),S(s,x0-24,d+65,-683),
                                S(s,x0,d+71,-711),S(s,x0,d+71,-892),
                                S(s,x0,d+29,-942)],7,'copper' if i%3==1 else 'steel',6)
                for j in [0,1]:
                    zh=-528-432*j
                    rail_d=-17 if x>6000 else 9
                    spanel(power,s,x+29,y-35,zh-17,zh,-17 if x>6000 else 10,158,'dark')
                    spanel(power,s,x+29,y-35,zh-4,zh+6,-12 if x>6000 else 16,12,'hull')
                    for k in range(8):
                        t=x+35+(h-77)*k/7
                        bolts.beam(S(s,t,rail_d,zh-12),S(s,t,rail_d,zh+26),4,4,'silver')
                    bolts.beam(S(s,x+30,rail_d,zh+26),S(s,y-34,rail_d,zh+26),5,4,'steel')
                    if i%3!=j:
                        for k in range(4):
                            t=x+42+k*28
                            self.lamps.box(S(s,t,rail_d+6,zh+2),(11,11,6),
                                           'amber' if k==0 else 'window')
            # Splayed vertical chords: most support the edge from low attachment
            # points and recede into the structure, leaving the galleries visible.
            for i,x in enumerate(ends):
                for j in (-1,1):
                    brace(c,S(s,x,-97,-150),S(s,x+j*123,-125,-625),46,43,'steel',(0,s,0))
                    brace(c,S(s,x,-107,-1050),S(s,x+j*131,-111,-638),43,40,'hull',(0,s,0))
                brace(c,S(s,x,-39,-97),S(s,x,-64,-1051),61,57,'hull',(0,s,0))
                spanel(c,s,x-43,x+44,-295,-142,-2,100,'slate',20)
                spanel(c,s,x-34,x+34,-1030,-918,-12,77,'dark',14)
                for zh in (-214,-566,-785,-966):
                    bolts.pipe(S(s,x,-34,zh),S(s,x,6,zh),17,'silver',n=8)
        self.emit(c,'腹梁纵桁与斜撑')
        self.emit(p,'循环介质高压总管')
        self.emit(b,'舱壁与百叶箱')
        self.emit(a,'检修楼层')
        self.emit(shields,'隔离舱闸')
        self.emit(power,'传力台与爬梯')
        self.emit(bolts,'临边栏杆与锚栓')

    def knuckles(self):
        self.collection('03  三角支架与铰接机构')
        posts,struts,links,mounts,rails,pins,gate,mark=[Batch() for _ in range(8)]
        for s in (-1,1):
            for i,x in enumerate([6750,8060,9580,10890,11880,13220]):
                # Outboard buttress with its vertical cheek and three projecting
                # triangle stays, including the distinctive bright center boss.
                d=282 if i not in (0,5) else 214
                t=-615
                point=S(s,x,d,t)
                cap=S(s,x,26,-41)
                toe=K(s,x,-70,78)
                for dx in [-98,98]:
                    a=S(s,x+dx,-39,-75)
                    b=K(s,x+dx,-85,103)
                    brace(posts,a,b,101,117,'steel',(0,s,0))
                    brace(posts,a,S(s,x+dx*.35,d-62,t),76,81,'hull',(0,s,0))
                    brace(posts,b,S(s,x+dx*.35,d-62,t),72,77,'hull',(0,s,0))
                    for j in (-1,1):
                        p=S(s,x+dx+j*25,-11,-95)
                        q=S(s,x+dx+j*25,-58,-1074)
                        posts.pipe(p,q,10,'silver',7)
                for u,v in [(cap,point),(toe,point)]:
                    posts.beam(u,v,107,125,'slate',up=(0,s,0))
                    for dx in [-52,52]:
                        posts.beam((u[0]+dx,u[1]+s*31,u[2]),
                                   (v[0]+dx,v[1]+s*31,v[2]),15,83,'pale',up=(0,s,0))
                # Diagonal top-bearer ties draw out a large open V.
                for j in (-1,1):
                    q=S(s,x+j*435,17,-89)
                    p=S(s,x+j*67,d-34,t+26)
                    struts.beam(q,p,82,117,'hull',(0,s,0))
                    struts.beam(S(s,x+j*420,52,-101),S(s,x+j*66,d+20,t+26),25,19,'silver',(0,s,0))
                    q1=S(s,x+j*285,-61,-1014)
                    p1=S(s,x+j*62,d-54,t-28)
                    struts.beam(q1,p1,57,81,'steel',(0,s,0))
                    p2=S(s,x+j*365,-35,t+36)
                    struts.pipe(p2,point,21,'black',10)
                    u,v=S(s,x+j*147,d-126,t-44),S(s,x+j*287,42,-389)
                    _textured_pipe(links,u,v,19,'chrome','steel',10)
                    p3=S(s,x+j*268,5,-138)
                    m=S(s,x+j*105,d-110,-480)
                    _textured_pipe(links,m,p3,29,'steel','dark',10)
                    # Narrow runners around each mounting shoe and bolt heads.
                    a=S(s,x+j*407,0,-78)
                    links.box(a,(124,91,106),'slate',cut=16)
                    for dx in (-29,29):
                        pins.pipe((a[0]+dx,a[1]+s*34,a[2]),(a[0]+dx,a[1]+s*59,a[2]),13,
                                  'silver',n=8)
                for offset0,offset1,r,mat in [(d-161,d+21,141,'dark'),(d+20,d+47,120,'steel'),
                                                (d+47,d+57,88,'black'),(d+56,d+79,72,'hull'),
                                                (d+78,d+85,38,'copper')]:
                    mounts.pipe(S(s,x,offset0,t),S(s,x,offset1,t),r,mat,20)
                for k in range(10):
                    theta=k*pi/5
                    x0=x+104*cos(theta)
                    z0=T(x)+t+104*sin(theta)
                    pins.pipe((x0,s*(W(x)+d+45),z0),(x0,s*(W(x)+d+58),z0),11,'silver',8)
                # Riveted deck fitting and a pair of hazard markers.
                w=W(x)
                panel(mounts,x-129,x+129,w-310,w+59,30,144,'slate',s,32)
                panel(mounts,x-93,x+93,w-276,w+44,56,40,'hull',s,19)
                for dx in (-47,47):
                    for dy in (-81,-178,-225):
                        u=P(x+dx,s*(w+dy),53); v=P(x+dx,s*(w+dy),68)
                        pins.pipe(u,v,11,'silver',8)
                for k in (-1,1):
                    self.lamps.box(S(s,x+k*64,49,25),(13,10,11),
                                   'beacon' if i%2==0 else 'ice')
                # Geometric stencil on the iron cheek.
                for k in range(5):
                    r=-135-k*45
                    sideplate(mark,s,[(x-82,r-23),(x-128,r-11),(x-128,r+8),(x-82,r-5)],23,27,
                              'yellow' if i%2 else 'white')
            for i,x in enumerate([7290,10180,12470]):
                t=-650
                # Heavy C-shaped shoes wrap around the arm at major load points.
                w=W(x)
                path=[S(s,x,-470,57),S(s,x,-98,49),S(s,x,120,-87),S(s,x,178,-243),
                      S(s,x,178,-787),S(s,x,95,-995),K(s,x,-120,25),K(s,x,-366,30)]
                # Last section bows inward to preserve clearance under the bridge.
                for j,(p,q) in enumerate(zip(path,path[1:])):
                    rails.beam(p,q,157,103,'dark',(0,s,1))
                    for dx in (-92,92):
                        rails.beam((x+dx,p[1],p[2]),(x+dx,q[1],q[2]),49,147,'hull',(0,s,1))
                # Segmented hydraulic tie-back castings.
                for h in (-212,-399,-649,-866):
                    spanel(gate,s,x-108,x+108,h-63,h+63,237,116,'slate',20)
                    spanel(gate,s,x-72,x+72,h-42,h+42,252,25,'steel',12)
                    for dx in (-38,38):
                        pins.pipe(S(s,x+dx,244,h),S(s,x+dx,271,h),14,'pale',8)
                for dx in (-39,39):
                    links.tube([(x+dx,y+s*67,z+21) for t0,y,z in path],17,'silver',10)
                for dx in (-143,143):
                    for r0,r1 in [(-200,-453),(-523,-765),(-796,-928)]:
                        _textured_pipe(links,S(s,x+dx,109,r0),S(s,x+dx,109,r1),32,'chrome','slate')
                panel(gate,x-167,x+167,w-369,w-64,110,95,'hull',s,52)
                panel(gate,x-131,x+131,w-310,w-107,122,17,'pale',s,26)
                panel(gate,x-96,x+96,w-275,w-141,124,4,'slate',s,18)
                for j in range(4):
                    x0=x-70+j*35
                    panel(mark,x0,x0+11,w-263,w-162,128,5,'white',s)
        for b,name in [(posts,'外侧钢柱'),(struts,'悬臂三角支架'),(links,'斜拉杆与油管'),
                       (mounts,'主销座'),(rails,'环抱式箍架'),(pins,'连接销与紧固件'),
                       (gate,'液压箍座'),(mark,'检修标记')]:
            self.emit(b,name)


    def root_bridge(self):
        self.collection('04  相邻支腿桥接榫')
        b,f,c,t=Batch(),Batch(),Batch(),Batch()
        phi=pi/7
        v=cos(phi); u=sin(phi)
        # An interlocking keystone on the bisector of every adjoining pair.
        def radial(x,y,z):
            x+=168
            return (x*v-y*u,x*u+y*v,z)
        def brick(ba,x,y,z,d,w,h,m,cut=0):
            ba.box(radial(x,y,z),(d,w,h),m,rz=phi,cut=cut)
        def relief(ba,pts,x0,x1,m):
            _extrude(ba,[radial(x0,y,z) for y,z in pts],
                     [radial(x1,y,z) for y,z in pts],m)
        brick(b,5350,0,3480,818,980,1040,'dark',94)
        relief(b,[(-520,3050),(-468,2945),(468,2945),(520,3050),(520,3903),
                  (405,4020),(-405,4020),(-520,3903)],5230,5770,'slate')
        relief(b,outline(-457,457,3020,3990,52),5640,5800,'black')
        brick(b,5570,0,4020,700,1082,92,'hull',83)
        brick(b,5650,0,4070,411,941,23,'pale',45)
        brick(f,5712,0,2976,175,960,105,'steel',27)
        brick(f,5778,0,3508,151,100,996,'steel',17)
        brick(f,5790,0,3936,138,971,54,'hull')
        brick(f,5801,0,3120,90,870,145,'hull')
        # Sloping shear key between the flanges of two neighboring legs.
        _extrude(b,[radial(4410,y,z) for y,z in [(-344,4060),(344,4060),(344,4230),(-344,4230)]],
                   [radial(5610,y,z) for y,z in [(-408,3916),(408,3916),(408,4080),(-408,4080)]],
                   'slate')
        _extrude(b,[radial(4870,y,z) for y,z in [(-485,2806),(485,2806),(485,3060),(-485,3060)]],
                   [radial(5730,y,z) for y,z in [(-432,2753),(432,2753),(432,3060),(-432,3060)]],
                   'dark')
        relief(f,[(-440,2818),(-370,2761),(370,2761),(440,2818),(440,3004),(-440,3004)],
               5510,5791,'steel')
        relief(c,outline(-377,377,2793,2902,29),5784,5802,'black')
        for dy in range(-336,337,32):
            brick(c,5804,dy,2848,21,14,96,'hull' if dy%3 else 'steel')
        for x in (4690,5250,5510):
            z=4230-(x-4410)*.125
            brick(f,x,0,z+23,111,636,64,'hull',18)
            brick(c,x,0,z+58,68,397,22,'steel',13)
            for off in (-262,-127,127,262):
                c.pipe(radial(x,off,z+53),radial(x,off,z+79),18,'silver',10)
        for off in (0,94,-94):
            p=radial(4450,off,4240);q=radial(5580,off,4099)
            _textured_pipe(c,p,q,30,'dark' if off==0 else 'steel','silver',12)
        for s in (-1,1):
            for y in [180,276]:
                c.beam(radial(4410,s*y,4243),radial(5598,s*y,4094),49,49,'hull')
            for x in (4490,4650,4820,5100,5350):
                z=4230-(x-4410)*.125
                for y in [213,240]:
                    brick(self.lamps,x,s*y,z+3,21,8,12,'dim' if x%3 else 'window')
            relief(f,outline(61*s,449*s,3215,3882,0),5784,5840,'slate')
            relief(f,[(s*81,3303),(s*407,3620),(s*407,3844),(s*288,3844),(s*81,3645)],
                   5831,5847,'dark')
            # Large caution stencil painted directly onto the sloping mounting doors.
            relief(f,[(s*68,3540),(s*68,3855),(s*380,3540)],5840,5850,'black')
            for k in range(4):
                z0=3550
                y0=86+k*62
                z1=3803-k*62
                if z1-z0>27:
                    relief(t,[(s*y0,z0),(s*(y0+29),z0),(s*(y0+91),z1-54),(s*(y0+62),z1-24)],
                           5850,5854,'yellow' if k in (0,2) else 'pale')
            # Raised outside lip surrounding the stepped triangular insert.
            for p,q in [((60*s,3860),(421*s,3503)),((415*s,3503),(71*s,3503)),
                        ((60*s,3860),(60*s,3503)),((428*s,3860),(428*s,3242))]:
                f.beam(radial(5858,*p),radial(5858,*q),36,28,'hull',(v,u,0))
            for z in (3235,3294,3374,3422):
                brick(c,5840,s*235,z,27,329,17,'steel')
            brick(f,5770,s*466,3513,140,86,810,'hull',18)
            for y0 in [132,365]:
                z0=3101
                for r,aa,bb,m in [(86,5775,5858,'dark'),(70,5857,5877,'hull'),
                                  (51,5877,5893,'steel'),(29,5893,5905,'black')]:
                    c.pipe(radial(aa,s*y0,z0),radial(bb,s*y0,z0),r,m,16)
            for z0 in [3325,3715]:
                brick(c,5832,s*494,z0,85,50,172,'dark')
                brick(c,5873,s*494,z0,31,40,109,'silver')
            for j in range(10):
                y=s*(72+35*j)
                brick(c,5830,y,3984,63,25,51,'steel')
                if j in (0,1,2,4,6,7):
                    brick(self.lamps,5865,y,3986,8,16,9,'ice' if j%3 else 'lamp')
            for z0 in range(3240,3911,92):
                c.pipe(radial(5831,s*465,z0),radial(5850,s*465,z0),16,'silver',8)
            # Four feeder lines in the exposed recess behind the keystone.
            for k in range(4):
                z=3190+k*144
                c.tube([radial(5480,482*s,z),radial(5675,547*s,z),
                        radial(5730,648*s,z),radial(5720,886*s,z)],36,'steel',10)
            for x in range(5550,5780,29):
                brick(c,x,s*192,4087,18,220,17,'steel')
        self.emit(b,'承推榫座')
        self.emit(f,'双面三角止动块')
        self.emit(c,'接口管线与压紧轮')
        self.emit(t,'危险区标识')

    def roof(self):
        self.collection('05  分层装甲及承推导轨')
        R=self.R
        body,layers,gaskets,relief,rails,pins,trim,grids = [Batch() for i in range(8)]
        for s in (-1,1):
            # Tiled shell follows the station profile, with regularly interrupted
            # busbar channels. Large uninterrupted panels contrast with the machinery.
            xx=step_between(4240,15190,416)
            for i,(x,y) in enumerate(zip(xx,xx[1:])):
                x+=4; y-=4
                pmin, pmax=W(x)-42,W(y)-42
                wt=min(pmin,pmax)
                m=R.choice(['hull','slate','steel','hull','hull','pale'])
                plate(body,[(x,8),(y,8),(y,pmax-32),(y-27,pmax),
                            (x+28,pmin),(x,pmin-40)],-52,5,m,s)
                for j,(v1,v2) in enumerate([(345,670),(691,wt-316),(wt-296,wt-77)]):
                    h=R.randrange(11,20)
                    panel(layers,x+10,y-10,v1,v2,h,h+10,R.choice(self.pal),s,21)
                    if j==2:
                        panel(gaskets,x+24,y-24,v2-34,v2-8,h+3,5,'dark',s,5)
                        if i%4==0:
                            for k in range(5):
                                x0=x+52+k*32
                                plate(trim,[(x0,v2-85),(x0+19,v2-85),
                                            (x0+45,v2-45),(x0+27,v2-45)],h-2,h+4,
                                            'ochre' if i%3 else 'white',s)
                    if j==1 and i%3==0:
                        panel(relief,x+37,y-36,v1+52,v1+141,h+5,10,'dark',s,21)
                        for q in range(11):
                            x0=x+52+q*26
                            panel(relief,x0,x0+11,v1+60,v1+133,h+12,9,'hull',s)
                    if j==0 and i%2==1:
                        panel(gaskets,x+35,y-36,v1+32,v2-42,h+8,11,'steel',s,34)
                        panel(relief,x+48,y-56,v1+49,v2-68,h+16,21,'hull',s,29)
            # A sequence of larger, diagonal wear plates under the retaining shoe.
            groups=[
                [(5620,728),(6140,728),(6840,1314),(6785,1521),(6360,1630),(5800,1910),(5580,1670)],
                [(6170,567),(7010,567),(7390,932),(7390,1350),(7080,1405),(6860,1190)],
                [(7375,860),(7720,565),(8390,565),(8670,786),(8670,1348),(7690,1348),(7375,1175)],
                [(8770,880),(9110,554),(9320,554),(9820,1046),(9820,1338),(9030,1338),(8770,1138)],
                [(10060,1055),(10560,604),(10880,604),(11460,1230),(11230,1355),(10060,1355)],
                [(11500,1320),(10990,698),(11320,580),(11990,580),(12370,1092),(12240,1318)],
                [(12420,1145),(12894,598),(13480,780),(13980,1366),(12630,1366)]]
            for j,xy in enumerate(groups):
                cx=sum(x for x,y in xy)/len(xy)
                cy=sum(y for x,y in xy)/len(xy)
                def shrink(t):
                    return [(cx+(u-cx)*t,cy+(v-cy)*t) for u,v in xy]
                plate(gaskets,xy,1,32,'dark',s)
                plate(layers,shrink(.958),25,48,'hull' if j%3 else 'pale',s)
                plate(layers,shrink(.78),44,54,'slate' if j%2 else 'hull',s)
                deck_run(trim,[(x,y,54) for x,y in shrink(.84)+[shrink(.84)[0]]],11,10,'pale',s)
            # Characteristic zigzag buttress profile, broad outside flanges and
            # repeated web cutouts. Interruptions expose crossmembers and shoulder lift.
            path=[(4750,1930,80),(5440,2010,83),(6120,1490,84),(6590,936,104),
                  (7060,602,113),(7580,600,125),(8850,566,128),(9710,650,120),
                  (10180,1305,115),(10690,1305,106),(11320,1250,104),
                  (12050,754,104),(12630,516,85),(13230,542,66),(13900,668,39)]
            for i,(u,v) in enumerate(zip(path,path[1:])):
                wid=151 if i not in (0,1) else 189
                length=hypot(v[0]-u[0],v[1]-u[1])
                n=max(3,int(length/63))
                normal=(-(v[1]-u[1])/length,(v[0]-u[0])/length)
                def rp(t,d,h):
                    x=u[0]+(v[0]-u[0])*t+d*normal[0]
                    y=u[1]+(v[1]-u[1])*t+d*normal[1]
                    return P(x,s*y,h+u[2]+(v[2]-u[2])*t)
                rails.beam(rp(0,0,-48),rp(1,0,-48),wid-38,138,'dark')
                rails.beam(rp(0,0,26),rp(1,0,26),wid,34,'hull')
                rails.beam(rp(0,0,42),rp(1,0,42),wid-31,19,'pale' if i%3==1 else 'hull')
                for v0 in (-1,1):
                    off=v0*(wid*.5-10)
                    rails.beam(rp(0,off,-87),rp(1,off,-87),29,36,'steel')
                    for j in range(n):
                        t=(j+.5)/n
                        grids.beam(rp(t,off,-90),rp(t,off,10),19,20,'steel')
                        if j%2==0:
                            pins.pipe(rp(t,v0*(wid*.5-30),-17),
                                      rp(t,v0*(wid*.5-30),63),9,'silver',8)
                        if j%3==0 and i not in (0,12):
                            self.lamps.box(rp(t,off+v0*12,-15),(8,8,8),
                                           R.choice(['window','dim','lamp','amber']))
                # Expansion segment bridging to the next section.
                x,y,h=v
                panel(rails,x-93,x+93,y-95,y+95,h+63,158,'steel',s,28)
                panel(trim,x-65,x+65,y-69,y+69,h+74,18,'pale',s,12)
                for off in (-1,1):
                    panel(trim,x-53,x+53,y+off*45-6,y+off*45+6,h+78,9,'dark',s)
            # Secondary staggered black channels — asymmetrical tone, symmetrical load.
            for j in range(2):
                ribbon=[(7010,1030+j*46,60),(8440,1030+j*46,60),(9010,546+j*46,63),
                        (9360,546+j*46,71),(9785,941+j*46,72),(9930,1290+j*46,77)]
                deck_run(relief,ribbon,29,36,'slate' if j else 'dark',s)
                ribbon2=[(10660,1106+j*54,61),(11000,965+j*54,64),(11500,635+j*54,63),
                         (11920,491+j*54,65),(12455,417+j*54,53)]
                deck_run(relief,ribbon2,34,34,'dark' if j else 'silver',s)
            # Lateral armor door seam ties.
            for x in range(6980,13300,280):
                for k in (-1,1):
                    u=P(x+k*44,s*(W(x)-113),-4)
                    v=P(x+k*44,s*(W(x)-113),36)
                    pins.pipe(u,v,12,'steel',8)
                panel(pins,x-55,x+55,W(x)-162,W(x)-142,26,30,'silver',s)
        for b,name in [(body,'斜铺壳板'),(layers,'搭接装甲'),(gaskets,'垫圈与嵌板'),(relief,'防护轮廓线'),
                       (rails,'放射形承推轨'),(pins,'压板与螺栓'),(trim,'磨耗条和检修色标'),(grids,'导轨腹肋')]:
            self.emit(b,name)


    def fan(self,b,gr,x0,y0,r,h,blades=18):
        """A sloped heat exchanger, inset into the adjacent armor."""
        def disk(a,r,h): return P(x0+r*cos(a),y0+r*sin(a),h)
        def ann(ri,ro,ht,dh,m,n=32):
            vv=[disk(i*2*pi/n,rd,z) for i in range(n) for rd,z in
                [(ri,ht-dh),(ro,ht-dh),(ro,ht),(ri,ht)]]
            ff=[(i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4)
                for i in range(n) for j in range(4)]
            b.mesh(vv,ff,m)
        def circle(rd,a,z,m,n=28):
            plate(b,[(x0+rd*cos(i*2*pi/n),y0+rd*sin(i*2*pi/n))
                     for i in range(n)],a,z,m)
        panel(b,x0-r*1.12,x0+r*1.12,y0-r*1.12,y0+r*1.12,h-9,h+46,'slate',1,r*.37)
        circle(r*1.04,h-30,h,'dark')
        circle(.93*r,h-7,h+4,'void')
        ann(.902*r,r*1.017,h+.26*r,r*.35,'hull')
        ann(.892*r,.91*r,h+.268*r,r*.1,'steel')
        ann(.923*r,.986*r,h+.27*r,r*.032,'pale')
        ann(.67*r,.69*r,h+.206*r,r*.143,'steel')
        circle(.22*r,h,h+.22*r,'silver',18)
        circle(.15*r,h+.218*r,h+.25*r,'dark',16)
        circle(.08*r,h+.24*r,h+.27*r,'hull',14)
        for k in range(blades):
            angle=2*pi*k/blades
            blade=[(angle,.19),(angle+.24,.89),(angle+.41,.87),(angle+.20,.19)]
            lo=[disk(a,u*r,h+.04*r) for a,u in blade]
            hi=[disk(a,u*r,h+v*r) for (a,u),v in zip(blade,(.15,.18,.072,.063))]
            _extrude(gr,lo,hi,'slate' if k%2 else 'steel')
        for j in range(6):
            q=j*pi/3
            gr.beam(disk(q,r*.14,h+r*.24),disk(q,r*.93,h+.242*r),
                    .045*r,.05*r,'hull')
        for i in range(20):
            q=i*pi/10
            gr.pipe(disk(q,.961*r,h+.26*r),disk(q,.961*r,h+.295*r),r*.026,'steel',6)

    def shoulder(self):
        self.collection('06  肩部传力轴与强冷风井')
        R=self.R
        shell,vent,blades,ties,bolts=[Batch() for i in range(5)]
        for s in (-1,1):
            # Transfer boxes and swept back intake shoulders.
            plate(shell,[(4594,520),(5040,448),(5220,553),(5230,1197),(5076,1580),
                         (4830,1660),(4530,1453),(4489,729)],5,88,'hull',s)
            plate(shell,[(5162,478),(5633,474),(6160,872),(5962,1408),(5547,1248),
                         (5152,866)],14,71,'dark',s)
            plate(shell,[(4770,1560),(5400,1270),(5790,1310),(5720,1757),
                         (5420,1960),(4815,1884)],4,74,'steel',s)
            # Axially ridged heat sink in the corners of each leg root.
            panel(shell,4614,5080,696,1420,110,47,'slate',s,54)
            panel(shell,4651,5045,745,1385,124,28,'black',s,23)
            for k in range(20):
                y=758+k*31
                blades.beam(P(4659,s*y,125),P(5032,s*y,125),12,28,'steel')
                if k%4==1:
                    for q in (4700,4911):
                        self.lamps.box(P(q,s*(y+15),125),(17,5,9),
                                       R.choice(['window','ice','lamp','amber']))
            for x1,x2 in [(4642,5044),(5044,4642)]:
                vent.beam(P(x1,745*s,151),P(x2,1384*s,151),43,35,'hull')
            for x,y,r,h in [(5238,1640,223,96),(5675,1471,143,110),(5500,1850,74,108),
                            (4880,1790,89,95)]:
                self.fan(vent,blades,x,s*y,r,h)
            # Main transverse piston and dual return bypasses.
            p=P(5077,s*560,220); q=P(6100,s*1420,202)
            shaft=[(0,1,79,'chrome'),(.035,.7,115,'steel'),
                   (.062,.135,141,'dark'),(.136,.402,133,'hull'),
                   (.414,.43,134,'slate'),(.58,.72,129,'slate'),
                   (.687,.71,134,'white'),(.84,.989,147,'hull'),(.935,.98,155,'dark')]
            sleeve(ties,p,q,shaft,20)
            for d in [0.22,.35,.5,.62,.78]:
                sleeve(ties,p,q,[(d-.015,d+.015,142 if d<.69 else 94,'silver')],20)
            for v in (-1,1):
                p0=P(5077+v*134,s*(560-v*133),146)
                p1=P(6100+v*134,s*(1420-v*133),139)
                _textured_pipe(ties,p0,p1,38,'steel','hull',12)
                for d in (.25,.6,.81):
                    sleeve(ties,p0,p1,[(d-.02,d+.02,52,'dark')],10)
            for x,y0,r in [(5086,542,172),(6080,1436,164)]:
                panel(shell,x-r*1.21,x+r*1.24,y0-r,y0+r,221,218,'slate',s,52)
                for rr,h0,h1,m in [(r,133,302,'dark'),(r*.94,282,333,'hull'),
                                   (r*.72,330,349,'steel'),(r*.42,344,366,'silver'),
                                   (r*.28,357,370,'slate')]:
                    ties.pipe(P(x,s*y0,h0),P(x,s*y0,h1),rr,m,20)
                for j in range(14):
                    a=j*pi/7
                    xx=x+cos(a)*r*.81
                    yy=s*y0+sin(a)*r*.81
                    z=T(x)+335
                    bolts.pipe((xx,yy,z-5),(xx,yy,z+12),11,'silver',8)
                for u in (-1,1):
                    a=P(x+u*50,s*(y0+r*.82),290)
                    self.lamps.box(a,(16,14,14),'beacon' if x>5400 else 'ice')
            # At the inner end a pair of pressure reservoirs sits high alongside the
            # main linear spine. Axial sectors are interrupted by manifold rings.
            for x0,y0,r in [(5370,778,50),(5400,938,37)]:
                p=P(x0,s*y0,127)
                q=P(x0+640,s*y0,120)
                sleeve(ties,p,q,[(0,1,r,'slate'),(.09,.14,r*1.2,'hull'),
                                 (.734,.78,r*1.2,'dark'),(.804,.88,r*1.13,'silver')],12)
            for x in [5160,5860,6370]:
                for d in [-1,1]:
                    q=P(x,d*182,166)
                    e=P(x+126,s*437,106)
                    _textured_pipe(ties,q,e,19,'steel','dark',8)
            # Local bridge to the annular plenum.
            for j in range(3):
                y=175+j*70
                ties.tube([P(4560,s*y,24),P(4590,s*y,185),P(4695,s*y,259),
                           P(4901,s*y,259),P(5014,s*y,144),P(5070,s*y,121)],25,
                          'copper' if j==1 else 'silver',10)
        panel(shell,4520,4910,-371,371,101,123,'dark',1,85)
        panel(shell,4617,5048,-263,263,139,65,'slate',1,57)
        for x in [4690,4740,4790,4840,4890,4940]:
            panel(vent,x,x+23,-255,255,163,34,'hull',1,6)
        for b,name in [(shell,'肩台复合装甲'),(vent,'强制散热风井'),(blades,'旋流叶片与护栅'),
                       (ties,'横向均载油缸'),(bolts,'传力轴止动螺帽')]:
            self.emit(b,name)


    def systems(self):
        self.collection('07  核心脊梁管廊')
        R=self.R
        base,pipes,gauges,grid,retainer=[Batch() for i in range(5)]
        xx=[4830,5260,5670,6230,6690,7340,7850,8330,8820,9400,9920,
            10400,11130,11620,12240,12800,13430,14000,14440,14890]
        for i,(x,y) in enumerate(zip(xx,xx[1:])):
            panel(base,x+3,y-3,-447,447,31,53,'dark' if i%2 else 'black',1,22)
            panel(base,x+19,y-19,-357,357,39,14,'void',1,12)
            panel(base,x+84,x+104,-258,258,83,59,'steel',1,6)
            for s in (-1,1):
                panel(base,x+10,y-12,319,431,80 if i<10 else 63,76,
                      'slate' if i%3 else 'steel',s,17)
                panel(base,x+17,y-20,421,442,73,30,'silver',s)
                panel(base,x+14,y-14,345,358,84,27,'dark',s)
                for j in range(5):
                    x0=x+37+(y-x-80)*j/4
                    panel(gauges,x0-12,x0+12,377,403,89,33,'pale' if j%3 else 'silver',s,6)
                if i%2==0:
                    for k in range(5):
                        x0=x+36+k*26
                        zg=80 if i<10 else 63
                        plate(gauges,[(x0,320),(x0+13,320),(x0+38,339),(x0+23,339)],
                              zg-4,zg+5,'yellow' if i%4==0 else 'white',s)
            for h,rd,m,off in [(113,53,'steel',0),(98,39,'slate',-101),(98,39,'hull',101),
                                 (78,24,'copper',-176),(78,24,'silver',176)]:
                a=P(x+3,off,h); b=P(y-3,off,h)
                _textured_pipe(pipes,a,b,rd,m,'dark',10)
                if i%2:
                    sleeve(pipes,a,b,[(.38,.415,rd+11,'silver'),(.45,.469,rd+6,'brass')],10)
            for s in (-1,1):
                for k in range(3):
                    t=232+k*34
                    p=P(x-3,s*t,73);q=P(y+4,s*t,73)
                    _textured_pipe(pipes,p,q,14,'steel' if k else 'silver','slate',8)
                if 2<=i<=6 or i in (10,14,16):
                    pipes.tube([P(x+56,s*430,45),P(x+56,s*388,169),P(x+116,s*319,207),
                                P(y-83,s*319,207),P(y-60,s*265,152),P(y-60,s*215,61)],
                               27,'slate' if i%3 else 'hull',10)
                    for q in [x+134,y-152]:
                        sleeve(pipes,P(q,s*319,207),P(q+22,s*319,207),[(0,1,36,'silver')],10)
        for i,x in enumerate([5030,5370,5570,5910,6150,6520,6750,6920,7280,7610,
                              7850,8140,8390,8720,10230,10470,10910,11310,11780,12990]):
            # Inverted U retaining saddles above the manifold.
            for s in (-1,1):
                panel(retainer,x-68,x+68,278,443,146,118,'hull',s,22)
                panel(retainer,x-40,x+40,291,382,178,54,'slate',s,11)
                retainer.beam(P(x,s*373,110),P(x,s*214,221),77,77,'steel')
                retainer.beam(P(x-28,s*355,132),P(x-28,s*214,259),18,28,'silver')
                if i%3==0:
                    for j in [-1,1]:
                        self.lamps.box(P(x+j*33,s*226,254),(9,13,11),'amber' if i%2 else 'ice')
            retainer.beam(P(x,-241,217),P(x,241,217),88,66,'slate' if i%2 else 'hull')
            retainer.beam(P(x,-219,250),P(x,219,250),64,12,'pale')
            for k in (-1,1):
                panel(gauges,x-29,x+29,k*183-18,k*183+18,265,23,'steel',1,6)
        # Two long grated catwalks. Lamps are nested near the pump nodes only.
        for s in (-1,1):
            for i in (1,3,4,5,6,7,8,11):
                x,y=xx[i],xx[i+1]
                p0,p1=x+12,y-12
                panel(grid,p0,p1,455,549,95,48,'dark',s,7)
                for j in range(15):
                    x0=p0+12+(p1-p0-25)*j/14
                    grid.beam(P(x0,461*s,96),P(x0,541*s,96),14,17,
                              'slate' if j%3 else 'hull')
                for y0 in [455,541]:
                    grid.beam(P(p0,y0*s,122),P(p1,y0*s,122),7,8,'silver')
                    for j in range(6):
                        x0=p0+(p1-p0)*j/5
                        grid.beam(P(x0,y0*s,82),P(x0,y0*s,124),6,6,'steel')
                if i%2:
                    for k in range(13):
                        if R.random()<.27: continue
                        x0=p0+20+(p1-p0-40)*k/12
                        self.lamps.box(P(x0,s*542,124),(13,7,7),R.choice(['dim','window','lamp','ice']))
        # Horizontal charging manifold, reservoirs and header I-beams.
        for i,x in enumerate([5660,6420,7320,7980]):
            for s in (-1,1):
                h=256 if i%2 else 235
                panel(base,x-142,x+142,228,511,h,204,'steel',s,46)
                panel(base,x-114,x+114,252,458,h+29,43,'hull',s,21)
                panel(base,x-83,x+83,282,433,h+35,18,'void',s,17)
                for j in range(8):
                    t=x-71+19*j
                    panel(grid,t,t+10,292,427,h+49,17,'slate' if j%2 else 'hull',s)
                for d in [-1,1]:
                    p=P(x+d*78,s*265,h+41)
                    q=P(x+d*78,s*70,h+41)
                    _textured_pipe(pipes,p,q,19,'silver','dark',8)
                    for j in range(3):
                        off=d*(120+j*27)
                        pipes.tube([P(x+off,s*195,84),P(x+off,s*195,227),
                                    P(x+off,s*275,264),P(x+off,s*542,264),
                                    P(x+off,s*589,179),P(x+off,s*589,78)],
                                   11,'copper' if j and i%2 else 'steel',8)
                # Distribution vanes around the outer launch of every other node.
                if i%2:
                    pts=[(x-183,631),(x+106,631),(x+262,786),(x+236,870),
                         (x-59,870),(x-183,746)]
                    plate(base,pts,26,130,'slate',s)
                    for j in range(6):
                        n=x-85+j*50
                        grid.beam(P(n,s*666,135),P(n+83,s*826,135),26,26,'hull')
        for b,name in [(base,'电力载流槽'),(pipes,'多路循环管'),(gauges,'检修锁帽与警示条'),
                       (grid,'悬空步道及格栅'),(retainer,'支管鞍座')]:
            self.emit(b,name)

    def telescope(self):
        self.collection('08  轴向伸缩承台')
        R=self.R
        lid, rails, shaft, clamp, internals=[Batch() for i in range(5)]
        # The long principal damper and its telescoping silver pushrods deliberately
        # run straight across two plating divisions, above the hydraulic manifold.
        for s in (-1,1):
            p=P(8350,s*164,276);q=P(10910,s*164,276)
            sleeve(shaft,p,q,[(0,1,83,'chrome'),(.015,.125,126,'slate'),(.07,.105,138,'silver'),
                              (.128,.205,102,'dark'),(.167,.182,122,'hull'),(.36,.82,119,'steel'),
                              (.37,.41,130,'pale'),(.763,.842,136,'hull'),(.898,.948,117,'dark'),
                              (.943,.99,144,'slate')],18)
            for k in range(8):
                t=.442+k*.04
                sleeve(shaft,p,q,[(t,t+.011,124,'silver' if k in (0,7) else 'hull')],16)
            for i,x in enumerate([8290,8600,9180,10370,10870]):
                panel(clamp,x-99,x+96,42,329,345,270,'hull',s,18)
                panel(clamp,x-93,x+88,51,314,387,56,'steel',s,12)
                panel(clamp,x-58,x+56,83,279,398,24,'pale',s,9)
                for y in [103,257]:
                    clamp.pipe(P(x,s*y,395),P(x,s*y,415),15,'slate',8)
            for i,(x,y) in enumerate([(8200,8840),(8877,9920),(9950,10640),(10674,11300)]):
                # Inner straight-edged stiffener with small dark gap to outer hem.
                off=0 if i<2 else (38 if i==2 else 79)
                pts=[(x,298+off),(y-86,298+off),(y,359+off),(y,558+off),
                     (x+71,558+off),(x,481+off)]
                plate(rails,pts,58,273,'slate',s)
                pts2=[(x+29,326+off),(y-114,326+off),(y-28,388+off),
                      (y-28,529+off),(x+102,529+off),(x+29,468+off)]
                plate(lid,pts2,259,311,'hull' if i%3 else 'steel',s)
                panel(lid,x+112,y-111,385+off,491+off,318,21,'pale' if i%2 else 'slate',s,18)
                panel(internals,x+149,y-162,391+off,408+off,321,7,'dark',s)
                for j in range(4):
                    x0=x+56+j*37
                    panel(internals,x0,x0+24,427+off,480+off,326,22,'white' if j==0 else 'steel',s,4)
                for k in range(6):
                    q=x+72+k*54
                    z=225
                    self.lamps.box(P(q,s*(558+off),z),(14,8,7),
                                   'window' if k%3 else ('lamp' if i==0 else 'dim'))
                for dx in (x+76,y-129):
                    for sign in (-1,1):
                        h0=336
                        a=P(dx+sign*17,s*(445+off),315)
                        b=P(dx+sign*17,s*(445+off),h0)
                        internals.pipe(a,b,10,'silver',8)
            # Elbow cradles spanning the large open triangular fairing.
            z=158
            for k,(p0,p1) in enumerate([((10070,649),(10385,1128)),
                                         ((10635,671),(10385,1128)),
                                         ((10812,672),(11200,1004)),
                                         ((11339,784),(11200,1004))]):
                p=P(p0[0],s*p0[1],z)
                q=P(p1[0],s*p1[1],z)
                _textured_pipe(shaft,p,q,54,'chrome' if k%2 else 'steel','dark',10)
                sleeve(shaft,p,q,[(0,.43,79,'slate'),(.28,.34,91,'hull')],12)
            for x,y in [(10385,1128),(11200,1004)]:
                panel(clamp,x-146,x+146,y-116,y+116,167,123,'steel',s,47)
                clamp.pipe(P(x,s*y,152),P(x,s*y,270),91,'hull',16)
                clamp.pipe(P(x,s*y,264),P(x,s*y,292),72,'dark',16)
                clamp.pipe(P(x,s*y,275),P(x,s*y,308),43,'silver',14)
            for k in range(3):
                y=740+k*68
                shaft.tube([P(10019,s*y,83),P(10125,s*y,215),P(10470,s*y,215),
                            P(10610,s*(y+100),161),P(10919,s*(y+100),73)],21,
                           'slate' if k else 'copper',8)
            # T-shaped actuator shuttle and a raised split backstop.
            panel(clamp,11110,11630,8,282,262,205,'steel',s,68)
            panel(clamp,11148,11588,35,244,311,58,'hull',s,43)
            for k in range(6):
                u=11214+k*49
                panel(internals,u,u+31,70,214,323,22,'dark' if k%2 else 'slate',s,6)
            p=P(11510,s*127,212)
            q=P(12684,s*127,225)
            _textured_pipe(shaft,p,q,80,'chrome','dark',14)
            sleeve(shaft,p,q,[(.13,.24,111,'hull'),(.43,.47,108,'silver'),
                              (.47,.80,105,'steel'),(.73,.84,122,'pale')],16)
        for x,wd in [(8272,192),(8632,135),(10323,139),(10878,103)]:
            panel(lid,x-wd/2,x+wd/2,-277,277,393,73,'slate',1,26)
            panel(lid,x-wd/2+24,x+wd/2-24,-202,202,408,30,'hull',1,18)
        # Short bridge over the split pushrods, closed at both ends and open midspan.
        for k,x0 in enumerate([9280,9850]):
            panel(lid,x0,x0+510,-267,267,404,73,'hull',1,55)
            panel(lid,x0+45,x0+462,-230,230,421,32,'steel',1,23)
            panel(lid,x0+71,x0+432,-170,170,430,15,'slate',1,22)
            for j in range(6):
                x=x0+96+j*47
                panel(internals,x,x+20,-156,156,443,23,'steel' if j%3 else 'dark',1,8)
            # Discontinuous locator strip.
            for s in (-1,1):
                panel(internals,x0+68,x0+427,178,201,426,13,'white' if k else 'ochre',s)
        for b,name in [(lid,'主轴顶板'),(rails,'轴向纵筋'),(shaft,'双缸伸缩拉杆'),
                       (clamp,'止推鞍架'),(internals,'检查槽与定位漆')]:
            self.emit(b,name)


    def ankle(self):
        self.collection('09  地脚与坝顶嵌固端')
        R=self.R
        heel,cap,shocks,trim=[Batch() for i in range(4)]
        for s in (-1,1):
            # Recessed side relief with two solid shear webs sitting on the glacier.
            for i,(u,v) in enumerate([(13422,13814),(13834,14265),(14286,14846),
                                     (14864,15274),(15289,15592)]):
                w,h=1507+i*3, T(v)-104
                loop=[(u,27),(v-72,27),(v,116),(v,h-64),(v-48,h),
                      (u+69,T(u)-118),(u,T(u)-204)]
                def flank(b,pts,a,d,m):
                    _extrude(b,[(x,s*a,z) for x,z in pts],[(x,s*d,z) for x,z in pts],m)
                flank(heel,loop,w-53,w+9,'slate')
                loop1=[(u+16,57),(v-95,57),(v-19,138),(v-19,h-79),(v-60,h-22),
                       (u+78,T(u)-138),(u+16,T(u)-222)]
                flank(heel,loop1,w+8,w+34,'hull' if i%2 else 'steel')
                if i<3:
                    flank(heel,[(u+43,181),(v-81,181),(v-55,242),(v-55,h-222),
                                (u+42,T(u)-348)],w+26,w+42,'slate')
                if i==0 or i==2:
                    k=(u+v)/2
                    flank(heel,[(k-92,212),(k+95,212),(k+95,458),(k+72,498),
                                (k-76,498),(k-92,454)],w+31,w+55,'black')
                    for j in range(8):
                        z=242+j*31
                        trim.box((k,s*(w+56),z),(165,22,16),'steel')
            for i,x in enumerate([13422,13824,14277,14855,15280]):
                w=1547
                path=[(x-59,9),(x+54,9),(x+54,T(x)-295),(x+21,T(x)-126),
                      (x-36,T(x)-98),(x-83,T(x)-245)]
                _extrude(heel,[(u,s*(w-91),y) for u,y in path],
                             [(u,s*(w+56),y) for u,y in path],'hull' if i%2 else 'slate')
                if i==0: continue
                heel.beam((x,s*(w+27),T(x)-254),(x-1,s*(w+185),114),
                          83,115,'steel',up=(0,s,0))
                heel.box((x,s*(w+114),78),(234,291,154),'hull',cut=26)
                for jj in (-1,1):
                    kink=(x+jj*40,s*(w+139),231)
                    shocks.pipe(kink,(x+jj*40,s*(w+67),T(x)-241),13,'silver',8)
                trim.box((x,s*(w+52),T(x)-303),(103,31,91),'dark',cut=9)
            # Heel has two strong longitudinal hydraulic wells on each flank.
            for cx,cy,sw,le,deep in [(13436,998,445,1678,131),(14002,638,210,1148,97)]:
                x0=cx-le/2; x1=cx+le/2; y0=cy-sw/2; y1=cy+sw/2
                panel(heel,x0,x1,y0,y1,74,100,'slate',s,59)
                panel(heel,x0+35,x1-35,y0+28,y1-28,80,21,'black',s,49)
                for sign in (-1,1):
                    y=cy+sign*(sw/2-23)
                    panel(heel,x0+53,x1-46,y-24,y+24,146,91,'hull',s,14)
                    for n in range(12):
                        k=x0+81+n*(le-168)/11
                        panel(trim,k,k+13,y-21,y+21,154,24,'steel',s)
                    y=cy+sign*(sw/2-63)
                    if sw>=400:
                        _textured_pipe(shocks,P(x0+193,y*s,109),P(x1-60,y*s,109),21,
                                       'silver','dark',n=10)
                p=P(x0+53,s*cy,deep+46);q=P(x1-48,s*cy,deep+46)
                rr=sw*.197
                sleeve(shocks,p,q,[(0,1,rr*.89,'chrome'),(.03,.16,rr*1.4,'dark'),
                                   (.135,.50,rr*1.18,'steel'),(.31,.33,rr*1.25,'hull'),
                                   (.456,.537,rr*1.26,'hull'),(.758,.81,rr*1.22,'slate'),
                                   (.8,.95,rr*1.32,'hull'),(.84,.86,rr*1.46,'dark')],16)
                for c in [x0+92,x0+.46*le,x1-132]:
                    panel(cap,c-52,c+52,y0,y1,deep+103,138,'slate',s,16)
                    for y in (y0+52,y1-52):
                        trim.pipe(P(c,s*y,deep+98),P(c,s*y,deep+117),14,'silver',8)
            # Oversize pushpad. Side doors and ladders are separate above the kick.
            plate(cap,[(14329,865),(14339,1358),(14443,1460),(15588,1460),(15739,1324),
                       (15739,91),(15230,91),(14814,488),(14635,749)],24,92,'hull',s)
            plate(cap,[(14902,687),(14902,1311),(15003,1407),(15557,1407),(15669,1285),
                       (15669,450),(15461,450),(15284,639)],85,110,'pale',s)
            panel(cap,15218,15515,675,1314,119,14,'slate',s,38)
            panel(cap,15245,15489,701,1280,126,14,'hull',s,26)
            for k in range(2):
                p=P(14530,(907+280*k)*s,99); q=P(14920,(907+280*k)*s,130)
                heel.beam(p,q,201,127,'slate')
                trim.beam(P(14545,(907+280*k)*s,160),P(14900,(907+280*k)*s,184),122,33,
                          'hull' if k else 'steel')
            for x in [14495,14805]:
                for y in [906,1187]:
                    shocks.pipe(P(x,s*y,117),P(x,s*y,212),49,'steel',14)
                    trim.pipe(P(x,s*y,211),P(x,s*y,224),33,'silver',12)
            for u in [14463,14933,15159,15594]:
                panel(cap,u-21,u+21,1182,1304,123,50,'steel',s,7)
                for i in range(3):
                    y=1280-i*36
                    self.lamps.box(P(u,s*y,124),(11,15,9),'dim' if i==0 else 'amber')
            # Ground cradle stabilization blades along the distal end.
            for y in [293,622,1058,1426]:
                heel.box((15791,s*y,622),(38,47,143),'steel',cut=8)
                trim.box((15798,s*y,639),(18,55,37),'slate')
        # A prominent cross-head shoe and its central vertical expansion pin.
        panel(cap,12248,12764,-397,397,254,152,'slate',1,92)
        panel(cap,12292,12736,-321,321,279,42,'hull',1,71)
        panel(cap,12371,12676,-242,242,293,21,'steel',1,45)
        for i in range(6):
            panel(trim,12402+i*38,12421+i*38,-185,185,302,15,'dark')
        for s in (-1,1):
            p0=P(12621,s*138,159)
            q0=P(14276,s*258,197)
            sleeve(shocks,p0,q0,[(0,1,67,'chrome'),(.05,.36,107,'slate'),
                                  (.09,.13,117,'silver'),(.34,.39,112,'hull'),
                                  (.64,.96,98,'steel'),(.84,.89,132,'hull')],16)
            pts=[(12733,231),(13102,343),(13931,379),(14259,200),
                 (14116,94),(13781,217),(13179,178)]
            plate(cap,pts,104,281,'steel',s)
            deck_run(trim,[(12766,242,292),(13105,314,294),(13768,350,294),
                           (14171,216,292)],39,26,'hull',s)
            for i,x in enumerate([12800,13209,13660,14060]):
                y=250 if i==0 else 315
                panel(trim,x-42,x+42,y-54,y+59,319,43,'silver',s,21)
        panel(cap,14012,14460,-427,427,262,208,'hull',1,96)
        panel(cap,14080,14412,-282,282,323,82,'slate',1,55)
        for i in range(5):
            x=14122+i*52
            panel(trim,x,x+27,-228,228,335,17,'hull')
        panel(cap,14446,15106,-345,345,201,174,'steel',1,75)
        panel(cap,14515,15468,-289,289,232,94,'hull',1,65)
        for i in range(7):
            x=14531+i*53
            panel(trim,x,x+28,-231,231,244,26,'dark' if i%2 else 'steel')
        x=15192
        for rd,z0,z1,m in [(337,95,224,'dark'),(314,214,247,'hull'),
                           (263,233,263,'slate'),(233,257,284,'black'),
                           (177,271,305,'steel'),(142,293,321,'hull')]:
            shocks.pipe(P(x,0,z0),P(x,0,z1),rd,m,36)
        for k in range(24):
            a=k*pi/12
            q=(x+283*cos(a),283*sin(a),T(x)+245)
            trim.pipe(q,(q[0],q[1],q[2]+27),15,'silver',8)
        for b,name in [(heel,'浇铸墩体'),(cap,'承压板与止推座'),(shocks,'阻尼拉缸与定位主销'),
                       (trim,'地脚检修附件')]:
            self.emit(b,name)


    def smallworks(self):
        """Finer gantries, cold traps and service stations establish the kilometre scale."""
        self.collection('10  输配支路与作业站')
        R=self.R
        assemblies,feeds,wells,stairs=[Batch() for i in range(4)]
        for s in (-1,1):
            # Grouped masses of 10–40 m plant. Each station is laid over a dark
            # plinth, repeated with variations in pipe count and service opening.
            zones=[(5355,920,228,218,137),(6155,1162,359,180,109),
                   (6595,1337,374,158,83),(6884,812,248,168,121),
                   (7710,808,312,231,89),(8437,956,261,131,83),
                   (9194,842,312,150,90),(9554,1142,222,154,79),
                   (10828,1014,215,180,124),(11634,797,328,151,84),
                   (11868,1130,294,187,78),(12208,991,248,147,76),
                   (12963,1367,276,136,69),(13557,1367,216,135,74),
                   (14497,608,223,145,109),(15360,964,272,360,143)]
            for j,(cx,cy,dx,dy,h) in enumerate(zones):
                x0=cx-dx*.5;x1=cx+dx*.5
                y0=cy-dy*.5;y1=cy+dy*.5
                panel(assemblies,x0,x1,y0,y1,h,h-3,'dark',s,19)
                panel(assemblies,x0+6,x1-5,y0+8,y1-7,h+9,16,'slate',s,12)
                # Staggered banks of insulated transformer bays.
                n=R.randint(3,5)
                pitch=(dx-26)/n
                for k in range(n):
                    x=x0+13+pitch*k
                    dh=R.choice([23,31,42,51,57])
                    gap=.32*dy
                    material=R.choice(['steel','steel','hull','slate','dark','hull'])
                    panel(assemblies,x,x+pitch-4,y0+16,y1-gap,h+dh,dh+11,material,s,5)
                    panel(assemblies,x+3,x+pitch-7,y0+20,y1-gap-4,h+dh+6,10,
                          R.choice(['dark','slate','hull']),s,3)
                    for q in range(3):
                        t=x+8+q*(pitch-20)*.5
                        panel(wells,t,t+4,y0+28,y1-gap-10,h+dh+10,7,'silver' if q==0 else 'steel',s)
                    if k%2==0:
                        for offset in [12,21]:
                            y=y1-gap+offset
                            pipes=[P(x+11,s*(y1-gap-4),h+dh-8),
                                   P(x+11,s*y,h+dh-8),P(x+11,s*y,h+18),
                                   P(x+pitch-9,s*y,h+18),P(x+pitch-9,s*y,h+dh/2),
                                   P(x+pitch-9,s*(y1-gap-4),h+dh/2)]
                            feeds.tube(pipes,3.4,'silver' if k%3 else 'copper',6)
                    elif j%3:
                        for offset in [14,32]:
                            self.lamps.box(P(x+offset,s*(y1-gap+1),h+dh*.66),(8,6,5),
                                           'window' if j%2 else 'dim')
                # Roof-level condensers and low pipe bridge.
                rail=cy+dy*.5-17
                for q in range(2):
                    offset=rail-q*14
                    p=P(x0+8,s*offset,h+24)
                    t=P(x1-8,s*offset,h+24)
                    _textured_pipe(feeds,p,t,5,'steel' if q else 'silver','dark',6)
                for k in [-.42,.11,.42]:
                    x=cx+k*dx
                    panel(assemblies,x-4,x+4,rail-24,rail+7,h+27,23,'hull',s)
                q=x1-28
                for side in (-1,1):
                    x=q+10*side
                    h0=h+11;z=h+R.choice([64,92,120])
                    sleeve(feeds,P(x,s*(rail-11),h0),P(x,s*(rail-11),z),
                           [(0,1,8,'slate'),(.81,.96,9,'white'),(.61,.75,9,'red')],8)
                for k in range(3):
                    x=x0+20+k*24
                    self.lamps.box(P(x,s*(y1-7),h+11),(11,6,6),
                                   'lamp' if (j+k)%3==0 else 'window')
            # Side choke coolers and three small access routes. Narrow expansion
            # joints and safety paint describe surfaces that would otherwise be flat.
            service=[(6170,6590,1460,95),(7450,8660,1254,69),(8815,9640,1215,72),
                     (10570,11520,1381,65),(11860,12230,1389,62),
                     (12662,14020,1298,64),(14825,15518,652,167)]
            for i,(u,v,y,h) in enumerate(service):
                n=max(2,round((v-u)/94))
                xs=step_between(u,v,(v-u)/n)
                for j,(x0,x1) in enumerate(zip(xs,xs[1:])):
                    panel(stairs,x0+1,x1-1,y-39,y+39,h,h-4,'black',s,3)
                    panel(stairs,x0+3,x1-3,y-34,y+34,h+2,5,'steel',s)
                    # Slatted steps and cable trays.
                    for k in range(8):
                        x=x0+7+(x1-x0-15)*k/7
                        panel(stairs,x,x+5,y-28,y+31,h+6,7,'hull' if j%3 else 'slate',s)
                    for f in (-1,1):
                        y0=y+36*f
                        stairs.beam(P(x0,s*y0,h+17),P(x1,s*y0,h+17),4,4,'silver')
                        for x in [x0+3,(x0+x1)*.5]:
                            stairs.beam(P(x,s*y0,h-2),P(x,s*y0,h+18),4,4,'steel')
                        if j%4==1:
                            a=P(x0,s*y0,h+18);b=P(x0,s*y0,h+44)
                            stairs.pipe(a,b,3,'hull',6)
                            self.lamps.box(b,(7,6,5),'amber' if f==1 else 'ice')
                    # Each corridor has a silver utility line elevated from the deck.
                    for n0 in (-1,1):
                        y0=y-66+n0*9
                        p=P(x0,s*y0,h+9); q=P(x1,s*y0,h+9)
                        feeds.pipe(p,q,7,'slate' if n0<0 else 'silver',8)
                    panel(feeds,x0+6,x0+16,y-83,y-49,h+15,h+9,'dark',s)
                    if j%3==1:
                        for x in [x0+2,x1-8]:
                            stairs.box(P(x,s*(y+37),h+5),(7,8,17),'ochre')
            # Heat extraction intakes recessed in the broader armor bays.
            for i,(x,y,width,height,h) in enumerate([
                (5732,862,365,203,104),(6634,1068,391,207,100),
                (7528,1074,282,164,86),(8060,896,274,189,88),(8790,999,351,152,91),
                (9308,1044,265,159,84),(10713,847,198,127,122),
                (11559,1094,283,158,86),(12015,921,231,157,78),
                (14660,436,253,166,136),(14915,980,183,228,187)]):
                x0,x1=x-width*.5,x+width*.5
                y0,y1=y-height*.5,y+height*.5
                panel(wells,x0,x1,y0,y1,h,h-9,'slate',s,20)
                panel(wells,x0+9,x1-9,y0+9,y1-9,h+4,8,'void',s,12)
                for k in range(17):
                    u=x0+22+k*(width-44)/16
                    wells.beam(P(u,s*(y0+12),h+8),P(u,s*(y1-12),h+8),
                               (width-49)/31,14,'steel' if k%8 else 'pale')
                for yy in [y0+16,y1-16]:
                    wells.beam(P(x0+18,yy*s,h+15),P(x1-18,yy*s,h+15),8,10,'hull')
                if i%3:
                    for q in [-1,1]:
                        y0a,y1a=(y0,y1) if q>0 else (y1,y0)
                        wells.beam(P(x0+16,y0a*s,h+19),P(x1-16,y1a*s,h+19),12,17,'slate')
                for xx in [x0+26,x1-26]:
                    for yy in [y0+7,y1-7]:
                        wells.pipe(P(xx,yy*s,h-2),P(xx,yy*s,h+16),5,'silver',6)
            # Feed lines drape over the actuator housings, interrupted by cable
            # trays, service lights and the occasional ochre shutdown manifold.
            for i,x in enumerate([5240,6090,7050,7730,8780,9790,10529,11715,13064,13741]):
                h=329 if x<8100 else (473 if x<11100 else 335)
                w=460 if x<8100 else (534 if x<11100 else 389)
                for j in range(3):
                    x0=x+j*24
                    y0=w-140
                    route=[P(x0,s*y0,h-136),P(x0,s*y0,h-44),
                           P(x0,s*(y0+43),h),P(x0,s*(w+12),h),
                           P(x0,s*(w+87),h-76),P(x0,s*(w+87),178),
                           P(x0,s*(w+154),117),P(x0,s*(w+259),117),
                           P(x0,s*(w+283),74),P(x0,s*(w+283),36)]
                    feeds.tube(route,9,['steel','silver','copper' if i%3==0 else 'slate'][j],8)
                    # Rigid ferrule joint.
                    sleeve(feeds,route[2],route[3],[(.63,.73,11,'dark')],8)
                for y0,dz in [(w-51,h),(w+196,117)]:
                    panel(assemblies,x-17,x+66,y0-11,y0+11,dz+13,42,'steel',s,5)
                    panel(assemblies,x-18,x+64,y0-6,y0+6,dz+19,14,
                          'ochre' if i%4==3 else 'hull',s)
                    if i%3:
                        self.lamps.box(P(x+24,s*y0,dz+20),(13,5,5),'amber' if i%2 else 'dim')
            # Narrow secondary lattice beams below the upper side flange.
            for i,(a,b) in enumerate([(5340,5800),(5800,6240),(6310,6652),
                                      (6944,7190),(7485,7875),(8235,9250),
                                      (9743,10041),(10393,10646),(11063,11660),
                                      (12035,12300),(12614,13025)]):
                n=max(4,round((b-a)/52))
                for d0 in [7,54]:
                    for z in [-142,-213]:
                        stairs.beam(S(s,a,d0,z),S(s,b,d0,z),11,11,'steel')
                for j in range(n):
                    t=a+(b-a)*j/n;t1=a+(b-a)*(j+1)/n
                    stairs.beam(S(s,t,53,-143),S(s,t,53,-216),11,11,'hull',(0,s,0))
                    stairs.beam(S(s,t,53,-143),S(s,t1,53,-215),8,8,'silver',(0,s,0))
                    stairs.beam(S(s,t,55,-143),S(s,t,-87,-98),11,11,'slate',(0,s,0))
                    if j%4==1:
                        self.lamps.box(S(s,t,59,-166),(8,9,7),'window' if i%2 else 'dim')
            # Walk-up radio masts at the interface with the maintenance bays.
            for j,(x,y,h) in enumerate([(5667,1843,127),(7530,1396,61),(8790,1314,82),
                                        (11420,1360,86),(13773,1350,102),(15482,817,133)]):
                panel(assemblies,x-62,x+62,y-51,y+51,h,h+17,'slate',s,14)
                panel(assemblies,x-48,x+48,y-46,y+46,h+29,35,'hull',s,11)
                z=T(x)+h+24
                ht=R.choice([92,116,137,161])
                for f in (-1,1):
                    a=(x+f*27,s*(y-25),z-21)
                    b=(x+f*9,s*(y-8),z+ht)
                    c=(x+f*27,s*(y+25),z-21)
                    d=(x+f*9,s*(y+8),z+ht)
                    for p,q in [(a,b),(c,d)]:
                        stairs.beam(p,q,7,7,'hull')
                    for n in range(5):
                        p=lerp(a,b,n/5);q=lerp(c,d,(n+1)/5)
                        stairs.beam(p,q,3.5,3.5,'silver')
                        stairs.beam(lerp(c,d,n/5),lerp(a,b,(n+1)/5),3.5,3.5,'slate')
                        k=lerp(a,b,n/5) if f>0 else lerp(c,d,n/5)
                        stairs.beam(k,(2*x-k[0],k[1],k[2]),4,4,'hull')
                stairs.box((x,s*y,z+ht),(53,52,11),'steel',cut=5)
                stairs.pipe((x,s*y,z+ht),(x,s*y,z+ht+58),4,'pale',6)
                self.lamps.box((x,s*y,z+ht+59),(8,8,7),'beacon')
                for f in (-1,1):
                    self.lamps.box((x+f*18,s*y,z+ht+5),(10,6,6),'ice')
        for b,name in [(assemblies,'分散泵站与管线桥'),(feeds,'小径回油管与支线'),
                       (wells,'换气叶栅及变电柜'),(stairs,'照明塔与作业梯廊')]:
            self.emit(b,name)

    def signals(self):
        self.emit(self.lamps,'支腿工位灯与信号灯')


def build(parent):
    unit=Outrigger(parent)
    unit.body()
    unit.arcades()
    unit.knuckles()
    unit.root_bridge()
    unit.roof()
    unit.shoulder()
    unit.systems()
    unit.telescope()
    unit.ankle()
    unit.smallworks()
    unit.signals()
    return repeat(unit.objects,A)


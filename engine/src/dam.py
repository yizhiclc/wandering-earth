"""Su-lawesi access complex.  Geometry in metres, all local +X modules repeated
on the seven bridge axes.  Material library and batching are supplied by kit.
"""
from math import pi, cos, sin, atan2, hypot, ceil
from random import Random

from kit import Batch, coll, repeat, B, polar

# Main interfaces. The crest and the bridge surface are separate levels.
RC, RO, REND, DECK = 15600.0, 16285.0, 15800.0, 700.0
TAU = pi * 2
BAYS = 32
BAY = TAU / (7 * BAYS)


def _lerp(p, q, t):
    return tuple(x + (y-x)*t for x,y in zip(p,q))


def _rt(r, y, z, a):
    return (r*cos(a)-y*sin(a), r*sin(a)+y*cos(a), z)


def _block(b, base, top, mat):
    """Closed loft, input polygons CCW viewed from above."""
    n = len(base)
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    b.mesh(base+top,faces,mat)


def _boxpoints(x,y,z,w,d,a=0.0,cut=0):
    u,v = w*.5,d*.5
    if cut:
        pts = ((-u+cut,-v),(u-cut,-v),(u,-v+cut),(u,v-cut),
               (u-cut,v),(-u+cut,v),(-u,v-cut),(-u,-v+cut))
    else:
        pts = ((-u,-v),(u,-v),(u,v),(-u,v))
    ca,sa = cos(a),sin(a)
    return [(x+p*ca-q*sa, y+p*sa+q*ca, z) for p,q in pts]


def _taper(b,x,y,z0,z1,w0,d0,w1,d1,mat,a=0.,cut=0.):
    _block(b,_boxpoints(x,y,z0,w0,d0,a,cut),_boxpoints(x,y,z1,w1,d1,a,cut),mat)


def _signal_mast(b,lights,x,y,z,h,s=1):
    # Whip aerials and aviation lamps. The top red point remains visible from far away.
    b.box((x,y,z+5*s),(22*s,22*s,10*s),'dark',cut=3*s)
    b.pipe((x,y,z+8*s),(x,y,z+h*.71),4*s,'silver',8,r2=2.1*s)
    b.pipe((x,y,z+h*.68),(x,y,z+h),1.65*s,'red',6)
    b.box((x,y,z+h*.71),(3*s,23*s,3*s),'steel')
    for side in (-1,1):
        b.box((x,y+side*10*s,z+h*.71+6*s),(2.5*s,3.2*s,15*s),'white')
    lights.box((x,y,z+h),(4.2*s,4.2*s,5*s),'beacon')


def _dam(parent):
    body = Batch()
    # Continuous retaining shell. Diameter measured at the sloped wall toe.
    body.lathe([(RC,-105),(RO-25,-105),(RO,0),(15900,600),(RC,600)],'slate',n=896)
    body.ring(RC-2,RC+37,596,602,'hull',n=896)
    body.ring(15855,15902,590,602,'pale',n=896)
    body.ring(RC+29,RC+43,602,605,'steel',n=896)
    body.ring(15851,15865,601,605,'dark',n=896)
    body.ring(15691,15816,599,601,'asphalt',n=896)
    for r in (15695,15812):
        body.ring(r-1.8,r+1.8,601,601.4,'white',n=896)
    # Inner maintenance galleries and shadow breaks.
    for r,z,h,m in [(15588,112,16,'dark'),(15595,326,13,'steel'),
                     (15584,508,19,'black'),(15586,532,8,'silver'),(15580,580,10,'dark')]:
        body.ring(r,RC+4,z,z+h,m,n=448)
    body.finish('防护坝｜32 570 m 环形主堤',parent)
    rng = Random(93130)
    skin, lift, foot, deck, interior, lights = (Batch() for _ in range(6))

    def shell(z):
        return RO - 385*z/600

    for i in range(BAYS):
        ang=(i - (BAYS-1)*.5)*BAY
        seam = ang - BAY/2
        def ext(z,offset=0,y=0):
            return _rt(shell(z)+offset,y,z,ang)

        # Individually boxed refractory tiles with a visible expansion gap.
        for j in range(6):
            a=seam+(j+.024)*BAY/6
            h=seam+(j+.976)*BAY/6
            for k in range(8):
                z1,z2=5.5+k*73.5,76.7+k*73.5
                o=rng.uniform(1.35,2.8)
                def tile(z):
                    r=shell(z)
                    return [polar(r-4,a,z),polar(r+o,a,z),polar(r+o,h,z),polar(r-4,h,z)]
                mat=rng.choices(('concrete','pale','hull','slate'),(54,10,5,1))[0]
                _block(skin,tile(z1),tile(z2),mat)
        # Each bay is separated by a long chamfered buttress.
        low,high=(shell(40)+4,40),(shell(587)+7,587)
        p,q=polar(low[0],seam,low[1]),polar(high[0],seam,high[1])
        foot.beam(p,q,25,21,'steel')
        foot.beam(polar(shell(45)+16,seam,45),polar(shell(585)+18,seam,585),16,6,'pale')
        foot.box(polar(shell(77)+4,seam,77),(63,51,84),'concrete',rz=seam,cut=7)
        # Resistance packs, three long pressure rods per bay.
        lift.beam(ext(193,3),ext(584,3),200,7,'dark')
        for y in (-72,0,72):
            lift.beam(ext(186,8,y),ext(581,8,y),42,9,'steel')
            lift.pipe(ext(201,21,y),ext(559,21,y),9,'black',8)
            lift.pipe(ext(212,22,y),ext(365,22,y),11.5,'chrome',12)
            lift.pipe(ext(358,22,y),ext(558,22,y),17,'hull',10)
            for z,r,length,m in [(204,18,12,'silver'),(351,20,16,'steel'),(483,19,10,'dark'),
                                  (528,21,12,'silver'),(543,19,14,'ochre' if i%5==0 else 'copper')]:
                lift.pipe(ext(z,22,y),ext(z+length,22,y),r,m,8)
            lift.box(ext(566,24,y),(53,50,43),'pale',rz=ang,cut=6)
            lift.box(ext(589,11,y),(48,48,13),'steel',rz=ang,cut=3)
            # Folded flashing and exchangeable seal carriers at the head.
            lift.box(ext(583,33,y),(14,43,7),'dark',rz=ang)
            for v in (-1,1):
                lift.box(ext(573,51,y+v*18),(9,6,24),'silver',rz=ang)
                lift.beam(ext(352,34,y+v*14),ext(487,34,y+v*14),3.7,4,'silver')
                lift.beam(ext(503,19,y+v*22),ext(566,19,y+v*22),5,6,'steel')
            for z in (410,433):
                lift.pipe(ext(z,22,y),ext(z+5,22,y),17.9,'steel',8)
            if (i+int(y/72))%3!=0:
                lights.box(ext(570,52,y),(4,20,4),'window' if i%3 else 'dim',rz=ang)
        for z in (218,373,517):
            lift.box(ext(z,40),(9,186,8),'steel',rz=ang)
        for y in (-104,104):
            lift.beam(ext(183,11,y),ext(568,11,y),8,16,'pale')
            s=1 if y>0 else -1
            lift.beam(ext(272,10,y+s*9),ext(564,10,y+s*9),5,7,'brass')
            for z in (277,369,460,551):
                lift.box(ext(z,12,y+s*7),(9,23,7),'silver',rz=ang)
        for y in (-36,36):
            lift.beam(ext(187,10,y),ext(579,10,y),7,9,'hull')
            lift.beam(ext(188,17,y),ext(578,17,y),3.5,5,'silver')
        for z in (224,378,522):
            for y in (-97,97):
                lift.box(ext(z,28,y),(27,12,16),'hull',rz=ang)

        # Inner face is broken up even in bays under the seven leg feet.
        for j in range(4):
            a = seam + (j+.015)*BAY*.25
            c = seam + (j+.985)*BAY*.25
            interior.ring(15595,15604,6,505,'concrete' if j!=i%5 else 'hull',n=1,a0=a,a1=c)
        interior.box(polar(15593,seam,291),(32,39,580),'steel',rz=seam,cut=6)
        interior.box(polar(15580,seam,521),(42,56,115),'hull',rz=seam,cut=5)
        interior.box(polar(15583,seam,110),(72,72,218),'concrete',rz=seam,cut=9)

        # Contact zones and access corridors stay clear of raised roof kit.
        in_shadow=abs(ang)>pi/7-.14
        in_gate=abs(ang)<.028
        if in_shadow or in_gate:
            continue
        for j in range(6):
            a=seam+(j+.34)*BAY/6
            deck.box(polar(15754,a,601.6),(3.2,33,.8),'yellow',rz=a)
        for j in range(2):
            a=seam+(j+.37)*BAY/2
            deck.box(polar(15605,a,608),(28,173,14),'pale',rz=a,cut=4)
            deck.box(polar(15885,a,609),(31,193,16),'hull',rz=a,cut=3)
            deck.box(polar(15886,a,619),(21,65,6),'dark',rz=a)
            for h in range(4):
                deck.box(_rt(15885,13*h-19,623,a),(19,4,3),'silver',rz=a)
            # Roof sentry hut, recessed windows and grouped floodlights.
            if rng.random()<.56:
                deck.box(polar(15655,a,624),(48,91,48),'slate',rz=a,cut=8)
                deck.box(polar(15655,a,641),(53,92,8),'glass',rz=a,cut=6)
                deck.box(polar(15655,a,652),(55,99,10),'pale',rz=a,cut=6)
                deck.box(polar(15657,a,660),(22,46,8),'steel',rz=a,cut=3)
                for k in (-25,-9,7,23):
                    lights.box(_rt(15628,k,641,a),(3,10,5),'window' if rng.random()<.72 else 'dim',rz=a)
                lights.box(polar(15682,a,640),(3,34,5),'window',rz=a)
                if i%4==0 and j==0:
                    x,y,z=polar(15656,a,664)
                    _signal_mast(deck,lights,x,y,z,54,.72)
            # Stretched truss brackets with aviation beacons on groups of bays.
            a2=a+.0048
            deck.box(polar(15854,a2,633),(6,6,65),'dark',rz=a2)
            deck.beam(polar(15854,a2,663),polar(15822,a2,671),4,4,'silver')
            lights.box(polar(15828,a2,668),(17,6,3.5),'lamp' if i%3 else 'ice',rz=a2)
            if i%6==1:
                lights.box(polar(15854,a2,671),(5,5,5),'beacon',rz=a2)
        # Inset service alcoves and sparse alternating lights on inner wall.
        if i%4!=1:
            interior.box(polar(15587,ang,432),(21,273,57),'dark',rz=ang,cut=6)
            interior.box(polar(15549,ang,399),(104,293,14),'hull',rz=ang,cut=7)
            interior.box(polar(15566,ang,462),(73,293,9),'steel',rz=ang,cut=4)
            for y in (-118,-65,-12,41,94):
                interior.box(_rt(15568,y,432,ang),(28,7,66),'silver',rz=ang)
                if rng.random()<.82:
                    lights.box(_rt(15575,y+17,450,ang),(5,23,5),'ice' if i%4==3 else 'window',rz=ang)
            for y in (-105,0,105):
                interior.beam(_rt(15510,y,397,ang),_rt(15596,y,311,ang),9,10,'steel')
    obs=[b.finish(name,parent) for b,name in (
        (skin,'抗冻装甲｜分缝板群'),(foot,'堤岸｜斜撑与趾板'),
        (lift,'堤岸｜三联缓冲柱'),(deck,'坝顶｜巡检环路及值守舱'),
        (interior,'内壁｜维护层与悬台'),(lights,'环坝｜巡检照明'))]
    repeat(obs,B)


def _signal_gantry(b,lights,x,y,z,span,a=0,variant=0):
    """One open portal crossing, with compressed-air lines and gantry signs."""
    def pt(t,dy,h):
        return tuple(v+p for v,p in zip((x,y,z),_rt(t,dy,h,a)))
    for s in (-1,1):
        f=s*(span/2-5)
        b.box(pt(0,f,4),(16,11,8),'hull',rz=a,cut=1)
        b.box(pt(0,f,29),(8,7,49),'steel',rz=a)
        b.box(pt(0,f,10.5),(10,8,3),'ochre',rz=a)
        b.beam(pt(0,f,33),pt(0,f-17*s,50),4.2,4.2,'pale')
        lights.box(pt(0,f,57),(4,4,4),'beacon' if not variant else 'amber',rz=a)
    b.box(pt(0,0,51),(12,span,7),'pale',rz=a,cut=1.5)
    b.box(pt(0,0,56),(5,span-30,3),'steel',rz=a)
    for s in (-1,1):
        m=s*span*.222
        b.box(pt(0,m,46),(8,span*.32,16),'dark',rz=a)
        b.box(pt(4.1,m,46),(.8,span*.30,12),'slate',rz=a)
        b.box(pt(-4.1,m,46),(.8,span*.30,12),'slate',rz=a)
        b.box(pt(0,s*(span/2-5),23),(8.5,7.6,12),'ochre',rz=a)
        for h in (19.5,24.5):
            b.box(pt(0,s*(span/2-5),h),(8.7,7.8,1.5),'black',rz=a)
        b.beam(pt(0,s*(span/2-5),38),pt(0,s*(span/2-19),54),2,2,'copper')
        for i in (-1,0,1):
            t=m+span*.093*i
            color='ice' if variant else 'lamp'
            for end in (-1,1):
                u=end*4.6
                if i==1 and variant==2:
                    for k in (-1,1):
                        lights.beam(pt(u,t+k*3,43),pt(u,t-k*3,49),1,1.2,'beacon')
                else:
                    lights.box(pt(u,t,46),(1,1.4,6),color,rz=a)
                    for k in (-1,1):
                        lights.beam(pt(u,t,43),pt(u,t+k*3,46),1,1.2,color)
        lights.box(pt(0,m,37),(6,span*.27,2.5),'lamp' if variant else 'ice',rz=a)


def _truck(b,lights,x,y,z,theta,paint='ochre',grade=None):
    """A six-axle autonomous ore hauler, +X forward. Footprint 46 by 13 m."""
    def p(u,v,h):
        return tuple(v+p for v,p in zip((x,y,z),_rt(u,v,h,theta)))
    def box(u,v,h,w,d,t,m,c=0.):
        (lights if m in ('lamp','beacon','amber','ice') else b).box(p(u,v,h),(w,d,t),m,rz=theta,cut=c)
    cues=(len(b.v),len(lights.v))
    box(0,0,4.6,44,10.7,3.5,'dark',1.3)
    box(-5,0,6.65,34,12,2.2,'steel',.8)
    box(17.9,0,7.35,9.5,11.1,6.5,paint,.95)
    box(17.95,0,9.3,9.5,11.35,3.05,'glass',1.1)
    box(17.65,0,11.2,10.1,11.7,.85,'white',.7)
    box(22.5,0,5.5,2.1,10.8,2,'black',.32)
    box(22.65,0,7,.81,6.5,1.3,'steel')
    box(10.7,0,7.8,4.1,10,4.4,'hull',.3)
    for h in (6.85,7.38):
        box(23.18,0,h,.22,6.28,.22,'black')
    box(22.74,0,9.36,.36,.42,3.15,'dark')
    box(22.93,0,8.27,.52,9,.44,'silver')
    box(15.2,0,12.1,3.1,6.7,1.1,'slate',.35)
    box(16.7,0,12.73,.89,3.15,.28,'black')
    box(22.35,0,11.38,1,11.35,.72,paint)
    # High-sided, open ore hopper. Sloped tailgate, raised longitudinal cowl.
    _block(b,[p(u,v,7.4) for u,v in ((-19,-5.3),(8,-5.3),(8,5.3),(-19,5.3))],
             [p(u,v,13) for u,v in ((-22,-6.2),(9,-6.2),(9,6.2),(-22,6.2))],paint)
    box(-6.5,0,13.02,29.8,11.3,.24,'black',1.1)
    for side in (-1,1):
        box(-6.5,6*side,13.4,32,1.1,1.1,'hull')
        box(22.85,side*4.1,7,.8,2.7,1.45,'ice')
        box(-21.9,4.4*side,6.55,.75,2.0,1.3,'beacon')
        box(18,4.4*side,11.9,2.1,1.3,.7,'amber')
        box(18,5.74*side,9.36,6.1,.4,2.2,'black',.12)
        box(16.4,5.96*side,9.31,.47,.35,2.37,'silver')
        box(13.2,4.8*side,9.74,.93,1.12,6.7,'steel',.16)
        box(12,4.96*side,13.04,2.8,1.04,.92,'black')
        box(-2,5.57*side,6.41,29,.44,.61,'white')
        for u in (-17.5,-10,-2.5,5.0):
            b.beam(p(u+1,5.2*side,7.1),p(u-1,6.15*side,13),.85,.9,'hull')
        for u in (-17.5,-12.2,-6.9,4.3,10.8,17.5):
            b.pipe(p(u,side*4.1,2.36),p(u,side*6.17,2.36),2.36,'black',9)
            b.pipe(p(u,side*6,2.36),p(u,side*6.36,2.36),1.31,'steel',7)
            b.pipe(p(u,side*6.3,2.36),p(u,side*6.47,2.36),.74,'dark',6)
    # Fit wheel contact to the local viaduct gradient rather than hovering on bends.
    if grade is not None:
        gx,gy=grade
        for batch,start in zip((b,lights),cues):
            for k in range(start,len(batch.v)):
                px,py,pz=batch.v[k]
                batch.v[k]=(px,py,pz+gx*(px-x)+gy*(py-y))


def _station(x,y,z,dx=1.,dy=0.):
    l=hypot(dx,dy)
    return x,y,z,-dy/l,dx/l


def _at(p,v=0,h=0):
    return p[0]+p[3]*v,p[1]+p[4]*v,p[2]+h


def _chain(nodes,step=105):
    """Piecewise cubic Hermite roadway. Knots are x,y,z,dy/dx,dz/dx."""
    result=[]
    for a,b in zip(nodes,nodes[1:]):
        x0,y0,z0,p0,q0=a
        x1,y1,z1,p1,q1=b
        dx=x1-x0
        n=max(1,ceil(dx/step))
        for j in range(n):
            t=j/n
            u=(1-t)**2*(1+2*t)
            g=dx*t*(1-t)**2
            h=dx*t*t*(t-1)
            y=u*y0+(1-u)*y1+g*p0+h*p1
            z=u*z0+(1-u)*z1+g*q0+h*q1
            p=6*t*(1-t)*(y1-y0)/dx+(1-t)*(1-3*t)*p0+t*(3*t-2)*p1
            result.append(_station(x0+dx*t,y,z,1,p))
    result.append(_station(x1,y1,z1,1,p1))
    return result


def _sweep(b,path,profile,mats,cap='steel'):
    """A closed bridge sweep. Profiles are CCW in transverse/elevation space."""
    n=len(profile)
    verts=[_at(p,v,z) for p in path for v,z in profile]
    fs=[]
    for i in range(len(path)-1):
        for j in range(n):
            k=i*n+j
            nxt=i*n+(j+1)%n
            fs.append((k,nxt,nxt+n,k+n))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    b.mesh(verts,fs,(list(mats) if isinstance(mats,(list,tuple)) else [mats]*n)*(len(path)-1)+[cap,cap])


def _stripe(b,p,q,y,width,h,m):
    # Coplanar-to-deck marks raised slightly for large-coordinate precision.
    w=width*.5
    b.poly([_at(p,y-w,h),_at(q,y-w,h),_at(q,y+w,h),_at(p,y+w,h)],m)


def _barrier(b,points,v,h=5,w=4):
    if len(points)<2:
        return
    d=w*.5
    _sweep(b,points,[(v-d,-.1),(v+d,-.1),(v+d*.75,h),(v-d*.75,h)],['dark','hull','pale','hull'])


def _deck(b,mark,path,half=84,gaps=(),primary=False):
    """Continuous chamfered box-girder deck, lane lines and divided parapets."""
    d=half
    c=d-8
    profile=[(-d,-12),(-d+6,-18),(-d*.58,-25),(-d*.43,-38),
             (d*.43,-38),(d*.58,-25),(d-6,-18),(d,-12),
             (d,-4),(d,0),(c,0),(-c,0),(-d,0),(-d,-4)]
    _sweep(b,path,profile,['hull','steel','slate','dark','slate','steel','hull','steel','silver',
                            'pale','asphalt','pale','silver','steel'])
    _barrier(b,path,0,4,3.)
    for side in (-1,1):
        # Break the parapet exactly where the feeder roads join the trunk.
        cells=[]
        for p,q in zip(path,path[1:]):
            openbar=any(s*side>0 and l<(p[0]+q[0])*.5<r for (s,l,r) in gaps)
            if openbar:
                _barrier(b,cells,side*(d-2))
                cells=[]
            else:
                if not cells: cells.append(p)
                cells.append(q)
            if not openbar:
                _stripe(mark,p,q,side*(d-(12 if primary else 8)),1,.075,'white')
            _stripe(mark,p,q,side*3,.85,.07,'yellow')
        _barrier(b,cells,side*(d-2))
    length=0.
    for p,q in zip(path,path[1:]):
        l=hypot(q[0]-p[0],q[1]-p[1])
        if l<=0: continue
        ofs=-length%41
        if ofs>14: ofs-=41
        while ofs<l:
            f0=max(ofs,0)/l
            f1=min(ofs+27,l)/l
            if f1>f0+.0001:
                p0,p1=_lerp(p,q,f0),_lerp(p,q,f1)
                for y in ((26,49) if primary else (22.5,)):
                    for sign in (-1,1):
                        _stripe(mark,p0,p1,y*sign,1,.085,'pale')
            ofs+=41
        length+=l


def _pier(b,lights,p,half=84,outer=False):
    x,y,z,nx,ny=p
    a=atan2(-nx,ny)
    # Two-stage battered footing carries the massive shouldered shaft.
    h=z-38
    s=half/84
    ground=-108 if not outer else -185
    top=min(236 if outer else 119,h-140)
    _taper(b,x,y,ground,top,112*s,134*s,66*s,80*s,'concrete',a,8*s)
    _taper(b,x,y,top-1,h-57,61*s,73*s,42*s,51*s,'hull',a,5*s)
    b.box((x,y,top),(77*s,89*s,19),'steel',rz=a,cut=5*s)
    _taper(b,x,y,h-68,h-10,44*s,54*s,79*s,half*1.47,'steel',a,5*s)
    b.box((x,y,h-10),(99*s,1.63*half,17.5),'dark',rz=a,cut=6*s)
    b.box((x,y,h+1),(84*s,1.46*half,12),'hull',rz=a,cut=7*s)
    for side in (-1,1):
        b.beam(_at(p,side*23*s,-108),_at(p,side*half*.87,-19),16*s,14*s,'silver')
        b.beam(_at(p,side*25*s,-115),_at(p,side*37*s,top-z),10*s,6*s,'steel')
        lights.box(_at(p,side*half*.82,-46),(11*s,4*s,3.2),'beacon',rz=a)
        # Pair of ribbed risers captured by horizontal steel banding.
        for u in (-1,1):
            base=_rt(17*s*u,36*s*side,top+7,a)
            head=_rt(11*s*u,25*s*side,h-62,a)
            b.beam((x+base[0],y+base[1],base[2]),(x+head[0],y+head[1],head[2]),4*s,5*s,'silver')
    for k in (1,2,3):
        t=k/4
        b.box((x,y,(top+7)*(1-t)+(h-65)*t),((67-19*t)*s,(80-23*t)*s,7),'steel',rz=a,cut=4*s)
    if not outer:
        b.box((x,y,top+21),(66*s,80*s,7),'copper',rz=a,cut=4)
        b.box((x,y,top+32),(63*s,78*s,4),'pale',rz=a,cut=3)


def _roadside(b,lights,p,half,index,mast=True):
    a=atan2(-p[3],p[4])
    for side in (-1,1):
        lights.box(_at(p,side*(half-.25),.15),(7.5,3,3.6),'beacon' if index%4==0 else 'amber',rz=a)
        if not mast: continue
        if half<60 and side != (1 if index%2 else -1): continue
        b.box(_at(p,side*(half-1),16),(2.4,2.4,32),'dark',rz=a)
        b.box(_at(p,side*(half-1),5.8),(5.6,4.5,6),'steel',rz=a)
        b.box(_at(p,side*(half-1),9.1),(4.5,4.3,1.4),'yellow',rz=a)
        b.beam(_at(p,side*(half-1),31),_at(p,side*(half-14),35),2.2,2.2,'silver')
        b.beam(_at(p,side*(half-1),25),_at(p,side*(half-9),33),1.1,1.2,'steel')
        b.box(_at(p,side*(half-14),35.3),(6.5,8.7,2.1),'slate',rz=a,cut=.8)
        lights.box(_at(p,side*(half-14),33.4),(5.5,8,2.2),'lamp' if index%4!=1 else 'ice',rz=a)
    if half>=80 and index%4!=3:
        lights.box(_at(p,0,4),(13,3,2),'window' if index%4 else 'dim',rz=a)


def _inner_network(parent):
    trunk, spur, foot, truss, roadkit, signal, paint, convoy, link = (Batch() for _ in range(9))
    # A clear vehicle deck to the three ignition gates, z=700 exactly.
    join=4450.
    tangent=.475
    shear=hypot(1,tangent)/tangent
    left,right=join-50*shear,join+50*shear
    main=[_station(x,0,DECK) for x in (2830.,left,right,REND)]
    _deck(trunk,paint,main,84,[(-1,left,right),(1,left,right)],True)
    for side in (-1,1):
        a=side*pi/14
        x0,y0,z0=polar(2862,a,DECK)
        x1,y1,z1=polar(3047,a,DECK)
        nodes=[(x0,y0,z0,sin(a)/cos(a),0),(x1,y1,z1,sin(a)/cos(a),0),
               (join-220,side*(84+220*tangent),DECK,-side*tangent,0)]
        path=_chain(nodes,64)
        path.append((join,84*side,DECK,shear*side,0.))
        _deck(spur,paint,path,50)
        for j,p in enumerate(path[1:-1]):
            if j%5==2 or j==len(path)-3:
                _pier(foot,signal,p,50)
            _roadside(roadkit,signal,p,50,j,j%2==0)
        p=path[9]
        _signal_gantry(roadkit,signal,p[0],p[1],p[2],100,atan2(-p[3],p[4]),1)
        p=path[13]
        _truck(convoy,signal,*_at(p,side*15),atan2(-p[3],p[4])+(pi if side>0 else 0),'red')
    rng=Random(517)
    # Longitudinal tubes, suspended double-Warren truss and individual joint plates.
    for side in (-1,1):
        for y,z,r,m in ((68,672,6,'dark'),(62,661,4,'copper'),(51,647,3.6,'steel')):
            truss.pipe((2830,y*side,z),(REND,y*side,z),r,m,8)
        for k in range(130):
            x0=2830+100*k
            x1=min(x0+100,REND)
            y=51*side
            truss.beam((x0,y,648),(x1,y,648),7,7,'steel')
            truss.beam((x0,y,673 if k%2 else 648),(x1,y,648 if k%2 else 673),6,6,'silver')
            if k%2==0:
                truss.box((x0,y,661),(8,10,30),'hull')
        for k in range(32):
            x=3050+400*k
            truss.box((x,69*side,675),(27,14,24),'hull',cut=3)
            truss.box((x,79*side,679),(18,8,18),'ochre' if k%3==2 else 'dark')
            signal.box((x,84*side,681),(9,3,5),'ice' if k%4==1 else 'lamp')
            if k%2==0:
                for d in (48,66,84,102):
                    signal.box((x+d,84*side,691),(12,3,3),'window' if k%6 else 'dim')
    for k in range(32):
        _pier(foot,signal,_station(3050+k*400,0,DECK))
    # The 10 repeating main span control stations include identification and signals.
    for k in range(10):
        x=3860+k*1200
        _signal_gantry(roadkit,signal,x,0,DECK,168,0,k%3)
        for side in (-1,1):
            for j in range(7):
                # Transverse slowing bands and a broadsided barrier end.
                xx=x+side*(89+20*j)
                _stripe(paint,_station(xx,0,DECK),_station(xx+5,0,DECK),side*37,65,.095,
                        'yellow' if not j%3 else 'pale')
            roadkit.box((x,side*84,708),(18,6,17),'red',cut=1.2)
    for j in range(214):
        x=2850+j*60
        if left-6<=x<=right+6 or 15520<x: continue
        _roadside(roadkit,signal,_station(x,0,DECK),84,j,j%2==0)
    # Dense pools of traffic, separated by longer clear lengths of road.
    for j,(x,lane,count) in enumerate(((3060,-37,3),(3920,15,2),(5190,37,3),(6740,-14,2),
                                      (7110,60,4),(9730,15,2),(10370,-60,5),(12160,-14,3),
                                      (14580,37,4),(15280,-37,2))):
        for k in range(count):
            _truck(convoy,signal,x+88*k+rng.uniform(-7,7),lane,DECK+.02,
                   0 if lane<0 else pi,rng.choice(('ochre','ochre','hull','red','white')))
    # Long low mechanical rails at ground level, with power packs on paired slides.
    # This is the separate linkage structure under the high bridge in the film asset.
    link.box((9990,0,-11),(11160,312,176),'concrete')
    link.box((9990,0,80),(11160,290,8),'steel')
    for side in (-1,1):
        link.box((9990,side*99,85),(11160,71,7),'black')
        link.box((9990,side*148,92),(11160,14,38),'pale')
        for y in (74,123):
            link.box((9990,side*y,90),(11160,6,14),'silver')
        for k in range(28):
            x=4650+400*k
            link.beam((x,side*146,96),(x,side*146,172),14,13,'hull')
            link.beam((x,side*146,172),(x,side*27,172),14,14,'dark')
            link.beam((x,side*146,127),(x,side*108,172),10,9,'steel')
            link.box((x,side*48,172),(21,23,19),'steel',cut=3)
            signal.box((x,side*112,164),(13,16,4),'window' if k%4 else 'ice')
            for r in (-111,112) if k<27 else (-111,):
                xx=x+r
                link.box((xx,side*99,100),(132,58,16),'steel',cut=6)
                link.box((xx,side*99,121),(56,48,35),'hull',cut=5)
                for y in (78,119):
                    link.pipe((xx-65,side*y,125),(xx+65,side*y,125),8,'silver',8)
                    link.pipe((xx-13,side*y,125),(xx+38,side*y,125),11,'dark',8)
                    for t in (-16,32):
                        link.pipe((xx+t,side*y,125),(xx+t+7,side*y,125),12,'steel',8)
                    for d in (-56,56):
                        link.box((xx+d,side*y,117),(8,13,33),'hull',cut=2)
                link.box((xx-17,side*99,142),(15,41,12),'pale')
                link.box((xx+13,side*99,141),(16,33,9),'ochre' if k%5==1 else 'dark')
                for d in (-51,47):
                    link.box((xx+d,side*99,117),(15,25,23),'slate')
                    link.box((xx+d,side*99,131),(9,27,7),'steel',cut=1.5)
                link.box((xx+13,side*99,146),(11,28,3),'black')
                for j in (-1,0,1):
                    link.box((xx+13,side*99+j*8,148),(13,3,2),'steel')
    obs=[b.finish(name,parent) for b,name in (
        (trunk,'重载高架｜轴线桥面 · 700 m'),(spur,'重载高架｜内环三岔桥'),
        (foot,'重载高架｜承重桥墩'),(truss,'重载高架｜箱梁及侧桁架'),
        (roadkit,'内桥｜限界门架及照明杆'),(signal,'内桥｜信标与工作灯'),
        (paint,'内桥｜导引标线'),(convoy,'内桥｜工程车队'),(link,'桥下｜联动装置及滑轨'))]
    repeat(obs,B)


def _window_belt(b,lights,x,y,z,width,depth,rng,s=1,ext=0):
    """Perimeter ribbon glazing with unevenly occupied modules and deep eyebrows."""
    b.box((x,y,z),(width,depth,15*s),'glass',cut=10*s)
    b.box((x,y,z+9*s),(width+9*s,depth+9*s,4*s),'pale',cut=11*s)
    b.box((x,y,z-9*s),(width+5*s,depth+5*s,4*s),'steel',cut=9*s)
    for side in (-1,1):
        for w,d,a in ((width,depth,0),(depth,width,pi/2)):
            count=max(1,int((d-13*s)/(14*s)))
            along=(d-19*s)/count
            for k in range(count):
                q=(k-(count-1)*.5)*along
                v=_rt((w*.5+.3)*side,q,z,a)
                if rng.random()<.72:
                    lights.box((x+v[0],y+v[1],z), (1.4*s,along*.77,7*s),
                               rng.choices(('dim','window','lamp','ice'),(35,40,12+ext,5+ext))[0],rz=a)
                v=_rt((w*.5+.6)*side,q+along*.5,z,a)
                b.box((x+v[0],y+v[1],z),(2*s,2*s,15*s),'steel',rz=a)


def _serial(b,x,y,z,code,a,face=1,m='white',s=1):
    # Stencilled seven-segment bay numbers attached to the two control tower elevations.
    segs=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    layout={'a':(0,20,18,4),'b':(10,10,4,15),'c':(10,-10,4,15),
            'd':(0,-20,18,4),'e':(-10,-10,4,15),'f':(-10,10,4,15),'g':(0,0,18,4)}
    for n,digit in enumerate(code):
        for k in segs[int(digit)]:
            u,v,w,h=layout[k]
            p=_rt(x,y+face*(u+30*(n-.5*(len(code)-1)))*s,z+v*s,a)
            b.box(p,(1.2,w*s,h*s),m,rz=a)


def _command(parent):
    shell,gallery,cabin,equip,lights,sign = (Batch() for _ in range(6))
    rng=Random(410)
    x=15720.
    # Twin footings straddle the high roadway. Wide maintenance courts spill over the inner face.
    for side in (-1,1):
        y=side*197
        shell.box((x,y,608),(294,211,28),'concrete',cut=18)
        shell.box((x,y,680),(262,190,156),'hull',cut=17)
        shell.box((x,y,724),(277,193,38),'slate',cut=12)
        shell.box((x,y,766),(285,193,51),'steel',cut=12)
        shell.box((x,y,792),(294,201,13),'pale',cut=17)
        _window_belt(gallery,lights,x,y,746,279,195,rng,.88)
        for end in (-1,1):
            x0=x+132*end
            for k in (-1,1):
                yy=y+k*65
                shell.box((x0,yy,699),(26,25,202),'pale',cut=2.5)
                shell.box((x0+end*7,yy,698),(24,15,139),'dark',cut=2)
                shell.box((x0+end*15,yy,714),(11,7,112),'steel')
                shell.box((x0,yy,790),(45,46,21),'slate',cut=6)
                lights.box((x0+end*20,yy,743),(4,5,26),'window' if side>0 else 'dim')
            shell.box((x0+end*1.5,y,658),(11,88,66),'black')
            shell.box((x0+end*9,y,688),(25,92,8),'hull',cut=2)
            for i in range(6):
                gallery.box((x0+end*8,y,634+9*i),(5,74,4),'steel')
            for i in (-1,1):
                lights.box((x0+end*17,y+25*i,684),(7,21,4),'ice')
        # Lateral carriage hoists and air-lock supports.
        for k in range(4):
            xx=x-87+58*k
            shell.box((xx,side*292,668),(45,20,103),'steel',cut=4)
            shell.box((xx,side*302,670),(37,7,95),'dark')
            for r in (-1,1):
                shell.pipe((xx+9*r,side*306,625),(xx+9*r,side*306,710),4.4,'silver',8)
        shell.box((x,side*293,777),(250,31,11),'hull',cut=3)
        # Side marks visible through the opening under the truss.
        for i in range(7):
            xx=x+34*i-102
            gallery.box((xx,side*99,735),(22,5,46),'dark')
            gallery.box((xx,side*95,729),(14,6,6),'ochre')
            lights.box((xx,side*94,750),(14,5,4),'lamp' if i%3 else 'ice')
    # Superstructure forms the roof spanning the motorway.
    gallery.box((x,0,786),(209,234,26),'dark',cut=7)
    gallery.box((x,0,807),(276,590,34),'hull',cut=23)
    gallery.box((x,0,822),(284,598,8),'pale',cut=24)
    gallery.box((x,0,828),(255,559,6),'slate',cut=20)
    for end in (-1,1):
        xx=x+121*end
        gallery.box((xx,0,781),(23,236,28),'steel',cut=3)
        gallery.box((xx,0,782),(28,198,16),'black')
        for j in range(11):
            y=-98+j*18.5
            gallery.beam((xx+end*15,y,775),(xx+end*15,y+14,790),3,3,
                         'yellow' if j%3 else 'pale')
        for i in (-1,1):
            lights.box((xx,42*i,766),(8,39,4),'ice')
            gallery.box((xx+end*15,i*96,801),(35,37,77),'hull',cut=4)
            gallery.box((xx+end*29,i*96,804),(11,23,59),'pale')
            lights.box((xx+end*35,i*96,804),(5,9,8),'beacon')
        for j in range(9):
            gallery.box((x+132*end,-240+60*j,812),(21,46,8),'black')
            lights.box((x+143*end,-240+60*j,813),(3,27,4),'dim' if j%2 else 'window')
    # Offset command deck, eye-browed glazing and heavily protected volume below.
    y=188
    _taper(cabin,x,y,826,1016,152,156,129,142,'hull',cut=12)
    cabin.box((x,y,843),(187,185,26),'steel',cut=13)
    cabin.box((x,y,861),(166,164,12),'pale',cut=7)
    for side in (-1,1):
        cabin.box((x+side*70,y,931),(14,84,111),'slate',cut=3)
        cabin.box((x+side*78,y,937),(5,75,68),'red',cut=1.5)
        for end in (-1,1):
            cabin.box((x+side*69,y+end*52,949),(14,15,169),'pale',cut=2)
            cabin.box((x+side*74,y+end*52,918),(13,13,84),'steel',cut=2)
        cabin.box((x,y+side*73,924),(76,17,132),'steel',cut=4)
        cabin.box((x,y+side*81,933),(58,6,96),'dark',cut=1)
        for r in (-1,1):
            cabin.pipe((x+20*r,y+side*85,898),(x+20*r,y+side*85,1016),5,'silver',8)
            cabin.pipe((x+20*r,y+side*85,921),(x+20*r,y+side*85,965),7,'hull',8)
    for i,a in enumerate(B):
        for end in (-1,1):
            _serial(sign,x+end*81,y,937,'0'+str(i+1),a,end,'white',1.13)
    cabin.box((x,y,1005),(171,173,24),'hull',cut=15)
    _window_belt(cabin,lights,x,y,1020,173,179,rng,.84)
    cabin.box((x,y,1033),(195,192,13),'dark',cut=17)
    cabin.box((x,y,1041),(191,198,10),'pale',cut=21)
    cabin.box((x,y,1054),(152,149,25),'steel',cut=11)
    _window_belt(cabin,lights,x,y,1073,167,169,rng,1.12,10)
    cabin.box((x,y,1092),(214,206,19),'hull',cut=19)
    cabin.box((x,y,1105),(219,215,11),'white',cut=21)
    cabin.box((x,y,1111),(201,197,6),'steel',cut=15)
    cabin.box((x-6,y+15,1120),(94,91,15),'pale',cut=13)
    for i,j,h in ((-55,-83,87),(29,40,49),(62,55,98),(-62,68,54)):
        _signal_mast(equip,lights,x+i,y+j,1113,h,.92)
    equip.pipe((x-24,y+6,1127),(x-24,y+6,1149),11,'silver',12)
    equip.pipe((x-24,y+6,1146),(x-24,y+6,1152),21,'white',18,r2=16)
    equip.pipe((x-24,y+6,1152),(x-24,y+6,1161),16,'white',18,r2=6)
    # Lower communications watch bridge and technical field.
    equip.box((x,-24,848),(159,122,45),'steel',cut=14)
    equip.box((x,-24,879),(167,125,26),'hull',cut=13)
    _window_belt(equip,lights,x,-24,871,172,134,rng,.88)
    equip.box((x,-24,893),(156,115,9),'pale',cut=10)
    for j in (-1,0,1):
        equip.box((x+j*42,-17,901),(33,90,13),'hull',cut=3)
        equip.box((x+j*42,-17,908),(26,79,4),'dark')
        for k in range(9):
            equip.box((x+j*42,-48+k*7.7,911),(27,2.5,4),'silver')
    for i in range(3):
        r=x-89+89*i
        for j in range(2):
            u=-145-74*j
            equip.box((r,u,841),(73,64,20),'pale',cut=6)
            equip.pipe((r,u,850),(r,u,861),26,'steel',16)
            equip.pipe((r,u,860),(r,u,862),21,'black',16)
            equip.pipe((r,u,862),(r,u,864),6,'hull',10)
            for k in range(7):
                a=k*TAU/7
                equip.box((r+12*cos(a),u+12*sin(a),863),(17,5,2),'slate',rz=a+.2)
    for side in (-1,1):
        for i in range(5):
            y=-225+i*74
            equip.box((x+side*121,y,839),(21,48,23),'slate',cut=4)
            lights.box((x+side*132,y,846),(3,12,4),'lamp' if i%2 else 'ice')
    _signal_mast(equip,lights,x-110,-251,830,99,.9)
    _signal_mast(equip,lights,x+110,-251,830,61,.9)
    for side in (-1,1):
        equip.tube([(x+side*97,-204,830),(x+side*97,-204,855),
                    (x+side*97,67,855),(x+side*97,82,868),(x+side*54,122,868)],5,'silver',8)
        for j in range(5):
            equip.box((x+side*97,-181+51*j,844),(18,9,32),'steel')
    obs=[b.finish(n,parent) for b,n in (
        (shell,'管制中心｜双塔支墩与风闸'),(gallery,'管制中心｜跨线监控廊'),
        (cabin,'管制中心｜空港指挥台'),(equip,'管制中心｜冷凝矩阵与天线'),
        (lights,'管制中心｜窗带与通行灯'))]
    repeat(obs,B)
    sign.finish('管制中心｜01 — 07 分区标记',parent)


def build(parent):
    _dam(coll('01 · 环形防护坝',parent))
    _inner_network(coll('02 · 七条运载线',parent))
    _command(coll('03 · 交通管制与机电中心',parent))
    _outer(coll('04 · 外围高架与转运站',parent))


def _terminal(station,roof,lights,forecourt,x,y,z,half,orient,seed):
    """A shaft-head freight exchange at each dead end. The enclosed docks link
    the raised road decks to the underground approach, above local snow level."""
    rng=Random(seed)
    xx=x+218
    w=333 if half>55 else 245
    _taper(station,xx,y,-190,z-40,507,w*2,450,2*w-70,'concrete',cut=26)
    station.box((xx,y,z-38),(476,2*w-54,33),'slate',cut=18)
    station.box((xx,y,z-18),(468,2*w-58,19),'steel',cut=12)
    station.box((xx,y,z-5),(436,2*w-64,10),'asphalt',cut=8)
    # Large bay at the road end, deep shelter and functional lift housings.
    station.box((x+410,y,z+63),(49,2*w-90,138),'hull',cut=9)
    station.box((x+382,y,z+54),(8,2*half+32,108),'black',cut=3)
    for i in range(10):
        station.box((x+376,y,z+6+10*i),(6,2*half+14,5),'slate')
    for i in range(4):
        lights.box((x+373,y+half*(i-1.5)*.45,z+102),(7,.28*half,6),'window')
    for side in (-1,1):
        c=half+30
        # Dock support bands, crossing structures above traffic height.
        for i in range(7):
            u=x+33+i*56
            station.box((u,y+c*side,z+67),(19,22,144),'steel',cut=3.5)
            station.box((u,y+c*side,z+18),(28,28,37),'ochre' if i==0 else 'hull',cut=4)
            station.beam((u,y+c*side,z+82),(u,y+side*(c-43),z+132),10,10,'pale')
            lights.box((u,y+side*(c-12),z+65),(8,5,18),'window' if i%2 else 'ice')
        for i in range(4):
            u=x+56+i*103
            station.box((u,y+side*(w-38),z-123),(52,41,166),'hull',cut=6)
            station.box((u,y+side*(w-26),z-122),(30,30,125),'dark',cut=4)
            station.box((u,y+side*(w-11),z-90),(20,14,15),'ochre')
            lights.box((u,y+side*(w-17),z-47),(17,6,7),'amber')
        station.box((x+210,y+side*(w-48),z+7),(395,19,21),'pale')
        for i in range(5):
            t=y+side*(w-74)
            u=x+47+i*82
            roof.box((u,t,z+19),(56,34,38),rng.choice(('hull','slate','red','dark')),cut=3)
            roof.box((u,t,z+40),(61,34,4),'pale')
            for j in range(3):
                roof.box((u+14*j-14,t,z+44),(6,28,6),'steel')
        # Painted loading marks, necessarily protected by the overhead canopy.
        for y1 in (6,half-7):
            forecourt.box((x+191,y+side*y1,z+.13),(381,1.5,.22),'yellow' if y1==6 else 'white')
        for j in range(9):
            forecourt.box((x+14+25*j,y+side*(half*.54),z+.12),(12,1.6,.21),'white')
        for k in range(4):
            z1=z-55-44*k
            station.box((x-15,y+side*(w*.57),z1),(22,w*.66,11),'steel')
            lights.box((x-27,y+side*(w*.57),z1+2),(3,51,6),'dim' if k%3 else 'window')
    roof.box((x+216,y,z+137),(414,2*half+95,22),'hull',cut=18)
    roof.box((x+216,y,z+152),(419,2*half+109,14),'pale',cut=15)
    roof.box((x+216,y,z+161),(392,2*half+84,7),'slate',cut=12)
    for j in range(8):
        u=x+33+51*j
        roof.box((u,y,z+167),(6,2*half+77,8),'silver')
        if j%2==0: lights.box((u,y,z+123),(8,2*half-6,5),'dim')
    # Off-centre machine house with inspection deck, exhaust stacks and yard beacons.
    t=y+orient*(w-135)
    roof.box((x+302,t,z+103),(145,140,211),'steel',cut=14)
    roof.box((x+302,t,z+181),(153,157,34),'hull',cut=12)
    _window_belt(roof,lights,x+302,t,z+212,145,146,rng,.83)
    roof.box((x+302,t,z+231),(163,158,23),'hull',cut=15)
    roof.box((x+302,t,z+244),(176,178,12),'pale',cut=19)
    roof.box((x+302,t,z+259),(97,94,21),'steel',cut=9)
    _signal_mast(roof,lights,x+302,t,z+269,94,.9)
    _signal_mast(roof,lights,x+244,t+orient*63,z+250,56,.7)
    for i in range(3):
        u=x+63+56*i
        t1=y-orient*(w-135)
        station.pipe((u,t1,z),(u,t1,z+128+18*i),22,'hull',12)
        station.pipe((u,t1,z+124+18*i),(u,t1,z+138+18*i),24,'dark',12)
        for j in range(4):
            station.pipe((u,t1,z+19+29*j),(u,t1,z+26+29*j),23,
                         'ochre' if j%3==0 else 'steel',12)
        lights.box((u,t1,z+138+18*i),(6,6,7),'beacon')
    # Pressure vessels and low industrial buildings group against the foundations.
    for side in (-1,1):
        y0=y+side*(w+120)
        for i in range(4):
            u=x+30+100*i
            z1=z-rng.uniform(47,132)
            station.pipe((u,y0,-192),(u,y0,z1),43,'slate' if i%3==1 else 'hull',14)
            station.pipe((u,y0,z1-7),(u,y0,z1+6),46,'steel',14)
            station.pipe((u,y0,z1+6),(u,y0,z1+24),44,'pale',14,r2=13)
            station.pipe((u,y0,z1+24),(u,y0,z1+39),13,'dark',10)
            lights.box((u,y0,z1+39),(5,5,5),'beacon')
            station.tube([(u,y0,z1),(u,y0-side*44,z1+18),(u,y0-side*77,z1+18),
                          (u,y0-side*117,z1+48),(u,y0-side*157,z1+48)],7,'silver',8)
    for i in range(5):
        u=x-82-i*157
        t=y-orient*(w+76+rng.uniform(0,60))
        z1=rng.uniform(288,365)
        _taper(station,u,t,-184,z1,138,209,123,179,'hull',cut=7)
        station.box((u,t,z1+2),(141,207,9),'pale',cut=8)
        station.box((u,t,z1+10),(97,170,8),'dark',cut=4)
        for j in range(3):
            station.box((u,t-53+j*53,z1+19),(81,28,17),'steel',cut=3)
            lights.box((u-63,t-53+j*53,z1-18),(4,32,5),'window')
        if i%2==0: _signal_mast(roof,lights,u+36,t-61,z1+26,52,.67)


def _yards(style):
    """Three related but non-identical interchanges, graded in elevation.
    Return the trunk, an optional grade-separated branch and siding metadata.
    """
    orient=-1 if style==1 else 1
    tangent=.52
    merge=17540.
    shear=hypot(1,tangent)/tangent
    left,right=merge-50*shear,merge+50*shear
    if style==2:
        trunk=[(15800,0,700,0,0),(16940,0,675,0,0),(21000,1460,658,.42,-.02),
               (24700,1920,503,-.19,-.07),(25300,1850,472,0,0)]
        return _chain(trunk,96),None,[]
    # The upper level crosses only after full minimum clearance has been reached.
    trunk=[(15800,0,700,0,0),(16940,0,675,0,0),(left,0,675,0,0),(right,0,675,0,0),
           (18190,0,675,0,0),(19950,orient*(950-180*style),680,0,0),
           (23700,orient*(-1650+240*style),565,-.42*orient,-.066),
           (25300,orient*(-2150+230*style),460,0,0)]
    side=-orient
    branch=[(merge+265,side*(84+265*tangent),675,side*tangent,0),
            (20300,side*(1820-414*style),801,0,0),
            (23900,orient*(1560+150*style),655,.42*orient,-.115),
            (25300,orient*(1960+60*style),460,0,0)]
    path=[(merge,84*side,675,-side*shear,0.)]+_chain(branch,96)
    return _chain(trunk,96),path,[(side,left,right)]


def _viaduct(path,half,gaps,other,parts,seed):
    deck,mark,support,kit,lights,convoy,station,roof = parts
    _deck(deck,mark,path,half,gaps,half>50)
    primary=half>50
    rng=Random(seed)
    # Slender graded piers, with a clear span over the lower viaduct.
    distance=0
    last=-205
    for i,p in enumerate(path):
        x,y,z=p[:3]
        if i:
            distance+=hypot(x-path[i-1][0],y-path[i-1][1])
        if i==0 or i==len(path)-1: continue
        a=atan2(-p[3],p[4])
        dist=99999 if not other else min(hypot(x-q[0],y-q[1]) for q in other)
        if 16340<x<25170 and distance-last>=316 and (not other or dist>187 or primary):
            _pier(support,lights,p,half,True)
            last=distance
        if any(l-13<x<r+13 for side,l,r in gaps) or dist<98: continue
        if i%16==9 and dist>381 and abs(p[3])<.82:
            _signal_gantry(kit,lights,x,y,z,half*2,a,i%2)
        else:
            _roadside(kit,lights,p,half,i,i%4!=3)
        if i%21 in (3,4,5) and dist>500 and x<20100:
            # Truck positions in the relatively flat departure section.
            lane=rng.choice((1,-1))*14
            prev,nxt=path[i-1],path[i+1]
            grade=(nxt[2]-prev[2])/hypot(nxt[0]-prev[0],nxt[1]-prev[1])
            _truck(convoy,lights,*_at(p,lane,.03),a+(pi if lane>0 else 0),rng.choice(('hull','ochre','red')),
                   grade=(grade*cos(a),grade*sin(a)))
    for side in (-1,1):
        v=(half-17)*side
        _sweep(support,path,[(v-3,-24),(v+3,-24),(v+3,-14),(v-3,-14)],'dark')
        for i in range(len(path)-1):
            p,q=path[i:i+2]
            if i==0 and not primary: continue
            if any(s==side and l<(p[0]+q[0])*.5<r for s,l,r in gaps): continue
            support.beam(_at(p,v,-24),_at(q,v,-24),6,6,'steel')
            if i%2==0:
                lights.box(_at(p,side*half,-6),(11,3,5),'dim' if i%3 else 'window',rz=atan2(-p[3],p[4]))
    x,y,z=path[-1][:3]
    _terminal(station,roof,lights,mark,x,y,z,half,1 if y>0 else -1,seed)


def _outer(parent):
    for style,indices in enumerate(((0,3,6),(1,4),(2,5))):
        parts=tuple(Batch() for _ in range(8))
        main,branch,gaps=_yards(style)
        _viaduct(main,84,gaps,branch,parts,520+style)
        if branch:
            _viaduct(branch,50,[],main,parts,762+style)
        names=('环外高架｜曲线桥面','环外高架｜分流标线','环外高架｜桥塔与副梁',
               '环外高架｜通行门架','环外高架｜导航信号','环外高架｜工程车队',
               '矿料转运｜井口与罐区','矿料转运｜场站与机房')
        suffix=' · '+('东线','西线','北线')[style]
        obs=[b.finish(n+suffix,parent) for b,n in zip(parts,names)]
        repeat(obs,[B[i] for i in indices])


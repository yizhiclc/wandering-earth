"""行星发动机 | 七组双摇臂、电液推杆与偏转机构承台

Master points along +X.  Each functional bank has a linked mesh at each of
the seven radial axes.  All coordinates are meters and all ribs, hinges,
screens, stencil plates and hydraulic rods are modeled, not image cards.
"""
from math import cos, sin, tau, sqrt, hypot
from random import Random
from kit import Batch, B, repeat

def _ccw(p):
    p=list(p)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))<0:
        p.reverse()
    return p

def _inset(p,d):
    # Offset a CCW outline by a face's chamfer distance.
    q=[]
    for i,(x,y) in enumerate(p):
        a,b=p[i-1]
        c,e=p[(i+1)%len(p)]
        u,v=x-a,y-b
        j,k=c-x,e-y
        ll,mm=hypot(u,v),hypot(j,k)
        u,v,j,k=u/ll,v/ll,j/mm,k/mm
        shift=d/max(.14,1+u*j+v*k)
        q.append((x-shift*(v+k),y+shift*(u+j)))
    return q

def _translate(u,v,axis,h):
    if axis=='xz': return u,-h,v
    if axis=='yz': return h,u,v
    return u,v,h

def _loft(b,profiles,axis,materials,caps=None,transform=None):
    """Connect equisized polygonal sections. If uncapped, return through bore."""
    n=len(profiles[0][0])
    m=len(profiles)
    verts=[]
    faces=[]
    keys=[]
    for shape,h in profiles:
        for u,v in shape:
            pos=_translate(u,v,axis,h)
            verts.append(transform(*pos) if transform else pos)
    for k,mat in enumerate(materials):
        t=k*n
        s=((k+1)%m)*n
        for i in range(n):
            j=(i+1)%n
            faces.append((t+i,t+j,s+j,s+i))
            keys.append(mat)
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))])
        keys.extend([caps,caps])
    b.mesh(verts,faces,keys)

def _plate(b,p,t1,t2,mat,bev=0,axis='xz',edge=None,transform=None):
    if axis=='xz': t1,t2=-t2,-t1
    a,c=sorted((t1,t2))
    p=_ccw(p)
    d=min(bev,(c-a)*.39)
    if d>0:
        q=_inset(p,d)
        profile=[(q,a),(p,a+d),(p,c-d),(q,c)]
        _loft(b,profile,axis,[edge or mat,mat,edge or mat],mat,transform)
    else:
        _loft(b,[(p,a),(p,c)],axis,[mat],mat,transform)

def _edge(b,pts,y,w,h,mat,closed=False):
    for (x,z),(a,c) in zip(pts,pts[1:]+(pts[:1] if closed else [])):
        b.beam((x,y,z),(a,y,c),w,h,mat,up=(0,1,0))

def _frame(b,p,a,c,w,mat,lip,axis='xz',d=3,transform=None):
    """Closed front and back bevels, including the internal return wall."""
    p=_ccw(p)
    if axis=='xz': a,c=-c,-a
    a,c=sorted((a,c))
    d=min(w*.31,d,(c-a)*.32)
    p1=_inset(p,d)
    p2=_inset(p,w-d)
    p3=_inset(p,w)
    sections=[(p,a+d),(p,c-d),(p1,c),(p2,c),(p3,c-d),(p3,a+d),(p2,a),(p1,a)]
    _loft(b,sections,axis,[mat,lip,mat,lip,'dark','steel',mat,mat],None,transform)

def _cut(x,z,width,height,corner):
    w,h=width/2,height/2
    return [(x-w+corner,z-h),(x+w-corner,z-h),(x+w,z-h+corner),
            (x+w,z+h-corner),(x+w-corner,z+h),(x-w+corner,z+h),
            (x-w,z+h-corner),(x-w,z-h+corner)]

def _pivot(b,x,z,Y,r,small=False):
    # Transverse trunnion with a recessed dark gasket, machined bearing,
    # castellated locknut and screws. Both caps remain visible at grazing angles.
    b.pipe((x,-Y,z),(x,Y,z),r*.94,'dark',24)
    for s in (-1,1):
        def at(f):return (x,s*(Y+f*r),z)
        for start,end,a,c,m,n in [
                (-.08,.03,1.1,1.1,'void',24),
                (.01,.08,1.056,1.01,'steel',24),
                (.05,.16,.98,.96,'hull',24),
                (.155,.20,.965,.91,'silver',24),
                (.19,.23,.76,.76,'black',24),
                (.22,.28,.68,.68,'brass',24),
                (.27,.31,.642,.60,'dark',24),
                (.285,.36,.50,.50,'steel',12),
                (.35,.40,.50,.46,'pale',12),
                (.39,.42,.30,.30,'dark',16),
                (.41,.43,.19,.18,'silver',8)]:
            b.pipe(at(start),at(end),r*a,m,n,r*c)
        for i in range(8 if small else 16):
            a=tau*i/(8 if small else 16)
            u,v=x+.835*r*cos(a),z+.835*r*sin(a)
            b.pipe((u,s*(Y+.19*r),v),(u,s*(Y+.24*r),v),.041*r,'dark',6)
        if not small:
            for i in (0,1,2,3):
                a=tau*(i+.5)/4
                u,v=x+.884*r*cos(a),z+.884*r*sin(a)
                b.box((u,s*(Y+.226*r),v),(.067*r,.054*r,.156*r),'ochre',ry=-a)

def _ram(b,p,q,r,boot=True):
    # Telescoping cylinder stack; 'p' is fixed, 'q' is on the moving member.
    def pt(t):return tuple(x+t*(y-x) for x,y in zip(p,q))
    ranges=[
        (0,.1,1.12,1.12,'black'),(.065,.13,1.38,1.22,'hull'),(.118,.50,1.09,1.09,'slate'),
        (.14,.175,1.16,1.16,'steel'),(.378,.402,1.135,1.135,'steel'),
        (.41,.433,1.16,1.16,'red'),(.446,.504,1.21,1.21,'steel'),
        (.491,.529,1.22,1.04,'pale'),(.52,.546,1.02,1.02,'black'),
        (.534,.884,.721,.721,'chrome'),(.86,.895,.93,.93,'brass'),
        (.882,.923,1.05,1.11,'steel'),(.919,1,1.12,1.12,'dark')]
    for t,u,a,c,m in ranges:
        b.pipe(pt(t),pt(u),a*r,m,16,c*r)
    if boot:
        for j in range(8):
            t=.537+.014*j
            b.pipe(pt(t),pt(t+.0086),r*(1.01-j*.012),'black' if j%3 else 'dark',16)

def _stripe(b,x,y,z,w,h,tone='ochre'):
    # Subtle demarcations on an access-panel corner.
    for i in range(3):
        x1=x+w*1.7*i
        _plate(b,[(x1,z),(x1+w,z),(x1+w+.55*h,z+h),(x1+.55*h,z+h)],
               y-.4,y+.4,tone)

def _mark(b,s):
    # 03. Split stencil numerals on the upper cheek armor (no external fonts).
    tx,ty,tz=4391,246.3*s,6467
    def stencil(points):
        _plate(b,[(tx-s*a,tz+u) for a,u in points],ty-.7,ty+.7,'dark')
    for offset,digit in [(-39,'0'),(39,'3')]:
        for angle in (-1,1):
            stencil([(offset-20,angle*45),(offset-25,angle*51),(offset-21,angle*55),
                     (offset+20,angle*55),(offset+27,angle*48),(offset+22,angle*40),(offset-14,angle*40)])
            for side in ((-1,1) if digit=='0' else (1,)):
                stencil([(offset+side*x,angle*z) for x,z in
                         [(18,35),(27,45),(33,38),(33,3),(18,3)]])
        if digit=='3':
            stencil([(offset+a,c) for a,c in [(-14,7),(13,7),(13,-7),(-15,-7),(-21,-1)]])


def _span(points,z):
    # Exact width through the skewed trapezoidal intake section at level z.
    u=[(x+(a-x)*(z-v)/(c-v)) for (x,v),(a,c) in
       zip(points,points[1:]+points[:1]) if (v<=z<c or c<=z<v)]
    return (min(u),max(u)) if u else (0,0)

def _banks(shell,blade,detail,lights):
    center=[(-438,4370),(438,4370),(527,4440),(527,4615),(527,4878),
            (477,4935),(-477,4935),(-527,4878),(-527,4615),(-527,4440)]
    wing=[(570,4372),(1130,4372),(1183,4415),(1183,4483),
          (895,4858),(846,4882),(574,4882),(539,4845),(539,4475)]
    def shape(x,y,z):
        # Fold the lower grill towards the outboard edge of the shoe.
        return x+max(0,4615-z)*1.34,y,z
    def side(x,y,z):
        return x-.17*(abs(y)-530),y,z

    for s in (0,-1,1):
        p=_ccw([(s*u,v) for u,v in wing] if s else center)
        morph=side if s else shape
        front=4700 if s else 4555
        w=48 if s else 42
        _frame(shell,p,3970,front,w,'hull','pale','yz',10,morph)
        p2=_inset(p,14)
        _frame(shell,p2,front-10,front+5,10,'slate','silver','yz',2,morph)
        # Inner liner and a shadow backing recessed well behind the blades.
        _frame(shell,_inset(p,w-4),4170,front-31,15,'steel','silver','yz',2,morph)
        _plate(shell,_inset(p,w),front-248,front-182,'void',3,'yz',transform=morph)
        # Each blade has an aerofoil profile and a rolled leading lip.  Leave
        # the intake dark between blades; isolated viewports seat in the rim.
        gr=_inset(p,w-7)
        for i in range(17 if not s else 15):
            z=4433+i*26.5
            y0,y1=_span(gr,z)
            if y1-y0<36:continue
            z0=z+2
            xf=front-(88 if s else 68)
            a,b=morph(xf,y0,z0),morph(xf,y1,z0)
            blade.beam(a,b,108,9,'dark' if i%4 else 'slate',up=(.17,0,1))
            a,b=morph(xf+50,y0,z0-8),morph(xf+50,y1,z0-8)
            blade.beam(a,b,9,7,'steel',up=(.17,0,1))
            if i in (5,6,11):
                for j in (1,2,5):
                    y=y0+(y1-y0)*(j+.5)/7
                    detail.box(morph(xf-51,y,z0+7),(18,29,16),'black',cut=2)
                    lights.box(morph(xf-41,y,z0+9),(6,26,5),'window' if i!=11 else 'dim')
        if not s:
            for sign in (-1,1):
                for y in (132,285,420):
                    y*=sign
                    blade.beam(morph(front-138,y,4615),morph(front-138,y,4901),14,18,'black')
                    blade.beam(morph(front-138,y,4615),morph(front-138,y,4400),14,18,'black')
                for end in ((449,4907),(449,4401)):
                    # Four independent X-shaped spreaders on the folded face.
                    top=morph(front-10,sign*end[0],end[1])
                    start=morph(front-10,0,4615)
                    detail.beam(start,top,48,70,'hull',up=(1,0,0))
                    top=morph(front+27,sign*end[0],end[1])
                    detail.beam(morph(front+27,0,4615),top,11,8,'steel',up=(1,0,0))
                for y in (125,263,390):
                    detail.box((front+4,sign*y,4913),(18,14,40),'dark',cut=3)
                    lights.box((front+16,sign*y,4914),(8,7,9),'lamp' if y==390 else 'window')
            _plate(detail,_cut(0,4615,114,108,19),front-38,front+63,'steel',6,'yz','pale')
            _plate(detail,_cut(0,4615,86,82,9),front+60,front+69,'pale',2,'yz')
            _plate(detail,_cut(0,4615,64,64,11),front+67,front+71,'slate',1,'yz')
            for y in (-32,32):
                for z in (4584,4646):
                    detail.pipe((front+67,y,z),(front+76,y,z),4,'silver',6)
        else:
            for y,z in [(622,4830),(755,4830),(974,4670),(1096,4503)]:
                blade.beam(morph(front-155,y*s,4400),morph(front-155,y*s,z),20,18,'black')
            for i in range(5):
                y=s*(613+i*48)
                detail.box(morph(front+1,y,4856),(19,19,29),'dark',cut=2)
                lights.box(morph(front+12,y,4856),(5,12,6),'ice' if i in (0,4) else 'dim')
            for j in range(4):
                y=s*(658+48*j)
                detail.box((4364,y,4888),(502,39,17),'slate' if j%2 else 'steel',cut=5)
                detail.box((4364,y,4897),(453,20,8),'hull',cut=4)
            for j in range(10):
                z=4496+j*38
                y=s*(1181-j*29.18)
                xf=front-.17*(abs(y)-530)
                detail.beam((4120,y,z),(xf-22,y,z),11,17,'steel',up=(0,s*.78,.61))
            # An auxiliary line of steam baffling along the intake roof.
            for x in (4208,4464):
                detail.beam((x,887*s,4872),(x,1190*s,4482),37,29,'hull')
                detail.beam((x,887*s,4886),(x,1190*s,4496),18,13,'pale')
            for j in range(3):
                y=s*(870+95*j)
                z=4882-j*123
                detail.box((4464,y,z),(63,37,29),'dark',cut=4)
                lights.box((4464,y+s*12,z+18),(23,8,7),'lamp' if j<2 else 'beacon')

    # Raised upper platform on the converging ducts.
    base=[(3715,-416),(3832,-538),(4370,-538),(4569,-450),
          (4569,450),(4370,538),(3832,538),(3715,416)]
    recessed=[(min(4280,x),y) if x>4370 else (min(4250,x),y) for x,y in base]
    _plate(shell,recessed,4720,4920,'dark',11,'xy','steel')
    _plate(shell,base,4891,4953,'hull',9,'xy','pale')
    _plate(shell,_inset(base,43),4949,4960,'dark',3,'xy')
    _plate(shell,_inset(base,56),4954,4978,'steel',5,'xy')
    # Utility catwalks, service recesses and warning marks, at pedestrian scale.
    for s in (-1,1):
        for j in range(8):
            x=3865+j*79
            detail.box((x,s*420,4979),(75,103,11),'hull' if j%3 else 'slate',cut=5)
            detail.box((x,s*452,4985),(68,5,3),'yellow' if j not in (1,2,6) else 'dark')
            for k in range(5):
                detail.box((x-26+k*13,s*413,4985),(7,57,4),'dark')
        for x in (3885,4017,4149,4281,4413):
            detail.box((x,489*s,4979),(26,31,46),'steel',cut=5)
            detail.box((x,489*s,5004),(32,34,12),'black',cut=3)
            lights.box((x,500*s,5010),(22,11,8),'lamp' if x!=4413 else 'beacon')
        for z in (4985,5001):
            detail.pipe((3820,488*s,z),(4430,488*s,z),3,'dark',8)
        for y in range(65,360,52):
            detail.box((4543,s*y,4946),(43,35,32),'pale',cut=3)
            detail.box((4567,s*y,4948),(8,27,12),'black')
            if y<230:lights.box((4571,s*y,4948),(5,18,6),'amber')


def _shoe(body,pins,util,lamp):
    # Horseshoe socket attached to the intake crown. The central gearbox is
    # suspended on an axle shared by the two thick clevis plates.
    outline=[(3772,-277),(3864,-368),(4383,-368),(4517,-246),
             (4517,246),(4383,368),(3864,368),(3772,277)]
    for inset,z0,z1,mat in [(0,4971,5007,'hull'),(13,5004,5021,'black'),
                          (21,5019,5059,'pale'),(39,5054,5090,'dark')]:
        _plate(body,_inset(outline,inset),z0,z1,mat,5,'xy','steel')
    p=[(3860,5050),(4458,5050),(4458,5114),(4338,5282),(4254,5335),
       (4125,5335),(4050,5275),(3860,5128)]
    q=[(3934,5094),(4403,5094),(4245,5296),(4138,5296)]
    for s in (-1,1):
        _plate(body,p,s*205,s*324,'hull',12,edge='pale')
        _plate(body,q,s*320,s*342,'slate',5,edge='silver')
        for j in range(5):
            x=3880+j*120
            util.box((x,334*s,5044),(36,35,39),'dark',cut=5)
            util.pipe((x,334*s,5061),(x,334*s,5073),14,'silver',6)
        for j in (0,1,2):
            x=3900+j*76
            util.box((x,s*331,5113),(47,15,29),'black',cut=5)
            lamp.box((x,s*342,5115),(26,8,10),'window')
        # Maintenance plates on the aft portion of the shoe.
        util.box((3886,s*248,5166),(125,103,106),'dark',cut=12)
        for j in range(7):
            util.box((3831,s*248,5133+j*11),(21,97,6),'silver')
    for j in range(4):
        y=-142.5+95*j
        util.box((4314,y,5110),(326,78,88),'black',cut=12)
        util.box((4449,y,5117),(68,59,87),'steel',cut=4)
        for k in range(6):
            util.box((4485,y,5088+k*11),(9,55,4),'brass' if j==2 else 'dark')
        util.pipe((4472,y,5172),(4332,y,5326),24,'chrome',12)
        util.pipe((4478,y,5165),(4427,y,5224),32,'steel',12)
    _pivot(pins,4182,5221,337,101)

def _rocker(body,plates,pins,pipes,util,lamps):
    # The lower rocker is thicker at its angled outer end.  Broad, relatively
    # quiet armor faces alternate with dense exposed bearings and feed lines.
    shape=[(3680,5318),(3822,5162),(4030,5162),(4216,5112),
           (4748,5318),(4878,5645),(4621,5864),(4440,5819),
           (4272,5652),(4150,5643),(3964,5798),(3806,5782)]
    _plate(body,shape,-186,186,'dark',25,edge='steel')
    nose=[(4330,5717),(4728,5338),(5056,5776),(4820,6056),
          (4611,6056),(4548,5952)]
    _plate(body,nose,-243,243,'steel',19,edge='hull')
    elbow=[(4240,5198),(4598,5334),(4733,5461),(4623,5631),
           (4468,5785),(4335,5639),(4270,5479)]
    face=[(3720,5314),(3836,5193),(4154,5183),(4211,5319),(4329,5442),
          (4277,5566),(4112,5566),(3964,5765),(3848,5754)]
    thigh=[(4361,5738),(4722,5359),(5055,5783),(4818,6060),(4611,6060)]
    shield=[(4399,5712),(4727,5395),(5031,5807),(4461,5807)]
    for s in (-1,1):
        _plate(plates,elbow,s*175,s*237,'hull',13,edge='pale')
        _plate(plates,face,s*178,s*233,'hull',13,edge='pale')
        _plate(plates,thigh,s*227,s*287,'hull',11,edge='pale')
        _plate(plates,shield,s*280,s*303,'slate',6,edge='steel')
        _plate(plates,_inset(shield,22),s*300,s*310,'hull',3)
        _frame(plates,shield,s*292,s*331,18,'pale','silver',d=5)
        _edge(plates,[(4459,5791),(4715,5407),(5010,5792)],323*s,14,14,'steel')
        _edge(plates,[(4396,5718),(4723,5386),(5033,5798)],327*s,13,15,'silver')
        _edge(plates,[(4251,5223),(4562,5342),(4668,5449)],245*s,13,22,'pale')
        # Edge breaks and split armor plates at the rear shoulder.
        _plate(plates,[(3743,5315),(3851,5213),(3890,5213),(3964,5726),(3881,5734)],
               225*s,250*s,'slate',6,edge='pale')
        _edge(plates,[(3882,5215),(3941,5475),(3970,5738)],246*s,19,21,'pale')
        for i in range(11):
            x=3817+9*i
            z=5350+24*i
            util.box((x,255*s,z),(62,10,11),'dark',ry=.36)
        for i in (0,1,2):
            util.box((4680+70*i,s*310,5740),(59,8,27),'dark',cut=2)
            util.box((4680+70*i,s*316,5740),(48,7,18),'glass',cut=2)
            if i!=1:lamps.box((4680+70*i,s*321,5740),(32,6,7),'dim' if i==2 else 'window')
        # Ring of stiffeners above the projecting chin.
        for j in range(4):
            util.beam((4922-j*12,s*262,5636-j*16),(5059-j*12,s*262,5785-j*16),21,32,'slate')
        _stripe(util,4591,310.2*s,5683,12,27)
        # Segmented pressure lines from trunnion to outer cheek, with clamps.
        for j in (0,1,2):
            path=[(4246+j*9,s*(224+j*14),5324),
                  (4348+j*9,s*(244+j*14),5362),
                  (4495+j*12,s*(244+j*14),5454),
                  (4570+j*12,s*(236+j*14),5561)]
            pipes.tube(path,9,'brass' if j==0 else 'steel',8)
        for j in range(3):
            util.box((4375+j*45,s*259,5376+j*28),(22,71,32),'silver',ry=-.56,cut=4)
        for j in range(6):
            x,z=4447+j*90,5849
            util.box((x,282*s,z),(67,29,26),'dark',cut=3)
            if j not in (0,5):
                lamps.box((x,300*s,z),(26,9,7),'lamp' if j==1 else 'window')

    # Golden aft brake and return pistons above the fixed base.
    for y in (-110,110):
        _ram(pipes,(3802,y,5252),(3488,y,5712),46,False)
        pipes.pipe((3728,y,5180),(3897,y,5353),64,'steel',16)
    # Front air deflector across the angled nose. Layered recesses expose a
    # bank of small front-running mechanisms between two separate outer cheeks.
    for s in (-1,1):
        for y in (75,155,215):
            util.beam((4751,y*s,5386),(5058,y*s,5787),39,60,'hull')
            if y==75:
                util.beam((4779,y*s,5402),(5041,y*s,5746),19,25,'pale')
    for j in range(11):
        u=.04+.085*j
        x,z=4760+u*314,5374+u*411
        util.box((x,0,z),(43,392,18),'dark' if j%2 else 'slate',ry=.65,cut=4)
        if j in (1,2,9):
            lamps.box((x+17,0,z-13),(9,111,5),'window',ry=.65)
    for j in (-1,1):
        util.beam((4763,256*j,5339),(5069,256*j,5778),53,54,'hull')
        util.beam((4788,256*j,5340),(5078,256*j,5747),23,21,'pale')
        # Three rear-facing service hatch handles.
        for i in range(3):
            util.box((3698+24*i,99*j,5362+67*i),(62,83,49),'steel',cut=7)
            util.box((3674+24*i,99*j,5362+67*i),(26,54,24),'black',cut=7)
            lamps.box((3659+24*i,99*j,5362+67*i),(8,35,8),'dim' if i else 'amber')
    # Lower free and upper pinned axes.
    _pivot(pins,4186,5527,243,115)
    _pivot(pins,4685,5498,333,59,True)
    _pivot(pins,4712,5925,295,131)
    _pivot(pins,3874,5683,261,59,True)


def _yoke(body,skins,pins,rams,bypass,detail,lamps):
    # Sockets at the rotating drum. The inner faces deliberately sink into
    # the annular housing so the eye and link remain anchored to its radius.
    block=[(3175,5712),(3379,5712),(3465,5789),(3496,6111),
           (3433,6378),(3372,6475),(3251,6475),(3175,6420)]
    _plate(body,block,-270,270,'dark',24,edge='steel')
    _plate(body,[(3215,5843),(3453,5843),(3538,5957),(3538,6114),
                 (3464,6277),(3215,6277)],-303,303,'steel',20,edge='hull')
    # Cantilever runs up from the clamped socket to the horizontal head.
    top=[(3350,5980),(3420,5916),(3597,5946),(3974,6079),
         (4068,6083),(4219,6231),(4209,6425),(4080,6530),
         (3951,6528),(3513,6377),(3375,6240)]
    _plate(body,top,-143,143,'steel',22,edge='hull')
    upper=[(3391,5999),(3448,5961),(3948,6103),(3964,6475),
           (3545,6344),(3420,6249)]
    brace=[(3392,5981),(3491,5978),(3756,6106),(3630,6132),
           (3473,6108),(3431,6126)]
    for s in (-1,1):
        _plate(skins,upper,139*s,194*s,'hull',11,edge='pale')
        _plate(skins,_inset(upper,29),190*s,202*s,'slate',3)
        _plate(skins,_inset(upper,44),200*s,216*s,'hull',4)
        _plate(skins,brace,185*s,235*s,'steel',8,edge='silver')
        _plate(skins,[(3857,6080),(3927,6101),(4004,6499),(3920,6470)],
               129*s,229*s,'slate',9,edge='pale')
        _edge(skins,[(3410,6079),(3643,6128),(3838,6189)],220*s,26,22,'dark')
        _edge(skins,[(3420,6234),(3519,6333),(3916,6450)],195*s,26,21,'pale')
        _edge(skins,[(3360,5946),(3510,5844),(3588,5754)],219*s,104,88,'steel')
        _edge(skins,[(3295,6284),(3364,6310),(3456,6376)],249*s,72,69,'pale')
        for i in range(6):
            x,z=3642+31*i,6233+i*10
            detail.box((x,217*s,z),(23,13,106),'dark',ry=.30)
            for j in (0,1):
                detail.box((x+8*j-4,225*s,z),(5,8,97),'steel',ry=.30)
        for i in range(3):
            detail.box((3669+i*47,221*s,6337+i*15),(39,15,31),'black',ry=-.3)
            lamps.box((3669+i*47,231*s,6337+i*15),(19,8,7),'lamp' if i==1 else 'window',ry=-.3)
        # Lower fixed eye, upper and lower hydraulic banks and their tie rods.
        _plate(body,[(3315,5717),(3504,5714),(3587,5808),(3545,5931),
                     (3457,5995),(3305,5963)],135*s,251*s,'slate',17,edge='pale')
        _ram(rams,(3478,165*s,5846),(4164,164*s,5527),60)
        _ram(rams,(3452,263*s,5848),(4153,265*s,5556),32,False)
        _ram(rams,(3883,95*s,5646),(4127,95*s,6219),37,False)
        for j in range(3):
            y=(207+12*j)*s
            bypass.tube([(3417,y,5842),(3507,y,5940+j*8),(3553,y,5934+j*8),
                         (3752,y,5845+j*8),(3793,y,5775),(3916,y,5693)],
                        5 if j!=2 else 8,('copper','dark','silver')[j],8)
        for i in range(5):
            rams.beam((3510+52*i,s*162,5838-26*i),(3510+52*i,s*262,5838-26*i),11,27,'steel')
        for j in range(3):
            detail.box((3410,244*s,6348+35*j),(161,52,23),'dark',cut=5)
            detail.box((3463,273*s,6348+35*j),(49,15,13),'pale',cut=3)
        for j in range(4):
            x,z=3472+124*j,6362+j*42
            detail.beam((x,139*s,z),(x+52,139*s,z+16),28,29,'slate')
            detail.beam((x,128*s,z+13),(x+48,128*s,z+27),10,11,'silver')
    # Spine on the upper member: transverse cable combs, bent tubes, screens.
    for j in range(8):
        y=-92+j*26
        bypass.tube([(3400,y,6183),(3505,y,6397),(3552,y,6422),
                     (3964,y,6558),(4042,y,6558),(4127,y,6290)],
                    10,['black','silver','steel','dark','brass','steel','dark','slate'][j],8)
    for i in range(6):
        x,z=3552+i*76,6424+i*25
        detail.box((x,0,z),(23,270,38),'slate',ry=-.32,cut=5)
        for y in (-110,110):
            detail.box((x,y,z+17),(17,14,11),'silver',ry=-.32)
    # Split-spine support pins.
    _pivot(pins,3436,6124,285,104)
    _pivot(pins,3480,5841,279,78)
    _pivot(pins,4094,6383,256,106)
    for s in (-1,1):
        _plate(skins,[(3281,6241),(3371,6205),(3444,6396),(3360,6469),(3299,6422)],
               271*s,298*s,'hull',7,edge='pale')
        for j in range(6):
            detail.box((3350,298*s,6294+20*j),(63,9,13),'black',ry=.18,cut=2)
            if j in (1,2,3):
                lamps.box((3348,305*s,6294+20*j),(31,6,6),'amber' if j==2 else 'window',ry=.18)

def _hull(body,plates,pins,pipe,util,decal,lights):
    # Blunt armored cap and opposing sockets spanning the stepped cut-outs.
    outline=[(4060,6244),(4145,6138),(4493,6138),(4590,6235),
             (4819,6235),(4888,6189),(4939,6196),(4939,6550),
             (4900,6594),(4234,6594),(4182,6642),(4135,6642),(4051,6513)]
    _plate(body,outline,-196,196,'dark',16,edge='steel')
    _plate(body,[(4483,6066),(4579,5939),(4680,5841),(4745,5841),
                 (4895,5991),(4895,6416),(4517,6402)],
           -155,155,'steel',16,edge='pale')
    plate=[(4090,6312),(4158,6170),(4191,6170),(4191,6320),
           (4215,6344),(4343,6344),(4368,6309),(4368,6168),
           (4499,6168),(4499,6254),(4585,6341),(4708,6341),
           (4710,6420),(4738,6420),(4738,6341),(4833,6341),
           (4918,6259),(4941,6259),(4941,6541),(4901,6580),
           (4230,6580),(4185,6649),(4142,6649),(4090,6560)]
    square=[(4180,6164),(4346,6164),(4346,6320),(4324,6340),(4216,6340),(4180,6306)]
    shroud=[(4502,6097),(4551,5970),(4602,6012),(4808,6012),
           (4866,5957),(4898,6021),(4898,6212),(4803,6311),(4599,6311),(4502,6219)]
    for s in (-1,1):
        _plate(plates,plate,s*184,s*226,'hull',11,edge='silver')
        _plate(plates,square,s*187,s*210,'slate',6,edge='steel')
        _plate(plates,_inset(square,14),s*206,s*218,'hull',3,edge='pale')
        _plate(plates,shroud,s*145,s*231,'slate',13,edge='pale')
        _frame(plates,_inset(shroud,12),s*224,s*247,15,'steel','silver',d=4)
        _plate(plates,[(4559,6049),(4848,6049),(4848,6200),(4788,6260),
                       (4622,6260),(4559,6201)],s*224,s*242,'hull',5)
        _edge(plates,[(4517,5983),(4582,6068),(4814,6068),(4886,5982)],
              257*s,34,32,'pale')
        _edge(plates,[(3921,6073),(3962,6061),(4182,6599)],247*s,58,46,'steel')
        _edge(plates,[(3924,6080),(3969,6087),(4176,6601)],273*s,12,12,'silver')
        # Registration plate with split stencil and a bank of inset micro vents.
        _plate(plates,_cut(4390,6464,276,164,27),225*s,239*s,'slate',4,edge='silver')
        _plate(plates,_cut(4390,6464,258,145,22),237*s,246*s,'pale',3)
        _mark(decal,s)
        for z in (6407,6520):
            for x in (4286,4494):
                util.pipe((x,244*s,z),(x,250*s,z),5,'steel',6)
        for i in range(3):
            util.box((4176,s*228,6472+i*32),(81,15,18),'dark',cut=3)
            util.box((4176,s*237,6479+i*32),(80,8,5),'pale',cut=1)
        for i in range(8):
            x=4560+i*17
            util.box((x,s*227,6485),(13,14,89),'black',cut=3)
            util.box((x,s*236,6485),(4,13,76),'slate',cut=1)
        # Small square service box on the outboard jaw.
        _plate(plates,_cut(4840,6458,147,158,17),225*s,238*s,'slate',4,edge='pale')
        _plate(plates,_cut(4840,6458,118,128,10),235*s,242*s,'dark',2)
        for j in range(4):
            util.box((4843,244*s,6414+j*28),(96,13,18),'steel' if j else 'dark',cut=3)
            if j in (0,1): lights.box((4843,253*s,6412+j*28),(62,7,7),'window' if j else 'ice')
        for j in range(8):
            util.box((4618,s*250,6102+16*j),(52,16,8),'dark',cut=1)
            util.box((4791,s*250,6102+16*j),(52,16,8),'dark',cut=1)
        for j in range(7):
            util.box((4280,s*220,6193+18*j),(89,12,10),'dark',cut=2)
        for j in range(8):
            util.box((4290+j*80,s*213,6584),(63,29,25),'pale' if j%2 else 'steel',cut=4)
            if j in (0,1,6,7):lights.box((4290+j*80,s*230,6581),(27,9,7),'window' if j in (1,6) else 'lamp')
        # Valve actuator externally visible on each side.
        pipe.tube([(4870,s*190,6312),(4917,s*236,6275),(4917,s*236,6080),
                   (4885,s*242,6051),(4838,s*249,6047)],11,'steel',10)
        pipe.tube([(4478,s*193,6200),(4478,s*249,6110),
                   (4498,s*253,6079),(4557,s*270,6056)],8,'brass',10)
        _stripe(decal,4200,226.2*s,6372,10,23)
    _pivot(pins,4162,6601,227,56,True)
    _pivot(pins,4707,6170,245,78)
    # Short suspended pistons visible through the lower head clearance.
    for y in (-105,-35,35,105):
        _ram(pipe,(4380,y,6180),(4207,y,5521),29,False)
    for i in range(7):
        x=4147+i*53
        util.box((x,0,6143),(42,341,41),'slate' if i%2 else 'dark',cut=6)


def _grille(body,screen,ducts,detail,lights):
    # Telescoped vanes inside the square end basket. The outer rail is tangent
    # to the published 10,303 m emitter envelope at the two widest corners.
    endm=5141.5
    bolt_end=sqrt(5151.5**2-200.3**2)
    outer=_cut(0,6406,416,348,24)
    _plate(body,_cut(0,6391,416,374,30),4907,4968,'dark',8,'yz','steel')
    _plate(body,_cut(0,6407,375,306,20),4955,4979,'void',3,'yz')
    _frame(body,_cut(0,6397,450,398,39),4918,4968,34,'hull','silver','yz',d=7)
    _frame(body,outer,5114,endm,21,'hull','silver','yz',d=5)
    _frame(screen,_inset(outer,12),5112,5137,18,'slate','steel','yz',d=4)
    for y in (-192,192):
        for z in (6249,6563):
            screen.box((5044,y,z),(192,24,24),'hull',cut=4)
    # Four by four cassette of baffled cooling cells.
    for i in range(4):
        for j in range(4):
            y=(i-1.5)*87.5
            z=6406+(j-1.5)*72
            ducts.pipe((4973,y,z),(5005,y,z),36,'steel',16,33)
            ducts.pipe((4998,y,z),(5096,y,z),31,'slate' if (i+j)%2 else 'dark',16,30)
            ducts.pipe((5004,y,z),(5010,y,z),32.5,'copper',16)
            ducts.pipe((5077,y,z),(5094,y,z),34,'hull',16,33)
            ducts.pipe((5094,y,z),(5099,y,z),31,'steel',16,30)
            ducts.pipe((5098,y,z),(5101,y,z),25,'void',16)
            ducts.pipe((5101,y,z),(5104,y,z),14,'black',12)
            ducts.pipe((5104,y,z),(5107,y,z),6,'steel',8)
            # A single diagonal in each bay prevents a heavy crosshatch pattern.
            dy=41 if (i+j)%2 else -41
            screen.beam((5131,y-dy,z-34),(5131,y+dy,z+34),5,6,'silver')
            if (i,j) in [(0,2),(3,2),(1,0),(2,0)]:
                lights.box((5105,y,z+13),(10,12,4),'amber' if j else 'window')
    for i in range(5):
        y=(i-2)*87.5
        screen.box((5126,y,6406),(20,10,300),'steel',cut=2)
        for z in (6264,6548):
            screen.box((5044,y,z),(186,13,14),'slate',cut=2)
    for j in range(5):
        z=6406+(j-2)*72
        screen.box((5119,0,z),(22,365,10),'hull',cut=2)
        for s in (-1,1):
            screen.box((5041,s*191,z),(193,13,13),'steel',cut=3)
        for i in range(5):
            y=(i-2)*87.5
            detail.box((5133,y,z),(14,19,16),'hull',cut=2)
            detail.pipe((5140,y,z),(5144,y,z),4,'dark',6)
    for x in (4982,5054,5117):
        for s in (-1,1):
            screen.box((x,s*194,6406),(12,13,309),'silver',cut=2)
        screen.box((x,0,6557),(11,365,13),'hull',cut=2)
    for s in (-1,1):
        for j in range(4):
            z=6262+72*j
            for x in (4978,5049):
                z1,z2=(z,z+72) if j%2 else (z+72,z)
                screen.beam((x,s*195,z1),(x+72,s*195,z2),8,8,'pale')
        # A fabrication seam, two service lamps and two angled cheek supports.
        for i in range(4):
            y=(i-1.5)*87.5
            screen.beam((4981,y+43*s,6559),(5052,y-43*s,6559),7,7,'steel')
        body.beam((4903,188*s,6173),(5037,188*s,6247),33,40,'hull')
        body.beam((5036,188*s,6247),(5131,188*s,6247),33,34,'pale')
        detail.box((5068,s*191,6232),(46,42,23),'dark',cut=4)
        lights.box((5068,s*209,6229),(22,11,7),'beacon')
        detail.box((5080,s*118,6570),(47,57,32),'dark',cut=3)
        lights.box((5080,s*118,6586),(33,33,9),'ice')
        for i in range(8):
            detail.pipe((5138,s*196,6287+33*i),(bolt_end,s*196,6287+33*i),4.3,'steel',6)

def _deck(hull,util,pipe,lights):
    # Upper skin, center strip, retracting service covers over the exchanger.
    roof=[(4135,-147),(4212,-214),(4892,-214),(4949,-172),
          (4949,172),(4892,214),(4212,214),(4135,147)]
    _plate(hull,roof,6563,6605,'steel',6,'xy','pale')
    _plate(hull,_inset(roof,15),6603,6617,'dark',4,'xy','hull')
    _plate(hull,_cut(4559,0,736,137,22),6610,6635,'hull',5,'xy','silver')
    for s in (-1,1):
        for i in range(3):
            x=4330+225*i
            # Slate reveal channels under pale panels, each panel edged by a
            # three-bar latch and split warning paint.
            _plate(hull,_cut(x,133*s,214,113,12),6613,6627,'pale' if i!=0 else 'hull',3,'xy')
            for j in range(5):
                util.box((x-83+35*j,s*172,6627),(17,12,7),'dark',cut=2)
            for j in range(3):
                util.box((x-67+26*j,s*109,6630),(12,41,9),'slate',cut=3)
            util.box((x+59,s*126,6629),(82,68,11),'slate',cut=5)
            for k in range(6):
                util.box((x+34+10*k,s*126,6634),(5,58,8),'silver')
        # Small maintenance galleries and a red navigation light at each end.
        pipe.tube([(4193,s*121,6591),(4237,s*166,6638),(4310,s*193,6657),
                   (4817,s*193,6657),(4898,s*181,6645),(4921,s*123,6589)],
                  6,'silver',8)
        for i in range(7):
            x=4316+82*i
            util.box((x,190*s,6638),(18,17,44),'dark',cut=3)
            util.box((x,190*s,6656),(23,22,17),'steel',cut=2)
        for x in (4234,4887):
            util.box((x,158*s,6633),(31,29,36),'black',cut=3)
            util.pipe((x,158*s,6641),(x,158*s,6668),11,'pale',8)
            lights.pipe((x,158*s,6667),(x,158*s,6679),8,'beacon',8)
        for x in (4213,4924):
            util.box((x,78*s,6625),(28,62,17),'slate',cut=4)
            util.box((x,78*s,6634),(18,45,8),'dark',cut=4)
    for j in range(3):
        x=4323+228*j
        _plate(hull,_cut(x,0,207,98,18),6632,6644,'slate' if j==1 else 'hull',4,'xy','pale')
        if j==1:
            util.box((x,0,6646),(170,72,8),'black',cut=4)
            for i in range(16):
                util.box((x-75+10*i,0,6650),(6,61,7),'steel',cut=1)
        else:
            util.box((x,0,6645),(162,57,9),'pale',cut=5)
            util.box((x-15,0,6651),(115,27,4),'hull',cut=5)
            for y in (-22,22):
                for dx in (-64,64):
                    util.pipe((x+dx,y,6649),(x+dx,y,6655),4,'steel',6)
    for j in range(6):
        y=-153+j*61
        util.box((4932,y,6604),(29,45,22),'steel',cut=3)
        if j in (1,4):lights.box((4948,y,6605),(8,31,8),'lamp')



def _looms(b,u,v,p,gauge=10):
    """Coupling set on a straight pressure line; u,v define the direction."""
    def lerp(t):return tuple(x+(y-x)*t for x,y in zip(u,v))
    w=gauge/max(1,sqrt(sum((x-y)**2 for x,y in zip(u,v))))
    for a,c,r,m in [(-1.46,-.55,1.34,'steel'),(-.61,.61,1.25,'black'),
                    (-.31,.31,1.39,'brass'),(.55,1.46,1.34,'hull')]:
        b.pipe(lerp(p+a*w),lerp(p+c*w),gauge*r,m,10)

def _pressure(jacket,valves,utility,lights):
    """External shutters, gaskets, cooling conduits and inspection spaces."""
    rng=Random(3168)
    for s in (-1,1):
        # Two air scoops share a ribbed transfer tunnel with the central plenum.
        jacket.box((4266,536*s,4664),(426,104,320),'dark',cut=17)
        jacket.box((4408,536*s,4664),(189,95,359),'steel',cut=21)
        for k in range(10):
            jacket.box((4513,531*s,4513+k*34),(37,76,18),'slate',cut=7)
        jacket.beam((4554,504*s,4892),(4687,579*s,4854),46,53,'hull')
        jacket.beam((4540,503*s,4590),(4667,571*s,4604),32,23,'steel')
        jacket.beam((4751,485*s,4505),(4687,571*s,4504),32,30,'hull')
        jacket.beam((4806,499*s,4426),(4674,616*s,4411),39,31,'hull')
        # Three wrapped course bands on the wing's tapered rake. Fine,
        # alternating short struts and cap plates accentuate the rake in rim light.
        def position(x,t,d=0):return (x,s*(1183-288*t+d*.793),4483+375*t+d*.609)
        for x in (4028,4365,4534):
            jacket.beam(position(x,.012),position(x,.999),39,23,'slate')
            jacket.beam(position(x,.01,12),position(x,.995,12),26,10,'hull')
            for i in range(7):
                t=.08+i*.14
                u=position(x,t,13)
                v=position(x,t,21)
                jacket.pipe(u,v,6.7,'silver',6)
        # Recessed bank of tiny evaporator cores, behind the swept forward edge.
        for row in (0,1):
            t=.31+row*.35
            jacket.beam(position(4042,t,3),position(4207,t,3),136,13,'slate',
                        up=(0,s*.793,.609))
            jacket.beam(position(4052,t,10),position(4197,t,10),117,12,'black',
                        up=(0,s*.793,.609))
            for k in range(14):
                x=4059+10*k
                a=position(x,t-.11,18)
                c=position(x,t+.11,18)
                jacket.beam(a,c,6,9,'steel' if k%4 else 'hull')
            for k in range(5):
                x=4059+31.5*k
                utility.box(position(x,t+.14,10),(19,21,9),'dark',rx=s*.655,cut=3)
                if k in (0,3,4):
                    lights.box(position(x,t+.14,16),(11,7,6),'dim' if row else 'window')
        # Header manifold to the fore panels, with individually machined collars.
        for n in range(3):
            x=4244+32*n
            a=position(x,.096,26)
            c=position(x,.925,26)
            q=position(x,-.004,-4)
            r=position(x,1.02,-4)
            valves.tube([q,position(x,.053,25),a,c,position(x,.961,24),r],
                        9,['steel','copper','chrome'][n],10)
            for t in (.12,.45,.84):
                _looms(valves,a,c,t,9)
        for k in range(4):
            t=.133+k*.238
            a,c=position(4211,t,20),position(4361,t,20)
            jacket.beam(a,c,14,55,'slate',up=(0,s*.793,.609))
            jacket.beam(position(4207,t,49),position(4364,t,49),
                        16,10,'silver',up=(0,s*.793,.609))
        # Slender recessed rail of access openings staggered across side cheeks.
        for k in range(15):
            x=4025+k*36
            jacket.box((x,s*1182,4446),(32,13,36),'slate',cut=2)
            jacket.box((x,s*1189,4446),(26,8,21),'black')
            for j in range(2):
                if rng.random()<.57:
                    lights.box((x+13*j-6.5,s*1193,4447),(9,5,6),
                               rng.choice(['window','dim','window']))
        for j in range(5):
            x=4036+j*124
            jacket.box((x,1183*s,4414),(58,27,34),'hull',cut=3)
            jacket.box((x,1196*s,4414),(32,7,15),'dark',cut=2)
        # Coaxial shutoff valves at the duct throat.
        for j in range(4):
            y=s*(598+j*71)
            for h,r,m in [(0,30,'dark'),(9,26,'steel'),(15,19,'brass'),(20,15,'slate')]:
                valves.pipe((4119,y,4881+h),(4119,y,4892+h),r,m,12)
            valves.pipe((4119,y,4908),(4119,y,4924),9,'silver',6)
            valves.tube([(4118,y,4918),(4103,y,4939),(3962,y,4939),
                         (3928,y,4898),(3928,y,4807),(3947,y,4775),
                         (4018,y,4775)],6,'dark' if j%2 else 'steel',8)
            for x in (3976,4080):
                valves.pipe((x,y,4939),(x+14,y,4939),9,'hull',8)
        for x in (3977,4080):
            jacket.box((x+6,s*704,4933),(18,253,26),'hull',cut=4)
        # Push rods along the two crest channels on either side of the shoe.
        for j in range(2):
            y=(522+j*23)*s
            a,c=(3841,y,4928),(4360,y,4928)
            valves.pipe(a,c,8,'steel' if j==0 else 'slate',10)
            for t in (.05,.27,.66,.89):
                _looms(valves,a,c,t,8)
            valves.tube([(4350,y,4928),(4435,y,4928),(4498,y,4864),(4506,y,4837)],8,'silver',8)

def _walk(b,pipes,light,base,span,side,seed):
    """A row of service windows, an access balcony and triangular brackets."""
    rng=Random(seed)
    x,y,z=base
    s=side
    def pt(u,v,w):return x+u,(y+v)*s,z+w
    def box(u,v,w,dx,dy,dz,m,c=0):
        b.box(pt(u,v,w),(dx,dy,dz),m,cut=c)
    # Main back and beams are buried in adjacent armor.
    box(span/2,-9,0,span+3,30,43,'dark',3)
    box(span/2,9,-17,span+14,56,9,'hull',4)
    box(span/2,1,24,span+9,40,9,'steel',4)
    count=max(round(span/13),1)
    pitch=span/count
    for i in range(count):
        t=(i+.5)*pitch
        box(t,6,4,pitch*.81,4,12,'glass')
        color='window' if (i//7)%3 else 'dim'
        if rng.random()<.67:
            light.box(pt(t,8,4),(pitch*.61,3,7),color)
        if i%5==1:
            box(t,7,2,pitch*.91,8,37,'slate')
            box(t,12,5,pitch*.55,5,18,'dark')
            box(t,16,13,pitch*.54,5,4,'pale')
            if i%3:
                light.box(pt(t,17,13),(pitch*.42,5,3),'lamp')
        if i%2==1:
            box(t,35,-9,3,4,17,'silver')
        if i%4==1:
            b.beam(pt(t,35,-20),pt(t,-12,-62),6,7,'steel')
            box(t,-6,-39,8,15,46,'slate')
            box(t,35,-18,12,8,11,'hull')
    for h in (-8,-1):
        pipes.pipe(pt(0,35,h),pt(span,35,h),1.4,'silver',6)
    for u in (7,span-7):
        box(u,10,12,9,19,35,'hull',2)
        box(u,14,30,13,34,8,'dark',2)
        light.box(pt(u,28,27),(8,9,4),'amber')

def _services(walk,ducts,panels,lights):
    rng=Random(271)
    for s in (-1,1):
        _walk(walk,ducts,lights,(4189,219,6208),276,s,46+s)
        _walk(walk,ducts,lights,(3903,325,5072),186,s,30+s)
        _walk(walk,ducts,lights,(4318,325,5072),102,s,14+s)
        # A flange on the collar, with six vertical push bars and dark
        # technical recesses.  The moving end is deliberately kept clean.
        for i in range(6):
            x=3262+i*28
            panels.box((x,s*297,6128),(18,20,302),'slate',cut=4)
            panels.box((x,s*303,6254),(24,30,31),'hull',cut=5)
            panels.box((x,s*303,6001),(24,30,31),'steel',cut=5)
            for j in range(4):
                panels.box((x,s*309,6050+46*j),(12,7,33),'dark')
                if rng.random()<.56:
                    lights.box((x,s*314,6050+46*j),(6,6,17),'window' if j%2 else 'dim')
        # Collar bolt feed ducts turn down behind the side arm, where short
        # telescoping pipes absorb the rotation of the inner race.
        for i in range(3):
            y=132+i*34
            x=3412+i*18
            start=(x,s*y,6430)
            finish=(x+153,s*y,6460)
            ducts.tube([(x-30,y*s,6330),start,(x+30,s*y,6460),finish,(x+179,s*y,6372)],
                       9,'copper' if i==0 else 'steel',8)
            for u in (x+42,x+86,x+123):
                ducts.pipe((u,s*y,6460),(u+12,s*y,6460),13,'hull',10)
        # Upper pin access lanes and slaved coolant lines.
        for j in range(3):
            y=(204+13*j)*s
            a,c=(4208,y,6618),(4885,y,6618)
            ducts.tube([(4206,y,6561),a,c,(4904,y,6584),(4892,y,6550)],
                       5,'steel' if j==0 else 'dark',8)
            for t in [.08,.32,.59,.81]:
                _looms(ducts,a,c,t,5)
        for i in range(7):
            panels.box((4245+i*100,s*215,6608),(12,47,44),'slate',cut=3)
        # Light-weight pipe bridge across the two cheek fasteners.
        for j in range(2):
            a=(4532,s*(324+10*j),5788+8*j)
            c=(4845,s*(324+10*j),5788+8*j)
            ducts.pipe(a,c,5,'silver' if j==0 else 'steel',8)
            for t in (.14,.5,.86):_looms(ducts,a,c,t,5)
        for x in (4532,4632,4748,4845):
            panels.box((x,s*325,5793),(10,39,31),'steel',cut=2)
        # A real segmented four-panel armor cover on the forward sloping hood.
        a,c=(4813,0,6058),(5058,0,5772)
        for i in range(4):
            t0=.032+i*.238
            t1=t0+.212
            def pt(t,y,d=0):
                return a[0]+(c[0]-a[0])*t+.76*d,y*s,a[2]+(c[2]-a[2])*t+.65*d
            panels.beam(pt(t0,117,4),pt(t1,117,4),173,11,'slate' if i%2 else 'hull')
            panels.beam(pt(t0+.008,117,11),pt(t1-.008,117,11),156,7,'hull')
            for j in range(5):
                y=58+j*29
                panels.beam(pt(t0+.044,y,15),pt(t0+.157,y,15),15,6,'dark' if i in (1,2) else 'steel')
            if i==2:
                lights.beam(pt(t0+.09,173,19),pt(t0+.09,102,19),6,6,'dim')
        for j in range(2):
            y=s*(39+j*26)
            ducts.tube([(4871,y,6158),(4913,y,6123),(4913,y,5993),
                        (4953,y,5953),(4981,y,5916)],8,'steel' if j else 'dark',8)
        # Bundled tension hoses between the two angular ribs, down the hidden
        # edge of the drive shoe, with lower return couplings.
        for j in range(5):
            y=(175+j*17)*s
            q=[(3790,y,5484),(3713,y,5374),(3713,y,5284),(3811,y,5156),
               (3911,y,5138),(3967,y,5058)]
            ducts.tube(q,6,['slate','copper','steel','dark','slate'][j],8)
            for t in (.18,.62):_looms(ducts,q[2],q[3],t,6)
        # Exposed gland housings, on the backs of the first two hinges.
        for j in range(9):
            y=(26+22*j)*s
            panels.box((4942,y,6146),(23,15,92),'dark',cut=4)
            for k in range(4):
                panels.box((4953,y,6119+19*k),(7,13,11),'steel' if k%2 else 'slate')
                if k==2 and j in (1,3,4):
                    lights.box((4957,y,6119+19*k),(6,9,5),'amber' if j==1 else 'window')
        panels.box((4902,114*s,6140),(80,211,147),'slate',cut=9)
        panels.box((4946,114*s,6188),(26,223,15),'hull',cut=3)
        panels.box((4946,114*s,6100),(26,223,15),'steel',cut=3)



def _dampers(b,lines,lights):
    # Four telescoping snubbers sit under the outer rocker and above the
    # saddle. Their corrugated gaiters are visible in the deep shadow gap.
    for i,y in enumerate((-156,-52,52,156)):
        x=4430
        b.box((x,y,5087),(110,95,46),'slate',cut=8)
        for h,w,m in [(5096,43,'steel'),(5105,40,'pale'),(5111,38,'dark'),
                      (5119,35,'steel'),(5178,35,'steel'),(5187,31,'brass'),
                      (5194,29,'black'),(5237,32,'dark'),(5245,39,'steel')]:
            b.pipe((x,y,h),(x,y,h+11),w,m,14)
        b.pipe((x,y,5113),(x,y,5187),25,'black',16)
        for h in range(5128,5178,7):
            b.pipe((x,y,h),(x,y,h+4),33,'dark',16,31)
        b.pipe((x,y,5196),(x,y,5245),20,'chrome',16)
        b.pipe((x,y,5244),(x,y,5318),37,'slate',16,43)
        b.box((x,y,5294),(109,96,55),'steel',cut=12)
        for s in (-1,1):
            p=(4488,y+39*s,5108)
            q=(4502,y+39*s,5215)
            lines.tube([(4459,y+13*s,5094),p,q,(4494,y+37*s,5247),
                        (4466,y+26*s,5264)],6,'copper' if i in (0,3) else 'dark',8)
            _looms(lines,p,q,.66,6)
        b.box((4485,y,5082),(29,73,23),'black',cut=5)
        for j in (-1,0,1):
            b.box((4499,y+j*20,5083),(10,18,15),'slate',cut=2)
            if j!=0:
                lights.box((4505,y+j*20,5083),(6,9,6),'window' if i in (0,3) else 'dim')
    # The main pin is locked by concentric pairs of small fasteners.
    for x,z,offset,r,count in [(4182,5221,337,101,20),(4186,5527,243,115,24),
                               (4712,5925,295,131,28),(4094,6383,256,106,21),
                               (3436,6124,285,104,20),(4707,6170,245,78,16)]:
        for i in range(count):
            a=tau*(i+.5)/count
            u,v=x+cos(a)*r*.545,z+sin(a)*r*.545
            for s in (-1,1):
                b.pipe((u,s*(offset+.29*r),v),(u,s*(offset+.34*r),v),
                       r*.032,'silver' if i%4 else 'brass',6)
    # Nested rim screws make the inspection scale apparent in close shots.
    for s in (-1,1):
        for k in range(13):
            y=s*(636+39*k)
            x=4700-.17*(abs(y)-530)
            b.pipe((x+3,y,4395),(x+8,y,4395),4,'silver',6)
            b.pipe((x+7,y,4395),(x+10,y,4395),2.5,'dark',6)
        for i in range(12):
            z=4510+i*29
            y=s*(1183-(z-4483)*.768-28)
            x=4700-.17*(abs(y)-530)
            b.pipe((x+2,y,z),(x+8,y,z),5,'steel',8)
            b.pipe((x+7,y,z),(x+11,y,z),3.5,'silver',6)
        for k in range(11):
            y=s*(40+k*38)
            b.pipe((4855,y,4384),(4871,y,4384),4.5,'steel',6)
            b.pipe((4870,y,4384),(4874,y,4384),3,'silver',6)

def build(parent):
    """Assemble one functional module, then distribute linked copies on B."""
    groups=[]
    def bank(label):
        b=Batch()
        groups.append((label,b))
        return b
    shell=bank('01｜冷却井 · 翼形集流罩')
    blade=bank('02｜冷却井 · 折流百叶')
    vents=bank('03｜冷却井 · 十字肋与检修廊')
    shoe=bank('04｜偏转机构 · 马蹄承台')
    rocker=bank('05｜偏转机构 · 下摇臂')
    cheek=bank('06｜偏转机构 · 三角护板')
    yoke=bank('07｜回转座 · 传动轭')
    yplate=bank('08｜回转座 · 斜撑护板')
    head=bank('09｜夹持头 · 箱形横梁')
    plate=bank('10｜夹持头 · 装甲分片')
    nose=bank('11｜夹持头 · 格架外框')
    bars=bank('12｜夹持头 · 端部格栅')
    cooler=bank('13｜夹持头 · 散热芯')
    hatch=bank('14｜夹持头 · 检修盖板')
    pins=bank('15｜关节 · 轴销与锁紧螺母')
    hydro=bank('16｜关节 · 并列推杆')
    line=bank('17｜关节 · 液压管束')
    service=bank('18｜附件 · 传动舱与电气设备')
    detail=bank('19｜附件 · 端部舱门与卡榫')
    mark=bank('20｜涂装 · 03 与警示斜纹')
    light=bank('21｜照明 · 检修窗与航空灯')
    jacket=bank('22｜换热 · 折面翅片')
    valves=bank('23｜换热 · 导管与控制阀')
    walk=bank('24｜检修 · 舷侧廊道')
    cables=bank('25｜检修 · 补偿软管')
    panels=bank('26｜检修 · 盖板及格栅')
    dampers=bank('27｜承台 · 波纹套与制动器')
    _banks(shell,blade,vents,light)
    _shoe(shoe,pins,service,light)
    _rocker(rocker,cheek,pins,line,service,light)
    _yoke(yoke,yplate,pins,hydro,line,service,light)
    _hull(head,plate,pins,hydro,detail,mark,light)
    _grille(nose,bars,cooler,detail,light)
    _deck(hatch,detail,line,light)
    _pressure(jacket,valves,service,light)
    _services(walk,cables,panels,light)
    _dampers(dampers,line,light)
    objects=[b.finish(name,parent) for name,b in groups if b.f]
    return repeat(objects,B)


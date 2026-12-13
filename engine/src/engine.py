"""Planetary engine / ignition crown & magnetic bearing"""
import random, math, bpy
from math import *
from mathutils import Vector,Matrix
from kit import *
from surface import Nodes,material,emit
from pathlib import Path
a14=tau/14
n14=[pi/2+i*a14 for i in range(14)]
def around(b,r,a,z,dx,dy,dz,m,cut=0,ry=0):
    b.box(polar(r,a,z),(dx,dy,dz),m,rz=a,ry=ry,cut=cut)
def xyz(x,y,z):
    return (x,y,z)
def yz(b,poly,x0,x1,m):
    if not ccw(poly):poly=poly[::-1]
    b.mesh([(x,y,z) for x in [x0,x1] for y,z in poly],cap_faces(len(poly)),m)
def xz(b,poly,y0,y1,m):
    if not ccw(poly):poly=poly[::-1]
    b.mesh([(x,y,z) for y in [y1,y0] for x,z in poly],cap_faces(len(poly)),m)
def radial_bevel(b,profile,w,m,n=24,center=0):
    b.lathe(profile,m,n,center-w,center+w)
def emitset(col,seq,angs=None):
    obs=[b.finish(n,col) for b,n in seq if b.f]
    if angs:repeat(obs,angs)
    return obs
def tower(b,l,x,y,z,w,h,dep,rows,rng):
    b.box((x,y,z),(dep,w,h),'glass',cut=2)
    b.box((x+1,y,z+h/2+1.5),(dep+5,w+6,4),'steel')
    b.box((x+1,y,z-h/2-1.5),(dep+5,w+6,4),'steel')
    d=x+dep/2+1
    c=rng.choice(['dim','window','window','ice'])
    step=w/round(w/12)
    for i in range(round(w/12)):
        yy=y-w/2+(i+.5)*step
        if i%6==0:
            b.box((d,yy,z),(4,step*.45,h),'dark')
            if rng.random()<.3:c=rng.choice(['lamp','ice','window','dim','dim'])
            continue
        for j in range(rows):
            if rng.random()<.52:continue
            l.box((d,yy,z-h/2+(j+.5)*h/rows),(3.5,step*.74,h/rows*.34),c)
def bands(b,radi,zs,m,n=224):
    for (ri,ro),(z0,z1),k in zip(radi,zs,m):b.ring(ri,ro,z0,z1,k,n)
def hub(parent):
    rng=random.Random(456)
    darks=['black','dark','machine','steel','machine','dark']
    tanks=coll('01  /  承力盘 · 深井桁架',parent)
    shell,ledge,belt=Batch(),Batch(),Batch()
    shell.lathe([(500,3155),(3050,3155),(3380,3230),(4110,3230),(4480,3400),(4480,4240),(4240,4350),(3820,4350),(3820,4532),(500,4532)],'dark',224)
    # annular lower tie rods and shear lips
    for r,z,h in [(3180,3160,92),(3640,3200,100),(4110,3180,104),(4480,3300,149),(4517,4000,75),(4540,4170,85)]:
        ledge.lathe([(r-125,z+h*1.1),(r-125,z+20),(r-99,z),(r-19,z),(r,z+21),(r,z+h-20),(r-20,z+h)],'steel',224)
    shell.ring(3790,4150,4280,4532,'void',224)
    shell.lathe([(420,4490),(4120,4490),(4310,4540),(4310,4610),(3940,4805),(3290,4805),(3020,5010),(420,5010)],'hull',224)
    # bevelled ring above trusses, stepped conical armor tiles
    belt.ring(4110,4320,4530,4587,'steel',224)
    belt.ring(4160,4310,4601,4618,'black',224)
    belt.lathe([(3940,4705),(4160,4690),(4157,4715),(3980,4816),(3940,4816)],'dark',224)
    for i in range(112):
        a=tau*i/112
        radial_bevel(belt,[(4160,4590),(4321,4600),(4321,4613),(4165,4702),(4100,4702)],pi/112-.0008,rng.choice(['slate','hull','hull','pale','hull','hull']),3,a)
        if i%4==0:
            around(belt,4236,a,4667,175,37,18,'dark',4,.511)
        radial_bevel(belt,[(3760,4740),(4100,4690),(4153,4718),(3968,4821),(3760,4821)],pi/112-.0005,'hull' if i%6 else 'pale',3,a)
    for j,(r,z,h) in enumerate([(3680,4801,32),(3520,4804,45),(3240,4880,44),(3080,4967,45)]):
        belt.ring(r-46,r,z,z+h,'silver' if not j%2 else 'dark',224)
    emitset(tanks,[(shell,'主轴包壳 · 受压筒'),(ledge,'下弦 · 防剪法兰'),(belt,'变径环 · 分瓣护甲')])
    b,c,p,l=Batch(),Batch(),Batch(),Batch()
    for i in range(16):
        a=-pi/7+(i+.5)*tau/112
        c.beam(polar(3170,a,3188),polar(4350,a,3264),55,120,'slate')
        b.beam(polar(3280,a,3139),polar(4430,a,3380),24,34,'steel')
        p.pipe(polar(3430,a+.01,3165),polar(4125,a+.01,3155),11,'copper',8)
        for j in range(3):
            r=3450+241*j
            around(c,r,a,3180,162,r*.042,85,rng.choice(darks),14)
            if rng.random()<.55:around(l,r,a+.012,3136,62,7,12,rng.choice(['lamp','amber','dim']))
        # outer skirt pylons in the dark gap
        if i%2:
            around(b,4264,a,4399,102,64,236,'steel',5,ry=.18)
        for s in [-1,1]:
            b.beam(polar(4210,a+s*.025,4493),polar(4300,a-s*.025,4255),16,23,'hull')
        around(c,4184,a,4412,46,210,159,'machine')
        for k in range(4):
            if rng.random()<.6:around(l,4210,a+(k-1.5)*.008,4388,14,21,6,'amber' if i%5 else 'ice')
        # exposed waist equipment
        for j in range(3):
            ang=a+j*.012-.012
            p.pipe(polar(3401,ang,4796),polar(3401,ang,4859),11,'chrome' if j==1 else 'dark',9)
            around(c,3410,ang,4878,151,38,39,rng.choice(darks),cut=6)
        around(c,3638,a,4861,91,165,rng.randrange(74,151),'machine',12)
        if i%4!=0:
            around(c,3754,a,4831,114,151,51,'slate',5)
            for j in range(3):
                around(c,3754,a+(j-1)*.012,4862,87,32,12,rng.choice(darks))
                if rng.random()<.5:around(l,3811,a+(j-1)*.012,4840,4,19,5,rng.choice(['window','dim','amber']))
        if i%4==1:
            around(b,3806,a,4867,31,27,93,'dark')
            around(l,3806,a,4915,19,13,11,'beacon')
    for i in range(8):
        a=-pi/7+(i+.5)*tau/56
        for r,z in [(3720,4892),(3350,4891),(3850,4840)]:
            around(p,r,a,(z+4797)*.5,26,34,z-4792,'dark',3)
            p.tube([polar(r,a+j*.0138,z) for j in range(-4,5)],8.5,rng.choice(['hull','copper','silver','slate']),7)
    emitset(tanks,[(b,'交叉抗扭梁'),(c,'外循环换热器'),(p,'集流管与压线排'),(l,'冷舱指示灯')],A)
    neck=coll('02  /  变矢量转台 · 暗舱层',parent)
    b,c,p,u,l=Batch(),Batch(),Batch(),Batch(),Batch()
    b.lathe([(260,4810),(3210,4810),(3210,5050),(2995,5345),(2995,5650),(3230,5705),(260,5705)],'black',224)
    for r,z,h,k in [(3220,4940,61,'dark'),(3228,5006,38,'steel'),(3040,5292,66,'dark'),(3160,5390,22,'silver'),(3190,5620,39,'machine'),(3244,5663,32,'dark')]:
        b.ring(2810,r,z,z+h,k,224)
    b.finish('轴封 · 柔性衬套',neck)
    for i in range(7):
        a=a14/7*(i-3)
        for j in range(3):
            ang=a+(j-1)*.016
            p.tube([polar(3334,ang,4846),polar(3334,ang,4940),polar(3114,ang,5260),polar(3114,ang,5418)],13.5 if j!=1 else 22,rng.choice(['brass','chrome','dark','steel']),9)
            around(u,3175,ang,5172,56,8,46,'black',ry=-.59)
            if i%2==0:around(l,3197,ang,5172,15,12,11,'amber')
        if i not in [1,5]:
            radial_bevel(c,[(3114,4980),(3350,4980),(3350,5040),(3140,5355),(3060,5355)],.0312,'slate' if i%3 else 'hull',3,a)
            for j in range(6):
                around(u,3266-j*14,a,5179+j*21,17,114,14,'dark',ry=.593)
        radial_bevel(c,[(3070,5377),(3180,5377),(3200,5410),(3200,5630),(3070,5630)],.0308,rng.choice(['steel','steel','dark','machine','hull']),3,a)
        around(u,3222,a+.0305,5548,70,18,238,'dark')
        if i%2==0:
            around(u,3212,a,5490,66,166,74,'glass',5)
            for j in range(8):
                if rng.random()<.44:around(l,3246,a+(j-3.5)*.0056,5481,8,12,8,rng.choice(['ice','lamp','dim']))
            around(u,3218,a,5543,86,175,9,'steel',3)
    emitset(neck,[(c,'桁片 · 回转隔热瓦'),(u,'过冷器 · 测压单元'),(p,'传动环液压管'),(l,'回转检修窗')],n14)
    collar(parent)
def collar(parent):
    col=coll('03  /  磁轴承 · 双层联动转环',parent)
    rng=random.Random(3100)
    b=Batch()
    b.lathe([(200,5651),(3124,5651),(3294,5700),(3294,6080),(3203,6123),(3203,6398),(3280,6398),(3280,6800),(200,6800)],'black',224)
    for r,z,h,k in [(3250,5668,31,'steel'),(3326,5713,18,'machine'),(3310,5996,30,'steel'),(3318,6032,44,'slate'),(3320,6081,24,'silver'),(3238,6180,36,'machine'),(3250,6240,51,'steel'),(3238,6317,12,'machine'),(3295,6355,26,'dark'),(3310,6380,17,'steel'),(3315,6650,21,'dark'),(3317,6684,105,'steel'),(3280,6789,26,'slate')]:
        b.ring(3060,r,z,z+h,k,280)
    b.lathe([(2300,6788),(3276,6788),(3276,6802),(3240,6830),(2300,6830)],'hull',224)
    b.finish('磁极轨道 · 同步环',col)
    plates,g,p,l=Batch(),Batch(),Batch(),Batch()
    for j in range(8):
        a=a14/8*(j-3.5)
        dot=.02755
        radial_bevel(plates,[(3254,5720),(3309,5720),(3323,5741),(3323,5984),(3254,5984)],dot,rng.choice(['hull','pale','pale','pale','pale']),4,a)
        radial_bevel(plates,[(3240,6396),(3312,6396),(3329,6412),(3329,6650),(3254,6650)],dot,rng.choice(['white','pale','pale','white','white']),4,a)
        radial_bevel(plates,[(3260,6668),(3330,6668),(3330,6755),(3307,6779),(3260,6779)],dot,'hull' if j%4==0 else 'pale',3,a)
        for s in [-1,1]:
            for z in [5750,5950,6432,6626]:
                around(p,3326 if z<6000 else 3331,a+.021*s,z,15,9,9,'steel')
        around(g,3266,a,6225,85,113,220,'void',6)
        around(p,3310,a-.024,6225,16,12,226,'chrome')
        for k in range(5):
            aa=a+(k-2)*.0095
            around(p,3318,aa,6234,15,6,225,'steel')
            if j%4!=0:
                for h in [-1,1]:
                    p.beam(polar(3318,aa-.0047*h,6136),polar(3318,aa+.0047*h,6326),4,7,'hull')
            if rng.random()<.46:
                around(l,3310,aa,6280,3,15,9,'window' if j%3 else 'dim')
            if k==1:
                around(l,3322,aa,6140,4,11,6,rng.choice(['amber','ice','lamp']))
        if j in (2,3,4,5):
            around(g,3332,a,5858,23,165,97,'steel',9)
            around(g,3347,a,5858,18,152,81,'hull',7)
            for i in range(9):
                around(p,3358,a+(i-4)*.0047,5858,5,9,68,'dark')
        else:
            around(g,3342,a,5929,62,27,80,'hull',8)
        if j in (1,2):
            around(g,3331,a,6532,20,184,39,'steel',3)
            around(g,3346,a,6532,17,166,32,'glass')
            for k in range(14):
                if rng.random()<.55:around(l,3358,a+(k-6.5)*.0036,6532,7,8,6,rng.choice(['dim','dim','window']))
        around(g,3297,a,6724,88,151,29,'dark',4)
        if j%4==0:
            around(g,3340,a,6732,32,64,44,'dark',7)
            around(l,3360,a,6731,18,33,13,'ice')
        for i in range(3):
            around(g,3130-i*101,a,6841,84,161,25,rng.choice(['slate','machine','steel','hull']),cut=9)
    for z in [6126,6236,6334]:
        g.ring(3250,3320,z-6,z+5,'steel' if z==6236 else 'silver',20,-pi/14,pi/14)
    emitset(col,[(plates,'分瓣轴承罩 · 多层嵌板'),(g,'散热器 · 连廊'),(p,'磁轨栅条 · 螺栓'),(l,'换班值守灯')],n14)
    b,g,l=Batch(),Batch(),Batch()
    # wide radial locking webs centered over legs
    yz(b,[(-152,6082),(-110,6011),(110,6011),(152,6082),(152,6760),(93,6822),(-93,6822),(-152,6760)],3270,3440,'hull')
    yz(b,[(-93,6099),(-68,6078),(68,6078),(93,6099),(93,6786),(-93,6786)],3420,3452,'pale')
    b.box((3454,0,6438),(7,92,495),'steel',cut=3)
    for i in range(12):
        b.box((3459,0,6223+39*i),(7,78,31),'hull')
    for h in [-1,1]:
        b.box((3456,h*107,6284),(28,32,390),'steel')
        b.box((3448,h*106,6496),(26,29,32),'ochre')
        for z in [6204,6460,6632]:
            b.pipe((3441,110*h,z),(3475,110*h,z),18,'silver',8)
        for j in range(3):
            a=h*(.095+j*.012)
            around(g,3357,a,6217,76,27,141,'steel',5)
            around(l,3395,a,6242,11,13,35,'cyan')
        b.box((3328,188*h,6171),(123,86,122),'slate',cut=10)
    for i in range(3):
        b.box((3457,0,6134+(i-1)*16),(29,87,7),'dark')
        l.box((3473,0,6134+(i-1)*16),(7,65,4),'amber')
    emitset(col,[(b,'回转锁 · 荷载隔断'),(g,'轴温仪'),(l,'安全标示灯')],A)


def crown(parent):
    col=coll('04  /  喷口 · 矢量叶瓣与液压立柱',parent)
    rng=random.Random(433)
    base=Batch()
    base.lathe([(2350,6732),(2760,6732),(2760,7210),(2605,8070),(2492,8410),(2326,8410)],'react',224)
    base.ring(2460,2860,6843,6901,'steel',224)
    base.ring(2460,2800,7040,7061,'steel',224)
    base.ring(2420,2778,7110,7122,'silver',224)
    base.finish('多联喷管 · 耐烧蚀衬筒',col)
    skin,rib,cheek,ram,pin,cat,pipes,lg=[Batch() for i in range(8)]
    # half overlap leaves, tapered inner wall and pressure-stiffening fins
    radial_bevel(skin,[(2362,7128),(2777,7128),(2766,7360),(2665,7857),(2542,8380),(2501,8480),(2351,8480)],a14*.495,'steel',16)
    radial_bevel(skin,[(2324,7060),(2395,7060),(2388,8384),(2342,8450),(2332,8450)],a14*.493,'tile',12)
    for i in range(9):
        a=(i-4)*a14/9
        radial_bevel(skin,[(2678,7220),(2785,7220),(2729,7625),(2621,8100),(2598,8130),(2556,8130)],.0241,('slate','hull','pale','hull','slate','hull','pale','hull','slate')[i],3,a)
        radial_bevel(skin,[(2627,7958),(2668,7970),(2584,8330),(2525,8471),(2440,8471)],.0242,'steel' if i%3 else 'slate',3,a)
        around(skin,2763,a,7095,54,117,176,'void',3)
        for j in range(8):
            around(rib,2798,a,7025+j*19,32,113,8,'machine')
        around(rib,2808,a+.0228,7100,76,12,249,'hull',6)
        for z in [7010,7175]:
            around(pin,2848,a+.0228,z,9,9,9,'silver')
        if abs(i)>1:
            # six sharp trapezoidal fins per scallop
            a+=.023 if i>0 else -.023
            stencil=[(cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y,z) for y in [9,-9] for x,z in [(2580,8005),(2744,8005),(2735,8033),(2528,8476),(2495,8461)]]
            rib.mesh(stencil,cap_faces(5),'pale')
            rib.beam(polar(2733,a,8030),polar(2526,a,8477),24,11,'steel')
            around(pin,2724,a,8033,24,32,22,'dark')
        if rng.random()<.66:
            for j in range(5):
                if rng.random()<.63:around(lg,2809,(i-4)*a14/9+(j-2)*.0064,7104,28,11,6,'dim')
    # distinct castle-topped lip segments
    yz(skin,[(-309,8354),(-308,8474),(-224,8614),(224,8614),(309,8474),(309,8354)],2318,2491,'hull')
    yz(skin,[(-160,8566),(-147,8597),(147,8597),(160,8566)],2310,2505,'silver')
    yz(skin,[(-197,8513),(-147,8584),(147,8584),(198,8513)],2491,2501,'dark')
    for s in [-1,1]:
        rib.beam((2505,-151,8556 if s>0 else 8491),(2505,151,8491 if s>0 else 8556),16,11,'black')
        skin.box((2406,s*183,8608),(143,45,12),'pale',cut=4)
        pin.pipe((2380,s*186,8546),(2513,s*186,8546),13,'steel',8)
    # primary axial ram, double cheeks and armored pedestal
    yz(cheek,[(-324,6822),(-308,6970),(-200,7218),(200,7218),(308,6970),(324,6822)],2760,3138,'slate')
    yz(cheek,[(-155,6829),(-172,7230),(-77,7428),(77,7428),(172,7230),(155,6829)],2990,3155,'hull')
    cheek.box((3155,0,7028),(62,200,356),'steel',cut=26)
    cheek.box((3193,0,7028),(22,144,295),'machine',cut=6)
    for j in range(6):
        rib.box((3207,0,6901+j*51),(14,131,38),'slate' if j%3 else 'dark')
    for s in [-1,1]:
        yz(rib,[(s*y,z) for y,z in [(96,6841),(296,6841),(273,6962),(173,7173),(119,7173)]],3134,3170,'pale')
        for j,z in enumerate([6975,7124,7230]):
            p=268-j*65
            rib.box((3164,s*(p+82)/2,z),(51,p-77,19),'silver')
            pin.pipe((3141,s*(p-12),z),(3203,s*(p-12),z),15,'dark',10)
        xz(cheek,[(2760,6883),(3100,6901),(3100,7314),(2941,7544),(2821,7566),(2705,7430)],min(169*s,230*s),max(169*s,230*s),'steel')
        xz(cheek,[(2790,7058),(3062,7041),(3054,7309),(2927,7508),(2836,7508),(2769,7434)],min(229*s,250*s),max(229*s,250*s),'hull')
        for j in range(3):
            x=2785+j*49
            pipes.tube([(x,263*s,6834),(x,267*s,7062+j*76),(x-44,s*(272+j*15),7124+j*76),(x-100,s*294,7152+j*78)],9,'brass' if j==1 else 'dark')
        pin.pipe((2910,161*s,7369),(2910,285*s,7369),99,'dark',16)
        pin.pipe((2910,262*s,7369),(2910,295*s,7369),66,'silver',12)
        pin.pipe((2910,291*s,7369),(2910,307*s,7369),33,'black',8)
        for k in range(8):
            a=tau*k/8
            pin.pipe((2910+80*cos(a),282*s,7369+80*sin(a)),(2910+80*cos(a),299*s,7369+80*sin(a)),8,'pale',6)
        cheek.box((3175,s*127,7158),(63,25,29),'dark',cut=3)
        lg.box((3209,s*127,7160),(13,15,14),'beacon')
    def lift(x1,z1,x2,z2,y,r,color,n=14):
        ram.pipe((x1,y,z1),(x2,y,z2),r,color,n)
    ram.beam((2950,0,7364),(2705,0,8006),187,117,'steel')
    lift(2926,7411,2657,8077,0,82,'dark')
    lift(2914,7452,2744,7873,0,98,'silver')
    lift(2810,7704,2690,8015,0,76,'chrome')
    for s in [-1,1]:
        lift(2928,7396,2708,8039,113*s,23,'silver')
        lift(2804,7770,2704,8049,113*s,32,'machine')
        pipes.tube([(2931,s*179,7429),(2880,s*173,7600),(2690,s*173,8040),(2608,s*146,8090)],13,'dark')
        for j in range(4):
            ram.box((2867-40*j,s*141,7603+87*j),(42,46,28),'hull',ry=-.322)
    xz(ram,[(2570,7933),(2743,7947),(2766,8033),(2711,8090),(2558,8090)],-129,129,'hull')
    for r,z,k in [(60,8000,'dark'),(41,8000,'chrome'),(21,8000,'black')]:
        pin.pipe((2698,-210+r*.6,z),(2698,210-r*.6,z),r,k,16)
    # Ladder access to raised flap
    for sy in [-1,1]:
        y=sy*203
        rib.beam((2687,y,8036),(2522,y,8453),12,15,'steel')
        for j in range(8):
            cat.box((2686-j*19,y,8054+j*47),(26,78,7),'silver',ry=-.36)
            if j in (0,4,7):rib.box((2686-j*19,y,8054+j*47),(22,87,9),'dark',ry=-.36)
    # inner yokes, piping and technical layers at foot
    for j in range(10):
        a=(j-4.5)*a14/10
        around(cat,2997,a,6875,182,113,77,rng.choice(['hull','machine','dark','slate']),13)
        for k in range(3):
            around(cat,3024,a+(k-1)*.010,6925,113,26,rng.randrange(12,32),'steel' if k else 'dark',4)
        if j%3:around(lg,3030,a+.007,6940,43,11,17,'lamp')
    emitset(col,[(skin,'矢量整流瓣 · 碳陶背板'),(rib,'展弦肋 · 防热翼'),(cheek,'喷角控制座 · 螺栓裙'),(ram,'伸缩缸 · 反力担'),(pin,'主销 · 锁紧件'),(cat,'工作踏板 · 检修梯'),(pipes,'氦回路 · 缓冲管'),(lg,'瓣根工位灯')],n14)
    braces(col)


def braces(col):
    web,hub,act,hot,l=Batch(),Batch(),Batch(),Batch(),Batch()
    x=2822
    for s in [-1,1]:
        # gang-connecting lattice or 'butterfly' spreader bracket
        p0=(x,s*14,7468)
        p1=(x,s*508,7532)
        p2=(x,s*508,7731)
        p3=(x,s*177,7731)
        p4=(x,s*20,7903)
        p5=(x,s*294,7512)
        p6=(x,s*344,7731)
        p7=(x,s*23,7780)
        for u,v,width in [(p0,p1,47),(p1,p2,47),(p2,p3,46),(p3,p4,29),(p3,p7,34),(p5,p3,39),(p0,p3,41),(p1,p6,27)]:
            web.beam(u,v,85,width,'pale',up=(0,0,1))
            web.beam((x+43,*u[1:]),(x+43,*v[1:]),7,width*.4,'hull')
        web.beam((2713,s*480,7641),p1,76,69,'steel')
        web.beam((2713,s*480,7641),p2,76,69,'steel')
        web.beam((2891,s*522,7828),p2,66,62,'dark')
        # tie into actuator on opposite leaf
        act.pipe((2882,s*508,7818),(2699,s*607,7993),34,'silver',14)
        act.pipe((2820,s*540,7870),(2699,s*607,7993),50,'dark',14)
        act.pipe((2730,s*583,7963),(2699,s*607,7993),52,'steel',14)
        act.beam((2830,s*492,7658),(2891,s*523,7843),67,92,'slate')
        for j,(y,z,w) in enumerate([(173,7736,54),(503,7542,46),(486,7736,32),(40,7883,33),(243,7507,41)]):
            hub.pipe((2785,s*y,z),(2888,s*y,z),w,'hull',12)
            hub.pipe((2885,s*y,z),(2901,s*y,z),w*.71,'dark',12)
            hub.pipe((2899,s*y,z),(2914,s*y,z),w*.44,'silver',8)
        p0=Vector((2825,s*91,7461))
        p1=Vector((2964,s*404,6860))
        d=p1-p0
        for pos,nxt,rad,c in [(0,1,22,'chrome'),(.012,.095,34,'steel'),(.26,.78,28,'hull'),(.23,.27,36,'dark'),(.78,.83,36,'copper'),(.87,.94,32,'dark'),(.94,1,42,'slate')]:
            act.pipe(p0+pos*d,p0+nxt*d,rad,c,14)
        hot.tube([(2773,368*s,7028),(2778,379*s,7222),(2670,s*381,7582),(2568,s*385,7895)],17,'dark')
        for j in range(3):
            y=394+38*j
            hot.tube([(2764,y*s,6834),(2858,y*s,6920),(2799,y*s,7207),(2686,y*s,7542),(2624,y*s,7858)],10,'silver' if j==1 else 'machine',7)
            l.box((2858,y*s,6966),(27,16,9),'lamp' if j!=1 else 'amber')
        for j in range(6):
            hot.box((2724,s*(81+43*j),7389),(83,39,123),'slate' if j%2 else 'dark')
            if j>2:l.box((2765,s*(81+43*j),7329),(17,25,13),'dim')
        for j in range(4):
            x1=2752-j*6
            hot.box((x1-23,29*s,7412+j*26),(117,41,21),'silver' if j!=2 else 'copper')
    hub.pipe((2760,0,7490),(2901,0,7490),60,'steel',14)
    hub.pipe((2889,0,7490),(2912,0,7490),47,'dark',14)
    hub.pipe((2904,0,7490),(2928,0,7490),19,'chrome',8)
    hub.box((2812,0,7844),(61,47,140),'hull',cut=6)
    emitset(col,[(web,'翼间均衡架 · 镂空腹杆'),(hub,'等动联锁销'),(act,'翻瓣撑杆'),(hot,'冷却歧管'),(l,'检修指示')],[a+a14/2 for a in n14])
def hotlining():
    m,f=material('burn','H01  ·  耐热瓦 / 炽热斑块',(.43,.176,.058))
    m.cycles.emission_sampling='NONE'
    pos=f.node('NewGeometry',-1020,100,'表面坐标').outputs['Position']
    u=f.vec('MULTIPLY',pos,(.018,.018,.003),-750,200,'纵向熔蚀')
    s=f.noise(u,1,5,.63,-530,240,'热斑',.39)
    fine=f.noise(pos,.076,4,.58,-510,-110,'细颗粒')
    fire=f.ramp(s,[(.27,(.012,.002,.005)),(.43,(.18,.012,.008)),(.52,(.9,.075,.011)),(.68,(1,.31,.054)),(.76,(1,.649,.24))],-256,345,'温度带')
    q=f.rng(fine,.32,.71,.17,3.5,-204,-98,'灼点强度')
    bump=f.node('Bump',22,-192,'起皮',{'Strength':.4,'Distance':.68,'Height':fine})
    B=f.node('BsdfPrincipled',170,307,'烧蚀反应面',{'Base Color':(.125,.089,.072,1),'Roughness':.51,'Metallic':.45,'Normal':bump.outputs[0],'Emission Color':fire,'Emission Strength':q})
    f.output(B.outputs[0],500,260)
def internals(parent):
    hotlining()
    col=coll('05  /  聚变井 · 八辐分流与热端',parent)
    z=7320
    cyl,stack=Batch(),Batch()
    cyl.pipe((0,0,6763),(0,0,7090),2401,'void',160)
    for r,bot,top,mat in [(2294,7006,7143,'tungsten'),(2204,7101,7164,'tile'),(2172,7110,7180,'black'),(2075,7090,7222,'tile'),(1626,7053,7237,'react'),(1278,7054,7274,'react'),(992,7040,7289,'react'),(722,7030,7309,'react'),(488,7088,7361,'react')]:
        cyl.ring(r-109,r,bot,top,mat,192)
        cyl.ring(r-110,r-80,top,top+22,'heated',192)
        cyl.ring(r-171,r-120,bot-10,top-2,'burn',192)
        cyl.ring(r-67,r-55,top-18,top+25,'silver',192)
    # furnace core: raised control spindle
    stack.pipe((0,0,7056),(0,0,7338),547,'react',64,r2=508)
    stack.lathe([(55,7274),(493,7274),(478,7505),(354,7560),(276,7715),(195,7810),(69,7890)],'tile',96)
    stack.ring(443,473,7464,7528,'steel',96)
    for r,t,w in [(460,7528,19),(357,7560,31),(291,7682,18),(217,7770,24),(143,7838,41)]:
        stack.ring(r-w-21,r+14,t-7,t+11,'heated',96)
        stack.ring(r-w,r+7,t+12,t+29,'react',96)
    stack.pipe((0,0,7726),(0,0,7944),116,'arc_hot',64,r2=18)
    for j in range(32):
        a=tau*j/32
        stack.beam(polar(430,a,7529),polar(140,a,7835),26,36,'burn' if j%4 else 'silver')
        stack.beam(polar(480,a,7308),polar(480,a,7491),47,69,'tile')
        stack.pipe(polar(475,a,7359),polar(488,a,7476),12,'heated',8)
    emitset(col,[(cyl,'聚变内井 · 同心热端'),(stack,'气动塞 · 轴心锥')])
    # Plasma manifolds between radial dividers
    rng=random.Random(603)
    tire,rads,hots,plugs,grid,glow=[Batch() for _ in range(6)]
    xs=[(540,7255),(1900,7140),(2114,7140),(2114,7366),(1910,7467),(615,7573),(540,7557)]
    xz(rads,xs,-119,119,'black')
    for s in [-1,1]:
        rads.beam((488,99*s,7566),(2108,99*s,7430),61,59,'steel')
        rads.beam((456,155*s,7397),(2129,155*s,7290),41,67,'tile')
        hots.beam((520,134*s,7551),(2113,134*s,7412),17,19,'heated')
        rads.box((2123,s*94,7543),(207,112,336),'steel',cut=36)
        rads.box((2140,s*107,7726),(166,102,108),'tile',cut=21)
    for j in range(15):
        radius=544+104*j
        rads.box((radius,0,7597-.083*(radius-499)),(98,139,35),'react' if j%4 else 'tile',ry=.082,cut=9)
        plugs.box((radius,0,7617-.083*(radius-499)),(64,85,9),'steel')
    for j in range(7):
        rads.box((2086,0,7454+j*42),(23,234,17),'slate')
        hots.box((2072,0,7455+j*42),(14,212,7),'heated')
    for k in range(11):
        a=pi/8+(k-5)*.057
        tire.lathe([(2102,7130),(2260,7125),(2260,7566),(2201,7550),(2104,7318)],'react',4,a-.028,a+.028)
        around(tire,2184,a,7517,152,107,75,'tile',cut=7)
        around(glow,2174,a,7559,104,76,14,'tungsten')
        around(tire,2140,a,7590,39,125,56,'steel')
        for j in range(6):
            r=591+j*241
            k2=pi/8+(k-5)*.048
            around(plugs,r,k2,7257,137,r*.037,110,rng.choice(['react','dark','burn','tile']),cut=5)
            plugs.pipe(polar(r,k2,7302),polar(r,k2,7338),r*.0177,'steel',8)
            glow.pipe(polar(r,k2,7338),polar(r,k2,7347),r*.0139,rng.choice(['heated','burn','arc','tungsten']),8)
    for j in range(17):
        a=pi/8+(j-8)*.0389
        grid.pipe(polar(597,a,7274),polar(2014,a,7185),17,'burn' if j%3 else 'react',9)
        if j%2:grid.beam(polar(793,a,7281),polar(2017,a,7223),27,19,'heated')
    for i in range(12):
        r=842+i*103
        w=pi/8-asin(145/r)
        for j in range(15):
            a=pi/8+(j-7)*w*2/15
            radial_bevel(grid,[(r-29,7141),(r+28,7141),(r+28,7290),(r-29,7290)],w/15-.002,rng.choice(['tile','react','react','burn','tungsten']),2,a)
            if j%3==1:
                around(glow,r,a,7302,27,18,37,'heated')
    emitset(col,[(tire,'内缘联锁'),(rads,'分流脊 · 隔阵板'),(hots,'灼热管道'),(plugs,'点火矩阵'),(grid,'内侧热交换格'),(glow,'等离子井面')],[pi/2+i*pi/4 for i in range(8)])
    w,r,g=Batch(),Batch(),Batch()
    # heat-stressed inner ceramic wall sections
    for j in range(9):
        a=(j-4)*a14/9
        w.lathe([(2284,7120),(2346,7120),(2342,8464),(2315,8464),(2298,8412)],'burn' if j%3 else 'tile',4,a-.0244,a+.0244)
        r.beam(polar(2284,a-.024,7143),polar(2304,a-.024,8450),15,17,'steel')
        for k in range(12):
            z=7300+k*94
            around(g,2285+k*1.29,a+.02,z,12,7,83,'heated' if rng.random()>.45 else 'tungsten')
        if j%2==0:
            for k in range(16):
                z=rng.randrange(7444,8393)
                around(g,2284+(z-7160)*.015,a+rng.uniform(-.019,.019),z,16,6,rng.randrange(6,28),'heated')
    emitset(col,[(w,'红热内衬 · 熔蚀瓦片'),(r,'膨胀槽'),(g,'高热光斑')],n14)
def build(parent):
    hub(parent)
    crown(parent)
    internals(parent)

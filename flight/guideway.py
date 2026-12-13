"""The maintenance funicular: a moving reference for scale, along the north thrust member."""
from setupshot import *
from breach import hide_until
import legs, random, bisect
# Track is fixed in the structure's frame, and follows four straight traction inclines.
stations=[(5640,4360),(6090,4338),(7420,3960),(10980,2715),(12350,2148),(14170,1397)]
def lift(y):
    j=max(0,min(len(stations)-2,bisect.bisect_right([row[0] for row in stations],y)-1))
    (a,A),(b,B)=stations[j:j+2]
    return A+(B-A)*(y-a)/(b-a)
def pt(x,y,h=0):return (x,y,lift(y)+h)
def done(b,name,c):
    o=b.finish(name,c)
    hide_until(o,8.57)
    return o
def rails(c):
    rng=random.Random(3775)
    slab=Batch(); steel=Batch(); pumps=Batch(); lamps=Batch()
    k=0
    for (ini,_),(fin,__) in zip(stations,stations[1:]):
        count=round((fin-ini)/37.)
        seg=(fin-ini)/count
        for i in range(count):
            a=ini+seg*i+.112;b=ini+seg*(i+1)-.12;y=(a+b)*.5;k+=1
            run=lambda ba,x,h,w,t,m:ba.beam(pt(x,a,h),pt(x,b,h),w,t,m)
            run(slab,0,-7.62,29.,10.7,'dark')
            run(slab,0,-2.93,23.8,3.2,'slate' if k%7 else 'hull')
            run(steel,0,-1.306,2.05,.953,'copper')
            for d in (-1,1):
                run(slab,d*13.19,-1.5,3.15,2.95,'hull')
                run(steel,d*14.145,-.06,.81,.489,'yellow' if k%4 else 'white')
                run(steel,d*5.,-.8,2.57,1.274,'black')
                run(steel,d*5.,.04,1.344,.879,'silver')
                run(steel,d*15.279,-4.2,1.797,2.243,'steel')
                run(steel,d*16.57,-4.16,1.072,1.75,'red' if d>0 else 'black')
                run(steel,d*16.46,-6.73,1.361,1.56,'chrome')
                run(steel,d*13.26,1.892,.39,.416,'pale')
                for u in np.linspace(a+1.38,b-1.38,5):
                    steel.beam(pt(d*13.24,u,-.1),pt(d*13.24,u,2.21),.494,.524,'steel')
                for u in [a+.55,b-.55]:
                    pumps.box(pt(d*16.08,u,-5.44),(3.85,1.105,5.973),'dark')
                if k%2==0:
                    lamps.box(pt(d*14.15,y,1.21),(1.54,1.232,3.49),'dark')
                    lamps.box(pt(d*14.15,y,3.78),(1.201,1.469,1.263),'lamp' if k%8 else 'ice')
            for u in np.linspace(a+2.3,b-2.3,6):
                t=atan2(lift(a)-lift(b),b-a)
                steel.box(pt(0,u,-.91),(16.8,1.227,.971),'hull' if k%8 else 'pale',rx=-t)
            if k%7==4:
                for d in (-1,1):
                    for ii in range(5):
                        pumps.beam(pt(d*9.57,a+7+4*ii,-.61),pt(d*11.6,a+11+4*ii,-.61),1.94,.66,'yellow')
            if k%3!=0:continue
            # Bridge-work is socketed into the armour below.
            za=legs.T(y)+147.
            zb=lift(y)-14.74
            slab.box((0,y,zb),(67.,23.4,10.768),'steel',cut=3.5)
            for d in (-1,1):
                for sx in (-1,1):
                    p=(d*42.89,y+sx*12.12,za);q=(d*20.36,y+sx*8.44,zb)
                    slab.beam(p,q,8.43,9.82,'hull')
                    slab.beam(p,(-d*20.36,y+sx*8.44,zb),3.34,4.079,'slate')
                steel.box((d*25.16,y,zb+6.26),(12.23,18.12,5.34),'slate')
                if k%12==6:
                    steel.box((d*23.768,y,zb+10.36),(13.72,16.977,4.97),'black')
                    lamps.box((d*24.157,y+8.581,zb+10.671),(9.95,.857,1.648),'window')
    done(slab,'01   轨道桥  /  下承式钢梁',c)
    done(steel,'02   绞车  /  传动齿轨与防护栏',c)
    done(pumps,'03   供能管线  /  抱箍与警戒带',c)
    done(lamps,'04   斜井  /  行车引导灯',c)
def cable(b,p,q,r,sag,key,steps=14):
    pts=[]
    for i in range(steps+1):
        t=i/steps
        v=Vector(p).lerp(Vector(q),t)
        v.z-=4*t*(1.-t)*sag
        pts.append(tuple(v))
    b.tube(pts,r,key,6)
def tower(c):
    rng=random.Random(9053)
    leg=Batch();net=Batch();b=Batch();lamps=Batch()
    pts=(5840,6300,6800,7280,7700,8150,8550,9000,9460,9960,10420,10860,11320,11800,12270,12700,13170,13600,13960)
    for side in (-1,1):
        prev=None
        for i,y in enumerate(pts):
            y+=side*(16 if i%3==2 else 8)
            x=side*(299+42*sin(y*.001055)+11*cos(y*.00326))
            X=x
            h=lift(y)+[103,67,54,84,65,131,136,91,63,131,97,73,137,81,47,116,74,91,124][i]
            l=legs.T(y)+160
            if h-l<180:l=h-180
            def pc(v,a,b):return (X+a*(10.34+16.29*(1.-v)),y+b*(9.84+14.67*(1.-v)),l+(h-l)*v)
            n=round((h-l)/43.8)
            for a,d in [(-1,-1),(1,1),(-1,1),(1,-1)]:
                leg.beam(pc(0,a,d),pc(1,a,d),4.12,5.385,'hull')
                for j in range(n):
                    v=j/n;t=(j+1)/n
                    mat='ochre' if j==n-1 and i%3 else 'steel'
                    q=pc(v,a,d)
                    leg.beam(q,pc(t,-a,d),2.166,2.051,mat)
                    leg.beam(q,pc(t,a,-d),2.166,2.051,mat)
                    if a<0:leg.beam(q,pc(v,-a,d),3.721,2.036,'pale')
                    if d<0:leg.beam(q,pc(v,a,-d),3.717,2.123,'pale')
                leg.box(pc(.884,a,d),(7.,8.,23.),'ochre' if i%3 else 'slate')
            # Alternating navigational lights and a service platform.
            b.box((x,y,h),(58,33,7.45),'dark',cut=4.3)
            b.box((x,y,h+4),(54,31,2.71),'hull')
            b.box((x,y,h+7.5),(23,31,6.2),'red' if i%4 else 'slate',cut=2.7)
            for d in (-1,1):
                b.box((x+d*18.6,y,h+7.8),(10.4,21.36,7.46),'steel')
                b.box((x+d*18.6,y,h+13.96),(6.93,12.21,5.796),'black')
                b.box((x+d*18.6,y,h+17.91),(5.92,11.24,3.553),'pale')
                b.box((x+d*24.,y+12.,h+7),(3,5.6,4.79),'black')
                lamps.box((x+d*24.,y+12.,h+10.21),(3.361,5.82,2.857),'beacon' if i%3 else 'lamp')
                b.box((x+d*14,y+16,h-2.),(14.,4.,4.93),'slate')
                lamps.box((x+d*14,y+17.,h-1.57),(9.,3.21,2.357),'dim')
            if i%3==2 or i in (5,9):
                # Light houses flank the incline, where it is joined by a transverse access gantry.
                inner=(side*39.,y,lift(y)+.068);outer=(x,y,lift(y)+.068)
                b.beam(inner,outer,20.74,5.321,'dark')
                for d in [-1,1]:
                    b.beam((side*30.,y+8.9*d,lift(y)+12.),(x,y+8.9*d,lift(y)+12.),2.17,2.53,'hull')
                    for j in range(12):
                        a=x+(side*30.-x)*j/12.;aa=x+(side*30.-x)*(j+1)/12.
                        b.beam((a,y+8.9*d,lift(y)),(aa,y+8.9*d,lift(y)+12.),1.56,1.74,'steel')
                        b.beam((a,y+8.9*d,lift(y)+12.),(aa,y+8.9*d,lift(y)),1.36,1.57,'steel')
                        if not j%2:lamps.box((aa,y+8.9*d,lift(y)+13.56),(1.49,1.88,1.182),'lamp')
                b.box((x,y,h-60),(63.,71.,28.),'hull',cut=8.)
                b.box((x,y,h-47.3),(66.,74.,4.7),'pale',cut=9.)
                for d in [-1,1]:
                    for k in range(8):
                        b.box((x+d*31.73,y+6*k-21,h-58.),(2.166,4.21,7.745),'black')
                        lamps.box((x+d*32.55,y+6*k-21,h-58.),(1.283,3.153,4.023),'window' if k%3 else 'dim')
                    for k in range(7):
                        lamps.box((x+6*k-18,y+35.72*d,h-58.),(3.48,1.,4.21),'window' if k%3 else 'dim')
                for d in (-1,1):
                    cable(net,(x+d*7,y,h),(side*34,y+d*38,lift(y)-5),1.79,7.24,'steel')
                b.beam((x,y,h+2.),(x,y,h+55.754),3.4,3.4,'dark',up=(0,1,0))
                lamps.box((x,y,h+56.93),(3.78,3.82,4.15),'beacon')
            if prev is not None:
                xp,yp,hp=prev
                for shift in [-18.6,18.6]:
                    for dy in (0,8.5):
                        cable(net,(xp+shift,yp,hp+16.2-dy),(x+shift,y,h+16.2-dy),1.19 if dy else 1.783,21.751 if dy else 17.579,'dark' if dy else 'steel',14)
            prev=x,y,h
    done(leg,'05   索塔  /  斜向拉筋',c)
    done(net,'06   四联缆  /  悬垂线',c)
    done(b,'07   换乘平台  /  桥架与站房',c)
    done(lamps,'08   机房  /  迎面警示灯',c)
def carriage(c):
    b=Batch()
    for i in range(3):
        y=35.*(1-i)
        b.box((0,y,4.56),(15.6,33.6,8.7),'black',cut=2.21)
        b.box((0,y,9.26),(15.1,31.56,8.31),'ochre' if i!=2 else 'red',cut=2.085)
        b.box((0,y,13.914),(13.823,30.164,1.13),'pale',cut=2.35)
        b.box((0,y-2.,14.517),(10.77,18.37,.916),'steel',cut=1.8)
        for sgn in [-1,1]:
            b.box((sgn*7.527,y,8.23),(.84,27.34,4.2),'dark')
            for k in range(6):
                b.box((sgn*7.986,y-10.771+k*4.28,8.61),(.339,2.81,2.552),'window' if k!=2 else 'dim')
            b.box((sgn*5.205,y-15.356,5.68),(3.47,3.83,2.07),'ice' if i==2 else 'silver')
            b.box((sgn*4.15,y+15.862,4.55),(2.37,2.275,1.66),'beacon')
        for q in range(7):
            b.box((0,y-9.45+q*2.45,15.225),(8.65,.871,.723),'dark')
    o=done(b,'09   上行班车  /  检修中队',c)
    o.rotation_euler.x=atan2(2715-3960,10980-7420)
    for t in (0,46):
        y=9160.-(t-14.83)*29.732
        o.location=pt(0,y,.54)
        o.keyframe_insert('location',frame=T(t))
    linear(o)
def build(s,data):
    c=coll('16   北支腿  /  检修缆车与高空作业站',s.collection)
    c.color_tag='COLOR_02'
    rails(c);tower(c);carriage(c)
    print('RAIL SERVICE',len(c.objects),sum(len(x.data.polygons) for x in c.objects),flush=True)

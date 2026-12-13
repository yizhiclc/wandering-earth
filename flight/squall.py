"""Crosswind over VII. Moving 3D ice crystals, windblown powder with embedded lights, deep snow curtains."""
from setupshot import *
from strata import fade,value
from effects import volmesh
import random
def hide(o,sec):
    for k,b in [(T(sec)-1,False),(T(sec),True)]:
        o.hide_render=b
        o.keyframe_insert('hide_render',frame=k)
    return o
def snowfield(s,c,body):
    rng=random.Random(7762)
    m,g=material('flying','J9  /  风劈雪 · 横吹的冰晶',(.742,.835,.969))
    m.cycles.emission_sampling='NONE'
    color=g.node('Attribute',-1420,197,'粒径与背光',attribute_name='catch').outputs['Fac']
    depth=g.node('CameraData',-1590,-251,'物距').outputs['View Distance']
    gain=g.rng(depth,1.98,7.9,.02,1,-1121,-198,'弥散圈')
    peak=g.math('MULTIPLY',color,gain,-846,161,'饱和峰值')
    y=g.rng(depth,49,180,1.,.09,-1113,-422,'远方的飞雪')
    p=g.math('MULTIPLY',peak,y,-612,89,'微晶')
    vis=value(g,-865,-452,'风口雪量',[(0,.65),(.65,.82),(1.34,1.36),(2.7,.71),(3.1,.82),(3.97,1.31),(4.9,.99),(5.6,.54),(6.5,.3),(7.95,.0)])
    p=g.math('MULTIPLY',p,vis,-315,117,'雪阵')
    glow=g.node('Emission',-84,110,'冰晶反射',{'Strength':p,'Color':(.691,.809,1.)})
    tr=g.node('BsdfTransparent',-57,458,'通透',{'Color':(.987,.986,.987)})
    g.output(g.node('AddShader',188,340,'散射光',{0:tr.outputs[0],1:glow.outputs[0]}).outputs[0],445,312)
    br=radians(64.2857142857143)
    rot=Matrix.Rotation(-br,3,'Z')
    base=Vector((10653.,-60.,700.))
    # A handful of different wind strata. Each particle travels continuously through the shot,
    # and is extended along a short fraction of its velocity vector to resolve even subpixel snow.
    for li in range(6):
        b=Batch(); values=[]
        w0=Vector([(1.,-28.,-5.13),(-7.,-38.,-7.87),(-4.8,-41.7,-9.43),(2.,-36.,-2.96),(6.,-32.7,-7.4),(-9.5,-30.4,-3.35)][li])
        count=3600 if li<4 else 1870
        for i in range(count):
            t=rng.uniform(-.04,5.94)
            j=max(1,round(t*24)+2); row=DATA[j]
            pos=rot@Vector(row['pos'])-base
            vcam=rot@(Vector(DATA[j+1]['pos'])-Vector(DATA[j-1]['pos']))*12.
            f,r,u=[rot@Vector(v) for v in row['axes']]
            d=rng.uniform(6.4,59.5) if li>=4 else rng.uniform(5.2,36.)
            hx=18./row['f']*d;hy=hx*.5625
            p=pos+f*d+r*rng.uniform(-hx*1.38,hx*1.38)+u*rng.uniform(-hy*1.42,hy*1.42)-w0*t
            if p.z+w0.z*t<.6:continue
            spread= rng.uniform(.68,1.15)
            length=min(1.184,(w0-vcam).length*rng.uniform(.004,.0109))
            direc=(w0-vcam+Vector((rng.uniform(-5,6),0,rng.uniform(-7,6)))).normalized()
            stripe=direc.cross(f).normalized()
            # Range of diameters from fine dust trails to rare near clumps.
            dia=(.0055+.021*rng.random()**2)*spread
            if li>=4:dia*=1.64
            if t>4.:dia*=1+.37*(t-4.)
            catch=(.284+1.436*rng.random()**2)*(.86 if li<4 else .56)
            nd=len(b.v)
            a=direc*(length*.5);z=stripe*dia
            b.v.extend(tuple(q) for q in (p-a,p-a*.325+z,p+a*.41+z*.86,p+a,p+a*.41-z*.8,p-a*.325-z))
            b.f.extend([(nd,nd+1,nd+5),(nd+1,nd+2,nd+4,nd+5),(nd+2,nd+3,nd+4)])
            b.m.extend(['flying']*3);values.extend([0,catch,catch*.73,0,catch*.73,catch])
        o=b.finish('01  冰屑  /  横风 %02d'%(li+1),c)
        attr=o.data.attributes.new('catch','FLOAT','POINT')
        attr.data.foreach_set('value',np.array(values,dtype=np.float32));o.data.update()
        o.parent=body.parent
        volmesh(o)
        o.display_type='BOUNDS'
        for t in (-.2,8.1):
            o.location=base+w0*t
            o.keyframe_insert('location',frame=T(t))
        linear(o);hide(o,8.05)

def veil(c,body,name,key,size,center,emcol,cross,dens,tones,mode,end,step=1.65):
    m,g=material(key,'风雪  /  '+name,emcol)
    m.cycles.emission_sampling='NONE';m.cycles.volume_step_rate=step
    u=g.node('TexCoord',-2672,531,'风场局部坐标').outputs
    pos=u['Object']
    offset=value(g,-2793,-362,'横向风速',[(t,t*cross) for t in range(-1,int(end)+2)])
    direction=g.vec('SCALE',(.16,1.,.154),offset,-2488,-319,'含冰量平流')
    p=g.vec('ADD',pos,direction,-2218,-94,'积雪飘移')
    v=g.vec('MULTIPLY',p,tones,-2004,-36,'风道')
    w=g.noise(v,1.,3.8,.612,-1750,-32,'紊流',.297)
    fine=g.noise(v,4.05,2.7,.635,-1720,-458,'旋涡边界',.168)
    mixed=g.math('MULTIPLY_ADD',fine,.346,-1407,-84,'迎风坡',False,w)
    turb=g.rng(mixed,.498,.848,.018,1.48,-1140,-65,'雪线')
    local=g.vec('SUBTRACT',u['Generated'],(.5,.5,.5),-2247,655,'暴风中心')
    dist=g.node('VectorMath',-2000,792,'空间域',{0:local},operation='LENGTH').outputs[1]
    edge=g.rng(dist,.225,.5,1.,0.,-1701,868,'四周收束')
    xx=g.node('SeparateXYZ',-2042,1243,'高度',{0:pos}).outputs
    f=g.math('MULTIPLY',turb,edge,-859,686,'风吹雪')
    code=value(g,-1036,257,'雪暴强度',dens)
    density=g.math('MULTIPLY',f,code,-527,556,'卷起的雪尘')
    color=emcol
    if mode=='low':
        # Scattering by the convoy's two headlight banks. Positions are local to the truck.
        far=g.rng(xx[0],23.2,91.,1.,0.,-1794,1689,'前灯作用距离')
        cut=g.rng(xx[0],22.9,24.3,0.,1.,-1773,1952,'灯箱外沿')
        edgeg=g.math('MULTIPLY',far,cut,-1496,1781,'束长')
        y=g.math('ABSOLUTE',xx[1],None,-1754,1258,'左右灯组')
        y=g.math('SUBTRACT',y,4.52,-1490,1253,'光轴偏角')
        x=g.math('MULTIPLY_ADD',xx[0],.05,-1496,1040,'照向路面',False,xx[2])
        z=g.math('SUBTRACT',x,7.112,-1227,1031,'照射中心')
        surf=g.node('CombineXYZ',-990,1471,'车灯横向剖面',{0:y,1:z}).outputs[0]
        d=g.node('VectorMath',-739,1386,'主轴距离',{0:surf},operation='LENGTH').outputs[1]
        width=g.rng(xx[0],23.,91.,1.66,9.45,-742,1758,'光锥包络')
        half=g.math('DIVIDE',d,width,-518,1488,'照射范围')
        ray=g.rng(half,.15,1.39,1.,0.,-310,1406,'光场')
        beam=g.math('MULTIPLY',ray,edgeg,-116,1393,'前灯光柱')
        plus=g.vec('SCALE',(2.556,3.486,4.335),beam,96,1341,'冷白远光')
        color=g.vec('ADD',emcol,plus,344,1154,'照亮冰雾')
    ab=g.node('VolumeAbsorption',483,697,'近景遮蔽',{'Color':(.012,.026,.052),'Density':density})
    em=g.node('Emission',494,387,'背光与天光散射',{'Color':color,'Strength':density})
    g.output(g.node('AddShader',799,605,'光学厚度',{0:ab.outputs[0],1:em.outputs[0]}).outputs[0],1049,626,'Volume')
    b=Batch();b.box(center,size,key)
    o=b.finish(name,c);o.parent=body;volmesh(o)
    hide(o,end)
    return o

def build(s,data):
    body=next(o for o in s.objects if o.name.startswith('07 / 21') and '车速 (m/s)' in o)
    c=coll('15   近地风雪   /   七号内桥与支腿',s.collection);c.color_tag='COLOR_05'
    snowfield(s,c,body)
    lamp=[(0,.0053),(.47,.0044),(1.362,.0136),(2.51,.0046),(3.15,.0062),(4.12,.0115),(5.05,.006),(5.89,.003),(7.2,.0)]
    veil(c,body,'02  低空扬雪  /  远光与车辙','localdrift',(264,171,43),(11,-4,7),(.178,.266,.37),35.,lamp,(.093,.022,.263),'low',7.35,.816)
    fan=[(0,.000521),(1.4,.00187),(2.4,.00072),(3.924,.00177),(5.02,.000826),(6.23,.000508),(8.36,.00029),(10,.00009),(15.7,0.)]
    veil(c,body.parent,'03  桥腹雪幕  /  湍流','roadveil',(3600,2610,550),(10794,-83,727),(.135,.212,.293),54.,fan,(.01025,.00322,.0408),'',15.92,2.3)
    mountain=[(0,.000093),(3.86,.000101),(6.36,.000157),(8.15,.000189),(10.39,.000163),(14.7,.000137),(17.,.000066),(20.92,.0)]
    veil(c,body.parent,'04  坝内横雪  /  山风','groundgust',(24570,24370,3840),(9470,1120,959),(.143,.215,.306),72.,mountain,(.00152,.00046,.00694),'',21.06,2.75)
    s.frame_set(1)
    print('SQUALL',len(c.objects),flush=True)

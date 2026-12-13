"""Altitude-dependent, parallax-correct blowing snow. All ice travels in the world coordinate system."""
from setupshot import *
from strata import value
from breach import hide_until
from squall import hide
from effects import volmesh

def unit(v):
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def shader():
    m,g=material('rime','V12  /  过冷水滴与剪切冰屑',(.75,.847,.986))
    m.cycles.emission_sampling='NONE'
    attr=g.node('Attribute',-2312,748,'含冰粒径',attribute_name='luster').outputs['Fac']
    path=g.node('CameraData',-2311,291,'离镜头的距离').outputs['View Distance']
    near=g.rng(path,10.,57.,0.,1.,-1853,541,'近处弥散')
    far=g.rng(path,154.,343.,1.,0.,-1851,150,'远场消光')
    screen=g.math('MULTIPLY',near,far,-1550,446,'有效范围')
    # The leading band is above the trestle; the active blizzard continues up to the hydraulic actuator.
    gain=value(g,-1548,-276,'支腿阵风',[(8.56,0.),(9.07,.121),(10.4,.517),(11.44,1.085),(12.1,1.176),(12.91,.863),(13.74,1.1),(14.4,.889),(15.28,.934),(16.37,1.252),(17.04,.937),(18.2,.966),(18.945,1.165),(19.547,1.256),(20.51,.947),(21.25,1.),(21.63,.742),(22.09,.274),(22.43,0.)])
    mov=g.math('MULTIPLY',screen,gain,-1123,470,'横风')
    amt=g.math('MULTIPLY',mov,attr,-814,590,'照度变化')
    # Soft luminous fronts preserve the scene behind them. Droplets closer than the lens's near zone dissolve.
    op=g.math('MULTIPLY',amt,.057,-566,930,'遮蔽',True)
    tau=g.math('SUBTRACT',1.,op,-334,885,'透过率')
    tr=g.node('BsdfTransparent',-19,801,'细尘透射',{0:tau})
    em=g.node('Emission',-49,518,'雪片散射',{'Color':(.698,.856,1.),'Strength':amt})
    g.output(g.node('AddShader',281,712,'晶屑',{0:tr.outputs[0],1:em.outputs[0]}).outputs[0],581,717)
    return m

def field(c,name,mat,points,triangles,attr,velocity):
    pts=np.ascontiguousarray(points.reshape(-1,3),np.float32)
    tri=np.ascontiguousarray(triangles.reshape(-1,3),np.int32)
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(pts));me.vertices.foreach_set('co',pts.ravel())
    me.loops.add(tri.size);me.loops.foreach_set('vertex_index',tri.ravel())
    me.polygons.add(len(tri));me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype=np.int32))
    me.update(calc_edges=True)
    layer=me.attributes.new(name='luster',type='FLOAT',domain='POINT')
    layer.data.foreach_set('value',np.asarray(attr,dtype=np.float32).ravel())
    me.materials.append(mat);me.update()
    o=bpy.data.objects.new(name,me);c.objects.link(o)
    volmesh(o);o.display_type='BOUNDS'
    o['风速向量 · m/s']=tuple(velocity)
    for t in (7.,24.):
        o.location=(t-15.)*np.asarray(velocity)
        o.keyframe_insert('location',frame=T(t))
    linear(o)
    hide_until(o,8.51);hide(o,22.5)
    return o

def grains(c,data):
    rng=np.random.default_rng(77854089)
    mat=shader()
    pos=np.array([q['pos'] for q in data])
    axes=np.array([q['axes'] for q in data])
    focal=np.array([q['f'] for q in data])
    vfilm=np.gradient(pos,axis=0)*24.
    # Per-class wind shear, approximate anisotropic scattering and apparent size of ice aggregates.
    # The camera's flight corridor determines where to allocate particles. No particle is camera-parented.
    groups=[(-185.,74.,-77.,24,.67,.8),(-321.,27.,-15.,22,.75,.75),(-237.,189.,-42.,18,1.,.94),
            (-71.,147.,-107.,19,.85,.87),(32.,219.,-128.,19,.696,.78),(-396.,137.,36.,14,1.12,.65),
            (-158.,-72.,-137.,9,1.46,.59),(-318.,-89.,-69.,7,1.211,.81),(65.,76.,-43.,8,1.92,.543)]
    total=0
    bands=[(np.array(row[:3]),196,544,*row[3:],False) for row in groups]
    # Slower apparent layer of highly entrained powder. At each altitude the flow along the
    # structure is intersected by easterly crosswinds, with a distinct vector for each cell.
    # Most of its visible mass sits in small turbulent clumps torn off the main curtain.
    for i in range(194,550,14):
        center=i+7
        f,r,u=axes[center]
        for nt,axial,side,loft,count,size,strength in [
            (1,.84,-117.,-75.,15,1.21,.724),(2,.79,-182.,-8.,14,.845,.87),
            (3,.94,-52.,-38.,11,1.073,.668),(4,.69,66.,-102.,7,1.73,.645),
            (5,.914,-66.,-19.,7,.756,.881),
            (6,.955,-93.,-38.,13,1.416,.792),(7,.87,-180.,-48.,14,.917,.81),
            (8,.898,-146.,-28.,11,1.577,.755)]:
            v=vfilm[center]*(axial+rng.uniform(-.063,.062))+r*side+u*loft+rng.normal(0.,18.,3)
            bands.append((v,i,i+14,count,size,strength,True))
    for j,(wind,begin,finish,count,size,strength,cell) in enumerate(bands):
        ind=np.repeat(np.arange(begin,finish),count)
        N=len(ind);dt=rng.uniform(-.5,.5,(N,1))/FPS
        t=((ind-2)/FPS)[:,None]+dt
        f,r,u=axes[ind,0,:],axes[ind,1,:],axes[ind,2,:]
        p=pos[ind]+vfilm[ind]*dt
        z=rng.uniform(35.,183. if cell else 232.,(N,1))
        a=rng.uniform(-1.14,1.14,(N,1))*18/focal[ind,None]
        b=rng.uniform(-1.168,1.168,(N,1))*10.125/focal[ind,None]
        relative=f+r*a+u*b
        centre=p+relative*z-(t-15.)*wind
        # The same airy particle is a brighter short stroke edge-on and a fainter long trace broadside.
        travel=wind-vfilm[ind]
        velocity=travel+rng.normal(0.,39.82 if cell else 78.3,(N,3))
        heading=unit(velocity)
        width=unit(np.cross(heading,relative))
        radius=np.clip(rng.lognormal(-2.32,.436,(N,1)),.034,.277)*size
        radius*=np.clip(z/95.,.725,1.204)*(1.52 if cell else 1.023)
        length=np.minimum(np.linalg.norm(velocity,axis=1,keepdims=True)*rng.uniform(.0024,.0089,(N,1)),1.898 if cell else 7.843)
        half=heading*length*.5
        w=width*radius
        catch=np.clip(rng.lognormal(-.771,.61,(N,1)),.073,2.082)*strength
        # Gently ramp bank density. This keeps very slow parts of the move from collecting brighter ice.
        catch*=np.clip(np.linalg.norm(travel,axis=1,keepdims=True)/(211. if cell else 1065.),.85,1.16)*(2.04 if cell else 1.067)
        # Film shutter blur is added by Cycles on top of the fine leading and trailing tapers.
        pts=np.stack((centre-half,centre-.37*half+w,centre+.3*half+w*.853,centre+half,centre+.3*half-.815*w,centre-.37*half-w,centre-.04*half),axis=1)
        attr=catch*np.array([0.,.297,.153,.0,.163,.298,1.489])
        tri=7*np.arange(N,dtype=np.int32)[:,None,None]+np.array([[6,k,(k+1)%6] for k in range(6)],dtype=np.int32)
        field(c,('05   破碎涡胞   /  %03d'%(j-8) if cell else '04   横穿镜头的冰粒   /  %02d'%(j+1)),mat,pts,tri,attr,wind)
        total+=N
    print('SHEAR FLAKES',total,flush=True)

def build(s,data):
    c=next(o for o in s.collection.children if o.name.startswith('15'))
    grains(c,data)
    crossing(c,data)
    s['近地风雪']='横向飞雪分为桥面与沿支承上升两组。镜头进入凝结环后，飞雪停止。'


def crossing(c,data):
    # Sparse turbulent sheets of drifting ice. The density is voxelised once, then
    # swept across the gantry decks at different heights and angles.
    m,f=material('whitewater','V13  /  横越索塔的雪帘',(.526,.709,.853))
    m.cycles.emission_sampling='NONE';m.cycles.volume_step_rate=.89
    grid=bpy.data.node_groups.new('塔间阵雪  /  贴着构件掠过的冰晶云','GeometryNodeTree')
    grid.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=Nodes(grid)
    loc=g.node('GeometryNodeInputPosition',-2988,652,'局地风场').outputs[0]
    co=g.vec('MULTIPLY',loc,(.00218,.01347,.02963),-2594,376,'风向拉伸')
    shape=g.noise(co,1.,4.35,.611,-2265,494,'飞雪',.469)
    speck=g.noise(co,3.68,3.12,.574,-2273,40,'霜羽',.386)
    n=g.math('MULTIPLY_ADD',speck,.429,-1766,432,'阵风扰动',False,shape)
    v=g.vec('MULTIPLY',loc,(1./625,1./284,1./116),-2458,1109,'流线')
    d=g.node('VectorMath',-2097,1270,'径向范围',{0:v},operation='LENGTH').outputs[1]
    edge=g.rng(d,.315,.98,1.,0.,-1593,1297,'云带消失')
    sweep=g.rng(n,.674,.974,0.,1.,-1435,482,'层流')
    a=g.math('MULTIPLY',sweep,edge,-1057,924,'边缘稀释')
    low=g.node('GeometryNodeIsViewport',-1118,125,'视口').outputs[0]
    sp=[g.node('GeometryNodeSwitch',-853+j*241,127,'尺度 '+'XYZ'[j],{0:low,1:n,2:k},input_type='INT').outputs[0] for j,(n,k) in enumerate(zip((128,97,64),(56,32,21)))]
    d=g.node('GeometryNodeVolumeCube',-421,914,'剪切云',{'Density':a,'Min':(-625,-284,-116),'Max':(625,284,116),'Resolution X':sp[0],'Resolution Y':sp[1],'Resolution Z':sp[2]})
    ma=g.node('GeometryNodeSetMaterial',-66,916,'冰粒',{0:d.outputs[0],'Material':m})
    g.node('NodeGroupOutput',259,911,'雪帘',{0:ma.outputs[0]})
    intensity=value(f,-1675,103,'随风消散',[(8.64,0.),(10.16,.00072),(11.2,.00243),(13.37,.00217),(14.6,.00168),(16.22,.00239),(18.85,.001874),(20.675,.00244),(21.28,.001888),(22.21,0.)])
    density=f.node('VolumeInfo',-1664,570,'漂移密度').outputs['Density']
    amt=f.math('MULTIPLY',density,intensity,-1297,611,'局部光程')
    col=f.ramp(density,[(0.,(.233,.347,.466)),(.245,(.41,.566,.681)),(.641,(.597,.737,.897)),(1.,(.32,.411,.565))],-1071,122,'冰雾')
    ab=f.node('VolumeAbsorption',-708,556,'透过率',{'Color':(.025,.059,.081),'Density':amt})
    em=f.node('Emission',-609,92,'光线折射',{'Color':col,'Strength':amt})
    f.output(f.node('AddShader',-359,563,'帘幕',{0:ab.outputs[0],1:em.outputs[0]}).outputs[0],-113,702,'Volume')
    import random
    rng=random.Random(11851)
    mesh=bpy.data.meshes.new('风雪  /  流体')
    for j,(t,off,dist,dz,sc) in enumerate([(10.61,131,324,44,1.24),(11.54,-58,156,11,1.23),(12.51,95,308,-12,1.56),(13.35,-261,182,-44,1.04),(14.345,85,238,48,1.02),(15.3,-189,201,8,1.19),(16.49,58,167,-6,1.27),(17.11,207,440,51,1.63),(18.16,-57,319,66,1.13),(19.395,-251,542,18,1.83),(20.454,200,178,1,.982),(21.31,109,248,13,1.4)]):
        o=bpy.data.objects.new('06   层流扬雪  /  %02d'%(j+1),mesh)
        c.objects.link(o)
        mod=o.modifiers.new('剪切雪带','NODES');mod.node_group=grid
        volmesh(o)
        row=data[round(t*24)+2];fwd,ri,up=map(Vector,row['axes'])
        center=Vector(row['pos'])+fwd*dist+ri*off+up*dz
        ang=atan2(ri.y,ri.x)+rng.uniform(-.19,.24)
        velocity=Vector((-cos(ang)*175.,-sin(ang)*175.,rng.uniform(-31.,-12.)))
        o.rotation_euler=(rng.uniform(-.18,.22),rng.uniform(-.07,.27),ang)
        o.scale=(sc,sc*rng.uniform(.86,1.117),sc*rng.uniform(.679,1.31))
        for ct in [7.,23.]:
            o.location=center+velocity*(ct-t)
            o.keyframe_insert('location',frame=T(ct))
        linear(o)
        hide_until(o,8.55);hide(o,22.48)
    print('DRIFT FOG',12,flush=True)

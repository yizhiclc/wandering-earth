"""Layered procedural volume at the nozzle. A real 3D vapor collar is physically traversed by the lens."""
from setupshot import *
from effects import volmesh
from surface import pipein
from strata import value,fade
def hide_until(o,t):
    for k,v in [(T(t)-1,True),(T(t),False)]:
        o.hide_render=v;o.keyframe_insert(data_path="hide_render",frame=k)
    return o

def collar(c):
    m,f=material('condense','V09  /  喷口冰晶与上卷水汽',(.286,.495,.632))
    m.cycles.emission_sampling='NONE'
    m.cycles.volume_step_rate=.87
    g=bpy.data.node_groups.new('破云  /  环形激波与风切','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    v=Nodes(g)
    p=v.node('GeometryNodeInputPosition',-3460,421,'喷管空间').outputs[0]
    z=v.node('SeparateXYZ',-3160,1300,'距地高度',{0:p}).outputs[2]
    xy=v.vec('MULTIPLY',p,(1.,1.,0.),-3190,927,'水平截面')
    r=v.node('VectorMath',-2940,988,'径向位置',{0:xy},operation='LENGTH').outputs[1]
    norm=v.node('VectorMath',-2950,636,'方位',{0:xy},operation='NORMALIZE').outputs[0]
    front=v.vec('DOT_PRODUCT',norm,(.735,.678,0),-2645,639,'迎风弦')
    aft=v.rng(front,.832,.975,0,1,-2404,676,'前景厚度')
    throat=v.vec('MULTIPLY',p,(.000526,.000526,.000306),-3180,48,'蘑菇云尺度')
    offset=v.node('TexNoise',-2900,68,'卷吸涡胞',{0:throat,'Scale':1.,'Detail':4.42,'Roughness':.574,'Distortion':.213}).outputs
    warp=v.vec('SUBTRACT',offset[1],(.5,.5,.5),-2635,-58)
    xx=v.vec('SCALE',warp,1277,-2393,-97,'小涡旋')
    cloud=v.vec('ADD',p,xx,-2160,-79,'湍流采样位置')
    radial=v.rng(r,3710-1580,3710+1580,-1.,1.,-2260,1070,'冷凝带半宽',False)
    # Undulating tops. A lower opening on the right lets us look back into the nozzle.
    he=v.rng(offset[0],.22,.81,975,-1154,-2498,282,'上涌波峰')
    alt=v.math('ADD',z,he,-1950,1142,'高度湍动')
    height=v.rng(alt,8580-1590,8580+1590,-1.,1.,-1660,1153,'云层厚度',False)
    xz=v.node('CombineXYZ',-1405,1026,'凝结环截面',{0:radial,1:height}).outputs[0]
    dist=v.node('VectorMath',-1176,1079,'距凝结核',{0:xz},operation='LENGTH').outputs[1]
    # Cloud islands, each with two scales of ragged edges
    main=v.noise(cloud,.000842,5.54,.564,-1715,175,'主云团',.267)
    detail=v.noise(cloud,.00398,5.24,.643,-1714,-280,'细胞破碎',.342)
    texture=v.math('MULTIPLY_ADD',detail,.367,-1326,242,'次级乱流',False,main)
    tex=v.math('MULTIPLY_ADD',aft,.088,-1048,325,'前景涡流',False,texture)
    core=v.math('MULTIPLY_ADD',dist,-.229,-810,679,'半径衰减',False,tex)
    a=v.rng(core,.55,.681,0.,1.,-537,627,'饱和冰晶')
    edge=v.rng(dist,.941,1.143,1.,0.,-795,1022,'消散边缘')
    lean=v.rng(r,2145,2720,0.,1.,-767,1327,'热内壁清空区')
    density=v.math('MULTIPLY',a,edge,-276,773,'云团边界')
    density=v.math('MULTIPLY',density,lean,-7,1023,'喷口倒灌')
    low=v.node('GeometryNodeIsViewport',-294,186,'视口预览').outputs[0]
    nx=v.node('GeometryNodeSwitch',0,278,'经纬方向',{0:low,1:446,2:154},input_type='INT').outputs[0]
    nz=v.node('GeometryNodeSwitch',0,-41,'纵向',{0:low,1:164,2:47},input_type='INT').outputs[0]
    grid=v.node('GeometryNodeVolumeCube',345,852,'稀疏体素',{'Density':density,'Min':(-5580,-5580,5540),'Max':(5580,5580,11800),'Resolution X':nx,'Resolution Y':nx,'Resolution Z':nz})
    ma=v.node('GeometryNodeSetMaterial',652,850,'云雾照明',{0:grid.outputs[0],'Material':m})
    v.node('NodeGroupOutput',970,848,'环形云带',{0:ma.outputs[0]})
    geo=f.node('NewGeometry',-1637,389,'喷口空间').outputs['Position']
    pr=f.vec('MULTIPLY',geo,(1.,1.,0.),-1414,580,'距离轴线')
    rg=f.node('VectorMath',-1201,569,'喷流半径',{0:pr},operation='LENGTH').outputs[1]
    temp=f.rng(rg,2540,4160,1.,0.,-943,564,'弧光反照')
    zz=f.node('SeparateXYZ',-1390,170,'海拔',{0:geo}).outputs[2]
    h=f.rng(zz,7320,10560,0.,1.,-1136,111,'天光增益')
    d=f.node('VolumeInfo',-1411,-106,'体素').outputs['Density']
    power=value(f,-1412,-422,'前缘气压',[(17.38,0.),(17.8,.000115),(18.67,.000498),(19.5,.000777),(21,.000715),(21.9,.001043),(22.85,.00289),(23.54,.00503),(24.5,.00334),(25.5,.00187),(28.5,.001965),(30.5,.00287),(36,.00286)])
    strength=f.math('MULTIPLY',d,power,-935,-176,'散射密度')
    ambient=f.ramp(h,[(0,(.036,.072,.131)),(1,(.201,.306,.494))],-678,201,'云冠')
    flare=f.ramp(h,[(0,(.402,.124,.064)),(1,(.184,.34,.683))],-677,536,'冷热光')
    warm=f.vec('SCALE',flare,temp,-429,622,'弧光量')
    col=f.vec('ADD',ambient,warm,-265,374,'二次散射')
    gain=f.math('MULTIPLY',strength,.158,-389,-67,'云间回光')
    vv=f.node('VolumePrincipled',-12,294,'散射介质',{'Color':(.61,.691,.815),'Density':strength,'Density Attribute':'','Anisotropy':.324,'Emission Color':col,'Emission Strength':gain})
    f.output(vv.outputs[0],327,321,'Volume')
    base=bpy.data.meshes.new('喷口水汽  /  空间域')
    o=bpy.data.objects.new('01  环形涡流  /  飞越喷口',base);c.objects.link(o)
    mod=o.modifiers.new('云团与激波  /  冷凝','NODES');mod.node_group=g
    volmesh(o,True);o.visible_volume_scatter=True
    for t in (0,46):
        dt=t-23.25
        o.location=(-31.82*dt,21.962*dt,8.387*dt)
        o.rotation_euler.z=.02142*dt
        o.keyframe_insert('location',frame=T(t));o.keyframe_insert('rotation_euler',frame=T(t))
    linear(o)
    return hide_until(o,17.32)
def build(s,data):
    c=coll('12   破云  /  冰晶凝结与热端辉光',s.collection);c.color_tag='COLOR_06'
    collar(c)
    caps(s,c)
    heat(s)
    print('CLOUD COLLAR',len(c.objects),flush=True)

def caps(s,c):
    # At the condensation front, convection develops towering, self-shadowed cells.
    # Geometry is scaled in metres. The material uses local coordinates for breakup.
    from mathutils import Euler
    import random
    m,g=material('billow','V10  /  热对流 · 深色云柱',(.057,.091,.146))
    m.cycles.volume_step_rate=.68;m.cycles.emission_sampling='NONE'
    u=g.node('TexCoord',-2920,242,'颗粒空间').outputs['Generated']
    v=g.vec('SUBTRACT',u,(.5,.5,.5),-2710,292,'中心')
    x=g.vec('SCALE',v,2.,-2478,273,'归一化')
    d=g.node('VectorMath',-2258,831,'膨胀半径',{0:x},operation='LENGTH').outputs[1]
    n=g.node('SeparateXYZ',-2248,1223,'上卷方向',{0:x}).outputs
    q=value(g,-2810,-233,'对流速度',[(16,2.25),(28.,-.27),(38.,-2.15)])
    ad=g.node('CombineXYZ',-2555,-218,'上涌',{2:q}).outputs[0]
    w=g.vec('ADD',x,ad,-2290,-112,'云团位移')
    shape=g.noise(w,2.73,5.34,.628,-1984,253,'涡胞',.343)
    fine=g.noise(w,10.75,4.6,.578,-1931,-298,'微末云丝',.253)
    h=g.math('MULTIPLY_ADD',fine,.344,-1637,369,'卷吸',False,shape)
    delta=g.math('MULTIPLY_ADD',h,-1.051,-1391,765,'云团表面',False,d)
    alpha=g.rng(delta, .087,.016,0,1,-1050,781,'从轮廓到核心')
    taper=g.rng(d,.941,.999,1.,0.,-967,1112,'边缘消融')
    mask=g.math('MULTIPLY',alpha,taper,-695,886,'冰晶层')
    amp=value(g,-944,487,'饱和蒸汽压',[(17.73,0.),(18.3,.00013),(19.,.000422),(20,.00061),(22,.00214),(24.5,.00619),(25.6,.01528),(28.5,.01685),(31,.00581),(36,.0045)])
    den=g.math('MULTIPLY',mask,amp,-424,891,'光学厚度')
    # Turbulent self-shading. Offset the same field a few tens of metres towards its lit side.
    lum=g.vec('ADD',w,(.021,-.034,.048),-1974,-688,'受光侧探针')
    lit=g.noise(lum,2.73,5.34,.628,-1705,-750,'天光遮蔽',.343)
    diff=g.math('SUBTRACT',shape,lit,-1371,-209,'光学梯度')
    amp2=g.math('MULTIPLY_ADD',diff,4.214,-1046,-348,'细部反差',False,n[2])
    rim=g.math('MULTIPLY_ADD',n[1],-.547,-827,-238,'朝向热源',False,amp2)
    shadow=g.math('MULTIPLY_ADD',alpha,-.417,-598,-243,'内部阴影',False,rim)
    f=g.rng(shadow,-1.14,1.26,0.,1.,-366,-245,'散射角')
    cold=g.ramp(f,[(0,(.008,.014,.025)),(.345,(.022,.045,.081)),(.51,(.052,.095,.139)),(.703,(.153,.257,.366)),(.834,(.371,.512,.69)),(1,(.797,.854,.94))],-115,-238,'晨昏色谱')
    # Red light grazes the inner flank. Angle of each puff points X towards the nozzle.
    hot=g.rng(n[0],.29,.94,.0,1.,-342,278,'发射口反光')
    fire=g.vec('SCALE',(.115,.073,.051),hot,-124,260,'灼热漫反射')
    col=g.vec('ADD',cold,fire,173,69,'内外双光')
    ab=g.node('VolumeAbsorption',149,784,'衰减',{'Color':(.004,.011,.029),'Density':den})
    em=g.node('Emission',431,380,'环境散射',{'Color':col,'Strength':den})
    v=g.node('AddShader',714,642,'气流',{0:ab.outputs[0],1:em.outputs[0]})
    g.output(v.outputs[0],1000,655,'Volume')
    rng=random.Random(35071)
    # Distinct banks on either side of the aperture.
    blobs=[(-5,3100,8730,812,776,1112),(-34,3220,8960,911,1050,1365),
        (-62,3640,9260,1370,1310,1700),(-102,4030,9400,1610,1380,1750),
        (-137,3840,9240,1350,1240,1700),(-168,3760,9250,1350,1520,1625),
        (163,3980,9110,1610,1360,1840),(130,3560,9220,1440,1250,1760),
        (103,3620,9010,1180,1317,1710),(76,3465,8750,1000,1090,1300),
        (55,3170,8560,844,720,1054),
        (3,2940,9080,567,594,786),(11,2820,8670,535,702,605),
        (24,2960,8832,560,641,656),(43,2880,8842,565,684,725),
        (-46,2810,9220,620,763,1127),(81,2950,8570,711,588,1208),
        (148,3145,9378,811,891,1313),(-153,3309,9533,962,956,1406)]
    # A faceted bounding cage is invisible. Its volume field remains fully three-dimensional.
    n=24;rows=13;pts=[];faces=[]
    for j in range(rows):
        lat=(j/(rows-1)-.5)*pi
        for i in range(n):
            a=i*tau/n;pts.append((cos(a)*max(cos(lat),.002),sin(a)*max(cos(lat),.002),sin(lat)))
    for j in range(rows-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range((rows-1)*n,rows*n))])
    bb=Batch();bb.mesh(pts,faces,'billow')
    main=bb.finish('对流  /  01',c)
    for i,(az,r,h,l,w,hh) in enumerate(blobs):
        if i==0:o=main
        else:
            o=main.copy();o.animation_data_clear();c.objects.link(o)
        o.name='02  对流柱  /  %02d'%(i+1)
        a=radians(az)
        rotx=rng.uniform(-.22,.22);roty=rng.uniform(-.1,.308)
        volmesh(o)
        for t in [0,26,46]:
            dt=t-26
            o.location=(r*cos(a)-23.1*dt,r*sin(a)+15.36*dt,h+dt*(13.71+4.6*sin(a)))
            o.rotation_euler=(rotx,roty,a+pi+.025*dt)
            o.scale=(l*(1.+.0064*dt),w*(1.+.0066*dt),hh*(1.+.0081*dt))
            for tag in ['location','rotation_euler','scale']:o.keyframe_insert(tag,frame=T(t))
        linear(o);hide_until(o,17.65)

def heat(s):
    # The hotter alloy and the emitter share the same axis, easing toward a cooler hue above the coils.
    ramp=MAT['burn'].node_tree.nodes['温度带'].color_ramp
    for e,col in zip(ramp.elements,[(.019,.004,.002),(.261,.027,.004),(1,.164,.022),(1,.52,.156),(1.,.842,.514)]):e.color=(*col,1.)
    MAT['burn'].node_tree.nodes['灼点强度'].inputs[4].default_value=5.83
    for k,col in [('heated',(1,.159,.03)),('tungsten',(1,.073,.012)),('arc',(1.,.618,.265)),('arc_hot',(.88,.963,1.))]:
        m=MAT[k]
        nd=next(n for n in m.node_tree.nodes if n.type=='EMISSION')
        nd.inputs[0].default_value=(*col,1.)

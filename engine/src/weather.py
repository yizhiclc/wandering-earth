"""Volumetric air with directional scattering, clouds and localized vapor. All fields are in meters."""
import bpy,math
from math import *
from kit import *
from surface import *
from effects import volmesh,anim,advance
def air(col,sun):
    m,f=material('air','V03  ·  行星大气 / 分层光学厚度',(.23,.369,.575))
    m.cycles.volume_step_rate=2.
    m.cycles.emission_sampling='NONE'
    geom=f.node('NewGeometry',-1590,30,'世界空间')
    z=f.node('SeparateXYZ',-1310,87,'离地高度',{0:geom.outputs['Position']}).outputs[2]
    h=f.rng(z,-150,21300,0,1,-1020,110,'相对高度')
    density=f.ramp(h,[(0,1.),(.038,.775),(.10,.607),(.186,.417),(.329,.16),(.5,.064),(.82,.0081),(1,.0)],-722,110,'大气密度廓线')
    amt=f.math('MULTIPLY',density,.000014,-316,163,'每米光学厚度')
    dot=f.vec('DOT_PRODUCT',geom.outputs['Incoming'],tuple(-x for x in sun),-1055,581,'散射角')
    color=f.ramp(dot,[(0,(.125,.223,.354)),(.46,(.166,.271,.408)),(.77,(.247,.326,.426)),(.893,(.525,.445,.421)),(.983,(1.03,.681,.415)),(1,(1.608,.997,.615))],-644,600,'寒带气溶胶')
    ab=f.node('VolumeAbsorption',114,370,'光线衰减',{'Color':(.036,.052,.106,1),'Density':amt})
    em=f.node('Emission',122,105,'近似前向散射',{0:color,1:amt})
    add=f.node('AddShader',412,287,'雾层',{0:ab.outputs[0],1:em.outputs[0]})
    f.output(add.outputs[0],651,227,'Volume')
    b=Batch()
    b.pipe((0,0,-412),(0,0,21460),151000,'air',72)
    volmesh(b.finish('01  分层大气 · 蓝调气溶胶',col))
def build(s):
    c=coll('08   大气   /   层云与冷凝雾',s.collection)
    c.color_tag='COLOR_06'
    from stage import sun
    air(c,sun)
    strata(c)

def banks(c,ident,key,name,R,rad,Z,hz,freq,dens,threshold=.58,gain=.2,lee=.35,floor=.08,shadow=True,motion=360,step=1.0):
    m,f=material(key,'V%02d  ·  %s'%(ident,name),(.5,.62,.78))
    shading=f
    m.cycles.volume_step_rate=step
    g=bpy.data.node_groups.new(name+'  ·  体积密度场','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    f=Nodes(g)
    m.cycles.emission_sampling='NONE'
    p=f.node('GeometryNodeInputPosition',-2355,125,'世界坐标').outputs['Position']
    zz=f.node('SeparateXYZ',-2046,686,'高度',{0:p}).outputs[2]
    xy=f.vec('MULTIPLY',p,(1,1,0),-2100,262,'水平位置')
    rr=f.node('VectorMath',-1860,235,'半径',{0:xy},operation='LENGTH').outputs[1]
    radius=f.rng(rr,R-rad,R+rad,-1,1,-1552,224,'离核偏差',False)
    hh=f.rng(zz,Z-hz,Z+hz,-1,1,-1540,693,'垂直偏差',False)
    d2=f.node('CombineXYZ',-1270,500,'剖面',{0:radius,1:hh}).outputs[0]
    dist=f.node('VectorMath',-982,513,'云核间距',{0:d2},operation='LENGTH').outputs[1]
    mid=f.node('VectorMath',-1552,980,'方位',{0:xy},operation='NORMALIZE').outputs[0]
    wind=f.vec('DOT_PRODUCT',mid,(.485,.874,0),-1270,937,'来风方向')
    breeze=f.rng(wind,-.18,.91,1.,lee,-964,950,'迎风侧')
    # Curl due to entrainment, altitude-dependent swirl
    addr=p
    scale=f.vec('MULTIPLY',addr,freq,-1645,-278,'压缩流向')
    fine=f.noise(scale,4.33,3.75,.602,-1231,-609,'云絮',.13)
    main=f.noise(scale,.95,5.2,.575,-1235,-204,'云涌',.43)
    fract=f.math('MULTIPLY_ADD',fine,.346,-949,-303,'主次扰动',False,main)
    dp=f.math('MULTIPLY',dist,gain,-493,420,'边界耗散')
    mask=f.math('SUBTRACT',fract,dp,-232,96,'湍流边界')
    erosion=f.rng(mask,threshold,threshold+.128,0.,1.,-14,138,'密度起点')
    taper=f.rng(dist,.852,1.077,1.,0.,-260,732,'剖面衰减')
    amp=f.math('MULTIPLY',erosion,taper,274,239,'消隐')
    amp=f.math('MULTIPLY',amp,breeze,484,269,'风压')

    # Geometry Nodes 3D sparse voxel grid, editable without external sims
    u,v={4:(446,92),5:(418,53),6:(391,50),7:(341,46),8:(387,53),9:(328,46)}[ident]
    domain=R+rad*1.11
    low=f.node('GeometryNodeIsViewport',110,-358,'视窗降采样').outputs[0]
    u=f.node('GeometryNodeSwitch',358,-287,'XY 分辨率',{0:low,1:u,2:max(u//3,100)},input_type='INT').outputs[0]
    v=f.node('GeometryNodeSwitch',358,-555,'Z 分辨率',{0:low,1:v,2:max(v//3,22)},input_type='INT').outputs[0]
    cube=f.node('GeometryNodeVolumeCube',781,236,'空间栅格',{'Density':amp,'Min':(-domain,-domain,Z-1.115*hz),'Max':(domain,domain,Z+1.115*hz),'Resolution X':u,'Resolution Y':u,'Resolution Z':v})
    ma=f.node('GeometryNodeSetMaterial',1056,267,'冰晶介质',{0:cube.outputs[0],'Material':m})
    f.node('NodeGroupOutput',1342,251,'云层',{0:ma.outputs[0]})
    f=shading
    factors=f.node('VolumeInfo',-695,99,'网格密度').outputs['Density']
    density=f.math('MULTIPLY',factors,dens,-450,303,'遮蔽系数')
    shine=f.math('MULTIPLY',density,floor,-194,51,'散射补偿')
    vol=f.node('VolumePrincipled',64,374,'冰晶散射',{'Color':(.71,.782,.9,1),'Density':density,'Density Attribute':'','Anisotropy':.414,'Emission Color':(.45,.627,.895,1),'Emission Strength':shine})
    f.output(vol.outputs[0],381,359,'Volume')
    master=bpy.data.meshes.new(name+'  ·  网格载体')
    ob=bpy.data.objects.new('%02d  %s'%(ident-2,name),master)
    c.objects.link(ob)
    volmesh(ob,shadow)
    ob.visible_volume_scatter=True
    mod=ob.modifiers.new('涡流与冰晶体积  /  3D Field','NODES')
    mod.node_group=g
    for t,k in [(0,1),(169,-1)]:
        ob.location=(motion*k,-.46*motion*k,(.151 if ident in [4,7] else .018)*-motion*k)
        ob.keyframe_insert('location',frame=t)
        ob.rotation_euler.z=k*(.094 if ident==4 else .029)
        ob.keyframe_insert('rotation_euler',frame=t)
    return ob
def strata(c):
    banks(c,4,'cond','喷口 · 凝结环',4310,2730,8782,2026,(.000519,.000547,.000752),.00194,.631,.238,.093,.044,True,144,1.)
    banks(c,5,'lowdeck','机底 · 风吹雪',10550,8350,1390,1360,(.000181,.000253,.00126),.000541,.633,.177,.56,.082,True,335,1.36)
    banks(c,6,'highdeck','寒带 · 层积云',51300,29700,6390,4490,(.000079,.000091,.000296),.000525,.614,.235,.008,.063,True,947,1.51)
    banks(c,7,'waist','承力盘 · 下洗雾',6270,3320,4491,744,(.000337,.000491,.00185),.00054,.635,.199,.75,.072,True,209,1.1)
    banks(c,8,'front','山口 · 低云',29000,11650,2180,2370,(.00015,.000191,.00035),.000386,.609,.204,.038,.069,True,382,1.35)

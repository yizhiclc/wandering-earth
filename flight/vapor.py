"""Unsteady streamers shed by the northern arm on the way up to a denser cold front."""
from setupshot import *
from strata import value
from breach import hide_until
from effects import volmesh
from squall import hide
def build(s,data):
    c=next(o for o in s.collection.children if o.name.startswith('12'))
    m,g=material('shear','V11  /  湍流 · 悬臂逆温带',(.127,.218,.365))
    m.cycles.emission_sampling='NONE'
    m.cycles.volume_step_rate=.8
    grid=bpy.data.node_groups.new('层积云   /   悬臂剪切层','GeometryNodeTree')
    grid.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    v=Nodes(grid)
    p=v.node('GeometryNodeInputPosition',-3773,381,'坐标').outputs[0]
    x,y,z=v.node('SeparateXYZ',-3491,1587,'剖面',{0:p}).outputs
    a=v.math('MULTIPLY_ADD',y,.347,-3213,1405,'斜坡',False,z)
    b=v.math('MULTIPLY_ADD',x,-.253,-2898,1428,'东北向坡度',False,a)
    co=v.vec('MULTIPLY',p,(.000614,.00138,.00269),-3379,237,'水平方向切变')
    main=v.noise(co,1.,5.87,.563,-3089,367,'水汽抬升',.438)
    fin=v.noise(co,3.86,3.87,.561,-3075,-133,'碎雾',.343)
    n=v.noise(p,.000733,3.25,.496,-3075,800,'升温',.284)
    twist=v.rng(n,.24,.775,-535.,535.,-2787,849,'对流强度')
    h=v.math('ADD',twist,b,-2509,1391,'垂直尺度')
    k=v.rng(h,6662.-1391.,6662.+1391.,-1.,1.,-2243,1364,'自基底',False)
    wd=v.rng(x,931.-3920.,931.+3920.,-1.,1.,-2772,1722,'侧界',False)
    fr=v.rng(y,8330.-6860.,8330.+6860.,-1.,1.,-2492,2050,'北界',False)
    q=v.node('CombineXYZ',-1931,1412,'边界距离',{0:k,1:wd,2:fr}).outputs[0]
    r=v.node('VectorMath',-1687,1319,'距离',{0:q},operation='LENGTH').outputs[1]
    feather=v.rng(r,.694,.992,1.,0.,-1374,1369,'溶解')
    source=v.math('MULTIPLY_ADD',fin,.446,-2275,378,'涡旋',False,main)
    warp=v.math('MULTIPLY_ADD',n,.16,-2017,319,'水汽',False,source)
    coast=v.rng(y,9230,4500,-.02,.059,-2182,872,'高空加强')
    pressure=v.math('ADD',warp,coast,-1750,484,'积云形成')
    puff=v.rng(pressure, .789,.962,0.,1.,-1456,530,'霜点')
    base=v.rng(pressure,.578,.901,.004,.084,-1454,126,'弥散')
    cond=v.math('ADD',base,puff,-1160,495,'絮云',True)
    density=v.math('MULTIPLY',cond,feather,-895,804,'含水量')
    low=v.node('GeometryNodeIsViewport',-1123,49,'视窗降采样').outputs[0]
    sp=[]
    for j,(i,n0) in enumerate(zip((257,436,173),(93,131,51))):
        sp.append(v.node('GeometryNodeSwitch',-753+j*257,132,'体素 '+'XYZ'[j],{0:low,1:i,2:n0},input_type='INT').outputs[0])
    d=v.node('GeometryNodeVolumeCube',-251,826,'云量',{'Density':density,'Min':(-3200,1200,195),'Max':(5100,15500,8700),'Resolution X':sp[0],'Resolution Y':sp[1],'Resolution Z':sp[2]})
    ma=v.node('GeometryNodeSetMaterial',105,799,'透射',{0:d.outputs[0],'Material':m})
    v.node('NodeGroupOutput',390,761,'湿度场',{0:ma.outputs[0]})
    # Cold shadows lower down, pale blue on the exposed flanks, cool before the burn.
    amount=g.node('VolumeInfo',-1871,717,'体素密度').outputs['Density']
    gain=value(g,-1781,326,'风切强度',[(8.64,0.),(9.6,.000274),(10.6,.000789),(12.4,.000698),(14.5,.00086),(15.87,.000864),(17.13,.000737),(18.36,.000652),(19.74,.000664),(20.34,.001184),(21.03,.001917),(21.5,.003324),(22.09,.00288),(22.67,.00031),(23.02,0.)])
    den=g.math('MULTIPLY',amount,gain,-1301,653,'遮挡')
    color=g.ramp(amount,[(0,(.137,.216,.284)),(.29,(.194,.284,.357)),(.64,(.13,.189,.264)),(1,(.077,.125,.184))],-1137,144,'卷吸边界')
    ab=g.node('VolumeAbsorption',-735,698,'吸收',{'Color':(.004,.011,.029),'Density':den})
    em=g.node('Emission',-680,284,'散射',{'Color':color,'Strength':den})
    g.output(g.node('AddShader',-380,611,'碎云',{0:ab.outputs[0],1:em.outputs[0]}).outputs[0],-95,597,'Volume')
    o=bpy.data.objects.new('03  悬臂升力云带  /  横越索塔',bpy.data.meshes.new('雾带  /  生成器'))
    c.objects.link(o)
    mod=o.modifiers.new('上升气流  /  机械抬升','NODES');mod.node_group=grid
    volmesh(o)
    hide_until(o,8.6);hide(o,23.14)
    for t in [2.,29.]:
        dt=t-16.1
        o.location=(-69.3*dt,31.813*dt,14.358*dt)
        o.keyframe_insert('location',frame=T(t))
    linear(o)
    print('SHEAR CLOUD',len(c.objects),flush=True)
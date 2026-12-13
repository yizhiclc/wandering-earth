"""A broken, back-lit weather front where the local DEM meets the global atmosphere."""
from setupshot import *
from breach import hide_until
from strata import value
from effects import volmesh
def build(s,data):
    c=next(o for o in s.collection.children if o.name.startswith('13'))
    m,f=material('anvil','V14  /  冰原上空 · 日照云海',(.259,.394,.503))
    m.cycles.volume_step_rate=.83;m.cycles.emission_sampling='NONE'
    gr=bpy.data.node_groups.new('近地轨道  /  山口风云与地心曲率','GeometryNodeTree')
    gr.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=Nodes(gr)
    p=g.node('GeometryNodeInputPosition',-3968,1532,'相对地表').outputs[0]
    xy=g.vec('MULTIPLY',p,(1.,1.,0.),-3578,1603,'距发射中心')
    rr=g.node('VectorMath',-3295,1711,'半径',{0:xy},operation='LENGTH').outputs[1]
    cen=g.vec('ADD',p,(0.,0.,6371000.),-3671,1036,'地心')
    rad=g.node('VectorMath',-3409,1086,'距地心',{0:cen},operation='LENGTH').outputs[1]
    height=g.math('SUBTRACT',rad,6371000.,-3140,1084,'平均海拔')
    # Horizontal lee waves, a taller bank farther out and heterogeneous fronts in between.
    co=g.vec('MULTIPLY',p,(.0000562,.000117,.000127),-3521,283,'长波')
    puff=g.noise(co,1.,5.97,.588,-3226,324,'水平压缩',.7)
    small=g.noise(p,.000511,4.65,.581,-3242,-120,'对流细胞',.354)
    terrain=g.noise(p,.0000836,5.23,.611,-3269,681,'起伏',.238)
    clim=g.rng(rr,19300.,95800.,6230.,11530.,-2929,1914,'山口至地平线')
    rise=g.rng(terrain,.325,.79,-2170.,3093.,-2845,697,'地形起伏')
    alt=g.math('SUBTRACT',height,clim,-2639,1377,'相对云高')
    dif=g.math('SUBTRACT',alt,rise,-2371,1017,'气流上缘')
    shape=g.rng(dif,-6742.,5341.,-1.,1.,-2103,1107,'云带剖面',False)
    d=g.math('ABSOLUTE',shape,None,-1827,1106,'围绕剖面中心')
    high=g.rng(d,.502,.983,1.,0.,-1568,1467,'云层边界')
    width=g.rng(rr,12300.,35900.,0.,1.,-2026,1902,'内缘')
    tail=g.rng(rr,83760.,119300.,1.,0.,-1683,1801,'外缘')
    up=g.math('MULTIPLY',width,tail,-1263,1895,'过渡区')
    depth=g.math('MULTIPLY',up,high,-972,1774,'容积约束')
    q=g.math('MULTIPLY_ADD',small,.489,-2720,225,'云核',False,puff)
    field=g.math('MULTIPLY_ADD',d,-.18,-1684,585,'扩散边界',False,q)
    filled=g.rng(field,.646,.797,0,1.,-1390,614,'积云')
    front=g.rng(rr,27900.,74600.,.0,.268,-1382,1044,'远处薄纱')
    tab=g.math('ADD',filled,front,-1019,787,'层次')
    den=g.math('MULTIPLY',tab,depth,-682,955,'密度')
    low=g.node('GeometryNodeIsViewport',-1117,-81,'按视口解析').outputs[0]
    res=g.node('GeometryNodeSwitch',-729,173,'水平',{0:low,1:531,2:148},input_type='INT').outputs[0]
    lev=g.node('GeometryNodeSwitch',-468,-46,'垂直',{0:low,1:61,2:21},input_type='INT').outputs[0]
    vo=g.node('GeometryNodeVolumeCube',-235,827,'云层体素',{'Density':den,'Min':(-120000,-120000,-1630),'Max':(120000,120000,21000),'Resolution X':res,'Resolution Y':res,'Resolution Z':lev})
    ma=g.node('GeometryNodeSetMaterial',82,851,'冷凝颗粒',{0:vo.outputs[0],'Material':m})
    g.node('NodeGroupOutput',408,867,'云带',{0:ma.outputs[0]})
    # Use optical gradients in the physical field for a grazing light, without a flat image or a matte.
    pos=f.node('NewGeometry',-2769,685,'局地坐标').outputs['Position']
    xyz=f.node('SeparateXYZ',-2409,1052,'垂向',{0:pos}).outputs
    radius=f.node('VectorMath',-2417,534,'半径',{0:pos},operation='LENGTH').outputs[1]
    ref=f.rng(radius,17800,97230.,6800.,10141.,-2146,696,'平均高度')
    h=f.math('SUBTRACT',xyz[2],ref,-1886,985,'顶部')
    mu=f.rng(h,-2780.,4440.,0.,1.,-1643,976,'光学深度')
    source=f.node('VolumeInfo',-2174,-259,'雾量').outputs['Density']
    shadow=f.math('MULTIPLY_ADD',source,-.135,-1389,879,'天空照度',False,mu)
    bright=f.ramp(shadow,[(0.,(.029,.068,.11)),(.291,(.082,.138,.191)),(.477,(.204,.259,.357)),(.673,(.384,.453,.499)),(.817,(.645,.661,.672)),(1.,(.875,.805,.63))],-1092,840,'沿地平线的晨光')
    power=value(f,-1901,-633,'泄压',[(27.8,0.),(28.62,.000202),(29.41,.000433),(31.5,.000392),(34.,.000415),(37.,.000289),(45.,.00024)])
    density=f.math('MULTIPLY',source,power,-1363,-210,'光学密度')
    ab=f.node('VolumeAbsorption',-621,647,'透射',{'Color':(.014,.034,.073),'Density':density})
    em=f.node('Emission',-578,287,'预积分亮度',{'Color':bright,'Strength':density})
    f.output(f.node('AddShader',-235,557,'大气',{0:ab.outputs[0],1:em.outputs[0]}).outputs[0],58,567,'Volume')
    o=bpy.data.objects.new('04   季风云团   /   环山地带',bpy.data.meshes.new('季风云团'))
    c.objects.link(o)
    mod=o.modifiers.new('日照云海','NODES');mod.node_group=gr
    for t in [0.,46.]:
        dt=t-32
        o.location=(-36.1*dt,28.3*dt,6.316*dt);o.keyframe_insert('location',frame=T(t))
    linear(o);volmesh(o);hide_until(o,27.68)
    print('HORIZON BANK',flush=True)

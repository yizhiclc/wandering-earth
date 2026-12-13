"""Sky and light shaping for the ice field"""
import os, sys
sys.path.insert(0,os.path.dirname(__file__))
from shoot import *
from effects import *
az=radians(-82)
elevation=radians(11.)
sun=polar(cos(elevation),az,sin(elevation))
def sky(s):
    w=bpy.data.worlds.new('晨昏交界  /  风暴前沿')
    s.world=w
    f=Nodes(w.node_tree)
    w.cycles.sampling_method='AUTOMATIC'
    raw=f.node('TexCoord',-2240,310,'天空坐标').outputs['Normal']
    v=f.vec('SCALE',raw,-1,-1982,310,'出射方向')
    z=f.node('SeparateXYZ',-1700,495,'天空高度',{0:v}).outputs[2]
    d=f.vec('DOT_PRODUCT',v,sun,-1092,1114,'夕照方向')
    # deep blue upper atmosphere
    hi=f.rng(z,-.144,.485,0,1,-1330,680,'天顶高度')
    bg=f.ramp(hi,[(0,(.11,.154,.26)),(.138,(.73,.79,.845)),(.216,(.357,.477,.72)),(.32,(.067,.142,.27)),(.54,(.021,.041,.089)),(1,(.0035,.008,.026))],-1070,656,'散射层')
    # A nonuniform procedural ceiling, flowing towards the far horizon
    proj=f.math('MAXIMUM',z, .125,-1670,-72,'消失点')
    scale=f.math('DIVIDE',1.35,proj,-1460,-90)
    vp=f.vec('SCALE',v,scale,-1250,-93,'投影')
    strc=f.vec('MULTIPLY',vp,(.93,.88,1.9),-1040,-12,'风切')
    f0=f.noise(strc,.52,8.8,.604,-768,-146,'高层云',.27)
    f1=f.noise(strc,4.07,7.9,.68,-767,-535,'纤维云',.64)
    f2=f.math('MULTIPLY_ADD',f1,.31,-504,-100,'乱流',False,f0)
    m=f.rng(f2,.487,.769,0,1,-268,-148,'层云密度')
    dist=f.rng(z,.006,.115,.3,1,-264,144,'层云可见度')
    weight=f.math('MULTIPLY',m,dist,-18,-66)
    cloud=f.mix('MULTIPLY',.92,bg,(.036,.075,.108),-280,568,'阴云')
    sky=f.mix('MIX',weight,bg,cloud,236,467,'气象')
    sunlight=f.ramp(d,[(0,0),(.17,0),(.42,.016),(.741,.185),(.917,.538),(.961,1.22),(.99,3.5),(.9992,12),(1,27)],-529,1054,'侧逆光')
    suncol=f.mix('MULTIPLY',1,sunlight,(1,.492,.198),-120,1027,'光谱')
    suncol=f.mix('MULTIPLY',.91,suncol,f.rng(weight,.13,1,1,.034,293,827,'天光缝隙'),566,965)
    cum=f.mix('ADD',1,sky,suncol,872,683,'远景天空')
    if (work/'ion_sky.hdr').exists():
        skytex=bpy.data.images.load(str(work/'ion_sky.hdr'),check_existing=True)
        skytex.name='天光  /  风暴锋面 · 8K'
        if not skytex.packed_file:skytex.pack()
        u=f.node('SeparateXYZ',-1173,-1040,'方位',{0:v})
        xy=f.math('ARCTAN2',u.outputs[1],u.outputs[0],-958,-977,'方位角')
        el=f.math('ARCSINE',u.outputs[2],None,-957,-1240,'仰角')
        xx=f.math('MULTIPLY_ADD',xy,-1/tau,-695,-995,'经度',False,.5-115/360)
        yy=f.rng(el,-.245,pi*.5,.0007,.9993,-703,-1254,'纬度')
        uv=f.node('CombineXYZ',-454,-1027,'极坐标',{0:xx,1:yy})
        hmap=f.node('TexImage',-194,-1041,'冰原 · 远云',{0:uv.outputs[0]},image=skytex,projection='FLAT',interpolation='Linear')
        fade=f.rng(z,.003,.073,0,.951,410,-970,'云海消隐')
        cum=f.mix('MIX',fade,cum,hmap.outputs[0],1104,779,'高层云与对流')
    bright=f.node('Background',1326,724,'辐射背景',{'Color':cum,'Strength':1.38})
    diff=f.node('Background',1322,320,'环境填充',{'Color':(.30,.47,.763),'Strength':.254})
    ray=f.node('LightPath',795,282,'光线追踪')
    direct=f.math('MAXIMUM',ray.outputs['Is Camera Ray'],ray.outputs['Is Glossy Ray'],1072,350)
    mix=f.node('MixShader',1572,448,'环境 / 可见',{0:direct,1:diff.outputs[0],2:bright.outputs[0]})
    f.node('OutputWorld',1780,384,'',{0:mix.outputs[0]})
    return w
def illumination(s,parent):
    sky(s)
    col=coll('09   灯光   /   低日照与反射',parent)
    col.color_tag='COLOR_03'
    light(col,'日轮 · 逆光','SUN',4.88,(1,.57,.277),Vector(sun)*60000,1.8)
    light(col,'天光 · 冰面','SUN',.29,(.37,.655,1),(-12330,7221,7365),17)
    light(col,'破云 · 铠甲高光','AREA',2.3e9,(.71,.81,1),(15600,5350,14640),10830,(0,0,4510))
    return col
def grade(s,mist=True,glare=True):
    s.render.use_compositing=True
    g=bpy.data.node_groups.new('印片  /  大气透视与光学辉光','CompositorNodeTree')
    s.compositing_node_group=g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    s.view_layers[0].use_pass_mist=mist
    if mist:
        s.world.mist_settings.start=1500
        s.world.mist_settings.depth=106000
        s.world.mist_settings.falloff='LINEAR'
    f=Nodes(g)
    rl=f.node('CompositorNodeRLayers',-1254,410,'原始底片')
    rl.layer=s.view_layers[0].name
    color=rl.outputs['Image']
    if mist:
        a=rl.outputs['Mist']
        amount=f.ramp(a,[(0,0),(.07,.021),(.13,.05),(.26,.108),(.39,.218),(.54,.47),(.75,.737),(.9,.88),(.986,.94),(1,0)],-990,-100,'距离薄雾')
        color=f.mix('MIX',amount,color,(.189,.311,.476,1),-615,458,'空气透视')
    if glare:
        fg=f.node('CompositorNodeGlare',-339,432,'散射 · 泛光',{'Image':color,'Type':'Fog Glow','Quality':'High','Threshold':1.12,'Strength':.405,'Size':.731,'Smoothness':.19,'Saturation':1.14})
        bloom=f.node('CompositorNodeGlare',-96,419,'远场光晕',{'Image':fg.outputs['Image'],'Type':'Bloom','Quality':'High','Threshold':1.16,'Strength':.24,'Size':.91,'Smoothness':.24,'Saturation':1.15})
        color=bloom.outputs['Image']
    sharp=f.node('CompositorNodeFilter',175,405,'细节保留',{'Image':color,'Type':'Diamond Sharpen','Factor':.045})
    color=sharp.outputs[0]
    hue=f.node('CompositorNodeHueSat',445,422,'彩度微调',{'Image':color,'Saturation':1.05})
    f.node('NodeGroupOutput',678,418,'合成图',{0:hue.outputs[0]})
    return g
def cameras(s,c):
    col=coll('10   机位   /   画面选择',c)
    col.color_tag='COLOR_01'
    cams={}
    def add(key,name,R,a,h,t,le,roll=0):
        cams[key]=cam(col,name,polar(R,radians(a),h),t,le,roll)
    add('hero','A   机组全景  /  晨昏线',43300,56,11100,(0,0,4380),36.25)
    add('low','B   仰视  /  行星喷灯',26600,61,3920,(0,0,5480),32)
    add('high','C   高空  /  引擎全貌',42100,76,28400,(0,0,1685),34.0)
    add('edge','D   喷管  /  高温辉光',15430,53,10300,(0,0,7255),44)
    add('gimbal','E   转向执行器  /  联动',9600,43,7610,polar(4050,radians(68),6090),65)
    add('top','F   聚变井  /  点火',6118,96,15220,(0,0,7800),47)
    add('hangar','G   内桥  /  点火核心',4250,51,1230,polar(2840,B[-1],819),30)
    add('ice','I   冰原  /  进场公路',26900,66.2,980,(0,0,4730),42)
    add('trail','J   环坝  /  运输线',21300,63.2,788,(0,0,4459),33)
    add('slope','K   山口  /  全景',37700,70.0,2040,(0,0,4770),38)
    def road(key,name,x,y,h,x2,y2,h2,lens):
        center=Vector(polar(1,B[-1]))
        cross=Vector(polar(1,B[-1]+pi/2))
        cams[key]=cam(col,name,center*x+cross*y+Vector((0,0,h)),center*x2+cross*y2+Vector((0,0,h2)),lens)
    road('fleet','L   内桥  /  沿车道',10876,-26,730,3600,0,1420,26)
    road('yard','M   内桥  /  高架作业面',7620,17,772,3500,-269,1130,23.5)
    road('road','N   内桥  /  车列进站',5455,8,720,3430,5,943,26)
    add('orbit','H   环拍  /  01–168',42850,56,11400,(0,0,4390),36.5)
    orbit=cams['orbit']
    prev=None
    # A continuous seven-second inspection flight, fixed lens, no cuts.
    for t in range(0,170):
        u=(t-1.)/167.
        interp=u-.234*sin(tau*u)/tau
        h=14100-7530*interp
        r=45220-6260*interp
        angle=45.7+23.85*interp
        target=(0.,0.,4130.+615.*interp)
        orbit.location=polar(r,radians(angle),h)
        q=(Vector(target)-orbit.location).to_track_quat('-Z','Y')
        prev=q.to_euler('XYZ',prev) if prev else q.to_euler('XYZ')
        orbit.rotation_euler=prev
        orbit.keyframe_insert('location',frame=t)
        orbit.keyframe_insert('rotation_euler',frame=t)
    s.camera=cams['hero']
    return cams
def stage(file='seed.blend',fx=True,mist=True,cloud=False):
    s=reload(work/file)
    lamp=illumination(s,s.collection)
    import practicals
    practicals.build(lamp)
    if fx:glow(s.collection)
    if cloud:
        import weather
        weather.build(s)
    grade(s,mist and not cloud)
    cams=cameras(s,s.collection)
    s.view_settings.look='AgX - High Contrast'
    s.view_settings.exposure=-.24
    s.cycles.volume_biased=True
    s.cycles.volume_step_rate=2.25
    s.cycles.volume_max_steps=128
    s.cycles.volume_preview_step_rate=4.
    s.frame_set(84)
    return s,cams

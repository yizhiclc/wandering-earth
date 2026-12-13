"""Trace the animated reference build under lights in a dark industrial cyclorama."""
from pathlib import Path
import bpy,sys,os,time
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
from shoot import *
def studio(s,variant=''):
    g=bpy.data.collections.new('10  /  无缝影棚  ·  灯光与接影台')
    g.color_tag='COLOR_03'
    s.collection.children.link(g)
    s.render.engine='CYCLES'
    c=s.cycles
    c.max_bounces=2
    c.diffuse_bounces=1
    c.glossy_bounces=1
    c.transparent_max_bounces=2
    c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=False
    c.use_adaptive_sampling=True
    c.adaptive_min_samples=8
    c.adaptive_threshold=.045
    c.use_light_tree=True
    c.sample_clamp_indirect=2.2
    c.caustics_reflective=c.caustics_refractive=False
    c.samples=32
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.use_persistent_data=True
    s.render.filter_size=1.4
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.21
    s.render.use_motion_blur='blur' in variant
    s.render.motion_blur_shutter=.265
    w=s.world
    f=Nodes(w.node_tree)
    env=f.node('Background',-530,25,'天幕',{'Color':(.38,.566,.789),'Strength':.40})
    bg=f.node('Background',-530,350,'画面背景',{'Color':(.009,.018,.032),'Strength':1})
    rp=f.node('LightPath',-863,-148,'光线类型')
    mix=f.node('MixShader',-157,211,'隔离照明',{0:rp.outputs['Is Camera Ray'],1:env.outputs[0],2:bg.outputs[0]})
    f.node('OutputWorld',127,200,'',{0:mix.outputs[0]})
    m,n=material('white','静态冷白  /  新装配琥珀')
    obj=n.node('ObjectInfo',-870,320,'装配时序颜色').outputs['Color']
    rgb=n.node('SeparateColor',-560,-140,'色相分离',{0:obj}).outputs
    warm=n.math('SUBTRACT',rgb[0],rgb[2],-340,-140,'暖色标识')
    amt=n.rng(warm,.0,.81,.0,.134,-138,-118,'增亮橙色')
    pigment=n.vec('MULTIPLY',obj,(.644,.659,.682),-358,325,'缎面机件')
    principled=n.node('BsdfPrincipled',120,120,'哑光金属',{'Base Color':pigment,'Metallic':.515,'Roughness':.378,'Emission Color':obj,'Emission Strength':amt})
    n.output(principled.outputs[0],490,138)
    wo,nn=material('wires','刻度  /  自发光')
    tint=nn.node('ObjectInfo',-460,140,'标线色').outputs['Color']
    line=nn.node('Emission',-155,135,'技术图',{0:tint,'Strength':.91})
    nn.output(line.outputs[0],90,160)
    grid,ff=material('grid','网格  /  消隐线')
    cn=ff.node('ObjectInfo',-460,140,'网格色').outputs['Color']
    ge=ff.node('Emission',-165,160,'格线',{0:cn,'Strength':.59})
    ff.output(ge.outputs[0],127,160)
    for o in list(s.objects):
        if o.type in ('MESH','CURVE'):
            wire=o.type=='CURVE' or o.name.startswith('坐标网')
            if not o.data.materials:o.data.materials.append(grid if o.name.startswith('坐标网') else wo if wire else m)
            if wire:
                if hasattr(o.cycles,'use_motion_blur'):o.cycles.use_motion_blur=False
                o.visible_shadow=False
                o.visible_diffuse=False
                o.visible_glossy=False
                o.visible_transmission=False
                o.visible_volume_scatter=False
    b=bpy.data.meshes.new('暗台')
    b.from_pydata([(-255000,-255000,-272),(255000,-255000,-272),(255000,255000,-272),(-255000,255000,-272)],[],[(0,1,2,3)])
    desk=bpy.data.objects.new('暗台  /  蓝灰',b)
    g.objects.link(desk)
    desk.hide_select=True
    fl,n=material('deck','蓝灰底棚')
    coat=n.node('BsdfDiffuse',-310,384,'消光涂层',{'Color':(.0075,.0148,.0238),'Roughness':.8})
    far=n.node('Emission',-280,155,'远端消隐',{0:(.009,.018,.032)})
    pt=n.node('NewGeometry',-1030,-229,'影棚坐标').outputs['Position']
    dist=n.vec('LENGTH',pt,(0,0,0),-800,-193,'台面半径')
    fade=n.rng(dist,16500,56500,0.,1.,-342,-284,'过渡到天幕')
    comp=n.node('MixShader',102,327,'无缝衔接',{0:fade,1:coat.outputs[0],2:far.outputs[0]})
    n.output(comp.outputs[0],332,320)
    b.materials.append(fl)
    light(g,'左侧主光','SUN',3.47,(1,.884,.738),(17500,3900,13500),9.08)
    light(g,'冷色边光','SUN',3.22,(.453,.709,1),(-12800,-22100,7410),8.3)
    light(g,'长条柔光','AREA',2.76e9,(.753,.895,1),(-16040,18080,12150),17000,(0,0,2870))
    light(g,'顶棚漫射','AREA',6.9e9,(.85,.945,1),(-3840,1500,25600),22200,(0,0,2840))
    if 'fill' in variant:
        light(g,'正面补光','AREA',1.e9,(.65,.8,1),(3400,9810,2200),7400,(0,0,2500))
    for i,(radius,z,ang,key,watts,sz,clr) in enumerate([(5940,1300,20,'补光',1.16e8,2530,(.74,.879,1)),(5090,1670,-18,'轮廓',8.4e7,1780,(1,.54,.23)),(8900,2600,16,'轮廓',4.4e8,3500,(.42,.731,1)),(3030,1550,0,'闸门',8.1e6,570,(1,.428,.156))]):
        loc=polar(radius,B[-1]+radians(ang),z)
        arm=light(g,'桥架  ·  '+key,'AREA',watts,clr,loc,sz,polar(2430,B[-1],986))
        for t,power in [(1,0.),(720,0.),(721,watts),(780,watts),(781,0.)]:
            arm.data.energy=power
            arm.data.keyframe_insert('energy',frame=t)
    for o in list(g.objects):o.hide_set(True)
    s['说明']='物体颜色由冷色与琥珀色关键帧驱动。空格预览装配，F12 渲染灯光与接影台，按时间线标记选择镜头。'
    return s
def run(args):
    dest,style,w,ns=args[:4]
    w=int(w);ns=int(ns)
    target=p/dest
    target.mkdir(parents=True,exist_ok=True)
    source=p/'rig'/'assembly.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False)
    s=next(x for x in bpy.data.scenes if x.name.startswith('04'))
    bpy.context.window.scene=s
    studio(s,style)
    if 'save' in args:
        s.frame_set(890)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(p/'rig'/'studio.blend'),compress=True)

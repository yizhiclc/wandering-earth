import bpy,math,sys,os
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
from shoot import *
from kit import *
def studio(source):
    s=bpy.data.scenes.new('02  /  机体检查  ·  无风雪')
    s.unit_settings.system='METRIC'
    s.unit_settings.length_unit='METERS'
    s.unit_settings.scale_length=1.
    setup(s)
    s.cycles.samples=32
    # Share groups, not copies. All structural, traffic, lighting changes remain editable.
    src=list(source.collection.children)
    for co in src[:4]:s.collection.children.link(co)
    wall=coll('05   环坝   /   仅机组内侧',s.collection)
    for co in list(src[4].children)[:3]:wall.children.link(co)
    wall.color_tag='COLOR_07'
    st=coll('06   影棚   /   测量基准面',s.collection)
    w=bpy.data.worlds.new('影棚环境  /  黑钛蓝')
    s.world=w
    f=Nodes(w.node_tree)
    gr=f.node('Background',-530,25,'柔光罩',{'Color':(.525,.655,.878),'Strength':.613})
    bg=f.node('Background',-530,350,'画面背景',{'Color':(.028,.041,.069),'Strength':1})
    rp=f.node('LightPath',-863,-148,'光线类型')
    mix=f.node('MixShader',-157,211,'隔离照明',{0:rp.outputs['Is Camera Ray'],1:gr.outputs[0],2:bg.outputs[0]})
    f.node('OutputWorld',127,200,'',{0:mix.outputs[0]})
    matte,mm=material('studio','S  /  靛蓝哑光底板',(.07,.101,.139))
    surf=mm.node('BsdfPrincipled',-74,131,'消光涂层',{'Base Color':(.072,.087,.106),'Roughness':.735,'Metallic':.153})
    mm.output(surf.outputs[0],221,135)
    b=Batch()
    b.pipe((0,0,-246),(0,0,-.1),16284,'studio',280,r2=16135)
    for j in [3540,3820,7880,8430,11438,11935,14112,14613,15254]:
        b.ring(j,j+46,-6,1.0,'slate',280)
    for a in A+B:
        for t in [-1,1]:
            b.beam(polar(2990,a+t*.062,-1),polar(15550,a+t*.062,-1),17,3,'steel')
    floor=b.finish('零米基准 · 仅检查场景显示',st)
    floor.hide_select=True
    light(st,'影棚主光','SUN',2.51,(1,.899,.74),(17700,3333,18110),5.25)
    light(st,'影棚边光','SUN',2.68,(.57,.741,1),(-14034,-15471,8774),5.8)
    light(st,'影棚补光','AREA',3.8e9,(.68,.783,1),(-3300,9742,16888),15356,(0,0,3500))
    light(st,'热端残光','POINT',3.1e8,(1,.073,.013),(0,0,7921),823)
    for a in B:
        light(st,'起重场灯','POINT',1.6e7,(1,.364,.122),polar(4520,a,1600),259)
    sg=coll('07   检查视角   /   正交相机',s.collection)
    sc={}
    sc['ax']=cam(sg,'S1  装配轴测',polar(48000,radians(57),25340),(0,0,2110),43,orth=36500)
    sc['front']=cam(sg,'S2  立面  /  33 km',polar(64000,radians(90),4307),(0,0,4307),65,orth=38000)
    sc['up']=cam(sg,'S3  平面  /  七点支撑',(0,0,54000),(0,0,0),50,orth=61200)
    sc['rim']=cam(sg,'S4  喷口  /  内部结构',polar(18050,radians(56),16346),(0,0,6297),50,orth=11980)
    sc['lock']=cam(sg,'S5  液压支座  /  侧视',polar(14040,radians(91),7565),polar(3884,B[-1],5736),50,orth=6920)
    for key,k in sc.items():k.data.display_size=240
    s.camera=sc['ax']
    s.render.filepath='//Inspection_'
    s.frame_end=168
    s.frame_set(84)
    s['用途']='与主场景共享真实网格，隔离查看七组支腿、主轴、转台与坝体。标高 0 m 处为检查用基准面。'
    return s,sc

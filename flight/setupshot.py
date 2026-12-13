"""Native continuous camera. A single scene in metres, with launch platform anchored at (0,0,0)."""
from pathlib import Path
import sys,time,math,bpy,json,warnings,os
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from math import *
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P.parent)]
from shoot import optix, light, coll, Nodes, MAT, Batch, material
from kit import polar
warnings.filterwarnings('ignore',category=DeprecationWarning)
DATA=json.loads((P/'path.json').read_text(encoding='utf8'))
START=1;END=len(DATA)-4;FPS=24
DEST=P.parent.parent/'outputs'
def T(t):return int(round(t*24))+1
def fc(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [c for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
def linear(o):
    for f in fc(o):
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
        f.update()
def retime(o,start,end,gain):
    for f in fc(o):
        if len(f.keyframe_points)!=2:continue
        a,b=f.keyframe_points
        base=(a.co.y+b.co.y)/2.
        a.co=(start,base+(a.co.y-base)*gain)
        b.co=(end,base+(b.co.y-base)*gain)
        a.interpolation=b.interpolation='LINEAR'
        f.update()
def camera(s):
    for ob in list(s.objects):
        if ob.type=='CAMERA':bpy.data.objects.remove(ob,do_unlink=True)
    s.timeline_markers.clear()
    cc=next(x for x in s.collection.children if x.name.startswith('10'))
    cc.name='10   长镜头   /   轨道与镜头'
    d=bpy.data.cameras.new('飞越  /  36 mm 动态焦距')
    ob=bpy.data.objects.new('A   七号桥至近地轨道  /  连续摄影机',d)
    cc.objects.link(ob)
    d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.display_size=8.;d.passepartout_alpha=1.
    ob.rotation_mode='QUATERNION'
    s.camera=ob
    prev=None
    d.dof.use_dof=True;d.dof.aperture_fstop=1.52;d.dof.aperture_blades=9;d.dof.aperture_ratio=1.
    for row in DATA:
        k=row['frame']
        ob.location=row['pos']
        forward,right,top=map(Vector,row['axes'])
        q=Matrix([right,top,-forward]).transposed().to_quaternion()
        if prev and prev.dot(q)<0:q.negate()
        prev=q.copy()
        ob.rotation_quaternion=q
        ob.keyframe_insert('location',frame=k,group='位移  /  米')
        ob.keyframe_insert('rotation_quaternion',frame=k,group='视线与滚转')
        d.lens=row['f'];d.keyframe_insert('lens',frame=k)
    for t,near,far,focus in [(0,.19,310000,16.15),(1.72,.19,310000,24.75),(2.5,.28,310000,36),(4,.7,310000,95),(5.5,.8,310000,343),(7,1.2,310000,1540),(8.7,1.4,320000,2900),(10,1.5,340000,1570),(12,1.6,340000,1970),(15.5,1.6,340000,1620),(18,1.6,340000,2200),(20,1.4,420000,1950),(22,.8,520000,1025),(23,.28,570000,1430),(24,.35,650000,2540),(25,.5,950000,3810),(26.,1.2,1600000,4710),(28,4.,4100000,5350),(30,9,12200000,6120),(31.4,16,16300000,15730),(33,35,27800000,178000),(38,200,48000000,3.1e6),(46,1800,67700000,11.5e6)]:
        d.clip_start=near;d.clip_end=far
        d.keyframe_insert('clip_start',frame=T(t));d.keyframe_insert('clip_end',frame=T(t))
        d.dof.focus_distance=focus;d.dof.keyframe_insert('focus_distance',frame=T(t))
    linear(ob);linear(d)
    for t,title in [(0,'01   七号内桥 · 运载车 21'),(4.5,'02   后撤越过桥面'),(9.6,'03   回望桥面 · 沿支腿爬升'),(17.2,'04   斜俯视 · 掠过液压夹臂'),(22.22,'05   浓云中回转 · 掠过口沿'),(25.56,'06   破云 · 聚变井'),(29.36,'07   贴束升空'),(33.4,'08   多机列阵'),(40.6,'09   行星弧光')]:
        s.timeline_markers.new(title,frame=T(t))
    return ob
def clean():
    bpy.ops.wm.open_mainfile(filepath=str(P.parent/'master.blend'),use_scripts=False)
    s=next(x for x in bpy.data.scenes if x.name.startswith('01'))
    bpy.context.window.scene=s
    for other in list(bpy.data.scenes):
        if s!=other:bpy.data.scenes.remove(other)
    for tx in list(bpy.data.texts):bpy.data.texts.remove(tx)
    for im in list(bpy.data.images):
        if im.name.startswith('▸'):bpy.data.images.remove(im,do_unlink=True)
    for gr in (bpy.data.sounds,bpy.data.actions,bpy.data.materials,bpy.data.node_groups):
        for o in gr:
            if o.use_fake_user:o.use_fake_user=False
    s.name='云端之上   /   一镜到底'
    s.frame_start=START;s.frame_end=END;s.render.fps=24;s.render.fps_base=1
    s.use_preview_range=False;s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.resolution_percentage=100;s.render.use_persistent_data=True
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.295
    s.render.use_sequencer=False;s.render.use_compositing=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.compression=18
    s.render.filepath='//Orbit/Shot_'
    s.render.threads_mode='AUTO'
    s.render.compositor_device='CPU'
    c=s.cycles;c.use_adaptive_sampling=True;c.adaptive_threshold=.029;c.adaptive_min_samples=7;c.samples=24
    c.seed=83;c.use_animated_seed=False;c.device='GPU'
    c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2
    c.volume_biased=True;c.volume_step_rate=2.85;c.volume_max_steps=100;c.volume_bounces=0
    c.transparent_max_bounces=48
    c.sample_clamp_direct=62.
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
    s.sync_mode='AUDIO_SYNC'
    bpy.context.preferences.filepaths.save_version=0
    ob=camera(s)
    bpy.data.orphans_purge(do_recursive=True)
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.camera=ob;v.region_3d.view_perspective='CAMERA'
                v.overlay.show_overlays=False;v.show_gizmo=False
                v.clip_start=.1;v.clip_end=56000000
                v.shading.type='SOLID';v.shading.color_type='MATERIAL'
    for m in bpy.data.materials:
        if 'material_code' in m:MAT[m['material_code']]=m
    for key,tag in [('paleled','防雾氙灯'),('windshield','护目玻璃'),('rubber','冰雪防滑纹'),('drift','除雪层'),('orangepos','轮廓灯 / 琥珀'),('stoppos','轮廓灯 / 尾灯')]:
        mat=next(m for m in bpy.data.materials if tag in m.name)
        MAT[key]=mat;mat['material_code']=key
    for o in s.objects:
        if '车速 (m/s)' in o or '驱动轮轴' in o.name:
            for f in fc(o):f.extrapolation='LINEAR'
    for o in next(x for x in s.collection.children if x.name.startswith('08')).objects:
        if o.animation_data:retime(o,-30,T(35),2.18)
    for m in bpy.data.materials:
        if m.name.startswith(('V01','V02')):retime(m.node_tree,-35,T(40),4.65)
    s['镜头']='一台摄影机，24 帧/秒。七号桥车队、北侧支腿、喷流和半球依次进入视野。'
    s['提示']='时间线标记用于定位同一机位。按数字小键盘 0 查看相机，按 F12 验证光效。'
    s.frame_set(1)
    return s
def build(stem='layout',options=()):
    s=clean()
    for module in ['convoy','strata','breach','squall','guideway','vapor','sleet','globe','horizon','radiance']:
        if module in options:
            import importlib
            print('MODULE',module,flush=True)
            importlib.import_module(module).build(s,DATA)
    s.frame_set(1)
    bpy.context.view_layer.update()
    print('BUILT',len(s.objects),len(bpy.data.materials),s.camera.name,END,flush=True)
    path=P/(stem+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=False)
    print('SAVED',path.name,path.stat().st_size,flush=True)

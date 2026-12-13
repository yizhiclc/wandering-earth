import bpy,os,sys,time,warnings,math,random
from mathutils import Vector
from pathlib import Path
work=Path(__file__).resolve().parent
out=work.parent/'outputs'
sys.path.insert(0,str(work))
from kit import *
from surface import *
from math import *
warnings.filterwarnings('ignore',category=DeprecationWarning)
def optix():
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    print('DEVICES',[(d.name,d.type) for d in p.devices if d.use])
def setup(s):
    s.render.engine='CYCLES'
    c=s.cycles
    c.device='GPU'
    c.max_bounces=4
    c.diffuse_bounces=2
    c.glossy_bounces=2
    c.transmission_bounces=2
    c.transparent_max_bounces=32
    c.volume_bounces=0
    c.volume_max_steps=256
    c.volume_step_rate=1
    c.use_denoising=True
    c.use_preview_denoising=True
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=False
    c.use_adaptive_sampling=True
    c.adaptive_min_samples=8
    c.adaptive_threshold=.022
    c.caustics_reflective=False
    c.caustics_refractive=False
    c.sample_clamp_indirect=3.5
    c.use_light_tree=True
    c.preview_samples=28
    c.samples=72
    s.render.resolution_x=3840
    s.render.resolution_y=2160
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='16'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=24
    s.render.use_file_extension=True
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.05
    s.render.filter_size=1.18
    s.render.compositor_device='CPU'
    s.render.use_persistent_data=False
    bpy.context.preferences.filepaths.save_version=0
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(c,name,kind,power,color,loc=(0,0,0),size=1,target=(0,0,0)):
    l=bpy.data.lights.new(name,kind)
    l.energy=power
    l.color=color
    o=bpy.data.objects.new(name,l)
    c.objects.link(o)
    o.location=loc
    aim(o,target)
    if kind=='SUN':
        l.angle=radians(size)
    elif kind=='AREA':
        l.shape='DISK'
        l.size=size
    elif kind in ['POINT','SPOT']:
        l.shadow_soft_size=size
    return o
def cam(c,name,loc,target,lens=60,roll=0,orth=0):
    d=bpy.data.cameras.new(name)
    d.lens=lens
    d.clip_start=2.
    d.clip_end=400000.
    d.passepartout_alpha=1
    d.display_size=520 if lens>=45 else 200
    o=bpy.data.objects.new(name,d)
    c.objects.link(o)
    o.location=loc
    aim(o,target)
    if roll:
        from mathutils import Quaternion
        o.rotation_euler=(o.rotation_euler.to_quaternion()@Quaternion((0,0,1),radians(roll))).to_euler()
    if orth:
        d.type='ORTHO'
        d.ortho_scale=orth
    return o
def flat(s,cc):
    w=bpy.data.worlds.new('试光')
    s.world=w
    n=Nodes(w.node_tree)
    bg=n.node('Background',-100,50,'天空',{'Color':(.42,.55,.73,1),'Strength':.62})
    n.node('OutputWorld',230,50,'',{0:bg.outputs[0]})
    light(cc,'sun','SUN',2.2,(1,.853,.692),(15000,2000,12000),5)
    light(cc,'rim','SUN',2.1,(.68,.84,1),(-12000,-15000,7500),9)
    light(cc,'ign','POINT',2.e9,(.22,.66,1),(0,0,9700),1200)
def do_render(s,path,w=1200,h=675,samples=8):
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.cycles.samples=samples
    s.cycles.adaptive_min_samples=min(8,samples)
    s.render.filepath=str(path)
    print('Starting',s.camera.name,path,flush=True)
    bpy.ops.render.render(write_still=True,scene=s.name)
def reload(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    s=bpy.context.scene
    setup(s)
    try:optix()
    except (AttributeError,TypeError,RuntimeError):s.cycles.device='CPU'
    for m in bpy.data.materials:
        if 'material_code' in m:MAT[m['material_code']]=m
    return s

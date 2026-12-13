import os,sys,time,bpy,math,importlib,random
from pathlib import Path
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
from kit import *
import surface,engine
def build():
    then=time.monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name='苏拉威西 03  |  行星发动机'
    s.render.engine='CYCLES'
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=1
    s.unit_settings.length_unit='METERS'
    s.render.fps=24
    s.frame_start=1
    s.frame_end=168
    s.render.resolution_percentage=100
    s.render.film_transparent=False
    bpy.context.preferences.filepaths.save_version=0
    surface.setup()
    print('MATERIALS LOADED',flush=True)
    sources=[('engine','01   发射器   /   矢量喷口与回转机构','COLOR_05'),('clamps','02   转向执行器   /   液压铰臂','COLOR_03'),
             ('legs','03   承载系统   /   七组径向支腿','COLOR_04'),('shaft','04   点火核心   /   主轴基座','COLOR_02'),
             ('dam','05   环形坝体   /   桥梁与运载车','COLOR_07'),('terrain','06   冰原   /   矿区与远山','COLOR_06')]
    if '--' in sys.argv:args=sys.argv[sys.argv.index('--')+1:]
    else:args=[]
    if 'crown' in args:sources=sources[:2]
    if 'nolegs' in args:sources.pop(2)
    for script,name,tag in sources:
        if script in args:continue
        group=coll(name,s.collection)
        group.color_tag=tag
        module=importlib.import_module(script)
        module.build(group)
        if script=='engine':
            import micro
            micro.build(group)
        print('BUILT',script,round(time.monotonic()-then,1),len(group.all_objects),sum(len(o.data.polygons) for o in group.all_objects if o.type=='MESH'),flush=True)
    bpy.context.view_layer.update()
    unis=list({o.data for o in s.objects if o.type=='MESH'})
    print('METRICS',len(s.objects),len(unis),sum(len(m.vertices) for m in unis),sum(len(m.polygons) for m in unis),sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),flush=True)
    for k,mat in MAT.items():mat['material_code']=k
    if 'QC' in args:
        for mesh in unis:
            if mesh.validate(verbose=True):print('CHECK ME >>>',mesh.name,flush=True)
        for group in s.collection.children:
            vs=[(o.matrix_world@Vector(p)).z for o in group.all_objects if o.type=='MESH' for p in o.bound_box]
            print('SPAN',group.name,min(vs),max(vs))
    dest=work/('crown.blend' if 'crown' in args else 'seed.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=False)
    print('SAVED SEED',dest,'elapsed',time.monotonic()-then,flush=True)
if __name__=='__main__':build()
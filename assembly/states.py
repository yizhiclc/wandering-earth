"""Editable, packed representations of the first five render states.
All five scenes use the same engineering mesh datablocks. Each studio owns its
per-object surface bindings, so edits to a pass can be made locally.
"""
import os,sys,bpy,time,warnings
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
from shoot import *
path=p.parent/'master.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
a=next(s for s in bpy.data.scenes if s.name.startswith('01'))
b=next(s for s in bpy.data.scenes if s.name.startswith('02'))
bpy.context.window.scene=a
a.frame_set(84)
bpy.context.view_layer.update()
first=list(a.collection.children)
studio=list(b.collection.children)
Ac=next(o for o in a.objects if o.type=='CAMERA' and o.name.startswith('A '))
Ec=next(o for o in a.objects if o.type=='CAMERA' and o.name.startswith('E '))
print('SOURCE',a.name,b.name,flush=True)
# Freeze all transport geometry at the approved exposure frame.
snap=[(o,o.matrix_world.copy()) for g in first[:6] for o in g.all_objects if o.type=='MESH' and (o.parent or o.animation_data)]
for o,m in snap:
    o.animation_data_clear()
    o.parent=None
    o.matrix_world=m
# Basic studio lighting and the datum plate, without point lights.
mat_holder=bpy.data.collections.new('检查棚  /  基准面与三点光')
mat_holder.color_tag='COLOR_05'
plain_light=bpy.data.collections.new('野外  /  中性天光')
plain_light.color_tag='COLOR_05'
for obj in studio[5].objects:
    if obj.type=='MESH' or obj.type=='LIGHT' and obj.data.type in ('SUN','AREA'):mat_holder.objects.link(obj)
    if obj.type=='LIGHT' and obj.data.type in ('SUN','AREA'):plain_light.objects.link(obj)
cam_group=bpy.data.collections.new('摄影  /  全景与液压关节')
cam_group.objects.link(Ac);cam_group.objects.link(Ec)
cam_group.color_tag='COLOR_01'
porcelain,nd=material('proof','白模  /  浅灰石膏',(.68,.672,.654))
node=nd.node('BsdfPrincipled',-240,210,'石膏',{'Base Color':(.595,.635,.668),'Metallic':.03,'Roughness':.677})
nd.output(node.outputs[0],96,175)
off={};paints={}
def mapped(m,j):
    if not m:return m
    if j==1:return porcelain
    if j==2 and m.name.startswith('M') and m.name[1].isdigit():
        if m not in paints:
            cl=m.copy()
            cl.name='涂装  /  '+m.name
            tn=Nodes(cl.node_tree)
            nd=tn.node('BsdfPrincipled',-157,219,'工业漆',{'Base Color':tuple(m.diffuse_color),'Metallic':m.metallic,'Roughness':m.roughness})
            tn.output(nd.outputs[0],135,231)
            paints[m]=cl
        return paints[m]
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.drivers:
        if m not in off:
            cl=m.copy();cl.name='关灯  /  '+m.name
            cl.node_tree.animation_data_clear()
            for f in m.node_tree.animation_data.drivers:
                data,name=f.data_path.rsplit('.',1)
                obj=cl.node_tree.path_resolve(data)
                setattr(obj,name,0.)
            off[m]=cl
        return off[m]
    return m
def stage(s,i):
    s.render.resolution_percentage=100
    s.render.resolution_x=3200;s.render.resolution_y=1800
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='16'
    s.render.image_settings.color_mode='RGB'
    s.render.use_compositing=False
    s.compositing_node_group=None
    s.view_layers[0].use_pass_mist=False
    s.render.filepath='//R%02d_'%i
    s.render.fps=24
    s.render.use_persistent_data=False
    s.cycles.samples=40
    s.cycles.adaptive_min_samples=10
    s.cycles.adaptive_threshold=.018
    s.cycles.device='GPU'
    s.frame_start=1;s.frame_end=2
    s.timeline_markers.clear()
    s.collection.children.link(cam_group)
    s.camera=Ac
    for t,c,title in [(1,Ac,'A   总装全景'),(2,Ec,'E   液压关节')]:s.timeline_markers.new(title,frame=t).camera=c
    s['分层操作']='切换场景查看 R01 至 R05。第 1 帧为全景，第 2 帧为转台特写。按 F12 输出当前渲染层。'
    s.frame_set(1)
def copy_parts(j,base):
    built=[]
    for idx,group in enumerate(base):
        bundle=bpy.data.collections.new('R%02d  /  '%j+group.name)
        bundle.color_tag=group.color_tag
        for o in tuple(group.all_objects):
            if o.type!='MESH':continue
            obj=bpy.data.objects.new('R%02d  '%j+o.name,o.data)
            bundle.objects.link(obj)
            obj.matrix_world=o.matrix_world.copy()
            obj.hide_select=o.hide_select
            obj.hide_render=o.hide_render
            obj.visible_shadow=o.visible_shadow
            obj.visible_diffuse=o.visible_diffuse
            obj.visible_glossy=o.visible_glossy
            obj.visible_transmission=o.visible_transmission
            obj.visible_volume_scatter=o.visible_volume_scatter
            obj.visible_camera=o.visible_camera
            for slot in obj.material_slots:
                material=slot.material
                local=mapped(material,j)
                if local is not material:
                    slot.link='OBJECT'
                    slot.material=local
        built.append(bundle)
    return built
states=[]
for i,caption in enumerate(['白模与阴影','金属与涂装','磨损与霜层','冰原与山体'],1):
    s=b.copy()
    s.use_fake_user=True
    s.name='R%02d  /  '%i+caption
    for child in tuple(s.collection.children):s.collection.children.unlink(child)
    s.view_settings.exposure=-.18 if i==1 else .11
    if i<=3:
        for group in copy_parts(i,studio[:5]):s.collection.children.link(group)
        s.collection.children.link(mat_holder)
    else:
        for group in list(states[2].collection.children)[:4]:s.collection.children.link(group)
        for group in copy_parts(4,first[4:6]):s.collection.children.link(group)
        s.collection.children.link(plain_light)
    stage(s,i)
    states.append(s)
    print(s.name,len(s.objects),len(paints),len(off),flush=True)
# The working lamps and sky retain their full power, without fog and jet.
a.name='R05  /  天光与作业灯'
for g in (first[6],first[7],first[9]):a.collection.children.unlink(g)
for prop in ['01  离子束功率','02  云层浓度','03  大气厚度']:
    if prop in a:del a[prop]
a['04  作业灯亮度']=1.
a['05  热端余辉']=1.
a.update_tag()
stage(a,5)
states.append(a)
bpy.context.window.scene=a
for sc in list(bpy.data.scenes):
    if sc not in states:bpy.data.scenes.remove(sc)
for tx in list(bpy.data.texts):bpy.data.texts.remove(tx)
for group in [bpy.data.sounds,bpy.data.actions,bpy.data.node_groups,bpy.data.materials]:
    for item in group:
        if item.use_fake_user:item.use_fake_user=False
for pic in bpy.data.images:
    if pic.use_fake_user and pic.users<2:pic.use_fake_user=False
bpy.data.orphans_purge(do_recursive=True)
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active;v.overlay.show_overlays=False
            v.region_3d.view_perspective='CAMERA'
            v.camera=Ac
            v.shading.color_type='MATERIAL'
            v.shading.type='SOLID'
            v.show_gizmo=False
for s in states:
    s.frame_set(1);assert s.camera==Ac
    s.frame_set(2);assert s.camera==Ec
    s.frame_set(1)
bpy.context.window.scene=states[1]
print('BEFORE SAVE',[(s.name,s.users,s.use_fake_user) for s in bpy.data.scenes],flush=True)
dest=p/'rig'/'passes.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('SAVED',len(bpy.data.scenes),len(bpy.data.materials),len(bpy.data.objects),dest.stat().st_size,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
missing=[f for f in bpy.utils.blend_paths(absolute=True,packed=False) if not Path(f).is_file()]
assert not missing,missing
assert len(bpy.data.scenes)==5,[(s.name,s.users,s.use_fake_user) for s in bpy.data.scenes]
for sc in tuple(bpy.data.scenes):
    bpy.context.window.scene=sc
    sc.frame_set(1)
    assert sc.camera.name.startswith('A')
    sc.frame_set(2)
    assert sc.camera.name.startswith('E')
    print(sc.name,'MESHES',sum(x.type=='MESH' for x in sc.objects))
print('ALL STATES COMPLETE',flush=True)
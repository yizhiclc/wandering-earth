"""Native Blender rig for the 180-frame atmosphere-to-composite section."""
from pathlib import Path
import os,sys,bpy,math
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from renderstack import make,ramp,value
s,mix,graph=make()
print('COMPOSITOR',graph.name,mix.name,mix.bl_idname,flush=True)
s.name='05  /  体积云、喷流与光学合成'
for sibling in list(bpy.data.scenes):
    if sibling!=s:bpy.data.scenes.remove(sibling)
for o in list(s.objects):
    if o.type=='CAMERA' and o!=s.camera:bpy.data.objects.remove(o,do_unlink=True)
for item in list(bpy.data.texts):
    bpy.data.texts.remove(item)
for collection in [bpy.data.sounds,bpy.data.actions]:
    for x in collection:
        if x.use_fake_user:x.use_fake_user=False
for pic in bpy.data.images:
    if pic.use_fake_user and pic.users<2:pic.use_fake_user=False
bpy.data.orphans_purge(do_recursive=True)
s.frame_start=1
s.frame_end=180
s.render.fps=24
s.render.use_compositing=True
s.render.use_persistent_data=True
s.render.resolution_x=2304;s.render.resolution_y=1296
s.cycles.samples=32
s.cycles.adaptive_min_samples=9
s.cycles.device='GPU'
s.render.filepath='//Atmosphere/'
s.timeline_markers.clear()
for t,n in [(1,'06   /   云雾与空气透视'),(61,'07   /   离子喷流'),(121,'08   /   光学合成')]:
    s.timeline_markers.new(n,frame=t)
s['镜头说明']='对应宣传片 52.5 至 60 秒。1 帧起建立空气层，61 帧点火，121 帧叠加辉光和调色。F12 查看合成结果。'
for action in bpy.data.actions:
    for layer in action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for fl in fc.keyframe_points:
                        v=((fl.co.x-7)/.86)+1
                        xl=(fl.handle_left.x-7)/.86+1
                        xr=(fl.handle_right.x-7)/.86+1
                        fl.co.x=v
                        fl.handle_left.x=xl
                        fl.handle_right.x=xr
                    fc.update()
lens=s.camera.data.lens
for i in range(1,181):
    a=ramp(i,2,28)
    b=ramp(i,5,42)
    beam=value(i,[(1,0.),(61,0.),(67,.015),(71,.173),(74,.919),(78,1.221),(85,.931),(99,1.037),(119,.997),(128,1.013),(139,.99),(161,1.004),(180,1.)])
    opacity=ramp(i,121,154)
    for key,v in (('01  离子束功率',beam),('02  云层浓度',b),('03  大气厚度',a)):
        s[key]=v
        s.keyframe_insert('["'+key+'"]',frame=i)
    s.camera.data.lens=lens*(1.+.046*ramp(i,0,185))
    s.camera.data.keyframe_insert('lens',frame=i)
    mix.inputs[0].default_value=opacity
    mix.inputs[0].keyframe_insert('default_value',frame=i)
out=next(x for x in graph.nodes if x.type=='GROUP_OUTPUT')
out.location=(1150,450);mix.location=(851,439)
for sc in bpy.data.screens:
    for area in sc.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.camera=s.camera
            sp.region_3d.view_perspective='CAMERA'
s.frame_set(157)
bpy.context.preferences.filepaths.save_version=0
dest=p/'rig'/'vfx.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
s=bpy.context.scene
term=s.compositing_node_group.nodes['渲染演示  /  光学合成'].inputs[0]
for i in [1,42,61,78,120,121,154,180]:
    s.frame_set(i)
    q=s['01  离子束功率'];f=s['02  云层浓度'];op=term.default_value
    print(i,'power',round(q,4),'cloud',round(f,4),'grade',round(op,5),'lens',round(s.camera.data.lens,3))
    if i==1:assert not q and not f and not op
    if i==78:assert q>=1.20 and f==1 and op==0
    if i==180:assert q==1 and f==1 and op==1
missing=[x for x in bpy.utils.blend_paths(absolute=True,packed=False) if not Path(x).is_file()]
assert not missing,missing
print('VFX PROJECT VERIFIED',len(s.objects),flush=True)
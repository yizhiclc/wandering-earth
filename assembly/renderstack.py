"""Last three layers at the hero camera. Physical density and light, then optical grade.
The no-atmosphere frame, cloud layer, live jet and compositing come from the same model.
"""
from pathlib import Path
import os,sys,bpy,time,math
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
from shoot import *
def ramp(t,i,j):
    r=min(1,max(0,(t-i)/(j-i)))
    return r*r*(3.-2*r)
def value(t,keys):
    for (b,v),(c,y) in zip(keys,keys[1:]):
        if t<=c:return v+(y-v)*ramp(t,b,c)
    return keys[-1][1]
def make():
    source=p.parent/'master.blend'
    if not source.exists():source=next(p.parent.glob('*行星发动机.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False)
    s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'))
    bpy.context.window.scene=s
    s.camera=next(q for q in s.objects if q.type=='CAMERA' and q.name.startswith('A '))
    graph=s.compositing_node_group
    graph.use_fake_user=True
    end=next(n for n in graph.nodes if n.type=='GROUP_OUTPUT')
    raw=next(n for n in graph.nodes if n.type=='R_LAYERS').outputs['Image']
    final=end.inputs[0].links[0].from_socket
    graph.links.remove(end.inputs[0].links[0])
    mix=graph.nodes.new('ShaderNodeMixRGB')
    mix.name=mix.label='渲染演示  /  光学合成'
    mix.blend_type='MIX'
    graph.links.new(raw,mix.inputs[1])
    graph.links.new(final,mix.inputs[2])
    graph.links.new(mix.outputs[0],end.inputs[0])
    s.render.use_persistent_data=True
    s.render.use_motion_blur=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    s.render.image_settings.compression=15
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.023
    s.cycles.volume_max_steps=128
    s.cycles.volume_step_rate=2.25
    return s,mix,graph

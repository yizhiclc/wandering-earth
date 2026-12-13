"""Optical control of canopy clouds, air temperature, the nozzle throat and the spray edge."""
from setupshot import *
from surface import pipein
def dial(s,key,pairs):
    for t,v in pairs:
        s[key]=float(v)
        s.keyframe_insert(data_path='["'+key+'"]',frame=T(t),group='光度与云场')
def fade(sock,pairs):
    for t,v in pairs:
        sock.default_value=v
        sock.keyframe_insert('default_value',frame=T(t))
    return sock
def value(g,x,y,name,pairs):return fade(g.node('Value',x,y,name).outputs[0],pairs)
def build(s,data):
    dial(s,'01  离子束功率',[(0,1),(6.35,1),(9,.79),(14.7,.67),(17,.63),(19,.6),(20.7,.5),(21.75,.42),(23,.282),(24.35,.251),(25.25,.244),(26,.213),(27.24,.184),(28.5,.161),(29.2,.188),(29.8,.63),(31.5,1),(34,1)])
    dial(s,'02  云层浓度',[(0,.89),(6.4,.89),(10,.76),(16,.668),(18.1,.56),(20,.39),(21.8,.28),(23.1,.147),(26.5,.128),(29,.25),(31,.62),(34,.9)])
    dial(s,'03  大气厚度',[(0,.932),(12,.99),(18,.846),(21,.751),(23.6,.545),(27,.568),(30,.757),(33,.845),(36,.8),(40,.81)])
    dial(s,'04  作业灯亮度',[(0,.968),(4.8,.982),(7.22,1.15),(12,1.37),(18,1.43),(22,1.43),(26,1.1),(33,1.2)])
    dial(s,'05  热端余辉',[(0,1),(17,.96),(21,.8),(23,.56),(24.5,.683),(26,.703),(27.5,.76),(28.75,.845),(32,.89)])
    for t,exp in [(0,-.29),(5.2,-.29),(8,-.15),(14,-.15),(17,-.14),(20,-.26),(22,-.436),(23.25,-.472),(25.4,-.736),(26.8,-.683),(28.7,-.635),(29.4,-.741),(30.5,-.229),(34,-.19),(41,-.165),(46,-.15)]:
        s.view_settings.exposure=exp
        s.view_settings.keyframe_insert('exposure',frame=T(t))
    # Smooth overlap with the long range exhaust boundary
    m=next(o for o in bpy.data.materials if o.name.startswith('V01'))
    f=Nodes(m.node_tree,False)
    f.g.nodes['离子温度'].inputs[1].default_value=7570
    f.g.nodes['离子温度'].inputs[2].default_value=10350
    z=f.g.nodes['绝对高度'].outputs[2];v=f.g.nodes['体发光 · 无表面'].inputs['Emission Strength']
    fall=f.rng(z,30500,53700,1.,0.,-885,1662,'超高空衰减')
    k=f.math('MULTIPLY',v.links[0].from_socket,fall,1420,-80,'近场光程')
    # The flare is strongest in the last stage of the throat. Keep surface temperature legible between streaks.
    k0=f.rng(z,8500,14000,3.45,1.,-280,1770,'核心膨胀')
    rn=f.g.nodes['单位半径'].outputs[0]
    cap=f.rng(rn,.32,.985,1.0,.13,65,1740,'低空径向约束')
    bright=f.math('MULTIPLY_ADD',cap,k0,403,1786,'蓝焰起点',False,.585)
    q=f.math('MULTIPLY',k,bright,1650,26,'喷注辉光')
    pipein(f.g,v,q)
    m=next(o for o in bpy.data.materials if o.name.startswith('V02'))
    f=Nodes(m.node_tree,False);n=f.g.nodes['辉光']
    n.inputs['Color'].default_value=(.19,.546,1.,1.)
    gl=s.compositing_node_group.nodes
    fade(gl['远场光晕'].inputs['Strength'],[(0,.216),(14,.218),(21,.177),(24,.097),(26,.086),(28,.139),(33,.269),(43,.31)])
    fade(gl['散射 · 泛光'].inputs['Strength'],[(0,.347),(14,.375),(21,.335),(24,.211),(26,.188),(28,.27),(33,.428),(43,.508)])
    s.frame_set(1)
    print('ATMOSPHERE',len(fc(s)),flush=True)

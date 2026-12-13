"""Five original views, one 16-second editorial scene. No external sims."""
import bpy,os,sys,math
from math import *
from pathlib import Path
import effects,stage,controls,roadset
from kit import *
from shoot import *
def curves(owner):
    if not owner.animation_data or not owner.animation_data.action:return []
    return [fc for la in owner.animation_data.action.layers for st in la.strips for bag in st.channelbags for fc in bag.fcurves]
def retime(owner,t0,t1,y_gain=1.,linear=False):
    if not owner.animation_data or not owner.animation_data.action:return
    original=owner.animation_data.action
    owner.animation_data.action=original.copy()
    for f in curves(owner):
        if len(f.keyframe_points)!=2:continue
        a,b=f.keyframe_points
        mean=(a.co.y+b.co.y)*.5
        a.co=(t0,mean+(a.co.y-mean)*y_gain)
        b.co=(t1,mean+(b.co.y-mean)*y_gain)
        if linear:a.interpolation=b.interpolation='LINEAR'
        f.update()
def power(s):
    a=MAT.get('beam')
    b=MAT.get('ionray')
    col=effects.glow(s.collection)
    col.name='07   短片   /   点火与喷流'
    label=controls.slider(s,'01  点火时序',1.,'按短片的五个镜头编排，数值联动离子束、辉丝和照明。')
    for tick,val in [(1,0.),(62,0.),(95,.002),(113,.007),(132,.034),(142,.06),(148,.105),(153,.242),(157,.57),(163,1.247),(174,.89),(193,1.078),(221,.984),(258,1.024),(329,1.),(384,1.)]:
        s[label]=val
        s.keyframe_insert('["'+label+'"]',frame=tick)
    for key,slot,port,loc,name in [('beam','功率 · 线性辐射',0,(1021,-117),'点火时序'),('ionray','辉光','Strength',(208,-246),'点火时序')]:
        mat=MAT[key]
        mat.name=('T01  ·  电离束 / 释能' if key=='beam' else 'T02  ·  细丝 / 释能')
        tree=mat.node_tree
        retime(tree,72.,414.,1.56,True)
        p=tree.nodes[slot].inputs[port]
        prev=p.links[0].from_socket
        tree.links.remove(p.links[0])
        n=tree.nodes.new('ShaderNodeMath')
        n.operation='MULTIPLY'
        n.label=n.name=name
        n.location=loc
        n.inputs[1].default_value=1.
        tree.links.new(prev,n.inputs[0])
        tree.links.new(n.outputs[0],p)
        controls.link(s,n.inputs[1],'default_value',label)
    for ob in col.objects:
        if ob.type=='LIGHT':controls.link(s,ob.data,'energy',label)
    MAT['beam']=a
    MAT['ionray']=b
    return col
def shots(s):
    col=coll('10   短片   /   五段镜头',s.collection)
    col.color_tag='COLOR_01'
    rail=Vector(polar(1,B[-1]))
    cross=Vector(polar(1,B[-1]+pi/2))
    def onbridge(x,y,h):return rail*x+cross*y+Vector((0,0,h))
    def approach(u):
        return onbridge(10915.-293.*u,-31.5+9.6*u,726.5+17.4*u),onbridge(3600.,45.-16.*u,1455+505.*u)
    def joints(u):
        return polar(9670.-550.*u,radians(38.3+9.8*u),7244+713.*u),polar(4020+100*u,radians(66.3+1.84*u),6070+140*u)
    def lightup(u):
        return polar(5560.+1198.*u,radians(87.+15.*u),16060-1495.*u),(0,0,7780+70*u)
    def burst(u):
        return polar(13990.+5290.*u,radians(48+10.*u),8950.+3570*u),(0,0,7068.+1260.*u)
    def aerial(u):
        k=u-.234*sin(tau*u)/tau
        return polar(45220-6260*k,radians(45.7+23.85*k),14100-7530*k),(0,0,4130.+615.*k)
    order=[('01  重载内桥',1,60,25.,approach),('02  液压转台',61,108,64.,joints),('03  点火阵列',109,156,47.,lightup),('04  喷流建立',157,216,45.,burst),('05  全景下降',217,384,36.5,aerial)]
    out=[]
    for title,first,last,lens,fn in order:
        location,target=fn(0.)
        c=cam(col,'T'+title,location,target,lens)
        c['镜头帧段']=str(first)+'–'+str(last)
        prev=None
        for tick in range(first-2,last+3):
            u=(tick-first)/(last-first)
            loc,tgt=fn(u)
            c.location=loc
            attitude=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y')
            prev=attitude.to_euler('XYZ',prev) if prev else attitude.to_euler('XYZ')
            c.rotation_euler=prev
            c.keyframe_insert('location',frame=tick)
            c.keyframe_insert('rotation_euler',frame=tick)
        roadset.interp_linear(c)
        s.timeline_markers.new('T'+title,frame=first).camera=c
        out.append(c)
    s.camera=out[0]
    return out
def make(source):
    s=bpy.data.scenes.new('03  /  点火短片  ·  16 秒')
    setup(s)
    s.render.fps=24
    s.frame_start=1
    s.frame_end=384
    s.unit_settings.system='METRIC'
    s.unit_settings.length_unit='METERS'
    s.unit_settings.scale_length=1.
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.image_settings.color_depth='8'
    s.render.image_settings.compression=19
    s.render.use_file_extension=True
    s.render.use_persistent_data=True
    s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.35
    s.render.use_sequencer=False
    s.render.filepath='//Sequence/S03_'
    s.world=source.world
    s.view_settings.look=source.view_settings.look
    s.view_settings.exposure=source.view_settings.exposure
    s.cycles.volume_biased=True
    s.cycles.volume_step_rate=2.42
    s.cycles.volume_max_steps=128
    s.cycles.volume_preview_step_rate=4.
    s.cycles.use_animated_seed=False
    s.cycles.seed=83
    s.cycles.sample_clamp_direct=32.
    s.cycles.samples=24
    s.cycles.adaptive_min_samples=8
    s.cycles.adaptive_threshold=.025
    s.cycles.max_bounces=3
    s.cycles.diffuse_bounces=1
    s.cycles.glossy_bounces=2
    src={c.name[:2]:c for c in source.collection.children}
    for i in range(1,7):s.collection.children.link(src['%02d'%i])
    bpy.context.window.scene=s
    power(s)
    air=coll('08   短片   /   雾与冷凝层',s.collection)
    air.color_tag='COLOR_06'
    for ob in src['08'].objects:
        if not ob.animation_data:air.objects.link(ob)
        else:
            o=ob.copy()
            o.name='T'+ob.name
            air.objects.link(o)
            retime(o,-35,405,1.84,True)
    s.collection.children.link(src['09'])
    cams=shots(s)
    grp=stage.grade(s,False)
    grp.name='短片  /  印片与光晕'
    for n in grp.nodes:
        if n.type=='R_LAYERS':n.scene=s
    s['放映说明']='1–384 帧 · 24 帧/秒。时间线内五个相机标记自动切换镜头。点火时序与场景 01 的喷流功率相互独立。'
    s['场景关系']='前六个模型集合与两个静帧场景共享。作业灯、热端、大气及云层联动场景 01 的美术控制。'
    for t,idx in [(1,0),(60,0),(61,1),(108,1),(109,2),(142,2),(156,2),(157,3),(216,3),(217,4),(384,4)]:
        s.frame_set(t)
        print('EDIT',t,s.camera.name,round(s['01  点火时序'],4),flush=True)
        assert s.camera==cams[idx]
    s.frame_set(1)
    if (work/'苏拉威西三号_点火.wav').is_file():
        edit=s.sequence_editor_create()
        stem=edit.strips.new_sound('苏拉威西三号  ·  风雪、引擎与点火','//苏拉威西三号_点火.wav',1,1)
        s.sync_mode='AUDIO_SYNC'
        s.use_audio=True
        print('AUDIO',stem.sound.name,stem.frame_final_duration,flush=True)
        # All lettering is geometry. Discard the construction fonts before packing.
        if not any(o.type=='FONT' for o in bpy.data.objects):
            for face in list(bpy.data.fonts):
                if face.filepath and face.filepath!='<builtin>':bpy.data.fonts.remove(face,do_unlink=True)
        bpy.ops.file.pack_all()
        assert stem.sound.packed_file
        stem.sound.filepath='//苏拉威西三号_点火.wav'
        stem.sound.name='S03 · 风雪及点火 / 48 kHz'
    bpy.context.window.scene=source
    source.frame_set(84)
    return s

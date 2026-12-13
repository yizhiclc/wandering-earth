import os,sys,math
from math import *
import bpy
from kit import *
def slider(s,label,v,desc,hi=2.0):
    s[label]=float(v)
    s.id_properties_ui(label).update(min=0.,max=hi,soft_min=0.,soft_max=hi,default=float(v),precision=2,description=desc)
    return label
def link(s,item,path,control,factor=None):
    if factor==None:factor=getattr(item,path)
    curve=item.driver_add(path)
    dr=curve.driver
    dr.type='SCRIPTED'
    v=dr.variables.new()
    v.name='amplitude'
    v.type='SINGLE_PROP'
    v.targets[0].id_type='SCENE'
    v.targets[0].id=s
    v.targets[0].data_path='["'+control+'"]'
    dr.expression='amplitude * %.11g'%factor
    assert dr.is_simple_expression
    return curve
def apply(s):
    jet=slider(s,'01  离子束功率',1,'喷流、细丝与弧光照明。设为 0 可查看喷管内部。')
    cl=slider(s,'02  云层浓度',1,'同时控制喷口冷凝云、山口低云与风吹雪。')
    air=slider(s,'03  大气厚度',1,'远景散射与消光。设为 0 可移除空气透视。')
    ind=slider(s,'04  作业灯亮度',1,'工作区、桥面与转台标记灯亮度。与检查场景共用灯具材质。',3.5)
    heat=slider(s,'05  热端余辉',1,'聚变井内壁热斑、分流脊与点火阵列。',2.5)
    def inserts(mat,nd,socket,loc,ctrl,title):
        tree=mat.node_tree
        inp=tree.nodes[nd].inputs[socket]
        orig=inp.links[0].from_socket
        tree.links.remove(inp.links[0])
        mult=tree.nodes.new('ShaderNodeMath')
        mult.operation='MULTIPLY'
        mult.label=title
        mult.name=title
        mult.location=loc
        mult.inputs[1].default_value=1
        tree.links.new(orig,mult.inputs[0])
        tree.links.new(mult.outputs[0],inp)
        link(s,mult.inputs[1],'default_value',ctrl)
    # The driver evaluates a unit multiplier. Microscopic optical coefficients
    # belong inside the shader, where they are not rounded down to zero.
    inserts(MAT['beam'],'功率 · 线性辐射',0,(1020,-122),jet,'束流功率')
    inserts(MAT['ionray'],'辉光','Strength',(214,-247),jet,'喷流总控')
    inserts(MAT['burn'],'烧蚀反应面','Emission Strength',(-133,608),heat,'热端总控')
    inserts(MAT['air'],'每米光学厚度',0,(-521,-145),air,'大气总控')
    for key in ['cond','lowdeck','highdeck','waist','front']:
        inserts(MAT[key],'遮蔽系数',0,(-694,409),cl,'凝结量')
    for key in ('lamp','amber','ice','cyan','window','dim','beacon','arc','arc_hot','arc_edge','tungsten','heated','paleled','orangepos','stoppos'):
        if key not in MAT:continue
        m=MAT[key]
        for n in m.node_tree.nodes:
            if n.type=='EMISSION':
                link(s,n.inputs['Strength'],'default_value',ind if key in ('lamp','amber','ice','cyan','window','dim','beacon','paleled','orangepos','stoppos') else heat)
    for co in s.collection.children:
        if co.name.startswith('07 '):
            for ob in co.all_objects:
                if ob.type=='LIGHT':link(s,ob.data,'energy',jet)
        if co.name.startswith('09 '):
            for co2 in co.children:
                for ob in co2.all_objects:
                    if ob.type=='LIGHT':link(s,ob.data,'energy',ind)
    s.frame_set(84)
    return jet,cl,air,ind,heat
def validate(s,controls):
    mm=MAT['beam'].node_tree.nodes['束流功率'].inputs[1]
    nominal=mm.default_value
    s[controls[0]]=0.
    s.update_tag()
    s.frame_set(12)
    print('JET-OFF',mm.default_value)
    assert abs(mm.default_value)<1e-8
    s[controls[0]]=1.
    s.update_tag()
    s.frame_set(84)
    assert abs(mm.default_value-nominal)<1e-6
    print('JET-ON',mm.default_value)
    bad=[]
    curves=0
    for tree in [ma.node_tree for ma in bpy.data.materials if ma.node_tree]+list(bpy.data.lights):
        if tree.animation_data:
            for d in tree.animation_data.drivers:
                curves+=1
                if not d.is_valid or not d.driver.is_valid:bad.append((tree.name,d.data_path))
    print('DRIVERS',curves,'BAD',bad,flush=True)
    assert not bad

"""Local pivots on a 6371 km sphere, single steering vector in the Earth-fixed scene.
The controller's Z points astern. The velocity of the ship is along its negative Z.
"""
from setupshot import *
from geodesy import UP,EARTH,R,unit
from surface import pipein
AZIMUTH=51.
PATH=[(0.,0.),(30.625,0.),(31.2,.24),(31.7,1.08),(32.3,3.257),(32.8,6.983),(33.3,12.56),(34.02,22.687),(34.815,31.26),(35.535,34.2),(36.7,34.94),(39.,35.1),(46.,35.2)]
def pivot_axis():
    a=radians(AZIMUTH)
    return Vector((sin(a),-cos(a),0.))
def gimbal(c):
    obj=bpy.data.objects.new('00   航向联控   /   +Z 喷流方向     −Z 航行方向',None)
    c.objects.link(obj)
    obj.empty_display_type='SINGLE_ARROW';obj.empty_display_size=94000.
    obj.location=(0,0,8444.)
    obj.show_in_front=True
    obj.rotation_mode='AXIS_ANGLE'
    obj['控制方式']='旋转此控制器，所有远景喷流围绕各自喷口摆动。+Z 为正后方，−Z 为行进方向。'
    for t,v in PATH:
        obj.rotation_axis_angle=(radians(v),*pivot_axis())
        obj.keyframe_insert('rotation_axis_angle',frame=T(t),group='等时变换 · 地固坐标')
    for f in fc(obj):
        for key in f.keyframe_points:
            key.interpolation='BEZIER';key.handle_left_type='AUTO_CLAMPED';key.handle_right_type='AUTO_CLAMPED'
    return obj
def geometry(obj):
    gr=bpy.data.node_groups.new('航向联控 / 球面喷口分轴转向','GeometryNodeTree')
    for k in ('INPUT','OUTPUT'):gr.interface.new_socket(name='Geometry',in_out=k,socket_type='NodeSocketGeometry')
    g=Nodes(gr)
    initial=g.node('NodeGroupInput',-1734,1314,'全部光柱').outputs[0]
    point=g.node('GeometryNodeInputPosition',-1870,762,'当前顶点').outputs[0]
    throat=g.node('GeometryNodeInputNamedAttribute',-1870,477,'球铰中心',{'Name':'throat'},data_type='FLOAT_VECTOR').outputs['Attribute']
    lever=g.vec('SUBTRACT',point,throat,-1546,741,'以本站为轴心')
    obj_rot=g.node('GeometryNodeObjectInfo',-1728,98,'航向联控器',{'Object':obj},transform_space='ORIGINAL').outputs['Rotation']
    def rotate(vec,x,y,title):
        rot=g.g.nodes.new('FunctionNodeRotateVector');rot.name=rot.label=title;rot.location=(x,y)
        pipein(gr,rot.inputs['Vector'],vec);pipein(gr,rot.inputs['Rotation'],obj_rot)
        return rot.outputs[0]
    spun=rotate(lever,-1204,764,'各机偏转')
    aft=rotate((0.,0.,1.),-1216,267,'正后方 · 公用推力轴')
    out=g.vec('ADD',spun,throat,-879,983,'回到地球坐标')
    geo=g.node('GeometryNodeSetPosition',-477,1180,'绕各自喷口旋转',{'Geometry':initial,'Position':out}).outputs[0]
    # Never send a plume toward solid Earth. Fall to idle as its gimbal approaches the horizon.
    n=g.vec('ADD',throat,(0.,0.,R),-1216,-255,'相对地心')
    up=g.node('VectorMath',-906,-218,'当地天顶',{0:n},operation='NORMALIZE').outputs[0]
    zen=g.vec('DOT_PRODUCT',up,aft,-687,25,'指向余量')
    gate=g.rng(zen,.126,.333,0.,1.,-424,37,'越过地平线停机')
    flux=g.node('GeometryNodeInputNamedAttribute',-433,-320,'额定能量',{'Name':'radiance'},data_type='FLOAT').outputs['Attribute']
    enabled=g.math('MULTIPLY',flux,gate,-132,217,'有效出力')
    geo=g.node('GeometryNodeStoreNamedAttribute',-99,1111,'写入喷流方向',{'Geometry':geo,'Name':'astern','Value':aft},data_type='FLOAT_VECTOR',domain='POINT').outputs[0]
    geo=g.node('GeometryNodeStoreNamedAttribute',251,1055,'写入出力',{'Geometry':geo,'Name':'steered','Value':enabled},data_type='FLOAT',domain='POINT').outputs[0]
    g.node('NodeGroupOutput',575,1029,'机阵',{'Geometry':geo})
    return gr
def mount(ob,pts,gr):
    a=ob.data.attributes.new('throat','FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',np.ascontiguousarray(pts,dtype='f').ravel())
    mod=ob.modifiers.new('地表机阵  /  统一航向','NODES');mod.node_group=gr
    ob.data.update()


def hero(s,ctrl):
    # The 0–54.5 km ion column and the 24.5–1130 km shaft meet in the same frame.
    import joint
    head=joint.movinghead(s,ctrl)
    gas=next(c for c in s.collection.children if c.name.startswith('07'))
    for o in gas.all_objects:
        if o.parent:continue
        if o.type=='MESH':
            assert o.location.length<.001 and (o.scale-Vector((1.,1.,1.))).length<1e-6
        o.parent=head
        o.matrix_parent_inverse=Matrix.Translation((0.,0.,-8444.))
    for tag,world in [('beam','行星坐标'),('ionray','世界坐标')]:
        m=next(e for e in bpy.data.materials if e.name.startswith('V01' if tag=='beam' else 'V02'))
        f=Nodes(m.node_tree,False)
        origin=f.g.nodes[world]
        local=f.node('TexCoord',origin.location.x,origin.location.y,'联控喷口 · 本地坐标').outputs['Object']
        for link in list(origin.outputs['Position'].links):
            pipein(f.g,link.to_socket,local)
        f.g.nodes.remove(origin)
    print('PRIMARY LAUNCH COLUMN STEERED',len(gas.all_objects),flush=True)

"""Blender-native axial carrier and articulated expansion joint. No runtime scripts are required."""
from setupshot import *
from surface import pipein
from breach import hide_until
def movinghead(s,control):
    crown=next(c for c in s.collection.children if c.name.startswith('01'))
    c=coll('07  /  转向 · 磁悬浮升降座与柔性环',crown)
    top=bpy.data.objects.new('01   俯仰补偿 · 浮动喷口',None);c.objects.link(top)
    top.parent=control;top.location=(0.,0.,0.)
    top.empty_display_type='CIRCLE';top.empty_display_size=2750.
    top['运动']='由合力方向控制。沿喷流轴前移，给下侧瓣留出净空。'
    ang=top.driver_add('location',2).driver
    ang.type='SCRIPTED'
    v=ang.variables.new();v.name='a';v.type='SINGLE_PROP'
    v.targets[0].id=control;v.targets[0].data_path='rotation_axis_angle[0]'
    ang.expression='(3336*sin(min(abs(a),.77))-1520*(1-cos(min(abs(a),.77))))/cos(min(abs(a),.77))'
    assert ang.is_simple_expression
    def attach(o):
        assert not o.parent
        o.parent=top
        o.matrix_parent_inverse=Matrix.Translation((0.,0.,-8444.))
    groups=[child for child in crown.children if child.name.startswith(('04  /','05  /','06  /'))]
    headpieces=[]
    parts={}
    for child in groups:
        for o in list(child.all_objects):
            if o.type!='MESH':continue
            if child.name.startswith('06'):
                me=o.data
                if me not in parts:parts[me]=isolate(me)
                lower,upper=parts[me]
                if not upper:continue
                if lower:
                    o.data=lower
                    sibling=o.copy();sibling.name=o.name+'   /   随动'
                    sibling.data=upper
                    child.objects.link(sibling)
                    o=sibling
            headpieces.append(o)
            attach(o)
    for ob in next(k for k in s.collection.children if k.name.startswith('09')).all_objects:
        if ob.type!='LIGHT' or ob.parent or ob.type=='SUN':continue
        r=math.hypot(ob.location.x,ob.location.y)
        if r<3210 and 6950<ob.location.z<8650:attach(ob)
    joint(c,top)
    print('GIMBAL HEAD',len(headpieces),len(top.children),flush=True)
    return top
def joint(c,top):
    # A flexible metal seal and fourteen travelling guides. For each point, the two material coordinates
    # are rest position and the local contact point on the underside of the moving carrier.
    b=Batch()
    tip=[];weight=[]
    def connect(rbase,rhead,lo,hi,n,angle0,angle1,layers,keys):
        vv=[];ff=[];m=[]
        for j,(t,relief) in enumerate(layers):
            for k in range(n+1):
                a=angle0+k*(angle1-angle0)/n
                ri=rbase+relief;rt=rhead+relief
                p0=np.array([ri*cos(a),ri*sin(a),lo])
                p1=np.array([rt*cos(a),rt*sin(a),hi])
                vv.append((1.-t)*p0+t*p1)
                weight.append(t)
                tip.append(p1-np.array([0.,0.,8444.]))
            if not j:continue
            i=(j-1)*(n+1)
            for k in range(n):
                ff.append((i+k,i+k+1,i+k+n+2,i+k+n+1));m.append(keys[(j-1)%len(keys)])
        b.mesh(vv,ff,m)
    # Metallic bellows.
    layers=[(.0,-52.)]
    for k in range(14):layers.extend([((k+.18)/14.,38.),((k+.72)/14.,36.),((k+1.)/14.,-52.)])
    connect(2503.,2462.,6702.,7126.,224,0.,tau,layers,['hull','steel','dark'])
    # Splined liner facing into the mechanism.
    connect(2262.,2238.,6718.,6977.,168,0.,tau,[(0.,-.6),(1.,-.4)],['dark'])
    for j in range(14):
        a=(j+.5)*tau/14
        # Concentric trunnion guides, a central runner and two rails.
        connect(2709.,2638.,6790.,6895.,16,a-.126,a+.126,[(0.,14.),(.26,14.),(.27,28.),(.292,28.),(.30,-11.),(.73,-11.),(.74,22.),(.78,22.),(.788,7.),(1.,7.)],['slate','dark','ochre','dark','steel','hull','ochre','dark','slate'])
        for sign in (-1,1):
            ang=a+sign*.11
            connect(2732.,2648.,6764.,6910.,3,ang-.0124,ang+.0124,[(0.,5.),(.243,5.),(.246,14.),(.438,14.),(.443,18.),(.767,18.),(.774,10.),(1.,10.)],['hull','dark','slate','dark','silver','dark','steel'])
    rams(b,tip,weight)
    ob=b.finish('02   偏转补偿环  /  十四联导轨与环形柔性衬里',c)
    me=ob.data
    assert len(me.vertices)==len(weight)
    at=me.attributes.new('balljoint','FLOAT_VECTOR','POINT')
    at.data.foreach_set('vector',np.ascontiguousarray(tip,dtype='f').ravel())
    a=me.attributes.new('reach','FLOAT','POINT')
    a.data.foreach_set('value',np.array(weight,dtype='f'))
    gr=bpy.data.node_groups.new('联动补偿环  /  地面支座与矢量喷口的柔性连接','GeometryNodeTree')
    for k in ('INPUT','OUTPUT'):gr.interface.new_socket(name='Geometry',in_out=k,socket_type='NodeSocketGeometry')
    g=Nodes(gr)
    start=g.node('NodeGroupInput',-1809,1108,'补偿环').outputs[0]
    arm=g.node('GeometryNodeInputNamedAttribute',-1790,637,'上支点',{'Name':'balljoint'},data_type='FLOAT_VECTOR').outputs[0]
    h=g.node('GeometryNodeInputNamedAttribute',-886,116,'进度',{'Name':'reach'},data_type='FLOAT').outputs[0]
    info=g.node('GeometryNodeObjectInfo',-1776,332,'偏转目标',{'Object':top},transform_space='ORIGINAL').outputs
    node=gr.nodes.new('FunctionNodeRotateVector');node.label='对准上环';node.location=(-1438,588)
    pipein(gr,node.inputs['Vector'],arm);pipein(gr,node.inputs['Rotation'],info['Rotation'])
    true=g.vec('ADD',node.outputs[0],info['Location'],-1211,588,'偏转')
    rest=g.vec('ADD',arm,(0.,0.,8444.),-1303,954,'原位')
    disp=g.vec('SUBTRACT',true,rest,-830,681,'行程')
    offset=g.vec('SCALE',disp,h,-554,700,'上下支点间插值')
    end=g.node('GeometryNodeSetPosition',-260,979,'展开波纹环',{'Geometry':start,'Offset':offset}).outputs[0]
    g.node('NodeGroupOutput',53,946,'补偿机构',{'Geometry':end})
    mod=ob.modifiers.new('喷口联动  /  伸展行程','NODES');mod.node_group=gr
    hide_until(ob,30.58)


def isolate(me):
    # A service harness combines the lower bearing and the upper yoke in one mesh.
    # Preserve every loose part, and attach each component to the correct link in the chain.
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:v.tag=False
    moving=set()
    for v in bm.verts:
        if v.tag:continue
        group=[v];v.tag=True
        for w in group:
            for edge in w.link_edges:
                u=edge.other_vert(w)
                if not u.tag:u.tag=True;group.append(u)
        low=min(q.co.z for q in group);high=max(q.co.z for q in group)
        if (high+low)*.5>6887 or (low>6810 and high>6913):
            moving.update(q.index for q in group)
    bm.free()
    if not moving:return me,None
    if len(moving)==len(me.vertices):return None,me
    parts=[]
    for upper in [False,True]:
        out=me.copy();out.name=me.name+(' / 随动' if upper else ' / 固定')
        bm=bmesh.new();bm.from_mesh(out);bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.index in moving)!=upper],context='VERTS')
        bm.to_mesh(out);out.update();bm.free()
        parts.append(out)
    assert sum(len(q.polygons) for q in parts)==len(me.polygons)
    return parts
def rams(b,tip,weight):
    def piston(a,rc,offset,r,lo,hi,profile):
        ring=14;vv=[];fs=[];m=[]
        for j,(t,d,k) in enumerate(profile):
            for side in range(ring):
                phi=side*tau/ring
                x=rc+cos(phi)*d*r;y=offset+sin(phi)*d*r
                def pt(x,y,z):return np.array([x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z])
                p0=pt(x,y,lo);p1=pt(x-75.,y*.925,hi)
                vv.append(p0*(1.-t)+p1*t)
                tip.append(p1-[0,0,8444.]);weight.append(t)
            if j==0:continue
            l=(j-1)*ring
            for i in range(ring):
                v=l+(i+1)%ring
                fs.append((l+i,v,v+ring,l+i+ring));m.append(k)
        b.mesh(vv,fs,m)
    chrome=[(.0,1.43,'dark'),(.097,1.43,'hull'),(.107,1.56,'steel'),(.126,1.56,'silver'),(.134,1.19,'dark'),(.347,1.19,'machine'),(.36,1.31,'pale'),(.391,1.31,'dark'),(.401,.98,'pale'),(.408,.95,'dark'),(.461,.95,'steel'),(.476,.83,'dark'),(.785,.83,'silver'),(.802,1.19,'black'),(.825,1.19,'steel'),(.829,1.19,'ochre'),(.84,1.11,'black'),(.965,1.11,'hull'),(.98,1.38,'silver'),(1.,1.38,'dark')]
    line=[(.0,1.02,'dark'),(.265,1.02,'steel'),(.292,1.33,'dark'),(.299,1.4,'ochre'),(.31,.8,'dark'),(.689,.8,'silver'),(.691,1.4,'black'),(.717,1.4,'steel'),(.722,1.,'dark'),(1.,1.,'steel')]
    for j in range(14):
        a=(j+.5)*tau/14
        piston(a,2786.,0.,94.,6722.,6953.,chrome)
        for sign in (-1,1):
            piston(a,2762.,sign*163.,26.,6718.,6967.,line)
            piston(a,2717.,sign*388.,40.,6750.,6937.,line)
            piston(a,2621.,sign*494.,68.,6723.,6949.,chrome)

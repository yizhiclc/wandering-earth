"""Close approach to the engine. Detail on the seventh bridge only.
All vehicle dimensions in metres. Local +X in the vehicle is forward."""
import bpy,os,random,math,numpy as np
from math import *
from kit import *
from surface import material,emit,Nodes
from shoot import light,aim
import dam
def runway():
    m,f=material('rway','R01  ·  冰封路基 / 压实车辙',(.09,.109,.122))
    p=f.node('TexCoord',-2650,448,'桥面坐标').outputs['Object']
    e=f.node('SeparateXYZ',-2410,707,'纵横位置',{0:p}).outputs
    y=f.math('ABSOLUTE',e[1],None,-2155,819,'车道')
    uv=f.vec('MULTIPLY',p,(.015,.167,.035),-2334,-214,'纵拉')
    a=f.noise(uv,1.,5.36,.604,-2030,145,'被轮胎压实的雪',.272)
    b=f.noise(p,.064,6,.63,-2030,-363,'融雪',.51)
    c=f.noise(p,1.6,4,.63,-2024,-768,'碎石')
    d=f.noise(p,9.,3,.63,-2024,-1163,'砂砾')
    wind=f.rng(a,.35,.65,-.97,.97,-1757,291,'偏航')
    yy=f.math('ADD',y,wind,-1503,818)
    off=f.math('SUBTRACT',yy,3.,-1301,826)
    lane=f.math('FLOORED_MODULO',off,23.,-1109,846,'三车道')
    axis=f.math('SUBTRACT',lane,11.5,-903,843)
    lane0=f.math('ABSOLUTE',axis,None,-700,876,'与中线距离')
    tracks=f.math('SUBTRACT',lane0,5.1,-485,921)
    tracks=f.math('ABSOLUTE',tracks,None,-284,949,'轮迹')
    wear=f.rng(tracks,.75,3.84,0.,1.,-58,927,'履压')
    edge=f.rng(y,63.,77.,0.,.49,-1492,1230,'挡墙')
    mid=f.rng(y,2.,8.,.5,0.,-1505,1480,'分隔线')
    fr=f.math('MAXIMUM',edge,mid,-1262,1322)
    fr=f.math('MULTIPLY_ADD',wear,.193,173,1028,'磨损量',False,fr)
    chips=f.math('MULTIPLY_ADD',c,.196,-1238,-117,'雪粒',False,a)
    chips=f.math('MULTIPLY_ADD',b,.65,-986,-132,'雪层',False,chips)
    snow=f.math('ADD',chips,fr,382,315,'积雪厚度')
    snow=f.rng(snow,1.227,1.51,0,.94,606,318,'寒霜')
    base=f.ramp(c,[(.24,(.011,.013,.014)),(.44,(.024,.026,.027)),(.64,(.053,.056,.06)),(.783,(.19,.189,.176))],-1172,-594,'骨料')
    grit=f.rng(a,.3,.76,.58,1.6,-696,-241,'沥青条纹')
    carr=f.mix('MULTIPLY',1.,base,grit,-155,-142,'裂纹')
    colored=f.mix('MIX',snow,carr,(.524,.595,.671),851,394,'凝结')
    glaze=f.rng(b,.32,.61,.45,.16,-540,65,'冰膜')
    glaze=f.math('MULTIPLY_ADD',wear,.17,417,737,'胎压',False,glaze)
    rou=f.math('MULTIPLY_ADD',snow,.4,879,805,'结晶',True,glaze)
    bump0=f.math('MULTIPLY_ADD',d,.29,-823,-850,'风化',False,c)
    bump0=f.math('MULTIPLY_ADD',snow,1.12,860,-537,'雪皮',False,bump0)
    bump=f.node('Bump',1111,-418,'砂砾与冰膜',{'Strength':.484,'Distance':.145,'Height':bump0,'Filter Width':.51})
    pr=f.node('BsdfPrincipled',1383,459,'冰冻路面',{'Base Color':colored,'Roughness':rou,'Metallic':.093,'Specular IOR Level':.54,'Normal':bump.outputs[0]})
    f.output(pr.outputs[0],1672,469)
    return m
def tires():
    for label,key,col,rough,st,me in [
        ('轮胎 · 冰雪防滑纹','rubber',(.015,.017,.018),.65,.21,.02),
        ('玄武岩 · 原料碎矿','ore',(.038,.045,.052),.727,.37,.072),
        ('除雪层 · 路肩','drift',(.498,.562,.618),.712,.62,.008),
        ('车灯 · 护目玻璃','windshield',(.019,.043,.069),.11,.055,.391)]:
        m,f=material(key,'R  ·  '+label,col)
        p=f.node('TexCoord',-1370,266,'局部空间').outputs['Object']
        fleck=f.noise(p,1.7 if key!='drift' else .58,6.1,.69,-1010,201,'表面风化',.32)
        ratio=f.rng(fleck,.23,.72,.37 if key!='drift' else .64,1.64 if key!='drift' else 1.16,-736,284,'颗粒')
        hue=f.mix('MULTIPLY',1.,col,ratio,-402,412,'基底')
        gritty=f.noise(p,8.35 if key!='drift' else 4.55,3.5,.614,-991,-308,'粉尘')
        dh=f.math('MULTIPLY_ADD',gritty,.19,-538,-263,'表层',False,fleck)
        bn=f.node('Bump',-186,-63,'砂砾',{'Strength':st,'Distance':.22 if key!='windshield' else .012,'Height':dh})
        pr=f.node('BsdfPrincipled',119,412,'表面',{'Base Color':hue,'Metallic':me,'Roughness':rough,'Normal':bn.outputs[0]})
        f.output(pr.outputs[0],430,425)
    emit('paleled','R  ·  车灯 / 防雾氙灯',(.776,.88,1.),24)
    emit('orangepos','R  ·  轮廓灯 / 琥珀',(1.,.172,.024),6.7)
    emit('stoppos','R  ·  轮廓灯 / 尾灯',(1.,.012,.004),7.7)
def axle_mesh(group):
    # Linked pair of three-piece hubs. Tire radius including lugs is 2.40 m.
    w=Batch()
    w.pipe((0,-5.9,0),(0,5.9,0),.39,'dark',12)
    for side in [-1,1]:
        def disc(y0,y1,r,m,rb=None,n=20):
            w.pipe((0,y0*side,0),(0,y1*side,0),r,m,n,rb)
        disc(3.776,4.045,2.04,'rubber',2.303)
        disc(4.039,6.197,2.303,'rubber')
        disc(6.189,6.432,2.303,'rubber',2.129)
        disc(6.41,6.45,1.778,'black')
        disc(6.44,6.52,1.44,'steel')
        disc(6.517,6.565,1.23,'dark')
        disc(6.558,6.62,.97,'hull',.76)
        disc(6.611,6.744,.625,'black',.567,12)
        disc(6.737,6.77,.463,'red',None,8)
        for i in range(20):
            a=tau*i/20
            w.box((2.306*cos(a),side*5.15,2.306*sin(a)),(.188,2.28,.42),'rubber',ry=-a,rx=.13*(-1 if i%2 else 1))
            if i%2==0:
                w.pipe((1.101*cos(a),6.54*side,1.101*sin(a)),(1.101*cos(a),6.642*side,1.101*sin(a)),.098,'silver',6)
    return w.finish('转向轴 · 链接轮组',group)
def vehicle(group,clr,heavy,seed):
    b=Batch()
    rng=random.Random(seed)
    def box(x,y,z,a,w,h,m,cut=0,ry=0.,rz=0.,rx=0.):
        b.box((x,y,z),(a,w,h),m,cut=cut,ry=ry,rz=rz,rx=rx)
    # Cast steel frame, side tanks & ladder rails.
    box(-.21,0,3.73,42.7,7.78,2.67,'dark',.87)
    box(-.655,0,5.12,43.63,10.15,.95,'hull',.62)
    for t in [-1,1]:
        box(-.41,t*3.914,3.46,41.99,.46,1.54,'steel')
        for c in (-11.4,10.61):
            box(c,5.33*t,5.082,16.69,3.321,.604,clr,.38)
            box(c,6.94*t,5.231,15.962,.228,.352,'ochre')
            for xx in [-7.32,-5.6,0.,5.6,7.32]:
                box(c+xx,6.995*t,5.251,.528,.239,.162,'orangepos')
            for xx in [-8.389,8.389]:
                box(c+xx,5.293*t,3.69,.359,2.928,2.652,'rubber',.092)
                box(c+xx,6.675*t,4.18,.185,.231,.613,'pale')
        box(-.445,t*5.109,3.83,3.815,3.26,2.507,'hull',.25)
        box(-.444,t*6.702,3.82,3.52,.28,1.974,'dark')
        for j in range(5):box(-.44,t*6.868,3.24+j*.29,3.29,.154,.13,'steel')
        for xx in (-1.,.9):
            box(xx,6.952*t,3.82,.16,.18,1.792,'silver')
        b.pipe((-15.55,t*5.213,5.98),(7.45,t*5.213,5.98),.535,'black',10)
        for j in range(8):
            xx=-14+j*2.868
            b.pipe((xx,t*5.213,5.98),(xx+.21,t*5.213,5.98),.625,'steel',8)
        b.pipe((5.18,t*4.513,5.261),(1.623,t*4.513,8.431),.839,'dark',12)
        box(-3.45,t*4.106,6.183,33.24,.63,1.35,'steel')
    # Automotive bodywork and split windscreens.
    box(15.725,0,6.23,11.41,11.55,1.71,clr,.698)
    box(16.366,0,8.92,10.47,11.32,4.16,clr,.752)
    box(17.431,0,9.619,8.944,11.579,2.232,'windshield',.81)
    box(16.533,0,10.975,11.249,11.776,.784,'white',.726)
    box(16.833,0,11.385,10.573,10.975,.179,'drift',.796)
    box(22.052,0,7.599,1.25,9.823,1.754,'steel',.36)
    box(22.617,0,7.366,.427,7.325,1.77,'void')
    for j in range(6):box(22.91,0,6.69+.272*j,.217,7.234,.102,'steel')
    box(22.698,0,8.41,.38,9.414,.248,'ivory')
    box(22.242,0,5.199,2.795,12.395,2.417,'black',.464)
    box(23.487,0,5.039,.586,9.235,1.817,'hull')
    box(23.82,0,4.726,.352,7.112,.849,'dark')
    box(23.986,0,5.681,.226,3.019,.328,'pale')
    box(22.125,0,3.418,2.11,9.241,1.23,'steel',.66)
    box(16.406,0,11.866,3.576,7.855,1.235,'slate',.466)
    for j in range(14):box(16.45,(j-6.5)*.475,12.49,3.17,.267,.097,'black')
    for j in [-1,0,1]:box(21.907,4.717*j,9.685,.407,.31,2.34,'dark')
    box(21.927,0,10.874,.472,10.572,.268,'black')
    box(22.173,0,11.32,.435,10.334,.312,clr)
    box(11.952,0,11.853,.834,9.29,1.214,'dark',.3)
    for j in range(6):box(12.33,1.215*(j-2.5),12.19,.4,.93,.47,'lamp')
    for s in [-1,1]:
        box(20.188,4.774*s,11.59,2.483,1.068,.368,'dark',.332)
        box(20.611,4.774*s,11.943,1.09,.941,.453,'orangepos',.278)
        for k in range(2):
            b.beam((21.993,s*(.565+2.19*k),8.546),(21.993,s*(1.268+2.19*k),9.94),.095,.077,'steel')
            b.beam((22.071,s*(1.268+2.19*k),9.179),(22.071,s*(1.268+2.19*k),10.358),.074,.098,'black')
        # Radiator stacks and rear lift vents behind the cabin.
        box(10.232,4.596*s,8.694,2.169,2.12,6.024,'black',.216)
        b.pipe((10.11,s*4.598,9.353),(10.11,s*4.598,13.389),.691,'steel',12)
        b.pipe((10.11,s*4.598,13.243),(10.11,s*4.598,13.627),.723,'dark',12)
        for k in range(7):box(10.284,5.64*s,7.46+.52*k,2.236,.225,.26,'hull')
        for k in [-1,1]:
            box(13.952+4.807*(k+1)/2,s*5.816,9.61,.348,.322,2.42,'steel')
        box(17.47,s*5.721,8.056,7.061,.54,.968,clr)
        box(16.46,s*5.949,7.938,3.864,.221,.135,'white')
        for k in range(5):
            box(12.416,s*6.208,6.075+k*.603,1.72,1.048,.132,'steel')
        for f in [-1,1]:b.pipe((12.416+.866*f,s*6.62,5.309),(12.416+.866*f,s*6.62,10.136),.096,'silver',7)
        b.tube([(12.416,s*5.67,9.232),(12.416,s*6.62,9.232),(12.416,s*6.62,10.228),(13.283,s*6.62,10.136)],.124,'steel',7)
        b.tube([(20.138,s*5.315,10.847),(20.138,s*6.276,11.247),(20.138,s*7.262,11.247),(20.138,s*7.262,9.364)],.126,'silver',8)
        box(20.126,s*7.268,9.549,.855,.717,1.99,'black',.153)
        box(19.727,s*7.268,9.51,.142,.55,1.61,'chrome')
        for k in [-1,1]:
            box(23.413,s*(5.405+.331*k),5.327,.678,.55,1.128,'rubber')
            box(23.818,s*(5.405+.331*k),5.253,.139,.431,.757,'paleled')
        box(22.13,s*4.515,7.241,1.416,2.016,2.30,'dark',.356)
        box(22.881,s*4.544,7.782,.425,1.87,.311,'paleled')
        box(22.912,s*4.443,6.958,.382,1.484,.643,'paleled')
        box(22.865,s*5.457,7.094,.331,.289,.897,'orangepos')
        for h in [3.17,3.655]:box(23.178,s*3.179,h,.358,1.454,.276,'ochre')
        for j in range(6):box(23.778,s*(1.463+.496*j),5.704,.168,.227,.52,'yellow' if j%2 else 'black',rx=.45*s)

    # Insulated dump body with raised rear gate and independent upper bulkheads.
    def hull(x0,x1,y0,y1,z0,z1,m):
        v=[]
        for x,y,z in ((x0,y0,z0),(x1,y1,z1)):
            a,d=x
            v.extend([(a,-y,z),(d,-y,z),(d,y,z),(a,y,z)])
        b.mesh(v,cap_faces(4),m)
    hull((-18.4,6.068),(-22.,8.38),5.313,6.452,6.311,12.55,'slate' if heavy else clr)
    box(-6.684,0,12.557,30.089,12.111,.282,'void',.41)
    for s in [-1,1]:
        box(-6.99,s*6.373,12.683,31.921,.947,1.112,clr,.312)
        box(-6.99,s*6.415,13.293,31.923,.906,.195,'drift',.265)
        box(-6.75,s*6.003,9.769,26.461,.64,4.361,'hull',.1,rx=-.19*s)
        for xx in (-18.64,-14.32,-10,-5.68,-1.36,2.96,6.361):
            b.beam((xx+.735,5.59*s,7.032),(xx,6.658*s,12.556),.609,.75,clr)
        for j in range(10):
            box(7.805-j*3.328,s*6.851,12.648,1.36,.096,.213,'ivory' if j%2 else 'red')
        for k in range(3):box(5.449-k*1.434,s*6.407,10.253,.72,.21,3.568,'yellow',ry=-.43)
        b.pipe((-20.864,5.37*s,7.433),(-20.864,6.892*s,7.433),.851,'dark',12)
        b.pipe((-20.864,6.795*s,7.433),(-20.864,7.071*s,7.433),.648,'hull',12)
        b.pipe((-20.864,6.981*s,7.433),(-20.864,7.239*s,7.433),.337,'silver',8)
    box(8.337,0,12.582,.816,13.11,2.243,clr,.177)
    box(-22.412,0,12.661,1.193,13.285,1.12,clr,.152)
    box(-20.877,0,9.924,.917,11.908,6.296,'dark',.306,ry=-.42)
    for j in range(6):
        v=j*2.127-5.3175
        b.beam((-19.863,v,6.931),(-22.749,v,12.718),.572,.94,clr)
    for z in [7.543,10.257,11.971]:
        box(-20.39-(z-7.0)*.46,0,z,.544,12.228,.417,'steel')
    box(-21.807,0,5.75,1.623,13.361,1.92,'black',.27)
    box(-22.426,0,5.976,.782,6.741,1.326,'steel')
    box(-22.913,0,5.88,.428,3.452,.898,'yellow')
    for j in range(7):
        box(-23.11,.44*(j-3),5.91,.123,.207,.786,'black',rx=-.415)
    for s in [-1,1]:
        for k in range(3):
            box(-22.644,s*(3.814+k*.936),5.623,.21,.689,.831,'stoppos' if k!=2 else 'orangepos')
        box(-22.738,s*4.782,6.334,.252,2.916,.212,'stoppos')
        box(-20.683,s*4.842,3.484,.472,3.,3.123,'rubber')
        box(-20.949,s*4.842,3.025,.296,2.824,.265,'white')
        box(-23.055,s*5.616,12.758,.338,1.387,.328,'stoppos')
        for j in range(5):box(-22.806,s*(.674+j*.87),12.551,.437,.387,.463,'white' if j%2==0 else 'red')
    if heavy:
        # A naturally graded pile with fractured low-poly stones tucked into it.
        box(-6.596,0,12.784,28.746,11.152,.732,'ore',.754)
        for _ in range(120):
            u,v=rng.uniform(-.92,.92),rng.uniform(-.9,.9)
            x=-6.592+14.269*u
            y=v*5.701
            r=rng.uniform(.48,1.678)
            h=13.29+1.81*(1-u*u)*(1-v*v)*rng.uniform(.23,1.23)
            bot=12.742
            n=rng.randrange(4,7)
            rot=rng.random()*pi
            p=[(x+r*cos(tau*i/n+rot),y+.8*r*sin(tau*i/n+rot),bot) for i in range(n)]
            for k in range(n):
                ang=tau*k/n+rot
                p.append((x+.56*r*cos(ang),y+.46*r*sin(ang),h+rng.uniform(-.28,.23)))
            p.append((x+.16,y+.143,h+r*.36))
            b.mesh(p,swept_faces(n)+[tuple(reversed(range(n)))]+[(n+k,n+(k+1)%n,n*2) for k in range(n)],rng.choice(['ore','ore','ore','void','rubber','dark']))
    ob=b.finish('地勤 · 六轴运载车',group)
    return ob
def truck_positions():
    rng=random.Random(517)
    for j,(x,lane,count) in enumerate(((3060,-37,3),(3920,15,2),(5190,37,3),(6740,-14,2),
                          (7110,60,4),(9730,15,2),(10370,-60,5),(12160,-14,3),
                          (14580,37,4),(15280,-37,2))):
        for k in range(count):yield x+88*k+rng.uniform(-7,7),lane,700.02,0. if lane<0 else pi,rng.choice(('ochre','ochre','hull','red','white'))
def swap(o,mock,tail):
    import bmesh
    # Verify the original coordinates, then substitute the local detailed rig.
    old=o.data
    a=len(old.vertices)-tail-len(mock.v)
    b=a+len(mock.v)
    original=np.empty((len(old.vertices),3),dtype=np.float32)
    old.vertices.foreach_get('co',original.ravel())
    err=np.max(np.abs(original[a:b]-np.array(mock.v)))
    print('Vehicle match',o.name,len(mock.v),err,flush=True)
    assert err<.005
    m=bmesh.new()
    m.from_mesh(old)
    m.verts.ensure_lookup_table()
    cut=[m.verts[i] for i in range(a,b)]
    bmesh.ops.delete(m,geom=cut,context='VERTS')
    o.data=old.copy()
    m.to_mesh(o.data)
    m.free()
    o.data.update()
def interp_linear(ob):
    ac=ob.animation_data.action
    for layer in ac.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for p in curve.keyframe_points:p.interpolation='LINEAR'
def snowplow(col,root):
    bm=Batch()
    ice=Batch()
    edge=Batch()
    rng=random.Random(20203)
    for sgn in [-1,1]:
        for d in [1.21,81.41]:
            if d>3:inv=-1
            else:inv=1
            for u,v in [(2842,4285),(4660,15547)]:
                k=0
                x=u
                while x<=v-2:
                    length=min(v-x,rng.uniform(11.2,267.))
                    ht=rng.uniform(.31,1.12) if d<3 else rng.uniform(.9,2.59)
                    wd=ht*rng.uniform(2.,5.2)
                    hsteps=int(length/5.4)+2
                    points=[]
                    n=6
                    for j in range(hsteps+1):
                        t=j/hsteps
                        xpos=x+length*t
                        lip=.2+.8*pow(abs(sin(pi*t)),.463)
                        hi=ht*lip*rng.uniform(.817,1.183)
                        span=wd*lip*rng.uniform(.814,1.156)
                        for a,h in [(-.19,-.14),(-.03,.79),(.147,1.),(.513,.651),(1.,.022),(.988,-.112)]:
                            points.append((xpos,sgn*(d+inv*span*a),700+hi*h*rng.uniform(.91,1.09)))
                    faces=[]
                    for j in range(hsteps):
                        for a in range(n):
                            p=j*n+a
                            q=j*n+(a+1)%n
                            faces.append((p,p+n,q+n,q))
                    faces.append(tuple(range(n)))
                    faces.append(tuple(reversed(range(n*hsteps,n*(hsteps+1)))))
                    if inv*sgn<0:faces=[tuple(reversed(f)) for f in faces]
                    bm.sm.extend(range(len(bm.f),len(bm.f)+n*hsteps))
                    bm.mesh(points,faces,'drift')
                    x+=length+rng.uniform(.6,22.)
                    k+=1
        for x in range(2890,15520,30):
            if 4260<x<4650:continue
            for y in (76.72,2.28):
                edge.box((x,sgn*y,700.18),(1.905,.744,.336),'steel',cut=.189)
                edge.box((x,sgn*y,700.378),(1.664,.639,.122),'orangepos' if y<3 else 'window',cut=.113)
        for x in range(2890,15520,61):
            if 4260<x<4650:continue
            edge.box((x,sgn*79.87,702.785),(3.414,.441,5.937),'black',cut=.153)
            edge.box((x,sgn*79.217,705.321),(3.681,1.513,2.319),'ochre',cut=.302)
            for j in range(3):
                edge.box((x+(j-1)*1.04,sgn*78.421,705.372),(.442,.137,2.283),'black',ry=-.424)
            edge.box((x,sgn*78.921,706.644),(3.159,.897,.394),'orangepos')
        for x in range(3090,15520,120):
            if 4230<x<4680:continue
            for j in [-1,1]:
                ice.box((x+.972*j,sgn*69.916,732.318),(.106,8.146,1.04),'dark')
            ice.box((x,sgn*69.916,731.982),(6.316,8.151,.081),'steel')
            for j in range(4):
                ice.box((x,sgn*(67.27+j*1.711),731.885),(5.683,1.179,.196),'lamp')
            for y in (80.82,84.931):
                ice.pipe((x,y*sgn,707.42),(x,y*sgn,727.01),.18,'silver',7)
                for h in (709.514,716.914,724.014):
                    ice.box((x,sgn*(83.+(y-83.)*.61),h),(3.73,2.036,.582),'steel',cut=.14)
    for mesh,label in [(bm,'风吹雪 · 压实路肩'),(ice,'照明细分 · 腹部散热板'),(edge,'行车道 · 轮廓标与防撞柱')]:
        ob=mesh.finish(label,col)
        ob.parent=root
def attach(s):
    trunk=next(c for c in s.collection.children if c.name.startswith('05')).children[1]
    cc=coll('近景   /   七号内桥低空跟拍',trunk)
    cc.color_tag='COLOR_03'
    dr=coll('路面   /   车辙与积雪',cc)
    mv=coll('车队   /   六轴自卸车',cc)
    ll=coll('近景照明   /   七号内桥',next(c for c in s.collection.children if c.name.startswith('09')))
    def data(token):
        return next(o for o in trunk.objects if token in o.name and cos(o.rotation_euler.z-B[-1])>.999)
    asphalt=data('轴线桥面')
    asphalt.data=asphalt.data.copy()
    wi=next(i for i,m in enumerate(asphalt.data.materials) if m==MAT['asphalt'])
    asphalt.data.materials[wi]=runway()
    tires()
    fleet,emitmock=Batch(),Batch()
    poses=list(truck_positions())
    for p in poses:dam._truck(fleet,emitmock,*p)
    swap(data('工程车队'),fleet,0)
    swap(data('信标与工作灯'),emitmock,2*28*8)
    root=bpy.data.objects.new('内桥 07 · 车道坐标',None)
    root.rotation_euler.z=B[-1]
    root.empty_display_size=60.
    cc.objects.link(root)
    snowplow(dr,root)
    lane_furniture(dr,root)
    groups={}
    axle=axle_mesh(mv)
    for i,(x,y,z,ang,color) in enumerate(poses):
        v=15.85 if y>0 else 18.35
        if color=='hull':color='slate'
        typ=(color,y>0)
        if typ not in groups:
            body=vehicle(mv,color,y>0,4956+i)
            groups[typ]=body.data
        else:
            body=bpy.data.objects.new('地勤车辆',groups[typ])
            mv.objects.link(body)
        body.parent=root
        body.rotation_euler.z=ang
        body.name='07 / %02d  矿料运载车 · '%(i+1)+('满载' if y>0 else '回程')
        body['车速 (m/s)']=v
        body['载荷状态']='满载入场' if y>0 else '卸载回程'
        for frame in (-4,390):
            body.location=(x+(frame-84)*v*cos(ang)/24.,y,700.011)
            body.keyframe_insert('location',index=0,frame=frame)
        interp_linear(body)
        for j,u in enumerate([-16.99,-11.4,-5.812,5.019,10.61,16.209]):
            if i==0 and j==0:ax=axle
            else:
                ax=bpy.data.objects.new('驱动轮',axle.data)
                mv.objects.link(ax)
            ax.name='07 / %02d  驱动轮轴  %02d'%(i+1,j+1)
            ax.parent=body
            ax.location=(u,0,2.40)
            for frame in [-4,390]:
                ax.rotation_euler.y=(frame-84)*v/(2.40*24.)+j*.56+i*.59
                ax.keyframe_insert('rotation_euler',index=1,frame=frame)
            interp_linear(ax)
        if 4900<x<7900 or 9300<x<11000:
            car=light(ll,'车灯照明 · %02d'%i,'SPOT',3.4e4,(.516,.714,1.),(24.26,0,6.81),1.25,(82.91,0,0))
            car.data.spot_size=radians(36)
            car.data.spot_blend=.73
            car.parent=body
            if y>0:
                lamp=light(ll,'后示廓灯 · %02d'%i,'POINT',256.,(1.,.018,.003),(-23.84,0,5.12),1.37)
                lamp.parent=body
    for idx in [16,17,18,19,20,21,22,23,24,33,34,35,36,37,38,39,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69]:
        x=2850+120*idx
        for sn in (-1,1):
            c=(1.,.457,.175) if (idx%6!=0) else (.524,.718,1.)
            lamp=light(ll,'清障路灯 · %02d'%idx,'AREA',1.08e4,c,(x,sn*69.111,731.617),5.21,(x,sn*44.55,700.))
            lamp.data.shape='RECTANGLE'
            lamp.data.size_y=7.557
            lamp.data.spread=radians(107)
            lamp.parent=root
    for x in [3860,5060,7460,9860]:
        for t in (-1,1):
            lamp=light(ll,'通行门架 · 探照灯','AREA',1.21e4,(.54,.752,1.),(x+4.15,t*41.,743.),7.,(x+41.,t*36.,700.))
            lamp.data.shape='RECTANGLE'
            lamp.data.size_y=42.
            lamp.parent=root
    s.frame_set(84)
    print('HIGHWAY',len(poses),'vehicles,',len(groups),'linked bodies,',len(mv.objects),'road objects,',len(ll.objects),'practical lights',flush=True)
    return cc
def lane_furniture(col,root):
    """Weather shields and ribbed metal louvres over the moulded industrial fixtures."""
    m=Batch()
    for x in range(2850,15520,120):
        if 4300<=x<=4580:continue
        for s in [-1,1]:
            y=s*70.
            for sign in [-1,1]:
                u=x+sign*2.853
                for z in [732.459,733.057,733.681,734.348]:
                    m.box((u,y,z),(.318,8.214,.162),'steel')
                for j in range(-3,4):
                    m.box((u,y+j*1.285,733.43),(.383,.185,2.145),'dark',cut=.066)
                m.box((x,y+4.071*sign,733.407),(5.844,.183,2.218),'dark')
                for z in [732.891,733.631]:
                    m.box((x,y+4.153*sign,z),(4.733,.127,.288),'window')
            for j in range(-3,4):
                m.box((x+3.309,y+j*1.117,735.582),(.226,.424,1.075),'machine')
            m.box((x,y,736.392),(6.624,8.73,.411),'drift',cut=.68)
            m.box((x,y+s*4.131,735.525),(2.945,1.891,1.879),'machine',cut=.336)
            m.tube([(x,s*83.,710.024),(x+1.379,s*83.,715.42),(x+1.332,s*83.,731.73),
                (x+1.152,s*75.794,734.262),(x,s*74.286,735.186)],.236,'black',6)
    for x in range(2850,15520,60):
        if 4300<=x<=4580 or ((x-2850)//60)%4==3:continue
        m.box((x,0,705.029),(13.473,3.156,.356),'hull',cut=.194)
        for k in (-1,1):
            m.box((x+6.523*k,0,704.017),(.272,3.174,2.132),'dark',cut=.11)
            m.box((x+6.719*k,0,704.174),(.173,2.36,.735),'orangepos')
            m.box((x+6.822*k,0,704.204),(.186,.171,.904),'steel')
        for i in range(-2,3):m.box((x+2.33*i,0,704.194),(.32,3.159,2.284),'dark')
    fixture=m.finish('限界标与防雪灯罩',col)
    fixture.parent=root
    m=Batch()
    def box(x,y,z,l,w,h,key,cut=0):
        m.box((x,y,z),(l,w,h),key,cut=cut)
    # A single custom embossed overhead sign, repeated with its support structure.
    for sn in [-1.,1.]:
        for y in [17.,34.,49.,63.]:
            box(0,sn*y,758.295,3.566,1.625,8.581,'steel',.233)
            box(0,sn*y,757.847,4.44,2.616,2.047,'dark',.29)
            box(0,sn*y,754.436,5.863,3.383,1.586,'steel')
        box(1.623,sn*36.,764.141,3.19,59.357,14.813,'dark',.637)
        box(3.199,sn*36.,764.217,.721,58.847,14.366,'hull',.109)
        box(3.654,sn*36.,764.29,.469,57.711,13.154,'black',.108)
        box(3.913,sn*59.779,764.29,.178,10.477,12.947,'ochre')
        box(3.954,sn*52.621,764.299,.215,.457,11.155,'red')
        box(.93,sn*36.,771.976,8.498,61.568,1.393,'slate',.512)
        box(.80,sn*36.,772.812,7.571,60.981,.743,'drift',.634)
        for k in range(7):
            y=sn*(9.61+8.475*k)
            box(3.31,y,772.076,4.891,2.652,1.484,'machine',.336)
            box(5.281,y,771.118,1.541,1.797,.493,'window')
        # Fibre repeater, pickets, tension stays, walkway handrail.
        for q in (-1.,1.):
            box(q*5.246,sn*37.254,740.975,.389,49.779,.231,'dark')
            for k in range(4):
                box(q*5.284,sn*(13.812+15.621*k),746.12,.42,.491,11.947,'steel')
            box(q*5.362,sn*37.281,751.808,.36,49.917,.827,'dark')
            box(q*5.16,sn*37.285,740.15,.431,49.926,.649,'steel')
            box(q*5.452,sn*37.277,739.87,.335,47.895,.266,'orangepos')
        for k in range(6):
            box(4.172,sn*78.849,716.163+4.144*k,.656,8.093,.591,'hull')
        box(4.563,sn*78.837,735.,1.261,5.483,4.589,'dark',.21)
        box(5.256,sn*78.837,735.,.272,4.703,3.866,'slate')
        for k in range(4): box(5.429,sn*78.837,733.774+.79*k,.138,3.795,.242,'lamp' if k==3 else 'steel')
        m.tube([(-3.,sn*78.,711.),(-4.89,sn*78.,727.),(-4.89,sn*78.,750.),(-4.89,sn*75.,753.),(-4.89,sn*56.,753.)],.59,'brass',7)
        for k in range(9):
            box(-.825,sn*(7.4+7.125*k),764.012,3.781,.847,13.717,'slate',.104)
    box(0,0,758.632,6.4,9.981,6.901,'dark',.965)
    box(3.412,0,758.273,1.087,8.241,6.029,'steel',.263)
    box(4.027,0,758.273,.247,6.531,4.961,'dark')
    for i in range(-3,4):
        box(4.254,0,758.251+i*.621,.271,5.721,.285,'hull')
    box(0,0,762.496,2.841,3.989,1.817,'ochre')
    m.pipe((0,0,762.481),(0,0,769.315),.343,'steel',8)
    m.pipe((0,0,769.315),(0,0,771.215),.976,'beacon',12)
    en=bpy.data.fonts.load(os.path.join(os.environ['WINDIR'],'Fonts','arialbd.ttf'))
    cn=bpy.data.fonts.load(os.path.join(os.environ['WINDIR'],'Fonts','Dengb.ttf'))
    emit('displaysign','R  ·  指路牌 / 反光字',(.848,.893,1.),.878)
    def label(st,font,y,z,width,height,key):
        cv=bpy.data.curves.new('交通标记','FONT')
        cv.font=font
        cv.body=st
        cv.resolution_u=3
        cv.align_x='CENTER'
        cv.align_y='CENTER'
        cv.extrude=.009
        tmp=bpy.data.objects.new('bake',cv)
        col.objects.link(tmp)
        obj=tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=obj.to_mesh()
        u,v,h=zip(*(v.co[:] for v in mesh.vertices))
        px=(min(u)+max(u))/2
        py=(min(v)+max(v))/2
        xyz=[(4.113+c*16,y+width*(a-px)/(max(u)-min(u)),z+height*(b-py)/(max(v)-min(v))) for a,b,c in zip(u,v,h)]
        m.mesh(xyz,[p.vertices[:] for p in mesh.polygons],key)
        obj.to_mesh_clear()
        bpy.data.objects.remove(tmp,do_unlink=True)
        bpy.data.curves.remove(cv)
    label('点 火 中 心',cn,30.134,766.208,34.871,6.594,'displaysign')
    label('I G N I T I O N    C E N T E R',en,30.134,760.721,34.673,1.944,'displaysign')
    label('运 载 专 用',cn,-30.136,766.208,34.811,6.453,'displaysign')
    label('F R E I G H T    O N L Y',en,-30.136,760.721,33.121,1.944,'displaysign')
    for s in [-1,1]:label('07',en,s*59.68,764.498,8.276,7.737,'letter')
    for f in [en,cn]:
        if f.users==0:bpy.data.fonts.remove(f)
    mo=m.finish('七号内桥 · 导引牌',col)
    for k in range(10):
        xx=3860+1200*k
        if k==0:ob=mo
        else:
            ob=mo.copy()
            col.objects.link(ob)
        ob.parent=root
        ob.location=(xx,0,0)

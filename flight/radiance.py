"""Optical and thermal envelopes of 268 exhaust plumes, steered antiparallel to a single inertial velocity vector."""
from setupshot import *
import steering
from geodesy import R,EARTH,SUN,UP,unit,camera_only,norm_from_geometry
from surface import pipein
from strata import value
from breach import hide_until
GRID=json.loads((P/'grid.json').read_text(encoding='utf8'))
ASTERN=np.array([0.,0.,1.])
SITES=GRID[:]
def emission(q):
    return q['brightness']
def base(q):
    n=np.asarray(q['axis'])
    return EARTH+(R+8444.)*n

def alpha(g,source,x,y):
    em=g.node('Emission',x,y,'发光',{'Color':source,'Strength':1.})
    tx=g.node('BsdfTransparent',x,y-219,'透射')
    both=g.node('AddShader',x+267,y,'叠加',{0:tx.outputs[0],1:em.outputs[0]})
    g.output(both.outputs[0],x+558,y)
def profile(primary,halo=False):
    key='northern' if primary else 'belt'
    key+=('diffusion' if halo else 'core')
    name=('主机 · ' if primary else '远方 · ')+('电离余晖' if halo else '超高空束芯')
    m,g=material(key,'I%d  /  '%(1+int(halo)+2*int(not primary))+name,(.052,.504,1.))
    m.cycles.emission_sampling='NONE'
    geo=g.node('NewGeometry',-3980,1571,'空间坐标').outputs
    p=geo['Position']
    n=norm_from_geometry(g,geo,-3755,2048)
    face=g.vec('DOT_PRODUCT',geo['Normal'],geo['Incoming'],-3220,1282,'入射角')
    track=g.node('Attribute',-3757,2456,'统一航向',attribute_name='astern').outputs['Vector']
    axis=g.vec('DOT_PRODUCT',track,geo['Incoming'],-3270,1864,'航向反向 · 倾角')
    aa=g.math('MULTIPLY',axis,axis,-2982,1915)
    sud=g.math('SUBTRACT',1.,aa,-2768,1967,'横切分量')
    lim=g.math('MAXIMUM',sud,.052,-2532,1980)
    ratio=g.math('SQRT',lim,None,-2285,1945)
    l=g.math('DIVIDE',face,ratio,-2023,1641,'法线投影',True)
    radial=g.math('MULTIPLY',l,l,-1742,1673,'弦长平方')
    uv=g.node('TexCoord',-3717,354,'相对高度 · 海拔').outputs['UV']
    xx=g.node('SeparateXYZ',-3424,339,'束长分量',{0:uv}).outputs
    u=xx[0];alt=xx[1]
    power=g.node('Attribute',-3088,-209,'站点能级',attribute_name='steered').outputs['Fac']
    if not primary:
        radial=g.math('POWER',radial,(.81 if halo else 1.784),-1694,1379,'稀释轮廓')
    if halo:
        spectrum=g.ramp(radial,[(0,(0.,0.,0.)),(.122,(.00012,.00111,.00981)),(.375,(.0011,.009,.047)),(.673,(.001,.039,.152)),(.841,(.0025,.079,.257)),(.936,(.008,.133,.386)),(1,(.009,.223,.455))],-1395,1619,'离子蓝晕')
    else:
        spectrum=g.ramp(radial,[(0,(0.,0.,0.)),(.071,(.0,.004,.022)),(.211,(.0,.039,.128)),(.362,(.001,.116,.437)),(.559,(.003,.344,.927)),(.728,(.012,.781,1.652)),(.858,(.027,1.654,2.421)),(.958,(.096,2.592,3.217)),(1.,(.43,3.86,4.687) if primary else (.091,3.543,3.416))],-1354,1620,'蓝白束芯')
    # Envelope evolves along the axis. The central beam overlaps a near-field volume.
    fade=g.ramp(u,[(0.,1.),(.045,1.04),(.123,.91),(.24,.718),(.405,.52),(.55,.352),(.702,.194),(.838,.067),(.948,.0071),(1.,0.)],-2947,876,'高空扩散')
    if primary:
        enter=g.rng(alt,(.051 if halo else .0262),(.109 if halo else .0505),0.,1.,-2893,411,'近远场交叠')
    else:
        enter=g.rng(alt,.0044,.0182,.04,1.,-2893,411,'冷凝层')
    factor=g.math('MULTIPLY',fade,enter,-2533,793,'高空辉光')
    factor=g.math('MULTIPLY',factor,power,-2233,813,'天区光强')
    if primary:
        co=g.vec('MULTIPLY',g.node('Attribute',-2918,-463,'未旋转的轴向坐标',attribute_name='shaftLocal').outputs['Vector'],(.00219,.00219,.0000094),-2553,-391,'定向纹理')
        t=value(g,-2538,-889,'上升脉冲',[(0.,11.29),(45.99,-13.67)])
        adv=g.node('CombineXYZ',-2259,-801,'上移',{2:t}).outputs[0]
        addr=g.vec('ADD',co,adv,-2113,-404,'磁场坐标')
        noise=g.noise(addr,1.,4.45,.532,-1884,-362,'高速丝流',.123)
        fine=g.noise(addr,4.675,3.27,.532,-2002,-887,'极细丝',.173)
        wave=g.math('MULTIPLY_ADD',fine,.514,-1542,-779,'条纹',False,noise)
        cf=g.rng(wave,.484,1.043,.076,1.815,-1392,-441,'细丝强度')
        near=g.rng(alt,.086,.273,1.,0.,-1546,172,'透视衰减')
        c0=g.math('SUBTRACT',cf,1.,-1271,-232,'高频分量')
        n1=g.math('MULTIPLY_ADD',c0,near,-988,232,'噪波幅度',False,1.)
        factor=g.math('MULTIPLY',factor,n1,-667,629,'近场纹理')
    ds=g.node('CameraData',-1773,763,'光程距离').outputs['View Distance']
    # As the camera recedes, the dense low part of the beam remains legible longest.
    if primary:
        density=[(28.,-.22),(30.8,-.63),(31.9,-1.52),(33.,-3.27),(34.7,-8.51),(35.8,-11.7),(38.,-17.1),(41.,-21.68),(45.9,-25.)]
        energy=[(28.,.63 if halo else .95),(30.7,.61 if halo else 1.084),(32.,1.159),(33.7,1.02),(35.,.81),(37.,.672),(39.5,.367),(46.,.196)]
    else:
        density=[(28.,-5.1),(31.,-6.1),(32.7,-6.63),(33.7,-7.77),(35.7,-10.3),(37.,-13.87),(38.7,-19.47),(41.,-24.42),(45.9,-27.)]
        energy=[(28.,.062),(30.,.078),(31.,.106),(32.75,.155),(34.,.325),(35.6,.56),(37.,.641),(39.,.471),(42.,.281),(45.9,.199)]
    k=value(g,-2049,-1408,'稀薄区消光系数',density)
    expo=g.math('MULTIPLY',alt,k,-1761,-1319,'相对高度')
    fog=g.math('POWER',2.7182818,expo,-1468,-1302,'比例衰减')
    evol=value(g,-1524,-1663,'相机远离 · 电离层曝光',energy)
    vo=g.math('MULTIPLY',fog,evol,-1165,-1342,'辐亮度')
    bg=g.rng(ds,166000.,6770000.,1.724 if halo else 1.,2.09 if halo else .938,-1167,944,'大气散射')
    if not primary and halo:bg=g.math('MULTIPLY',bg,2.532,-875,903,'散射带')
    base=g.math('MULTIPLY',factor,bg,-357,919,'光束可见度')
    factor=g.math('MULTIPLY',base,vo,-307,492,'高层电离率')
    use=g.vec('SCALE',spectrum,factor,-52,1400,'束柱')
    alpha(g,use,227,1252)
    return key
def kernel():
    m,g=material('flaret','I5  /  地面弧光 · 冰晶层',(.0,.53,1.0))
    m.cycles.emission_sampling='NONE'
    geo=g.node('NewGeometry',-1400,341,'几何').outputs
    v=g.vec('DOT_PRODUCT',geo['Incoming'],geo['Normal'],-1187,627,'相角')
    n=g.math('MAXIMUM',v,0,-949,587,'前向')
    c=g.ramp(n,[(0.,(.0,.0,.0)),(.286,(.0,.0011,.00426)),(.49,(.0004,.0039,.011)),(.75,(.0012,.027,.047)),(.894,(.0029,.089,.248)),(.941,(.003,.195,.474)),(.978,(.011,.454,.783)),(.997,(.056,1.68,2.64)),(1.,(.247,3.816,4.89))],-668,512,'光斑衰减')
    fac=g.node('Attribute',-812,29,'站点能级',attribute_name='steered').outputs['Fac']
    gain=value(g,-834,-276,'喷口辉光',[(27.75,.138),(31.25,.26),(32.75,.34),(34.,.458),(35.5,.935),(37.,.972),(39.75,.483),(42.6,.426),(46.,.38)])
    w=g.math('MULTIPLY',fac,gain,-538,26,'散射')
    d=g.node('CameraData',-1659,-273,'光程').outputs['View Distance']
    blend=g.rng(d,82000.,249000.,0.,1.,-1187,-262,'远场启动')
    net=g.math('MULTIPLY',w,blend,-301,2,'核心')
    j=g.vec('SCALE',c,net,-260,501,'地面辉光')
    alpha(g,j,-2,359)
    return 'flaret'

def package(c,name,verts,faces,power,uv,key,visible):
    co=np.concatenate(verts,axis=0).reshape(-1,3).astype(np.float32)
    qs=np.concatenate(faces,axis=0).reshape(-1,4).astype(np.int32)
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel())
    me.loops.add(qs.size);me.loops.foreach_set('vertex_index',qs.ravel())
    me.polygons.add(len(qs));me.polygons.foreach_set('loop_start',np.arange(0,qs.size,4,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(qs),np.bool_));me.update(calc_edges=True)
    if uv:
        layer=me.uv_layers.new(name='束长')
        coords=np.concatenate(uv,axis=0).reshape(-1,2)[qs.ravel()].astype(np.float32)
        layer.uv.foreach_set('vector',coords.ravel())
    at=me.attributes.new(name='radiance',type='FLOAT',domain='POINT')
    at.data.foreach_set('value',np.concatenate(power).ravel().astype(np.float32))
    me.materials.append(MAT[key]);me.update()
    ob=bpy.data.objects.new(name,me);c.objects.link(ob)
    camera_only(ob);hide_until(ob,visible);ob.display_type='WIRE'
    pivots=np.concatenate([np.broadcast_to(base(q),(v.reshape(-1,3).shape[0],3)) for q,v in zip(SITES if not uv else (SITES[:1] if len(verts)==1 else SITES[1:]),verts)])
    if len(verts)==1:
        basis=me.attributes.new('shaftLocal','FLOAT_VECTOR','POINT');basis.data.foreach_set('vector',co.ravel())
    steering.mount(ob,pivots,steer)
    ob['光柱站点数']=len(verts)
    return ob
def stack(start,steps,n):
    a=np.arange(n)
    b=np.arange(steps-1)[:,None]*n+start
    q=a+b;w=(a+1)%n+b
    return np.stack((q,w,w+n,q+n),axis=2).reshape(-1,4)
def frames(axis,n):
    e=unit(np.cross(axis,np.eye(3)[np.argmin(np.abs(axis))]));t=np.cross(axis,e)
    an=np.arange(n)*tau/n
    return np.cos(an)[:,None]*e+np.sin(an)[:,None]*t
def tube(c,primary,halo):
    key=profile(primary,halo)
    vs=[];fs=[];pw=[];uv=[];k=0
    selected=SITES[:1] if primary else SITES[1:]
    n=144 if primary else 18
    for item in selected:
        axis=ASTERN;height=item['height_km']*1000.
        energy=emission(item)
        ring=frames(axis,n)
        if primary:
            z=np.array([24500.,30330,37750.,47200.,54100.,74600.,94500.,123600.,165000.,233000.,338000.,517000.,740000.,870000.,1065000.,height])
            rad=np.array([2570.,2760.,2890.,2990.,3080.,3180.,3350.,3530.,3850.,4470.,5180.,6150.,7220.,8360.,9030.,9120.])
            if halo:rad*=2.89
        else:
            z=np.array([8.444,11.,15.,23.,41.,77.,121.,187.,265.,410.,575.,730.,990.,1520.])*1000.
            z=np.r_[z[z<height-1200],height]
            spread=min(item['d_km']/4200.,1.)
            # Narrow luminous columns spread gradually as they clear the convective layer.
            rad=(2150.+np.minimum(z/132.,2314.)*energy+.00087*z)*(1.+.254*spread)
            if halo:rad*=6.04
        v=base(item)[None,None,:]+(z[:,None,None]-8444.)*axis[None,None,:]+rad[:,None,None]*ring[None,:,:]
        u=np.stack((z/height,z*1.e-6),axis=1)
        uv.append(np.repeat(u,n,axis=0));vs.append(v.reshape(-1,3))
        fs.append(stack(k,len(z),n));pw.append(np.full(len(z)*n,energy));k+=len(z)*n
    name=('01   主束  /  ' if primary else '02   远距机阵  /  ')+('散射层' if halo else '白芯')
    return package(c,name,vs,fs,pw,uv,key,27.58)
def feet(c):
    key=kernel();vs=[];fs=[];pw=[];k=0
    for item in SITES:
        axis=np.asarray(item['axis']);energy=emission(item)
        n=16;h=13
        ang=np.linspace(-pi/2+.001,pi/2-.001,h)
        ring=frames(axis,n)
        rr=(27730.+min(item['d_km']*3.753,17400.))*(.64+energy*.53)
        v=base(item)[None,None,:]+7100.*ASTERN[None,None,:]+rr*np.sin(ang[:,None,None])*axis[None,None,:]+(rr*np.cos(ang[:,None,None]))*ring[None,:,:]
        vs.append(v.reshape(-1,3));fs.append(stack(k,h,n));pw.append(np.full(n*h,energy));k+=n*h
    return package(c,'03   光柱基部  /  穿透云层',vs,fs,pw,[],key,27.58)
def build(s,data):
    c=coll('14   近地空间  /  离子束群',s.collection);c.color_tag='COLOR_04'
    global steer
    obj=steering.gimbal(c);steer=steering.geometry(obj);steering.hero(s,obj)
    for primary in (True,False):
        for halo in (True,False):tube(c,primary,halo)
    feet(c)
    s['机阵']='地表站点按球面布置。共 %d 座，各有球铰，全部沿航向反方向出射。接近地平线的喷口自动收束至停机。'%len(SITES)
    print('ORBITAL NETWORK',len(c.objects),len(SITES),flush=True)
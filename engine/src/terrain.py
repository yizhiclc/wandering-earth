"""All terrain coordinates in SI metres. No image assets or external modules."""
import math
import numpy as np


def _s(a,b,x):
    f=np.clip((x-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)


class _Mountains:
    """Warped ridges and glacial troughs sampled at nonuniform intervals."""
    def __init__(self, seed):
        rng=np.random.default_rng(seed)
        theta=rng.uniform(-math.pi,math.pi,512*512).astype(np.float32)
        self.grad=(np.cos(theta),np.sin(theta))

    def n(self,x,y,scale,angle=0.,squash=1.):
        c=math.cos(angle)/scale
        s=math.sin(angle)/scale
        a=(x*c-y*s)*squash+angle*17.11
        b=x*s+y*c+angle*10.57
        i=np.floor(a).astype(np.int32)
        j=np.floor(b).astype(np.int32)
        a-=i
        b-=j
        u=a*a*a*(a*(a*6.-15.)+10.)
        v=b*b*b*(b*(b*6.-15.)+10.)
        gx,gy=self.grad
        def cell(di,dj):
            idx=((j+dj)&511)*512+((i+di)&511)
            return gx[idx]*(a-di)+gy[idx]*(b-dj)
        return ((cell(0,0)*(1.-u)+cell(1,0)*u)*(1.-v)+
                (cell(0,1)*(1.-u)+cell(1,1)*u)*v)*1.68

    def glaciers(self,x,y,w,n):
        # Subsidiary divides fragmented by sheared tributaries. Fine relief
        # is held back towards trough floors to leave low-angle drift fields.
        nx=x+w*(.158*self.n(x,y,w*1.1,1.10)+.046*self.n(x,y,w*.31,2.37))
        ny=y+w*(.129*self.n(x,y,w*1.2,4.13)+.057*self.n(x,y,w*.34,1.88))
        hills=self.n(x,y,w*2.37,.44,.73)
        peaks=.47+.62*_s(-.57,.53,hills)
        amt=.46
        out=.025
        support=1.
        length=w
        for i in range(n):
            nn=self.n(nx,ny,length,.28+i*.93, .43 if i==0 else .80)
            ridge=np.maximum(1.-np.abs(nn)*1.31,0.)
            out+=support*amt*(.72*ridge+.28*nn-.14)
            support=.67+.33*ridge
            amt*=.532
            length/=2.056
        return peaks*np.maximum(.015,out)

    def inside(self,x,y,r,a):
        z=self.glaciers(x,y,2530.,5)
        # A zone of gentler, scoured terrain around the feet and bridge
        # abutments. The deck itself is 700 metres above the reference level.
        sector=math.tau/7.
        ar=np.abs(np.mod((a-math.pi*.5)+sector*.5,sector)-sector*.5)
        to_leg=r*np.sin(ar)
        to_span=r*np.sin(sector*.5-ar)
        span=_s(260.,880.,to_span-500.*(1.-_s(4700.,5800.,r)))
        foot=_s(10500.,12800.,r)*(1.-_s(1400.,2000.,to_leg))
        base=_s(3050.,4200.,r)*_s(15580.,14650.,r)
        snow=15.+self.n(x,y,760.,6.15)*12.+self.n(x,y,240.,1.22)*5.
        return base*(snow+1410.*z*(.07+.93*span)*(1.-.84*foot))

    def outside(self,x,y,r,a):
        z=self.glaciers(x,y,18450.,7)
        # Uplift varies slowly in plan; distant summits do not form a
        # concentric wall. Flat glacial tongues enter the mountain valleys.
        b=self.n(x,y,29000.,1.25)
        g=self.n(x,y,9700.,.66)
        band=_s(26600.+3900.*(1.+g),40600.+7100.*g+4800.*b,r)
        peaks=(7510.+3190.*_s(-.65,.54,b))*z+280.+450.*g
        # Wind-driven transverse ridges on the outer plain.
        low=self.n(x,y,4100.,3.85,1.12)
        flow=self.n(x+430.*low,y+890.*low,1050.,1.24,.36)
        spurs=self.n(x,y,1800.,4.32)
        drifts=16.+self.n(x,y,320.,.24,.63)*12.
        plains=(52.+120.*low+44.*flow+73.*np.abs(spurs))
        plains=(np.maximum(-12.,plains)+64.*z)*_s(16200.,18500.,r)
        return drifts+plains+band*peaks


def _erode(h,r):
    """Route meltwater down the steepest face and incise its tributaries."""
    h=np.array(h,dtype=np.float32,copy=True)
    rows,cols=h.shape
    ids=np.arange(h.size,dtype=np.int32).reshape(h.shape)
    dr=np.gradient(r,axis=0)
    ds=np.maximum(np.float32(8.),r*(math.tau/cols))
    step=np.sqrt(dr*ds)
    # Wind-packed snow drapes the troughs, while fast drainage exposes bedrock.
    for _ in range(3):
        slopes=np.zeros_like(h)
        dst=ids.copy()
        drop=np.zeros_like(h)
        apron=np.zeros_like(h)
        for u,v in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
            length=dr if v==0 else (ds if u==0 else np.hypot(dr,ds))
            dz=h-np.roll(h,(u,v),(0,1))
            if u>0: dz[0,:]=0.
            if u<0: dz[-1,:]=0.
            grade=dz/length
            steep=grade>slopes
            slopes=np.maximum(slopes,grade)
            target=np.roll(ids,(u,v),(0,1))
            dst=np.where(steep,target,dst)
            drop=np.where(steep,dz,drop)
            # Rockfall from oversteepened faces accumulates on talus aprons.
            apron+=np.sign(dz)*np.maximum(0.,np.abs(dz)-length*.96)
        flux=np.ones_like(h)
        routing=.87*_s(.045,.29,slopes)
        for _ in range(9):
            flux=1.+np.bincount(dst.ravel(),weights=(flux*routing).ravel(),minlength=h.size).reshape(h.shape).astype(np.float32)
        channels=np.minimum(np.sqrt(np.maximum(0.,flux-.84))*np.sqrt(slopes)*.23*step,drop*.72)
        h-=channels+apron*.115
    return h


def _fields():
    # A tapered polar grid allocates the samples to visible surfaces.
    # Its outer cell size grows proportionally with viewing distance.
    axes=1568
    rings=(np.r_[np.linspace(0.,3000.,16),np.linspace(3000.,15940.,345)[1:]],
           np.r_[np.linspace(15940.,27800.,135),np.geomspace(27800.,124000.,323)[1:]])
    rng=np.random.default_rng(6047)
    mountains=_Mountains(723)
    for k,radii in enumerate(rings):
        a=np.arange(axes,dtype=np.float32)[None,:]*(math.tau/axes)
        r=radii.astype(np.float32)[:,None]
        sh=(r.size,axes)
        # Break regular sampling along concentric contours, maintaining a
        # small nonoverlap margin. The coincident inner seams stay hidden
        # beneath the dam and sample at the same elevation on each side.
        dr=(rng.random(sh,dtype=np.float32)-.5)*.42
        dr[[0,-1],:]=0.
        da=(rng.random(sh,dtype=np.float32)-.5)*.43
        da[[0,-1],:]=0.
        a=a+da*(math.tau/axes)
        step=np.diff(r,axis=0)
        jitter=np.minimum(np.r_[step[:1],step],np.r_[step,step[-1:]])
        r=r+jitter*dr
        x=r*np.cos(a)
        y=r*np.sin(a)
        if k:
            z=mountains.outside(x,y,r,a)
            h=z[134:,:]
            cut=_erode(h,radii.astype(np.float32)[134:,None])
            z[134:,:]+=1.10*(_s(30000.,39000.,r[134:,:])*(cut-h))
            z[0,:]=0.
        else:
            z=mountains.inside(x,y,r,a)
            z=_erode(z,radii.astype(np.float32)[:,None])
        yield np.stack((x,y,z),axis=-1)


def _material():
    import bpy
    mat=bpy.data.materials.new("冰川  /  变质岩、风蚀雪脊与裂隙")
    if not mat.use_nodes:
        mat.use_nodes=True
    mat.diffuse_color=(.41,.50,.60,1.)
    nt=mat.node_tree
    nt.nodes.clear()

    def new(kind,name,x,y):
        n=nt.nodes.new("ShaderNode"+kind)
        n.label=n.name=name
        n.location=(x,y)
        return n
    def setval(n,i,val):
        s=n.inputs[i]
        if isinstance(val,bpy.types.NodeSocket):
            nt.links.new(val,s)
        else:
            s.default_value=val
    def mathop(label,op,v,w,x,y,z=None):
        n=new('Math',label,x,y)
        n.operation=op
        setval(n,0,v)
        setval(n,1,w)
        if z is not None:
            setval(n,2,z)
        return n.outputs[0]
    def vop(label,op,v,w,x,y,z=None):
        n=new("VectorMath",label,x,y)
        n.operation=op
        setval(n,0,v)
        setval(n,1,w)
        if z is not None:
            setval(n,2,z)
        return n.outputs[1 if op=='DOT_PRODUCT' else 0]
    def ramp(label,sig,stops,x,y):
        n=new('ValToRGB',label,x,y)
        cr=n.color_ramp
        cr.interpolation='EASE'
        cr.elements[0].position=stops[0][0]
        cr.elements[0].color=(*stops[0][1],1)
        cr.elements[1].position=stops[-1][0]
        cr.elements[1].color=(*stops[-1][1],1)
        for t,c in stops[1:-1]:
            e=cr.elements.new(t)
            e.color=(*c,1)
        setval(n,0,sig)
        return n.outputs[0]
    def remap(label,sig,a,b,c,d,x,y):
        n=new("MapRange",label,x,y)
        n.clamp=True
        n.interpolation_type='SMOOTHSTEP'
        for i,v in enumerate((sig,a,b,c,d)):
            setval(n,i,v)
        return n.outputs[0]
    def mix(label,f,a,b,x,y,typ='MIX'):
        n=new("MixRGB",label,x,y)
        n.blend_type=typ
        setval(n,0,f)
        setval(n,1,a)
        setval(n,2,b)
        return n.outputs[0]
    def noise(label,v,length,octaves,rough,warping,x,y):
        n=new('TexNoise',label,x,y)
        n.noise_dimensions='3D'
        setval(n,'Vector',v)
        setval(n,'Scale',1./length)
        setval(n,'Detail',octaves)
        setval(n,'Roughness',rough)
        setval(n,'Distortion',warping)
        return n.outputs
    geo=new("NewGeometry","地表坐标与法线",-2380,660)
    p=geo.outputs["Position"]
    up=vop("积雪迎风面","DOT_PRODUCT",geo.outputs["Normal"],(.044,-.067,1.),-2100,1090)

    # Mesoscale distortion of folded rock strata and compressed fracture fields.
    broad=noise("冰斗 • 1.6 公里",p,1600.,5.,.622,.23,-2130,570)
    wp=vop("冰川行进方向","MULTIPLY_ADD",broad[1],(340.,220.,90.),-1880,640,p)
    sv=vop("岩层走向","MULTIPLY",wp,(.64,.9,3.3),-1620,260)
    strata=noise("片岩 • 层理",sv,290.,5.,.65,.13,-1410,230)[0]
    gully=vop("岩面冲刷","MULTIPLY",wp,(1.,1.,.195),-1620,1380)
    ribs=noise("冰蚀冲沟",gully,390.,6.,.64,.13,-1410,1380)[0]
    sh=vop("纵向拉伸","MULTIPLY",wp,(.32,1.42,.85),-1620,-210)
    drift=noise("吹蚀脊 • 420 米",sh,420.,5.,.58,.12,-1410,-210)[0]
    icev=vop("冰舌张裂","MULTIPLY",wp,(1.,.32,.51),-1620,-660)
    fissures=new("TexVoronoi","张力破裂",-1400,-660)
    fissures.voronoi_dimensions="2D"
    fissures.feature="DISTANCE_TO_EDGE"
    setval(fissures,'Vector',icev)
    setval(fissures,'Scale',1./118.)
    fault=fissures.outputs["Distance"]
    grain=noise("板岩与雪壳 • 34 米",p,34.,4.,.65,0.,-1410,680)[0]

    # A noisy angle of repose separates the exposed rock from its snow mantle.
    bias=mathop("粗糙度","MULTIPLY_ADD",grain,.82,-1080,960,-.41)
    bias=mathop("吹雪堆积","MULTIPLY_ADD",drift,.59,-865,960,bias)
    slope=mathop("粒雪沉积","ADD",up,bias,-643,990)
    slope=mathop("冰蚀附着","MULTIPLY_ADD",ribs,1.54,-433,1260,slope)
    slope=mathop("附着修正","SUBTRACT",slope,.77,-213,1260)
    snow=remap("安息角",slope,.977,1.082,0.,1.,20,1240)
    split=mathop("冰脉断口","MULTIPLY_ADD",grain,-.15,-1120,-660,fault)
    gorge=remap("冰裂 • 深度",split,-.065,.003,1.,0.,-658,-660)
    valley=remap("冰蚀边界",broad[0],.29,.498,1.,0.,-894,-410)
    carve=remap("冰碛带终止",drift,.32,.55,1.,0.,-650,-380)
    scar=mathop("横向冰脉","MULTIPLY",gorge,carve,-425,-735)
    crevasse=mathop("冰沟","MULTIPLY",valley,scar,-390,-430)

    rocklayer=mix("岩层变质",.31,strata,grain,-890,540)
    rocklayer=mix("冰碛带",.46,rocklayer,ribs,-680,540)
    rock=ramp("裸露片岩",rocklayer,
        [(.285,(.010,.014,.021)),(.49,(.034,.042,.055)),(.568,(.099,.105,.122)),(.695,(.257,.263,.25))],-430,560)
    frost=mix("地表积雪分布",.39,broad[0],drift,-890,160)
    snowcol=ramp("积雪与冰碛",frost,
        [(.25,(.098,.19,.251)),(.433,(.257,.361,.442)),(.56,(.466,.563,.635)),(.716,(.69,.767,.813))],-410,195)
    icecol=mix("蓝冰",crevasse,snowcol,(.015,.070,.106,1.),-10,145)
    bc=mix("雪线",snow,rock,icecol,235,500)
    rough=mathop("透冰表面","MULTIPLY_ADD",valley,-.29,10,850,.72)

    # Height contrast in metres. Use one bump evaluation on one opaque BSDF.
    snow_grain=mathop("压实积雪","MULTIPLY",grain,3.4,-390,-185)
    frost_h=mathop("冰面起伏","MULTIPLY_ADD",drift,16.,-95,-220,snow_grain)
    snowh=mathop("冰裂深度","MULTIPLY_ADD",crevasse,-11.4,127,-220,frost_h)
    rockh=mathop("石英层","MULTIPLY_ADD",grain,11.,-75,-500,strata)
    rockh=mathop("岩层挤压","MULTIPLY_ADD",strata,23.,145,-500,rockh)
    rockh=mathop("冲刷轮廓","MULTIPLY_ADD",ribs,59.,360,-500,rockh)
    height=mix("冻融地貌",snow,rockh,snowh,375,-200)
    bump=new('Bump','冰原 • 微地形',603,-160)
    setval(bump,"Height",height)
    setval(bump,"Strength",.58)
    setval(bump,"Distance",1.)
    bsdf=new("BsdfPrincipled","冰原 • 反射",812,515)
    setval(bsdf,"Base Color",bc)
    setval(bsdf,"Roughness",rough)
    setval(bsdf,"IOR",1.375)
    setval(bsdf,"Normal",bump.outputs[0])
    out=new("OutputMaterial","冰川地貌",1140,520)
    setval(out,"Surface",bsdf.outputs[0])
    return mat


def _grid(coords,parent,name,material,hole):
    import bpy
    rows,n,_=coords.shape
    mesh=bpy.data.meshes.new(name)
    # Winding is radial then azimuthal, so the face normals point upward.
    i=np.arange((rows-1)*n,dtype=np.int32)
    j=i+1
    j[n-1::n]-=n
    if hole:
        # Collapse the centre to a single vertex surrounded by triangles.
        verts=np.vstack([np.zeros((1,3),dtype=np.float32),coords[1:].reshape(-1,3)])
        tris=np.stack((np.zeros(n,np.int32),i[:n]+1,j[:n]+1),axis=1)
        i=i[n:]-n+1
        j=j[n:]-n+1
        quads=np.stack((i,i+n,j+n,j),axis=1)
        flat=np.concatenate([tris.reshape(-1),quads.reshape(-1)])
        starts=np.concatenate([np.arange(0,3*n,3,dtype=np.int32),
            np.arange(3*n,len(flat),4,dtype=np.int32)])
    else:
        verts=coords.reshape(-1,3)
        flat=np.stack((i,i+n,j+n,j),axis=1).reshape(-1)
        starts=np.arange(0,len(flat),4,dtype=np.int32)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co",verts.ravel())
    mesh.loops.add(len(flat))
    mesh.loops.foreach_set("vertex_index",flat)
    mesh.polygons.add(len(starts))
    mesh.polygons.foreach_set('loop_start',starts)
    mesh.polygons.foreach_set("use_smooth",np.ones(len(starts),dtype=np.bool_))
    mesh.update(calc_edges=True)
    mesh.materials.append(material)
    ob=bpy.data.objects.new(name,mesh)
    parent.objects.link(ob)
    return ob


def build(parent):
    mat=_material()
    for i,coords in enumerate(_fields()):
        name=("坝内  •  积雪断脊与导槽", "坝外  •  冰原与远峰  124 km")[i]
        _grid(coords,parent,name,mat,i==0)

from engine import *
def typeplate(col):
    # Bake font contours onto the curved armor, so the blend has no font dependency.
    def font(name):
        root=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/name
        return bpy.data.fonts.load(str(root)) if root.exists() else None
    import os
    cn=font('Dengb.ttf')
    en=font('arialbd.ttf')
    b=Batch()
    def glyph(st,typ,y,z,w,h,key,rad=3337):
        cur=bpy.data.curves.new(st,'FONT')
        if typ:cur.font=typ
        cur.body=st
        cur.align_x='CENTER'
        cur.align_y='CENTER'
        cur.resolution_u=4
        cur.extrude=.014
        ob=bpy.data.objects.new('bake',cur)
        col.objects.link(ob)
        deps=bpy.context.evaluated_depsgraph_get()
        o=ob.evaluated_get(deps)
        m=o.to_mesh()
        xy=[v.co.xy[:] for v in m.vertices]
        if xy:
            s,t=zip(*xy)
            sx=(max(s)+min(s))*.5
            sy=(max(t)+min(t))*.5
            points=[polar(rad+m.vertices[i].co.z*276,(y+(x-sx)*w/(max(s)-min(s)))/3330, z+(j-sy)*h/(max(t)-min(t))) for i,(x,j) in enumerate(xy)]
            b.mesh(points,[p.vertices[:] for p in m.polygons],key)
        o.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(cur)
    b.ring(3322,3335,6420,6634,'pale',32,.043,.218)
    glyph('03',en,241,6528,167,132,'letter')
    glyph('苏拉威西',cn,473,6560,208,52,'letter')
    glyph('S U L A W E S I',en,474,6499,210,27,'letter')
    for f in (en,cn):
        if f and f.users==0:bpy.data.fonts.remove(f)
    for y,w in [(352,9),(626,5)]:
        around(b,3335,y/3330,6529,6,w,138,'red')
    for i in range(3):
        around(b,3335,(661+i*15)/3330,6499,7,9,33,'ochre')
    for y,z,w in [(464,6453,208),(588,6453,23),(218,6444,113),(657,6560,56)]:
        around(b,3336,y/3330,z,7,w,6,'letter')
    emitset(col,[(b,'机身涂装 · 苏拉威西 03')],A)
def build(parent):
    rng=random.Random(1947)
    c=coll('06  /  喷口辅助 · 耐热管网与涂装',parent)
    typeplate(c)
    ins,b,p,l,h,duct,fin=[Batch() for i in range(7)]
    # Knees at piston tips, radial tie rods & pipe fences
    for s in [1,-1]:
        for j in range(5):
            z=7456+j*52
            x=2943-j*20
            for t in [152,160]:
                p.beam((x,t*s,z),(x-29,(t+2)*s,z+58),11,13,'chrome' if t>151 else 'dark')
        if s==1:b.pipe((2940,-159,7398),(2940,159,7398),85,'steel',18)
        b.pipe((2940,107*s,7398),(2940,177*s,7398),54,'dark',18)
        for j in range(4):
            b.beam((2904-j*59,266*s,7446+j*83),(2694-j*39,266*s,7446+j*83),30,31,'dark')
            b.box((2904-j*59,266*s,7446+j*83),(100,94,69),'dark',ry=-.38,cut=5)
        p.tube([(2927,248*s,7334),(2891,247*s,7532),(2774,187*s,7790),(2699,177*s,7964)],9,'steel')
        b.pipe((2688,82*s,8017),(2688,222*s,8017),59,'hull',16)
        b.pipe((2688,212*s,8017),(2688,237*s,8017),36,'silver',12)
        b.box((2789,136*s,7699),(181,49,53),'slate',ry=-.35)
        # Plates on the axial ram
        for j in range(3):
            p.pipe((2971-50*j,108*s,7422+j*126),(2930-50*j,108*s,7553+j*126),7,'copper',7)
        for j in range(9):
            a=(.083+j*.0146)*s
            r=3010+rng.randrange(-42,47)
            z=rng.randrange(6918,7000)
            around(h,r,a,z,49,33,39,rng.choice(['dark','slate','machine']),cut=4)
            p.tube([polar(2910,a,6844),polar(2922,a,z),polar(r,a,z),polar(r+46,a,z-35),polar(r+47,a,6878)],7.5,'brass' if j==5 else 'steel',8)
            for k in range(6):
                if rng.random()<.35:
                    around(l,r+30,a+.00193*(k-2.5),z-11,33,5,7,'window')
        # Outboard yoke service ladder and stripe
        xz(b,[(3120,6871),(3188,6871),(3149,7018),(3064,7200),(2998,7200)],min(236*s,258*s),max(236*s,258*s),'steel')
        for j in range(8):
            b.box((3161-j*12,253*s,6905+j*37),(21,23,8),'steel' if j not in [3,4] else 'ochre',cut=3)
        # Ring deck guardrail
        k=.06*s
        for j in range(6):
            a=s*(.110+j*.0186)
            around(fin,3244,a,6857,6,6,65,'silver')
            if j<5:
                for z in [6846,6868,6887]:
                    fin.beam(polar(3244,a,z),polar(3244,a+.0186*s,z),4,4,'red' if z>6880 else 'dark')
        for j in range(4):
            a=(.128+j*.004)*s
            around(ins,3340,a,6753,31,7,34,'ochre' if j%2 else 'ivory')
        # smaller piping over the truss bay and independently lit work lights
        for k in range(6):
            a=(.076+k*.025)*s
            z=6070+rng.randrange(-14,13)
            r=rng.randrange(3325,3342)
            for j in range(3):
                around(h,r,a,z-10*j,55,54,5,'slate')
            if rng.random()<.35:around(l,r+28,a,z,11,23,5,rng.choice(['dim','lamp']))
            row=(.141+k*.012)*s
            b.beam(polar(3288,row,6295),polar(3313,row,6352),9,9,'dark')
        # machined fastener flanges & edge grip
        for k in range(7):
            a=(.065+k*.024)*s
            around(ins,3312,a,5725,55,69,38,'dark',cut=4)
            if k%3:around(ins,3343,a,5731,13,35,17,'steel',cut=3)
            for t in [-1,1]:
                a2=a+.006*t
                b.pipe(polar(3332,a2,5729),polar(3357,a2,5729),7,'silver',7)
            for i in range(3):
                r=3309+i*11
                p.tube([polar(r,a-.009,6009),polar(r+21,a,6014),polar(r,a+.008,6021)],5,'steel',7)
    # fine hydraulic loops crossing between preload cams
    for j in range(7):
        a=(j-3)*a14/7
        for i in range(4):
            r=3015+i*45
            p.tube([polar(r,a+k*(a14/42),6928+(i%2)*9) for k in range(-3,4)],6.5,'dark' if i%2 else 'steel',7)
        for i in range(16):
            q=a+(i-7.5)*a14/112
            r=3230 if (i+j)%2 else 3250
            around(duct,r,q,6828,39,8,rng.randint(21,29),'machine')
        for i in range(17):
            q=a+(i-8)*a14/119
            around(duct,3229,q,5634,91,10,rng.randrange(20,50),'dark')
            if rng.random()<.17:around(l,3273,q,5632,17,7,6,'window' if j%2 else 'dim')
    for j in range(10):
        a=(j-4.5)*a14/10
        around(h,3152,a,6834,38,54,58,'machine',cut=8)
        for i in range(4):
            if rng.random()<.4:around(l,3168,a+(i-1.5)*.0039,6862,17,9,9,'amber' if j%4 else 'dim')
    emitset(c,[(ins,'回转环 · 防错定位标识'),(b,'关节定位件 · 支座'),(p,'分配器 · 预紧油路'),(l,'内环指示与舷窗'),(h,'阀组调压件'),(duct,'细齿格栅'),(fin,'联接段护栏')],n14)
    b,p,l,g=Batch(),Batch(),Batch(),Batch()
    for s in [-1,1]:
        joint=(2890,s*522,7828)
        b.pipe((2887,s*447,7828),(2890,s*611,7828),71,'steel',16)
        b.pipe((2887,s*595,7828),(2890,s*627,7828),50,'black',16)
        b.pipe((2890,s*619,7828),(2891,s*642,7828),35,'silver',8)
        b.beam((2807,s*462,7771),joint,92,71,'hull')
        b.beam(joint,(2852,s*473,7664),69,48,'slate')
        p.pipe(joint,(2812,s*566,7912),26,'chrome',12)
        p.tube([(2777,489*s,7730),(2874,411*s,7745),(2922,452*s,7823),(2871,560*s,7869),(2710,593*s,7972)],13,'machine')
        b.box((2840,s*443,7850),(48,90,69),'steel',ry=-.36,cut=8)
        for i in range(3):
            b.box((2856,s*(414+i*21),7862),(23,13,33),'yellow' if i%2 else 'black',ry=-.36)
        for j in range(4):
            q=144+23*j
            p.tube([(2786,q*s,7031),(2789,(q+14)*s,7199),(2764,(q+9)*s,7325),(2701,(q+9)*s,7396)],9,'slate' if j%3 else 'copper',7)
            b.box((2803,(q+9)*s,7180),(19,15,35),'steel',cut=3)
        for j in range(2):
            tower(g,l,2790,s*98,7248+49*j,164,37,39,2,rng)
        g.beam((2782,s*311,7544),(2896,s*311,7585),21,19,'dark')
        g.box((2886,311*s,7581),(37,39,19),'dark')
        l.box((2909,311*s,7582),(12,28,11),'lamp')
        for x,y,z in [(2554,38,8416),(2702,86,8101),(2770,154,7979)]:
            b.pipe((x-153,y*s,z),(x+29,y*s,z),18,'steel',8)
    emitset(c,[(b,'环形拉杆 · 浮动柱销'),(p,'偏转驱动器 · 软接头'),(g,'舱段 · 巡检室'),(l,'机务舱照明')],[a+a14*.5 for a in n14])

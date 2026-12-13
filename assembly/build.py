"""Animated construction of Sulawesi No.3 from the actual local engine parts.
Run with Blender 5.3 in background. Never saves the source.
"""
from pathlib import Path
import bpy,os,sys,time,math,json,random,re,collections
from mathutils import Vector,Matrix,Euler
from math import cos,sin,pi,tau,radians,degrees,sqrt
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ns=100
clock=time.monotonic()
def stamp(*args):print('%.2f'%round(time.monotonic()-clock,2),*args,flush=True)
def scene_start():
    global s,origin,a,rig,paths,sources,shots,all_parts
    source=p.parent/'master.blend'
    if not source.exists():source=next(p.parent.glob('*行星发动机.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False)
    origin=next(x for x in bpy.data.scenes if x.name.startswith('02'))
    bpy.context.window.scene=origin
    origin.frame_set(84)
    bpy.context.view_layer.update()
    stamp('SOURCE',source.name)
    sources=[]
    visited=set()
    for ci,col in enumerate(list(origin.collection.children)[:5],1):
        def read(g,i):
            idx=0
            for o in g.objects:
                if o.type!='MESH' or o in visited:continue
                visited.add(o)
                cen=(Vector(o.bound_box[0])+Vector(o.bound_box[6]))*.5
                sources.append((o,ci,i,idx,cen,o.matrix_world.copy(),o.name))
                idx+=1
            for j,cc in enumerate(g.children):read(cc,i if i else j+1)
        read(col,0)
    stamp('MESHES',len(sources))
    s=bpy.data.scenes.new('04  /  从原点到总装  ·  40 秒')
    bpy.context.window.scene=s
    s.unit_settings.system='METRIC'
    s.unit_settings.length_unit='METERS'
    s.unit_settings.scale_length=1
    s.frame_start=1;s.frame_end=960;s.render.fps=24
    s.render.engine='BLENDER_WORKBENCH'
    s.display.matcap_ssao_distance=140
    s.display.matcap_ssao_attenuation=.80
    s.display.matcap_ssao_samples=24
    s.display.render_aa='16'
    s.display.light_direction=(.737,-.413,.521)
    s.render.film_transparent=False
    s.world=bpy.data.worlds.new('装配间  /  深蓝灰')
    s.world.color=(.0069,.0148,.0252)
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='8'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=15
    s.render.filepath='//Assembly/'
    s.view_settings.view_transform='AgX'
    s.view_settings.exposure=.58
    s.view_settings.look='AgX - Medium High Contrast'
    w=s.display.shading
    w.light='STUDIO'
    w.studio_light='studio.sl'
    w.show_specular_highlight=True
    w.show_object_outline=False
    w.show_shadows=True
    w.shadow_intensity=.46
    w.show_cavity=True
    w.cavity_type='BOTH'
    w.curvature_ridge_factor=1.04
    w.curvature_valley_factor=1.64
    w.cavity_ridge_factor=.58
    w.cavity_valley_factor=1.48
    w.color_type='OBJECT'
    rig={}
    for idx,(name,tag) in enumerate([('00  /  平面放样  ·  轴线与尺度',5),('01  /  低模  ·  体块推敲',3),('02  /  主井  ·  承压结构',4),('03  /  七腿  ·  支撑与管线',5),('04  /  轴承  ·  多层转台',6),('05  /  转向  ·  液压机构',3),('06  /  热端  ·  喷口总成',2),('07  /  内桥  ·  运输线',5),('08  /  环坝  ·  管制中心',4),('09  /  摄影机  ·  装配分镜',1)]):
        co=bpy.data.collections.new(name)
        s.collection.children.link(co)
        co.color_tag='COLOR_%02d'%tag
        rig[idx]=co
    all_parts=[];paths={};shots=[]
    s['说明']='实际工程网格按构造关系重排。橙色标识正在就位的部件。空格播放，F12 渲染，按时间标记切换镜头。'
    s['影片帧率']=24
    s['基准高度 m']=8614
    s['基准直径 m']=32570

def polar(r,a,z=0):return Vector((cos(a)*r,sin(a)*r,z))
def P(r,a,z=0):return polar(r,radians(a),z)
def clamp(x):return min(max(x,0.),1.)
def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)
def curve(t,i,j):return smooth((t-i)/(j-i))
def kf(o,path,t):o.keyframe_insert(data_path=path,frame=t)
def visible(o,start=1,stop=None):
    for prop in ('hide_render','hide_viewport'):
        if start>1:
            setattr(o,prop,True);kf(o,prop,start-1)
            setattr(o,prop,False);kf(o,prop,start)
        if stop:
            setattr(o,prop,False);kf(o,prop,stop)
            setattr(o,prop,True);kf(o,prop,stop+1)
        setattr(o,prop,False)
def interp(o,mode='LINEAR',what=None):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if what and fc.data_path not in what:continue
                    for k in fc.keyframe_points:k.interpolation=mode
                    fc.update()

Ivory=(.83,.894,.916,1)
Ice=(.55,.713,.802,1)
Steel=(.268,.405,.526,1)
Titan=(.125,.218,.315,1)
Midnight=(.05,.092,.144,1)
Ink=(.022,.045,.083,1)
Teal=(.182,.594,.737,1)
Sky=(.297,.754,.923,1)
Brass=(.911,.298,.058,1)
Amber=(1.37,.245,.025,1)
Signal=(2.16,.574,.066,1)
Frost=(.72,.789,.822,1)
Grid=(.039,.108,.173,1)
Minor=(.027,.059,.093,1)
def colors(o,base,hi=None,beg=0,end=0,tail=12):
    o.color=base
    if hi and base!=hi:
        o.color=hi;kf(o,'color',beg)
        kf(o,'color',end-2)
        o.color=base;kf(o,'color',end+tail)
def mesh(name,co,verts,faces,c,start=1,stop=None):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.update()
    ob=bpy.data.objects.new(name,m)
    rig[co].objects.link(ob)
    ob.color=c
    visible(ob,start,stop)
    return ob
def scale(o,fi,fo,s1=(.0005,.0005,.0005),s2=(1,1,1)):
    o.scale=s1;kf(o,'scale',fi)
    o.scale=s2;kf(o,'scale',fo)

A=[pi/2+tau*j/7 for j in range(7)]
B=[x+pi/7 for x in A]
def circle(r,z=0,a=pi/2,arc=tau,n=168):return [polar(r,a+arc*i/n,z) for i in range(n+1)]
def lines(name,ps,c,b,fi,fo,stop=None,co=0,start=1,turn=False):
    cv=bpy.data.curves.new(name,'CURVE')
    cv.dimensions='3D'
    cv.resolution_u=1;cv.bevel_depth=b;cv.bevel_resolution=0
    cv.use_fill_caps=True
    for ps0 in ps:
        sp=cv.splines.new('POLY')
        sp.points.add(len(ps0)-1)
        sp.points.foreach_set('co',[q for pt in ps0 for q in (*pt,1)])
    o=bpy.data.objects.new(name,cv)
    rig[co].objects.link(o)
    o.color=c
    visible(o,max(start,fi),stop)
    if fo>fi:
        cv.bevel_factor_end=0.;kf(cv,'bevel_factor_end',fi)
        cv.bevel_factor_end=1.;kf(cv,'bevel_factor_end',fo)
    if turn:
        o.rotation_euler.z=0.;kf(o,'rotation_euler',fi)
        o.rotation_euler.z=-radians(31);kf(o,'rotation_euler',fo+26)
    return o
def plate(name,co,shape,z1,z2,c,fi,fo,stop=None):
    n=len(shape)
    v=[(x,y,z-z1) for z in [z1,z2] for x,y in shape]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    ob=mesh(name,co,v,faces,c,fi,stop)
    ob.location.z=z1
    scale(ob,fi,fo,(1,1,.001))
    return ob
def lathe(name,co,profile,c,fi,fo,n=56,stop=None):
    zo=profile[0][1]
    vs=[polar(r,tau*i/n,z-zo) for r,z in profile for i in range(n)]
    fc=[]
    for j in range(len(profile)):
        for i in range(n):
            n1=j*n; n2=(j+1)%len(profile)*n
            fc.append((n1+i,n1+(i+1)%n,n2+(i+1)%n,n2+i))
    o=mesh(name,co,vs,fc,c,fi,stop)
    o.location.z=zo
    scale(o,fi,fo,(1,1,.001))
    return o
def grid():
    # Blueprint starts on the origin. Circular reference lines use the project dimensions.
    for main in (True,False):
        vs=[];fc=[]
        width=11 if main else 6
        for i in range(-54,55):
            if (i%5==0)!=main:continue
            for swap in (True,False):
                q=len(vs)
                z=-235 if main else -247
                for a,b in [(-60000,-width),(60000,-width),(60000,width),(-60000,width)]:
                    x,y=a,i*1000+b
                    vs.append((x,y,z) if not swap else (y,x,z))
                fc.append((q,q+1,q+2,q+3) if not swap else (q+3,q+2,q+1,q))
        obj=mesh('坐标网  /  '+('5 km' if main else '1 km'),0,vs,fc,Grid if main else Minor,1,960)
        scale(obj,1,38,(.05,.05,1))
    # Cardinal axes and center punch
    lines('01   原点十字',[[polar(-340,a,21),polar(340,a,21)] for a in (0,pi*.5)],Signal,38,3,12,180)
    lines('02   原点环',[circle(557,11,n=56)],Sky,27,7,22,180)
    lines('03   直径基线',[[polar(710,a,2),polar(18660,a,2)] for a in (0,pi*.5,pi,1.5*pi)],Teal,17,12,51,180)
    lines('04   放样辅助线',[[polar(20000,a,-8),polar(43100,a,-8)] for a in (0,pi*.5,pi,1.5*pi)],Titan,11,45,83,180)
    for i,r in enumerate([2750,5151.5,7990,11860,14800,16285]):
        f=9+5*i
        o=lines('05   同心圆   R %g'%r,[circle(r,6-2*i)],(Ice,Teal,Steel,Steel,Teal,Sky)[i],(21,22,16,15,22,27)[i],f,f+51,180)
    for i in range(4):
        a=i*pi*.5
        lines('06   圆规游标   %02d'%(i+1),[circle(17105,13,a+.01,pi*.37,68)],Brass,28,21+i*3,74+i*3,180,turn=True)
    for j in range(28):
        ps=[]
        for k in range(10):
            a=pi/2+tau*(j*10+k)/280
            r=18350 if k==0 else 17980 if k==5 else 17790
            ps.append([polar(17580,a,11),polar(r,a,11)])
        f=44+j*1
        lines('07   分度刻线  %02d'%(j+1),ps,Ice,19,f,f+8,180)
    for j,a in enumerate(A):
        st=55+j*4
        lines('08   支腿中心轴  %02d'%(j+1),[[polar(2750,a,24),polar(17070,a,24)]],Sky,28,st,st+22,180)
        lines('09   交通轴  %02d'%(j+1),[[polar(2220,B[j],13),polar(15930,B[j],13)]],Teal,18,st+9,st+28,180)
        for h in (-1,1):
            q=[polar(x,a,41)+polar(h*y,a+pi/2) for x,y in [(2960,792),(4180,1512),(6200,1512),(12900,1340),(14150,1080),(14750,1080),(14750,0)]]
            lines('10   轮廓线   %02d'%(j+1),[q],Ice,26,st+13,st+36,180)
        ctr=polar(14180,a,58)
        lines('11   地脚孔位  %02d'%(j+1),[[x+ctr for x in circle(516,0,n=32)]],Amber,43,st+24,st+36,180)
    # A partial underlay stays on the floor during detailed construction
    for r in [2960,5151,13910,14789,16285]:
        lines('12   工装定位基准  '+str(r),[circle(r,-74)],Titan if r!=16285 else Steel,14,181,181,960)
    for j,a in enumerate(A+B):
        segs=[[polar(4210+k*811,a,-64),polar(4770+k*811,a,-64)] for k in range(17)]
        lines('13   基准点划线 '+str(j),segs,Titan,12,181,181,960)
    lines('14   地脚定位刻度',[[polar(16336,pi*.5+tau*i/140,-63),polar(16490 if i%5 else 16780,pi*.5+tau*i/140,-63)] for i in range(140)],Steel,15,181,181,960)
    # Extruded massing model
    lathe('M.01   井筒',1,[(2760,5),(2760,3160),(2140,3160),(2140,5)],Steel,106,138,stop=180)
    lathe('M.02   环坝',1,[(16285,0),(15980,640),(14910,640),(14770,0)],Titan,116,151,112,180)
    for j,a in enumerate(A):
        ps=[(3670,-1140,3940),(4910,-1550,4245),(10900,-1370,2920),(14170,-1000,1475),(14900,-880,690)]
        ps+= [(x,-y,z) for x,y,z in ps[::-1]]
        v=[polar(x,a,20+(z0*(z-20)))+polar(y,a+pi/2) for z0 in (0,1) for x,y,z in ps]
        n=len(ps)
        fc=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        for i in range(n//2-1):
            fc.extend([(i,9-i,8-i,i+1),(n+i,n+i+1,n+8-i,n+9-i)])
        o=mesh('M.03   径向阵列  '+str(j+1),1,v,fc,Ice,120+j*3,180)
        scale(o,120+j*3,146+j*3,(1,1,.001))
        colors(o,Ice,Amber,120+j*3,133+j*3,10)
    lathe('M.04   主盘',1,[(4040,3150),(4040,4590),(3190,5070),(2630,5070),(2630,3150)],Frost,132,152,stop=180)
    lathe('M.05   回转座',1,[(3190,4970),(3390,6780),(2550,6780),(2550,4970)],Steel,144,166,stop=180)
    lathe('M.06   喷管',1,[(2910,6730),(2650,8614),(2260,8614),(2050,6730)],Ivory,152,175,28,180)
    for j,a in enumerate(B):
        ps=[polar(x,a,0)+polar(y,a+pi/2) for x,y in [(2910,-500),(4970,-611),(4970,611),(2910,500)]]
        plate('M.07   夹持头 '+str(j+1),1,[(v.x,v.y) for v in ps],4920,6510,Brass,145+j*2,162+j*2,180)
    stamp('GUIDES',len(rig[0].objects))
def index(ang,count=7,offset=0.):
    return round(((ang-pi/2-offset)*count/tau))%count
def build_parts():
    # Every piece is assigned a physical assembly action, a time window and its final colour.
    sequence=collections.Counter()
    unique=set()
    random.seed(5017)
    for src,zone,g,k,pt,m,realname in sources:
        name=realname.split('.')[0]
        if src.data not in unique:
            src.data.materials.clear()
            unique.add(src.data)
        o=bpy.data.objects.new('装配  '+realname,src.data)
        dloc,dr,ds=m.decompose()
        de=dr.to_euler('XYZ')
        cent=m@pt
        a=math.atan2(cent.y,cent.x) if cent.xy.length>80 else de.z
        j=index(a)
        jb=index(a,7,pi/7)
        side=index(a,14)
        def match(txt):return any(u in name for u in txt.split('|'))
        def go(gp,beg,dur,c,mode='dock',dz=0,rad=0,spin=0,hi=Amber,rest=9):
            st=int(beg)
            end=st+int(dur)
            rig[gp].objects.link(o)
            visible(o,st)
            colors(o,c,hi,st,end,rest)
            o.rotation_mode='XYZ'
            # Scale around the actual part centroid, the bottom of an extruded element,
            # or the inboard joint of a beam. The source origins are on the world axis.
            pivot=pt.copy()
            if mode=='up':
                pivot.z=src.bound_box[0][2]
                sc=Vector((1.,1.,.001))
            elif mode=='run':
                pivot.x=src.bound_box[0][0]
                sc=Vector((.0005,1.,1.))
            elif mode=='unfold':
                pivot.z=src.bound_box[0][2]
                sc=Vector((1.,.0005,.005))
            elif mode=='press':
                sc=Vector((1.,1.,.001))
            elif mode=='bar':
                sc=Vector((1.,.001,.001))
            else:
                sc=Vector((.002,.002,.002))
            dest=m@pivot
            step=polar(rad,a,dz)
            def pos(f,size,offset,rot):
                ns=Vector((ds.x*size.x,ds.y*size.y,ds.z*size.z))
                rot1=de.copy();rot1.z+=radians(rot)
                o.rotation_euler=rot1
                o.scale=ns
                o.location=dest+offset-rot1.to_matrix() @ Vector((pivot.x*ns.x,pivot.y*ns.y,pivot.z*ns.z))
                kf(o,'location',f);kf(o,'scale',f)
                if spin:kf(o,'rotation_euler',f)
            pos(st,sc,step,spin)
            if mode=='dock' and int(dur)>=10:
                pos(st+int(dur*.45),Vector((.93,.93,.93)),step*.59,spin*.29)
            if mode=='press' and int(dur)>=14:
                pos(st+int(dur*.38),Vector((1.,1.,.89)),step*.68,spin*.61)
            pos(end,Vector((1.,1.,1.)),Vector((0.,0.,0.)),0)
            o['安装帧']=end
            sequence[gp]+=1
            all_parts.append((o,m,realname,st,end))
        if zone==4:
            code=int(name[:2])
            if g==1:
                if code==1:go(2,181,29,Steel,'up',hi=Teal,rest=15)
                elif code==2:go(2,189+j*2,19,Ice,'up',hi=Brass)
                elif code==3:go(2,197+j*2,15,Midnight,'up',hi=Sky)
                else:go(2,208+j*2,11,Signal,'press',120)
            elif g==2:
                sweep=index(a,28)*1.19
                if code<12:
                    t=194+sweep+(code-5)*3.9
                    c=[Frost,Titan,Ice,Midnight,Steel,Teal,Signal][code-5]
                    go(2,t,16,c,'dock',345+(code-5)*29,1090 if code==5 else 618,0,Amber if code in (5,7,8) else Sky)
                else:go(2,219+jb*2+(code-32)*3,14,Signal if code==35 else Steel,'dock',224,597,0,Brass)
            elif g==3:
                c=Frost if code in (13,15,37,39) else Signal if code in (16,41) else Titan
                go(2,229+side*1.3+(code-12 if code<17 else code-33)*2.3,14,c,'dock',810,1388,-5,Amber)
            elif g==4:
                c=[Ice,Titan,Frost,Sky][code-17]
                go(2,246+(index(a,28))*1.04+2*(code-17),16,c,'dock',650,890,0,Amber if code==17 else Teal,8)
            elif g==5:
                go(2,212+jb*1.3+(code-21 if code<40 else 7)*3.1,16,Brass if code in (23,27) else Ice,'dock',215,480,0,Sky)
            else:
                c=Brass if match('灯|标线') else Frost if match('门框|压门|门架|架') else Steel
                go(2,222+side*1.1+(code%4)*3,13,c,'dock',210,832,0,Amber if g==6 else Teal)
        elif zone==3:
            # Seven structural assemblies grow out of the main hub, then receive shells.
            if g==1:
                idx=next((i for i,q in enumerate(['主拱','承重','双层','抗震','腹板','底板','上下','横向']) if match(q)),0)
                t=301+j*3+[0,13,5,21,20,22,24,14][idx]
                c=[Steel,Ice,Titan,Frost,Titan,Steel,Frost,Midnight][idx]
                if idx==3:go(3,t,19,c,'up',0,0,0,Amber)
                else:go(3,t,31 if idx<3 else 24,c,'run',0,0,0,Amber if idx in [0,1,6] else Teal)
            elif g==2:
                idx=next((i for i,q in enumerate(['纵桁','介质','舱壁','楼层','隔离','传力','临边']) if match(q)),0)
                t=344+j*2+idx*3
                go(3,t,23,Brass if idx==1 else Ice if idx in (0,3,5) else Titan,'bar',1120 if idx in (0,1,2) else 442,0,0,Signal if idx==0 else Sky)
            elif g==3:
                idx=next((i for i,q in enumerate(['外侧','悬臂','斜拉','主销座','箍架','连接销','液压','检修']) if match(q)),0)
                t=351+j*2+idx*3.1
                go(3,t,22,[Ice,Steel,Frost,Titan,Titan,Ice,Steel,Teal][idx],'unfold',350,490,0,Amber if idx in [0,1,3,6] else Sky)
            elif g==4:go(3,350+j*3+(k%4)*2,20,Steel if k%2 else Frost,'dock',1500,721,-6,Amber)
            elif g==5:
                idx=next((i for i,q in enumerate(['斜铺','搭接','垫圈','轮廓','放射','压板','磨耗','腹肋']) if match(q)),0)
                t=394+idx*4.6+(j%7)*1.5
                c=[Ice,Frost,Steel,Titan,Midnight,Titan,Brass,Steel][idx]
                go(3,t,20,c,'press' if idx<4 else 'run',1350-idx*68 if idx<4 else 292,252,0,Amber if idx in (0,1,6) else Sky)
            elif g==6:
                idx=next((i for i,q in enumerate(['肩台','强制','旋流','横向','传力']) if match(q)),0)
                go(3,417+j+idx*6,18,[Ice,Midnight,Frost,Steel,Brass][idx],'dock',1290,0,0,Amber)
            elif g==7:
                idx=next((i for i,q in enumerate(['电力','多路','锁帽','悬空','支管']) if match(q)),0)
                go(3,417+j+idx*3.5,23,[Midnight,Steel,Brass,Frost,Ice][idx],'run',215 if idx<2 else 480,0,0,Amber if idx<2 else Sky)
            elif g==8:
                idx=next((i for i,q in enumerate(['顶板','纵筋','双缸','鞍架','检查']) if match(q)),0)
                go(3,429+j*.95+idx*3.5,17,[Ivory,Titan,Ice,Steel,Brass][idx],'press',1084,0,0,Amber)
            elif g==9:
                go(3,342+j*2+(k%4)*3.,19,Ice if match('浇铸|检修') else Steel,'up',0,0,0,Amber)
            else:
                t=433+j*1.1+(k%5)*4
                go(3,t,19,Brass if match('灯') else Steel if match('管|泵') else Ivory,'bar',482,55,0,Amber if match('泵|支线') else Sky)
        elif zone==2:
            code=int(name[:2])
            # Stagger the seven yokes by two frames with No.7 as the featured piece.
            small=(jb+1)%7
            if code<=3 or code in (22,23):
                go(5,495+small*2+[0,8,12,17,21][[1,2,3,22,23].index(code)],18,Ice if code==1 else Midnight if code in (2,22) else Steel,'dock',1200,850,-5,Amber)
            elif code<9:
                t=518+small*2+(code-4)*4
                go(5,t,19,Steel if code in (4,6) else Ivory,'dock',1020,860,0,Amber)
            elif code<=14:
                t=541+small*1.6+(code-9)*3.5
                go(5,t,15,[Steel,Ice,Titan,Ice,Midnight,Frost][code-9],'dock',511,1460-(code-9)*100,0,Amber if code<=11 else Sky)
            else:
                idx=code-15 if code<22 else code-17
                c=Brass if code==20 else Sky if code==21 else Titan if code in (16,17,25) else Frost if code in (15,18,26) else Steel
                go(5,553+small*1.4+idx*2.15,15,c,'dock',646,410,0,Amber if code in (15,16,17,24,25) else Teal,7)
        elif zone==1:
            if g==1:
                if match('主轴包壳'):go(4,269,27,Steel,'up',hi=Teal)
                elif match('下弦'):go(4,265,28,Frost,'press',1650,0,18,Amber)
                elif match('变径环'):go(4,280,27,Frost,'press',1680,0,22,Amber)
                else:
                    go(4,277+j*1.8+(k%4)*3,19,Signal if match('指示') else Ice if match('交叉') else Titan,'dock',814,1390,-5,Amber if match('换热器|交叉') else Sky)
            elif g==2:
                if match('轴封'):go(4,476,22,Midnight,'press',1340,0,-31,Amber)
                else:go(4,482+side*.81+(k%4)*2.2,16,Brass if match('窗') else Ice if match('桁片') else Steel,'dock',498,834,0,Teal)
            elif g==3:
                if match('磁极轨道'):go(4,488,25,Steel,'press',1750,0,31,Amber)
                else:
                    col=Frost if match('分瓣|回转锁') else Signal if match('灯') else Titan
                    go(4,502+side*.89+(k%5)*2.,17,col,'dock',904,1010,-5,Amber if match('分瓣|回转锁') else Sky)
            elif g==4:
                if match('多联喷管'):go(6,643,25,Ice,'up',hi=Teal)
                else:
                    t=654+side*1.93
                    idx=next((i for i,q in enumerate(['整流瓣','展弦','喷角','伸缩','主销','踏板','回路','工位','均衡架','联锁销','翻瓣','歧管','指示']) if match(q)),0)
                    c=[Ivory,Steel,Titan,Steel,Ice,Titan,Ice,Brass,Frost,Steel,Ice,Titan,Sky][idx]
                    go(6,t+idx*1.56,18,c,'dock',1330 if idx in (0,1,8) else 363,1020 if idx<4 else 544,-3,Amber if idx in (0,1,3,4,8,10) else Teal,7)
            elif g==5:
                if match('内井'):go(6,597,17,Titan,'press',1460,0,23,Amber)
                elif match('气动塞'):go(6,608,19,Frost,'up',hi=Amber)
                elif match('内衬|膨胀|高热'):
                    go(6,638+side*1.12+(k%3)*2,18,Brass if match('高热') else Steel if match('内衬') else Midnight,'dock',1230,-522,0,Amber)
                else:
                    i8=index(a,8)
                    go(6,611+i8*2.0+(k%6)*2.7,15,Frost if match('内缘|分流') else Brass if match('灼热|等离子') else Steel,'dock',1818,138,4,Amber if match('分流|灼热|钩|矩阵') else Sky)
            else:
                c=Brass if match('标识|涂装|灯|窗') else Steel if match('拉杆|支座|格栅') else Ice
                if match('标识|阀组|格栅|护栏|涂装|窗'):go(6,547+side*1.24+(k%5)*3,15,c,'dock',354,542,0,Sky)
                else:go(6,676+side*1.41+(k%4)*3,14,c,'dock',768,654,0,Amber)
        elif zone==5:
            if g==1:
                if match('防护坝'):go(8,778,26,Steel,'up',hi=Teal)
                elif match('照明'):go(8,833+jb*3,15,Brass,'press',210,0,0,Signal)
                else:
                    t=790+jb*3+(0 if match('装甲') else 7 if match('斜撑') else 12 if match('三联') else 18)
                    go(8,t,21,Ice if match('装甲') else Titan if match('三联|内壁') else Frost,'press',1155,0,0,Amber)
            elif g==2:
                j0=(jb+1)%7
                if match('联动'):go(7,711+j0,17,Titan,'run',0,0,0,Sky)
                elif match('桥墩'):go(7,717+j0,19,Ice,'up',hi=Amber)
                elif match('箱梁|三岔'):go(7,723+j0,28,Titan,'run',0,0,0,Teal)
                elif match('桥面'):go(7,728+j0,27,Steel,'run',0,0,0,Amber)
                elif match('门架'):go(7,740+j0,24,Ice,'run',90,0,0,Sky)
                elif match('内桥｜工程'):go(7,759+j0,16,Brass,'press',88,0,0,Amber)
                elif match('内桥｜'):go(7,746+j0,17,Signal if match('信标') else Ivory,'run',5,0,0,Amber)
                else:
                    late=match('运载车|驱动轮')
                    hi=match('导引|灯罩|防撞|车')
                    go(7,(762 if late else 749)+(k%5),13,Brass if hi else Midnight if match('轮') else Steel,'press',62 if late else 53,0,0,Amber if late else Teal)
            else:
                c=Brass if match('窗带|标记') else Frost if match('指挥台|双塔') else Steel
                go(8,816+jb*2.9+(k%5)*4.6,18,c,'dock',980,340,0,Amber)
    assert len(sources)==sum(sequence.values()),(len(sources),sequence)
    stamp('ANIMATED',sorted(sequence.items()),'SHARED',len(unique))
    # All geometry now belongs solely to the working assembly scene.
    for sn in list(bpy.data.scenes):
        if sn!=s:bpy.data.scenes.remove(sn)
    for b in (bpy.data.actions,bpy.data.materials,bpy.data.meshes,bpy.data.images,bpy.data.texts,bpy.data.sounds):
        for x in list(b):
            if x.use_fake_user:x.use_fake_user=False
    bpy.data.orphans_purge(do_recursive=True)
    for o,m,name,st,en in all_parts:o.name=name
    stamp('CLEAN',len(bpy.data.objects),len(bpy.data.meshes))
def shot(name,start,stop,camfun,lens=47,ortho=False):
    global paths
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.display_size=366
    data.passepartout_alpha=1.0
    data.sensor_width=36.
    data.clip_start=4.
    data.clip_end=400000.
    if ortho:data.type='ORTHO'
    o=bpy.data.objects.new(name,data)
    rig[9].objects.link(o)
    o['入点']=start
    o['出点']=stop
    prev=None
    for t in range(start-1,stop+2):
        u=clamp((t-start)/(stop-start))
        loc,pt,sz=camfun(u,t)
        loc=Vector(loc);pt=Vector(pt)
        d=(pt-loc).to_track_quat('-Z','Y')
        prev=d.to_euler('XYZ',prev) if prev else d.to_euler('XYZ')
        o.location=loc
        o.rotation_euler=prev
        kf(o,'location',t);kf(o,'rotation_euler',t)
        if ortho:
            data.ortho_scale=sz;kf(data,'ortho_scale',t)
        elif sz:
            data.lens=sz;kf(data,'lens',t)
        if start<=t<=stop:
            paths[t]=(list(loc),[list(w) for w in prev.to_matrix().transposed()],data.ortho_scale if ortho else -data.lens)
    interp(o);interp(data)
    marker=s.timeline_markers.new(name,frame=start)
    marker.camera=o
    shots.append(o)
def cameras():
    def plan(u,f):
        m=curve(f,95,188)
        az=90.-m*41.
        elev=89.999-56.*m
        h=3290*m
        sz=34600+36100*curve(f,-5,91)-27600*curve(f,116,186)
        t=Vector((0,0,h))
        return P(108000*cos(radians(elev)),az,108000*sin(radians(elev)))+t,t,sz
    def column(u,f):
        k=u-.23*sin(tau*u)/tau
        z=curve(f,239,309)
        return P(12130+2870*k,116-77*k,5260-2310*k+3650*z),(0,0,1240+1150*k+580*z),48.-5.7*z
    def array(u,f):
        m=smooth(u)
        return P(34100+2530*u,32+49*u,28800-14350*m),(0,0,-1440+2540*u),31.2+6.6*u
    def leg(u,f):
        return (4985-1390*u,13775-5540*u,5860+3020*u),(-25,10115-3770*u,2470+1260*u),40.5+7*u
    def bearing(u,f):
        return P(14680-1320*u,100-29*u,8590+2010*u),(0,0,4800+875*u),45+2*u
    def head(u,f):
        return P(10230-940*u,34+15*u,7480+1190*u),P(4080+140*u,64.286+1.4*u,5790+338*u),57+4*u
    def well(u,f):
        return P(1910+2390*u,26+45*u,16540-1540*u),(0,0,7280+130*u),38+5.8*u
    def shell(u,f):
        return P(9870+1490*u,36+34*u,12950-3140*u),(0,0,7680-465*u),46+1*u
    def road(u,f):
        def xy(r,w,z):return polar(r,B[-1],z)+polar(w,B[-1]+pi/2,0)
        return xy(11680-2870*u,1060-1210*u,1380-460*u),xy(3890-370*u,60,1530-349*u),24.5+5.2*u
    def dam(u,f):
        return P(23550-880*u,42+32*u,8720+2130*u),P(14320,48+21*u,886+462*u),35.5+2*u
    def full(u,f):
        h=1-(1-u)**1.65
        return P(40800+2500*h,84.-28*h,22360-11260*h),(0,0,390+3990*h),34.25+2*h
    shot('B01  /  轴线放样与体块',1,180,plan,ortho=True)
    shot('B02  /  主轴与缓冲柱',181,300,column)
    shot('B03  /  径向阵列',301,396,array)
    shot('B04  /  装甲与管路',397,480,leg)
    shot('B05  /  转环',481,540,bearing)
    shot('B06  /  锁紧',541,600,head)
    shot('B07  /  八辐分流',601,660,well)
    shot('B08  /  喷管闭合',661,720,shell)
    shot('B09  /  运输干线',721,780,road)
    shot('B10  /  环坝落位',781,840,dam)
    shot('B11  /  总装校核',841,960,full)
    s.camera=shots[0]
    assert len(paths)==960
    (p/'rig').mkdir(exist_ok=True)
    (p/'rig'/'cameras.json').write_text(json.dumps(paths))
    stamp('CAMERAS',len(shots))
def wire():
    # Selected 3D construction cages keep the original modelling logic visible.
    def cage(name,r,z1,z2,n,fi,fo,end,col,rad):
        ps=[]
        for i in range(n):
            a=pi*.5+tau*i/n
            ps.append([polar(r,a,z1),polar(r,a,z2)])
        lines(name+'  /  纵筋',ps,col,rad,fi,fo,end,1)
        lines(name+'  /  环筋',[circle(r,z2,n=n),circle(r,z1,n=n)],col,rad,fi,fo,end,1)
    cage('W.01   圆柱  ·  28 线',2770,5,3180,28,104,123,143,Teal,19)
    cage('W.02   升降轴  ·  28 线',2215,5,3360,28,181,200,211,Teal,7)
    cage('W.03   抱箍  ·  56 线',3310,5651,6820,56,481,501,513,Teal,8)
    cage('W.04   叶瓣  ·  14 线',2570,6834,8614,14,639,661,685,Teal,7)
    for j,a in enumerate(A):
        ps=[]
        for h in (-1,1):
            for top in (False,True):
                ps.append([polar(x,a,z if top else 60)+polar(h*y,a+pi/2) for x,y,z in [(3970,1482,4100),(6060,1490,4090),(10750,1420,3160),(13400,1130,1900),(14940,996,880)]])
        lines('W.05   箱梁纵向轮廓  '+str(j+1),ps,Teal,14,301+2*j,323+2*j,341+2*j,1)
    lines('W.06   桥面中心线',[[polar(2640,a,700),polar(15180,a,700)] for a in B],Sky,4.5,721,747,760,1)
    for d,r in enumerate([14600,16285]):
        lines('W.07   堤防红线',[circle(r,617,1.54,-tau,280)],Teal,13,781,792,805,1)
def check():
    bpy.context.window.scene=s
    s.frame_set(960)
    bpy.context.view_layer.update()
    bad=[]
    for o,m,name,st,en in all_parts:
        diff=max(abs(v) for a in (o.matrix_world-m) for v in a)
        if o.hide_render or o.hide_viewport or diff>.015:bad.append((name,diff,o.hide_render,st,en))
    stamp('END ALIGNMENT',len(all_parts),'ERRORS',len(bad),bad[:8])
    if bad:raise ValueError(str(bad[:3]))
    for n,v in enumerate(shots):
        s.frame_set(v['入点'])
        assert s.camera==v,(v.name,s.camera.name)
    s.frame_set(1)
    assert all(o.hide_render for o,_,_,_,_ in all_parts)
    stamp('CUTS VERIFIED',s.camera.name)
def save():
    bpy.context.preferences.filepaths.save_version=0
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type!='VIEW_3D':continue
            sp=a.spaces.active
            sp.overlay.show_overlays=False
            sp.clip_start=4
            sp.clip_end=400000
            sp.region_3d.view_distance=53513.
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=0
            sp.camera=shots[0]
            sp.show_gizmo=False
            w=sp.shading
            w.type='SOLID'
            w.light='STUDIO'
            w.studio_light=s.display.shading.studio_light
            w.color_type='OBJECT'
            w.show_object_outline=False
            w.show_shadows=False
            w.show_cavity=True
            w.cavity_type='WORLD'
            w.background_type='WORLD'
    s.frame_set(385)
    bpy.ops.wm.save_as_mainfile(filepath=str(p/'rig'/'assembly.blend'),compress=True)
    stamp('SAVED',s.name)
if __name__=='__main__':
    scene_start();grid();build_parts();wire();cameras();check();save()
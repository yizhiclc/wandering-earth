"""Foreground hero support unit 21, seven-panel radiator, split lamp assemblies and wind-blown ice."""
from setupshot import *
from surface import emit
import random

def facing_plate(b,c,st,ft,x,y,z,w,h,key,side=False):
    cv=bpy.data.curves.new('运输调度 / 字模','FONT')
    cv.font=ft;cv.body=st;cv.resolution_u=5
    cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.006
    obj=bpy.data.objects.new('字模',cv);c.objects.link(obj)
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=ev.to_mesh()
    u,v,d=zip(*(a.co[:] for a in me.vertices))
    ox=(min(u)+max(u))/2;oy=(min(v)+max(v))/2
    if not side:xyz=[(x+zz,y+w*(a-ox)/(max(u)-min(u)),z+h*(q-oy)/(max(v)-min(v))) for a,q,zz in zip(u,v,d)]
    else:xyz=[(x-w*(a-ox)/(max(u)-min(u)),y+zz,z+h*(q-oy)/(max(v)-min(v))) for a,q,zz in zip(u,v,d)]
    b.mesh(xyz,[p.vertices[:] for p in me.polygons],key)
    ev.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(cv)

def shield():
    m,g=material('guardglass','J1  /  加热夹层 · 覆霜前窗',(.037,.081,.113))
    geo=g.node('TexCoord',-1760,40,'车身坐标').outputs['Object']
    pos=g.node('SeparateXYZ',-1450,520,'窗下沿',{0:geo}).outputs[2]
    noise=g.noise(geo,1.93,6.7,.74,-1500,140,'水霜')
    grain=g.noise(geo,23.1,3,.76,-1490,-310,'盐渍')
    p=g.math('MULTIPLY_ADD',noise,.64,-1120,490,'冻结线',False,pos)
    frost=g.rng(p,8.805,9.175,.84,0,-918,530,'退冰')
    pat=g.rng(grain,.53,.785,0,.48,-1120,12,'磨损')
    alpha=g.math('ADD',frost,pat,-720,360,'遮罩',True)
    col=g.mix('MIX',alpha,(.012,.036,.058),(.23,.3,.367),-485,500,'夹层颜色')
    rough=g.rng(alpha,0.,1.,.135,.575,-500,90,'光散射')
    normal=g.node('Bump',-320,-220,'结雾',{'Distance':.007,'Strength':.31,'Height':noise}).outputs[0]
    pr=g.node('BsdfPrincipled',-18,490,'有色玻璃',{'Base Color':col,'Metallic':.54,'Roughness':rough,'Normal':normal,'IOR':1.62,'Coat Weight':.42,'Coat Roughness':.14})
    g.output(pr.outputs[0],240,490)
    return m

def outfit(c,body):
    r=random.Random(71230)
    heads=emit('cold27','J2  /  密封远光灯',(.692,.876,1.),8.4)
    emit('amber23','J3  /  辅助雾灯',(1.,.486,.121),3.9)
    emit('enamel','J4  /  反光牌照',(1.,.659,.245),.94)
    emit('pickup','J5  /  车顶识别带',(.86,.85,.74),.82)
    body.data=body.data.copy()
    glass=shield()
    for i,m in enumerate(body.data.materials):
        if m==MAT['paleled']:body.data.materials[i]=heads
        if m==MAT['windshield']:body.data.materials[i]=glass
    b=Batch()
    def box(x,y,z,a,w,h,key,**kw):
        b.box((x,y,z),(a,w,h),key,**kw)
    def stud(x,y,z,bore=.047):
        b.pipe((x-.011,y,z),(x+.027,y,z),bore*1.42,'dark',10)
        b.pipe((x+.02,y,z),(x+.06,y,z),bore,'silver',6)
    # Lower intake, deep perforated backing and polymer skid panels
    box(24.03,0,4.722,.121,7.05,.771,'void')
    for i in range(-34,35):
        box(24.101,i*.099,4.722,.066,.031,.682,'steel')
    for j in range(5):
        box(24.153,0,4.408+.157*j,.077,6.965,.048,'slate')
    for k in range(-4,5):
        box(24.196,.827*k,4.723,.107,.096,.838,'dark')
    for z in (4.269,5.156):
        box(24.129,0,z,.209,7.262,.079,'hull')
        for k in range(-7,8):stud(24.235,k*.479,z,.029)
    # Winch, chassis ports, heavy towing eyes
    for j in range(-5,6):
        box(23.264,j*.369,3.427,.23,.307,1.068,'slate' if j%2 else 'hull',cut=.06)
        box(23.395,j*.369,3.416,.063,.134,.51,'black')
        for zz in [3.062,3.822]:stud(23.399,j*.369,zz,.043)
    for d in [-1,1]:
        box(23.451,d*3.138,3.392,.196,1.544,.689,'void')
        for z in [3.147,3.659]:box(23.572,d*3.138,z,.12,1.491,.106,'steel')
        for n in range(6):
            box(23.57,d*(2.52+n*.25),3.403,.109,.087,.451,'ochre',rx=d*.496)
        y=4.065*d
        box(23.925,y,4.57,.463,1.024,1.014,'steel',cut=.128)
        box(24.202,y,4.64,.156,.816,.76,'black')
        for side in (-1,1):
            box(24.431,y+side*.219,4.62,.611,.102,.566,'red',cut=.039)
        b.pipe((24.558,y-.374,4.58),(24.558,y+.374,4.58),.098,'chrome',12)
        for hh in (4.261,5.013):
            for yy in (y-.36,y+.36):stud(24.294,yy,hh,.045)
        for yy in (4.682,6.025):
            box(23.883,d*yy,5.092,.215,.146,1.694,'dark',cut=.036)
            for hh in [4.405,5.768]:stud(24.004,d*yy,hh,.057)
        box(23.948,d*5.431,5.253,.085,1.25,.116,'black')
        for k in (-1,0,1):
            box(23.982,d*(5.397+.613*k),5.253,.139,.116,.927,'dark')
        for q in [4.785,5.721]:
            box(23.997,d*5.411,q,.149,1.396,.114,'hull')
        b.tube([(23.335,d*5.86,4.19),(23.81,d*5.86,3.883),(24.133,d*5.86,4.243),(24.133,d*5.86,4.532)],.104,'ochre')
        box(24.119,d*5.412,4.444,.096,1.01,.167,'amber23')
    # Radiator slats and intake mesh, split banks and tank latches
    for k in range(-36,37):
        box(22.888,.0985*k,7.331,.067,.034,1.53,'hull' if k%9==0 else 'dark')
    for j in range(6):
        box(23.038,0,6.72+.272*j,.079,7.219,.044,'silver')
    for k in range(-3,4):
        box(23.089,1.122*k,7.364,.126,.078,1.61,'slate')
    for d in (-1,1):
        for q in [3.524,5.613]:
            box(23.163,q*d,7.339,.177,.135,1.918,'dark',cut=.05)
            for h in [6.551,7.446,8.066]:stud(23.246,q*d,h,.041)
        for k in range(-4,5):
            box(23.155,d*(4.444+k*.192),6.958,.118,.047,.739,'black')
        for k in [-1,0,1]:
            box(23.203,d*4.441,6.958+k*.343,.128,1.678,.08,'dark')
        for k in range(-3,4):
            box(23.158,d*(4.549+.274*k),7.785,.147,.069,.403,'slate')
        for z in (7.559,8.012):
            box(23.21,d*4.56,z,.215,2.026,.084,'silver')
        for zz in [6.862,7.092,7.33]:box(23.136,d*5.445,zz,.141,.302,.054,'black')
        # Shape the upper glass with window gaskets, wiper pivots, heated seams
        for z in [8.618,10.531]:
            box(22.114,2.403*d,z,.158,4.614,.128,'black')
            box(22.186,2.403*d,z+.055,.161,4.587,.042,'steel')
        for k in [0,1]:
            y0=d*(.565+2.19*k)
            b.pipe((21.985,y0,8.679),(22.184,y0,8.679),.108,'dark',10)
            stud(22.18,y0,8.679)
            b.beam((22.193,y0,8.699),(22.175,y0+d*.727,9.635),.049,.067,'steel')
            b.beam((22.176,y0+d*.751,9.048),(22.176,y0+d*.741,10.244),.059,.069,'black')
            b.pipe((22.091,d*(2.202+2.175*k),8.596),(22.091,d*(2.202+2.175*k),10.516),.038,'black',6)
        for k in range(4):
            box(22.005,d*4.855,8.93+k*.416,.145,.216,.146,'steel')
        box(22.313,d*4.741,10.01,.174,.309,1.106,'ochre',cut=.05)
        for j in range(4):stud(22.402,d*4.741,9.604+.26*j,.042)
        box(22.353,d*4.438,10.85,.217,1.075,.213,'black')
        for k in range(3):
            box(22.479,d*(4.135+.324*k),10.87,.039,.238,.104,'amber23')
        # Mirror housing, cab side, snow guards and pipes
        box(20.601,7.266*d,9.521,.1,.676,1.794,'steel')
        for z in (8.961,9.386,9.811,10.236):
            box(20.67,7.278*d,z,.073,.615,.085,'rubber')
        box(20.691,d*7.279,9.974,.086,.556,.138,'orangepos')
        b.beam((20.536,d*5.761,8.534),(20.135,d*7.231,8.766),.093,.084,'steel')
        for h in (5.787,6.882,7.358):
            box(17.316,d*5.864,h,6.764,.158,.173,'dark')
        for x in (14.15,18.14,20.23):
            box(x,d*5.952,7.346,.121,.217,2.1,'steel')
        box(15.215,d*6.028,7.656,.747,.231,.159,'silver')
        box(17.,d*5.942,6.396,4.97,.238,.776,'dark')
        for j in range(17):
            box(14.698+j*.286,d*6.092,6.398,.121,.125,.697,'hull',ry=.289)
        b.tube([(19.599,d*6.706,5.252),(20.05,d*6.706,5.501),(20.05,d*6.706,6.131),(19.838,d*5.671,6.131)],.073,'silver',8)
        for k in range(7):
            x=7.36-k*4.22
            box(x,d*6.707,10.003,.164,.082,4.61,'steel',rx=-d*.079)
            for z in (9.04,11.112,12.282):box(x,d*6.781,z,.25,.114,.195,'silver')
        for x in (13.439,15.676,17.945):
            box(x,d*5.179,11.699,1.637,.587,.418,'hull',cut=.102)
            for h in [-.624,-.18,.18,.624]:
                box(x+h,d*5.493,11.709,.074,.084,.289,'steel')
        b.tube([(11.724,d*5.554,11.644),(11.724,d*5.554,12.222),(18.759,d*5.554,12.222),(18.967,d*5.554,11.59)],.047,'silver')
        # Protect amber roof beacons
        for q in (11.736,12.144):
            box(20.615,d*4.772,q,1.33,1.1,.074,'black',cut=.226)
        for k in range(-1,2):
            box(21.202,d*(4.776+.407*k),11.951,.073,.057,.385,'dark')
        for side in [-1,1]:
            box(18.325,d*(2.366+side*.884),11.907,1.056,.119,1.233,'steel')
        b.pipe((17.413,d*3.321,12.118),(17.413,d*3.321,12.715),.131,'black',10)
        b.pipe((17.413,d*3.321,12.682),(16.831,d*3.321,15.307 if d>0 else 14.278),.035,'steel',6,.018)
    # Small embedded insignia and reflective fleet plate. Text is retained as editable mesh contours.
    for z in [6.473,8.262]:
        box(23.189,0,z,.243,10.99,.115,'steel')
        for k in range(-11,12):stud(23.316,k*.479,z,.035)
    for k in range(-10,11):
        box(22.441,k*.465,11.247,.179,.422,.18,'hull')
        stud(22.543,k*.465,11.248,.032)
        box(22.488,k*.465,11.406,.141,.44,r.uniform(.044,.144),'drift')
    for y,w in [(0,2.163),(-2.488,1.113),(2.488,1.113)]:
        box(21.124,y,11.638,.671,w,.424,'dark',cut=.09)
        for k in range(-2,3):
            box(21.486,y+k*w/5.28,11.688,.135,w*.127,.147,'pickup' if y==0 else 'amber23')
    box(23.252,0,7.321,.181,2.421,1.022,'steel',cut=.073)
    box(23.367,0,7.321,.136,2.297,.888,'black')
    for d in (-1,1):
        box(23.464,1.038*d,7.321,.09,.091,.787,'ochre')
        for z in [7.011,7.622]:stud(23.512,d*1.039,z,.038)
    box(24.119,0,5.707,.167,2.741,.588,'dark',cut=.038)
    box(24.229,0,5.706,.066,2.559,.503,'enamel')
    for d in [-1,1]:
        for z in [5.535,5.878]:stud(24.251,d*1.186,z,.034)
    en=bpy.data.fonts.load('C:/Windows/Fonts/impact.ttf')
    cn=bpy.data.fonts.load('C:/Windows/Fonts/Dengb.ttf')
    facing_plate(b,c,'21',en,23.461,0,7.333,1.117,.638,'pickup')
    for d in (-1,1):
        for k in range(3):
            box(23.47,d*(.659+.102*k),7.323,.067,.046,.461,'enamel' if k==0 else 'ochre',rx=.305*d)
    facing_plate(b,c,'苏 07 · 0021',cn,24.287,0,5.714,2.1,.324,'letter')
    facing_plate(b,c,'运 载 中 心',cn,22.429,0,10.877,5.18,.338,'pickup')
    box(22.327,0,10.876,.152,6.031,.461,'black')
    box(-5.082,6.822,10.115,6.24,.217,2.995,'dark')
    facing_plate(b,c,'21',en,-5.05,6.955,10.056,3.611,2.242,'white',True)
    for font in [en,cn]:
        if font.users==0:bpy.data.fonts.remove(font)
    ob=b.finish('21  /  冷却器、拖钩、网罩与车牌',c)
    ob.parent=body
    mod=ob.modifiers.new('磨圆漆边','BEVEL');mod.width=.014;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.83;mod.use_clamp_overlap=False
    # Sources are sized in metres to give a layered cold sky / warmer viaduct bounce
    for name,power,col,loc,size,target in [
        ('天光',5550,(.596,.778,1.),(38.65,10.48,21.041),13.6,(21.,1.,6.)),
        ('路灯反射',4550,(1.,.521,.241),(20.,-16.,17.),8.712,(22.,0.,8.)),
        ('侧面引导灯',2520,(.474,.683,1.),(3.166,16.68,11.012),9.156,(4.,4.,4.954)),
        ('路面回光',1040,(.703,.76,1.),(34.206,-8.989,3.208),10.107,(21.347,.646,5.623))]:
        l=light(c,'21号车 · '+name,'AREA',power,col,loc,size,target);l.parent=body
        l.data.shape='RECTANGLE';l.data.size_y=size*.446
        l.visible_glossy=True
    return ob

def build(s,data):
    c=coll('11   七号内桥  /  近景精修',s.collection);c.color_tag='COLOR_03'
    body=next(o for o in s.objects if o.name.startswith('07 / 21') and '车速 (m/s)' in o)
    ob=outfit(c,body)
    import spindrift
    spindrift.assemble(s,c,body,ob)
    print('HERO',body.name,len(ob.data.polygons),flush=True)

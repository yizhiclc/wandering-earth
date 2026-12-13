"""Cold terrestrial surface, cloud and cirrus shells over a spherical Earth. Rendered from the same camera as the convoy."""
from setupshot import *
from geodesy import R,EARTH,SUN,UP,maps,camera_only,norm_from_geometry,shell
from surface import pipein
from strata import value
from breach import hide_until
import skyfield
def setup_body(key,label,hue):
    m,g=material(key,label,hue)
    m.cycles.emission_sampling='NONE'
    geo=g.node('NewGeometry',-4465,1483,'观测空间').outputs
    p=geo['Position']
    uv=g.node('TexCoord',-4404,253,'原始经纬').outputs['UV']
    n=norm_from_geometry(g,geo,-4178,1997)
    # Where the camera is grazing the planet, haze dominates both the ocean and the clouds.
    eye=g.vec('DOT_PRODUCT',geo['Incoming'],n,-3586,2374,'视线夹角')
    mu=g.math('MAXIMUM',eye,.0,-3293,2398,'可见半球')
    ls=g.vec('DOT_PRODUCT',n,SUN,-3603,1915,'昼夜分界')
    solar=g.rng(ls,-.201,.917,0,1.,-3327,1885,'太阳高度')
    rr=g.node('VectorMath',-4022,-776,'距发射中心',{0:p},operation='LENGTH').outputs[1]
    return m,g,p,uv,n,mu,ls,solar,rr
def texture(g,id,uv,x,y,label):
    return g.node('TexImage',x,y,label,{0:uv},image=maps(id),interpolation='Linear',extension='REPEAT').outputs[0]
def illuminate(g,solar):
    return g.ramp(solar,[(0.,(.022,.042,.077)),(.071,(.035,.069,.11)),(.132,(.113,.167,.239)),(.172,(.278,.287,.311)),(.233,(.482,.438,.404)),(.314,(.858,.724,.522)),(.452,(1.224,1.017,.768)),(.716,(1.837,1.655,1.343)),(1.,(2.08,1.974,1.701))],-2923,1909,'暮光至正午')
def limb(g,radiance,mu,solar,x,y):
    near=g.ramp(mu,[(0,1.),(.064,.916),(.128,.815),(.221,.533),(.386,.282),(.548,.181),(.75,.121),(1.,.067)],x,y+460,'视线消光')
    blue=g.ramp(mu,[(0,(.296,.626,1.12)),(.091,(.185,.553,.868)),(.221,(.123,.342,.578)),(.451,(.094,.21,.362)),(1.,(.041,.119,.218))],x+293,y+643,'空气散射')
    noon=g.ramp(solar,[(0.,.119),(.132,.276),(.202,.527),(.306,.91),(.622,1.31),(1.,1.57)],x+250,y+264,'白昼大气')
    cloud=g.vec('SCALE',blue,noon,x+521,y+541,'地平色')
    col=g.mix('MIX',near,radiance,cloud,x+786,y+373,'斜程与颜色')
    # Continue the exact atmospheric scattering curve of the sky over grazing terrain.
    ray=g.node('NewGeometry',x+102,y+1473,'逆视线').outputs['Incoming']
    facing=g.vec('DOT_PRODUCT',ray,tuple(-a for a in SUN),x+456,y+1547,'入射方向')
    dawn=g.rng(facing,-.485,.918,.415,1.65,x+731,y+1528,'前向散射')
    exposure=g.rng(solar,.0,.582,.195,1.138,x+862,y+1932,'晨昏线散射')
    raygain=g.math('MULTIPLY',dawn,exposure,x+1108,y+1932,'切线大气')
    flare=g.vec('SCALE',(.712,1.071,1.393),raygain,x+1280,y+1533,'弧光层')
    k=g.rng(mu,.011,.105,.854,0.,x+914,y+954,'地平渐隐')
    return g.mix('MIX',k,col,flare,x+1332,y+1097,'无缝地平')
def glint(g,col,n,turbid,kind):
    # Half-angle sunlight over the ocean ice. Broader secondary lobes along the cirrus sheet.
    view=g.node('NewGeometry',-3734,3455,'拍摄位置').outputs['Incoming']
    half=g.vec('ADD',view,SUN,-3450,3486,'反射角平分')
    half=g.node('VectorMath',-3212,3459,'单位矢量',{0:half},operation='NORMALIZE').outputs[0]
    cosine=g.vec('DOT_PRODUCT',half,n,-2998,3425,'反射角')
    cosine=g.math('MAXIMUM',cosine,.0,-2744,3454,'向光面')
    sharp=g.math('POWER',cosine,157.6 if kind==0 else 37.3,-2377,3589,'波光')
    long=g.math('POWER',cosine,10.87,-2379,3255,'暖色边缘')
    wax=g.math('MULTIPLY_ADD',sharp,4.292 if kind==0 else 1.134,-1986,3565,'太阳反照',False,long)
    scatter=g.math('MULTIPLY',wax,turbid,-1716,3383,'云海')
    gold=g.vec('SCALE',[(1.008,.697,.395),(.679,.547,.367),(.387,.318,.247)][kind],scatter,-1323,3322,'冰晶光带')
    return g.vec('ADD',gold,col,-40,2866,'日照合成')
def ground():
    m,g,p,uv,n,mu,ls,sun,rr=setup_body('worldskin','G01  /  地球表面 · 冻土与冰洋',(.092,.155,.253))
    light=illuminate(g,sun)
    day=texture(g,'day',uv,-3990,968,'地表色')
    h=texture(g,'elev',uv,-3990,525,'海平面与地形')
    city=texture(g,'city',uv,-3914,-56,'人造光源')
    height=g.node('SeparateColor',-3520,449,'海拔采样',{0:h}).outputs[0]
    land=g.rng(height,.0017,.022,0.,1.,-3283,401,'大陆掩膜')
    albedo=g.ramp(height,[(0,(.093,.146,.199)),(.031,(.152,.181,.199)),(.111,(.317,.307,.282)),(.229,(.356,.323,.29)),(.401,(.498,.512,.547)),(.675,(.758,.777,.813)),(1,(.862,.869,.874))],-2713,661,'风化岩色')
    topo=g.mix('MIX',.582,albedo,day,-2322,743,'大地')
    # Deposited ice spans the shelves. Fine icy features are computed in world meters.
    a=g.noise(p,.00000283,5.64,.51,-3684,-630,'冰缘与陆架',.551)
    b=g.noise(p,.0000421,4.16,.533,-3684,-1104,'冰川与沟壑',.394)
    icefract=g.math('MULTIPLY_ADD',b,.252,-3338,-629,'冰堆积',False,a)
    ice=g.ramp(icefract,[(0,(.005,.012,.041)),(.429,(.004,.021,.052)),(.584,(.008,.039,.096)),(.668,(.015,.064,.138)),(.741,(.03,.092,.166)),(.795,(.057,.156,.228)),(.929,(.238,.41,.526)),(1.,(.87,.889,.927))],-2980,-634,'冬海')
    mapskin=g.mix('MIX',land,ice,topo,-2011,536,'陆海线')
    grain=g.rng(b,.347,.706,.877,1.122,-2717,-316,'地形明暗')
    rock=g.mix('MULTIPLY',.835,mapskin,grain,-1694,606,'风蚀')
    local=g.rng(rr,74120,318000,1.,0.,-3112,-1543,'冰原连续地带')
    plateau=g.ramp(icefract,[(0.,(.087,.12,.193)),(.411,(.125,.196,.275)),(.627,(.226,.322,.45)),(.785,(.477,.581,.669)),(1.,(.765,.821,.865))],-2757,-1366,'近场冰雪')
    snow=g.mix('MIX',local,rock,plateau,-1346,346,'地表过渡')
    # Offset shadow map toward solar incidence. The separate cloud shell provides actual parallax.
    off=g.vec('ADD',uv,(-.000041,.001246,0),-3142,-2016,'风影偏移')
    cloud=texture(g,'cloud',off,-2881,-2016,'云投影')
    c=g.rng(cloud,.061,.748,.953,.281,-2423,-1959,'积云遮蔽')
    calc=g.mix('MULTIPLY',1.,snow,light,-1049,745,'日照')
    shade=g.mix('MULTIPLY',.882,calc,c,-810,671,'阴影')
    # Twilight glints on ice, and a restrained warm network on the night side
    nv=g.vec('DOT_PRODUCT',n,SUN,-2740,1362,'光源')
    th=g.rng(ls,-.218,.128,1.,0.,-2128,1465,'夜间权重')
    high=g.math('POWER',city,1.42,-1935,-361,'城市亮度')
    glow=g.math('MULTIPLY',high,th,-1594,-341,'夜间辐射')
    tungsten=g.vec('SCALE',(.947,.412,.195),glow,-994,-184,'夜灯')
    sunlit=g.vec('ADD',shade,tungsten,-416,526,'行星表面')
    sparkle=g.rng(a,.316,.731,.093,.585,-1312,2071,'水面波纹')
    channel=g.rng(land,.0,1.,.696,.14,-1134,2526,'冰面开裂')
    reflection=g.math('MULTIPLY',sparkle,channel,-927,2174,'高光')
    sunlit=glint(g,sunlit,n,reflection,0)
    col=limb(g,sunlit,mu,sun,271,1398)
    em=g.node('Emission',1910,1060,'光谱',{'Color':col,'Strength':1.0})
    g.output(em.outputs[0],2193,1070)
    return m
def clouds(high=False):
    m,g,p,uv,n,mu,ls,sun,rr=setup_body('cirrus' if high else 'cloudskin',('G03  /  高空卷云' if high else 'G02  /  对流云层'),(.52,.566,.626))
    light=illuminate(g,sun)
    lens=g.rng(rr,153000.,1950000.,0.,1.,-3976,-2352,'区域至全球')
    drift=g.vec('ADD',uv,(.037,-.163,0.),-4478,426,'高空流系错位')
    raw=texture(g,'cloud',drift if high else uv,-4034,706,'全球云覆盖')
    basis=g.node('SeparateColor',-3635,693,'吸收率',{0:raw}).outputs[0]
    # Weather systems expanded well beyond native texel density near the launch site
    if high:
        wind=g.vec('MULTIPLY',p,(.0000148,.0000544,.0000491),-3623,-424,'高空风切')
        mid=g.noise(wind,1.,6.57,.673,-3369,-268,'辐合卷云',.83)
        small=g.noise(wind,5.71,4.37,.641,-3358,-725,'高空气流',.83)
    else:
        wind=p
        mid=g.noise(p, .0000092,5.42,.523,-3392,-242,'上升暖流',.328)
        small=g.noise(p,.000059,4.04,.548,-3391,-683,'云头',.315)
    veryfine=g.noise(p,.000374,3.12,.576,-3377,-1099,'冰晶粒度',.18)
    # Synoptic weather adds clear lanes through the smaller cloud decks.
    storm=g.noise(n,8.21 if high else 6.66,6.25,.559,-3510,-2744,'行星风系',.729)
    patch=g.rng(storm,.264,.716,-.371,.311,-3105,-2764,'锋面')
    coverage=g.math('MULTIPLY',basis,.821,-3260,502,'全球水汽')
    weather=g.math('ADD',coverage,patch,-3021,727,'气候带')
    waves=g.math('MULTIPLY_ADD',mid,.915,-2920,277,'暖湿气团',False,weather)
    curls=g.math('MULTIPLY_ADD',small,.527,-2665,261,'云柱与云缝',False,waves)
    vap=g.math('MULTIPLY_ADD',veryfine,.223,-2380,283,'冰晶',False,curls)
    mass=g.rng(vap,1.227 if high else .967,1.619 if high else 1.324,.0,.379 if high else .954,-2116,260,'云水量')
    # The synoptic field takes over at a distance. Preserve cyclone edges from the measured NASA coverage map.
    layers=g.math('MULTIPLY_ADD',small,.218,-2627,-2612,'云层错落',False,basis)
    det=g.rng(layers,.134 if not high else .21,.783 if not high else .84,0.,.95 if not high else .413,-2326,-2282,'全球风暴带')
    far=g.rng(lens,0.,1.,.122,.858 if not high else .797,-2527,-3029,'大气分辨率')
    mass=g.mix('MIX',far,mass,det,-1927,-3023,'纬向环流')
    # Return progressively from the simulated regional sky to the global cloud field.
    centre=g.rng(rr,71400 if high else 36900,143000 if high else 93100,0.,1.,-3128,-1512,'局地净空')
    seam=g.rng(rr,71500,144000,.146 if not high else .047,.0,-2821,-1511,'风暴前沿')
    comb=g.math('ADD',mass,seam,-1872,276,'风暴',True)
    # Grazing rays accumulate more cloud cover.
    airmass=g.rng(mu,.034,.572,1.58,1.,-1983,895,'斜向光程')
    comb=g.math('MULTIPLY',comb,airmass,-1678,728,'累积密度',True)
    alpha=g.math('MULTIPLY',comb,centre,-1354,425,'云层覆盖')
    # Estimate fine directional shadowing by probing upstream optical depth in three dimensions.
    if high:
        u=g.vec('ADD',wind,(.031,-.091,.017),-2993,-2034,'太阳散射')
        tot=g.noise(u,1.,6.57,.673,-2734,-2006,'卷丝下洗',.83)
    else:
        u=g.vec('ADD',wind,(1161.,-7147.,1143.),-2971,-1984,'太阳散射')
        tot=g.noise(u, .0000092,5.42,.523,-2734,-2006,'云顶消光',.328)
    diff=g.math('SUBTRACT',mid,tot,-2467,-1229,'拂晓的背光面')
    contrast=g.math('MULTIPLY_ADD',diff,1.61,-2203,-1193,'云头微光',False,small)
    tex=g.math('MULTIPLY_ADD',veryfine,.231,-1951,-1050,'亚像素粗糙度',False,contrast)
    texture_detail=g.rng(lens,0.,1.,.178,.788,-1773,-1817,'高空漫反射')
    lit=g.rng(basis,0.,.861,.57,.941,-1790,-2321,'云顶反照率')
    tone=g.mix('MIX',texture_detail,tex,lit,-1496,-1466,'积云体积')
    shade=g.ramp(tone,[(0.,(.035,.071,.115)),(.257,(.079,.135,.196)),(.471,(.149,.227,.313)),(.672,(.481,.533,.582)),(.831,(.951,.951,.946)),(1.,(1.234,1.196,1.18))],-1578,-885,'光学明暗')
    glow=g.mix('MULTIPLY',1.,shade,light,-1026,1036,'云层投光')
    col=limb(g,glint(g,glow,n,shade,2 if high else 1),mu,sun,-656,1655)
    em=g.node('Emission',549,998,'天空辐射',{'Color':col,'Strength':.912 if high else 1.033})
    tr=g.node('BsdfTransparent',552,680,'云缝')
    mix=g.node('MixShader',871,886,'层状气象',{0:alpha,1:tr.outputs[0],2:em.outputs[0]})
    g.output(mix.outputs[0],1119,897)
    return m

def meet(s):
    # Bend the original terrain mesh only in its outer reaches. Its final annulus falls BELOW the sphere.
    o=next(o for o in s.objects if o.name.startswith('坝外  •  冰原与远峰'))
    m=o.data;arr=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',arr)
    q=arr.reshape(-1,3);r=np.linalg.norm(q[:,:2].astype(np.float64),axis=1)
    a=np.clip((r-74800)/44200,0.,1.);a=a*a*(3.-2.*a)
    level=np.sqrt((R-1380)**2-r*r)-R
    q[:,2]=q[:,2]*(1.-a)+level*a
    m.vertices.foreach_set('co',q.ravel());m.update()
    print('REGIONAL MERGE',len(q),round(r.max()),flush=True)
def build(s,data):
    c=coll('13   地球  /  地表、云层与晨昏线',s.collection);c.color_tag='COLOR_05'
    shell(c,'01   地球  /  半径 6 371 km',ground(),-476,896,27.35,'SOLID')
    shell(c,'02   全球对流云  /  10.85 km',clouds(),10850,768,27.35)
    shell(c,'03   高空卷云  /  17.65 km',clouds(True),17650,576,27.35)
    meet(s)
    skyfield.apply(s,data)
    s['地球参考系']='地表原点 121.47°E · 1.626°S，局部坐标 +X 向西，+Y 向南，+Z 天顶。半径 6371 km。'
    print('GLOBE',len(c.objects),flush=True)

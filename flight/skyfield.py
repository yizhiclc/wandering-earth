"""Altitude-dependent rayleigh falloff on camera rays; local light sampling is kept intact."""
from setupshot import *
from strata import value
from surface import pipein
from geodesy import R,SUN,maps
def apply(s,data):
    f=Nodes(s.world.node_tree,False)
    bg=f.g.nodes['辐射背景'];orig=bg.inputs['Color'].links[0].from_socket
    ray=f.g.nodes['出射方向'].outputs[0]
    # Track the camera relative to the planet centre; no frame handlers are needed on playback.
    cam=f.node('CombineXYZ',-1938,2900,'地心至摄影机')
    for row in data:
        if row['frame']%3 or row['t']<23:continue
        for k,v in enumerate((np.array(row['pos'])+[0,0,R])/R):
            sock=cam.inputs[k];sock.default_value=float(v);sock.keyframe_insert('default_value',frame=row['frame'])
    cp=cam.outputs[0]
    dot=f.vec('DOT_PRODUCT',ray,cp,-1674,2950,'地平线仰角')
    a=f.math('MINIMUM',dot,0.,-1430,2870,'负投影')
    v=f.vec('SCALE',ray,a,-1220,2790,'切线投影')
    near=f.vec('SUBTRACT',cp,v,-1025,3010,'最近点')
    r=f.node('VectorMath',-775,2952,'视线至地心',{0:near},operation='LENGTH').outputs[1]
    zen=f.rng(dot,-.036,.447,1.,.067,-591,3582,'大气斜程')
    h=f.rng(r,1.,1.+155000/R,0,1.,-547,3020,'光程高度')
    power=f.ramp(h,[(0,1.415),(.064,1.289),(.112,.951),(.19,.578),(.281,.343),(.42,.143),(.67,.0384),(.84,.0104),(1.,0.)],-303,3012,'高空密度')
    facing=f.vec('DOT_PRODUCT',ray,SUN,-736,3861,'太阳方向')
    dawn=f.rng(facing,-.485,.918,.415,1.65,-487,3876,'前向散射')
    lit=f.math('MULTIPLY',zen,dawn,-136,3644,'光程亮度')
    hue=f.ramp(h,[(0,(.579,.801,1.)),(.075,(.165,.652,.924)),(.154,(.043,.54,.938)),(.282,(.024,.255,.741)),(.467,(.016,.105,.426)),(1.,(.014,.062,.22))],-55,2712,'蓝弧光')
    two=f.math('MULTIPLY',lit,power,176,3355,'气辉')
    light=f.vec('DOT_PRODUCT',near,SUN,-682,4376,'边缘昼夜线')
    exposure=f.rng(light,-.201,.451,.195,1.134,-232,4127,'大气入射')
    total=f.math('MULTIPLY',two,exposure,297,3963,'光照余晖')
    air=f.vec('SCALE',hue,total,569,3084,'地平线')
    # A tilted galactic plane, very faint against the limb.
    rot=f.node('VectorRotate',-1380,1930,'银河倾角',{'Vector':ray,'Rotation':(1.442,.143,-.788)},rotation_type='EULER_XYZ')
    star=f.node('TexEnvironment',-1064,1950,'星图 · NASA SVS',{'Vector':rot.outputs[0]},image=maps('star'),interpolation='Linear',projection='EQUIRECTANGULAR').outputs[0]
    strength=value(f,-793,1662,'星光曝光',[(27.5,0.),(30.,.026),(31.5,.063),(35,.083),(39,.165),(46,.174)])
    milky=f.vec('SCALE',star,strength,-502,1939,'星光')
    col=f.vec('ADD',milky,(.00262,.004271,.008938),-112,2058,'深空底色')
    height=f.rng(r,1.,1.18,0,1.,-592,4785,'地外薄雾')
    envelope=f.ramp(height,[(0.,.737),(.076,.837),(.123,.761),(.276,.451),(.472,.187),(.682,.061),(1,.0)],-332,4805,'稀疏气辉')
    z=f.vec('MULTIPLY',near,(6.81,8.757,3.17),-2874,5408,'随纬线延伸')
    z2=f.vec('MULTIPLY',near,(14.7,26.4,21.7),-2842,4996,'微小彗云')
    vap=f.noise(z,1.,6.3,.596,-2454,5724,'沿弧气流',.704)
    wisps=f.noise(z2,1.82,4.31,.614,-2426,5031,'边缘破碎',.55)
    body=f.math('MULTIPLY_ADD',wisps,.426,-2006,5588,'极薄气体',False,vap)
    mask=f.rng(body,.526,.982,.02,1.3,-1610,5687,'掠射星尘')
    haze=f.math('MULTIPLY',envelope,mask,-13,5449,'行星弧光')
    gain=value(f,-971,5604,'远空亮度',[(28.,0.),(32.5,.063),(35.,.182),(37.5,.307),(39.,.421),(42.,.534),(46.,.721)])
    haze=f.math('MULTIPLY',haze,gain,264,5433,'星尘能量')
    dusk=f.vec('DOT_PRODUCT',near,SUN,-785,6255,'昼夜轴')
    scat=f.rng(dusk,-.65,.94,.065,1.33,-343,6230,'太阳方向')
    ash=f.math('MULTIPLY',haze,scat,486,5575,'稀薄层日照')
    rgb=f.ramp(dusk,[(0.,(.027,.125,.213)),(.243,(.048,.185,.328)),(.702,(.213,.304,.393)),(1.,(.376,.376,.362))],166,6093,'日出')
    corona=f.vec('SCALE',rgb,ash,762,5570,'气流')
    haze0=f.vec('ADD',corona,air,698,3252,'光圈')
    out=f.vec('ADD',col,haze0,974,2598,'近地空间')
    blend=value(f,846,1990,'穿越对流层',[(0.,0.),(27.,0.),(28.5,.54),(29.5,1.)])
    mix=f.mix('MIX',blend,orig,out,1125,1580,'大气过渡')
    pipein(f.g,bg.inputs['Color'],mix)
    print('STAR MAP',flush=True)

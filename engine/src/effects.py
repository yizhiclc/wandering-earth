"""Procedural volumetric ion column, halo & terrain weather."""
import math,random,sys,bpy
from math import *
from kit import *
from surface import Nodes,material,emit,pipein
from shoot import light,aim
def anim(f,x,y,lab,start,end):
    value=f.node('Value',x,y,lab).outputs[0]
    for t,k in [(-25,start),(195,end)]:
        value.default_value=k
        value.keyframe_insert('default_value',frame=t)
    return value
def advance(f,p,x,y,z,xpos,ypos):
    v=f.node('CombineXYZ',xpos,ypos,'平移',{0:x,1:y,2:z}).outputs[0]
    return f.vec('ADD',p,v,xpos+210,ypos,'对流')
def volmesh(ob,shadow=False):
    ob.display_type='WIRE'
    ob.visible_shadow=shadow
    ob.visible_diffuse=False
    ob.visible_glossy=False
    ob.visible_transmission=False
    ob.visible_volume_scatter=False
    ob.show_wire=False
    ob.hide_select=True
    return ob
def power_column(col):
    # all emission fields computed in world space, genuine volume with zero scattering
    m,f=material('beam','V01  ·  电离束 / 高频辉丝',(.374,.71,1))
    m.cycles.emission_sampling='NONE'
    m.cycles.volume_step_rate=.36
    p=f.node('NewGeometry',-2350,720,'行星坐标').outputs['Position']
    h=f.node('SeparateXYZ',-2040,795,'绝对高度',{0:p}).outputs[2]
    ztime=anim(f,-2450,-510,'轴向速度',8355,-14432)
    timeH=anim(f,-2450,-880,'卷吸涡流',1003,-2000)
    a=advance(f,p,0,0,ztime,-2110,-530)
    b=advance(f,p,0,0,timeH,-2110,-998)
    pc=f.vec('MULTIPLY',b,(.0011,.0011,.00052),-1590,-780,'高温剪切层')
    wrp=f.node('TexNoise',-1350,-687,'折射扰动',{0:pc,'Scale':1.,'Detail':4.8,'Roughness':.548}).outputs[1]
    off=f.vec('SUBTRACT',wrp,(.5,.5,.5),-1120,-701)
    off=f.vec('SCALE',off,739,-910,-701)
    v=f.vec('ADD',a,off,-670,-466,'轴向丝流')
    fine=f.vec('MULTIPLY',v,(.0116,.0116,.000169),-450,-950,'超细辉线')
    long=f.vec('MULTIPLY',v,(.0021,.0021,.000075),-450,-590,'等离子细流')
    con=f.noise(long,1.,5,.52,-219,-526,'流速变化',.22)
    spark=f.noise(fine,1.,3,.45,-219,-940,'轴向纹理',.18)
    fcomb=f.math('MULTIPLY_ADD',spark,.32,24,-506,'丝束细节',False,con)
    texture=f.ramp(fcomb,[(.32,.032),(.512,.066),(.582,.23),(.689,.545),(.765,1.42),(.825,4.4),(.923,9.4)],257,-497,'离子束度')
    # projected radius (independent of altitude)
    rpos=f.vec('MULTIPLY',v,(1,1,0),-408,205,'截面')
    r=f.node('VectorMath',-150,228,'径向距离',{0:rpos},operation='LENGTH').outputs['Value']
    # expands slowly and is pinched right at the nozzle
    rscale=f.rng(h,7330,24850,.000441,.000357,-1475,962,'扩散半径')
    rn=f.math('MULTIPLY',r,rscale,71,161,'单位半径')
    mask=f.ramp(rn,[(0,1.05),(.19,.95),(.34,1.1),(.56,.91),(.691,.709),(.783,.45),(.891,.19),(.979,.037),(1,.022)],328,532,'截面能量')
    edge=f.rng(rn,.827,1.155,1,0,324,56,'电离边沿')
    drop=f.rng(h,7260,8790,.054,1.,-1455,655,'离开热端')
    guide=f.rng(h,25000,52000,1,.28,-1150,800,'远距衰减')
    out=f.math('MULTIPLY',guide,drop,-870,812,'喷射窗口')
    am=f.math('MULTIPLY',texture,mask,614,167,'纹理 × 回落')
    factor=f.math('MULTIPLY',am,edge,832,155)
    mag=f.math('MULTIPLY',factor,out,1050,155)
    pulse=f.math('MULTIPLY',mag,.00199,1230,155,'功率 · 线性辐射')
    cold=f.ramp(rn,[(.02,(.134,.51,1)),(.49,(.077,.39,1)),(.76,(.047,.362,1)),(.95,(.015,.15,1))],350,934,'束芯至蓝焰')
    hot=f.rng(h,7310,9250,0,1,-900,1230,'离子温度')
    blue=f.vec('SCALE',cold,hot,722,1036)
    orange=f.vec('SCALE',(1,.238,.171),f.math('SUBTRACT',1,hot,274,1340),719,1388)
    hue=f.vec('ADD',orange,blue,1091,1002,'进动光谱')
    emitnode=f.node('VolumePrincipled',1476,710,'体发光 · 无表面',{'Density':0,'Emission Color':hue,'Emission Strength':pulse})
    f.output(emitnode.outputs[0],1820,634,'Volume')
    # expanding column volume, cap far beyond all shooting angles
    b=Batch()
    b.pipe((0,0,7200),(0,0,54500),2860,'beam',80,r2=4030)
    ob=volmesh(b.finish('01  等离子流场 · 高温辉丝',col))
    ob['辐射控制']='V01 体积材质内「功率 · 线性辐射」；真实体积，时间轴控制流动'
    return ob
def plasma_filaments(col):
    rng=random.Random(421)
    # Longitudinal frayed bright rays with soft breakup and tapered tips
    m,f=material('ionray','V02  ·  高频电弧碎屑',(.24,.61,1))
    m.cycles.emission_sampling='NONE'
    pos=f.node('NewGeometry',-970,200,'世界坐标').outputs['Position']
    z=f.node('SeparateXYZ',-710,510,'高度',{0:pos}).outputs[2]
    t=anim(f,-1250,-550,'热流推移',25000,-42000)
    co=advance(f,pos,0,0,t,-969,-298)
    x=f.vec('MULTIPLY',co,(.002,.002,.000375),-505,-265,'丝束拉伸')
    n=f.noise(x,1,3,.54,-308,-254,'电弧')
    gain=f.ramp(n,[(.3,.035),(.47,.54),(.548,1.8),(.665,6),(.767,19)],-68,-199,'细丝')
    mask=f.rng(z,7390,9120,.02,.87,-369,420,'喷口渐隐')
    mix=f.math('MULTIPLY',gain,mask,230,174)
    e=f.node('Emission',446,193,'辉光',{'Color':(.31,.675,1),'Strength':mix})
    tr=f.node('BsdfTransparent',438,-44,'透射')
    add=f.node('AddShader',681,130,'叠加',{0:tr.outputs[0],1:e.outputs[0]})
    f.output(add.outputs[0],910,130)
    # break continuous ribbons into clusters
    b=Batch()
    for i in range(26):
        a=rng.uniform(0,tau)
        r=rng.uniform(690,2190)
        for j in range(rng.randrange(3,9)):
            aa=a+rng.gauss(0,.027)
            rr=r+rng.gauss(0,58)
            w=rng.triangular(.8,10.,1.6)
            t=rng.uniform(12600,42000)
            base=rng.uniform(7290,10000)
            drift=rng.uniform(.0015,.025)
            coords=[]
            for k in range(26):
                u=k/25
                z=base+u*(t-base)
                rad=rr+(z-base)*drift+sin(7*u+i)*7.8
                angle=aa+sin(13*u+i*j)*.0015
                width=max(.01,w*min(1,u*14,(1-u)*12))
                coords.extend([polar(rad,angle+h*width/rad,z) for h in [-1,1]])
            b.mesh(coords,[(k,k+1,k+3,k+2) for k in range(0,50,2)],'ionray')
    volmesh(b.finish('02  细束电弧 · 亮核',col))
def plume_lights(col):
    data=[(8220,2.4e8,1150,(1,.096,.013)),(9100,1.05e9,1380,(.153,.595,1)),(10100,3.9e9,1680,(.103,.554,1)),(12900,5.37e9,1820,(.16,.544,1)),(17100,4.15e9,2230,(.113,.403,1))]
    for i,(z,p,r,c) in enumerate(data):light(col,'电弧照明 %02d'%i,'POINT',p,c,(0,0,z),r)
    for j in range(7):
        a=pi/2+tau*j/7
        light(col,'热端 · 回火 %02d'%j,'POINT',1.05e7,(1,.104,.023),polar(1780,a,7812),286)
def glow(parent):
    gas=coll('07   离子喷流   /   光柱与辉丝',parent)
    gas.color_tag='COLOR_05'
    power_column(gas)
    plasma_filaments(gas)
    plume_lights(gas)
    return gas

"""Surface scale, ice grains and tire billow at the head of the convoy."""
from setupshot import *
from surface import emit,pipein
import random
def stains(body,face):
    shared={}
    for ob in [body,face]:
        for ii,m in enumerate(ob.data.materials):
            if m in shared:ob.data.materials[ii]=shared[m];continue
            key=m.get('material_code','')
            if not m.name.startswith('M') or key in ('letter','void','ivory','chrome','silver'):continue
            mat=m.copy()
            mat.name='21  /  盐渍与风化 · '+m.name[6:]
            if 'material_code' in mat:del mat['material_code']
            shared[m]=mat;ob.data.materials[ii]=mat
            f=Nodes(mat.node_tree,False)
            pr=next(x for x in f.g.nodes if x.type=='GROUP')
            orig=pr.inputs[0].default_value[:]
            color=tuple(v*.9 for v in orig[:3])
            pos=f.node('TexCoord',-2920,269,'本车坐标').outputs['Object']
            z=f.node('SeparateXYZ',-2610,540,'车身高度',{0:pos}).outputs[2]
            coat=f.rng(z,3.25,10.2,.37,.078,-2330,680,'积灰')
            v=f.vec('MULTIPLY',pos,(4.56,4.56,.766),-2670,40,'顺车体冲刷')
            grain=f.noise(pos,8.6,3.6,.685,-2390,-411,'风沙')
            rust=f.noise(v,1.,4.6,.634,-2350,132,'雨迹',.26)
            pat=f.noise(pos,.623,4,.619,-2280,412,'冰水')
            mm=f.math('MULTIPLY_ADD',pat,.54,-2010,203,'不均匀沉积',False,rust)
            mm=f.math('MULTIPLY_ADD',grain,.566,-1730,197,'风化',False,mm)
            dirt=f.rng(mm,.826,1.226,.105,1.207,-1470,220,'擦洗后车漆')
            ca=f.mix('MULTIPLY',.81,color,dirt,-1200,280,'金属漆')
            sal=f.math('MULTIPLY',coat,f.rng(grain,.473,.675,0,1,-1660,-88),-1400,-94,'溅雪')
            ci=f.mix('MIX',sal,ca,(.278,.253,.226),-925,280,'冻结盐渍')
            scratch=f.rng(mm,1.188,1.39,0.,.72,-1180,-57,'破损边缘')
            paint=f.mix('MIX',scratch,ci,(.314,.327,.351),-646,300,'磨穿的底漆')
            pipein(f.g,pr.inputs[0],paint)
            pr.inputs[4].default_value=.08 if ob==face else .041
            pr.inputs[5].default_value=.33
            pr.inputs[3].default_value*=.56
def chips(s,c,base):
    # Airborne ice in three depth strata, propelled by crosswind in bridge coordinates.
    rng=random.Random(56673)
    emit('icea','J6  /  霜雾 · 近光',(.684,.818,1),1.49)
    emit('iceb','J7  /  霜雾 · 远光',(.465,.606,.71),.595)
    for i in range(3):
        b=Batch()
        dx,dy,dz=[(-4.35,-9.8,-2.169),(-3.484,-13.44,-3.457),(-1.5,-5.924,-2.591)][i]
        for _ in range(2400):
            x=rng.uniform(-82,216);y=rng.uniform(-30,64);z=rng.uniform(1.5,47)
            w=rng.uniform(.006,.024)
            length=rng.uniform(.032,.173)
            key='icea' if rng.random()<.186 else 'iceb'
            a=(x,y,z);b.poly([(x,y-w,z-w),(x,y+w,z+w),(x+length*.267,y+length,z+length*.32),(x+length*.229,y+length-w,z+length*.32-w)],key)
        o=b.finish('桥面风雪  /  冰晶 %d'%(i+1),c)
        o.parent=base.parent;o.visible_glossy=False;o.visible_shadow=False;o.visible_diffuse=False
        for t in (-.1,8.5):
            o.location=(10690+dx*t,-56.+dy*t,700.5+dz*t)
            o.keyframe_insert('location',frame=T(t))
        linear(o)
def tirewake(s,c,body):
    m,f=material('tirewake','J8  /  后轮扬起的雪尘',(.385,.596,.788))
    m.cycles.emission_sampling='NONE'
    geo=f.node('TexCoord',-2045,98,'后轴空间').outputs['Generated']
    v=f.vec('SUBTRACT',geo,(.5,.5,.5),-1810,422)
    d=f.node('VectorMath',-1590,451,'横截面',{0:v},operation='LENGTH').outputs[1]
    a=f.rng(d,.109,.504,.85,0,-1320,523,'尾迹')
    t=f.node('Value',-2045,-269,'侧向湍流').outputs[0]
    for k,val in [(0,0),(194,3.115)]:
        t.default_value=val;t.keyframe_insert('default_value',frame=k)
    co=f.node('CombineXYZ',-1730,-306,'气旋',{0:t}).outputs[0]
    b=f.vec('MULTIPLY',geo,(4.534,1.624,1.499),-1630,35)
    n=f.noise(f.vec('ADD',b,co,-1450,-10),1.4,5.4,.589,-1260,-16,'飞扬雪雾',.615)
    amount=f.rng(n,.392,.672,0,.038,-980,116)
    dens=f.math('MULTIPLY',amount,a,-723,321,'透射密度')
    power=f.math('MULTIPLY',dens,.315,-429,14)
    v=f.node('VolumePrincipled',-133,262,'扬雪',{'Density':dens,'Color':(.431,.579,.782),'Anisotropy':.3,'Emission Color':(.45,.69,.983),'Emission Strength':power})
    f.output(v.outputs[0],130,274,'Volume')
    for side in (-1,1):
        b=Batch();b.box((0,0,0),(39.148,6.16,3.404),'tirewake')
        o=b.finish('车轮扬雪  /  '+('左' if side==1 else '右'),c);o.parent=body;o.location=(-6.45,side*6.602,1.914)
        o.display_type='WIRE';o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_volume_scatter=False
def assemble(s,c,body,ob):
    stains(body,ob);chips(s,c,body);tirewake(s,c,body)

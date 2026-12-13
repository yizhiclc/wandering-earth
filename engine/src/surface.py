import bpy,math,os
from kit import *
from pathlib import Path
home=Path(__file__).parent
def rgba(x):
    if isinstance(x,(float,int)):return (x,x,x,1)
    if len(x)==3:return (*x,1)
    return x
def pipein(g,sock,value):
    if isinstance(value,bpy.types.NodeSocket):
        g.links.new(value,sock)
    else:
        if sock.type=='RGBA':value=rgba(value)
        sock.default_value=value
class Nodes:
    def __init__(self, tree, clear=True):
        self.g=tree
        if clear:self.g.nodes.clear()
    def node(self,kind,x=0,y=0,label='',params=None,**kw):
        if not (kind.startswith('Compositor') or kind.startswith('GeometryNode') or kind.startswith('Node')):kind='ShaderNode'+kind
        n=self.g.nodes.new(kind)
        n.location=(x,y)
        if label:
            n.label=label
            n.name=label
        for k,v in kw.items():setattr(n,k,v)
        if params:
            for key,v in params.items():pipein(self.g,n.inputs[key],v)
        return n
    def math(self,op,a,b=None,x=0,y=0,name='',clamp=False,c=None):
        pa={0:a}
        if b is not None:pa[1]=b
        if c is not None:pa[2]=c
        return self.node('Math',x,y,name,pa,operation=op,use_clamp=clamp).outputs[0]
    def vec(self,op,a,b,x,y,name=''):
        return self.node('VectorMath',x,y,name,{0:a,3 if op=='SCALE' else 1:b},operation=op).outputs[1 if op in ['LENGTH','DISTANCE','DOT_PRODUCT'] else 0]
    def rng(self,v,lo,hi,l,h,x,y,name='',clamp=True):
        return self.node('MapRange',x,y,name,{0:v,1:lo,2:hi,3:l,4:h},clamp=clamp).outputs[0]
    def mix(self,op,f,a,b,x,y,name=''):
        return self.node('MixRGB',x,y,name,{0:f,1:a,2:b},blend_type=op).outputs[0]
    def noise(self,v,sc,de,ro,x,y,name='',dist=0.0):
        return self.node('TexNoise',x,y,name,{0:v,'Scale':sc,'Detail':de,'Roughness':ro,'Distortion':dist}).outputs[0]
    def ramp(self,inp,entries,x,y,label='',interp='LINEAR'):
        n=self.node('ValToRGB',x,y,label,{0:inp})
        n.color_ramp.interpolation=interp
        e=n.color_ramp.elements
        e[0].position=entries[0][0];e[0].color=rgba(entries[0][1])
        e[1].position=entries[-1][0];e[1].color=rgba(entries[-1][1])
        for pos,col in entries[1:-1]:e.new(pos).color=rgba(col)
        return n.outputs[0]
    def output(self,s,x,y,port='Surface',label=''):
        return self.node('OutputMaterial',x,y,label,{port:s})
def material(key,name,color=(.2,.2,.2)):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=rgba(color)
    MAT[key]=mat
    return mat,Nodes(mat.node_tree)
def hull_group(tex,industrial):
    g=bpy.data.node_groups.new('风化层  /  '+('机件与散热格栅' if industrial else '分块装甲与冰蚀'),'ShaderNodeTree')
    f=Nodes(g)
    for name,typ in [('漆面','Color'),('金属度','Float'),('基础糙度','Float'),('霜雪量','Float'),('分块尺度','Float'),('纹理对比','Float')]:
        g.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+typ)
    g.interface.new_socket(name='材质',in_out='OUTPUT',socket_type='NodeSocketShader')
    p=f.node('NodeGroupInput',-460,1320,'涂装参数').outputs
    geom=f.node('NewGeometry',-1710,230,'环境取样').outputs
    obj=f.node('TexCoord',-1710,710,'贴附至机身').outputs['Object']
    proj=f.vec('SCALE',obj,p[4],-1200,920,'公制贴图')
    s=f.node('TexImage',-930,920,'非重复舱段细节',{0:proj},image=tex,interpolation='Linear',projection='BOX',projection_blend=.09)
    c=f.node('SeparateColor',-620,900,'色差 · 高度 · 磨砂',{0:s.outputs[0]}).outputs
    grain=f.vec('MULTIPLY',geom['Position'],(.063,.063,.0042),-1470,-80,'竖向风蚀')
    weather=f.noise(grain,1.0,5.5,.62,-1200,100,'流挂与锈迹',.38)
    ice=f.noise(geom['Position'],.005,6.0,.69,-1200,-330,'结霜与风扫',.3)
    grit=f.noise(geom['Position'],.33,3,.66,-1200,-805,'细晶与磕碰')
    normal=f.node('SeparateXYZ',-930,-390,'积雪坡度',{0:geom['True Normal']}).outputs[2]
    z=f.rng(normal,.10,.97,.0,.24,-650,-390,'朝上积雪')
    mass=f.math('ADD',ice,z,-450,-410)
    frost0=f.rng(mass,.586,.83,0,1,-220,-410,'风扫阈值')
    frost=f.math('MULTIPLY',frost0,p[3],60,-410,'冰雪掩膜')
    alloy=f.rng(c[0],.14,.79,.22,1.44,-280,825,'板件灰度')
    sem=f.mix('MULTIPLY',p[5],p[0],alloy,0,850,'防热瓦')
    # spectral grime and broad variation
    grime=f.ramp(weather,[(.24,(.20,.12,.085)),(.43,(.77,.68,.61)),(.57,(1,1,1)),(.71,(1.16,1.17,1.18))],-820,330,'氧化膜')
    patina=f.mix('MULTIPLY',.82,sem,grime,240,690,'铁锈与雨痕')
    variation=f.rng(geom['Random Per Island'],0,1,.77,1.23,-300,318,'独立零件色差')
    paint=f.mix('MULTIPLY',1,patina,variation,450,760,'旧漆')
    fcoat=f.mix('MIX',frost,paint,(.46,.535,.61),740,720,'冻结')
    metal=f.math('MULTIPLY',p[1],f.math('SUBTRACT',1,frost,265,236),730,340,'金属遮蔽')
    bla=f.math('ADD',c[2],grit,-380,60)
    blem=f.rng(bla,.55,1.38,-.13,.23,-100,70,'粗糙差')
    rough0=f.math('ADD',p[2],blem,320,40)
    rough=f.math('MULTIPLY_ADD',frost,.29,710,65,'冰晶散射',True,rough0)
    bh=f.math('MULTIPLY_ADD',grit,.067,40,-800,'细冰',False,c[1])
    bump=f.node('Bump',720,-300,'压缝与细蚀',{'Height':bh,'Distance':2.4 if industrial else 2.9,'Strength':.56,'Filter Width':.37})
    surf=f.node('BsdfPrincipled',1020,665,'蚀刻合金',{'Base Color':fcoat,'Metallic':metal,'Roughness':rough,'Normal':bump.outputs[0],'IOR':1.49})
    f.node('NodeGroupOutput',1360,650,'出射',{0:surf.outputs[0]})
    return g
def emit(key,name,hue,w,mode='NONE'):
    m,f=material(key,name,hue)
    m.cycles.emission_sampling=mode
    v=f.node('Emission',-120,260,name,{'Color':hue,'Strength':w})
    f.output(v.outputs[0],170,260)
    return m
def setup():
    groups=[]
    for item in ['plating','exposed']:
        tex=bpy.data.images.load(str(home/(item+'.png')))
        tex.name='面板  /  '+('分层装甲' if item=='plating' else '机电舱')
        tex.colorspace_settings.name='Non-Color'
        tex.pack()
        groups.append(hull_group(tex,item=='exposed'))
    # All quantities are linear-light values, dimensions are in meters
    settings={
    'void':('散热深井',(.006,.008,.012),.12,.71,.018,710,.51,1),
    'black':('碳陶隔热层',(.021,.026,.034),.24,.55,.075,552,.7,1),
    'dark':('磷化铁',(.056,.065,.074),.65,.42,.095,512,.8,1),
    'steel':('调质钢',(.145,.153,.158),.73,.365,.15,575,.78,1),
    'hull':('装甲灰',(.221,.246,.265),.46,.43,.20,878,.72,0),
    'slate':('蓝灰防锈漆',(.105,.144,.167),.48,.42,.16,705,.68,0),
    'pale':('冷灰瓷漆',(.341,.356,.361),.32,.42,.25,966,.66,0),
    'white':('磨损骨白',(.524,.513,.47),.18,.415,.30,1042,.63,0),
    'silver':('拉丝铝镁',(.44,.47,.51),.85,.285,.112,600,.46,0),
    'chrome':('伸缩铬杆',(.6,.625,.648),.95,.162,.028,400,.18,0),
    'brass':('轴瓦黄铜',(.375,.213,.082),.81,.33,.11,660,.5,0),
    'copper':('氧化铜',(.267,.096,.047),.74,.413,.156,630,.5,0),
    'red':('铁红防腐漆',(.356,.052,.026),.32,.43,.137,730,.5,0),
    'ochre':('工业橙',(.666,.166,.03),.24,.46,.14,645,.5,0),
    'yellow':('安全黄',(.74,.424,.05),.11,.43,.14,795,.36,0),
    'concrete':('覆冰水泥',(.24,.252,.26),.035,.79,.39,1310,.74,0),
    'asphalt':('碳化路基',(.041,.045,.051),.02,.79,.043,1320,.16,0),
    'glass':('防辐射玻璃',(.012,.038,.061),.56,.17,.014,510,.08,0),
    'react':('炭化热障',(.039,.036,.044),.76,.32,.001,384,.89,1),
    'tile':('内缘碳纤维',(.11,.126,.138),.45,.54,.0,520,.88,0),
    'machine':('通风管线',(.129,.136,.139),.6,.38,.067,337,1,1),
    'ivory':('编号铅白',(.55,.524,.436),.16,.51,.023,160,.18,0),
    'letter':('刻字墨',(.024,.028,.029),.28,.56,.012,130,.37,0)}
    for i,(k,(name,col,metal,rough,fr,sc,w,gi)) in enumerate(settings.items()):
        mat,f=material(k,'M%02d  ·  '%(1+i)+name,col)
        mat.metallic=metal
        mat.roughness=rough
        m=f.node('Group',-260,230,name,{0:col,1:metal,2:rough,3:fr,4:1./sc,5:w},node_tree=groups[gi])
        m.width=275
        f.output(m.outputs[0],125,230)
    for i,(key,title,col,powr) in enumerate([
        ('lamp','钨丝工位',(1,.515,.214),11),('amber','钠灯',(1,.224,.043),10),('ice','弧光',(.55,.84,1),14),
        ('cyan','氙灯',(.085,.575,1.0),12),('beacon','航障红',(1,.022,.004),19),
        ('window','钨光舷窗',(1,.517,.25),2.6),('dim','冷光舷窗',(.43,.68,1),2.15),
        ('heated','烧红钨板',(1,.065,.007),3.9),('tungsten','热端余辉',(1,.022,.002),1.05),
        ('arc','聚变弧',(.26,.73,1),32),('arc_hot','炽热核心',(.67,.88,1),65),
        ('arc_edge','电离边缘',(.046,.312,1),13),('meter','流量信号',(.1,.635,.56),8)
    ]):
        emit(key,'L%02d  ·  '%(1+i)+title,col,powr)
    return MAT

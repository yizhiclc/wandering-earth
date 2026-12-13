from shoot import *
import legs
def build(parent):
    col=coll('地勤照明   /   点火廊桥与作业灯',parent)
    rng=random.Random(135)
    c1=(1,.34,.121)
    c2=(.273,.72,1)
    c3=(1,.151,.03)
    c4=(.632,.816,1)
    for i,a in enumerate(B):
        def uv(x,y,z):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
        def lamp(n,mode,energy,color,loc,size,target=None):
            return light(col,n+' %02d'%(i+1),mode,energy,color,uv(*loc),size,uv(*target) if target else (0,0,0))
        lamp('点火门 · 橙黄','AREA',3.13e6,c1,(2933,0,1208),208,(2712,0,743))
        lamp('核心卸料段','POINT',1.44e6,c3,(2584,122,888),107)
        lamp('主轴入场 · 冰白','AREA',1.63e6,c4,(3328,-495,1204),131,(2820,-280,754))
        lamp('承力拱底 · 余光','POINT',3.92e7,c1,(4044,-452,2078),407)
        lamp('滤网背光','AREA',.82e6,c1,(4855,1092,4583),93,(4709,824,4572))
        lamp('底环检修位','AREA',1.11e6,c2,(3893,-830,5614),79,(3764,-850,4819))
        lamp('夹臂铆接台','POINT',.94e6,c1,(4106,548,5453),97)
        lamp('主轨槽','AREA',.75e6,c2,(3038,1261,7138),56,(3260,1251,6412))
        lamp('坝顶指挥台','POINT',3.08e6,c1,(15712,254,876),73)
        for x in [6230,10587,14665]:
            lamp('桥面照明','POINT',.28e6,c4 if x<8000 else c1,(x,-67,771),22)
    for i,a in enumerate(A):
        def uv(x,y,z):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
        for s in [-1,1]:
            for j,x in enumerate([7247,9873,12770]):
                y=legs.W(x)
                t=legs.T(x)
                start=(x,s*(y+61),t-406)
                end=(x+121,s*(y-318),t-937)
                color=rng.choice([c1,c1,c2,c4])
                lamp('腿部吊装位','AREA',rng.uniform(3.4e6,6.9e6),color,start,176,end)
            for j,x in enumerate([5660,8877,11500,14100]):
                z=legs.T(x)
                y=legs.W(x)*.704
                color=rng.choice([c4,c4,c2,c1])
                lamp('支撑面 · 曲轨','AREA',rng.uniform(3.6e5,1.43e6),color,(x,s*y,z+336),74,(x+161,s*(y+68),z+37))
        lamp('缸座 · 载荷灯','POINT',1.32e6,c4,(3320,-271,7061),90)
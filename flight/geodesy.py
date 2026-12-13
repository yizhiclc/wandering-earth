"""Geocentric equirectangular mesh, with custom normals independent of tessellation.
Original landing site geodetic frame in meters. Local axes +X west, +Y south, +Z up.
"""
import math,bpy,numpy as np
from pathlib import Path
from math import sin,cos,pi,tau,radians
from setupshot import P,T,coll
from breach import hide_until
R=6371000.
EARTH=np.array([0.,0.,-R])
SITE=(121.47,-1.626)
L,B=map(radians,SITE)
basis=np.array([[sin(L),-cos(L),0.],[cos(L)*sin(B),sin(L)*sin(B),-cos(B)],[cos(L)*cos(B),sin(L)*cos(B),sin(B)]])
SUN=(.1366,-.9721,.19081)
UP=np.array([0.,0.,1.])
def loc(lon,lat):
    l,b=map(radians,[lon,lat])
    return basis@np.array([cos(l)*cos(b),sin(l)*cos(b),sin(b)])
def unit(v):
    return np.asarray(v,dtype=np.float64)/np.linalg.norm(v)
def camera_only(o):
    o.visible_diffuse=False;o.visible_glossy=False;o.visible_shadow=False;o.visible_volume_scatter=False;o.visible_transmission=False
    return o
def shell(c,name,m,alt=0.,n=768,show=27.2,disp='WIRE'):
    h=n//2
    # Duplicate end seam so a face never interpolates from U=0.999 to U=0.00.
    u,v=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,h+1));u=u.ravel();v=v.ravel()
    lon=(u-.5)*tau;lat=np.clip((v-.5)*pi,-pi/2+1.e-7,pi/2-1.e-7)
    norm=np.stack((np.cos(lon)*np.cos(lat),np.sin(lon)*np.cos(lat),np.sin(lat)),axis=1)@basis.T
    xyz=norm*(R+alt)+EARTH
    base=(np.arange(h,dtype=np.int32)[:,None]*(n+1)+np.arange(n,dtype=np.int32)[None,:]).ravel()
    indices=np.column_stack((base,base+1,base+n+2,base+n+1)).ravel().astype(np.int32)
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(u));me.vertices.foreach_set('co',xyz.ravel().astype(np.float32))
    me.loops.add(len(indices));me.loops.foreach_set('vertex_index',indices)
    me.polygons.add(len(base));me.polygons.foreach_set('loop_start',np.arange(0,len(indices),4,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(base),np.bool_))
    me.update(calc_edges=True)
    uv=me.uv_layers.new(name='经纬度')
    coords=np.stack((u,v),axis=1)[indices]
    uv.uv.foreach_set('vector',coords.astype(np.float32).ravel())
    me.materials.append(m);me.update()
    ob=bpy.data.objects.new(name,me);c.objects.link(ob)
    camera_only(ob);ob.display_type=disp
    ob['地表标高 / m']=float(alt);ob['半径 / m']=float(R+alt)
    if show is not None:hide_until(ob,show)
    return ob
def maps(key):
    pattern,display,cs={
        'day':('world.topo*.jpg','A1  /  地表 · NASA Blue Marble · 2004.12','sRGB'),
        'elev':('gebco*.jpg','A2  /  地形 · GEBCO · 2008','Non-Color'),
        'cloud':('cloud_combined*.tif','A3  /  云覆盖 · NASA Blue Marble · 2002','Non-Color'),
        'city':('BlackMarble*.jpg','A4  /  夜间光强 · NASA Black Marble · 2016','Non-Color'),
        'star':('starmap*.exr','A5  /  银河 · NASA SVS Deep Star Maps · 2020',None)
    }[key]
    if display in bpy.data.images:return bpy.data.images[display]
    f=next((P/'source').glob(pattern))
    im=bpy.data.images.load(str(f),check_existing=True)
    im.name=display
    if cs:im.colorspace_settings.name=cs
    return im
def norm_from_geometry(g,geo,cx,cy):
    v=g.vec('ADD',geo['Position'],(0.,0.,R),cx,cy,'地心向量')
    return g.node('VectorMath',cx+236,cy,'径向法线',{0:v},operation='NORMALIZE').outputs[0]

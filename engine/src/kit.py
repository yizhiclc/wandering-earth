"""地球引擎 · 几何工具 | meters, Blender Z-up"""
import bpy, math
from math import sin,cos,tau,pi,sqrt
from mathutils import Vector
import numpy as np

A=[pi/2 + tau*i/7 for i in range(7)]
B=[a+pi/7 for a in A]
MAT={}
KEYS='void black dark steel hull slate pale white silver chrome brass copper red ochre yellow concrete asphalt glass lamp amber ice cyan beacon window dim'.split()
def testmat():
    for key in KEYS:
        if key not in MAT: MAT[key]=bpy.data.materials.new(key)
def polar(r,angle,z=0):
    return (r*cos(angle),r*sin(angle),z)
def coll(name,parent):
    co=bpy.data.collections.new(name)
    parent.children.link(co)
    return co
def repeat(objects,angles):
    angles=list(angles)
    obs=list(objects)
    new=[]
    for ob in obs:
        if not ob: continue
        for i,ang in enumerate(angles):
            if i==0: obj=ob
            else:
                obj=ob.copy()
                ob.users_collection[0].objects.link(obj)
            obj.rotation_euler.z=ang
            new.append(obj)
    return new
def basis(v, up=(0,0,1)):
    t=Vector(v).normalized()
    w=Vector(up).cross(t)
    if w.length_squared<1e-11:
        w=Vector((0,1,0)).cross(t)
        if w.length_squared<1e-11: w=Vector((1,0,0)).cross(t)
    w.normalize()
    return w,t.cross(w)
def ccw(p):
    return sum((p[(i+1)%len(p)][0]-v[0])*(p[(i+1)%len(p)][1]+v[1]) for i,v in enumerate(p))<=0
def swept_faces(n):
    return [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
def end_faces(n):
    return [tuple(reversed(range(n))),tuple(range(n,2*n))]
def cap_faces(n):
    return end_faces(n)+swept_faces(n)
cube=cap_faces(4)
octa=cap_faces(8)
class Batch:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.m=[]
        self.sm=[]
    def mesh(self,verts,faces,m):
        k=len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(k+i for i in face) for face in faces)
        if isinstance(m,(list,tuple)):
            assert len(m)==len(faces)
            self.m.extend(m)
        else:self.m.extend([m]*len(faces))
    def poly(self,points,m):
        points=list(points)
        start=len(self.v)
        self.v.extend(points)
        self.f.append(tuple(range(start,len(self.v))))
        self.m.append(m)
    def prism(self,points,z0,z1,m):
        pts=list(points)
        if not ccw(pts): pts.reverse()
        if z0>z1:z0,z1=z1,z0
        self.mesh([(x,y,z) for z in [z0,z1] for x,y in pts],cap_faces(len(pts)),m)
    def box(self,center,size,m,rz=0,ry=0,rx=0,cut=0):
        x,y,z=center
        a,b,c=[abs(i)*.5 for i in size]
        if min(a,b,c)<.00001:return
        if cut>0:
            d=min(a*.98,b*.98,cut)
            shape=((-a+d,-b),(a-d,-b),(a,-b+d),(a,b-d),(a-d,b),(-a+d,b),(-a,b-d),(-a,-b+d))
            f=octa
        else:
            shape=((-a,-b),(a,-b),(a,b),(-a,b))
            f=cube
        if ry or rx:
            C,S=cos(rz),sin(rz)
            D,T=cos(ry),sin(ry)
            E,U=cos(rx),sin(rx)
            R=(C*D,C*T*U-S*E,C*T*E+S*U)
            H=(S*D,S*T*U+C*E,S*T*E-C*U)
            K=(-T,D*U,D*E)
            points=[(x+i*R[0]+j*R[1]+k*R[2], y+i*H[0]+j*H[1]+k*H[2], z+i*K[0]+j*K[1]+k*K[2]) for k in (-c,c) for i,j in shape]
        elif rz:
            C,S=cos(rz),sin(rz)
            points=[(x+i*C-j*S,y+i*S+j*C,z+k) for k in (-c,c) for i,j in shape]
        else:
            points=[(x+i,y+j,z+k) for k in (-c,c) for i,j in shape]
        self.mesh(points,f,m)
    def beam(self,p,q,w,h,m,up=(0,0,1)):
        p=Vector(p);q=Vector(q)
        if (q-p).length_squared<1e-10:return
        a,b=basis(q-p,up)
        a*=abs(.5*w);b*=abs(.5*h)
        self.mesh([tuple(t+v) for t in (p,q) for v in (-a-b,a-b,a+b,b-a)],cube,m)
    def pipe(self,p,q,r,m,n=10,r2=None,caps=True):
        if r2 is None:r2=r
        p=Vector(p);q=Vector(q)
        if (q-p).length_squared<1e-10:return
        a,b=basis(q-p)
        rim=[a*cos(i*tau/n)+b*sin(i*tau/n) for i in range(n)]
        if n>=10:self.sm.extend(range(len(self.f),len(self.f)+n))
        self.mesh([tuple(v+k*d) for v,k in ((p,r),(q,r2)) for d in rim],swept_faces(n)+(end_faces(n) if caps else []),m)
    def tube(self,points,r,m,n=8):
        pts=[]
        for v in points:
            v=Vector(v)
            if not pts or (v-pts[-1]).length_squared>1.e-10:pts.append(v)
        if len(pts)<2:return
        d=[(q-p).normalized() for p,q in zip(pts,pts[1:])]
        norms=[d[0]]+[(p+q).normalized() if (p+q).length_squared>1.e-12 else q for p,q in zip(d,d[1:])]+[d[-1]]
        vs=[];fs=[]
        a,b=basis(d[0])
        for i,(v,t) in enumerate(zip(pts,norms)):
            if i>0:
                a=norms[i-1].rotation_difference(t)@a
                b=t.cross(a).normalized()
                for face in swept_faces(n):fs.append(tuple(j+(i-1)*n for j in face))
            for j in range(n):
                vs.append(tuple(v+r*(a*cos(j*tau/n)+b*sin(j*tau/n))))
        if n>=10:self.sm.extend(range(len(self.f),len(self.f)+len(fs)))
        fs.append(tuple(reversed(range(n))))
        fs.append(tuple(range(len(vs)-n,len(vs))))
        self.mesh(vs,fs,m)
    def ring(self,ri,ro,z0,z1,m,n=128,a0=0,a1=tau):
        self.lathe([(ri,z0),(ro,z0),(ro,z1),(ri,z1)],m,n,a0,a1)
    def lathe(self,profile,m,n=128,a0=0,a1=tau):
        profile=list(profile)
        if profile[0]==profile[-1]:profile.pop()
        if not ccw(profile):profile.reverse()
        if a0>a1:a0,a1=a1,a0
        closed=abs(a1-a0-tau)<1e-7
        h=len(profile)
        vs=[];fs=[]
        for j in range(n+int(not closed)):
            a=a0+(a1-a0)*j/n
            C,S=cos(a),sin(a)
            vs.extend((r*C,r*S,z) for r,z in profile)
        for i in range(n):
            u=i*h
            v=((i+1)%n)*h if closed else u+h
            for j in range(h):
                k=(j+1)%h
                fs.append((u+j,v+j,v+k,u+k))
        if not closed:
            fs.append(tuple(range(h)))
            fs.append(tuple(reversed(range(n*h,(n+1)*h))))
        self.mesh(vs,fs,m)
    def finish(self,name,collection):
        if not self.f:return None
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        idx={}
        for key in self.m:
            if key not in idx:
                if key not in MAT:
                    if key not in KEYS: raise KeyError('Missing material '+str(key))
                    MAT[key]=bpy.data.materials.new(key)
                idx[key]=len(idx)
                mesh.materials.append(MAT[key])
        if len(idx)>1:
            mesh.polygons.foreach_set('material_index',np.fromiter((idx[k] for k in self.m),np.int32,count=len(self.m)))
        if self.sm:
            sm=np.zeros(len(self.f),np.bool_)
            sm[self.sm]=True
            mesh.polygons.foreach_set('use_smooth',sm)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        collection.objects.link(ob)
        return ob

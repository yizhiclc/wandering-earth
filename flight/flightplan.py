"""One lens, one C2-continuous translation, one unwrapped attitude curve in the launch site's tangent frame."""
from pathlib import Path
import math, json
from math import pi,cos,sin,radians,degrees,atan2,asin
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
P=Path(__file__).resolve().parent
R=6371000.
FPS=24
DUR=46.
END=int(DUR*FPS)
BR=radians(64.2857142857143)
TRUCK=10716.48-83*18.35/24
def road(t,radial,lateral,z):
    return (t,cos(BR)*radial-sin(BR)*lateral,sin(BR)*radial+cos(BR)*lateral,z)
def chase(t,x,y,z):
    return road(t,TRUCK+18.35*t+x,-60+y,700+z)
# All distances in metres. Vehicle and terrestrial bridge define the scale of the initial pull.
def pivot(t,a,r,h):
    return t,r*cos(radians(a)),r*sin(radians(a)),h
dolly=[
    chase(-1,35.5,2.27,5.85),chase(0,38.4,4.33,6.415),chase(1.1,41.7,9.67,7.775),chase(2.1,42.26,21.28,9.55),
    chase(3.25,39.35,51.6,14.13),chase(4.33,52.44,112,32.65),chase(5.25,111,268.4,91.7),
    chase(6.22,311,681.62,201.),chase(7.35,875,1570,502.4),
    road(8.8,11980,3050,1890),road(9.6,11700,4260,2470),
    (10.5,240,12200,2710),(11.52,-410,11630,2860),(12.8,-480,10580,3060),
    (14.3,-167,8880,3620),(15.85,239,7180,4370),(17,564,6360,4970),
    pivot(18.4,75.9,6010,5570),pivot(19.5,65.4,5710,6040),pivot(20.7,54.4,4820,6720),
    pivot(21.68,49.4,4110,7365),pivot(22.52,46.25,3470,7920),pivot(23.23,43.5,3190,8550),
    pivot(24.12,38.26,3215,9470),pivot(24.87,33.4,3335,10210),pivot(25.51,28.9,3455,10700),
    pivot(26.5,24.03,3680,11285),pivot(27.4,21.7,3865,11950),pivot(28.36,22.16,3970,13280),
    pivot(29.1,23.15,4170,15500),pivot(29.6,24.8,4810,22200),pivot(30.25,27.2,6710,41900),
    pivot(31.1,30.5,11070,85600),pivot(31.95,33.5,22480,144000),pivot(32.7,36.3,45400,220000),
    pivot(33.6,41,110000,354000),pivot(34.85,47.89,309000,622000),
    pivot(35.9,54.3,643000,957000),pivot(36.7,59.3,1062000,1330000),
    pivot(37.64,63.2,1824000,1910000),pivot(38.6,64.41,2970000,2850000),
    (39.4,1850000,3800000,3700000),
    (40.8,2800000,5480000,5770000),(42.05,3600000,7100000,8300000),
    (43.5,4080000,8350000,10500000),(45,4360000,9000000,11700000),
    (46,4430000,9090000,11900000),(47,4460000,9120000,11980000)]
# Time, unwrapped compass, pitch, film-back roll, focal length (36 mm gate).
attitude=[
 (-1,253.,3.95,-1.05,29.35),(0,257.66,2.37,-1.12,30.5),(1.1,267.15,-1.44,-.66,31.58),
 (2.1,282.93,-5.63,-.45,33.1),(3.25,302.74,-7.0,.15,35.7),(4.33,310.55,-11.8,.83,35.84),
 (5.25,311.36,-15.5,1.85,32.32),(6.22,308.16,-14.4,3.85,28.3),(7.35,312.15,-14.88,4.71,23.76),
 (8.8,331.75,-23.64,2.51,22.63),(9.6,349.76,-31.3,-.85,21.5),
 (10.5,374.7,-38.14,-4.3,20.9),(11.52,412.5,-40.72,-7.2,20.5),
 (12.8,436.65,-38.46,-5.95,21.12),(14.3,447.81,-36.13,-3.2,22.6),
 (15.85,453.92,-35.63,.62,23.8),(17,463.2,-34.52,3.57,23.18),
 (18.4,474.85,-33.7,6.2,22.36),(19.5,487.54,-33.46,7.2,21.5),
 (20.7,504.63,-33.39,5.65,20.13),(21.68,523.47,-36.3,2.41,19.5),
 (22.52,545.2,-39.5,-1.35,18.21),(23.23,562.5,-35.2,-4.1,17.2),
 (24.12,574.44,-28.15,-5.5,17.1),(24.87,573.46,-27.5,-4.,17.55),(25.51,568.83,-33.65,-3.18,17.9),
 (26.5,564.0,-39.7,-1.61,18.4),(27.4,561.73,-45.24,.23,18.86),(28.36,562.14,-51.94,2.3,19.1),
 (29.1,563.17,-56.5,4.13,18.62),(29.6,564.84,-47.,6.17,18.59),(30.25,567.3,-18.,8.04,18.8),
 (31.1,570.5,4.25,6.25,19.1),(31.95,573.5,10.2,1.44,19.5),(32.7,576.34,2.63,-3.81,20.1),
 (33.6,581.09,-22.8,-7.9,21.89),(34.85,587.89,-52.7,-11.56,23.76),(35.9,594.3,-54.3,-11.14,25.21),
 (36.7,599.3,-49.28,-10.87,26.7),(37.64,603.2,-41.27,-9.6,28.2),(38.6,604.41,-34.,-8.22,30.5),
(39.4,604.0,-31.65,-6.,31.6),
 (40.8,603.2,-34.2,-5.4,32.9),(42.05,603.8,-37,-4,34.),
 (43.5,605.8,-39.8,-3.,34.75),(45,606.3,-41.45,-2.4,35.),
 (46,606.35,-41.9,-2.25,35.2),(47,606.4,-42.1,-2.2,35.3)]
def projection(q,p):
    fwd,ri,up=q['axes'];v=np.array(p)-np.array(q['pos'])
    z=float(np.dot(v,fwd))
    if z<0:return [-99,-99]
    return [.5+q['f']*np.dot(v,ri)/(36*z),.5-q['f']*np.dot(v,up)/(20.25*z)]
def evaluate():
    # Above the engine, the tabulated altitude follows a sphere, then convert to world z.
    m=np.array(dolly)
    for row in m:
        t,x,y,h=row
        if t>=25:
            q=np.clip((t-25)/6.,0,1)
            row[3]=h+q*q*(3-2*q)*(math.sqrt((R+h)**2-x*x-y*y)-R-h)
    fc=CubicSpline(m[:,0],m[:,1:],axis=0)
    a=np.array(attitude)
    ta=np.arange(-10,END+10)/float(FPS)
    pos=fc(ta)
    # Ease orientation with a subsecond tracking response, without an Euler singularity near zenith.
    att=gaussian_filter1d(PchipInterpolator(a[:,0],a[:,1:],axis=0)(ta),.176*FPS,axis=0)
    table=[]
    for t,p,(azi,el,bank,lens) in zip(ta[8:-8],pos[8:-8],att[8:-8]):
        k,g,l=map(radians,(azi,el,bank))
        f=np.array([cos(k)*cos(g),sin(k)*cos(g),sin(g)])
        right=np.array([sin(k),-cos(k),0])
        up=np.cross(right,f)
        base=np.array([f,cos(l)*right+sin(l)*up,cos(l)*up-sin(l)*right])
        alt=np.linalg.norm(p+[0.,0.,R])-R
        row=dict(t=t,frame=round(t*FPS)+1,pos=p.tolist(),axes=base.tolist(),alt=alt,f=lens,yaw=azi,pitch=el,roll=bank)
        table.append(row)
    return table
if __name__=='__main__':
    data=evaluate()
    (P/'path.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    allf=data[2:-2]
    assert len(allf)==END
    dis=np.linalg.norm(np.diff(np.array([x['pos'] for x in allf]),axis=0),axis=1)
    steps=np.diff(np.array([x['axes'][0] for x in allf]),axis=0)
    print(len(allf),'max angular speed',np.linalg.norm(steps,axis=1).max()*24*180/pi,'closest movement',dis.min())
    for q in allf:
        if q['frame']%24!=1:continue
        t=q['t'];p=q['pos'];r=np.linalg.norm(p[:2])
        if t<8:target=chase(t,max(0,20-t*3.75),0,7.7)[1:]
        elif t<17:target=(0,min(14900,p[1]+3300),1030+max(0,(13780-p[1]-3300)*.33))
        elif 29.5<t<34:target=(0,0,p[2]+r*math.tan(radians(q["pitch"])))
        else:target=(0,0,8380)
        uv=projection(q,target)
        print('%d   r%.2f h%.2f   yaw %.1f pitch %.1f   target %.2f %.2f'%(t,r/1000,q['alt']/1000,q['yaw']%360,q['pitch'],*uv))

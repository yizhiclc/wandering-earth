"""48 kHz original stereo sound design for the ignition edit."""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io.wavfile import write
from scipy.ndimage import gaussian_filter1d
import math
work=Path(__file__).resolve().parent
fs=48000
N=fs*16
rng=np.random.default_rng(192209)
t=np.arange(N)/fs
tau=2*np.pi
def stiff(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2*x)
def ramp(a,b):return stiff((t-a)/(b-a))
def gate(a,b,c,d):return ramp(a,b)*(1-ramp(c,d))
def trans(a,w,fall,hold=0.,order=.9):
    return ramp(a,a+w)*np.exp(-(np.maximum(0.,t-a-w-hold)/fall)**order)
def bump(a,width):return np.exp(-.5*((t-a)/width)**2)
def wave(f,phi=0.):
    if np.ndim(f)==0:return np.sin(tau*f*t+phi)
    return np.sin(np.cumsum(f)*(tau/fs)+phi)
def randcurve(rate):
    x=np.arange(0.,16.+3./rate,1./rate)
    return np.interp(t,x,rng.standard_normal(len(x)))
def noise(lo,hi,source=None,order=3):
    if source is None:source=rng.standard_normal(N)
    v=sosfilt(butter(order,[lo,hi],fs=fs,btype='bandpass',output='sos'),source)
    return v/np.maximum(np.std(v),1.e-9)
def reson(f,bw):return noise(f-bw,f+bw,order=2)
out=np.zeros((N,2))
def put(src,env=1.,pan=0.,gain=1.):
    v=src*env*gain
    out[:,0]+=v*np.sqrt((1.-pan)*.5)
    out[:,1]+=v*np.sqrt((1.+pan)*.5)
def bed(l,h,e,g,width=.7,mod=2.1,dynamic=.14):
    a=noise(l,h)
    for k in [0,1]:
        p=(1-width*width)**.5*a+width*noise(l,h)
        amp=1+np.tanh(randcurve(mod))*dynamic
        out[:,k]+=p*amp*e*g
# Ice field ambience, air and standing modes of the chamber.
drift=.76+.17*wave(.226,.9)+.09*randcurve(1.48)
base=(.86-.27*ramp(2.38,3.55)+.11*ramp(4.2,6.4)+.54*ramp(8.59,9.17))*drift
bed(38,98,base,.081,.34,1.12,.24)
bed(103,415,base,.046,.84,.813,.28)
bed(391,1416,base,.018,.9,2.06,.22)
bed(945,5143,base,.0041,.96,1.08,.29)
for i in range(5):
    a=533+rng.uniform(-93,115)
    put(reson(a,rng.uniform(5.,17.)),base*(.27+.62*bump(rng.uniform(7.,15.),3.9)),rng.uniform(-1.,1.),.0035)
# Five large induction generators. Inharmonic bearings, very slow beating.
chamber=.38+.45*gate(-.2,.4,1.96,2.94)+.36*ramp(2.48,4.16)+.74*ramp(5.07,6.46)-.62*ramp(8.8,9.78)
for i,(freq,amp,pan) in enumerate([(37.18,.069,.06),(49.63,.049,-.24),(74.09,.037,.1),(95.56,.021,-.44),(143.18,.016,.32),(296.24,.0051,.52)]):
    vibration=wave(.39+i*.033,.7*i)*.14+.108*randcurve(2)+.103*wave(1.48)
    tone=wave(freq+vibration+freq*(.035*ramp(4.,6.51)-.06*ramp(6.38,7.98)))
    put(tone*(1+.18*wave(.632+i*.13,2*i)),chamber,pan,amp)
    put(reson(freq*1.01,3.2),chamber,-pan,.45*amp)
# Truck on bridge passing on the left at about 1.83 s.
def passby(at,level,side):
    x=(t-at)/.288
    vol=1/(1+x*x)**.79*gate(-.5,.11,2.34,2.72)
    k=x/np.sqrt(.81+x*x)
    freq=55.16-12.8*k+.81*wave(7.3)+.49*randcurve(15)
    rot=freq*2.54
    p=(.53+.42*np.exp(-x*x*.72))*side
    put(np.tanh(1.41*wave(freq)+.582*wave(freq*2.009)+.29*wave(freq*4.018)+.23*wave(freq*5.99)),vol,p,level*.163)
    put(wave(rot*3.52+1.8*randcurve(14)),vol,p,level*.018)
    put(noise(84,283),vol*(1.+.17*wave(rot*.113)),p,level*.089)
    put(noise(312,1346),vol,p,level*.043)
    put(noise(1464,4924),vol**1.5,p,level*.023)
    for dt in [-.136,-.071,.042,.085]:
        put(noise(60,745),trans(at+dt,.008,.034),p,.026*level)
passby(1.819,1.,-.93)
passby(2.47,.51,-.93)
# Approach and cut. Remote metallic transients and hydraulic pressure.
def iron(at,energy,side,pitch=1.0):
    a=t-at
    env=trans(at,.006,.21)
    put(wave(43.+62*np.exp(-np.maximum(0,a)/.07)),trans(at,.006,.284),side*.32,.208*energy)
    put(noise(67,217),env,side,.106*energy)
    put(noise(393,2766),trans(at,.0027,.048),side,.067*energy)
    put(noise(1520,6275),trans(at,.001,.023),side,.024*energy)
    for f,g,l in [(96,.057,.52),(178,.039,.74),(364,.022,.356),(604,.024,.39),(1183,.012,.482),(2314,.004,.265)]:
        put(wave(f*pitch+randcurve(29)*.733),trans(at,.003,l),side,.71*energy*g)
iron(.286,.281,.42,1.1)
iron(2.493,.994,.16,.95)
iron(2.591,.381,-.54,1.3)
iron(3.55,.475,-.38,1.16)
iron(4.43,.724,.32,.74)
vent=trans(2.54,.073,.65,.214)+.62*trans(3.582,.045,.253,.14)
bed(131,619,vent,.047,.55,16,.32)
bed(548,2763,vent,.026,.42,25,.28)
bed(2120,7420,vent,.014,.73,37,.21)
put(reson(1396,79.),vent,.48,.013)
whine=gate(2.29,2.61,3.56,4.42)
f=159+88*ramp(2.51,3.049)+27*ramp(3.08,3.24)-93*ramp(3.32,4.36)+.57*randcurve(35)+1.49*wave(11.3)
for j,a in enumerate([.019,.014,.008,.007,.003]):
    put(wave(f*(j+1.038)),whine,.41-.184*j,a)
# Induction turbine and charge. Arc ticks and widening field harmonics.
charge=gate(3.74,5.89,6.405,6.78)
lift=np.log2(1.+np.maximum(0,t-3.67)/2.)**2.15
warp=54.48+37.81*lift+21*ramp(5.58,6.277)+.44*randcurve(21)
for i in [1.,1.024,1.503,2.02,4.07,5.83,9.112,15.434]:
    phase=rng.random()*tau
    p=rng.uniform(-.744,.744)
    put(wave(warp*i,phase)*(1.+.24*wave(warp*.18,phase)),charge,p,.045/i**.77)
bed(36,106,charge,.092,.18,4.,.26)
bed(185,469,charge,.047,.63,9.,.28)
bed(690,2881,charge,.017,.81,19.,.24)
bed(2516,7183,charge**1.44,.009,.94,38,.19)
for k in range(86):
    z=rng.random()**.613
    at=4.46+2.068*z
    n=rng.integers(681,2630)
    i0=int(at*fs)
    x=np.arange(n)/fs
    r=rng.uniform(.013,.041)*(z+.64)
    q=rng.standard_normal(n)
    spark=sosfilt(butter(2,[1225,6970],fs=fs,btype='bandpass',output='sos'),q)*np.exp(-x/rng.uniform(.002,.011))
    pan=rng.uniform(-.86,.86)
    out[i0:i0+n,0]+=spark*r*(1-pan)
    out[i0:i0+n,1]+=spark*r*(1+pan)
# Large attack with a brief intake. Falling resonances broaden into sustained plasma.
out*=1.-.68*bump(6.363,.066)[:,None]
at=6.474
hit=t-at
ping=trans(at,.012,1.156)
rumble=trans(at+.06,.063,1.343,.113)
put(wave(29.262+65.31*np.exp(-np.maximum(0,hit)/.198)),ping,.036,.412)
put(wave(37.16+75.33*np.exp(-np.maximum(0,hit)/.066)),trans(at,.014,.428),-.039,.194)
for i,dt in enumerate([0.,.028,.092,.271,.361,.723,.968,1.613,2.556,3.564]):
    f=at+dt
    gain=[1.,.63,.736,.41,.34,.347,.33,.32,.44,.24][i]
    side=rng.uniform(-.74,.74)
    put(noise(33,128),trans(f,.009,.28+dt*.11),side*.42,.143*gain)
    put(noise(140,504),trans(f,.009,.235+dt*.055),side,.114*gain)
    put(noise(517,4718),trans(f,.0049,.102+dt*.022),side,.076*gain)
bed(43,172,rumble,.166,.52,11,.29)
bed(315,1621,ping,.041,.84,18,.32)
bed(2735,9450,ping,.018,.91,31,.34)
# Sustained high-velocity jet, interior to aerial transition.
roar=ramp(6.44,6.806)*(1.+.34*bump(6.917,.36)-.358*ramp(8.91,9.24)+.078*ramp(11.24,14.5))
mix=roar*(.946+.108*wave(.63)+.038*randcurve(7.7))
bed(24,69,mix,.086,.187,2.71,.2)
bed(68,196,mix,.079,.46,3.8,.22)
bed(162,512,mix,.062,.715,7.6,.253)
bed(448,1540,mix,.042,.908,12.3,.26)
bed(1390,4821,mix,.019,.911,19.4,.19)
bed(4648,9872,roar*(1.-.461*ramp(8.902,9.33)),.007,.93,22.9,.18)
for f,g in [(31.28,.057),(46.94,.033),(93.73,.026),(187.64,.018),(376.54,.013),(751.66,.005),(1415.,.004)]:
    ph=rng.uniform(0,6.28)
    hg=f*(1+.0033*randcurve(11)+.0035*wave(5.6,ph)-.103*ramp(8.88,9.305))
    pan=rng.uniform(-.36,.36)
    put(wave(hg,ph)*(.75+.21*wave(1.76,ph)),mix,pan,g)
bed(31,163,bump(9.024,.239)+.57*bump(11.89,.31)+.45*bump(14.87,.616),.095,.385,1.69,.22)
# Air-wash transitions and short slaps from the footings.
for center,gain in [(2.421,.046),(4.463,.04),(6.30,.048),(8.976,.049)]:
    bed(229,1906,bump(center,.156),gain,.78,3.44,.16)
room=gate(-.9,-.5,4.21,7.33)
pre=out.copy()
for i in range(2):
    rt=np.arange(int(3.2*fs))/fs
    eta=rng.standard_normal(len(rt))
    eta=sosfilt(butter(2,[160.,2450.],fs=fs,btype='bandpass',output='sos'),eta)
    ir=eta*np.exp(-rt/.625)*stiff((rt-.034)/.037)
    ir*=.278/np.sqrt(np.sum(ir**2))
    wet=fftconvolve(ir,.64*pre[:,i]+.36*pre[:,1-i])[:N]
    out[:,i]+=wet*(.801+.31*room)
    for offset,db in [(.152+.038*i,.077),(.423-.031*i,.053),(.739+.041*i,.024)]:
        n=int(offset*fs)
        out[n:,i]+=db*pre[:-n,1-i]
# Broad-band stereo mastering, retain the onset.
for k in [0,1]:
    out[:,k]=sosfilt(butter(3,22,fs=fs,btype='highpass',output='sos'),out[:,k])
env=np.sqrt(np.maximum(0,gaussian_filter1d(np.mean(out.reshape(-1,480,2)**2,axis=(1,2)),4.91)))
compress=np.interp(t,np.arange(len(env))*.01,1./np.maximum(1.,(env/.177)**.53))
out=np.tanh(out*compress[:,None]*1.12)
out*=gate(0.,.156,15.182,15.99)[:,None]
out*=.884/np.max(abs(out))
print('Peaks',out.max(axis=0),out.min(axis=0),'RMS',np.std(out,axis=0))
print('Seconds dB',np.round(20*np.log10(np.std(out.reshape(16,fs,2),axis=(1,2))),2))
write(str(work/'sound_raw.wav'),fs,np.round(out*32767).astype('int16'))

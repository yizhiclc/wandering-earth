"""Procedural stereo effects for an unbroken shot. Time is always in seconds, level in dBFS."""
from pathlib import Path
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from math import tau,pi
import numpy as np, json, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,oaconvolve,resample_poly,lfilter,iirpeak
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
p=Path(__file__).resolve().parent
path=p/'dubs';path.mkdir(exist_ok=True)
rng=np.random.default_rng(207503)
fs=48000
F=np.float32
def n(t):return int(round(t*fs))
def seconds(duration):return np.arange(n(duration),dtype=F)/fs
def gain(db):return 10.**(db/20.)
def db(v):return 20*np.log10(np.maximum(1e-9,np.abs(v)))
def rms(x):return np.sqrt(np.mean(np.square(x),dtype='d'))
def unit(x):return (x/(rms(x)+1e-9)).astype('f')
def fade(x):
    q=np.clip(x,0,1)
    return (3.-2.*q)*q*q
def rise(t,a,b):return fade((t-a)/(b-a))
def fall(t,a,b):return 1.-rise(t,a,b)
def gate(t,a,b,c,d):return rise(t,a,b)*fall(t,c,d)
def near(t,at,w):return np.exp(-.5*((t-at)/w)**2)
def drop(t,at,attack,sustain,release):
    return rise(t,at,at+attack)*np.exp(-np.maximum(t-at-attack-sustain,0.)/release)
def env(t,*pairs):
    x,y=zip(*pairs)
    return np.interp(t,x,y).astype('f')
def slow(t,hz):
    q=np.arange(0,t[-1]+2./hz,1./hz)
    return np.interp(t,q,rng.standard_normal(len(q))).astype('f')
def osc(t,f,ph=0.):
    if np.ndim(f)==0:return np.sin((tau*f)*t+ph)
    return np.sin((np.cumsum(f,dtype='d')*(tau/fs)+ph)).astype('f')
def filt(x,band,kind='bandpass',order=3):
    return sosfilt(butter(order,band,fs=fs,btype=kind,output='sos'),x,axis=0).astype('f')
def hiss(t,a,b,d=3):return unit(filt(rng.standard_normal(len(t),dtype='f'),(a,b),order=d))
def metal(t,hz,Q=25):
    return unit(lfilter(*iirpeak(hz,Q,fs=fs),rng.standard_normal(len(t),dtype='f')))
def pink(t):
    return unit(lfilter([.049922035,-.095993537,.050612699,-.004408786],[1.,-2.494956002,2.017265875,-.5221894],rng.standard_normal(len(t),dtype='f')))
def peak(x):return db(np.max(np.abs(x)))
def stereo(x,pan):
    v=np.clip(pan,-1.,1.)
    return np.stack((x*np.sqrt((1.-v)*.5),x*np.sqrt((1.+v)*.5)),axis=1)
class Bus:
    def __init__(self,duration=46.,label=''):
        self.audio=np.zeros((n(duration),2),dtype=F)
        self.name=label
    def add(self,at,x,level=0.,pan=0.,e=1.):
        off=n(at)
        start=max(0,off);first=max(0,-off);l=min(len(self.audio)-start,len(x)-first)
        if l<=0:return
        if x.ndim==1:
            y=stereo(x*e,pan)
        else:y=x*(e[:,None] if np.ndim(e)>0 else e)
        self.audio[start:start+l]+=y[first:first+l]*gain(level)
    def air(self,at,t,a,b,level,e,spread=.76,step=2.5,wave=.147):
        base=hiss(t,a,b)
        for ch in range(2):
            x=(1-spread**2)**.5*base+spread*hiss(t,a,b)
            x*=e*(1.+wave*np.tanh(slow(t,step)))
            self.audio[n(at):n(at)+len(t),ch]+=x*gain(level)
    def reverb(self,size=.84,mix=.134,tone=3040.,pre=.021):
        decay=seconds(size*1.9)
        decay=np.exp(-7.2*decay/size)*rise(decay,pre,pre+.018)
        for ch in range(2):
            x=rng.standard_normal(len(decay),dtype='f')*decay
            x=filt(x,(105,tone))
            x=x/max(1e-8,np.linalg.norm(x))
            wet=oaconvolve(self.audio[:,ch],x,mode='full')[:len(self.audio)]
            self.audio[:,ch]+=wet*mix
    def write(self,hi=24.,lo=16500.):
        x=filt(self.audio,(hi,lo),order=2)
        x[:n(.024)]*=np.linspace(0.,1.,n(.024),dtype=F)[:,None]
        x[-n(.658):]*=np.linspace(1.,0.,n(.658),dtype=F)[:,None]**2
        sf.write(path/(self.name+'.wav'),x,fs,subtype='FLOAT')
        print(self.name,'peak %.2f rms %.2f'%(peak(x),db(rms(x))),flush=True)
        return x
def whip(bus,tc,dur,db0,dir=1.,h=145.,span=.64,cold=False):
    # Pressure slope leading a pass, slower reflected tail and Doppler shift.
    tx=max(0.,tc-dur*.55);t=seconds(dur)
    t0=tc-tx;dt=t-t0
    k=dt/np.maximum(1.e-6,dt*dt+(.078*dur)**2)**.5
    a=(1+(dt/(dur*.139))**2)**(-.971)*gate(t,0,dur*.21,dur*.67,dur)
    pan=dir*.92*k
    f=h*(1.-span*k)+.78*slow(t,14.)
    x=metal(t,h*1.5,2.6)*.38+osc(t,f,rng.uniform(-3.,3.))*.45+.43*osc(t,1.986*f)
    x+=.48*hiss(t,max(h*.62,43),h*3.)+.19*hiss(t,254,1667)+(.205 if cold else .086)*hiss(t,1667,6310)
    bus.add(tx,x,db0,pan,a)
    y=hiss(t,39.,121.)+.54*osc(t,np.maximum(35.,f*.47))
    bus.add(tx,y,db0-3.,pan*.28,a**.741)
def knock(bus,at,freqs,db0,pan,dur=.27,air=.22):
    t=seconds(dur*3.3)
    x=np.zeros_like(t)
    for j,hz in enumerate(freqs):
        a=drop(t,.00027*j,.0012,.0015,dur*(.161+.179*rng.random())/(1.+j*.07))
        x+=osc(t,hz*(1.+.037*np.exp(-t*123.)),rng.uniform(-pi,pi))*a*(1/(1.+j*.739))
    x+=air*drop(t,0.,.0005,.0012,.012)*hiss(t,600,7100)
    bus.add(at,x,db0,pan)

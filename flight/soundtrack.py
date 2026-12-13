"""云端之上 • 1–1104 f, practical sound and pressure beds.
The camera position, engine speed, gust and occultation envelopes share the scene's clock.
"""
from sonic import *
def road():
    rng.bit_generator.state=np.random.default_rng(914832).bit_generator.state
    b=Bus(46,'Bridge')
    t=seconds(8.36)
    # At 18.35m/s the hauler holds the same speed as the chase camera.
    # Radiator position in screen space for pan and Doppler from the actual spline.
    q=json.loads((p/'path.json').read_text(encoding='utf8'))
    info=[]
    for row in q:
        s=row['t']
        if s>9.1:break
        theta=tau*(64.2857142857143/360.)
        r=10716.48-83*18.35/24.+18.35*s+21.14
        eye=np.array(row['pos']);pos=[r*np.cos(theta)+60*np.sin(theta),r*np.sin(theta)-60*np.cos(theta),706.3]
        v=pos-eye;fwd,side,up=row['axes']
        pan=2.*np.dot(v,side)*row['f']/(36.*np.dot(v,fwd))
        info.append((s,np.linalg.norm(v),pan))
    s,dist,pn=np.asarray(info).T
    pan=np.interp(t,s,np.clip(pn*.81,-.78,.78)).astype('f')
    d=np.interp(t,s,dist).astype('f')
    e=np.minimum(1.07,(18./np.maximum(d,14.))**.709)*fall(t,5.75,8.36)
    doppler=np.interp(t,s,329./(329.+np.maximum(np.gradient(dist,s),0))).astype('f')
    shift=1.-.153*gate(t,1.47,1.756,1.952,3.12)
    crank=(18.85+1.353*rise(t,0,1.43)+.171*slow(t,3.)+.054*slow(t,19.))*shift*doppler
    load=(1.05-.29*gate(t,1.41,1.53,1.745,1.958)+.17*near(t,2.11,.32))
    # Cylinder and fan harmonics, slightly irregular injection.
    w=osc(t,crank*2)*.77+osc(t,crank*3,.75)*.85+osc(t,4*crank,1.72)*.34+osc(t,crank*6,2.2)*.52
    u=osc(t,crank*9,-.45)*.174+osc(t,crank*12,2.05)*.215+osc(t,crank*18,.64)*.128+osc(t,crank*30,.54)*.062
    throb=1.+.19*osc(t,.5*crank)+.155*slow(t,14)
    pulse=(.5+.5*osc(t,crank*6,2.14))**4
    diesel=(.44*hiss(t,46,129,2)+.147*hiss(t,115,350,2)+.037*hiss(t,360,1100,2))*throb
    box=np.tanh((w+u)*1.243+diesel*.9)+pulse*(.434*hiss(t,114,718)+.18*hiss(t,692,2582))+.24*u
    b.add(0,box,-15.87,pan*.93,e*load)
    b.add(0,filt(np.tanh(w),(27,107)),-17.55,pan*.32,e*(.83+.18*slow(t,2.386)))
    # Tow chains rattle and tyre spray, split across the trailer width.
    b.air(0,t,70,228,-29.1,e**.73,.719,6.)
    b.air(0,t,357,1340,-34.4,e**.83,.822,11.)
    b.air(0,t,1507,6873,-38.2,e**.95,.86,18.,.25)
    for side in [-1.,1.]:
        trem=(.245+.755*rise(np.sin((13.7+side*.22)*t),-.879,.74))
        b.add(0,hiss(t,143.,527.),-29.6,pan+.37*side,trem*e)
        chain=metal(t,1377+side*119.,14)+.511*metal(t,873+side*9.,19)
        b.add(0,chain,-42.5,pan+.32*side,trem*e*(.48+.35*slow(t,39.)))
    # Two short pneumatic discharges as the gearbox unloads.
    for at,duration,vol in [(1.46,.48,-27.2),(1.86,.116,-31.6),(2.761,.786,-32.6)]:
        a=drop(t,at,duration*.071,duration*.123,duration*.381)
        b.add(0,hiss(t,780,4633)+.41*hiss(t,275,670),vol,pan+.17,a*e**.536)
        knock(b,at,[108,315,414,1008,1167],vol+7.2,-.122,dur=.17)
    for at in [.375,2.63,4.89]:
        for i,o in enumerate([0.,.196,.385,1.38,1.568,1.75]):
            s=at+o
            level=-17.9+db(e[n(s)]**.55)-.74*(i%3)+rng.normal()*1.46
            knock(b,s,[70.45,91.2,131,372,783.7,1980],level,pan[n(s)],.254,air=.36)
            knock(b,s+.022,[155.5,682,918,2251,3481],level-6.3,pan[n(s)]+.312,.118)
            b.add(0,hiss(t,62,187),level-7,pan,drop(t,s-.042,.045,.011,.061))
    for at in [1.82,2.508,3.051,3.581,3.727]:
        knock(b,at,[226,612,964,1931,3010],-27.-rng.random()*5.,-.17,.21)
    for at,w,g,h in [(2.838,1.15,-30.6,148.),(3.59,.662,-31.5,227.),(4.0,.398,-31.,183.),(4.35,.451,-29.1,154.),(4.64,.468,-24.2,109.),(5.09,.85,-24.55,88.),(5.532,.93,-22.3,73.),(6.31,1.7,-26.3,87.)]:
        whip(b,at,w,g,1.,h,.537)
    b.reverb(1.105,.224,3350,.046)
    return b.write(25,14076)
if __name__=='__main__':
    road()


def storm():
    rng.bit_generator.state=np.random.default_rng(129835).bit_generator.state
    b=Bus(46,'Squall')
    t=seconds(24.35)
    # Exposed crosswind, i.e. surface wind and the moving camera. Three shearing layers.
    e=env(t,(0.,.49),(.47,.35),(1.36,.96),(2.51,.48),(3.15,.61),(4.12,1.14),(5.05,.62),(6.79,.773),(7.665,1.03),(8.48,.517),(9.86,.79),(10.36,.895),(11.31,1.35),(12.44,.788),(13.37,1.11),(14.6,.828),(16.22,1.27),(17.31,.815),(18.85,.931),(19.34,.8),(20.675,1.344),(21.28,1.241),(21.65,.93),(22.21,.17),(22.527,0.))
    e*=1.+.154*np.tanh(slow(t,7.6))+.087*np.tanh(slow(t,21.))
    base=gate(t,-.4,.2,21.229,24.29)*(.67+.433*rise(t,2.62,6.301))*(.89+.184*slow(t,2.05))
    wave=(1.+.123*osc(t,2.7)+.016*osc(t,14.414,1.85))
    b.air(0,t,32.4,96,-28.81,(.5*base+.5*e**1.9),.63,6.2,.318)
    b.air(0,t,83,251,-29.74,(.53*base+.61*e)*wave,.783,4.8,.207)
    b.air(0,t,211,512,-33.6,(.33*base+.77*e**1.23)*wave,.853,7.4,.15)
    b.air(0,t,423,1610,-37.58,e**1.59,.93,9.46,.18)
    b.air(0,t,1310,4507,-40.71,e**2.,.88,12.3,.39)
    b.air(0,t,3942,11465,-45.43,e**1.54,.835,17.41,.252)
    # Eddies an octave apart and very distant moans along the bridge cavities.
    for band,l,weight in [(156.,-35.4,11.8),(313.,-40.1,22.1),(581.,-42.8,30.),(939.,-46.6,10.5)]:
        side=rng.choice([-1.,1.])
        va=slow(t,rng.uniform(.437,.937))
        pan=.75*side*np.tanh(slow(t,1.44))
        howl=metal(t,band,weight)+.26*metal(t,band*1.015,weight*.547)
        amplitude=(.34+.64*rise(va,-.94,1.3))*(.34*base+.64*e**1.46)
        b.add(0,howl,l,pan,amplitude)
    # Individual near-field swarms. Rhythmic clusters made from aerodynamic transients.
    for at,vol,dur,side in [(1.318,-29.4,1.56,1.),(2.903,-36.2,.782,1.),(4.041,-29.71,1.28,1.),(5.345,-33.7,1.41,1.),(7.409,-28.1,2.13,-1.),(9.63,-32.6,1.92,-1.),(10.425,-29.7,1.67,-1.),(11.45,-28.46,1.67,-1.),(12.26,-34.9,1.371,-1.),(15.78,-32.3,2.34,1.),(16.512,-29.32,1.14,1.),(18.41,-28.4,2.04,1.),(19.8,-31.1,1.74,1.),(20.51,-26.84,1.37,1.),(21.117,-30.78,1.261,1.),(21.811,-31.6,1.526,1.)]:
        whip(b,at,dur,vol,side,rng.uniform(123,212),.223,True)
    for at,e0 in zip(t[::80],e[::80]):
        if e0<.3 or rng.random()>.0493*e0:continue
        dur=rng.uniform(.009,.086)
        v=seconds(dur)
        st=max(.22,rng.uniform(.15,1.))
        pan=rng.uniform(-.98,.2)+v/dur*.927
        b.add(at,hiss(v,rng.uniform(1610.,4510.),rng.uniform(5130.,14110.),2),-49.71+db(e0*st),pan,gate(v,0.,dur*.234,dur*.34,dur))
    for at in [6.92,11.33,16.34,19.72,20.859]:
        z=seconds(2.35)
        wobble=osc(z,373.+14.*np.sin(z*2.44)+23.*slow(z,1.624))
        b.add(at-.956,wobble,-44.,osc(z,.64,-pi/2),gate(z,.056,.89,1.09,2.3))
    b.reverb(2.69,.152,2106,.08)
    return b.write(29,14972)
if __name__=='__main__':storm()


def nearest():
    import math
    q=json.loads((p/'path.json').read_text(encoding='utf8'))
    clocks=np.array([r['t'] for r in q]);xyz=np.array([r['pos'] for r in q])
    sideaxes=np.array([r['axes'][1] for r in q])
    sites=[(5640,4360),(6090,4338),(7420,3960),(10980,2715),(12350,2148),(14170,1397)]
    def rail(y):return np.interp(y,*zip(*sites))
    pts=(5840,6300,6800,7280,7700,8150,8550,9000,9460,9960,10420,10860,11320,11800,12270,12700,13170,13600,13960)
    stops=[]
    def event(name,c):
        v=np.asarray(c).T-xyz
        d=np.linalg.norm(v,axis=1);i=np.argmin(d)
        side=np.dot(v[i],sideaxes[i])/d[i]
        if d[i]<910 and clocks[i]>=10.38:stops.append((round(clocks[i],4),round(d[i]),round(side,3),name))
    for sg in (-1,1):
        for i,y in enumerate(pts):
            y+=sg*(16 if i%3==2 else 8)
            x=sg*(299+42*math.sin(y*.001055)+11*math.cos(y*.00326))
            h=rail(y)+[103,67,54,84,65,131,136,91,63,131,97,73,137,81,47,116,74,91,124][i]
            event('column',[x,y,h])
    y=9160.-(clocks-14.83)*29.732
    event('lift',[np.zeros_like(y),y,rail(y)+10.])
    return sorted(stops)


def telltale(b,at,dur,g,side,rate,tones):
    # Cable or machinery resonance. Smoothly bend the frequencies downward during a pass.
    t=seconds(dur)
    env0=gate(t,0.,dur*.283,dur*.337,dur)**2
    tt=(t-.294*dur)/(.112*dur)
    slide=(tt*tt+1.)**(-.5)*tt
    pan=.573*side+.337*slide
    moment=(1.-rate*slide)*(.994+.009*slow(t,7.7))
    y=np.zeros_like(t)
    for i,m in enumerate(tones):
        a=1./(1.+i*.536)
        hz=moment*m
        y+=a*(.41*osc(t,hz,rng.uniform(-pi,pi))+.485*osc(t,hz*1.018,rng.uniform(-pi,pi))+.25*metal(t,m,rng.uniform(4.5,18.4)))
    b.add(at-dur*.293,y,g,pan,env0)

def gantry():
    rng.bit_generator.state=np.random.default_rng(9783132).bit_generator.state
    b=Bus(46,'Gantry')
    t=seconds(26.8)
    e0=gate(t,-1,4.,21.,23.11)
    # The acoustic bed from the launch site grows as the camera approaches.
    h=.185*e0+.532*gate(t,4.57,10.25,19.,23.14)+.369*gate(t,10.,11.4,15.813,17.382)+.818*gate(t,17.,19.62,21.684,23.5)
    amp=(1.+.112*slow(t,1.062)+.102*osc(t,.689))*h
    b.air(0,t,26.,78.,-30.18,amp,.334,4.617,.23)
    b.air(0,t,92.,189.,-33.28,amp,.645,7.5,.143)
    for freq,pan,level in [(32.75,.0,-29.8),(58.13,-.31,-30.6),(77.78,.53,-33.7),(117.9,-.255,-34.46),(155.2,.173,-38.)]:
        # Blade-pass tone and out-of-phase air intakes.
        f=freq*(1.+.007*slow(t,1.42)+.019*slow(t,.71))
        low=osc(t,f,rng.uniform(-pi,pi))
        node=metal(t,freq,8.)
        bone=gate(t,5.72,10.05,21.,22.8)
        b.add(0,.61*low+.64*node,level,pan,amp*(.87+.25*bone))
    # Major structures emerge: end of the overpass, foot of the north leg, last sheath before cloud.
    for at,dur,g,side,hz in [(7.47,2.7,-25.,-.91,70.),(8.426,1.774,-29.,1.,128.),(9.435,2.91,-27.7,-1.,117.5),(10.263,2.467,-22.4,-.83,97.3),(11.303,.71,-26.7,1.,139.),(12.283,1.236,-29.8,1.,227.4),(15.55,1.24,-27.17,-1.,117.2),(16.748,1.12,-24.17,-1.,87.4),(17.385,1.78,-26.11,.94,152.4),(18.46,2.422,-27.22,-.87,116.4),(19.922,2.324,-20.7,1.,80.91),(20.24,.861,-25.4,1.,146.7),(20.572,1.41,-22.8,1.,127.),(20.891,.561,-29.78,-1.,134.48),(21.47,1.711,-24.3,1.,120.33),(22.319,2.41,-24.6,.972,63.86)]:
        whip(b,at,dur,g,side,hz,.431)
    for at,dist,side,name in nearest():
        if name=='lift':
            telltale(b,at+.276,1.156,-27.72,.854,.397,[216.,441.,778.,1163.,1861.])
            for i in range(3):
                knock(b,at+.072+.043*i,[112.,328.,540.,712.7],-21.06,.613,.341,.38)
            continue
        level=-24.78-13.76*np.log10(max(93.,dist)/100.)+rng.uniform(-1.77,.762)
        dur=.298+.62*dist/580.
        direction=-1.0 if side<0. else 1.
        whip(b,at,dur,level,direction,145.-dist*.057,.344)
        if dist<401:
            telltale(b,at,dur*1.21,level-7.6,side,.344,[227.,386.,487.6,1197.2])
            knock(b,at+.016,[95.,232.,341.,811.,1647.],level-3.4,side*.74,.26)
    # A warning relay and the massive slow response of the upper linkage.
    for at,level in [(10.187,-21.7),(12.179,-24.4),(13.706,-19.1),(15.812,-22.2),(18.434,-22.9),(19.941,-18.),(20.378,-21.17),(21.268,-19.14)]:
        knock(b,at,[38.76,65.1,155.9,205.4,302.,625.,987.1],level,-.19,1.771,.126)
        knock(b,at+.119,[78.37,99.13,221.4,396.,962.7],level-6.,.57,.59)
    telltale(b,19.921,3.531,-26.11,-.62,.331,[76.,119.,258.,412.])
    telltale(b,20.792,2.621,-29.49,-.17,.457,[258.,413.,993.,1656.])
    telltale(b,21.632,3.151,-30.79,.59,.332,[115.,210.,341.,622.,1251.])
    r0=gate(t,18.789,19.918,20.912,22.406)
    pulse=(.74+.28*osc(t,15.36*env(t,(0,1.),(18.,1.),(20.78,1.5),(23.,.47))))
    b.air(0,t,147.,749.,-30.3,r0*pulse,.72,11.4,.32)
    b.air(0,t,986.,3470.,-34.8,r0*pulse,.676,7.034,.37)
    b.reverb(2.41,.309,2329.,.097)
    return b.write(24.5,12504.)
if __name__=='__main__':gantry()


def surge(bus,at,basegain,span=1.,root=32.7,side=.0,tail=1.087):
    # A bidirectional pressure fall with a short, well-localized high-frequency front.
    t=seconds(4.17*span)
    dt=t/span
    droop=(root-3.)+17.3*np.exp(-dt*2.13)+69.*np.exp(-dt*15.036)
    thump=osc(t,droop)
    wobble=.68*osc(t,droop*1.987)+.36*osc(t,droop*2.992)+.235*osc(t,droop*4.966)
    body=drop(dt,.0006,.009,.04,.357*tail)
    y=thump*body+.417*wobble*drop(dt,.004,.031,.1,.336*tail)
    y+=.577*hiss(t,28.,127.,3)*drop(dt,.0,.015,.18,.51*tail)
    y+=.237*hiss(t,145,966)*drop(dt,.0,.003,.031,.297*tail)
    y+=.16*hiss(t,1277.,5514.)*drop(dt,.0,.002,.014,.177*tail)
    bus.add(at,np.tanh(y*1.37),basegain,side*.186,fall(t,3.12*span,4.17*span))
    bus.air(at,t,49,284,basegain-13.,drop(dt,.016,.025,.1,.349*tail),.91,6.4,.346)
def static_cluster(bus,at,span,db0,side):
    # A rapidly branching corona. Keep individual spikes short, with irregular echo spacing.
    dur=rng.uniform(.006,.019)
    for i in range(int(5.+span*51.)):
        age=span*rng.random()
        t=seconds(rng.uniform(.006,.051))
        g=drop(t,.0,.00029,.0008,.0035)
        v=osc(t,rng.uniform(370.,811.)*(1.+2.831*np.exp(-t*361.)))*.47
        v+=hiss(t,1578.,10465.,2)*.38
        b=metal(t,3716.,7.16)*drop(t,0.,.00012,0.,.0014)
        bus.add(at+age,b*.18+v*g,db0-age/span*6.-rng.uniform(.13,7.),side+rng.uniform(-.277,.28))


def plasma():
    rng.bit_generator.state=np.random.default_rng(553873).bit_generator.state
    b=Bus(46,'Pressure')
    start=16.
    t=seconds(21.)
    x=t+start
    # Entry into the cloud is a thinning of the high air, with the machine still present under it.
    cloud=gate(x,18.19,21.936,22.923,24.97)
    pull=gate(x,22.81,24.094,24.438,26.71)
    fire=gate(x,23.33,24.937,29.671,31.487)
    swell=gate(x,27.67,29.232,29.57,30.56)
    e=fire*(.72+.154*slow(t,1.452))+.39*pull
    energy=.367*cloud+e+.432*swell
    # Two slowly beating compression fields. Separate coherent sub-bass and diffuse air.
    drive=env(x,(16.,.8),(22.36,.887),(24.53,1.136),(26.338,.95),(28.45,1.091),(29.349,1.52),(30.71,.614),(33.4,.41))
    drift=.049*slow(t,1.6)+.076*slow(t,3.451)+.035*slow(t,7.13)
    pump=(1.+.211*osc(t,(2.416+drift)*drive)+.048*slow(t,19.35))
    wave=1.+.141*osc(t,5.46*drive)+drift
    hard=hiss(t,24.,86.,3)
    below=filt(pink(t),(31.,88.),order=4)
    ram=(36.+drive*3.24)*(1.+.008*drift)
    bed=.367*osc(t,ram)+.436*osc(t,ram*1.497,1.78)+.211*osc(t,ram*3.019,-1.467)
    tr=.686*hard+.281*unit(below)+.375*bed
    grip=np.tanh(1.336*(1.+drift)*tr)
    b.add(start,grip,-14.73,.0,pump*energy)
    b.air(start,t,31.,93.,-24.27,energy*wave,.527,5.62,.242)
    b.air(start,t,72.,227.,-26.04,energy*pump,.875,3.83,.188)
    b.air(start,t,157.,616.,-28.5,e*wave+.638*swell,.76,7.33,.236)
    b.air(start,t,439.,1065.,-31.5,e*wave+.341*swell,.772,10.4,.281)
    # Rising back-lit particles and the incandescent trail attach to the microphone just past the lip.
    arc=gate(x,23.68,24.572,29.853,30.886)
    hiss0=arc*(.486+.433*pull+.764*swell)*wave
    b.air(start,t,800.,2484.,-33.31,hiss0,.836,13.64,.21)
    b.air(start,t,2250.,6857.,-38.56,hiss0,.915,23.5,.32)
    b.air(start,t,6400.,15250.,-45.48,hiss0**1.17,.942,37.,.171)
    b.air(start,t,186.,691.,-33.01,cloud*fall(x,22.16,23.18),.611,2.22,.213)
    for h,ang,lv in [(43.61,.27,-29.4),(65.411,-.42,-29.),(130.813,.24,-31.6),(195.998,-.26,-33.53),(391.995,.66,-38.05),(523.26,-.73,-40.31),(784.2,.63,-42.18)]:
        amp=gate(x,18.75,23.66,29.747,31.776)*(.67+.34*slow(t,.917))
        f=h*(.968+.032*rise(x,20.516,24.47)+.002*slow(t,4.55))
        v=.42*osc(t,f)+.36*osc(t,f*.9924,.395)+.69*metal(t,h,rng.uniform(16.,23.))
        b.add(start,v,lv,ang,amp)
    # Ionization rises continuously to the 29.40 s pulse. No new beat or melody underneath the score.
    acc=2.**env(x,(16.,-1.),(22.19,-.634),(23.36,-.325),(24.141,.121),(24.73,.354),(26.47,.01),(28.2,.338),(29.,.733),(29.43,1.446),(29.63,1.375),(30.3,.2),(31.32,-.947))
    for j,h in enumerate([52.,78.067,104.36,156.214,312.42,625.27,1249.03]):
        pan=.614*osc(t,.148+j*.061,j*2.71)
        p=gate(x,21.623,24.66,29.411,30.899)*(.743+.27*slow(t,1.76))
        v=osc(t,h*acc*(1.+drift*.029))
        v+=.571*osc(t,h*acc*(.997+drift*.016),rng.random()*pi)
        b.add(start,v,-32.6-j*1.856,pan,p*(.693+.842*swell))
    for at,dur,lv,sign,hz in [(22.21,1.88,-27.139,-1.,119.),(23.94,3.26,-23.51,-1.,97.),(24.583,1.671,-23.57,1.,185.),(25.339,2.49,-24.84,-1.,108.),(26.271,1.994,-25.344,1.,142.),(27.24,2.73,-25.964,-1.,154.),(28.719,1.447,-25.78,1.,155.),(29.178,1.653,-21.24,-1.,221.),(29.633,2.37,-23.86,1.,351.),(30.543,2.557,-28.98,-1.,126.)]:
        whip(b,at,dur,lv,sign,hz,.458,True)
    for at in [23.822,24.215,24.48,24.881,25.94,26.861,27.17,27.68,28.31,28.763,29.165,29.371,29.895,30.341]:
        static_cluster(b,at,rng.uniform(.065,.248),-23.5-rng.uniform(-.6,6.4),rng.uniform(-.77,.77))
    for at,db,dur,key in [(22.514,-23.1,1.296,38.9),(23.944,-15.61,1.472,43.66),(24.678,-18.876,1.301,43.38),(26.707,-22.7,1.611,38.9),(28.019,-21.687,1.56,29.131),(29.409,-12.915,1.345,32.703)]:
        surge(b,at,db,dur,key,tail=1.304 if at==29.409 else .851)
    # A thin interruption in the rushing air before the leading pressure front.
    fadein=gate(x,29.116,29.351,29.404,29.439)
    b.audio[n(start):n(start)+len(t)]*=(1.-.72*fadein[:,None])
    b.reverb(3.48,.207,1556,.111)
    return b.write(23.17,15920.)
if __name__=='__main__':plasma()


def orbit():
    # Subjective vibration from the last moments near the engine. The attack fades into vacuum.
    rng.bit_generator.state=np.random.default_rng(207504).bit_generator.state
    b=Bus(46,'Orbit')
    a=26.;t=seconds(20.);x=t+a
    e=gate(x,27.63,30.732,37.254,46.)
    rr=(.622+.378*gate(x,30.21,32.147,34.63,37.173))*(.949+.079*slow(t,1.51))
    # Sparse high-Q overtones. The tonal bed follows only the common partials of the selected music.
    for i,(hz,lv) in enumerate([(32.703,-30.53),(65.407,-35.27),(97.999,-33.66),(130.812,-37.242),(195.998,-37.41),(261.626,-41.),(391.995,-42.4),(523.25,-44.813),(784.0,-51.71)]):
        falloff=fall(x,36.748,41.343) if hz in (97.999,195.998) else 1.
        k=i%3
        ph=rng.normal()
        f=hz*(1.+.0017*slow(t,.75)+.123*fall(x,29.257,30.88))
        q=osc(t,f,ph)+.44*osc(t,f*1.0031,-ph)
        voice=.654*metal(t,hz,rng.uniform(50.,125.))
        pan=.174*osc(t,.19+i*.042,ph)
        for sg in (-1,1):
            y=q*.365+.374*osc(t,f*(1.+sg*.0027),ph+sg*1.21)+.437*voice
            bias=.54 if i<=1 else .754
            b.add(a,y,lv,pan+sg*bias,e*rr*falloff)
    u=gate(x,28.697,30.494,30.915,33.984)
    b.air(a,t,24.7,68.,-28.171,.67*e+.69*u,.44,2.799,.111)
    b.air(a,t,85.,207.,-36.62,.34*e+.74*u,.68,1.57,.194)
    # Upper-frequency echoes pulled outwards as more exhaust shafts appear.
    for at,d,h,pan,lv in [(30.3,6.3,391.995,-.7,-39.),(31.1,5.56,130.816,.75,-36.),(32.34,5.94,261.625,-.543,-41.),(33.436,4.72,523.25,.44,-42.),(34.637,6.81,391.995,-.712,-43.5),(36.18,5.13,195.998,.62,-42.8),(37.136,6.18,784.,-.776,-45.58),(39.536,5.91,311.127,.259,-46.341)]:
        t0=seconds(d)
        glow=gate(t0,0.,.187*d,.211*d,d)**1.31
        tonic=h*(1.+.034*fall(t0,0.,d*.337)+.00093*slow(t0,1.107))
        ghost=osc(t0,tonic)+.817*metal(t0,h,134.)+.17*osc(t0,tonic*1.9992)
        b.add(at,ghost,lv,pan*osc(t0,.07126,1.187),glow)
    b.reverb(5.73,.463,1429.,.181)
    return b.write(22.,9600.)
if __name__=='__main__':orbit()

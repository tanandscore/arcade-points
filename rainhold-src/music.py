import numpy as np,soundfile as sf,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; rng=np.random.default_rng(5); f=lambda n:440*2**((n-69)/12)
def lp(x,c,o=2): return sosfilt(butter(o,min(c,20000)/(SR/2),output='sos'),x)
def hp(x,c,o=2): return sosfilt(butter(o,c/(SR/2),'high',output='sos'),x)
class T:
    def __init__(s,L): s.n=int(L*SR); s.d=np.zeros((s.n,2)); s.w=np.zeros((s.n,2))
    def put(s,x,t,v=1,p=0,w=.3):
        i=int(t*SR); a=np.sqrt((1-p)/2),np.sqrt((1+p)/2); idx=(np.arange(len(x))+i)%s.n # wraps so the loop is seamless
        for c in(0,1): np.add.at(s.d[:,c],idx,x*v*a[c]); np.add.at(s.w[:,c],idx,x*v*a[c]*w)
def env(n,a,r,d=0,su=1):
    e=np.ones(n)*su; A=min(int(a*SR),n); e[:A]=np.linspace(0,1,A)**.7
    if d: D=min(int(d*SR),n-A); e[A:A+D]=np.linspace(1,su,D)
    Rn=min(int(r*SR),n); e[-Rn:]*=np.linspace(1,0,Rn)**1.5; return e
_c={}
def piano(n,d=3.,v=.8):
    k=(n,round(d,2),round(v,1))
    if k in _c: return _c[k]
    N=int(d*SR); t=np.arange(N)/SR; F=f(n); x=np.zeros(N)
    for h in range(1,14):
        fh=F*h*np.sqrt(1+.0004*h*h)
        if fh>12000: break
        for dt in(-.6,.5): x+=np.sin(2*np.pi*(fh+dt*h*.15)*t+rng.random()*6)*np.exp(-t*(.7+.32*h+F/900))*(1/h**(1.5-.5*v))
    x+=lp(rng.standard_normal(N),900)*np.exp(-t*60)*.35; x*=env(N,.002,.12); _c[k]=x*.16; return _c[k]
def ens(n,d,a=.08,r=.25,br=2600,voices=7,vib=5.2):
    k=('e',n,round(d,3),a,r,br)
    if k in _c: return _c[k]
    N=int((d+r)*SR); t=np.arange(N)/SR; x=np.zeros(N)
    for i in range(voices):
        F=f(n)*2**(rng.normal(0,5)/1200); ph=2*np.pi*F*t+ .012*F/60*np.sin(2*np.pi*(vib+rng.normal(0,.3))*t+rng.random()*6)*np.minimum(1,t*3)+rng.random()*6; m=int(min(18,9000/F))
        for h in range(1,m): x+=np.sin(ph*h)/h
    x=lp(x,br); x=hp(x,90)+.0; x*=env(N,a,r); _c[k]=x*.035; return _c[k]
def stac(n,v=1): return ens(n,.09,.006,.11,3800+1500*v,5)
def brass(n,d):
    k=('b',n,round(d,3))
    if k in _c: return _c[k]
    N=int((d+.18)*SR); t=np.arange(N)/SR; x=np.zeros(N); e=env(N,.045,.18,.25,.8)
    for i in range(4):
        F=f(n)*2**(rng.normal(0,4)/1200); ph=2*np.pi*F*t+.02*np.sin(2*np.pi*5*t)*np.minimum(1,t*2)*F/50+rng.random()*6
        for h in range(1,int(min(16,8000/F))): x+=np.sin(ph*h)/h**(1.9-.9*e)
    _c[k]=lp(x,4200)*e*.06; return _c[k]
def choir(n,d):
    N=int((d+.6)*SR); t=np.arange(N)/SR; x=np.zeros(N)
    for i in range(6):
        F=f(n)*2**(rng.normal(0,7)/1200); ph=2*np.pi*F*t+.03*np.sin(2*np.pi*(4.8+rng.random())*t)*F/60+rng.random()*6
        for h in range(1,int(min(24,5000/F))): fr=F*h; g=np.exp(-((fr-700)/260)**2)+.6*np.exp(-((fr-1100)/220)**2)+.25*np.exp(-((fr-2600)/500)**2)+.08; x+=np.sin(ph*h)*g/h**.4
    return x*env(N,.25,.6)*.035
def taiko(v=1,F=62):
    N=int(.9*SR); t=np.arange(N)/SR; return (np.sin(2*np.pi*(F*t+18*(1-np.exp(-t*28))/28*3))*np.exp(-t*6)+lp(rng.standard_normal(N),700)*np.exp(-t*30)*.9+hp(rng.standard_normal(N),2500)*np.exp(-t*90)*.15)*.6*v
def snare(v=1):
    N=int(.28*SR); t=np.arange(N)/SR; return (hp(lp(rng.standard_normal(N),8500),900)*np.exp(-t*17)*.5+np.sin(2*np.pi*190*t)*np.exp(-t*24)*.5)*.42*v
def hat(v=1,d=.05): N=int(d*4*SR); t=np.arange(N)/SR; return hp(rng.standard_normal(N),7500)*np.exp(-t/d)*.09*v
def cym(d=2.6): N=int(d*SR); t=np.arange(N)/SR; return hp(rng.standard_normal(N),3800)*np.exp(-t*1.7)*np.minimum(1,t*60)*.16
def bass(n,d): 
    N=int((d+.05)*SR); t=np.arange(N)/SR; F=f(n); x=sum(np.sin(2*np.pi*F*h*t)/h**1.2 for h in range(1,9)); return np.tanh(lp(x,900)*1.4)*env(N,.006,.05,.1,.75)*.17
IR=None
def out(s,name,q=.62):
    global IR
    if IR is None: n=int(3.0*SR); t=np.arange(n)/SR; IR=np.stack([lp(rng.standard_normal(n),5200)*np.exp(-t*2.1)*np.minimum(1,t*50) for _ in(0,1)],1); IR/=np.sqrt((IR**2).sum(0))
    w=np.zeros_like(s.d)
    for c in(0,1): y=fftconvolve(np.r_[s.w[:,c],s.w[:,c]],IR[:,c]); w[:,c]=y[s.n:2*s.n]
    x=s.d+w*.9; x=np.stack([hp(np.r_[x[-SR:,c],x[:,c]],32)[SR:] for c in(0,1)],1); x/=np.percentile(abs(x),99.8)/q; x=np.tanh(x*1.15)/1.05; sf.write('/tmp/m.wav',x,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/m.wav','-c:a','libmp3lame','-b:a','112k',f'web/public/{name}.mp3']); print(name,round(s.n/SR,2),os.path.getsize(f'web/public/{name}.mp3'))
C=lambda s:[int(x) for x in s.split()]
# ---- calm : slow piano over strings
b=60/66; s=T(b*4*16); ch=[C('38 50 57 60 65'),C('34 50 58 62 65'),C('41 53 57 60 65'),C('36 52 55 60 64'),C('38 50 57 60 65'),C('43 50 58 62 67'),C('45 52 57 61 64'),C('45 52 57 60 64')]
mel=[(0,69,2),(2,74,1.5),(3.5,72,.5),(4,70,3),(7,69,1),(8,67,1.5),(9.5,65,.5),(10,69,2),(12,64,3.5),(16,69,1),(17,72,1),(18,77,2),(20,74,1.5),(21.5,72,.5),(22,70,2),(24,69,1.5),(25.5,67,.5),(26,64,2),(28,61,1),(29,64,3)]
for k in range(16):
    c=ch[k%8]; t0=k*4*b
    for i,j in enumerate([0,2,3,4,3,2,4,3]): s.put(piano(c[j]+(12 if k>=8 and j>2 else 0),3.4,.45),t0+i*b/2+rng.normal(0,.008),.55 if i else .8,-.2+.08*j,.55)
    for j in(1,2,3): s.put(ens(c[j],4*b,.9,1.4,1100+(k//8)*500),t0,.42,(-.5,.0,.5)[j-1],.7)
    s.put(ens(c[0],4*b,.6,1.2,600),t0,.5,.1,.4)
for t,n,d in mel:
    s.put(piano(n+0,4,.7),t*b,.95,.12,.6); s.put(ens(n,d*b,.25,.6,2200),(t+32)*b,.6,-.25,.7); s.put(piano(n+12,4,.5),(t+32)*b,.6,.2,.7)
out(s,'calm',.5)
# ---- battle : driving strings, drums, brass theme (4/4, 150)
def fight(name,bpm,key,boss=False):
    b=60/bpm; bars=32; s=T(b*4*bars); pr=[0,0,-4,-2,0,3,-4,-5] if not boss else [0,1,0,-2,0,1,-4,-5]
    ost=[0,7,12,7,15,7,12,7,0,7,12,7,14,12,10,7] if not boss else [0,12,1,12,0,12,3,12,0,12,1,12,6,5,3,1]
    th=[(0,12,1.5),(1.5,15,.5),(2,19,1.5),(3.5,17,.5),(4,15,1),(5,14,1),(6,10,2),(8,8,1.5),(9.5,12,.5),(10,15,1.5),(11.5,14,.5),(12,10,1),(13,14,1),(14,17,2),(16,12,1.5),(17.5,15,.5),(18,19,1),(19,24,1),(20,22,1.5),(21.5,19,.5),(22,15,2),(24,20,1.5),(25.5,19,.5),(26,17,1),(27,15,1),(28,14,1),(29,17,1),(30,11,2)]
    if boss: th=[(0,12,3),(3,13,1),(4,12,2),(6,7,2),(8,10,3),(11,12,1),(12,13,2),(14,10,2),(16,15,3),(19,13,1),(20,12,2),(22,19,2),(24,18,3),(27,17,1),(28,13,2),(30,11,2)]
    for k in range(bars):
        r=key+pr[k%8]; t0=k*4*b; sec=k//8
        for i in range(16):
            n=r+24+ost[i]; s.put(stac(n,i%4==0),t0+i*b/4,(1.0 if i%4==0 else .62)*(.9 if sec else .75),.35,.3)
            if sec%2: s.put(stac(n+12,0),t0+i*b/4,.35,-.4,.35)
        for i in range(8): s.put(bass(r+(0 if i%4!=3 else 12),b*.42),t0+i*b/2,.95,0,.05)
        m3=4 if pr[k%8] in(-4,-2,3) and not boss else 3
        for j,n in enumerate((r+24,r+24+m3,r+31)): s.put(ens(n,4*b,.12,.4,1700),t0,.45,(-.6,.1,.6)[j],.5)
        if sec>=2 or boss:
            for j,n in enumerate((r+36,r+36+m3,r+43)): s.put(choir(n,4*b),t0,.55,(-.5,.0,.5)[j],.8)
        for i,v in ((0,1),(1.5,.7),(2,.9),(3.25,.6),(3.5,.8)): s.put(taiko(v,58 if i<3 else 78),t0+i*b,.85,0,.25)
        if sec or boss:
            for i in(1,3): s.put(snare(1),t0+i*b,.9,.1,.25)
            for i in range(8): s.put(hat(1 if i%2 else .6),t0+i*b/2,.9,-.3,.1)
        if k%8==0: s.put(cym(),t0,.9,-.2,.4)
        if k%8==7:
            for i in range(8): s.put(taiko(.5+.06*i,70+i*6),t0+(2+i*.25)*b,.7,-.4+.1*i,.3)
    for rep in(1,3) if not boss else(0,1,2,3):
        for t,n,d in th:
            s.put(brass(key+24+n,d*b*.95),(rep*32+t)*b,.8,-.15,.45)
            if rep==3: s.put(ens(key+36+n,d*b,.05,.25,4200),(rep*32+t)*b,.8,.3,.5); s.put(brass(key+12+n,d*b*.95),(rep*32+t)*b,.5,.2,.4)
    if not boss:
        for t,n,d in th: s.put(ens(key+36+n,d*b,.06,.3,3600),(2*32+t)*b,.8,.25,.6)
    out(s,name,.6)
fight('battle',152,38); fight('boss',168,36,True)
b=60/70; s=T(b*4*8+5)
for k,c in enumerate([C('41 53 57 60 65'),C('36 52 55 60 67'),C('38 53 57 62 65'),C('34 53 58 62 65'),C('41 53 57 60 69'),C('36 55 60 64 67'),C('34 53 58 62 70'),C('41 53 57 60 65')]):
    for i,j in enumerate([0,2,3,4,3,4,3,2]): s.put(piano(c[j]+12*(j>2),3.6,.5),(k*4+i/2)*b,.7,0,.6)
    for j in range(4): s.put(ens(c[j],4*b,.8,1.4,1500+k*160),k*4*b,.4+.04*k,-.5+.33*j,.7)
for t,n,d in[(0,72,2),(2,77,2),(4,76,1.5),(5.5,74,.5),(6,72,2),(8,74,2),(10,77,1),(11,81,1),(12,82,3),(15,81,1),(16,84,3),(19,82,1),(20,79,2),(22,76,2),(24,77,2),(26,74,2),(28,77,4)]: s.put(ens(n,d*b,.15,.6,3000),t*b,.75,.15,.7); s.put(piano(n,4,.7),t*b,.7,0,.6)
out(s,'dawn',.5)

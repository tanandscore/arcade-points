# own music, made from bell partials, bowed strings and a low drum. Nothing sampled from anyone
import numpy as np,subprocess,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
SR=32000; rg=np.random.default_rng(4)
def env(n,a,r): e=np.ones(n); A=max(1,int(a*SR));R=max(1,int(r*SR)); e[:A]=np.linspace(0,1,A)**1.5; e[-R:]*=np.linspace(1,0,R)**1.5; return e
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x)
def bell(m,d=7,v=1):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m);o=np.zeros(n)
    for r,a,k in((.5,.7,.5),(1,1,.8),(1.19,.6,1.),(1.5,.35,1.3),(2,.55,1.5),(2.51,.2,2.2),(2.66,.2,2.4),(3.01,.22,3),(4.1,.12,4.5),(5.4,.07,7)): o+=a*np.sin(6.2832*f*r*t+rg.random()*6)*np.exp(-t*k*.62)*(1+.12*np.sin(6.28*(.7+r*.3)*t))
    return o*v*.3*env(n,.004,.4)
def bow(m,d,v=1,br=1400,a=.5,r=.7):
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros(n)
    for k in range(5):
        f=hz(m)*(1+rg.normal()*.0016); vib=1+.0035*np.sin(6.28*(5+rg.random()*.7)*t+rg.random()*6)*np.clip(t/1.2,0,1); ph=np.cumsum(f*vib)/SR+rg.random(); o+=2*(ph%1)-1
    o=lp(o,br)+.05*lp(rg.normal(size=n),2500)*np.abs(np.sin(6.28*3*t)); return o*v*.11*env(n,a,r)
def drum(v=1,f=52,d=.9):
    n=int(d*SR);t=np.arange(n)/SR; return (np.sin(6.283*np.cumsum(f*(1+1.6*np.exp(-t*38)))/SR)*np.exp(-t*5.5)+.35*lp(rg.normal(size=n),900)*np.exp(-t*34))*v*.8
def tick(v=1): n=int(.09*SR);t=np.arange(n)/SR; return (rg.normal(size=n)-lp(rg.normal(size=n),3000))*np.exp(-t*70)*v*.16
def voice(m,d,v=1):
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros(n)
    for k in range(4):
        f=hz(m)*(1+rg.normal()*.003)*(1+.006*np.sin(6.28*(4.6+rg.random())*t+rg.random()*6)); ph=np.cumsum(f)/SR; o+=2*((ph+rg.random())%1)-1
    y=0
    for F,B,A in((430,110,1),(820,140,.6),(2600,300,.10)): y=y+A*sosfilt(butter(2,[F-B,F+B],'band',fs=SR,output='sos'),o)
    return y*v*.35*env(n,1.2,1.6)
L=int(3.4*SR); ir=np.stack([rg.normal(size=L)*np.exp(-np.arange(L)/SR*2.0) for _ in range(2)]); ir=np.stack([lp(x,4200) for x in ir]); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
def mixd(ev,T,name,wet=.4,lv=.2):
    N=int(T*SR); dry=np.zeros((2,N)); 
    for t,x,p in ev:
        i=(int(t*SR)+np.arange(len(x)))%N
        np.add.at(dry[0],i,x*np.cos((p+1)*.785)); np.add.at(dry[1],i,x*np.sin((p+1)*.785))
    out=dry.copy()
    for c in(0,1): w=fftconvolve(np.r_[dry[c],dry[c]],ir[c])[N:2*N]; out[c]+=wet*w
    out/=np.sqrt((out**2).mean())/lv*1.; out=np.tanh(out*1.1)/1.1; sf.write(f'/tmp/{name}.wav',out.T,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/tmp/{name}.wav','-c:a','libmp3lame','-b:a','96k',f'/home/claude/val/web/public/a/{name}.mp3']); print(name,T)

# strings plucked with a quill, a reed flute, hands on skin. The mode is Hijaz on D
def oud(m,d=2.2,v=1,br=.5):
    f=hz(m); n=int(d*SR); N=SR/f; P=int(N); fr=N-P; x=lp(rg.uniform(-1,1,P+2),5200*br+1500); y=np.zeros(n); y[:P+2]=x[:min(P+2,n)]; g=.996**(f/110)
    from scipy.signal import lfilter
    b=np.zeros(P+3); b[P]=g*.5*(1-fr); b[P+1]=g*.5; b[P+2]=g*.5*fr; e=np.zeros(n); e[:P]=x[:P]-x[:P].mean(); y=lfilter([1.],np.r_[1.,-b[1:]],e); y=y+.35*sosfilt(butter(2,[180,420],'band',fs=SR,output='sos'),y); y/=abs(y).max()+1e-6; return y*v*.42*env(n,.001,.25)
def ney(m,d,v=1,gl=0):
    n=int(d*SR);t=np.arange(n)/SR; f=hz(m)*2**((gl*np.exp(-t*9))/12)*(1+.007*np.sin(6.283*5.1*t)*np.clip((t-.35)/.8,0,1)); ph=6.283*np.cumsum(f)/SR; br=sosfilt(butter(2,[hz(m)*.9,min(hz(m)*3.2,9000)],'band',fs=SR,output='sos'),rg.normal(size=n)); o=np.sin(ph)+.32*np.sin(2*ph+.4)+.14*np.sin(3*ph)+.05*np.sin(4*ph)+br*.55; return o*v*.15*env(n,.09,.22)
def dum(v=1): return drum(v,74,.7)
def tek(v=1): n=int(.14*SR);t=np.arange(n)/SR; x=rg.normal(size=n); return (sosfilt(butter(2,[900,5200],'band',fs=SR,output='sos'),x)*np.exp(-t*46)+.3*np.sin(6.283*410*t)*np.exp(-t*40))*v*.5
def riq(v=1): n=int(.12*SR);t=np.arange(n)/SR; return sosfilt(butter(2,6500,'high',fs=SR,output='sos'),rg.normal(size=n))*np.exp(-t*34)*v*.20
import os; os.makedirs('/home/claude/val/web/public/a',exist_ok=True); D=[50,51,54,55,57,58,61,62,63,66,67,69,70]
# the stair: slow, a drone, a plucked question and a flute that answers late
b=.78; ev=[]; T=64*b
for i in range(8): ev.append((i*8*b-.5,bow(38,8*b+1.6,1.0,520,1.6,1.8),-.3)); ev.append((i*8*b-.5,bow(45 if i%4!=2 else 43,8*b+1.6,.6,700,1.6,1.8),.3))
ph=[(0,50),(1,57),(1.5,58),(2,57),(3,55),(3.5,54),(4,51),(5,50),(8,50),(9,54),(9.5,55),(10,57),(11,61),(11.5,62),(12,61),(13,58),(14,57),(16,62),(17,63),(17.5,62),(18,61),(19,58),(20,57),(21,55),(22,54),(23,51),(24,50),(26,45),(27,50),(28,51),(28.5,54),(29,55),(30,54),(31,51)]
for r in(0,32):
    for t,m in ph: ev.append(((t+r)*b,oud(m,2.6,.85,.45),-.15)); 
    for t,m in ph[::4]: ev.append(((t+r)*b,oud(m-12,3,.6,.3),.1))
for t,m,d,g in[(6,69,2.2,-1),(14.5,70,1,0),(15.5,69,3,-1),(24.5,66,1,0),(25.5,67,.8,0),(26.3,66,.7,0),(27,63,1,0),(28,62,3.6,-1),(38,74,2.5,-1),(40.5,73,.8,0),(41.3,70,.7,0),(42,69,3,-1),(48,69,1,0),(49,70,1,0),(50,73,1.6,-1),(51.6,74,2.6,0),(55,73,.7,0),(55.7,70,.7,0),(56.4,69,.8,0),(57.2,67,.8,0),(58,66,1,0),(59,63,1,0),(60,62,3.4,0)]: ev.append((t*b,ney(m,d*b+.2,.8,g),.25))
for i in range(32,64): 
    if i%8 in(0,3): ev.append((i*b,dum(.35),0))
    if i%8 in(5,): ev.append((i*b,tek(.25),.2))
mixd(ev,T,'stair',.5,.12)
# steel: ten beats, uneven on purpose
b=60/328; ev=[]; bars=24; T=bars*10*b; pat={0:('d',1.1),2:('t',.55),3:('t',.8),5:('d',.9),6:('d',.7),8:('t',.9),9:('t',.4)}; rt=[38,38,39,38,43,43,39,38,45,43,39,38]
for i in range(bars):
    r=rt[i%12]; t=i*10*b
    for k in range(10):
        ev.append((t+k*b,riq(.9 if k in(0,3,5,8) else .4),.35))
        if k in pat: q,v=pat[k]; ev.append((t+k*b,(dum if q=='d' else tek)(v*1.25),-.1 if q=='d' else .2))
        if k in(0,2,3,5,7,8): ev.append((t+k*b,oud(r+(0 if k in(0,5) else 12 if k in(3,8) else 7),.6,1.0,.8),-.3)); 
    ev.append((t,bow(r,10*b+.2,1.0,900,.03,.2),-.2)); ev.append((t,bow(r+12,10*b+.2,.5,1500,.05,.2),.3))
    if i%4==3: [ev.append((t+k*b,dum(.7+.05*k),0)) for k in(7,8,9)]
mel=[(0,62,3),(3,63,2),(5,66,3),(8,67,2),(10,69,5),(15,70,2),(17,69,3),(20,67,3),(23,66,2),(25,63,3),(28,66,2),(30,62,8),(40,67,3),(43,69,2),(45,70,3),(48,73,2),(50,74,5),(55,73,2),(57,70,3),(60,69,3),(63,70,2),(65,69,3),(68,67,2),(70,66,3),(73,63,2),(75,62,5)]
for o in(0,80,160):
    for t,m,d in mel:
        ev.append(((t+o)*b,oud(m,.9,.9,.9),.15)); 
        if o: ev.append(((t+o)*b,bow(m,d*b+.1,.8,2400,.04,.15),.3))
        if o==160: ev.append(((t+o)*b,ney(m+12,d*b+.05,.55),-.3))
mixd(ev,T,'steel',.24,.17)

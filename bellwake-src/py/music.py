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
    out/=np.sqrt((out**2).mean())/lv*1.; out=np.tanh(out*1.1)/1.1; sf.write(f'/tmp/{name}.wav',out.T,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/tmp/{name}.wav','-c:a','libmp3lame','-b:a','96k',f'/home/claude/bell/web/public/a/{name}.mp3']); print(name,T)
import os; os.makedirs('/home/claude/bell/web/public/a',exist_ok=True)
# the yard: D dorian, slow. a tune of falling thirds, answered by a bell that is not there
B=2.4; ev=[]; ch=[(38,45,53),(36,43,52),(41,48,57),(33,45,52),(38,45,53),(34,46,53),(36,43,55),(38,45,57)]
for i,c in enumerate(ch):
    t=i*4*B
    for k,m in enumerate(c): ev.append((t-.4,bow(m,4*B+1.4,.9 if k else 1.2,700 if k<2 else 1100,1.3,1.6),(-.4,.1,.45)[k]))
for t,m,d in[(4,69,3),(7,65,1),(8,67,4),(13,64,1.5),(14.5,65,1.5),(16,62,4),(20,69,2),(22,72,2),(24,70,3),(27,67,1),(28,69,4)]: ev.append((t*B,bow(m,d*B+.5,.75,2100,.35,.8),.2))
for t,m in[(0,62),(6,69),(11,65),(15.5,57),(18,74),(23,69),(26,62),(31,57)]: ev.append((t*B,bell(m,8,.35),-.3))
for t in(12,28): ev.append((t*B,voice(62,3.8*B,.5),-.1)); ev.append((t*B,voice(57,3.8*B,.4),.3))
mixd(ev,32*B,'yard',.55,.12)
# the fight: 6/8, low strings, frame drums
def fight(name,bpm,roots,mel,extra=0):
    b=60/bpm; ev=[]; T=len(roots)*6*b
    for i,r in enumerate(roots):
        t=i*6*b
        for k,(o,v) in enumerate(((0,1.2),(12,.7),(7,.8),(0,1.),(12,.7),(10 if i%4==3 else 7,.9))): ev.append((t+k*b,bow(r+o,b*.62,v*1.5,1500,.015,.12),-.35)); 
        for k in(0,3): ev.append((t+k*b,drum(1.0 if k==0 else .7),0))
        if i%2: ev.append((t+5*b,drum(.55,70),.3)); ev.append((t+4.5*b,drum(.4,78),-.3))
        for k in range(6): ev.append((t+k*b,tick(.9 if k%3==0 else .45),.4)); 
        ev.append((t,bow(r+19,6*b+.4,.42,1200,.3,.5),.35)); ev.append((t,bow(r+15 if r in(38,33) else r+16,6*b+.4,.38,1200,.3,.5),-.1))
        if extra: ev.append((t,voice(r+24,6*b+.5,.55),.1)); ev.append((t,voice(r+31,6*b+.5,.4),-.3)); ev.append((t+0*b,bell(r+(24 if i%2 else 12),5,.55),.0)) if i%2==0 else None
    for t,m,d in mel: ev.append((t*b,bow(m,d*b+.12,.95,2600,.05,.18),.15)); ev.append((t*b,bow(m-12,d*b+.12,.55,1700,.05,.18),-.15))
    mixd(ev,T,name,.3,.17)
R=[38,38,34,36,38,38,41,33,38,34,36,33]
m=[(12,62,3),(15,65,2),(17,67,1),(18,69,4),(22,67,2),(24,65,3),(27,62,3),(36,69,3),(39,72,3),(42,70,3),(45,69,2),(47,67,1),(48,69,6),(54,65,2),(56,64,1),(57,62,3),(60,64,4),(64,65,2),(66,61,6)]
fight('fight',212,R,m)
fight('warden',176,[38,38,39,38,34,34,33,33,38,41,39,33],[(0,74,5),(5,75,1),(6,74,6),(12,70,3),(15,69,3),(18,69,6),(24,65,3),(27,67,3),(30,65,3),(33,62,3),(36,64,6),(42,61,6),(48,74,3),(51,77,3),(54,75,3),(57,74,3),(60,70,6),(66,69,6)],1)

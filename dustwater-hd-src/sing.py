# "The Long Way Round": words, tune and playing all made here
import numpy as np, soundfile as sf, pyworld as pw, os, sys, scipy.signal as ss
os.chdir('/home/claude/tts'); from kokoro_onnx import Kokoro
K=Kokoro('k.onnx','v.bin'); st=K.get_voice_style; V=st('am_fenrir')*.55+st('am_onyx')*.25+st('am_michael')*.20; SR=24000; BEAT=60/66
G=dict(G2=43,A2=45,B2=47,C3=48,D3=50,E3=52,Fs3=54,G3=55,A3=57,B3=59,C4=60,D4=62,E4=64)
hz=lambda m:440*2**((m-69)/12)
# each word: (text, [(note, beats) for each syllable]); 3 beats to the bar
L=lambda s:[(w.split(':')[0].replace('_',' '),[(n.split('/')[0],float(n.split('/')[1])) for n in w.split(':')[1].split('+')]) for w in s.split()]
V1=[L("I:D3/1 laid:G3/2 a:G3/1 line:A3/2 across:B3/1+B3/2 the:A3/1 land:G3/4"),L("And:E3/1 never:G3/1+G3/1 asked:A3/1 them:G3/1 why:D3/6"),L("I:D3/1 had:G3/2 a:G3/.5 good:A3/.5 hat:B3/2 and:B3/.5 a:B3/.5 steady:D4/1+B3/1 hand:A3/4"),L("And:G3/1 half:E3/2 of:G3/.5 the:G3/.5 western:A3/1.5+B3/1.5 sky:G3/6")]
CH=[L("So:B3/1 ride,:D4/4 ride:B3/1 slow:A3/6"),L("There's:G3/1 nobody:A3/1+A3/1+B3/1 left:A3/1 to:G3/1 outrun:E3/2+G3/6"),L("The:D3/.5 ones:G3/1.5 that:G3/.5 you:G3/.5 love:B3/2 and:B3/.5 the:B3/.5 ones:D4/1.5 that:B3/.5 you:A3/1 know:B3/4"),L("Are:A3/1 further:G3/1+E3/1 on:G3/1 than:A3/1 the:A3/1 sun:G3/7")]
V2=[L("I:D3/1 put:G3/2 a:G3/1 stone:A3/2 where:B3/.5 a:B3/.5 heart:B3/2 should:A3/1 be:G3/4"),L("And:E3/1 carried:G3/1+G3/1 it:A3/.5 eleven:A3/.5+G3/1+E3/1 years:D3/6"),L("The:D3/1 wind:G3/2 has:G3/.5 a:G3/.5 way:B3/2 of:B3/.5 forgiving:B3/.5+D4/1+B3/1 me:A3/4"),L("But:G3/1 only:E3/1+G3/1 when:G3/1 no:A3/1 one:B3/1 hears:G3/6")]
cache={}
def word(t):
    if t in cache: return cache[t]
    a,sr=K.create(t.strip(','),voice=V,speed=.82,lang='en-us'); a=a.astype(np.float64); i=np.where(abs(a)>.012)[0]; a=a[max(0,i[0]-360):i[-1]+700]; a/=max(.05,abs(a).max())*1.4
    f0,tm=pw.harvest(a,sr,f0_floor=60,f0_ceil=300,frame_period=5); sp=pw.cheaptrick(a,f0,tm,sr); ap=pw.d4c(a,f0,tm,sr); cache[t]=(f0,sp,ap); return cache[t]
def stretch(t,notes,shift=0,soft=0):
    f0,sp,ap=word(t); n=len(f0); e=np.sqrt(sp.sum(1)); e=np.convolve(e,np.ones(7)/7,'same'); v=f0>0; vi=np.where(v)[0]; a,b=(vi[0],vi[-1]) if len(vi) else (0,n-1); k=len(notes); cut=[a]
    for j in range(1,k): c=a+(b-a)*j/k; w=int((b-a)/k*.32); lo=int(max(a+2,c-w)); hi=int(min(b-2,c+w)); cut.append(lo+int(np.argmin(e[lo:hi+1])))
    cut.append(b); idx=list(range(0,a)); tgt=[0]*a; F=[hz(G[notes[0][0]]+shift)]*a; lead=a
    for j,(nn,bt) in enumerate(notes):
        D=int(round(bt*BEAT*200)); s,q=cut[j],cut[j+1]; L_=q-s; tail=(n-1-b) if j==k-1 else 0; D2=max(L_ if L_<D else int(D*.8),D-tail-(6 if j==k-1 else 0)); on=min(int(L_*.28),14); off=min(int(L_*.25),12); mid=max(1,L_-on-off); m=max(1,D2-on-off); x=np.concatenate([np.arange(s,s+on),s+on+np.linspace(0,mid-1,m),np.arange(q-off,q)]); idx+=list(x); tt=np.arange(len(x)); vib=np.clip((tt-45)/60,0,1)*.17*np.sin(tt*2*np.pi*5.2/200); F+=list(hz(G[nn]+shift+vib))
    idx+=list(range(b,n)); F+=[F[-1]]*(n-b); idx=np.clip(np.array(idx),0,n-1); i0=np.floor(idx).astype(int); i1=np.minimum(i0+1,n-1); u=(idx-i0)[:,None]; S=sp[i0]*(1-u)+sp[i1]*u; A=ap[i0]*(1-u)+ap[i1]*u; F=np.array(F); vv=v[np.round(idx).astype(int)]
    return F,vv,S,A,lead
def sing(lines,shift=0):
    T=0; ev=[]
    for ln in lines:
        for w,ns in ln: ev.append((T,w,ns)); T+=sum(b for _,b in ns)
        T=np.ceil(T/3-1e-6)*3 if 0 else T
    N=int((T*BEAT+2)*200); Fq=np.zeros(N); SP=None
    for t0,w,ns in ev:
        F,vv,S,A,lead=stretch(w,ns,shift); s=int(t0*BEAT*200)-lead
        if SP is None: SP=np.full((N,S.shape[1]),1e-12); AP=np.ones((N,S.shape[1]))
        for j in range(len(F)):
            k=s+j
            if 0<=k<N: 
                if j<4 and SP[k].sum()>1e-6: SP[k]=SP[k]*(1-j/4)+S[j]*j/4
                else: SP[k]=S[j]
                AP[k]=A[j]; Fq[k]=F[j] if vv[j] else 0
    # slide between notes, like a man not a machine
    v=Fq>0; lg=np.where(v,np.log(np.maximum(Fq,1)),0); x=np.arange(N); lg=np.interp(x,x[v],lg[v]); lg=ss.filtfilt(*ss.butter(2,.075),lg); r=np.random.default_rng(3); dr=ss.filtfilt(*ss.butter(2,.02),r.normal(0,1,N)); lg+=dr/dr.std()*.0055; F=np.where(v,np.exp(lg),0)
    y=pw.synthesize(F,np.ascontiguousarray(SP),np.ascontiguousarray(np.clip(AP,1e-4,1)),SR,5); return y,T
def pluck(m,d,v,br=.5):
    f=hz(m); n=int(SR*d); P=int(SR/f); r=np.random.default_rng(int(m*7+v*100)); b=r.uniform(-1,1,P); b=ss.lfilter([1-br],[1,-br],b); o=np.zeros(n); o[:P]=b; fr=SR/f-P
    buf=b.copy(); 
    for i in range(P,n): o[i]=.9965*(.5*o[i-P]+.5*o[i-P-1 if i>P else 0])
    body=ss.lfilter(*ss.butter(2,[90/(SR/2),3800/(SR/2)],'band'),o); return v*body*np.exp(-np.arange(n)/SR*.9)
CHD=dict(G=[43,50,55,59,62],D=[50,57,62,66,57],C=[48,52,55,60,64],E=[40,52,55,59,64],A=[45,52,57,60,64])
def guitar(ch,out,t0,v=.5):
    pc={}
    for i,c in enumerate(ch):
        for k,(s,b) in enumerate(((0,0),(2,.5),(3,1),(4,1.5),(3,2),(2,2.5))):
            t=int((t0+(i*3+b)*BEAT)*SR)+np.random.default_rng(i*9+k).integers(-150,150); key=(c,s); 
            if key not in pc: pc[key]=pluck(CHD[c][s],3.0,1)
            a=pc[key]*v*(1.25 if k==0 else .62+.12*((i+k)%3)); out[t:t+len(a)]+=a[:max(0,len(out)-t)]
def fiddle(ns,out,t0,v):
    t=t0
    for m,b in ns:
        n=int(b*BEAT*SR)
        if m:
            x=np.arange(n+2400)/SR; f=hz(m)*(1+.0045*np.sin(2*np.pi*5.4*x)*np.clip(x/.5,0,1)); ph=2*np.pi*np.cumsum(f)/SR; w=sum(np.sin(ph*k)/k**1.15 for k in range(1,14)); w=ss.lfilter(*ss.butter(2,[260/(SR/2),3200/(SR/2)],'band'),w); e=np.clip(x/.22,0,1)*np.clip((x[-1]-x)/.2,0,1); i=int(t*SR); a=w*e*v; out[i:i+len(a)]+=a[:max(0,len(out)-i)]
        t+=b*BEAT
parts=[('i',4),('v',V1),('c',CH),('i',2),('v',V2),('c',CH),('o',6)]
PC={'v':['G','G','C','G','E','C','G','D','G','G','C','G'],'c':['G','D','C','G','E','C','G','G','D','G','G','G']}
tot=sum((p[1]*3 if p[0] in 'io' else sum(sum(b for _,b in ns) for ln in p[1] for _,ns in ln))for p in parts)*BEAT+8; out=np.zeros(int(tot*SR)); vo=np.zeros_like(out); t=.4
for kind,x in parts:
    if kind in 'io':
        guitar((['G','C','G','D'] if x==4 else ['G','D'] if x==2 else ['G','C','G','E','C','G']),out,t); 
        if kind=='o': fiddle([(62,3),(64,3),(62,2),(59,1),(57,3),(55,6)],out,t,.028)
        elif x==4: fiddle([(0,6),(59,2),(57,1),(55,3)],out,t,.022)
        t+=x*3*BEAT; continue
    y,T=sing(x); i=int(t*SR); vo[i:i+len(y)]+=y; bars=int(np.ceil(T/3)); guitar((PC[kind]*3)[:bars],out,t,.5)
    if kind=='c':
        y2,_=sing(x,-5); vo[i:i+len(y2)]+=y2*.34; fiddle([(62,6),(59,6),(60,6),(59,6),(55,6),(57,6)][:max(1,bars//2)],out,t,.018)
    t+=bars*3*BEAT; print(kind,T,bars,flush=True)
vo=ss.lfilter(*ss.butter(2,95/(SR/2),'high'),vo); vo/=np.percentile(abs(vo),99.7); out/=np.percentile(abs(out),99.7); mix=vo*.52+out*.40
r=np.random.default_rng(1); n=int(SR*2.6); ir=r.normal(0,1,n)*np.exp(-np.arange(n)/SR*2.7); ir=ss.lfilter(*ss.butter(2,[200/(SR/2),3600/(SR/2)],'band'),ir); ir/=np.sqrt((ir**2).sum()); wet=ss.fftconvolve(vo*.42+out*.22,ir)[:len(mix)]; m=mix+wet*.30; m=np.tanh(m*1.05)*.86; e=int(3.5*SR); m[-e:]*=np.linspace(1,0,e); sf.write('song/song.wav',m,SR); sf.write('song/vocal.wav',vo*.5,SR); print('len',len(m)/SR)

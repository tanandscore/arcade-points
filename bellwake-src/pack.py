# joins all voice lines into one file. The mouth follows the real sounds: every line is split into its spoken sounds and each is found in the recording
import json,hashlib,subprocess,numpy as np,soundfile as sf,os,pickle
from kokoro_onnx.tokenizer import Tokenizer
from scipy.ndimage import gaussian_filter1d
os.chdir('/home/claude/bell/vo'); L=json.load(open('lines.json')); TK=Tokenizer(); CF='mouth.pkl'; MC=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
#      kind, frames of 10 ms, jaw, wide, round, press, dental
V=lambda j,w,r,d=9:('v',d,j,w,r,0,0)
PH={'a':V(.95,.2,0),'ɑ':V(1,.0,.0),'æ':V(.85,.45,0),'ʌ':V(.7,.1,0),'ɐ':V(.6,.1,0,6),'ɒ':V(.8,0,.45),'ɔ':V(.62,0,.75),'o':V(.55,0,.8),'O':V(.5,0,.85,12),'Q':V(.5,0,.85,12),'ə':V(.35,.1,.0,5),'ɚ':V(.35,0,.3,7),'ɜ':V(.42,0,.3),'e':V(.5,.55,0),'ɛ':V(.58,.45,0),'A':V(.55,.6,0,12),'I':V(.85,.45,0,13),'W':V(.85,0,.5,13),'Y':V(.6,.2,.5,13),'i':V(.25,.9,0),'ɪ':V(.32,.6,0,6),'u':V(.22,0,1),'ʊ':V(.3,0,.8,6),'ᵻ':V(.3,.5,0,5),
 'p':('s',7,.02,0,0,1,0),'b':('s',6,.02,0,0,1,0),'m':('n',7,.02,0,0,1,0),'f':('f',8,.12,.1,0,0,1),'v':('w',6,.12,.1,0,0,1),'θ':('f',7,.2,.2,0,0,.25),'ð':('w',5,.22,.2,0,0,.2),'s':('f',8,.12,.55,0,0,0),'z':('f',7,.12,.55,0,0,0),'ʃ':('f',9,.18,0,.65,0,0),'ʒ':('f',8,.18,0,.65,0,0),'ʧ':('f',8,.18,0,.6,0,0),'ʤ':('f',7,.18,0,.6,0,0),'t':('s',6,.16,.35,0,0,0),'d':('s',5,.18,.3,0,0,0),'n':('n',6,.16,.3,0,0,0),'l':('w',6,.3,.25,0,0,0),'ɹ':('w',6,.24,0,.55,0,0),'r':('w',6,.24,0,.55,0,0),'w':('w',6,.12,0,1,0,0),'j':('w',5,.2,.7,0,0,0),'k':('s',6,.28,.2,0,0,0),'ɡ':('s',6,.28,.2,0,0,0),'g':('s',6,.28,.2,0,0,0),'ŋ':('n',7,.25,.2,0,0,0),'h':('f',5,.4,.1,0,0,0),'ʔ':('s',4,.2,.1,0,0,0)}
def mouth(a,sr,text):
    ps=TK.phonemize(text,'en-gb'); S=[('q',4,0,0,0,0,0)]
    for c in ps:
        if c in PH: S.append(PH[c])
        elif c=='ː' and S[-1][0]=='v': S[-1]=(S[-1][0],S[-1][1]+5,*S[-1][2:])
        elif c in '.,;:!?—…': S.append(('q',22 if c in '.!?' else 14,0,0,0,0,0))
    S.append(('q',6,0,0,0,0,0))
    n=sr//100; k=len(a)//n; w=n*3; pad=np.pad(a,(n,w)); F=np.stack([pad[i*n:i*n+w] for i in range(k)]); P=np.abs(np.fft.rfft(F*np.hanning(w),axis=1))**2; f=np.fft.rfftfreq(w,1/sr); lo=P[:,(f>90)&(f<700)].sum(1); md=P[:,(f>=700)&(f<2800)].sum(1); hi=P[:,f>3600].sum(1); tot=lo+md+hi+1e-9
    E=np.log10(tot); E=np.clip((E-np.percentile(E,5))/(np.percentile(E,93)-np.percentile(E,5)+1e-6),0,1.1); h=hi/tot; m=md/tot; q=E<.18
    sc=dict(v=(1-E)*1.6+h*3-m*.6,w=abs(E-.75)*1.2+h*2.5,n=abs(E-.6)*1.2+h*3+m*.8,f=(1-np.clip(h*2.2,0,1))*1.5+abs(E-.5)*.6,s=E*1.3-h*.3,q=np.where(q,-.2,1.2+E*2)); C={x:np.r_[0,np.cumsum(y)] for x,y in sc.items()}
    tm=sum(s[1] for s in S if s[0]!='q'); act=(~q).sum(); r=np.clip(act/max(tm,1),.5,2.); B=np.full(k+1,1e9); B[0]=0; bk=[]
    for s in S:
        mu=s[1]*(r if s[0]!='q' else 1); N=np.full(k+1,1e9); K=np.zeros(k+1,int); c=C[s[0]]
        for d in range(0 if s[0]=='q' else 2,int(80 if s[0]=='q' else max(8,mu*3))):
            if d>k: break
            pen=(.02*abs(d-mu) if s[0]=='q' else .9*(np.log((d+.5)/mu))**2*2.2); x=B[:k+1-d]+c[d:]-c[:k+1-d]+pen; z=x<N[d:]; N[d:][z]=x[z]; K[d:][z]=d
        bk.append(K); B=N
    t=k; seg=[]
    for s,K in zip(S[::-1],bk[::-1]): d=K[t]; seg.append((t-d,t,s)); t-=d
    Y=np.zeros((k,5))
    for a0,b0,s in seg: Y[a0:b0]=s[2:]
    en=np.clip(gaussian_filter1d(E,3)*1.15,0,1); Z=np.stack([gaussian_filter1d(Y[:,i],[3.2,4.2,4.5,1.6,2.][i]) for i in range(5)],1); Z[:,0]*=.55+.55*en; Z[:,0]*=1-np.clip(Z[:,3]*1.15,0,1); Z[:,0]=np.where(gaussian_filter1d(q.astype(float),3)>.8,Z[:,0]*.2,Z[:,0]); Z[:,4]*=1-Z[:,3]
    ix=np.minimum((np.arange(0,k*30//100)*100/30).astype(int),k-1); return ''.join(chr(48+int(np.clip(x,0,1)*9.99)) for x in Z[ix].ravel())
if __name__=='__main__':
    ix={}; out=bytearray()
    for w,t in L:
        h=hashlib.md5((w+'|'+t).encode()).hexdigest()[:10]; a,sr=sf.read(f'w/{h}.wav')
        if h not in MC: MC[h]=mouth(a,sr,t)
        if not os.path.exists(f'w/{h}.mp3'): subprocess.run(['ffmpeg','-loglevel','error','-i',f'w/{h}.wav','-c:a','libmp3lame','-b:a','56k','-ac','1','-ar','24000',f'w/{h}.mp3'])
        m=open(f'w/{h}.mp3','rb').read(); ix[w+'|'+t]=[len(out),len(m),round(len(a)/sr,2),MC[h]]; out+=m
    pickle.dump(MC,open(CF,'wb')); open('/home/claude/bell/web/public/vo.bin','wb').write(out); json.dump(ix,open('/home/claude/bell/web/public/vo.json','w'),ensure_ascii=False,separators=(',',':')); print(len(ix),len(out)/1e6,os.path.getsize('/home/claude/bell/web/public/vo.json'))

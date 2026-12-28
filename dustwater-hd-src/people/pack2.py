# voices for the new books, in five parts that are fetched when their part of the story comes near
import json,hashlib,subprocess,numpy as np,soundfile as sf,os,re
os.chdir('/home/claude/tts'); L=json.load(open('lines2.json')); old=json.load(open('/home/claude/dwtown/web/public/vo.json')); W='/home/claude/dwtown/web/'
src=[open(W+f).read() for f in('p_book3.js','p_book4.js','p_book5.js')]; side=open(W+'p_side.js').read(); cut=side.index('function strangers()'); src+= [side[:cut],side[cut:]]
P=[({},bytearray()) for _ in src]; miss=0
for w,t in L:
    k=w+'|'+t; h=hashlib.md5(k.encode()).hexdigest()[:10]
    if k in old or not os.path.exists(f'w/{h}.wav'): miss+=k not in old; continue
    e=t.replace("'","\\'"); pi=next((i for i,s in enumerate(src) if t in s or e in s),4)
    a,sr=sf.read(f'w/{h}.wav'); m=subprocess.run(['ffmpeg','-loglevel','error','-i',f'w/{h}.wav','-c:a','libmp3lame','-b:a','48k','-ac','1','-ar','24000','-f','mp3','-'],capture_output=True).stdout
    n=sr//25; K=len(a)//n; F=a[:K*n].reshape(K,n); r=np.sqrt((F**2).mean(1)); S=np.abs(np.fft.rfft(F*np.hanning(n),axis=1)); f=np.fft.rfftfreq(n,1/sr)
    lo=S[:,(f>150)&(f<900)].sum(1); mid=S[:,(f>900)&(f<2600)].sum(1); hi=S[:,(f>3500)].sum(1); tot=lo+mid+hi+1e-6
    op=np.clip(r/np.percentile(r,92),0,1)**.75*np.clip(1.25-1.4*hi/tot,.15,1); wd=np.clip((mid/(lo+mid+1e-6)-.18)/.45,0,1); op[r<.012]=0
    ix,o=P[pi]; ix[k]=[len(o),len(m),round(len(a)/sr,2),''.join(chr(48+int(x*9))+chr(48+int(q*9)) for x,q in zip(op,wd))]; o+=m
for i,(ix,o) in enumerate(P):
    j=json.dumps(ix,ensure_ascii=False,separators=(',',':')).encode(); open(W+f'public/vo{i+1}.bin','wb').write(len(j).to_bytes(4,'little')+j+o); print(i+1,len(ix),round(len(o)/1e6,2),'MB')
print('missing',miss)

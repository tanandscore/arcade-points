# reads every voice line back with speech recognition and compares it with the script
import json,re,subprocess,sys,numpy as np,sherpa_onnx,difflib,glob,time
D='/tmp/asr/sherpa-onnx-whisper-base.en/'; R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'base.en-encoder.int8.onnx',decoder=D+'base.en-decoder.int8.onnx',tokens=D+'base.en-tokens.txt',num_threads=1,language='en')
P='/home/claude/dwtown/web/public/'; J=json.load(open(P+'vo.json')); print(len(J)); k0=list(J)[0]; print({len(v) for v in J.values()}, [v for v in J.values()][-1][:3])
import struct,io,wave
L=[]; vb=open(P+'vo.bin','rb').read()
for k,v in J.items(): L.append((k,vb[v[0]:v[0]+v[1]],v[2]))
for i in range(1,6):
    b=open(P+f'vo{i}.bin','rb').read(); n=struct.unpack('<I',b[:4])[0]; q=json.loads(b[4:4+n]); B=b[4+n:]
    for k,v in q.items(): L.append((k,B[v[0]:v[0]+v[1]],v[2]))
tot=sum(x[2] for x in L); print('lines',len(L),'minutes',tot/60,flush=True)
W={'you’re':'you are'}; nrm=lambda s:re.sub(r"[^a-z0-9 ]","",s.lower().replace('’',"'").replace('-',' ').replace('—',' ').replace("'","")).split()
out=[]
for n,(k,by,d) in enumerate(L):
    who,tx=k.split('|',1); r=subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-ar','16000','-ac','1','-f','f32le','pipe:1'],input=by,capture_output=True).stdout; a=np.frombuffer(r,np.float32); s=R.create_stream(); s.accept_waveform(16000,a); R.decode_stream(s); g=nrm(s.result.text); t=nrm(tx); sc=difflib.SequenceMatcher(None,' '.join(g),' '.join(t)).ratio() if t else 1
    rms=float(np.sqrt((a*a).mean())) if len(a) else 0; out.append(dict(who=who,text=tx,heard=s.result.text,score=round(sc,2),dur=d,real=round(len(a)/16000,2),peak=float(np.abs(a).max()) if len(a) else 0,rms=rms,tail=float(np.abs(a[-400:]).max()) if len(a)>400 else 0))
    if n%100==0: print(n,flush=True)
json.dump(out,open('/tmp/lsn.json','w'),ensure_ascii=False); print('done')

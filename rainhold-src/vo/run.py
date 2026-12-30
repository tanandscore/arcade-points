import json,hashlib,os,numpy as np,soundfile as sf,subprocess,sys
from kokoro_onnx import Kokoro
os.chdir('/home/claude/rain/vo'); os.makedirs('w',exist_ok=True); K=Kokoro('/home/claude/tts/k.onnx','/home/claude/tts/v.bin'); st=lambda n:K.get_voice_style(n)
mix=lambda *a:sum(st(n)*w for n,w in a)
X={'Crane':'highpass=f=380,lowpass=f=3200,acrusher=bits=9:mix=0.25,aecho=0.8:0.6:140|260:0.35|0.2,','Warden':'highpass=f=300,lowpass=f=3400,acrusher=bits=10:mix=0.2,'}
V={'Tam':(mix(('bf_emma',.55),('af_kore',.45)),1.02,.97),'Bram':(mix(('bm_george',.4),('am_onyx',.6)),.90,.88),'Ilse':(mix(('bf_isabella',.6),('af_nicole',.4)),.94,.96),'Crane':(mix(('bm_fable',.7),('bm_lewis',.3)),.92,.97),'Warden':(st('am_echo'),1.08,.92),
'Osk':(mix(('bm_daniel',.6),('bm_lewis',.4)),.90,.95),'Nell':(mix(('bf_alice',.5),('bf_lily',.5)),1.06,1.03),'CraneP':(mix(('bm_fable',.7),('bm_lewis',.3)),.92,.97),'Bailiff':(st('am_onyx'),.80,.74),'Woman':(st('bf_emma'),.9,1.0),'Woman2':(st('bf_lily'),1.05,.95),'OldMan':(st('bm_george'),.84,.88)}
V.update({'EchoW':(st('bf_lily'),1.0,1.0),'EchoW2':(st('bf_emma'),.86,.94),'EchoO':V['Osk'],'EchoO2':(st('bm_george'),.84,.90),'EchoB':V['Bram'],'EchoC':V['CraneP'],'EchoT':(V['Tam'][0],.92,.93),'EchoG':(st('bf_lily'),.94,1.18)})
V['TamB']=(V['Tam'][0],1.0,1.0); V['OskB']=V['Osk']; V['Marta']=(mix(('bf_isabella',.35),('bf_emma',.35),('af_sarah',.3)),.93,.93); V['EchoM']=V['Marta']; V['Tam9']=(V['Tam'][0],.86,.86)
X['Tam9']='highpass=f=140,aecho=0.8:0.8:17|34:0.5|0.35,aecho=0.8:0.7:160|330:0.25|0.15,'
V['Cael']=(mix(('bm_lewis',.6),('bm_george',.4)),.86,.90); V['Precentor']=(mix(('am_onyx',.6),('bm_lewis',.4)),.66,.62)
X['Precentor']='aecho=0.8:0.85:60|140|320:0.5|0.4|0.3,aecho=0.8:0.8:520|900:0.3|0.2,bass=g=6,'
E_='highpass=f=240,lowpass=f=4200,aecho=0.8:0.75:90|210|430:0.42|0.30|0.18,'
for k in V:
    if k.startswith('Echo'): X[k]=E_
V['Auditor']=(st('am_onyx'),.88,.86); X['Auditor']='highpass=f=180,lowpass=f=3000,acrusher=bits=7:mix=0.35,aecho=0.8:0.7:23|47:0.5|0.35,'
X['Bailiff']='acrusher=bits=8:mix=0.3,lowpass=f=2800,aecho=0.8:0.7:31|62:0.5|0.3,'
for w,t in json.load(open('lines.json')):
    h=hashlib.md5((w+'|'+t).encode()).hexdigest()[:10]; f=f'w/{h}.wav'
    if os.path.exists(f): continue
    if w not in V: print('no voice',w,t); continue
    s,sp,pi=V[w]; tx=t.replace('’',"'").replace('“','"').replace('”','"').replace('...',', ')
    a,sr=K.create(tx,voice=s,speed=sp/pi if pi!=1 else sp,lang='en-gb')
    i=np.where(abs(a)>.012)[0]; a=a[max(0,i[0]-700):i[-1]+2600] if len(i) else a
    sf.write('/tmp/rv.wav',a,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/rv.wav','-af',f'asetrate={int(sr*pi)},aresample=24000,highpass=f=70,equalizer=f=220:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=4,{X[w] if w in X else ''}aecho=0.9:0.35:23|41:0.10|0.06,loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1',f]); print(h,w,round(len(a)/sr,1),t[:50],flush=True)
print('DONE')

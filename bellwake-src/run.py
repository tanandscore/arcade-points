import json,hashlib,os,numpy as np,soundfile as sf,subprocess,sys
from kokoro_onnx import Kokoro
os.chdir('/home/claude/bell/vo'); os.makedirs('w',exist_ok=True); K=Kokoro('/home/claude/tts/k.onnx','/home/claude/tts/v.bin'); st=lambda n:K.get_voice_style(n)
mix=lambda *a:sum(st(n)*w for n,w in a)
CAVE='aecho=0.8:0.8:37|71|143:0.45|0.35|0.2,'; HALL='aecho=0.85:0.7:29|61|97:0.25|0.18|0.12,'
X={'Captain Marrable':'lowpass=f=3800,aecho=0.8:0.6:9|16:0.3|0.18,','Warden':CAVE+'lowpass=f=3600,bass=g=5,','Old Hob':'bass=g=9,lowpass=f=2200,aecho=0.8:0.85:41|83|167:0.6|0.45|0.3,','The Mill Hag':'bass=g=4,vibrato=f=5:d=0.25,aecho=0.8:0.8:50|110:0.5|0.3,','The First Bell':'bass=g=7,aecho=0.8:0.9:60|130|260|390:0.7|0.6|0.45|0.3,lowpass=f=3000,','The Champion':'lowpass=f=2600,bass=g=5,'+HALL,'Overseer Grell':'lowpass=f=3200,bass=g=4,aecho=0.8:0.6:9|17:0.35|0.2,','Inquisitor Hale':'highpass=f=260,lowpass=f=3000,aecho=0.8:0.6:7|13:0.35|0.2,','Lord Corvane':HALL+'bass=g=3,','Captain Ires':'lowpass=f=3000,aecho=0.8:0.6:8|15:0.35|0.2,','Judge Pell':HALL+'bass=g=4,','Brother Quill':CAVE,'The Threefold':'vibrato=f=6:d=0.4,aecho=0.8:0.8:60|120:0.5|0.4,','The Patient':'vibrato=f=6:d=0.4,aecho=0.8:0.8:60|120:0.5|0.4,','Wren':'lowpass=f=6200,'}
V={'Nettle':(mix(('bf_isabella',.55),('af_nicole',.45)),.92,.94),'Isolde':(mix(('bf_emma',.7),('bf_alice',.3)),.98,.90),'Sorrel':(mix(('bf_alice',.55),('af_kore',.45)),1.04,1.02),'Brannoc':(mix(('bm_george',.5),('bm_daniel',.5)),.94,.86),'Hanna':(mix(('bf_lily',.75),('bf_isabella',.25)),.94,1.04),'Warden':(mix(('bm_lewis',.65),('bm_george',.35)),.80,.76),
'Wren':(mix(('bf_lily',.5),('af_sky',.3),('bf_emma',.2)),1.10,1.05),'Judge Pell':(mix(('bm_george',.7),('bm_lewis',.3)),.88,.80),'Dangling Man':(mix(('bm_fable',.8),('bm_daniel',.2)),1.02,1.06),'Rook':(mix(('bm_daniel',.6),('am_fenrir',.4)),1.02,.88),'Old Hob':(mix(('bm_lewis',1),),.62,.55),
'Reeve Osric':(mix(('bm_fable',.6),('bm_george',.4)),.98,.95),'Widow Ada':(mix(('bf_emma',.6),('bf_lily',.4)),.90,.93),'Tam':(mix(('bm_daniel',.7),('bm_fable',.3)),.92,1.0),'Gorse the Miller':(mix(('bm_lewis',.6),('am_onyx',.4)),1.04,.90),'Pip':(mix(('bf_lily',.7),('af_sky',.3)),1.06,1.30),
'Brother Quill':(mix(('bm_fable',.7),('am_echo',.3)),.84,.98),'Father Leam':(mix(('bm_george',.4),('bm_fable',.6)),.88,.92),'Steward Finch':(mix(('bm_daniel',1),),.93,1.0),'Cook Marrow':(mix(('bf_alice',.7),('af_alloy',.3)),1.08,.84),'Lord Corvane':(mix(('bm_lewis',.5),('bm_fable',.5)),.88,.84),
'Overseer Grell':(mix(('bm_lewis',.5),('am_fenrir',.5)),1.0,.74),'Marl':(mix(('bm_daniel',.4),('bm_lewis',.6)),.90,.92),'Joss':(mix(('af_kore',.4),('bf_alice',.6)),1.0,.98),'Moss':(mix(('bf_lily',.6),('af_nicole',.4)),.92,1.06),'Briar':(mix(('bf_emma',.8),('bf_isabella',.2)),.92,.86),'Fern':(mix(('bf_isabella',.8),('bf_emma',.2)),.96,1.0),'Old Cobb':(mix(('bm_george',.6),('bm_fable',.4)),.90,.84),
'Sister Agate':(mix(('bf_isabella',.5),('bf_alice',.5)),1.0,.96),'Inquisitor Hale':(mix(('bm_fable',.5),('bm_daniel',.5)),.92,.93),'Chamberlain Voss':(mix(('bm_fable',1),),.96,1.04),'Queen Maren':(mix(('bf_emma',.9),('bf_alice',.1)),.84,.82),'Prince Emmer':(mix(('bm_daniel',.6),('am_echo',.4)),.86,1.06),'Captain Ires':(mix(('bf_alice',.6),('bf_emma',.4)),1.0,.92),'Maud Sellick':(mix(('bf_lily',.5),('bf_emma',.5)),.92,.88),
'Tobias Wick':(mix(('bm_fable',.45),('bm_george',.55)),.90,.90),'Captain Marrable':(mix(('bm_daniel',.55),('bm_george',.45)),.94,.94),
'The Mill Hag':(mix(('bf_isabella',1),),.78,.72),'The Champion':(mix(('bm_lewis',1),),.80,.70),'The First Bell':(mix(('bf_isabella',.5),('bm_lewis',.5)),.66,.62),'The Threefold':(mix(('bf_lily',1),),.9,1.35),'The Patient':(mix(('af_nicole',1),),.8,.8)}
for w,t in json.load(open('lines.json')):
    h=hashlib.md5((w+'|'+t).encode()).hexdigest()[:10]; f=f'w/{h}.wav'
    if os.path.exists(f): continue
    if w not in V: print('no voice',w,t); continue
    s,sp,pi=V[w]; tx=t.replace('’',"'").replace('“','"').replace('”','"').replace('...',', ')
    a,sr=K.create(tx,voice=s,speed=sp/pi if pi!=1 else sp,lang='en-gb')
    i=np.where(abs(a)>.012)[0]; a=a[max(0,i[0]-700):i[-1]+2600] if len(i) else a
    sf.write('/tmp/bv.wav',a,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/bv.wav','-af',f'asetrate={int(sr*pi)},aresample=24000,highpass=f=70,equalizer=f=220:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=4,{X[w] if w in X else ''}aecho=0.9:0.35:23|41:0.10|0.06,loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1',f]); print(h,w,round(len(a)/sr,1),t[:50],flush=True)
print('DONE')

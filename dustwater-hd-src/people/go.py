import numpy as np,gzip,json,subprocess
from scipy import ndimage as nd
N=1024;N2=N*N;SP=3400;C=SP/N
raw=np.frombuffer(gzip.decompress(open('terr0.bin','rb').read()),np.uint8).copy(); J=json.load(open('terr0.json')); d=(raw[:N2].astype(np.uint32)<<8)|raw[N2:2*N2]; q=np.cumsum(d.reshape(N,N).astype(np.uint64),1)&65535; H0=(J['lo']+q*(J['hi']-J['lo'])/65535).astype(np.float32)
o=2*N2; L={}
for k in('TG','TP','TAO','TV','X','TW'): L[k]=(o,raw[o:o+N2].reshape(N,N).copy()); o+=N2
M2=2048*2048; D=raw[o:o+M2].reshape(2048,2048).astype(float)/255*8; Dn=nd.minimum_filter(D,2)[::2,::2]
gy,gx=np.gradient(H0,C); sl=np.hypot(gx,gy); S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
road=nd.distance_transform_edt(Dn>3.4)*C; keep=np.ones((N,N),bool); w=open('/home/claude/dwtown/web/p_world.js').read(); T=json.loads(w[w.index('TFLAT=')+6:].split(']]')[0]+']]'); rl=json.loads(w[w.index('RAILP=')+6:].split(']]')[0]+']]')
p=[(b[1],b[3],16) for b in json.load(open('/home/claude/dwtown/web/public/protos.json'))['b']]+[(a,b,c*1.0+4) for a,b,c in T]+[(0,-30,75)]
for i in range(len(rl)):
    a,b=np.array(rl[i]),np.array(rl[(i+1)%len(rl)])
    for t in np.linspace(0,1,40): p.append((*(a+(b-a)*t),12))
import re
src=''.join(open(f'/home/claude/dwtown/web/{f}').read() for f in('p_kinds.js','p_book3.js','p_book4.js','p_book5.js','p_side.js','p_story.js','p_story2.js','p_wild.js'))
for m in re.finditer(r'\[(-?\d{2,4}(?:\.\d+)?),(-?\d{2,4}(?:\.\d+)?)(?:,-?[\d.]+)?\]',src): p.append((float(m[1]),float(m[2]),9))
yy,xx=np.mgrid[:N,:N]; X=((xx+.5)/N-.5)*SP; Z=-((yy+.5)/N-.5)*SP; far=np.full((N,N),1e9,np.float32)
for x,z,r in p:
    i=(x/SP+.5)*N;j=(-z/SP+.5)*N; k=int((r+40)/C)+2; a,b,c,e=[int(np.clip(v,0,N)) for v in(j-k,j+k,i-k,i+k)]
    if b>a and e>c: far[a:b,c:e]=np.minimum(far[a:b,c:e],np.hypot(X[a:b,c:e]-x,Z[a:b,c:e]-z)-r)
M=S(.50,.95,nd.gaussian_filter(sl,1.0))*S(6,26,road)*S(0,22,far)*S(-.5,2,H0); M=np.minimum(M,nd.uniform_filter(M,3)*1.15); print('changed share',(M>.05).mean(),'steep share',(sl>.6).mean())
sun=json.load(gzip.open('/home/claude/dwtown/web/public/town.json') if open('/home/claude/dwtown/web/public/town.json','rb').read(2)==b'\x1f\x8b' else open('/home/claude/dwtown/web/public/town.json'))['sun']; s=[sun[0],sun[2],-sun[1]]
def run(M_,n):
    with open('in.bin','wb') as f: f.write(H0.tobytes()); f.write(M_.astype(np.float32).tobytes())
    subprocess.run(['./er','in.bin',n,*map(str,s)],check=True); a=np.fromfile(n,np.float32).reshape(3,N,N); return a
b=run(M,'a.bin'); a=run(M*0,'b.bin'); H=b[0]; print('sun',s,'height change',np.abs(H-H0)[M>.3].mean(),np.abs(H-H0).max(),'flat change',np.abs(H-H0)[M<=0].max(),'TV corr',np.corrcoef(a[1].ravel(),L['TV'][1].ravel())[0,1],'AO corr',np.corrcoef(a[2].ravel(),L['TAO'][1].ravel())[0,1],L['TAO'][1].mean()/255,a[2].mean())
TV=np.clip(L['TV'][1]/255+(b[1]-a[1]),0,1); AO=np.clip(L['TAO'][1]/255*np.clip(b[2]/np.maximum(a[2],.05),.35,1.6),0,1)
# creases darken, edges lighten
cv=nd.gaussian_filter(H,2.2)-H; AO=np.clip(AO*(1-np.clip(cv*.10,-.18,.38)*np.clip(M*2,0,1)),0,1)
lo,hi=float(H.min()),float(H.max()); Q=np.round((H-lo)/(hi-lo)*65535).astype(np.int64); dd=np.diff(np.c_[np.zeros(N,np.int64),Q],axis=1)&65535
out=raw.copy(); out[:N2]=(dd>>8).ravel(); out[N2:2*N2]=(dd&255).ravel(); out[L['TV'][0]:L['TV'][0]+N2]=np.round(TV*255).ravel(); out[L['TAO'][0]:L['TAO'][0]+N2]=np.round(AO*255).ravel(); J.update(lo=lo,hi=hi)
open('/home/claude/dwtown/web/public/terr.bin','wb').write(gzip.compress(out.tobytes(),9)); json.dump(J,open('/home/claude/dwtown/web/public/terr.json','w'))
from PIL import Image
def hill(H): g,h=np.gradient(H,C); n=np.stack([-h,-g,np.ones_like(H)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); return (np.clip(n@np.array([-.6,.5,.62]),0,1)*255).astype(np.uint8)
Image.fromarray(np.c_[hill(H0)[250:750,300:800],hill(H)[250:750,300:800]]).resize((1600,800)).save('/tmp/hill.jpg')

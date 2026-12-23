import gzip,json,numpy as np
from scipy.spatial import cKDTree
G='/home/claude/dwtown/gl/'
import os,shutil
if not os.path.exists(G+'raw.bin.gz') or os.path.getmtime(G+'town.bin.gz')>os.path.getmtime(G+'raw.bin.gz')+1 and not os.path.exists(G+'.posted'): shutil.copy2(G+'town.bin.gz',G+'raw.bin.gz')
b=bytearray(gzip.open(G+'raw.bin.gz').read()); m=json.load(open(G+'town.json')); P={e['name']:e for e in m['parts']}; s,f=P['gstreet'],P['gfar']
v=lambda e,k,t,c:np.frombuffer(b,t,e[k][1],e[k][0]).reshape(-1,c)
sp=v(s,'p',np.uint16,4); lo,ex=np.array(s['lo']),np.array(s['ex']); S=sp[:,:3]/65535*ex+lo
F=v(f,'p',np.float32,3); print(F.shape,S.min(0),S.max(0))
x,y,z=F.T; ins=(abs(x)<7.4)&(-z>-14)&(-z<58); low=(abs(x)<6.7)&(-z>-13)&(-z<57); y[low]+=.45
ed=lambda x,z:np.minimum(7.4-abs(x),np.minimum(-z+14,58+z))
e=ed(x,z); deep=e>2.0
W=201;N=401; Y=y.reshape(N,W).copy(); i=(S[:,0]+30)/60*(W-1); j=(-S[:,2]+36)/132*(N-1); a=i.astype(int); c=j.astype(int); i=i-a; j=j-c
print('chk',np.abs(F.reshape(N,W,3)[c[0],a[0]]-S[0]))
h=(Y[c,a]*(1-i)+Y[c,a+1]*i)*(1-j)+(Y[c+1,a]*(1-i)+Y[c+1,a+1]*i)*j
es=ed(S[:,0],S[:,2]); t=np.clip(es/2.6,0,1); t=t*t*(3-2*t); ny=np.where(es<4,np.maximum(h+.012,0)*(1-t)+np.maximum(S[:,1],h+.012)*t,S[:,1]); ny=np.where(es<.12,h-.03,ny)
print('edge',np.abs(ny-S[:,1])[es<2.6].max(),h[es<2.6].min(),h[es<2.6].max())
nlo=min(lo[1],ny.min()); nex=max(ny.max()-nlo,1e-3); sp[:,1]=np.round((ny-nlo)/nex*65535); s['lo'][1]=float(nlo); s['ex'][1]=float(nex)
y[deep]-=.45
# light under and next to the join comes from the visible street surface
good=(es>.1)&(v(s,'i',np.uint8,4)[:,:3].astype(int).sum(1)>150); T=cKDTree(S[good][:,[0,2]]); ii=np.where(good)[0]; near=(ed(x,z)>-.05); q=T.query(F[near][:,[0,2]])[1]
for k in('i','c'): v(f,k,np.uint8,4)[near]=v(s,k,np.uint8,4)[ii[q]]
SI=v(s,'i',np.uint8,4)
es2=np.where((es<4)&~good)[0]; q=T.query(S[es2][:,[0,2]])[1]
for k in('i','c'): v(s,k,np.uint8,4)[es2]=v(s,k,np.uint8,4)[ii[q]]
C0=json.load(open(G+'raw.json'))['col']; m['col']=C0+json.load(open(G+'posts.json'))
open(G+'town.bin.gz','wb').write(gzip.compress(bytes(b),7)); json.dump(m,open(G+'town.json','w')); open(G+'.posted','w').write('1')

import sys; sys.path.insert(0,'/home/claude/bell/py'); sys.path.insert(0,'/home/claude/val/py'); from kit import *; import json
def sz(d,n=512):
    def f(o):
        for k,s in(('d',d),('n',n),('rm',n)):
            if o.get(k): o[k]=o[k].resize((s,s),3)
    return f
piece('torch','torch4',None,.40,0,1300,512,err=.05,fix=sz(512,512)); A=np.concatenate([m['V'] for m in I_['torch'][0]]); print('torch z extents by part',[(m['mat'],m['V'].min(0).round(2),m['V'].max(0).round(2)) for m in I_['torch'][0]])
# the flat iron plate is the back
q=np.histogram(A[:,2],40); lo=(A[:,2]<A[:,2].min()+.01).sum(); hi=(A[:,2]>A[:,2].max()-.01).sum(); print('back at','low' if lo>hi else 'high',lo,hi)
for m in I_['torch'][0]:
    if hi>lo: m['V'][:,[0,2]]*=-1; m['N'][:,[0,2]]*=-1
z0=min(m['V'][:,2].min() for m in I_['torch'][0])
for m in I_['torch'][0]: m['V'][:,2]-=z0
A=np.concatenate([m['V'] for m in I_['torch'][0]]); t=A[A[:,1]>A[:,1].max()-.06]; print('torch mouth',t.mean(0).round(3),'height',A[:,1].max().round(3))
piece('ilant','ilant',None,.42,0,1500,512,err=.06,fix=sz(512,256)); piece('chand','chand',None,.8,0,4200,1024,err=.06,fix=sz(768,512)); piece('firepit','firepit',None,.078,0,None,512,fix=sz(512,512))
V=np.concatenate([m['V'] for m in I_['chand'][0]]); r=np.hypot(V[:,0],V[:,2]); k=(r>.45)&(V[:,1]<.95); a=np.arctan2(V[k,2],V[k,0]); P=V[k]; top=[]; H=.1
for b in np.arange(-np.pi,np.pi,np.pi/36):
    s=P[(np.abs((a-b+np.pi)%(2*np.pi)-np.pi)<.10)]
    if len(s): j=s[:,1].argmax(); top.append(s[j])
top=np.array(top); C=[]
for p in top[np.argsort(-top[:,1])]:
    if all(np.hypot(*(p-c)[[0,2]])>.25 for c in C) and p[1]>np.median(top[:,1]): C.append(p)
print('candles',np.array(C).round(2).tolist(),'h',V[:,1].max().round(2))
save('web/public/k7.glb',['torch','ilant','chand','firepit'],80)
# a length of curtain wall, thirty metres high and as many long, with a walk, corbels and teeth on top. Real cut stone on it.
from PIL import Image as PI
def boxes(L,s):
    V=[];N=[];U=[];I=[]
    for x0,x1,y0,y1,z0,z1,bt in L:
        for ax,sg in((0,1),(0,-1),(1,1),(2,1),(2,-1),(1,-1)):
            lo=np.array([x0,y0,z0],float);hi=np.array([x1,y1,z1],float); n=np.zeros(3);n[ax]=sg; a,b=[(2,1),(0,2),(0,1)][ax]; q=[]
            for u,v in((0,0),(1,0),(1,1),(0,1)): p=lo.copy(); p[ax]=hi[ax] if sg>0 else lo[ax]; p[a]=[lo,hi][u][a]; p[b]=[lo,hi][v][b]; q.append(p)
            k=len(V); V+=q; N+=[n]*4; U+=[[p[a]/s,-p[b]/s] for p in q]; c=np.cross(q[1]-q[0],q[2]-q[0])@n; I+=[[k,k+1,k+2],[k,k+2,k+3]] if c>0 else [[k,k+2,k+1],[k,k+3,k+2]]
    return dict(V=np.array(V),N=np.array(N),uv=np.array(U),I=np.array(I))
B_=[(-16,16,0,30,-1.6,1.6,0),(-16,16,28.6,30.2,-2.5,2.5,0),(-16,16,9,9.7,-1.9,1.9,0)]
for i in range(16): x=-15+i*2; B_+=[(x-.35,x+.35,27.2,28.6,-2.45,2.45,0)]
for i in range(11): x=-15+i*3; B_+=[(x-.95,x+.95,30.2,32.4,1.7,2.5,0),(x-.95,x+.95,30.2,32.4,-2.5,-1.7,0)]
for x in(-10.5,0,10.5): B_+=[(x-1.3,x+1.3,0,26.5,-2.9,2.9,0)]
m=boxes(B_,5.2); m['mat']='curt'; T_='web/public/t/large_sandstone_blocks_01_'; op=lambda k,s:PI.open(T_+k+'.webp').convert('RGB').resize((s,s),3); print('curt',len(m['I']))
d=np.asarray(op('d',512)).astype(float); d=d*np.array([.80,.80,.84])
I_['curt']=([m],dict(curt=dict(d=PI.fromarray(d.clip(0,255).astype(np.uint8)),n=op('n',512),rm=None,f=[1,1,1,1],r=.9,m=0,ds=False)))
save('web/public/k7.glb',['torch','ilant','chand','firepit','curt'],78)
def cold(o):
    if o.get('d'): a=np.asarray(o['d'].convert('RGB')).astype(float); o['d']=PI.fromarray((a*[.92,.95,1.02]).clip(0,255).astype(np.uint8))
    o['m']=0
piece('twr','wtower',None,1.0,0,8000,1024,err=.02,fix=cold)
save('web/public/k7.glb',['torch','ilant','chand','firepit','curt','twr'],78)

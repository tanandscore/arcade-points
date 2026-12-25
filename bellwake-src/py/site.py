# a real scanned place becomes a level: lighter shapes, web pictures, and a map of where a person can stand
import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *
import time
src,name,tri=sys.argv[1],sys.argv[2],int(sys.argv[3]); size=int(sys.argv[4]) if len(sys.argv)>4 else 2048
t=time.time(); g=G(src); L=list(parts(g)); print('read',len(L),sum(len(m['I']) for m in L),round(time.time()-t,1))
by={}
for m in L: by.setdefault(m['mat'],[]).append(m)
al=np.concatenate([m['V'] for m in L]); lo,hi=al.min(0),al.max(0); c=np.array([(lo[0]+hi[0])/2,0,(lo[2]+hi[2])/2]); print('box',lo,hi)
names=list(by); Vs=[];Ns=[];Us=[];Is=[];off=0
for k,mt in enumerate(names):
    for m in by[mt]: Vs.append(m['V']-c);Ns.append(m['N']);Us.append(m['uv']+[8*k+4,0]);Is.append(m['I']+off);off+=len(m['V'])
V,N,U,I=map(np.concatenate,(Vs,Ns,Us,Is)); V=np.round(V*4000)/4000
key=np.c_[np.round(V*4000),np.round(U*16384)].astype(np.int64); _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); V,N,U,I=V[f],N[f],U[f],iv[I]; I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
# normals shared across the seams
_,pv=np.unique(np.round(V*4000).astype(np.int64),axis=0,return_inverse=True); pv=pv.ravel(); fa=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); q=np.zeros((pv.max()+1,3)); [np.add.at(q,pv[I[:,k]],fa) for k in range(3)]; N=q[pv]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
M=thin(dict(V=V,N=N*.5,uv=U*.5,I=I),tri,.01); print(len(I),'->',len(M['I']),round(time.time()-t,1)); M['uv']=M['uv']*2; M['N']=M['N']*2; TV=[(V,I)]; items=[]
mi=np.floor(M['uv'][M['I'][:,0],0]/8).astype(int)
for k,mt in enumerate(names):
    T=M['I'][mi==k]
    if not len(T): continue
    u,iv=np.unique(T,return_inverse=True); items.append((f'{name}{k}',[dict(V=M['V'][u],N=M['N'][u],uv=M['uv'][u]-[8*k+4,0],I=iv.reshape(-1,3),mat=mt)],None))
mm=mats_of(g,size); 
for o in mm.values(): o['r']=1.;o['m']=0;o['rm']=None;o['ds']=False;o['mask']=False
write(f'/home/claude/bell/web/public/w/{name}.glb',items,mm,q=80)
# a seamless copy just under the skin closes the pinholes and carries the shadows
import meshoptimizer as mo
_,f,pv=np.unique(np.round(V*4000).astype(np.int64),axis=0,return_index=True,return_inverse=True); pv=pv.ravel(); X=V[f]; col=np.zeros((len(f),3)); mk=np.floor(U[f][:,0]/8).astype(int)
for k,mt in enumerate(names):
    a=np.asarray(mm[mt]['d'].convert('RGB').resize((512,512),3)).astype(float)/255; q=mk==k; u=(U[f][q]-[8*k+4,0])%1; col[q]=a[np.minimum((u[:,1]*512).astype(int),511),np.minimum((u[:,0]*512).astype(int),511)]
J=pv[I]; J=J[(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2])]; d=np.zeros(J.size,np.uint32); e=np.zeros(1,np.float32); n=mo.simplify(d,J.astype(np.uint32).ravel().copy(),X.astype(np.float32),target_index_count=130000*3,target_error=.0025,result_error=e); T=d[:n].reshape(-1,3); u,iv=np.unique(T,return_inverse=True); X=X[u]; T=iv.reshape(-1,3); NN=normals(X,T); X=X-NN*.055
C=np.where(col[u]<=.04045,col[u]/12.92,((col[u]+.055)/1.055)**2.4); print('under',len(T)); write(f'/home/claude/bell/web/public/w/{name}_u.glb',[(name+'_u',[dict(V=X,N=NN,uv=np.zeros((len(X),2)),I=T,mat='under',C=C)],None)],{'under':dict(r=1,m=0,ds=True)})
np.savez(f'/home/claude/bell/src/{name}.npz',**{f'V{i}':v for i,(v,_) in enumerate(TV)},**{f'I{i}':q for i,(_,q) in enumerate(TV)})

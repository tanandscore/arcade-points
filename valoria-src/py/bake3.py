# light that has bounced: worked out once here, so the browser does not have to
import json,base64,numpy as np,time,gzip; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
import sys; ID=sys.argv[2] if len(sys.argv)>2 else ''; d=json.load(open('/tmp/dump%s.json'%ID)); B=lambda s,t:np.frombuffer(base64.b64decode(s),t); T=[];O=d['o']; t0=time.time(); rng=np.random.default_rng(3)
for o in O:
    o['P']=B(o['p'],np.float32).reshape(-1,3).astype(np.float64); o['N']=B(o['nn'],np.float32).reshape(-1,3).astype(np.float64); o['I']=B(o['ix'],np.uint32).reshape(-1,3); o['N']/=np.linalg.norm(o['N'],axis=1,keepdims=True)+1e-9
    if o['i']: o['M']=B(o['m'],np.float32).reshape(-1,4,4).transpose(0,2,1).astype(np.float64)[:o['i']]
    if o['far']: continue
    for M in(o['M'] if o['i'] else [np.eye(4)]): P=o['P']@M[:3,:3].T+M[:3,3]; T.append(P[o['I']])
T=np.concatenate(T).astype(np.float32); T=T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-7]; sc=rs.EmbreeScene(); TriangleMesh(sc,T); FN=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); FN/=np.linalg.norm(FN,axis=1,keepdims=True); print('tris',len(T),round(time.time()-t0,1))
sun=np.array(d['sun']); SE=np.array([.46,.62,1.])*.62; lamps=np.array([(list(l)+[0])[:5] for l in d['lamps']+d.get('win',[])],float)
def sky(D):
    y=D[:,1:2]; m=np.clip(D@sun,0,1)[:,None]; return np.where(y>0,np.array([.030,.042,.080])+m**4*np.array([.05,.075,.13]),np.array([.010,.014,.026]))
def hit(P,D,tm=200.):
    r=sc.run(P.astype(np.float32),D.astype(np.float32),query='INTERSECT',output=True,dists=np.full(len(P),tm,np.float32)); return r['primID'],r['tfar']
STR=lambda b:3.4 if b>=4 else 2.5 if b>2 else 1.7
# light already on the stones, kept by place and by the way they face
BB=d.get('bb') or [-20,-13,30,183,-8,24]; VX=np.array([BB[0]-6.,BB[4]-20.,BB[1]-6.]); VS=.5; VN=np.array([int((BB[2]-BB[0]+12)/VS)+2,int((BB[5]-BB[4]+30)/VS)+2,int((BB[3]-BB[1]+12)/VS)+2]); GR=None
def cell(P,N):
    i=np.clip(((P-VX)/VS).astype(np.int64),0,VN-1); a=np.abs(N).argmax(1); return ((i[:,0]*VN[1]+i[:,1])*VN[2]+i[:,2])*6+a*2+(N[np.arange(len(N)),a]>0)
class Keep:
    def __init__(s,k,E): s.k,inv=np.unique(k,return_inverse=True); w=np.bincount(inv); s.E=np.stack([np.bincount(inv,E[:,c])/w for c in range(3)],1).astype(np.float32)
    def at(s,k): i=np.searchsorted(s.k,k).clip(0,len(s.k)-1); return s.E[i]*(s.k[i]==k)[:,None]
def keep(P,N,E): return [Keep(cell(P,N),E)]
def seen(k): return sum(g.at(k) for g in GR)
def lampE(P,N):
    E=np.zeros((len(P),3)); cs=4.; cx=np.floor((P[:,0]-VX[0])/cs).astype(np.int64); cz=np.floor((P[:,2]-VX[2])/cs).astype(np.int64); NC=int(max(cz.max(),0))+8; ck=(cx+4)*NC+cz+4; od=np.argsort(ck,kind='stable'); sk=ck[od]
    for l in lamps:
        if l[3]<=0: continue
        RR=16. if l[3]>2 else 11.; K_=int(np.ceil(RR/cs)); a=int(np.floor((l[0]-VX[0])/cs)); b=int(np.floor((l[2]-VX[2])/cs)); ks=[]
        for i in range(a-K_,a+K_+1):
            if i<-4: continue
            u=np.searchsorted(sk,(i+4)*NC+max(b-K_,-4)+4); v=np.searchsorted(sk,(i+4)*NC+min(b+K_,NC-5)+4,side='right')
            if v>u: ks.append(od[u:v])
        if not ks: continue
        c0=np.concatenate(ks); v=l[:3]+[0,.12,0]-P[c0]; r2=(v*v).sum(1); m=r2<RR*RR; k=c0[m]; v=v[m]
        if not len(k): continue
        r=np.sqrt(r2[m]); u=v/r[:,None]; c=(u*N[k]).sum(1) if N is not None else np.full(len(k),.5); g=c>0; k=k[g];r=r[g];u=u[g];c=c[g]
        if not len(k): continue
        Q=P[k]+(N[k]*.03 if N is not None else 0); r_=sc.run(Q.astype(np.float32),u.astype(np.float32),query='INTERSECT',output=True,dists=(r-.45).clip(.05).astype(np.float32)); vis=r_['primID']<0; np.add.at(E,k,(np.array([.30,.50,1.])*2.6 if l[4]>0 else (np.array([.20,.46,1.]) if d.get('cold') else np.array([1.,.43,.13]))*STR(l[3])*(1 if not d.get('bb') else .82))*(c*vis/(r*r+.5)*np.clip(1-r/16,0,1))[:,None])
    return E
def gather(P,N,n=72):
    "light arriving, against what would arrive with nothing in the way"
    m=len(P); out=np.zeros((m,3)); base=np.zeros((m,3)); bk=np.zeros(m)
    i=np.arange(n)+.5; r=np.sqrt(i/n); ph=i*2.399963; L=np.c_[r*np.cos(ph),r*np.sin(ph),np.sqrt(1-r*r)]
    for a in range(0,m,20000):
        p=P[a:a+20000];q=N[a:a+20000];k=len(p); h=np.where(np.abs(q[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]); t=np.cross(h,q); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(q,t); al=rng.random(k)*6.283; ca,sa=np.cos(al)[:,None],np.sin(al)[:,None]; t,b=t*ca+b*sa,b*ca-t*sa
        D=(t[:,None]*L[None,:,:1]+b[:,None]*L[None,:,1:2]+q[:,None]*L[None,:,2:]).reshape(-1,3); O_=np.repeat(p+q*.03,n,0); S_=sky(D); base[a:a+k]=S_.reshape(k,n,3).mean(1); id_,tf=hit(O_,D); C=S_.copy(); H=np.where(id_>=0)[0]; hp=O_[H]+D[H]*tf[H][:,None]; fn=FN[id_[H]].copy(); s=(fn*D[H]).sum(1); fn[s>0]*=-1; nl=np.clip(fn@sun,0,1); w=np.where(nl>0)[0]; vis=np.zeros(len(H)); vis[w]=hit(hp[w]+fn[w]*.03,np.repeat(sun[None],len(w),0))[0]<0; up=fn[:,1:2]*.5+.5; amb=np.array([.018,.024,.042])*up+np.array([.012,.012,.016])*(1-up); amb=amb+(seen(cell(hp+fn*.05,fn)) if GR is not None else 0); C[H]=np.array([.62,.50,.38])*(SE*(nl*vis)[:,None]+amb); out[a:a+k]=C.reshape(k,n,3).mean(1); bk[a:a+k]=((id_>=0)&(tf<.25)).reshape(k,n).mean(1)
    return out,base,bk
def factor(P,N,n=72,D=None): o,b,k=gather(P,N,n); E=lampE(P,N) if D is None else D; return o+E,k
enc=lambda c:np.round(np.sqrt(np.clip(c/4,0,1))*255).astype(np.uint8); buf=[]; from PIL import Image; import sys; NS=int(sys.argv[1]) if len(sys.argv)>1 else 96
from scipy.ndimage import distance_transform_edt
W=d['lw']; PM=np.zeros((W,W,3),np.float32); NM=np.zeros((W,W,3),np.float32); M_=np.zeros((W,W),bool); PI_=np.zeros((W,W),np.int32); pn=0
for o in O:
    if o['i']: continue
    L=B(o['lm'],np.float32).reshape(-1,2).astype(float)*W-.5; I=o['I']
    for t in range(0,len(I),2):      # two triangles make one patch, laid square on the sheet
        a,b,c,e=I[t][0],I[t][1],I[t][2],I[t+1][2]; u0,u1=L[a][0],L[b][0]; v0,v1=L[a][1],L[e][1]; x=np.arange(int(np.ceil(u0-.51)),int(np.floor(u1+.51))+1); y=np.arange(int(np.ceil(v0-.51)),int(np.floor(v1+.51))+1); s=np.clip((x-u0)/max(u1-u0,1e-6),0,1)[None,:,None]; r=np.clip((y-v0)/max(v1-v0,1e-6),0,1)[:,None,None]; f=lambda A:(A[a]*(1-s)+A[b]*s)*(1-r)+(A[e]*(1-s)+A[c]*s)*r
        PM[y[0]:y[-1]+1,x[0]:x[-1]+1]=f(o['P']); NM[y[0]:y[-1]+1,x[0]:x[-1]+1]=f(o['N']); M_[y[0]:y[-1]+1,x[0]:x[-1]+1]=1; pn+=1; PI_[y[0]:y[-1]+1,x[0]:x[-1]+1]=pn
ys,xs=np.where(M_); P=PM[ys,xs].astype(float); N=NM[ys,xs].astype(float); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; print('sheet',W,'filled',round(M_.mean(),2),'points',len(P),flush=True)
E0=lampE(P,N); print('fires',len(lamps),round(time.time()-t0,1),flush=True); GR=keep(P,N,E0); o1,_,_=gather(P[::7],N[::7],20); GR=GR+keep(P[::7],N[::7],o1); print('first bounce',round(time.time()-t0,1),flush=True); y2=ys&~1;x2=xs&~1; same=M_[y2,x2]&(PI_[y2,x2]==PI_[ys,xs]); do=~same|((ys==y2)&(xs==x2)); di=np.where(do)[0]; o_,_,k_=gather(P[di],N[di],NS); ID2=np.full((W,W),-1,np.int64); ID2[ys[di],xs[di]]=np.arange(len(di)); src=np.where(do,ID2[ys,xs],ID2[y2,x2]); c=o_[src]+E0; k=k_[src]; print('worked out',len(di),'of',len(P)); print('sheet lit',round(time.time()-t0,1),flush=True); LM=np.zeros((W,W,3)); LM[ys,xs]=c; ok=np.zeros((W,W),bool); ok[ys,xs]=k<.8
# corners buried in other stones borrow from the nearest lit point, and so do the gaps between patches
ix=distance_transform_edt(~ok,return_distances=False,return_indices=True); LM=LM[tuple(ix)]
import cv2; g=enc(LM); g=cv2.bilateralFilter(g,5,14,1.6); Image.fromarray(g).save(f'web/public/light{ID}.webp',quality=95,method=5); print('sheet MB',round(__import__('os').path.getsize(f'web/public/light{ID}.webp')/1e6,2))
A=[];Bn=[]
for o in O:
    if not o['i'] or o['far']: continue
    for M in o['M']: R=M[:3,:3]/np.linalg.norm(M[:3,0]); A.append(o['P']@M[:3,:3].T+M[:3,3]);Bn.append(o['N']@R.T)
A=np.concatenate(A);Bn=np.concatenate(Bn); assert len(A)==d['vb'],(len(A),d['vb']); c,k=factor(A+Bn*.01,Bn,14); bad=k>.8
off=0
for o in O:
    if not o['i'] or o['far']: continue
    n=len(o['P']); E=np.concatenate([o['I'][:,[0,1]],o['I'][:,[1,2]],o['I'][:,[2,0]]]); E=np.r_[E,E[:,::-1]].astype(int)
    for _ in o['M']:
        s=slice(off,off+n); C=c[s].copy(); b_=bad[s]
        for it in range(2):
            w=np.zeros(n);ac=np.zeros((n,3)); g=~b_[E[:,1]]; np.add.at(ac,E[g,0],C[E[g,1]]); np.add.at(w,E[g,0],1); f=w>0; new=C.copy(); new[f]=np.where(b_[f,None],ac[f]/w[f,None],C[f]*.6+ac[f]/w[f,None]*.4); b_=b_&~f; C=new
        c[s]=C; off+=n
buf.append(enc(c)); print('models',len(A),round(time.time()-t0,1),flush=True)
if d.get('bb'): g=[np.arange(BB[0]-1,BB[2]+3,2.),np.arange(BB[4]+3.9,BB[5]+2,2.6),np.arange(BB[1]-1,BB[3]+3,2.)]
else: g=[np.arange(-14,27,2.),np.arange(.9,14,2.6),np.arange(-9,179,2.)]
X,Y,Z=np.meshgrid(*g,indexing='ij'); P=np.c_[X.ravel(),Y.ravel(),Z.ravel()]; n=len(P); f=np.zeros((n,3)); on=np.ones(n,bool)
if d.get('zones'):
    on[:]=0
    for z in d['zones']: on|=(P[:,0]>z['x0']-2)&(P[:,0]<z['x1']+2)&(P[:,2]>z['z0']-2)&(P[:,2]<z['z1']+2)&(P[:,1]>z['y0']-1)&(P[:,1]<z['y1']+1)
qi=np.where(on)[0]
for ax in range(3):
    for sg in(1,-1): N=np.zeros((len(qi),3)); N[:,ax]=sg; c,k=factor(P[qi],N,32); f[qi]+=c/6
r=sc.run(P.astype(np.float32),np.tile(np.array([.31,.9,.29],np.float32),(n,1)),query='INTERSECT',output=True,dists=np.full(n,300,np.float32)); ins=(r['primID']>=0)&((FN[r['primID']]*[.31,.9,.29]).sum(1)>0); m=(ins|~on).reshape(X.shape); ix=distance_transform_edt(m,return_distances=False,return_indices=True); F=f.reshape(*X.shape,3)[tuple(ix)]; buf.append(enc(F).reshape(-1,3))
b=np.concatenate(buf).tobytes(); open(f'web/public/light{ID}.bin','wb').write(gzip.compress(b,9)); json.dump(dict(vb=d['vb'],den=d['den'],g=[len(q) for q in g],o=[float(q[0]) for q in g],s=[2.,2.6,2.]),open(f'web/public/light{ID}.json','w')); print('packed',len(gzip.compress(b,9)),round(time.time()-t0,1))

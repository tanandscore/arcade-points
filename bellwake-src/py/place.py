# a real scanned place becomes a level: lighter shapes, web pictures, and a map of where a person can stand
import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *
import time
# name: source, scale to metres, turn (degrees about y), tilt fix (x,z degrees), crop box in metres after moving (x0,x1,z0,z1), triangles, picture size, longest edge kept
PL=dict(
 abbey=('church_hi.glb',1,0,(0,0),None,210000,3072,9),
 wood=('wood.glb',.017,0,(0,0),None,210000,4096,3),
 rait=('rait.glb',1.15,0,(0,0),None,170000,4096,9),
 caves=('caves.glb',1.9,0,(0,0),None,240000,4096,1.6),
 pits=('pits.glb',.85,0,(0,0),None,200000,4096,6),
 court=('court.glb',2.2,0,(0,0),None,260000,4096,9),
 ring=('ring.glb',2.9,0,(0,0),(-46,46,-46,46),230000,4096,9),
 orrin=('orrin.glb',2,0,(0,0),(-34,27,-32,28.6),260000,4096,9),
 stones=('stones.glb',1,0,(0,0),None,230000,4096,9),
)
name=sys.argv[1]; src,SC,TU,TI,CROP,tri,size,MXE=PL[name]; src='/home/claude/bell/src/'+src
def rot():
    y,x,z=np.radians([TU,*TI]); c,s_=np.cos,np.sin
    return np.array([[c(y),0,s_(y)],[0,1,0],[-s_(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s_(x)],[0,s_(x),c(x)]])@np.array([[c(z),-s_(z),0],[s_(z),c(z),0],[0,0,1]])
t=time.time(); g=G(src); RM=rot(); L=list(parts(g)); print('read',len(L),sum(len(m['I']) for m in L),round(time.time()-t,1))
for m in L: m['V']=m['V']@RM.T*SC; m['N']=m['N']@RM.T
by={}
for m in L:
    I=m['I']; V=m['V']; e=np.max([np.linalg.norm(V[I[:,i]]-V[I[:,(i+1)%3]],axis=1) for i in range(3)],0); m['I']=I[e<MXE]
al=np.concatenate([m['V'][np.unique(m['I'])] for m in L if len(m['I'])]); lo,hi=np.percentile(al,.2,axis=0),np.percentile(al,99.8,axis=0); c=np.array([(lo[0]+hi[0])/2,np.percentile(al[:,1],20),(lo[2]+hi[2])/2]) if name!='abbey' else np.array([(al.min(0)[0]+al.max(0)[0])/2,0,(al.min(0)[2]+al.max(0)[2])/2]); print('box',(lo-c).round(1),(hi-c).round(1))
if name=='pits':  # an underground place: lift the lid off, and keep the walls to a little over head height
    from scipy import ndimage as nd
    F_=[]
    for m in L:
        I=m['I']; V=m['V']-c; q=V[I].mean(1); n_=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); up=n_[:,1]/(np.linalg.norm(n_,axis=1)+1e-12)>.55; F_.append(q[up])
    F_=np.concatenate(F_); ox_,oz_=F_[:,0].min()-2,F_[:,2].min()-2; gw,gh=int(np.ptp(F_[:,0])+5),int(np.ptp(F_[:,2])+5); G_=np.full((gh,gw),np.nan); k_=((F_[:,2]-oz_)).astype(int)*gw+(F_[:,0]-ox_).astype(int); o_=np.lexsort((F_[:,1],k_)); ks,st=np.unique(k_[o_],return_index=True); en=np.r_[st[1:],len(o_)]; G_.ravel()[ks]=[F_[o_[a_+(b_-a_)//12],1] for a_,b_ in zip(st,en)]; ix_=nd.distance_transform_edt(np.isnan(G_),return_distances=False,return_indices=True); G_=nd.median_filter(G_[tuple(ix_)],7); G_=nd.gaussian_filter(G_,1.5); print('floor',G_.min().round(1),G_.max().round(1),gw,gh)
    for m in L: q=(m['V']-c)[m['I']].mean(1); fl_=G_[np.clip((q[:,2]-oz_).astype(int),0,gh-1),np.clip((q[:,0]-ox_).astype(int),0,gw-1)]; m['I']=m['I'][(q[:,1]<fl_+2.5)&(q[:,1]>fl_-1.6)]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_   # loose scraps left hanging in the air
    P_=np.concatenate([(m['V']-c)[m['I']].reshape(-1,3) for m in L]); _,w_=np.unique(np.round(P_*50).astype(np.int64),axis=0,return_inverse=True); w_=w_.ravel().reshape(-1,3); nn_=w_.max()+1
    _,lb=cc_(coo_matrix((np.ones(len(w_)*2),(np.r_[w_[:,0],w_[:,1]],np.r_[w_[:,1],w_[:,2]])),shape=(nn_,nn_)),directed=False); fl=lb[w_[:,0]]; big=np.bincount(fl)>2500; kp=big[fl]; print('scraps',(~kp).sum(),'of',len(kp)); o=0
    for m in L: n=len(m['I']); m['I']=m['I'][kp[o:o+n]]; o+=n
CAR={}
if name=='orrin':  # there is a car park beside this ruin. Flatten the cars, and paint gravel where they stood
    ps=np.concatenate([(m['V']-c)[np.unique(m['I'])] for m in L]); ps=ps[(ps[:,0]>-25)&(ps[:,0]<-10.6)&(ps[:,2]>13)&(ps[:,2]<25)]; A=np.c_[ps[:,0],ps[:,2],np.ones(len(ps))]; w=np.ones(len(ps),bool)
    for _ in range(12): pl=np.linalg.lstsq(A[w],ps[w,1],rcond=None)[0]; w=ps[:,1]-A@pl<.06
    print('plane',pl.round(3),w.mean())
    for m in L:
        V=m['V']; q=V-c; h=pl[0]*q[:,0]+pl[1]*q[:,2]+pl[2]; k=(q[:,0]>-25)&(q[:,0]<-10.6)&(q[:,2]>13)&(q[:,2]<25)&(q[:,1]>h+.13)&~((q[:,0]>-11.6)|(q[:,2]<13.6)); V[k,1]=h[k]+c[1]; m['N'][k]=[0,1,0]; t_=k[m['I']].any(1); print('car faces',t_.sum()); 
        if t_.any(): CAR.setdefault(m['mat'],[]).append(m['uv'][m['I'][t_]])
for m in L:
    if CROP: q=(m['V']-c)[m['I']].mean(1); m['I']=m['I'][(q[:,0]>CROP[0])&(q[:,0]<CROP[1])&(q[:,2]>CROP[2])&(q[:,2]<CROP[3])]
    if len(m['I']): by.setdefault(m['mat'],[]).append(m)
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
mm=mats_of(g,size)
for o in mm.values(): o['r']=1.;o['m']=0;o['rm']=None;o['ds']=False;o['mask']=False
for mt,U_ in CAR.items():
    import cv2; a=np.asarray(mm[mt]['d'].convert('RGB')).copy(); H_,W_=a.shape[:2]; k=np.zeros((H_,W_),np.uint8); T_=np.concatenate(U_)%1*[W_,H_]; big=np.ptp(T_,axis=1).max(1)<W_*.05; [cv2.fillConvexPoly(k,t.astype(np.int32),255) for t in T_[big]]; k=cv2.dilate(k,np.ones((9,9),np.uint8)); rg=cv2.dilate(k,np.ones((41,41),np.uint8))>0; rg&=k==0; base=np.median(a[rg],0); print('paint',mt,(k>0).mean(),base); g_=np.random.default_rng(3).normal(size=(H_,W_)).astype(np.float32); n_=cv2.GaussianBlur(g_,(0,0),1.6)*2.2+cv2.GaussianBlur(g_,(0,0),14)*14; f_=np.clip(np.array([128,122,108])+n_[...,None]*11,0,255); al_=(cv2.GaussianBlur(k,(0,0),2)/255.)[...,None]; mm[mt]['d']=Image.fromarray((a*(1-al_)+f_*al_).astype(np.uint8))
write(f'/home/claude/bell/web/public/w/{name}.glb',items,mm,q=80)
# a seamless copy just under the skin closes the pinholes and carries the shadows
import meshoptimizer as mo
_,f,pv=np.unique(np.round(V*4000).astype(np.int64),axis=0,return_index=True,return_inverse=True); pv=pv.ravel(); X=V[f]; col=np.zeros((len(f),3)); mk=np.floor(U[f][:,0]/8).astype(int)
for k,mt in enumerate(names):
    a=np.asarray(mm[mt]['d'].convert('RGB').resize((512,512),3)).astype(float)/255; q=mk==k; u=(U[f][q]-[8*k+4,0])%1; col[q]=a[np.minimum((u[:,1]*512).astype(int),511),np.minimum((u[:,0]*512).astype(int),511)]
J=pv[I]; J=J[(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2])]; d=np.zeros(J.size,np.uint32); e=np.zeros(1,np.float32); n=mo.simplify(d,J.astype(np.uint32).ravel().copy(),X.astype(np.float32),target_index_count=130000*3,target_error=.0025,result_error=e); T=d[:n].reshape(-1,3); u,iv=np.unique(T,return_inverse=True); X=X[u]; T=iv.reshape(-1,3); NN=normals(X,T); X=X-NN*.055
C=np.where(col[u]<=.04045,col[u]/12.92,((col[u]+.055)/1.055)**2.4); print('under',len(T)); write(f'/home/claude/bell/web/public/w/{name}_u.glb',[(name+'_u',[dict(V=X,N=NN,uv=np.zeros((len(X),2)),I=T,mat='under',C=C)],None)],{'under':dict(r=1,m=0,ds=True)})
np.savez(f'/home/claude/bell/src/{name}.npz',**{f'V{i}':v for i,(v,_) in enumerate(TV)},**{f'I{i}':q for i,(_,q) in enumerate(TV)})

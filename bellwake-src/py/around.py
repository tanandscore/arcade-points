import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *; from scipy import ndimage as nd
O='/home/claude/bell/web/public/w/'; rng=np.random.default_rng(5)
# hills around the place
z=np.load('/home/claude/bell/src/abbey_nav.npz'); T=z['T']; ox,oz=float(z['ox']),float(z['oz']); H,W=T.shape
L=[];ax=np.concatenate([np.linspace(-260,-60,26)[:-1],np.linspace(-60,60,121),np.linspace(60,260,26)[1:]]); X,Z=np.meshgrid(ax,ax)
i=np.clip(((X-ox)/.1).astype(int),0,W-1); j=np.clip(((Z-oz)/.1).astype(int),0,H-1); sm=nd.gaussian_filter(T,12); near=sm[j,i]
inn=(X-0)**2/21.0**2+(Z+.5)**2/23.6**2; r=np.hypot(X,Z)
def noise(s,seed): g=np.random.default_rng(seed).normal(size=(64,64)); g=nd.gaussian_filter(g,1.2,mode='wrap'); g/=g.std(); return nd.map_coordinates(g,[(Z/s)%64,(X/s)%64],order=1,mode='wrap')
rim=np.median(sm[(sm>-50)]); base=np.where(r<60,near,0); base=nd.gaussian_filter(base,1); k=np.clip((r-24)/30,0,1); k=k*k*(3-2*k)
Y=near*(1-k)+(rim+noise(9,1)*.5+noise(30,2)*2.2+np.clip(r-60,0,200)*.10)*k+noise(4,3)*.10; Y=np.where(inn<.93,-6.,Y-.06)
n=len(ax); V=np.stack([X,Y,Z],-1).reshape(-1,3); q=np.arange(n*n).reshape(n,n); a,b,c,d=q[:-1,:-1].ravel(),q[:-1,1:].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(); I=np.concatenate([np.stack([a,c,b],1),np.stack([b,c,d],1)]); N=normals(V,I); uv=V[:,[0,2]]/3.2
wd=np.clip(noise(11,7)*.5+.45,0,1).reshape(-1); C=np.stack([wd,np.clip(noise(6,8)*.3+.5,0,1).reshape(-1),np.ones(n*n)],1)
P='/home/claude/bell/ph/tex/'; op=lambda f,s:Image.open(P+f).convert('RGB').resize((s,s),3)
write(O+'hills.glb',[('hills',[dict(V=V,N=N,uv=uv,I=I,mat='g',C=C)],None)],dict(g=dict(d=op('leafy_grass_d.jpg',1024),n=op('leafy_grass_n.jpg',1024),r=1,m=0))); op('forest_leaves_02_d.jpg',1024).save(O+'leaves.webp',quality=80)
# fine grain for close views: stone in red, turf in green, both flattened to an even grey, with their slopes beside them
def flat(f,s=1024):
    a=np.asarray(op(f,s).convert('L')).astype(float); b=nd.gaussian_filter(a,60,mode='wrap'); a=a/b*128; return np.clip(a,0,255)
a,b=flat('rocks_ground_02_d.jpg'),flat('leafy_grass_d.jpg'); n=np.asarray(op('rocks_ground_02_n.jpg',1024)); Image.fromarray(np.stack([a,b,n[...,0].astype(float)*.5+n[...,1]*.5],-1).astype(np.uint8)).save(O+'grain.webp',quality=84); Image.fromarray(n).save(O+'grain_n.webp',quality=84)
np.save('/home/claude/bell/src/hills.npy',np.stack([X,Y,Z],-1))
# bare trees with the last leaves of the year
g=F('/home/claude/bell/ph/island_tree_02/island_tree_02.gltf'); mm=mats_of(g,1024,'t|'); its=[]
ms=list(parts(g,'t|')); 
for m in ms: print(m['mat'],len(m['I']),m['V'].min(0).round(2),m['V'].max(0).round(2))
al=np.concatenate([m['V'] for m in ms]); s=1.0; base=al[:,1].min()
def cards(m,keep,grow):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    I=m['I']; nv=len(m['V']); nc,l=connected_components(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(nv,nv)),False); print('cards',nc); ce=np.stack([np.bincount(l,m['V'][:,k],nc) for k in range(3)],1)/np.bincount(l,minlength=nc)[:,None]; kp=rng.random(nc)<keep; V=ce[l]+(m['V']-ce[l])*grow; T=I[kp[l[I[:,0]]]]; u,iv=np.unique(T,return_inverse=True); return dict(m,V=V[u],N=m['N'][u],uv=m['uv'][u],I=iv.reshape(-1,3))
for v,(lf,gr,tb) in enumerate([(.05,1.9,8000),(.012,1.8,8000),(.004,2.4,1200)]):
    r=[]
    for m in ms:
        if 'leaves' in m['mat']: q=cards(m,lf,gr); q=thin(q,7000 if v<2 else 700,.6)
        elif 'branches' in m['mat']: q=thin(m,15000,.9) if v<2 else thin(cards(m,.10,1.7),2600,.9)
        else: q=thin(m,tb if v<2 else 900,.3)
        q=dict(q); q['V']=(q['V']-[0,base,0])*s; r.append(q)
    its.append((f'tree.{v}',r,dict(s=(al.max(0)-al.min(0)).round(2).tolist()))); print(v,[len(q['I']) for q in r])
for k in mm: 
    if 'leaves' in k: mm[k]['cut']=.35
write(O+'trees.glb',its,mm)
g=G('/home/claude/bell/src/bell.glb'); m=next(parts(g)); V=m['V']; s=.72; mm=mats_of(g,2048); mm['bell'].update(m=.55,ds=True); c=np.array([0,0,0.])
lowc=V[V[:,1]<-1.0]; c=np.array([np.median(lowc[:,0]),0,np.median(lowc[:,2])]); print('axis',c); cut=1.35; yy=V[m['I']][:,:,1].min(1); its=[]
for nm_,q in(('beam',yy>=cut),('bell',yy<cut)):
    T=m['I'][q]; u,iv=np.unique(T,return_inverse=True); its.append((nm_,[thin(dict(V=(V[u]-c-[0,cut,0])*s,N=m['N'][u],uv=m['uv'][u],I=iv.reshape(-1,3),mat='bell'),16000,.01)],None)); print(nm_,((V[u]-c-[0,cut,0])*s).min(0).round(2),((V[u]-c-[0,cut,0])*s).max(0).round(2))
write(O+'bell.glb',its,mm)

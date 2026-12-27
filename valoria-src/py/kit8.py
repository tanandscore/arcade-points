import sys; sys.path.insert(0,'/home/claude/val/py'); from kit import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
S5=small(512); S2=small(256)
piece('fstall','fstall',[i for i in range(80) if i not in(3,8)],.0033,0,7500,512,err=.05,fix=small(256))
piece('cart','cart',None,1.55,0,3200,512,err=.03,fix=S5)
for i,(k,s) in enumerate([(6,1.1),(4,1.0),(3,1.15)]): piece('bas%d'%i,'basket',[k],s,0,700,512,err=.05,fix=S5)
for i,(k,s) in enumerate([([0],.0125),([1],.0125),([4,5],.0135)]): piece('pot%d'%i,'pots',k,s,0,900,512,err=.03,fix=S5)
piece('boat','boat',None,2.1,0,None,512,fix=S5)
for i in range(5): piece('gear%d'%i,'gears',[i],1/.6*1.0,0,2200,512,err=.03,fix=small(256))
# one bookcase, and its shelves filled with books, each a real one stood on end
b=piece('bk','books',None,1.,0,None,512,fix=S5)[0]
V,N,U_,I=b['V'],b['N'],b['uv'],b['I']; key=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel(); n=key.max()+1; e=np.concatenate([I[:,[0,1]],I[:,[1,2]]]); c=CC(coo_matrix((np.ones(len(e)),(key[e[:,0]],key[e[:,1]])),shape=(n,n)))[1]; lab=c[key]
C=[k for k in np.unique(lab) if (lab==k).sum()>60]; print('book parts',[(int((lab==k).sum()),V[lab==k].min(0).round(1).tolist(),V[lab==k].max(0).round(1).tolist()) for k in C])
import pickle; pickle.dump((b,lab),open('/tmp/bk.pkl','wb'))
g=G('glb/shelf.glb'); L=list(parts(g,'shelf/')); print('boards',sorted(set(L[4]['V'][:,1].round(2).tolist())))
M=I_['bk'][1]; mk=list(M)[0]; img=np.asarray(M[mk]['d'].convert('L')).astype(float); H_,W_=img.shape
PR=[]
for k in C:
    idx=np.where(lab==k)[0]; mp=-np.ones(len(V),int); mp[idx]=np.arange(len(idx)); t=I[(mp[I]>=0).all(1)]; v=V[idx].copy(); v-=v.mean(0); best=None
    for a in np.linspace(0,np.pi/2,181):
        r=R(a); q=v@r.T; ar=np.ptp(q[:,0])*np.ptp(q[:,2])
        if best is None or ar<best[0]: best=(ar,a)
    r=R(best[1]); q=v@r.T; nn=N[idx]@r.T
    if np.ptp(q[:,0])<np.ptp(q[:,2]): r2=R(np.pi/2); q=q@r2.T; nn=nn@r2.T   # long side on x
    A=np.array([[0,1,0],[1,0,0],[0,0,-1]],float); q=q@A.T; nn=nn@A.T  # thickness x, long y, short z
    u=U_[idx]; bri=[]
    for s in(1,-1):
        m=nn[:,2]*s>.7; p=u[m]%1; bri.append(img[(p[:,1]*(H_-1)).astype(int),(p[:,0]*(W_-1)).astype(int)].mean() if m.any() else 255)
    if bri[1]<bri[0]: q[:,[0,2]]*=-1; nn[:,[0,2]]*=-1
    lo,hi=q.min(0),q.max(0); q-=[(lo[0]+hi[0])/2,lo[1],hi[2]]; sz=np.ptp(q,axis=0)
    def fit(ax,sg):   # where on the real book's skin this side lives
        m=(nn[:,ax]*sg>.8)&(np.abs(q[:,ax]-(q[:,ax].max() if sg>0 else q[:,ax].min()))<sz[ax]*.25); o_=[i for i in range(3) if i!=ax]; X_=np.c_[q[m][:,o_],np.ones(m.sum())]; c_=np.linalg.lstsq(X_,u[m],rcond=None)[0]; return lambda P:np.c_[P[:,o_],np.ones(len(P))]@c_
    F=[];x0,x1=-sz[0]/2,sz[0]/2;y1_=sz[1];z0=-sz[2]; r_=sz[0]*.22
    def quad(p,n_,f): F.append((np.array(p,float),np.array(n_,float),f(np.array(p,float))))
    sp=fit(2,1); prof=[(x0,-r_),(x0*.55,-r_*.25),(x1*.55,-r_*.25),(x1,-r_)]; prof[1]=(x0*.55,0);prof[2]=(x1*.55,0)
    for i in range(3):
        (a0,b0),(a1,b1)=prof[i],prof[i+1]; quad([[a0,0,b0],[a1,0,b1],[a1,y1_,b1],[a0,y1_,b0]],[[(-.7,.0,.7)[0] if i==0 else 0 if i==1 else 0,0,1]]*4 if i==1 else [[-.7 if i==0 else .2,0,.7]]*2+[[-.7 if i==0 else .2,0,.7]]*2 if i==0 else [[.7,0,.7]]*4,sp)
    quad([[x1,0,-r_],[x1,0,z0*.5],[x1,y1_,z0*.5],[x1,y1_,-r_]],[[1,0,0]]*4,fit(0,1)); quad([[x0,0,z0*.5],[x0,0,-r_],[x0,y1_,-r_],[x0,y1_,z0*.5]],[[-1,0,0]]*4,fit(0,-1)); quad([[x0,y1_*.985,-r_*.3],[x1,y1_*.985,-r_*.3],[x1,y1_*.985,z0*.5],[x0,y1_*.985,z0*.5]],[[0,1,0]]*4,fit(1,1))
    m=dict(V=np.concatenate([f[0] for f in F]),N=np.concatenate([f[1] for f in F]),uv=np.concatenate([f[2] for f in F]).clip(.004,.996),I=np.concatenate([[[4*i,4*i+1,4*i+2],[4*i,4*i+2,4*i+3]] for i in range(len(F))]),mat='leather'); PR.append((m,sz)); print('book',sz.round(1),np.round(bri),len(m['I']))
from PIL import Image as PI
from PIL import Image as PI
def four(o,tint=None):
    W=PI.new('RGB',(1024,1024)); 
    for i,t in enumerate([(2.9,2.0,1.6),(2.2,2.6,1.9),(3.8,3.1,2.2),(2.1,2.3,2.7)]):
        a_=np.asarray(o.convert('RGB').resize((512,512),3)).astype(float); a_=(a_*t).clip(0,235) if tint else a_; W.paste(PI.fromarray(a_.astype(np.uint8)),(512*(i%2),512*(i//2)))
    return W
LE=dict(M[mk]); LE['d']=four(M[mk]['d'],1)
for k_ in('n','rm'):
    if LE.get(k_) is not None: LE[k_]=four(LE[k_]).resize((512,512),3)
s=.222; rng=np.random.default_rng(5)
def case(name,seed,fill=.93):
    rng=np.random.default_rng(seed); piece(name,'shelf',[i for i in range(19) if i not in(2,9,15)],s,0,800,1024,err=.2,fix=lambda o:o.update(d=PI.fromarray((np.asarray(o['d'].convert('RGB')).astype(float)*1.5).clip(0,240).astype(np.uint8))) if o.get('d') else None); o,MM=I_[name]; A=np.concatenate([m['V'] for m in o]); lo,hi=A.min(0),A.max(0); y0=-0.0; P_=[]; w=5.05*s-.05; z1=hi[2]-.10
    for b_ in(1.52,2.70,4.34,5.98,7.62,9.26)[0:6]:
        y=(b_)*s; top=.36
        if b_>9: top=.24
        if b_<2: top=.23
        x=-w; gp=True
        while x<w-.03:
            if rng.random()>fill: x+=rng.uniform(.05,.25); gp=True; continue
            m,sz=PR[rng.integers(4)]; h=rng.uniform(.72,.94)*top; k=h/sz[1]; th=k*sz[0]*rng.uniform(.8,1.25)
            if x+th>w: break
            a=0 if rng.random()<.93 else rng.uniform(-.12,.12); v=m['V']*[th/sz[0],k,k*rng.uniform(.85,1.05)]; c_,s_=np.cos(a),np.sin(a); v=np.c_[v[:,0]*c_-v[:,1]*s_,v[:,0]*s_+v[:,1]*c_,v[:,2]]; n_=m['N']; q_=rng.integers(4); full=gp or a!=0 or rng.random()<.12; gp=a!=0; sel=np.arange(24) if full else np.r_[0:12,20:24]; m=dict(m,V=m['V'][sel],uv=m['uv'][sel],I=m['I'] if full else m['I'][:8]); v=v[sel]; n_=n_[sel]; P_.append(dict(V=v+[x+th/2,y,z1-rng.uniform(0,.05)],N=n_,uv=m['uv']*.5+[.5*(q_%2),.5*(q_//2)],I=m['I'])); x+=th+.002
    oo=0;II=[]
    for m in P_: II.append(m['I']+oo); oo+=len(m['V'])
    B=dict(V=np.concatenate([m['V'] for m in P_]),N=np.concatenate([m['N'] for m in P_]),uv=np.concatenate([m['uv'] for m in P_]),I=np.concatenate(II),mat='leather'); o.append(B); MM['leather']=LE; print(name,'books',len(P_),'tris',sum(len(m['I']) for m in o),'size',(hi-lo).round(2))
case('case0',3); case('case1',11,.80)
piece('bstack','books',None,.0085,0,300,512,err=.3,fix=S5)
piece('sstall','mpack',[21,35,36,37,38,39,40,42,43],.56,0,2600,512,err=.05,fix=S2); piece('barrel','mpack',[17,20],.47,0,1300,512,err=.05,fix=S5); piece('sacks','mpack',[22,24],.55,0,900,256,err=.05,fix=S2); piece('crate','mpack',[32,33,34],.5,0,None,512,fix=S2)
piece('astall','stall2',[0,1,4,6,7,8],1.12,-np.pi/2*0,5200,512,err=.06,fix=S2)
piece('globe','study',[5],.0165,0,1600,512,err=.04,fix=S5); piece('cstand','study',[2],.0085,0,1600,512,err=.04,fix=S5); piece('armil','armil',None,1.9,0,6000,512,err=.06,fix=S2); piece('scroll','scroll',None,.0112,0,200,256,err=.05,fix=S2)
piece('wwheel','wwheel',None,1.92,0,5000,1024,err=.03,fix=S5); piece('lion','lion',None,.075,0,6000,1024,err=.5,fix=S5,up=None)
o,MM=I_['lion']; m=o[0]; key=np.round(np.c_[m['V']*400,m['uv']*2048]); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); I2=inv[m['I']]; V2=m['V'][ix]; kp=np.unique(np.round(V2,4),axis=0,return_inverse=True)[1].ravel(); fn=np.cross(V2[I2[:,1]]-V2[I2[:,0]],V2[I2[:,2]]-V2[I2[:,0]]); nn=np.zeros((kp.max()+1,3)); [np.add.at(nn,kp[I2[:,k]],fn) for k in range(3)]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; m2=thin(dict(V=V2,N=nn[kp],uv=m['uv'][ix],I=I2,mat=m['mat']),4500,.9); print('lion',len(I2),len(ix),'->',len(m2['I'])); I_['lion']=([m2],MM)
save('web/public/k8.glb',['fstall','cart','bas0','bas1','bas2','pot0','pot1','pot2','boat','sstall','barrel','sacks','crate','wwheel','gear0','gear1','gear2','gear3','gear4'],78); save('web/public/k9.glb',['case0','case1','bstack','globe','cstand','armil','scroll','lion'],80)

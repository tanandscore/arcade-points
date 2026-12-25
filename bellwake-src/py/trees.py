import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *; from scipy import ndimage as nd
O='/home/claude/bell/web/public/w/'; rng=np.random.default_rng(5)
# bare trees with the last leaves of the year
g=F('/home/claude/bell/ph/island_tree_02/island_tree_02.gltf'); mm=mats_of(g,1024,'t|'); its=[]
ms=list(parts(g,'t|')); 
for m in ms: print(m['mat'],len(m['I']),m['V'].min(0).round(2),m['V'].max(0).round(2))
al=np.concatenate([m['V'] for m in ms]); s=1.0; base=al[:,1].min()
def cards(m,keep,grow):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    I=m['I']; nv=len(m['V']); nc,l=connected_components(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(nv,nv)),False); print('cards',nc); ce=np.stack([np.bincount(l,m['V'][:,k],nc) for k in range(3)],1)/np.bincount(l,minlength=nc)[:,None]; kp=rng.random(nc)<keep; V=ce[l]+(m['V']-ce[l])*grow; T=I[kp[l[I[:,0]]]]; u,iv=np.unique(T,return_inverse=True); return dict(m,V=V[u],N=m['N'][u],uv=m['uv'][u],I=iv.reshape(-1,3))
for v,(lf,gr,tb) in enumerate([(.20,1.7,7000),(.10,1.8,7000),(.035,2.6,1000)]):
    r=[]
    for m in ms:
        if 'leaves' in m['mat']: q=cards(m,lf,gr); q=thin(q,15000 if v<1 else 9000 if v<2 else 1500,.6)
        elif 'branches' in m['mat']: q=thin(m,15000,.9) if v<2 else thin(cards(m,.10,1.7),2600,.9)
        else: q=thin(m,tb if v<2 else 900,.3)
        q=dict(q); q['V']=(q['V']-[0,base,0])*s; r.append(q)
    its.append((f'tree.{v}',r,dict(s=(al.max(0)-al.min(0)).round(2).tolist()))); print(v,[len(q['I']) for q in r])
for k in mm: 
    if 'leaves' in k: mm[k]['cut']=.35
write(O+'trees.glb',its,mm)

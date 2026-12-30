# frozen lightning: a branching skeleton, wrapped in a crusted skin with marching cubes. Saved once, reused by the map
import numpy as np, math, sys
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
def skel(seed,H,r0,nb=.10,spread=.55,roots=6,rl=3.,st=.22):
    g=np.random.default_rng(seed); pts=[]
    st_=st
    def walk(p,d,L,r,lvl,kink):
        n=max(3,int(L/st_)); st=L/n; q=np.array(p,float); d=np.array(d,float); jog=np.zeros(3)
        for i in range(n):
            t=i/n; rr=r*(1-t)**.85+st_*.12*(1 if lvl else 1.4); pts.append([*q,rr])
            if g.random()<.30: jog=g.normal(0,kink,3)
            dd=d+jog; dd/=np.linalg.norm(dd); q=q+dd*st
            if lvl<4 and i>n*.18 and g.random()<nb*(1 if lvl else 1.3):
                a=g.normal(0,1,3); a[2]=abs(a[2])*.5+(.15 if lvl else .25); a/=np.linalg.norm(a); nd=d*(1-spread)+a*spread; nd/=np.linalg.norm(nd); walk(q,nd,L*(1-t)*g.uniform(.45,.85),rr*g.uniform(.5,.75),lvl+1,kink*1.08)
    walk((0,0,-.4),(0,0,1),H,r0,0,.42)
    for k in range(roots): # roots that run out along the ground and sink
        a=2*math.pi*(k+g.uniform(-.3,.3))/roots; q=np.array([0,0,r0*.35]); L=rl*g.uniform(.6,1.2); n=int(L/.18)
        for i in range(n):
            t=i/n; a+=g.normal(0,.16); q=q+np.array([math.cos(a),math.sin(a),0])*.18; q[2]=r0*.42*(1-t)-.12*t; pts.append([*q,r0*.62*(1-t)**1.2+.05])
    return np.array(pts)
def noise(shape,seed,s): g=np.random.default_rng(seed); n=gaussian_filter(g.normal(0,1,shape).astype(np.float32),s); return n/n.std()
def mesh(seed,H,r0,vox,**k):
    P=skel(seed,H,r0,**k); lo=P[:,:3].min(0)-r0*1.6; lo[2]=-.35; hi=P[:,:3].max(0)+r0; n=np.ceil((hi-lo)/vox).astype(int)+1; print('grid',n,n.prod()/1e6)
    f=np.full(n,1.,np.float32); T=cKDTree(P[:,:3]); 
    # only look near the skeleton
    near=np.zeros(n,bool); 
    for p in P:
        R=p[3]*1.7+vox*2.2; a=np.maximum(0,np.floor((p[:3]-R-lo)/vox).astype(int)); b=np.minimum(n,np.ceil((p[:3]+R-lo)/vox).astype(int)+1); near[a[0]:b[0],a[1]:b[1],a[2]:b[2]]=1
    ix=np.argwhere(near); X=lo+ix*vox; d,i=T.query(X,k=6); r=P[i,3]; e=d-r; s=.35*r[:,:1]+1e-3; m=-s[:,0]*np.log(np.exp(-e/s).sum(1)/1.6); 
    rr=r[:,0]; n1=noise(n,seed+1,max(.8,.20/vox))[near]; n2=noise(n,seed+2,max(.6,.075/vox))[near]; m=m-rr*(.20*n1+.10*n2)*np.clip(rr/.12,.3,1.2); f[near]=m
    V,Fc,Nn,_=marching_cubes(f,0.,spacing=(vox,)*3,allow_degenerate=False); V=V+lo; keep=(V[Fc][:,:,2].max(1)>-.12); Fc=Fc[keep]
    # throw away floating crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    c=coo_matrix((np.ones(len(Fc)*2),(np.r_[Fc[:,0],Fc[:,1]],np.r_[Fc[:,1],Fc[:,2]])),shape=(len(V),)*2); _,l=connected_components(c,False); big=np.bincount(l[Fc[:,0]]).argmax(); Fc=Fc[l[Fc[:,0]]==big]
    return V,Fc
def reduce(V,Fc,tris):
    import bpy; me=bpy.data.meshes.new('m'); me.from_pydata(V.tolist(),[],Fc.tolist()); o=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(Fc)); 
    bpy.ops.object.modifier_apply(modifier='d'); me=o.data; me.calc_loop_triangles(); v=np.array([x.co[:] for x in me.vertices]); f=np.array([t.vertices[:] for t in me.loop_triangles]); nn=np.array([x.normal[:] for x in me.vertices]); bpy.data.objects.remove(o); return v,f,nn
if __name__=='__main__':
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); O={}
    for k,(s,H,r,vx,t,kw) in dict(a=(3,7.4,.27,.050,2800,dict(nb=.13)),b=(8,9.8,.33,.058,3400,dict(nb=.15)),c=(15,4.6,.20,.040,2000,dict(nb=.13)),d=(21,12.5,.42,.07,4200,dict(nb=.16,rl=4.)),e=(33,2.4,.11,.024,680,dict(nb=.15,rl=1.6)),T=(57,60,2.5,.25,30000,dict(nb=.022,spread=.70,roots=11,rl=15.,st=.8))).items():
        V,Fc=mesh(s,H,r,vx,**kw)
        if k in 'abd': O[k+'fv'],O[k+'ff'],O[k+'fn']=reduce(V,Fc,520)
        print(k,len(V),len(Fc),V.min(0).round(1),V.max(0).round(1)); v,f,n=reduce(V,Fc,t); O[k+'v'],O[k+'f'],O[k+'n']=v,f,n; print(' ->',len(f),flush=True)
    np.savez('w/fulg.npz',**O)

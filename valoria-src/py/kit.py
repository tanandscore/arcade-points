# the palace, piece by piece: real models set to true size, foot on the ground, thinned for the web
import sys; sys.path.insert(0,'/home/claude/bell/py'); sys.path.insert(0,'/home/claude/val/py'); from glbw import *; from gl import G
Z='glb/'; I_={}
def R(ry): c,s=np.cos(ry),np.sin(ry); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def piece(name,src,idx=None,s=1.,ry=0.,n=None,size=1024,err=.02,up=None,drop=(),mats=None,origin=True,nsize=None,fix=None):
    g=G(Z+src+'.glb'); L=list(parts(g,src+'/')); L=[m for i,m in enumerate(L) if (idx is None or i in idx) and not any(d in m['mat'] for d in drop)]; M=mats_of(g,size,src+'/',512); r=R(ry)
    if up is not None: r=r@np.array(up,float)
    by={}
    for m in L: by.setdefault(m['mat'],[]).append(m)
    A=np.concatenate([m['V']@r.T for m in L]); lo,hi=A.min(0),A.max(0); c=np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]) if origin else 0; out=[]; T=sum(len(m['I']) for m in L)
    for k,q in by.items():
        o=0;I=[]
        for m in q: I.append(m['I']+o);o+=len(m['V'])
        m=dict(V=np.concatenate([m['V'] for m in q]),N=np.concatenate([m['N'] for m in q]),uv=np.concatenate([m['uv'] for m in q]),I=np.concatenate(I),mat=k); m['V']=(m['V']@r.T-c)*s; m['N']=m['N']@r.T
        if n and T>n: m=thin(m,max(60,len(m['I'])*n/T),err)
        out.append(m)
    if fix:
        for k in M: fix(M[k])
    A=np.concatenate([m['V'] for m in out]); print(name,'size',np.ptp(A,axis=0).round(2),'tris',T,'->',sum(len(m['I']) for m in out)); I_[name]=(out,M); return out
def save(f,names,q=80):
    it=[];mm={}
    for n in names: o,M=I_[n]; it.append((n,o,None)); mm.update(M)
    write(f,it,mm,q)
def small(k):
    def f(o):
        for a in('d','n','rm'):
            if o.get(a) is not None: o[a]=o[a].resize((k,k),3)
    return f
if __name__=='__main__':
    p2=np.pi/2; S5=small(512); S2=small(256)
    def noN(o): S5(o); o['n']=None
    piece('arc','palace_archway',None,.62,p2,16000); piece('fac','palace_fassade',None,.78,0,12000)
    piece('gate','architectural_objects_oriental',[2,3],.62,0,8300)
    piece('lap','noble_columns_asset_pack',[7],1.35,0,5000,err=.03); piece('laps','noble_columns_asset_pack',[6],1.35,0,7000,err=.03); piece('stat','noble_columns_asset_pack',[2,3],1.2,0,11000,err=.03)
    piece('orn','ornamented_column_asset_pack',[2],.5); piece('archb','palace_arch_with_decorative_co',None,.25,p2); piece('rot','gothic_structures_round_versio',None,.36,0,16000); piece('dway','classical_palace_doorway',None,1.15,p2)
    piece('folly','noble_classicism_monument_gard',None,.34,0,9000)
    I_.pop('stat')
    seen=set()
    for k,(o,M) in I_.items():
        for n,m in M.items():
            if id(m) in seen: continue
            seen.add(id(m)); q=1024 if k in('arc','lap','laps','gate','gatel') else 512
            for a in('n','rm'):
                if m.get(a) is not None: m[a]=m[a].resize((512,512),3)
            if k in('folly','orn','archb','dway') and m.get('d') is not None: m['d']=m['d'].resize((768,768),3)
    for n,(o,M) in I_.items():
        for m in M.values():
            for a in('n','rm'):
                if m.get(a) is not None and n not in('dway','orn','rot'): m[a]=m[a].resize((384,384) if a=='n' else (256,256),3)
    save('web/public/k1.glb',list(I_),70)
    piece('t_fac','classicism_fassades_asset_pack',None,1.6,0,7000,512,err=.08); piece('t_eur','eurasian_towers_architectural_',[6,7,8,9,10],1.3,0,6000,512,err=.08); piece('t_on','onion_dome_towers_asset_pack',[0,1],1.1,0,None,512); piece('t_on2','onion_dome_towers_asset_pack',[12,13],1.1,0,None,512)
    import meshoptimizer as mo
    def sloppy(m,n):
        I=m['I'].astype(np.uint32).ravel().copy(); V=np.ascontiguousarray(m['V'].astype(np.float32)); d=np.zeros_like(I); at=np.ascontiguousarray(np.c_[m['N'],m['uv']].astype(np.float32)); k=mo.simplify(d,I,V,target_index_count=n*3,target_error=1.,options=0); I=d[:k].reshape(-1,3); q,iv=np.unique(I,return_inverse=True); return dict(m,V=m['V'][q],N=m['N'][q],uv=m['uv'][q],I=iv.reshape(-1,3))
    def comp(m,keep):
        "drops the smallest loose pieces: dentils and scrolls nobody can see from there"
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; _,p=np.unique(np.round(m['V']*2e3).astype(np.int64),axis=0,return_inverse=True); p=p.ravel(); J=p[m['I']]; n=p.max()+1; l=cc(coo_matrix((np.ones(2*len(J)),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),shape=(n,n)),False)[1]; t=l[J[:,0]]; ar=np.linalg.norm(np.cross(m['V'][m['I'][:,1]]-m['V'][m['I'][:,0]],m['V'][m['I'][:,2]]-m['V'][m['I'][:,0]]),axis=1); A=np.bincount(t,ar); c=np.bincount(t); o=np.argsort(-A/np.maximum(c,1)); k=np.zeros(len(A),bool); k[o[np.cumsum(c[o])<keep]]=1; I=m['I'][k[t]]; print('pieces',len(A),'kept',int(k.sum()),'area kept',round(A[k].sum()/A.sum(),2),len(I)); q,iv=np.unique(I,return_inverse=True); return dict(m,V=m['V'][q],N=m['N'][q],uv=m['uv'][q],I=iv.reshape(-1,3))
    I_['t_fac']=([sloppy(m,3000) for m in I_['t_fac'][0]],I_['t_fac'][1]); print('fac now',sum(len(m['I']) for m in I_['t_fac'][0]))
    for k in('t_fac','t_eur','t_on','t_on2'):
        for o in I_[k][1].values(): noN(o)
    save('web/public/k2.glb',['t_fac','t_eur','t_on','t_on2'],76)
    piece('lamp','lantern',None,.5,0,3500,512,err=.05); piece('carpet','carpet',None,.0085,0,None,1024); piece('spf','spikes',[0,3],.01,0,None,512); piece('sps','spikes',[1],.01,0,None,512); piece('leaf','door',None,1.,p2,4500,512)
    piece('palm','palm4',None,.62,0,None,512); piece('ivy','ivy',[0],1.,0,None,512); piece('ivy2','ivy',[1],1.,0,None,512); piece('vine','wallplant',None,1.4,0,3000,512); piece('vase','ovase',None,1.1,0,None,512); piece('fount','fountain',[0],1.,0,12000,1024,err=.03); piece('plank','wooden_planks_asset_pack',[2],1.,0,None,512); piece('bowl','brazier',None,.016,0,None,512)
    for k,i in(('b1',0),('b2',1),('b3',2),('b4',3)): piece(k,'palace_bottle_assets_for_treas',[i],1,0,700,512)
    piece('deb','broken_ancient_greek_column_de',None,1,0,9000,512,err=.4)
    import fast_simplification as fs; from scipy.spatial import cKDTree
    m=I_['deb'][0][0]; v,f=fs.simplify(*(lambda V,I:(V[np.unique(np.round(V*5e3),axis=0,return_index=True)[1]].astype(np.float32),np.unique(np.round(V*5e3),axis=0,return_inverse=True)[1].ravel()[I].astype(np.int32)))(m['V'],m['I']),target_count=7000); _,q=cKDTree(m['V']).query(v); m.update(V=v.astype(float),N=normals(v.astype(float),f),uv=m['uv'][q],I=f.astype(int)); print('deb now',len(f))
    save('web/public/k3.glb',['lamp','carpet','spf','sps','palm','vase','fount','bowl','b1','b2','b3','deb'],72)
    # one golden screen out of the four around the tower, for doors
    o=piece('grille','architectural_objects_oriental',[1],.42,0,None,512); m=o[0]; z=m['V'][:,2]; k=(z[m['I']]>z.max()-.12).all(1); q,iv=np.unique(m['I'][k],return_inverse=True); m.update(V=m['V'][q]-[0,0,z.max()-.03],N=m['N'][q],uv=m['uv'][q],I=iv.reshape(-1,3)); m.update(thin(m,2600,.08)); print('grille',np.ptp(m['V'],axis=0).round(2),m['V'].min(0).round(2),len(m['I'])); save('web/public/k4.glb',['grille'])
    # blades: hand at the origin, edge up the y axis
    def blade(name,src,idx,L,flip=1,grip=.12,n=None,size=512):
        o=piece(name,src,idx,1,0,n,size,origin=False); A=np.concatenate([m['V'] for m in o]); c=A.mean(0); u=np.linalg.svd(A-c,full_matrices=False)[2]; e=u[0]*flip; Q=np.stack([u[1],e,np.cross(u[1],e)]); B=(A-c)@Q.T; s=L/np.ptp(B[:,1]); lo=B[:,1].min()
        for m in o: v=(m['V']-c)@Q.T; m['V']=(v-[0,lo,0])*s-[0,grip,0]; m['N']=m['N']@Q.T
        A=np.concatenate([m['V'] for m in o]); k=np.abs(A[:,1])<.05; off=np.array([A[k,0].mean(),0,A[k,2].mean()])
        for m in o: m['V']=m['V']-off
        A=np.concatenate([m['V'] for m in o]); print(name,A.min(0).round(2),A.max(0).round(2),'width by height',[round(float(np.ptp(A[(A[:,1]>y)&(A[:,1]<y+.12),0])),3) if ((A[:,1]>y)&(A[:,1]<y+.12)).any() else 0 for y in np.arange(-.15,L,.12)])
    blade('w_maki','shamshir1',[0,1,2],1.02,flip=-1); blade('w_sheath','shamshir1',[3,4,5],.92,flip=-1,grip=.05); blade('w_guard','shamshir2',None,1.12,grip=.14)
    b_=G(Z+'cursedk.glb'); k_=[i for i,m in enumerate(b_.meshes()) if b_.j['materials'][m['mat']]['name']=='Heavy_Sword']; blade('w_brute','cursedk',k_,1.75,grip=.22,n=2500,size=1024)
    save('web/public/w.glb',['w_maki','w_sheath','w_guard','w_brute'])

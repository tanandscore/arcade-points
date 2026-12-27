body=[m for m in ms if m['mat'] in('Skin','Head')]; import trimesh
bt=cKDTree(np.concatenate([m['V'] for m in body])); raw={}
for x in j['nodes']:
    if 'mesh' in x and x['mesh']>=5: raw[x['mesh']]=g.acc(j['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
for k,V in raw.items():
    q=V[::7]; b0={5:.0567,6:1,7:1,8:-.0203,9:-.0203,10:.0567}.get(k,-1e-4); best=[]
    for f in np.linspace(.8,1.2,81): d,_=bt.query(q*b0*f); best.append((np.median(d),np.percentile(d,20),f))
    b=min(best); Q=V*b0*b[2]; print(ms[k]['name'][:18],'scale',round(b0*b[2],6),'f',round(b[2],3),'med',b[0].round(4),Q.min(0).round(2),Q.max(0).round(2))
SC={5:.0581,6:1.,7:1.,8:-.0221,9:-.0221,11:-1.035e-4,12:-1.0e-4,13:-1.01e-4,14:-1.01e-4}; K=[]
for k,m in enumerate(ms):
    if k==10: continue        # no blindfold: we want to see her eyes
    if k in SC:
        m['V']=raw[k]*SC[k]; m['V'][np.abs(raw[k]).sum(1)==0]=m['V'][0]; m['N']=normals(m['V'],m['I']) if SC[k]>0 else None
        if SC[k]<0: m['I']=m['I'][:,::-1].copy(); m['N']=normals(m['V'],m['I'])
    K.append(m)
if 'LOOK' in os.environ:
    sys.path.insert(0,'/home/claude/val/py'); from glbw import write; T={}
    for m in K: T.setdefault(m['mat'],tex(g,m['gm'],1024))
    for o in T.values(): o['f']=[1,1,1,1]; o['ds']=True
    write('/tmp/q_sera.glb',[('s',[dict(V=m['V'],N=m['N'],uv=m['uv'],I=m['I'],mat=m['mat']) for m in K],None)],T)
if 'LOOK' not in os.environ:
    by={m['name']:m for m in K}; cl=[m for m in K if m['mat']=='Cloths']
    for m in cl: m['V']=m['V']+m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9)*.004
    ct=cKDTree(np.concatenate([m['V'] for m in cl])); bd=cKDTree(by['Bandage_Bandages and Chains_0']['V'])
    for m in K:
        if m['mat']!='Skin': continue
        d,_=ct.query(m['V']); d2,_=bd.query(m['V']); y=m['V'][:,1]; sh=ss(.045,.012,d)*ss(1.10,1.16,y)*ss(1.47,1.42,y); m['V']=m['V']-m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9)*(sh*.022)[:,None]; hid=((d<.030)&(y>.52)&(y<1.27))|((d2<.010)); k=~hid[m['I']].all(1); print('skin',len(k),'->',k.sum()); m['I']=m['I'][k]; q,iv=np.unique(m['I'],return_inverse=True); m['I']=iv.reshape(-1,3)
        for a in('V','N','uv','W'): m[a]=m[a][q]
    K=[m for m in K if len(m['I'])]; big=dict(Hood=2048,Cloths=2048,Bandages_and_Chains=1024,Skin=1024,Head=1024,Eyes=512,Mouth=256); M={}; ms_=[]
    for m in K:
        n=m['mat']; 
        if n not in M: M[n]=tex(g,m['gm'],big[n]); M[n].update(f=[1,1,1,1],mask=False,ds=n in('Hood','Cloths','Bandages_and_Chains'))
        nn(m); W=m['W'].astype(np.float32)
        if n in('Mouth','Eyes'): W[:]=0; W[:,J('Head')]=1
        if n=='Hood':   # the cloak hangs from the shoulders, not from the arms; the short cape above it may follow them a little. Then all of it is evened out
            from scipy.sparse import coo_matrix,diags; from scipy.sparse.csgraph import connected_components
            y=m['V'][:,1]; key=np.round(m['V']*2e4).astype(np.int64); _,f_,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); T=iv[m['I']]; e_=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; N_=len(f_); A_=coo_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(N_,N_)).tocsr(); nc,lb=connected_components(A_,False); v=m['V'][f_]; print('   cloak parts',[(int((lb==c).sum()),v[lb==c].min(0).round(2).tolist(),v[lb==c].max(0).round(2).tolist()) for c in range(nc) if (lb==c).sum()>60])
            arm=[J(k) for k in JN if re.search('upperarm|lowerarm|hand|index|middle|ring|pinky|thumb',k)]; leg=[J(k) for k in JN if re.search('thigh|calf|foot|ball',k)]; long=np.array([v[lb==c][:,1].min()<.6 for c in range(nc)])[lb][iv]
            keep_=np.where(long,ss(1.10,1.27,y)*.92,ss(.98,1.12,y)*.9); W=W.copy(); lost=W[:,arm].sum(1)*(1-keep_); W[:,arm]*=keep_[:,None]; W[:,J('spine_03')]+=lost; l2=W[:,leg].sum(1); W[:,leg]=0; W[:,J('pelvis')]+=l2
            A_.data[:]=1; A_=A_+diags(np.ones(N_)*1.5); A_=diags(1/np.asarray(A_.sum(1)).ravel())@A_; Q_=np.asarray(W[f_],float)
            for _ in range(14): Q_=A_@Q_
            W=np.asarray(Q_)[iv].astype(np.float32)
        q=dict(name=m['name'],V=m['V'],N=m['N'],uv=m['uv'],I=m['I'],W=W/(W.sum(1,keepdims=True)+1e-9),mat=n,gm=m['gm']); q['face']={'Head':'head','Eyes':'eye','Mouth':'teeth'}.get(n)
        r=.30 if m['name'].startswith('Bandage') else .34 if m['name'].startswith('Chain') else .72 if n=='Hood' else .62 if m['name'].startswith('Dress') else .7 if n=='Skin' else 1
        c=len(q['I']); 
        if r<1: simp(q,r)
        ms_.append(q); print('  ',m['name'][:20],n,c,len(q['I']))
    M['Head']['x']=M['Skin']['x']=dict(skin=1); M['Head']['r']=M['Skin']['r']=.55; M['Eyes']['x']=dict(eye=1); print('tris',sum(len(m['I']) for m in ms_))
    build('sera',ms_,P,M,1.76,cloth=dict(n=12,l=4,y0=lambda N:N['pelvis'][1]+.06,pick=lambda m:m['mat']=='Hood',bl=.14)); out('sera')

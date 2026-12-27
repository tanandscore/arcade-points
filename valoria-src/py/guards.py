# the hollow guard: black plate with a torn cape (Sable), and the wolf-hooded brute (Cursed Knight)
import sys; WHO_=sys.argv[1:]; sys.argv=['x']; exec(open('/home/claude/bell/py/auto.py').read().split('def multi(')[0])
import shutil; V_='/home/claude/val/'; J=lambda n:JN.index(n)
def out(k): shutil.move(f'/home/claude/rain/web/public/c/{k}.glb',V_+f'web/public/c/{k}.glb'); print(k,os.path.getsize(V_+f'web/public/c/{k}.glb')/1e6)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))

def atlas(g,K,nm,sizes,W=2048,tint={}):
    "all surfaces of one figure on one sheet, so that he is drawn in a single go"
    names=sorted({nm(m) for m in K},key=lambda n:-sizes.get(n,256)); D=Image.new('RGB',(W,W)); N=Image.new('RGB',(W,W),(128,128,255)); R=Image.new('RGB',(W,W),(255,200,0)); k_=0; pos={}
    for n in names:
        s=sizes.get(n,256); m=next(m for m in K if nm(m)==n); t=tex(g,g.j['materials'][m['mat']],s)
        x=sum(((k_>>(2*b))&1)<<b for b in range(8))*128; y=sum(((k_>>(2*b+1))&1)<<b for b in range(8))*128; k_+=(s//128)**2; assert y+s<=W and x+s<=W,'sheet full'; f=np.array(t['f'][:3])*np.array(tint.get(n,(1,1,1))); d=t.get('d'); d=np.asarray(d.convert('RGB').resize((s,s)),float) if d is not None else np.full((s,s,3),255.); lf=np.where(f<=.0031,f*12.92,1.055*np.clip(f,1e-6,9)**(1/2.4)-.055); D.paste(Image.fromarray(np.clip(d*lf,0,255).astype(np.uint8)),(x,y))
        if t.get('n') is not None: N.paste(t['n'].resize((s,s)),(x,y))
        r=np.asarray(t['rm'].resize((s,s)),float) if t.get('rm') is not None else np.full((s,s,3),255.); r=r.copy(); r[...,1]*=t['r']; r[...,2]*=t['m']; r[...,0]=255; R.paste(Image.fromarray(np.clip(r,0,255).astype(np.uint8)),(x,y)); pos[n]=(x/W,y/W,s/W)
    for m in K:
        X,Y,s=pos[nm(m)]; u=m['uv']-np.floor(m['uv'].min(0)+1e-4); 
        if u.max()>1.02: u=m['uv']%1.0; print('  wraps',nm(m),m['uv'].min(0),m['uv'].max(0))
        m['uv']=np.clip(u,.002,.998)*s+[X,Y]
    return dict(d=D,n=N,rm=R,r=1.,m=1.,f=[1,1,1,1],mask=False,ds=True)
def join(ms,name,mat,gm):
    q=dict(name=name,mat=mat,gm=gm); off=0; I=[]
    for m in ms: I.append(m['I']+off); off+=len(m['V'])
    q['I']=np.concatenate(I)
    for k in('V','N','uv','W'): q[k]=np.concatenate([m[k] for m in ms])
    return q
def nn(m):
    if m['N'] is None: m['N']=normals(m['V'],m['I'])
    m['N']=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9)
if 'sable' in WHO_:
    g=G(V_+'glb/sable.glb'); K=list(g.meshes()); nm=lambda m:g.j['materials'][m['mat']]['name']; A=np.concatenate([m['V'] for m in K]); lo,hi=A.min(0),A.max(0); H=hi[1]-lo[1]; o0=np.array([(lo[0]+hi[0])/2,lo[1],0]); I=[];off=0
    for m in K: m['V']=(m['V']-o0)/H; nn(m); I.append(m['I']+off); off+=len(m['V'])
    S2=lambda **k:{**{a:v for a,v in k.items() if len(v)==3 and v[0]==0},**{a+s:(q*v[0],v[1],v[2]) for a,v in k.items() if v[0]!=0 for s,q in(('_l',1),('_r',-1))}}
    P=S2(pelvis=(0,.525,-.01),spine_01=(0,.60,-.01),spine_03=(0,.73,-.015),neck_01=(0,.835,-.015),Head=(0,.875,0),clavicle=(.025,.815,-.01),upperarm=(.112,.80,-.01),lowerarm=(.168,.685,-.005),hand=(.245,.575,.075),thigh=(.052,.505,.0),calf=(.075,.285,.01),foot=(.085,.07,-.015),ball=(.092,.02,.06)); P={k:np.array(v,float) for k,v in P.items()}; P['spine_02']=(P['spine_01']+P['spine_03'])/2; fingers(P)
    B0=[m for m in K if nm(m) not in('Robe','Edges','Aver')]; I=[];off=0
    for m in B0: I.append(m['I']+off);off+=len(m['V'])
    X=np.concatenate([m['V'] for m in B0]); Y,W0=heat(X,np.concatenate(I),P); arm=[J(n) for n in JN if re.search('upperarm|lowerarm|hand',n)]; leg=[J(n) for n in JN if re.search('thigh|calf|foot|ball',n)]; ms=[]
    big={'Helmet':1024,'Chest_Armor':1024,'Armor_Plates':512,'Aver':512,'Robe':512,'Arm_Plate':512,'Boots':512,'Boots_Plate':256,'Pants':256,'Gloves':256}; t_=atlas(g,K,nm,big,tint={'Robe':(1.7,1.2,1.0)}); print({m_:t_[m_] for m_ in('f','r','m')})
    for m in K:
        n=nm(m); D,q=cKDTree(Y).query(m['V'],6); w=1/(D+.002)**2; w/=w.sum(1,keepdims=True); W=(W0[q]*w[...,None]).sum(1); x,y,z=m['V'].T
        if n in('Robe','Edges','Aver','Material.003'):
            W[:]=0; t=ss(.60,.74,y); W[:,J('spine_03')]=t; W[:,J('pelvis')]=1-t
        if n=='Chest_Armor': W[:,arm+leg]=0; t=ss(.60,.72,y); W[:]=0; W[:,J('spine_03')]=t; W[:,J('spine_01')]=1-t
        if n=='Helmet': W[:]=0; W[:,J('Head')]=1
        if n=='Armor_Plates':
            k=np.abs(x)>.095; W[:]=0; sd=x>0; a=ss(.10,.125,np.abs(x))*.75
            for s,q_ in(('_l',sd),('_r',~sd)): W[q_,J('upperarm'+s)]=a[q_]; W[q_,J('clavicle'+s)]=1-a[q_]
            c=np.abs(x)<.07; W[c]=0; W[c,J('spine_03')]=1
        if n in('Pants','Boots','Boots_Plate'): W[:,arm]=0
        W/=W.sum(1,keepdims=True)+1e-9; q=dict(name=n,V=m['V'],N=m['N'],uv=m['uv'],I=m['I'],W=W.astype(np.float32),mat='S',gm={}); c=len(q['I'])
        r={'Helmet':.32,'Gloves':.35,'Boots':.4,'Pants':.6,'Tick':.35,'Cristal':.5}.get(n,.8)
        if c>700: simp(q,r)
        ms.append(q); print('  ',n,c,len(q['I']))
    robe=[m for m in ms if m['name'] in('Robe','Aver','Edges')]; rest=[m for m in ms if m not in robe]; out_=[join(rest,'body','S',{}),join(robe,'robe','S',{})]; print('tris',sum(len(m['I']) for m in out_))
    build('sable',out_,P,{'S':t_},1.86,cloth=dict(n=10,l=3,y0=lambda N:N['pelvis'][1]+.03,pick=lambda m:m['name']=='robe',bl=.12)); out('sable')
def skinned(f,mp,drop=(),only=None):
    g=G(f); j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[re.sub(r'_0*\d+$','',j['nodes'][k]['name']) for k in S['joints']]; P={}; idx=[]
    for n,m in zip(nm,ib):
        t=mp(n); t='pelvis' if n.startswith('_root') else t; idx.append(J(t) if t in JN else J('pelvis'))
        if t in JN and t not in P and not n.startswith('_root'): P[t]=np.linalg.inv(m)[:3,3]
    ms=[]; idx=np.array(idx)
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x or 'skin' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            mt=j['materials'][p['material']]; A=p['attributes']
            if mt['name'] in drop: continue
            V=g.acc(A['POSITION']).astype(float); Jn=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); W=np.zeros((len(V),len(JN)),np.float32)
            for k in range(4): np.add.at(W,(np.arange(len(V)),idx[Jn[:,k]]),w[:,k])
            I=g.acc(p['indices']).reshape(-1,3).astype(int); ms.append(dict(name=j['meshes'][x['mesh']]['name'],V=V,N=g.acc(A['NORMAL']).astype(float) if 'NORMAL' in A else normals(V,I),uv=g.acc(A['TEXCOORD_0']).astype(float),I=I,W=W/np.maximum(W.sum(1,keepdims=True),1e-6),mat=p['material'],mn=mt['name'],gm=mt))
    return g,ms,P
if 'brute' in WHO_:
    mpc=lambda n:{'spine_01':'spine_01','spine_02':'spine_01','spine_03':'spine_02','spine_04':'spine_03','spine_05':'spine_03','neck_02':'neck_01','head':'Head'}.get(n) or re.sub(r'_twist_0\d','',re.sub(r'_metacarpal','_01',n))
    g,ms,P=skinned(V_+'glb/cursedk.glb',mpc); print({k:v.round(2) for k,v in P.items() if '_0' not in k})
    P['upperarm_l']=P['upperarm_r']*[-1,1,1]; P['spine_01']=P.get('spine_01',P['pelvis']+[0,.12,0]); BD=('Eye','Hair','Dagger','Shield','Sword','Scabbared','Holder','Pouch')
    ms=[m for m in ms if not any(b in m['name'] for b in BD)]; K=ms; nm=lambda m:m['mn']; t_=atlas(g,K,nm,{'Body_Armor':1024,'Primary_Armors':1024,'Secoundary_Armors':1024,'Helmet':512,'Outfit':512,'Head':256,'Belts':256})
    for m in ms:
        nn(m); c=len(m['I'])
        if c>1200: simp(m,.62)
    M_=join(ms,'body','S',{}); print('tris',len(M_['I'])); build('brute',[M_],P,{'S':t_},2.12); out('brute')
if 'priest' in WHO_:
    mpp=lambda n:{'Hips':'pelvis','Spine02':'spine_01','Spine01':'spine_02','Spine':'spine_03','neck':'neck_01','Head':'Head'}.get(n) or next((v+('_l' if n[:4]=='Left' else '_r') for k,v in (('UpLeg','thigh'),('Leg','calf'),('Foot','foot'),('ToeBase','ball'),('Shoulder','clavicle'),('ForeArm','lowerarm'),('Arm','upperarm'),('Hand','hand')) if n.endswith(k)),'Head' if 'head' in n else 'pelvis')
    g,ms,P=skinned(V_+'glb/undeadeg.glb',mpp); print({k:v.round(1) for k,v in P.items()})
    for m in ms: nn(m); m['mat']='S'
    if 'index_01_l' not in P: fingers(P) if 0 else None
    t=tex(g,ms[0]['gm'],1024); t['d']=Image.fromarray((np.asarray(t['d'].convert('RGB'),float)*[.80,.74,.66]).astype(np.uint8)); t['ds']=False; t['mask']=False; build('priest',ms,P,{'S':t},1.96); out('priest')

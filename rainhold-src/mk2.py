from chr import *
who=sys.argv[1:]
def lap(I,n,W,it,mask=None):
    from scipy.sparse import coo_matrix
    a=np.r_[I[:,0],I[:,1],I[:,2]]; b=np.r_[I[:,1],I[:,2],I[:,0]]; A=coo_matrix((np.ones(len(a)*2),(np.r_[a,b],np.r_[b,a])),shape=(n,n)).tocsr(); A.data[:]=1; d=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(it): Wn=(A@W)/d[:,None]*.6+W*.4; W=Wn if mask is None else np.where(mask[:,None],Wn,W)
    return W
def weld(V): k=np.round(V*2e4).astype(np.int64); _,f,iv=np.unique(k,axis=0,return_index=True,return_inverse=True); return f,iv.ravel()
if 'tam' in who:
    g=G('src/cyborg.glb'); j=g.j; ms=[]
    P=dict(pelvis=(0,.97,0),spine_01=(0,1.06,-.005),spine_02=(0,1.17,-.01),spine_03=(0,1.30,-.015),neck_01=(0,1.50,-.01),Head=(0,1.585,.01),clavicle=(.025,1.455,.005),upperarm=(.165,1.45,-.015),lowerarm=(.30,1.225,-.01),hand=(.43,1.065,.125),thigh=(.095,.93,0),calf=(.135,.50,.012),foot=(.155,.088,-.02),ball=(.165,.03,.10),index_01=(.472,.992,.213),index_02=(.478,.968,.228),index_03=(.483,.940,.238),index_04_leaf=(.485,.908,.246),middle_01=(.482,.987,.193),middle_02=(.496,.960,.207),middle_03=(.499,.929,.218),middle_04_leaf=(.495,.897,.224),ring_01=(.488,.985,.170),ring_02=(.498,.957,.183),ring_03=(.500,.927,.193),ring_04_leaf=(.495,.896,.197),pinky_01=(.487,.986,.147),pinky_02=(.496,.963,.158),pinky_03=(.498,.938,.165),pinky_04_leaf=(.493,.912,.168),thumb_01=(.432,1.03,.185),thumb_02=(.428,1.005,.205),thumb_03=(.426,.985,.222),thumb_04_leaf=(.426,.953,.236))
    for k in list(P):
        if k+'_l' in Pt: x,y,z=P.pop(k); P[k+'_l']=(x,y,z); P[k+'_r']=(-x,y,z)
    P={k:np.array(v,float) for k,v in P.items()}
    def seg(b):
        if b=='pelvis': return P[b],P['spine_01']
        if b=='Head': return P[b],P[b]+[0,.16,0]
        q=dict(spine_01='spine_02',spine_02='spine_03',spine_03='neck_01',neck_01='Head').get(b); s=b[-2:]
        if q: return P[b],P[q]
        r=b[:-2]; q=dict(clavicle='upperarm',upperarm='lowerarm',lowerarm='hand',hand='middle_01',thigh='calf',calf='foot',foot='ball').get(r) or CHN.get(r)
        return (P[b],P[q+s]) if q else (P[b],P[b]+[0,0,.06])
    def dist(V,b): a,c=seg(b); d=c-a; t=np.clip((V-a)@d/(d@d),0,1); return np.linalg.norm(V-a-t[:,None]*d,axis=1)
    def env(V,I,bs,k=4,it=12,scale={}):
        f,iv=weld(V); v=V[f]; D=np.stack([dist(v,b)*scale.get(b[:-2] if b[-2:] in('_l','_r') else b,1) for b in bs],1); w=1/(D**2+4e-5)**k; w/=w.sum(1,keepdims=True)
        w=lap(iv[I],len(f),w,it); W=np.zeros((len(v),len(JN)),np.float32); W[:,[JN.index(b) for b in bs]]=w; return W[iv]
    def one(V,b): W=np.zeros((len(V),len(JN)),np.float32); W[:,JN.index(b)]=1; return W
    torso=['pelvis','spine_01','spine_02','spine_03','neck_01']; fing=[f'{f}_0{k}' for f in('index','middle','ring','pinky','thumb') for k in(1,2,3)]
    from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            if p.get('mode',4)!=4: continue
            A=p['attributes']; M=g.W[i]; V=g.acc(A['POSITION']).astype(float)@M[:3,:3].T+M[:3,3]; N=g.acc(A['NORMAL']).astype(float)@M[:3,:3].T; I=g.acc(p['indices']).reshape(-1,3).astype(int); mt=j['materials'][p['material']]; n=mt['name']; s='_l' if V[:,0].mean()>0 else '_r'
            if n in('Hair','Eyes','Teeth'): W=one(V,'Head')
            elif n=='Head':
                t=np.clip((V[:,1]-1.525)/.075,0,1); t=t*t*(3-2*t); W=one(V,'Head')*t[:,None]+one(V,'neck_01')*(1-t[:,None]); u=np.clip((1.49-V[:,1])/.05,0,1)[:,None]; W=W*(1-u)+one(V,'spine_03')*u
            elif n=='Body': # the human left hand
                W=env(V,I,['lowerarm_l','hand_l']+[f+'_l' for f in fing],5,5)
            elif n=='Aver':
                bs=torso+[b+q for b in('clavicle','upperarm','lowerarm','thigh') for q in('_l','_r')]; W=env(V,I,bs,3,14,dict(spine_01=.55,spine_02=.55,spine_03=.55,pelvis=.6,clavicle=.9,neck_01=1.1,thigh=1.2))
                h=np.clip((V[:,1]-1.50)/.06,0,1)[:,None]*(abs(V[:,0])<.15)[:,None]; W=W*(1-h)+(one(V,'neck_01')*.35+one(V,'spine_03')*.65)*h
            elif n=='Shirt_and_pants':
                bs=torso+[b+q for b in('clavicle','upperarm','thigh','calf','foot') for q in('_l','_r')]; W=env(V,I,bs,4,8,dict(spine_01=.6,spine_02=.6,spine_03=.6,pelvis=.75,neck_01=1.1,foot=1.3))
                for a,b in(('_l','_r'),('_r','_l')): # legs never borrow from the other leg
                    k=(V[:,0]>.0) if a=='_l' else (V[:,0]<=0)
                    for q in('thigh','calf','foot'):
                        c=JN.index(q+b); m=k&(V[:,1]<.86); W[m,JN.index(q+a)]+=W[m,c]; W[m,c]=0
            elif n=='Shoes':
                W=np.zeros((len(V),len(JN)),np.float32)
                for q,k in(('_l',V[:,0]>0),('_r',V[:,0]<=0)): t=np.clip((V[:,2]-.055)/.07,0,1); t=t*t*(3-2*t); u=np.clip((V[:,1]-.10)/.05,0,1)*.5; W[k,JN.index('ball'+q)]=t[k]; W[k,JN.index('calf'+q)]=(u*(1-t))[k]; W[k,JN.index('foot'+q)]=((1-u)*(1-t))[k]
            else:
                f,iv=weld(V); T=iv[I]; nc,l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(f),)*2),False); l=l[iv]; W=np.zeros((len(V),len(JN)),np.float32); bs=['upperarm_r','lowerarm_r'] if n=='Cyber_Arm' else ['hand_r']+[q+'_r' for q in fing]
                ax=P['hand_r']-P['upperarm_r']; ax/=np.linalg.norm(ax); el=P['lowerarm_r']@ax
                for c in range(nc):
                    k=l==c; v=V[k]
                    if n=='Cyber_Arm':
                        a=v@ax-el; 
                        if a.min()<-.03 and a.max()>.03: t=np.clip(a/.07+.5,0,1); W[k,JN.index('lowerarm_r')]=t; W[k,JN.index('upperarm_r')]=1-t
                        else: W[k,JN.index('lowerarm_r' if a.mean()>0 else 'upperarm_r')]=1
                    else: d=[dist(v,b).mean()+(.004 if b=='hand_r' else 0) for b in bs]; W[k,JN.index(bs[int(np.argmin(d))])]=1
            ms.append(dict(name=x.get('name',''),V=V,N=N,uv=g.acc(A['TEXCOORD_0']).astype(float),I=I,W=W/np.maximum(W.sum(1,keepdims=True),1e-6),mat=n,gm=mt,face=dict(Head='head',Eyes='eye',Teeth='teeth').get(n)))
    big={'Aver':2048,'Head':2048,'Shirt_and_pants':2048,'Eyes':512,'Hair':2048}; M={m['mat']:tex(g,m['gm'],big.get(m['mat'],1024)) for m in ms}
    M['Head']['x']=M['Body']['x']=dict(skin=1); M['Head']['e']=None; M['Head']['ef']=[0,0,0]; M['Aver']['ds']=True; M['Hair']['x']=dict(hair=1); M['Hair']['cut']=.32; M['Eyes']['x']=dict(eye=1); M['Teeth']['x']=dict(teeth=1); M['Eyes']['r']=.12; M['Eyes']['rm']=None; M['Eyes']['m']=0
    for m in ms:
        if m['mat']=='Shoes': simp(m,.45)
        if m['mat']=='Hair': simp(m,.75)
    build('tam',ms,P,M,1.76,cloth=dict(n=14,l=4,y0=lambda N:N['pelvis'][1]+.06,pick=lambda m:m['mat']=='Aver',bl=.16))
if 'ilse' in who:
    src,B=pickle.load(open('w/suz.pkl','rb')); Z=np.array([[1,0,0],[0,0,1],[0,-1,0]],float) # blender -> y up
    def mp(n):
        n0=n; n=re.sub(r'_twist_0\d','',n); n=re.sub(r'_metacarpal','',n) if 0 else n
        if 'metacarpal' in n: return 'hand'+n[-2:]
        n=dict(spine_01='spine_01',spine_02='spine_01',spine_03='spine_02',spine_04='spine_03',spine_05='spine_03',neck_02='neck_01',head='Head').get(n,n); return n if n in JN else 'pelvis'
    rest={n:a for n,(a,b) in B.items()}; pose={n:b for n,(a,b) in B.items()}; P={}
    for n in JN:
        q=dict(Head='head',spine_02='spine_03',spine_03='spine_05').get(n,n)
        if q in rest: P[n]=Z@rest[q][:3,3]
    P['spine_01']=Z@rest['spine_01'][:3,3]
    ref=[]; refB=[]; RB={n:pose[n]@np.linalg.inv(rest[n]) for n in rest}
    for o in src:
        if o['W'] is None: continue
        gi=[n if n in RB else 'pelvis' for n in o['gn']]; W=o['W']/np.maximum(o['W'].sum(1,keepdims=True),1e-6); o['W']=W; T=np.einsum('vg,gab->vab',W,np.stack([RB[n] for n in gi])); H=np.c_[o['V'],np.ones(len(o['V']))]
        if o['name'] in('Body','Short','Top Aver'): F=np.zeros((len(W),len(JN)),np.float32); [F.__setitem__((slice(None),JN.index(mp(n))),F[:,JN.index(mp(n))]+W[:,k]) for k,n in enumerate(gi)]; ref.append((np.einsum('vab,vb->va',T,H)[:,:3],T,F))
    RV=np.concatenate([r[0] for r in ref]); RT=np.concatenate([r[1] for r in ref]); RF=np.concatenate([r[2] for r in ref]); kd=cKDTree(RV); ms=[]; mats={}
    from collections import OrderedDict
    for o in src:
        if o['name']=='Staff Close': continue
        if o['W'] is not None: F=np.zeros((len(o['V']),len(JN)),np.float32); [F.__setitem__((slice(None),JN.index(mp(n))),F[:,JN.index(mp(n))]+o['W'][:,k]) for k,n in enumerate(o['gn'])]; V=o['V']; Rn=None
        else:
            d,i=kd.query(o['V'],24); w=1/(d+.01)**2; w/=w.sum(1,keepdims=True); T=(RT[i]*w[...,None,None]).sum(1).reshape(len(V:=o['V']),16); F=(RF[i]*w[...,None]).sum(1); I0=o['lv'][o['I']]; T=lap(I0,len(V),T,25).reshape(-1,4,4); F=lap(I0,len(V),F,25); Ti=np.linalg.inv(T); V=np.einsum('vab,vb->va',Ti,np.c_[V,np.ones(len(V))])[:,:3]; Rn=Ti[:,:3,:3]
        lv=o['lv']; N=o['N']; 
        if Rn is not None: N=np.einsum('vab,vb->va',Rn[lv],N); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        for k,mn in enumerate(o['mats']):
            I=o['I'][o['mi']==k] if len(o['mats'])>1 else o['I']
            if not len(I): continue
            key=np.c_[lv[I.ravel()],np.round(o['uv'][I.ravel()]*8192),np.round(N[I.ravel()]*60)]; _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); c=I.ravel()[f]; ms.append(dict(name=o['name'],V=V[lv[c]]@Z.T,N=N[c]@Z.T,uv=np.c_[o['uv'][c][:,0],1-o['uv'][c][:,1]],I=iv.reshape(-1,3),W=F[lv[c]]/np.maximum(F[lv[c]].sum(1,keepdims=True),1e-6),mat=mn,face=dict(Head='head',Eye='eye',Teeth='teeth').get(mn)))
    T='src/suz/textures/'; op=lambda f,s,m='RGB':Image.open(T+f).convert(m).resize((s,s),3)
    orm=Image.merge('RGB',(Image.new('L',(1024,1024),255),op('Outfit_Roughness.1001.png',1024,'L'),op('Outfit_Metallic.1001.png',1024,'L')))
    M=dict(Body=dict(d=op('Body_Basecolor.png',2048),n=op('Body_Normal.png',1024),r=.5,m=0,x=dict(skin=1)),Head=dict(d=op('Face_Basecolor.png',2048),n=op('Face_Normal.png',2048),r=.48,m=0,x=dict(skin=1)),Outfit=dict(d=op('Outfit_BaseColor.1001.png',2048),n=op('Outfit_Normal.1001.png',2048),rm=orm,r=1,m=1,ds=True),Hair=dict(d=op('hair.png',2048,'RGBA'),r=.5,m=0,mask=True,ds=True,cut=.3,x=dict(hair=1)),Eye=dict(d=op('Eye_BaseColor.tga.png',512),r=.10,m=0,x=dict(eye=1)),Teeth=dict(d=op('Teeth_Base_Color.png',512),r=.3,m=0,x=dict(teeth=1)))
    print(set(m['mat'] for m in ms)); build('ilse',ms,P,M,1.68,cloth=dict(n=12,l=4,y0=lambda N:N['pelvis'][1]-.02,pick=lambda m:m['name'] in('Skirt','tera'),bl=.12))
    o=next(o for o in src if o['name']=='Staff Close'); V=o['V']; c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2]; v=(V-c)@u.T; L=np.ptp(v[:,0]); s=1.75/L; N=o['N']@u.T; I=o['I'].ravel(); key=np.c_[o['lv'][I],np.round(o['uv'][I]*8192),np.round(N[I]*60)]; _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); q=I[f]; X=np.stack([v[:,1],v[:,0],-v[:,2]],1)*s if np.linalg.det(u)>0 else np.stack([v[:,1],v[:,0],v[:,2]],1)*s; NN=np.stack([N[:,1],N[:,0],-N[:,2]],1) if np.linalg.det(u)>0 else np.stack([N[:,1],N[:,0],N[:,2]],1)
    np.savez('w/staff.npz',V=X[o['lv'][q]],N=NN[q],uv=o['uv'][q],I=iv.reshape(-1,3)); [op(f'Staff_{a}.1001.png',512).save(f'web/public/t/staff_{b}.webp',quality=85) for a,b in(('BaseColor','d'),('Normal','n'),('Roughness','r'))]; print('staff',L,X.min(0),X.max(0),o['mats'])

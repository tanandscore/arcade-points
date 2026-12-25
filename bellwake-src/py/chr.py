import sys,re,json,struct,io,pickle,numpy as np; sys.path.insert(0,'/home/claude/rain')
from gl import G
from PIL import Image
from scipy.spatial import cKDTree
UA=G('src/UAL1_Standard.glb'); sk=UA.j['skins'][0]; UN=[UA.j['nodes'][k]['name'] for k in sk['joints']]; UW={n:UA.W[k] for n,k in zip(UN,sk['joints'])}
Rt={n:(lambda r:r/np.linalg.norm(r,axis=0))(m[:3,:3]) for n,m in UW.items()}; Pt={n:m[:3,3] for n,m in UW.items()}; PAR={}
for n,k in zip(UN,sk['joints']):
    p=UA.par[k]; PAR[n]=UA.j['nodes'][p]['name'] if p in sk['joints'] else None
JN=[n for n in UN if 'leaf' not in n and n!='root']
CHN={'thigh':'calf','calf':'foot','upperarm':'lowerarm','lowerarm':'hand','hand':'middle_01'}
for f in('index','middle','ring','pinky','thumb'): CHN[f+'_01']=f+'_02'; CHN[f+'_02']=f+'_03'; CHN[f+'_03']=f+'_04_leaf'
def arc(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=a@b; v=np.cross(a,b); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c) if c>-.9999 else np.diag([-1.,-1,1])
def axrot(ax,t): ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def cc(n):
    n=re.sub(r'_0*\d+$','',n).replace('CC_Base_',''); s={'L':'_l','R':'_r'}.get(n[:1] if n[1:2]=='_' else '',''); b=n[2:] if s else n
    for k,v in dict(Hip='pelvis',Pelvis='pelvis',Waist='spine_01',Spine01='spine_02',Spine02='spine_03',NeckTwist='neck_01',RibsTwist='spine_03',Breast='spine_03',ThighTwist='thigh',Thigh='thigh',CalfTwist='calf',KneeShare='calf',Calf='calf',ToeBase='ball',Foot='foot',Clavicle='clavicle',UpperarmTwist='upperarm',Upperarm='upperarm',ForearmTwist='lowerarm',Forearm='lowerarm',ElbowShare='lowerarm',Hand='hand').items():
        if b.startswith(k): return v+(s if v+'_l' in JN else '')
    if 'Toe' in b: return 'ball'+s
    for k,v in dict(Index='index',Mid='middle',Ring='ring',Pinky='pinky',Thumb='thumb').items():
        if b.startswith(k): return f'{v}_0{b[len(k)]}{s}'
    if 'BoneRoot' in b or b.startswith('_root'): return 'pelvis'
    return 'Head'
SEL=[(0,),(1,),(2,),(3,),(5,),(6,),(7,),(16,17),(18,19),(8,9,10,11),(12,13,14,15),(66,67)]  # open, mbp, fv, oh, wide, ch, lips open, blink, squint, brows up, brows down, smile
def fromglb(f,drop=(),donor=None):
    g=G(f); j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[j['nodes'][k]['name'] for k in S['joints']]; P={}
    raw={re.sub(r'_0*\d+$','',n).replace('CC_Base_',''):np.linalg.inv(m)[:3,3] for n,m in zip(nm,ib) if abs(m-np.eye(4)).sum()>1e-3}
    src=dict(pelvis=['Pelvis','Hip'],spine_01=['Waist'],spine_02=['Spine01'],spine_03=['Spine02'],neck_01=['NeckTwist01'],Head=['Head'])
    for s,q in(('l','L_'),('r','R_')):
        src.update({f'thigh_{s}':[q+'Thigh',q+'ThighTwist01'],f'calf_{s}':[q+'Calf',q+'CalfTwist01',q+'KneeShareBone'],f'foot_{s}':[q+'Foot'],f'ball_{s}':[q+'ToeBase',q+'ToeBaseShareBone'],f'clavicle_{s}':[q+'Clavicle'],f'upperarm_{s}':[q+'Upperarm',q+'UpperarmTwist01'],f'lowerarm_{s}':[q+'Forearm',q+'ForearmTwist01',q+'ElbowShareBone'],f'hand_{s}':[q+'Hand']})
        for a,b in dict(index='Index',middle='Mid',ring='Ring',pinky='Pinky',thumb='Thumb').items():
            for k in(1,2,3): src[f'{a}_0{k}_{s}']=[f'{q}{b}{k}']
    for t,c in src.items():
        for k in c:
            if k in raw: P[t]=raw[k]; break
    if 'JawRoot' in raw: P['jaw']=raw['JawRoot']
    ms=[]
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            mt=j['materials'][p['material']]
            if p.get('mode',4)!=4 or mt['name'] in drop: continue
            A=p['attributes']; V=g.acc(A['POSITION']).astype(float); J=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); W=np.zeros((len(V),len(JN)),np.float32)
            mp=np.array([JN.index(cc(n)) for n in nm])
            for k in range(4): np.add.at(W,(np.arange(len(V)),mp[J[:,k]]),w[:,k])
            ji=np.array([bool(re.search('JawRoot|Teeth02|Tongue',n)) for n in nm]); jw=(ji[J]*w).sum(1).astype(np.float32) if re.search('Skin_Head|Teeth|Tongue|Beard',mt['name']) else None; tg=p.get('targets',[]); D=None
            if len(tg)>=148 and jw is not None and 'Teeth' not in mt['name']: D=np.stack([sum(g.acc(tg[q]['POSITION']).astype(float) for q in c) for c in SEL])
            elif donor is not None and mt['name']=='Std_Skin_Head': D=donor(V)
            ms.append(dict(jw=jw,D=D,name=x.get('name',''),V=V,N=g.acc(A['NORMAL']).astype(float),uv=g.acc(A['TEXCOORD_0']).astype(float),I=g.acc(p['indices']).reshape(-1,3).astype(int),W=W/np.maximum(W.sum(1,keepdims=True),1e-6),mat=mt['name'],gm=mt))
    return g,ms,P
def tex(g,gm,size,nsize=None,tint=None,rough=None,metal=None):
    p=dict(gm.get('pbrMetallicRoughness',{})); sg=gm.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness')
    if sg:
        p={k:v for k,v in p.items() if 'Texture' not in k}; p['baseColorFactor']=sg.get('diffuseFactor',[1,1,1,1]); p['metallicFactor']=0.; p['roughnessFactor']=.75
        if 'diffuseTexture' in sg: p['baseColorTexture']=sg['diffuseTexture']
    f=lambda k:g.img(p[k]['index']) if k in p else None; b=f('baseColorTexture'); fc=np.array(p.get('baseColorFactor',[1,1,1,1]),float); o={}
    if b is not None:
        b=b.convert('RGBA' if gm.get('alphaMode') in('MASK','BLEND') and tint!='opaque' else 'RGB').resize((size,)*2,3); o['d']=b
    o['f']=fc.tolist(); o['r']=rough if rough is not None else p.get('roughnessFactor',1.); o['m']=metal if metal is not None else p.get('metallicFactor',1.)
    m=f('metallicRoughnessTexture'); o['rm']=m.convert('RGB').resize((min(size,1024),)*2,3) if m is not None else None
    o['n']=g.img(gm['normalTexture']['index']).convert('RGB').resize((nsize or size,)*2,3) if 'normalTexture' in gm else None
    e=gm.get('emissiveTexture'); o['e']=g.img(e['index']).convert('RGB').resize((min(size,1024),)*2,3) if e else None; o['ef']=gm.get('emissiveFactor',[0,0,0]); o['mask']='d' in o and o['d'].mode=='RGBA'; o['ds']=gm.get('doubleSided',False) or o['mask']; return o
def simp(m,ratio):
    import meshoptimizer as mo,ctypes as C; from meshoptimizer import simplifier as SM; z=C.c_size_t; u=C.POINTER(C.c_uint); f=C.POINTER(C.c_float); SM.lib.meshopt_simplifyWithAttributes.argtypes=[u,u,z,f,z,z,f,z,f,z,C.POINTER(C.c_ubyte),z,C.c_float,C.c_uint,f]; SM.lib.meshopt_simplifyWithAttributes.restype=z
    I=m['I'].astype(np.uint32).ravel().copy(); V=m['V'].astype(np.float32); d=np.zeros_like(I); at=np.c_[m['N'],m['uv']*2].astype(np.float32)
    err=np.zeros(1,np.float32); n=mo.simplify_with_attributes(d,I,V,np.ascontiguousarray(at),np.array([.4,.4,.4,.6,.6],np.float32),target_index_count=int(len(I)*ratio)//3*3,target_error=.03,result_error=err); I=d[:n].reshape(-1,3); u,iv=np.unique(I,return_inverse=True); m.update(V=m['V'][u],N=m['N'][u],uv=m['uv'][u],W=m['W'][u],I=iv.reshape(-1,3).astype(int)); return m
def face(ms):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra,connected_components
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    ev=np.concatenate([m['V'] for m in ms if m.get('face')=='eye']); E=[]
    for s in(1,-1): v=ev[ev[:,0]*s>0]; lo,hi=v.min(0),v.max(0); E.append([*((lo+hi)/2),(hi[1]-lo[1])/2])
    R=E[0][3]; h=next(m for m in ms if m.get('face')=='head'); V=h['V']
    if h.get('jw') is not None:
        for m in ms:
            if m.get('face')=='eye': m['F']=np.tile([0,0,0,1.],(len(m['V']),1))
            elif m.get('jw') is not None: m['F']=np.c_[m['jw'],np.zeros((len(m['V']),3))]
        ey=(E[0][1]+E[1][1])/2; return dict(eyes=[[round(float(x),4) for x in e] for e in E],mouth=[0,0],hinge=[0,0],morph=1)
    k=np.round(V*2e5).astype(np.int64); _,f,iv=np.unique(k,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); v=V[f]; T=iv[h['I']]; a=np.r_[T[:,0],T[:,1],T[:,2]]; b=np.r_[T[:,1],T[:,2],T[:,0]]; g=coo_matrix((np.linalg.norm(v[a]-v[b],axis=1)+1e-7,(a,b)),shape=(len(v),)*2).tocsr()
    ey=(E[0][1]+E[1][1])/2; fr=(abs(v[:,0])<.012)&(v[:,1]<ey-.01)&(v[:,1]>ey-.13); nose=np.where(fr)[0][np.argmax(v[fr][:,2])]; zc=v[nose][2]
    lowf=np.where((abs(v[:,0])<.012)&(v[:,2]>zc-.055)&(v[:,1]<v[nose][1]-.05)&(v[:,1]>v[nose][1]-.10)&(v[:,2]>.055))[0]; chin=lowf[np.argmin(v[lowf][:,1])]; D=dijkstra(g,False,[nose,chin]); D[~np.isfinite(D)]=9
    # the mouth line sits where the way from the nose and the way from the chin are equally long
    near=np.argmin(np.linalg.norm(v-(v[nose]*.45+v[chin]*.55+[0,0,0]),axis=1)); r=D[0]/(D[0]+D[1]); 
    seam=np.where((abs(v[:,0])<.006)&(v[:,2]>zc-.045)&(v[:,1]<v[nose][1]-.008)&(v[:,1]>v[chin][1]+.012))[0]; o=seam[np.argsort(v[seam][:,1])]; rr=r[o]; y=v[o][:,1]; j=np.argmax(np.abs(np.diff(rr))); my=(y[j]+y[j+1])/2; mid=(rr[j]+rr[j+1])/2; print('  mouth',my.round(4),'jump',abs(rr[j+1]-rr[j]).round(3),'nose',v[nose].round(3),'chin',v[chin].round(3))
    jaw=ss(mid-.03,mid+.10,r)*ss(zc-.115,zc-.05,v[:,2])*ss(v[chin][1]-.035,v[chin][1]-.008,v[:,1]); jaw=np.where(v[:,1]>my+h.get('bias',.004)+.35*np.maximum(0,abs(v[:,0])-.02),jaw*0,jaw)
    lip=np.exp(-((v[:,1]-my)/.013)**2)*np.exp(-(v[:,0]/.034)**2)*ss(zc-.06,zc-.04,v[:,2]); U=np.zeros(len(v));Lw=np.zeros(len(v))
    for e in E:
        c=np.array(e[:3]); p=lambda d:np.argmin(np.linalg.norm(v-(c+d),axis=1)+(v[:,2]<c[2])*1); br,ck=p(np.array([0,1.75*R,1.2*R])),p(np.array([0,-1.75*R,1.0*R])); d=dijkstra(g,False,[br,ck]); d[~np.isfinite(d)]=9; q=d[1]/(d[0]+d[1]); dx=np.hypot((v[:,0]-c[0])/1.35,v[:,1]-c[1]); w=(1-ss(1.15*R,1.75*R,dx))*(v[:,2]>c[2]-.4*R); U=np.maximum(U,ss(.40,.56,q)*w); Lw=np.maximum(Lw,(1-ss(.44,.60,q))*w)
    F=np.c_[jaw,U,Lw,lip][iv]; h['F']=F
    for m in ms:
        if m.get('face')=='eye': m['F']=np.tile([0,0,0,1.],(len(m['V']),1))
        if m.get('face')=='teeth':
            n=len(m['V']); T=m['I']; k=np.round(m['V']*2e5).astype(np.int64); _,iv2=np.unique(k,axis=0,return_inverse=True); iv2=iv2.ravel(); nc,l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[iv2[T[:,0]],iv2[T[:,1]]],np.r_[iv2[T[:,1]],iv2[T[:,2]]])),shape=(iv2.max()+1,)*2),False); l=l[iv2]; F=np.zeros((n,4)); print('  teeth',nc,[m['V'][l==c].mean(0).round(3).tolist() for c in range(min(nc,6))])
            for c in range(nc): F[l==c,0]=1. if m['V'][l==c][:,1].mean()<my-.001 else 0
            if m.get('low') is not None: F[:,0]=1. if m['low'] else 0
            m['F']=F
    return dict(eyes=[[round(float(x),4) for x in e] for e in E],mouth=[round(float(my),4),round(float(zc),4)],hinge=[round(float(ey-.035),4),round(float(zc-.095),4)])
def build(name,ms,P,mats,height=1.75,cloth=None,lift=0.,quality=84):
    P={k:np.array(v,float) for k,v in P.items()}
    # upright, facing +z, metres
    up=P['Head']-P['pelvis']; up/=np.linalg.norm(up); lf=P['thigh_l']-P['thigh_r']; lf-=up*(lf@up); lf/=np.linalg.norm(lf); R=np.stack([lf,up,np.cross(lf,up)]); 
    for m in ms:
        m['V']=m['V']@R.T; m['N']=m['N']@R.T
        if m.get('D') is not None: m['D']=m['D']@R.T
    P={k:R@v for k,v in P.items()}; al=np.concatenate([m['V'] for m in ms]); lo,hi=al.min(0),al.max(0); s=height/(hi[1]-lo[1]); c=np.array([P['pelvis'][0],lo[1],P['pelvis'][2]])
    for m in ms:
        m['V']=(m['V']-c)*s
        if m.get('D') is not None: m['D']=m['D']*s
    P={k:(v-c)*s for k,v in P.items()}
    hasp='pinky_01_l' in P
    for sd in 'lr':
        for f in('index','middle','ring','pinky','thumb'):
            for k in(1,2,3):
                n=f'{f}_0{k}_{sd}'
                if n not in P: b=P.get(f'{f}_0{k-1}_{sd}',P[f'hand_{sd}']); d=P[f'hand_{sd}']-P[f'lowerarm_{sd}']; P[n]=b+d/np.linalg.norm(d)*(.09 if k==1 else .035)
            n3=P[f'{f}_03_{sd}']; P[f'{f}_04_leaf_{sd}']=n3+(n3-P[f'{f}_02_{sd}'])*.9
        if f'ball_{sd}' not in P: P[f'ball_{sd}']=P[f'foot_{sd}']+np.array([0,-P[f'foot_{sd}'][1]*.8,.14])
    P.setdefault('spine_01',P['pelvis']*.75+P['neck_01']*.25)
    Q={n:np.eye(3) for n in JN}; N={}
    for n in JN:
        pa=PAR[n]; 
        while pa and pa not in JN: pa=PAR[pa]
        N[n]=P[n] if pa is None else N[pa]+Q[pa]@(P[n]-P[pa])
        b=n[:-2]
        if b in CHN: 
            ch=CHN[b]+n[-2:]; src=Q[pa]@(P[ch]-P[n]) if pa else P[ch]-P[n]; tgt=Pt[ch]-Pt[n]; Q[n]=arc(src,tgt)@(Q[pa] if pa else np.eye(3))
            if b=='hand':
                s_=n[-2:]; ax=tgt/np.linalg.norm(tgt); o=lambda v:(lambda q:q/np.linalg.norm(q))(v-ax*(v@ax)); a=o(Q[n]@(P['index_01'+s_]-P['pinky_01'+s_])); t=o(Pt['index_01'+s_]-Pt['pinky_01'+s_]); th=np.arctan2(np.cross(a,t)@ax,a@t) if hasp else 0.; print('  hand roll',n,round(np.degrees(th),1)); Q[n]=axrot(ax,th)@Q[n]
        elif b in('foot','ball') : Q[n]=np.eye(3)
        elif pa: Q[n]=np.eye(3) if b not in('clavicle',) else np.eye(3)
    dy=min(N['foot_l'][1]-P['foot_l'][1],N['foot_r'][1]-P['foot_r'][1]); 
    for n in N: N[n]=N[n]-np.array([0,dy-lift,0])
    # move the skin over to the new resting pose
    QQ=np.stack([Q[n] for n in JN]); PP=np.stack([P[n] for n in JN]); NN=np.stack([N[n] for n in JN])
    for m in ms: m['V0']=m['V'].copy()
    for m in ms:
        A=np.einsum('vj,jab->vab',m['W'],QQ); B=m['W']@(NN-np.einsum('jab,jb->ja',QQ,PP)); m['V']=np.einsum('vab,vb->va',A,m['V'])+B; m['N']=np.einsum('vab,vb->va',A,m['N']); m['N']/=np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9
    for m in ms:  # slivers that the new pose tears open
        I=m['I']; e0=np.max([np.linalg.norm(m['V0'][I[:,k]]-m['V0'][I[:,(k+1)%3]],axis=1) for k in range(3)],0); e1=np.max([np.linalg.norm(m['V'][I[:,k]]-m['V'][I[:,(k+1)%3]],axis=1) for k in range(3)],0); bad=(e1>.09)&(e1>e0*3.2); m['I']=I[~bad]; del m['V0']
        if bad.any(): print('  slivers',m['name'],int(bad.sum()))
    fc=face(ms) if any(m.get('face') for m in ms) else None
    if fc and fc.get('morph'): h=P['jaw']+N['Head']-P['Head']; fc['hinge']=[round(float(h[1]),4),round(float(h[2]),4)]; print('  true jaw, hinge',fc['hinge'])
    bones=[(n,None if n=='pelvis' else next(p for p in [PAR[n],PAR.get(PAR[n])] if p in JN),Rt[n],N[n]) for n in JN]; extra={'face':fc} if fc else {}
    if cloth:
        nc,nl=cloth['n'],cloth['l']; y0=cloth['y0'](N); sel=[m for m in ms if cloth['pick'](m)]; al=np.concatenate([m['V'] for m in sel]); al=al[al[:,1]<y0]; y1=al[:,1].min()+.01; ctr=N['pelvis'][[0,2]]; ys=np.linspace(y0,y1,nl+1); ang=lambda v:np.arctan2(v[:,0]-ctr[0],v[:,2]-ctr[1]); aa=ang(al); base=len(bones); J=np.zeros((nc,nl+1,3))
        for i in range(nc):
            a=-np.pi+(i+.5)*2*np.pi/nc
            for k in range(nl+1):
                near=(abs((aa-a+np.pi)%(2*np.pi)-np.pi)<np.pi/nc*1.3)&(abs(al[:,1]-ys[k])<.09); r=np.median(np.hypot(al[near,0]-ctr[0],al[near,2]-ctr[1])) if near.sum()>3 else (np.linalg.norm(J[i,k-1][[0,2]]-ctr) if k else .17); J[i,k]=[ctr[0]+np.sin(a)*r,ys[k],ctr[1]+np.cos(a)*r]
            for k in range(nl): bones.append((f'c{i}_{k}','pelvis' if k==0 else f'c{i}_{k-1}',np.eye(3),J[i,k]))
        extra['cloth']=dict(n=nc,l=nl,tip=[J[i,nl].round(4).tolist() for i in range(nc)])
        for m in ms:
            W=np.zeros((len(m['V']),len(bones)),np.float32); W[:,:len(JN)]=m['W']
            if m in sel:
                v=m['V']; t=np.clip((y0-v[:,1])/cloth.get('bl',.12),0,1); t=t*t*(3-2*t); arm=m['W'][:,[k for k,n in enumerate(JN) if re.match('(clav|upper|lower|hand|index|middle|ring|pinky|thumb)',n)]].sum(1); t*=1-np.clip(arm*2,0,1); a=(ang(v)+np.pi)/(2*np.pi)*nc-.5; i0=np.floor(a).astype(int); fa=a-i0; h=np.clip((y0-v[:,1])/(y0-y1)*nl-.5,0,nl-1); k0=np.minimum(h.astype(int),nl-1); fk=h-k0; k1=np.minimum(k0+1,nl-1); W[:,:len(JN)]*=(1-t)[:,None]
                for di,wi in((0,1-fa),(1,fa)):
                    for k,wk in((k0,1-fk),(k1,fk)): np.add.at(W,(np.arange(len(v)),base+((i0+di)%nc)*nl+k),t*wi*wk)
            m['W']=W
    # ---- write
    BN=[b[0] for b in bones]; bi={n:i for i,n in enumerate(BN)}; buf=bytearray(); bv=[]; ac=[]
    def view(b,tg=None):
        while len(buf)%4: buf.append(0)
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),**({'target':tg} if tg else {}))); buf.extend(b); return len(bv)-1
    def acc(a,ct,ty,tg=None,nz=False,mm=False):
        a=np.ascontiguousarray(a); ac.append(dict(bufferView=view(a.tobytes(),tg),componentType=ct,count=len(a),type=ty,**({'normalized':True} if nz else {}),**({'min':a.min(0).tolist(),'max':a.max(0).tolist()} if mm else {}))); return len(ac)-1
    imgs=[]; texs=[]; mj=[]; mid={}
    def im(i,q=quality,lossless=False):
        b=io.BytesIO(); i.save(b,'WEBP',quality=q,method=5); imgs.append(dict(bufferView=view(b.getvalue()),mimeType='image/webp')); texs.append(dict(extensions=dict(EXT_texture_webp=dict(source=len(imgs)-1)))); return dict(index=len(texs)-1)
    for k,o in mats.items():
        if k not in {m['mat'] for m in ms}: continue
        p=dict(baseColorFactor=o.get('f',[1,1,1,1]),roughnessFactor=float(o['r']),metallicFactor=float(o['m']))
        if o.get('d') is not None: p['baseColorTexture']=im(o['d'],90 if 'ead' in k or 'ace' in k else quality)
        if o.get('rm') is not None: p['metallicRoughnessTexture']=im(o['rm'],80)
        q=dict(name=k,pbrMetallicRoughness=p,doubleSided=bool(o.get('ds')))
        if o.get('n') is not None: q['normalTexture']=im(o['n'],88)
        if o.get('e') is not None: q['emissiveTexture']=im(o['e'],80); q['emissiveFactor']=[1,1,1]
        elif any(o.get('ef',[0])): q['emissiveFactor']=[min(1,x) for x in o['ef']]
        if o.get('mask'): q['alphaMode']='MASK'; q['alphaCutoff']=o.get('cut',.4)
        if o.get('x'): q['extras']=o['x']
        mid[k]=len(mj); mj.append(q)
    prims=[]; tot=0
    for mt in mid:
        g=[m for m in ms if m['mat']==mt]; off=0; I=[]
        for m in g: I.append(m['I']+off); off+=len(m['V'])
        cat=lambda k:np.concatenate([m[k] for m in g]); V,Nn,uv,W,I=cat('V'),cat('N'),cat('uv'),cat('W'),np.concatenate(I); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True)+1e-9; wi=np.floor(w*255+.5).astype(int); wi[:,0]+=255-wi.sum(1); tot+=len(I)
        Nb=np.zeros((len(V),4),np.int8); Nb[:,:3]=np.round(np.clip(Nn,-1,1)*127)
        prims.append(dict(attributes=dict(POSITION=acc(V.astype(np.float32),5126,'VEC3',34962,mm=True),NORMAL=len(ac),TEXCOORD_0=0,JOINTS_0=0,WEIGHTS_0=0),material=mid[mt])); a=prims[-1]['attributes']
        bvN=view(Nb.tobytes(),34962); bv[bvN]['byteStride']=4; ac.append(dict(bufferView=bvN,componentType=5120,normalized=True,count=len(V),type='VEC3')); a['NORMAL']=len(ac)-1
        a['TEXCOORD_0']=acc(uv.astype(np.float32),5126,'VEC2',34962); a['JOINTS_0']=acc(o.astype(np.uint8),5121,'VEC4',34962); a['WEIGHTS_0']=acc(wi.astype(np.uint8),5121,'VEC4',34962,nz=True); prims[-1]['indices']=acc(I.astype(np.uint32).ravel(),5125,'SCALAR',34963)
        if any(m.get('D') is not None for m in g):
            DD=np.concatenate([m['D'] if m.get('D') is not None else np.zeros((len(SEL),len(m['V']),3)) for m in g],1); prims[-1]['targets']=[dict(POSITION=acc(d.astype(np.float32),5126,'VEC3',mm=True)) for d in DD]
        if any(m.get('F') is not None for m in g): a['_FACE']=acc(np.round(np.concatenate([m['F'] if m.get('F') is not None else np.zeros((len(m['V']),4)) for m in g])*255).astype(np.uint8),5121,'VEC4',34962,nz=True)
    nodes=[]; WM=[]
    for n,p,r,t in bones:
        M=np.eye(4); M[:3,:3]=r; M[:3,3]=t; WM.append(M)
    from scipy.spatial.transform import Rotation as RR
    for i,(n,p,r,t) in enumerate(bones):
        L=WM[i] if p is None else np.linalg.inv(WM[bi[p]])@WM[i]; nodes.append(dict(name=n,translation=L[:3,3].round(6).tolist(),rotation=RR.from_matrix(L[:3,:3]).as_quat().round(7).tolist(),children=[k for k,b in enumerate(bones) if b[1]==n]))
        if not nodes[-1]['children']: del nodes[-1]['children']
    ibm=acc(np.stack([np.linalg.inv(M).T for M in WM]).astype(np.float32).reshape(-1,16),5126,'MAT4'); nodes.append(dict(name=name,mesh=0,skin=0)); nodes.append(dict(name='rig',children=[0,len(nodes)-1],extras=dict(ph=float(N['pelvis'][1]/Pt['pelvis'][1]),**extra)))
    j=dict(asset=dict(version='2.0'),extensionsUsed=['EXT_texture_webp','KHR_mesh_quantization'],extensionsRequired=['EXT_texture_webp','KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[len(nodes)-1])],nodes=nodes,meshes=[dict(name=name,primitives=prims)],skins=[dict(joints=list(range(len(bones))),inverseBindMatrices=ibm,skeleton=0)],materials=mj,textures=texs,images=imgs,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(buf))])
    js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); 
    while len(buf)%4: buf.append(0)
    import os; os.makedirs('web/public/c',exist_ok=True); open(f'web/public/c/{name}.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+bytes(buf)); print(name,'tris',tot,'MB',round(len(buf)/1e6,1),'height',max(m['V'][:,1].max() for m in ms).round(2),'feet',min(m['V'][:,1].min() for m in ms).round(3),'ph',round(N['pelvis'][1]/Pt['pelvis'][1],3))
    return ms,N

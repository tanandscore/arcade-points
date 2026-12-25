# brings each downloaded person onto one shared skeleton, so that every movement fits everybody
import sys,os; os.chdir('/home/claude/rain'); sys.path[:0]=['/home/claude/bell/py','/home/claude/rain']
from chr import *; import chr as CH
from PIL import ImageFilter
B='/home/claude/bell/'; who=sys.argv[1:]
KN=sorted(JN+['spine_04','spine_05','neck_02','head'],key=lambda t:-len(t))
def UE(n):  # Unreal-style names
    n=re.sub(r'_twist_0\d','',n)
    if 'metacarpal' in n: return 'hand_l' if re.search(r'_l(_|$)',n) else 'hand_r'
    for k in KN:
        if n==k or n.startswith(k+'_'): return dict(spine_04='spine_03',spine_05='spine_03',neck_02='neck_01',head='Head').get(k,k)
    return None
def MXN(n):  # Mixamo-style names
    n=re.sub(r'_0*\d+$','',n); n=re.sub(r'^.*(mixamorig\d*[:_]?|Character1_)','',n); s='_l' if n.startswith('Left') else '_r' if n.startswith('Right') else ''; q=n.replace('Left','').replace('Right','')
    if n=='1': return 'pelvis'
    t=dict(Hips='pelvis',Spine='spine_01',Spine1='spine_02',Spine2='spine_03',Neck='neck_01',Head='Head',Shoulder='clavicle',Arm='upperarm',ForeArm='lowerarm',Hand='hand',UpLeg='thigh',Leg='calf',Foot='foot',ToeBase='ball').get(q)
    if t: return t+s
    m=re.match(r'Hand(Thumb|Index|Middle|Ring|Pinky)([123])$',q); return f"{m[1].lower()}_0{m[2]}{s}" if m else None
def bones(g,mp,skin=0):
    j=g.j; S=j['skins'][skin]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[j['nodes'][k].get('name','') for k in S['joints']]; par=[]
    ix={k:i for i,k in enumerate(S['joints'])}; T=[mp(n) for n in nm]
    def up(i):
        k=S['joints'][i]
        while k>=0:
            if k in ix and T[ix[k]]: return T[ix[k]]
            k=g.par[k]
        return 'pelvis'
    M=[up(i) for i in range(len(nm))]; P={}
    for i,n in enumerate(nm):
        if T[i] and abs(ib[i]-np.eye(4)).sum()>1e-3:
            q=np.linalg.inv(ib[i])[:3,3]
            if T[i] not in P and np.linalg.norm(q)>1e-3: P[T[i]]=q
    for i,n in enumerate(nm):
        if T[i] and T[i] not in P: P[T[i]]=g.W[S['joints'][i]][:3,3]; print('  from pose',n,T[i],P[T[i]].round(3))
    return nm,np.array([JN.index(m) for m in M]),P
def grab(g,mpi,fix=None,skip=()):
    j=g.j; ms=[]
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x or 'skin' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            mt=j['materials'][p['material']]
            if mt['name'] in skip or x['name'] in skip: continue
            A=p['attributes']; V=g.acc(A['POSITION']).astype(float); N=g.acc(A['NORMAL']).astype(float); J=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); W=np.zeros((len(V),len(JN)),np.float32)
            for k in range(4): np.add.at(W,(np.arange(len(V)),mpi[J[:,k]]),w[:,k])
            m=dict(name=x['name'],V=V,N=N,uv=g.acc(A['TEXCOORD_0']).astype(float),I=g.acc(p['indices']).reshape(-1,3).astype(int),W=W/np.maximum(W.sum(1,keepdims=True),1e-6),mat=mt['name'],gm=mt)
            if fix: fix(m)
            ms.append(m)
    return ms
def posed(g,mp,skin=0,skip=()):
    "the way the model stands in its file, taken as its resting pose"
    S=g.j['skins'][skin]; nm=[g.j['nodes'][k].get('name','') for k in S['joints']]; T=[mp(n) for n in nm]; ix={k:i for i,k in enumerate(S['joints'])}; P={}
    for i,k in enumerate(S['joints']):
        if T[i] and T[i] not in P: P[T[i]]=g.W[k][:3,3].copy()
    def up(k):
        while k>=0:
            if k in ix and T[ix[k]]: return JN.index(T[ix[k]])
            k=g.par[k]
        return 0
    M=np.array([up(k) for k in S['joints']]); ms=[]
    for m in g.meshes():
        if m['J'] is None: continue
        gm=g.j['materials'][m['mat']]
        if gm['name'] in skip: continue
        W=np.zeros((len(m['V']),len(JN)),np.float32)
        for k in range(m['J'].shape[1]): np.add.at(W,(np.arange(len(W)),M[m['J'][:,k]]),m['w'][:,k])
        N=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9); ms.append(dict(name=m['name'],V=m['V'],N=N,uv=m['uv'],I=m['I'],W=W,mat=gm['name'],gm=gm))
    return ms,P
def noarms(m,to='spine_03',keep=0.):
    A=[k for k,n in enumerate(JN) if re.match('(upperarm|lowerarm|hand|index|middle|ring|pinky|thumb)',n)]; s=m['W'][:,A].sum(1)*(1-keep); m['W'][:,A]*=keep; m['W'][:,JN.index(to)]+=s
def go(name,ms,P,M,H,**k):
    P.setdefault('spine_02',(np.array(P['spine_01'])+np.array(P['spine_03']))/2)
    r=build(name,ms,P,M,H,**k); os.replace(f'web/public/c/{name}.glb',B+f'web/public/c/{name}.glb'); return r
def cat_eye(k): return 'Std_Eye_' in k and 'Occl' not in k
DR=('Std_Cornea_R','Std_Cornea_L','Std_Eyelash','Std_Tearline_R','Std_Tearline_L','Std_Eye_Occlusion_R','Std_Eye_Occlusion_L')
def cc(name,f,H,big,fix=lambda k,o:0,drop=(),cloth=None,keep=1.):
    z=np.load('/tmp/morph.npz') if os.path.exists('/tmp/morph.npz') else None; DS=np.stack([sum(z['D'][q].astype(float) for q in c) for c in SEL]) if z is not None else None
    donor=(lambda V:DS*((np.ptp(V[:,0])/np.ptp(z['V'][:,0]))) if DS.shape[1]==len(V) else None) if z is not None else None
    g,ms,P=fromglb(f,DR+drop,donor); M={m['mat']:tex(g,m['gm'],big.get(m['mat'],512)) for m in ms}
    for k,o in M.items():
        o['f']=o['f'][:3]+[1]; hair=re.search('ransparency|polytail|[Hh]air|Beard|brow',k) is not None
        if k.startswith('Std_Skin'): o['r']=.55; o['m']=0; o['x']=dict(skin=1)
        elif k=='Std_Nails': o['r']=.4
        elif cat_eye(k): o['r']=.10; o['x']=dict(eye=1)
        elif k=='Std_Tongue': o['x']=dict(teeth=1); o['r']=.45
        elif 'Teeth' in k: o['x']=dict(teeth=1); o['r']=.3
        if hair: o['x']=dict(hair=1); o['mask']=True; o['cut']=.32; o['r']=.62; o['ds']=True
        elif o.get('mask'): o['cut']=.45
        if not k.startswith('Std'): o['m']=0
        fix(k,o)
    for m in ms: m['face']='head' if m['mat']=='Std_Skin_Head' else 'eye' if cat_eye(m['mat']) else 'teeth' if 'Teeth' in m['mat'] else None
    for m in ms:
        if len(m['I'])>5000 and m['mat']!='Std_Skin_Head' and keep<1: simp(m,keep)
    return go(name,ms,P,M,H,cloth=cloth)
CH_face=CH.face
def simpleface(ms):
    h=[m for m in ms if m.get('face')=='plain']
    if not h: return CH_face(ms)
    f=h[0]['fp']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); top=max(m['V'][:,1].max() for m in ms); al=np.concatenate([m['V'] for m in h]); hd=al[al[:,1]>top-.24]; zf=hd[(abs(hd[:,0])<.02)][:,2].max(); my=top-f[0]; ch=top-f[1]
    for m in h: v=m['V']; j=ss(my+.004,my-.010,v[:,1])*ss(ch-.035,ch-.006,v[:,1])*ss(zf-.13,zf-.05,v[:,2])*(abs(v[:,0])<.075); lip=np.exp(-((v[:,1]-my)/.012)**2)*np.exp(-(v[:,0]/.03)**2)*ss(zf-.06,zf-.03,v[:,2]); m['F']=np.c_[j,j*0,j*0,lip]
    print('  plain face: mouth',round(my,3),'chin',round(ch,3),'nose z',round(zf,3)); return dict(eyes=[[.03,9,0,.01],[-.03,9,0,.01]],mouth=[round(float(my),4),round(float(zf),4)],hinge=[round(float(my+.035),4),round(float(zf-.10),4)])
CH.face=simpleface
if 'sorrel' in who:
    def fx(k,o):
        if k in('Greave','Vambrace'): o['r']=.5;o['m']=.35
        elif not k.startswith('Std'): o['r']=.85
    cc('sorrel',B+'src/sorrel.glb',1.74,{'Std_Skin_Head':2048,'Tunic':2048,'Pauldron':1024,'Tasset':1024,'High_polytail':1024,'Greave':1024,'Trouser':1024,'Vambrace':1024,'Std_Skin_Arm':1024},fx,cloth=dict(n=12,l=3,y0=lambda N:N['pelvis'][1]-.02,pick=lambda m:m['mat']=='Tasset',bl=.14))
if 'nettle' in who:
    g=G(B+'src/witch.glb'); nm,mp,P=bones(g,UE); s=1.0428e-4
    def fix(m):
        k=m['name'][7:]; V,N=m['V'],m['N']
        if k in('26','28','30','32'): m['V']=V*[s,-s,-s]+[0,-.0295,.0017]; m['N']=N*[1,-1,-1]
        elif k in('14','24'): m['V']=V*.05827+[0,-.0034,.0004]
        elif k in('20','22'):
            sd='hand_l' if k=='20' else 'hand_r'; q=V*[-.0205,-.0205,-.0205]; m['N']=N*[-1,-1,-1]; m['V']=q
        N=m['N'];
        a=np.cross(m['V'][m['I'][:,1]]-m['V'][m['I'][:,0]],m['V'][m['I'][:,2]]-m['V'][m['I'][:,0]]); f=np.sign((a*N[m['I'][:,0]]).sum()); 
        if f<0: m['I']=m['I'][:,::-1]
        print(k,m['mat'],m['V'].min(0).round(2),m['V'].max(0).round(2),'flip' if f<0 else '')
    ms=grab(g,mp,fix); print(sorted(P)); print({k:v.round(2).tolist() for k,v in P.items() if 'hand' in k or k in('pelvis','Head','thigh_l','thigh_r')}); print([ (m['name'],np.isnan(m['V']).sum(),np.isnan(m['W']).sum()) for m in ms])
    if len(sys.argv)>2 and sys.argv[2]=='raw': sys.exit()
    M={}
    for m in ms: M.setdefault(m['mat'],tex(g,m['gm'],dict(Head=2048,Hood=2048,Cloths=2048,Bandages_and_Chains=2048,Skin=2048).get(m['mat'],512)))
    for k,o in M.items(): o['ds']=k in('Hood','Cloths','Bandages_and_Chains'); o['mask']=False
    M['Skin']['x']=M['Head']['x']=dict(skin=1); M['Skin']['r']=M['Head']['r']=.55; M['Mouth']['x']=dict(teeth=1); M['Eyes']['x']=dict(eye=1); M['Hood']['x']=M['Cloths']['x']=dict(cloth=1)
    for m in ms:
        if m['mat'] in('Hood','Cloths'): noarms(m)
        if m['mat']=='Bandages_and_Chains': simp(m,.5)
        if m['mat']=='Skin' and len(m['I'])>9000: simp(m,.5)
        m['face']={'Head':'head','Eyes':'eye','Mouth':'teeth'}.get(m['mat'])
    go('nettle',ms,P,M,1.72,cloth=dict(n=14,l=4,y0=lambda N:N['pelvis'][1]+.02,pick=lambda m:m['mat'] in('Cloths','Hood'),bl=.16))

if 'brannoc' in who:
    g=G(B+'src/viking.glb'); nm,mp,P=bones(g,UE); ms=grab(g,mp); M={}
    for m in ms: M.setdefault(m['mat'],tex(g,m['gm'],2048)); simp(m,.42 if m['mat']!='Head' else .6)
    for k,o in M.items(): o['ds']=True; o['mask']=False; o['f']=[1,1,1,1]
    go('brannoc',ms,P,M,1.84,cloth=None)
if 'warden' in who:
    g=G(B+'src/bellmon_priest.glb'); ms,P=posed(g,MXN); M={}
    for m in ms: M.setdefault(m['mat'],tex(g,m['gm'],2048,tint=None))
    for k,o in M.items(): o['ds']=True; o['f']=[1,1,1,1]
    M['BellmonCloth2']['mask']=True; M['BellmonCloth2']['cut']=.4; M['BellmonBase1']['mask']=M['BellmonHelm1']['mask']=False
    print({k:v.round(2).tolist() for k,v in P.items() if k in('pelvis','Head','hand_r','foot_l')}); go('warden',ms,P,M,2.35)
if 'drowned' in who:
    g=G(B+'src/zombie_walk_test.glb'); nm,mp,P=bones(g,MXN); ms=grab(g,mp); M={}
    for m in ms:
        M.setdefault('skin',tex(g,m['gm'],2048)); simp(m,.5); m['mat']='skin'
        if m['name']=='Object_11': m['mat']='linen'; m['N']=m['N']
    a=np.asarray(M['skin']['d'].convert('RGB')).astype(np.float32); a=a*np.array([.80,.86,.80]); M['skin']['d']=Image.fromarray(a.clip(0,255).astype(np.uint8))
    M['linen']=dict(d=Image.open(B+'ph/tex/brown_mud_d.jpg').convert('RGB').resize((512,512)),f=[.62,.60,.50,1],r=.9,m=0,ds=True)
    for k,o in M.items(): o['ds']=True; o['mask']=False
    M['skin']['r']=.42
    go('drowned',ms,P,M,1.80)
if 'hanna' in who:  # a shaved woman of our own choosing, in a peasant's dress fitted to her
    G0=G
    def GP(f):
        g=G0(f)
        if 'milena' in f:
            g.j['skins'][0]=g.j['skins'][1]
            for m in g.j['materials']: m['name']=re.sub(r'^Default_|_2025\d+$','',m['name'])
        return g
    CH.G=GP
    def dress(ms,P,M):
        g=G0(B+'src/medieval_peasant_female_outfit_free.glb'); gm=g.j['materials'][0]; M['dress']=tex(g,gm,2048); M['dress'].update(ds=True,mask=False,m=0,r=.92,f=[.78,.72,.66,1]); U=np.median([1 if P['Head'][1]<10 else 100]); sc=U*1.445
        body=[m for m in ms if m['mat'] in('Std_Skin_Body','Std_Skin_Arm','Std_Skin_Leg')]; bV=np.concatenate([m['V'] for m in body]); bW=np.concatenate([m['W'] for m in body]); kd=cKDTree(bV); X=[m for m in g.meshes()]
        al=np.concatenate([x['V'] for x in X]); cx=(al[:,0].min()+al[:,0].max())/2; neck=P['neck_01']
        cuff=next(x for x in X if x['name'].startswith('8_'))['V']; off=np.array([-cx*sc,0.,neck[2]-(-.0)*sc+.01*U]); off[1]=neck[1]+.055*U-1.088*sc; print('dress up by',off,'neck',neck)
        for x in X:
            V=x['V']*sc+off; N=x['N'].copy(); aw=np.zeros(len(V)); V[:,2]+=(.056 if x['name'][0] in '78' else .012)*U
            for sd,sg in(('l',1),('r',-1)):
                S=P['upperarm_'+sd]; H=P['hand_'+sd]; E=P['lowerarm_'+sd]; sg=np.sign(S[0]); c=(cuff[cuff[:,0]*sg>0].mean(0)*sc+off+[0,0,.056*U]); d=c-S; ld=np.linalg.norm(d); d/=ld; b=H-S; lb=np.linalg.norm(b); b/=lb
                q=V-S; t=(q@d)/U; side=q-np.outer(q@d,d); near=np.linalg.norm(side,axis=1)/U; w=np.clip((t+.05)/.10,0,1); w=w*w*(3-2*w); w*=(V[:,0]*sg>S[0]*sg-.055*U)&(near<.19)&(x['name'][0] in '78'); 
                if x['name'][0]=='8': w=(V[:,0]*sg>0)*1.
                ax=np.cross(d,b); an=np.arctan2(np.linalg.norm(ax),d@b); ax/=np.linalg.norm(ax); th=an*w; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); rot=lambda a:a+np.sin(th)[:,None]*(a@K.T)+(1-np.cos(th))[:,None]*(a@K.T@K.T)
                k=1+(lb*.985/ld-1)*w; q2=side*(1+.13*w)[:,None]+np.outer((q@d)*k,d); V=S+rot(q2); N=rot(N); aw=np.maximum(aw,w)
                if x['name'][0]=='7' : print(sd,'angle',round(np.degrees(an)),'len',ld/U,lb/U,'moved',int((w>.5).sum()))
            D,i=kd.query(V,14); w=1/(D/U+.006)**2; w/=w.sum(1,keepdims=True); W=(bW[i]*w[...,None]).sum(1)
            low=np.clip((P['pelvis'][1]-V[:,1])/U/.10,0,1)[:,None]*(x['name'][0] in '4391'); leg=np.zeros_like(W); leg[:,JN.index('pelvis')]=1; W=W*(1-low)+leg*low
            arm=[JN.index(n) for n in JN if re.search('upperarm|lowerarm|hand|_0|clavicle',n)]
            if x['name'][0] in '46321': W[:,[k for k in arm if 'clavicle' not in JN[k]]]=0; 
            z=W.sum(1)<.05; W[z]=0; W[z,JN.index('spine_02')]=1; print(x['name'],'bare',int(z.sum()),V.min(0).round(2),V.max(0).round(2)); W/=W.sum(1,keepdims=True)+1e-9; ms.append(dict(name='dress'+x['name'],V=V,N=N,uv=x['uv'],I=x['I'],W=W.astype(np.float32),mat='dress',gm=gm,face=None))
        ms[:]=[m for m in ms if m['mat']!='Std_Skin_Body']
        for m in ms:
            if m['mat']=='Std_Skin_Leg': ul=m['W'][:,[JN.index(n) for n in('thigh_l','thigh_r','pelvis')]].sum(1); m['I']=m['I'][~(ul[m['I']]>.35).any(1)]
            if m['mat']=='Std_Skin_Arm': ua=m['W'][:,[JN.index(n) for n in('upperarm_l','upperarm_r','clavicle_l','clavicle_r','spine_03')]].sum(1); m['I']=m['I'][~(ua[m['I']]>.4).all(1)]
    _go=go
    def go(name,ms,P,M,H,**k): dress(ms,P,M); return _go(name,ms,P,M,H,**k)
    def fx(k,o):
        if k=='Std_Skin_Head':
            a=np.asarray(o['d'].convert('RGB')).astype(np.float32); q=(a[...,0]-a[...,1])/(a[...,0]+1); print('pink',np.percentile(q,[50,95,99,99.7]).round(2)); w=np.clip((q-.34)/.10,0,1)[...,None]*(a[...,:1]>120); g_=a.mean(2,keepdims=True)*np.array([1.18,.88,.80]); o['d']=Image.fromarray((a*(1-w*.85)+g_*.94*w*.85).clip(0,255).astype(np.uint8))
    cc('hanna',B+'src/milena.glb',1.66,{'Std_Skin_Head':2048,'Std_Skin_Arm':1024},fx,drop=('Strap_top','Bra','Denim_shorts','Underwear_Bottoms','MI_Phone_Smart_00'),cloth=dict(n=14,l=4,y0=lambda N:N['pelvis'][1]-.01,pick=lambda m:m['mat']=='dress',bl=.16))
if 'cursed' in who:
    def CU(n):
        n=re.sub(r'_\d+$','',n); sd='_l' if re.search(r'\.[Ll]',n) else '_r' if re.search(r'\.[Rr]',n) else ''; q=re.sub(r'\.[LlRr].*$','',n)
        t={'Pelvis':'pelvis','Spine':'spine_01','Torso':'spine_03','Neck':'neck_01','Head':'Head','Thigh':'thigh','Knee':'calf','Shoulder':'clavicle','Upper Arm':'upperarm','Elbow':'lowerarm','Hand':'hand','Foot':'foot','Toes':'ball'}.get(q)
        if t: return t+sd
        m=re.match(r'(Pinky|Ring Finger|Mid Finger|Index|Thumb)([123])',q); return f"{dict(Pinky='pinky',Index='index',Thumb='thumb').get(m[1],'ring' if 'Ring' in m[1] else 'middle')}_0{m[2]}{sd}" if m else None
    g=G(B+'src/cursed_undead_soldier_rig.glb'); nm,mp,P=bones(g,CU); ms=grab(g,mp); V=np.concatenate([m['V'] for m in ms]); W=np.concatenate([m['W'] for m in ms]); kd=cKDTree(V)
    for x in g.meshes():
        if 0: d,i=kd.query(x['V'],8); gm=g.j['materials'][x['mat']]; ms.append(dict(name='gear',V=x['V'],N=x['N'],uv=x['uv'],I=x['I'],W=W[i].mean(1).astype(np.float32),mat=gm['name'],gm=gm))
        if x['J'] is None and g.j['materials'][x['mat']]['name']=='Undead_Sword': sw=x
    M={}
    for m in ms: M.setdefault(m['mat'],tex(g,m['gm'],2048))
    for k,o in M.items(): o['ds']=True; o['mask']='Gear' in k
    go('cursed',ms,P,M,1.82)
    from glbw import write,mats_of
    V=sw['V']; c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2]; v=(V-c)@u.T; w=[np.ptp(v[v[:,0]>np.percentile(v[:,0],90)][:,1]),np.ptp(v[v[:,0]<np.percentile(v[:,0],10)][:,1])]; print('sword',np.ptp(v,axis=0),w); Q=np.stack([u[1],u[0],np.cross(u[1],u[0])]); v=(V-c)@Q.T; s_=1.05/np.ptp(v[:,1]); n=sw['N']@Q.T; mm=mats_of(g,1024); write(B+'web/public/w/sword_cursed.glb',[('sword',[dict(V=v*s_,N=n/np.linalg.norm(n,axis=1,keepdims=True),uv=sw['uv'],I=sw['I'],mat='Undead_Sword')],None)],mm)
if 'isolde' in who:
    def fx(k,o):
        if k in('OUTFIT1_1','BOOTS','HOMBROS_1','CABEZA'): o['ds']=k!='OUTFIT1_1'; o['m']=1 if o.get('rm') is not None else .3
        if k in('Teeth','Mouth'): o['x']=dict(teeth=1)
        if k in('Rubber','Hair_Cap'): o['f']=[.03,.025,.022,1]
        if k in('Base','Back','Bangs','Ponytail','Flyaways','Hair_Cap'): o['x']=dict(hair=1); o['mask']=o.get('d') is not None and o['d'].mode=='RGBA'; o['cut']=.3; o['r']=.6; o['ds']=True
    cc('isolde',B+'src/knight.glb',1.80,{'Std_Skin_Head':1024,'OUTFIT1_1':1024,'BOOTS':1024,'HOMBROS_1':1024,'CABEZA':1024,'Base':1024,'Ponytail':1024,'Bangs':1024},fx,drop=('Std_Skin_Body','Std_Skin_Leg','sword1','sword2','Std_Tearline_R','Std_Tearline_L'),keep=.42)
    from glbw import G as G2,write,mats_of,thin
    g=G(B+'src/knight.glb'); x=next(m for m in g.meshes() if g.j['materials'][m['mat']]['name']=='sword1'); V=x['V']; c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2]; v=(V-c)@u.T; e0=np.abs(v[v[:,0]>np.percentile(v[:,0],96)][:,1]).max(); e1=np.abs(v[v[:,0]<np.percentile(v[:,0],4)][:,1]).max(); print('blade',np.ptp(v,axis=0).round(3),e0,e1); Q=np.stack([u[1],u[0],np.cross(u[1],u[0])]); v=(V-c)@Q.T; s_=1.35/np.ptp(v[:,1]); n=(x['N']/np.linalg.norm(x['N'],axis=1,keepdims=True))@Q.T; q=thin(dict(V=v*s_,N=n,uv=x['uv'],I=x['I'],mat='sword1'),7000,.05); write(B+'web/public/w/sword_isolde.glb',[('sword',[q],None)],{'sword1':mats_of(g,1024)['sword1']})
if 'staffw' in who:
    from glbw import write,mats_of,thin
    g=G(B+'src/bellmon_priest.glb'); L=[m for m in g.meshes() if m['J'] is None and g.j['materials'][m['mat']]['name']=='BellmonStaff1']; V=np.concatenate([m['V'] for m in L]); c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2]; Q=np.stack([u[1],u[0],np.cross(u[1],u[0])]); lo=((V-c)@Q.T)[:,1]; w=lambda k:np.ptp(((V-c)@Q.T)[k][:,0]); fl=-1 if w(lo>np.percentile(lo,80))<w(lo<np.percentile(lo,20)) else 1; Q=np.diag([fl,fl,1.])@Q; s_=2.35/np.ptp(lo); r=[dict(V=((m['V']-c)@Q.T)*s_,N=(m['N']/np.linalg.norm(m['N'],axis=1,keepdims=True))@Q.T,uv=m['uv'],I=m['I'],mat='BellmonStaff1') for m in L]; write(B+'web/public/w/staff_warden.glb',[('staff',r,None)],mats_of(g,1024))
def jawonly(ms,mat,eyey,H,my=None):
    "for faces cut from one piece: the chin moves, and that is all. called on the finished, upright figure through build's face step"
    pass
def villager(name,src,H,fp,tint=None,mp=UE,drop=(),face=None):
    g=G(B+f'src/{src}.glb'); nm,mpi,P=bones(g,mp); ms=grab(g,mpi,skip=drop); M={}
    for m in ms:
        if m['V'][:,1].max()<0:  # hair kept in its own units: set it on the crown
            bd=ms[0]['V']; t=bd[(bd[:,1]>1.87)]; V=m['V']; lo,hi=V.min(0),V.max(0); tl,th=t.min(0),t.max(0); print('  crown',tl.round(3),th.round(3)); s=(th[0]-tl[0])*1.10/(hi[0]-lo[0]); m['V']=(V-[(lo[0]+hi[0])/2,hi[1],lo[2]])*s+[(tl[0]+th[0])/2,th[1]+.012,tl[2]-.012]
    for m in ms:
        M.setdefault(m['mat'],tex(g,m['gm'],2048)); print('  ',m['name'],m['mat'],len(m['I']),m['V'].min(0).round(2),m['V'].max(0).round(2))
        if face is None or m['mat'] in face: m['face']='plain'; m['fp']=fp
    if src=='medieval_poor_woman':
        bV=np.concatenate([m['V'] for m in ms]); bW=np.concatenate([m['W'] for m in ms]); kd=cKDTree(bV); hs=bV[:,1].max()
        for x in g.meshes():
            if x['J'] is None or not (x['J'].sum()): 
                gm=g.j['materials'][x['mat']]; s=hs/1.56 if hs>10 else 1; V=x['V']*s; D,i=kd.query(V,10); w=1/(D/s+.006)**2; w/=w.sum(1,keepdims=True); W=(bW[i]*w[...,None]).sum(1); N=x['N'] if x['N'] is not None else normals_(V,x['I']); M.setdefault(gm['name'],tex(g,gm,2048)); ms.append(dict(name='cloth_'+x['name'],V=V,N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9),uv=x['uv'],I=x['I'],W=W.astype(np.float32),mat=gm['name'],gm=gm)); print('   clothed',x['name'],V.min(0).round(1),V.max(0).round(1))
        for m in ms:
            if m['mat']=='Bodymat': v=m['V'][m['I']].mean(1)/hs; m['I']=m['I'][(v[:,1]>.885)|(v[:,1]<.17)|(abs(v[:,0])>.33)]
    for k,o in M.items():
        o['ds']=True; o['f']=[1,1,1,1]
        if tint and k in tint: a=np.asarray(o['d'].convert('RGB')).astype(np.float32); a=a*np.array(tint[k]); o['d']=Image.fromarray(a.clip(0,255).astype(np.uint8))
    return go(name,ms,P,M,H,cloth=None)
if 'svend' in who: villager('svend','svend',1.80,(.205,.25),drop=('Object_65',))
if 'revna' in who: villager('revna','revna',1.70,(.19,.235))
if 'revna2' in who: villager('revna2','revna2',1.70,(.19,.235))
if 'goody' in who: villager('goody','medieval_poor_woman',1.64,(.19,.235),mp=MXN)
if 'hunter' in who: villager('hunter','hunter',1.86,(.215,.265),mp=MXN)
if 'balth' in who:  # an old man's own face and hands, in a wool tunic carried over from another body
    def tunic(ms,P,M):
        g=G(B+'src/svend.glb'); nm,mpi,Q=bones(g,UE); L=[m for m in grab(g,mpi,skip=('Object_65',)) if m['mat']=='SvendWoolTunic']; P.setdefault('spine_02',(np.array(P['spine_01'])+np.array(P['spine_03']))/2); Q.setdefault('spine_02',(np.array(Q['spine_01'])+np.array(Q['spine_03']))/2)
        P={k:np.array(v,float) for k,v in P.items()}; Q={k:np.array(v,float) for k,v in Q.items()}; hP=P['Head'][1]-P['foot_l'][1]; hQ=Q['Head'][1]-Q['foot_l'][1]; s=hP/hQ; print('scale',s)
        def fr(D,sg):
            a=D['Head']-D['pelvis']; a/=np.linalg.norm(a); l=D['thigh_l']-D['thigh_r']; l-=a*(l@a); l/=np.linalg.norm(l); return np.stack([l,a,np.cross(l,a)])
        R0=fr(P,1).T@fr(Q,1); kid={'clavicle':'upperarm','upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot','foot':'ball'}; RR=np.tile(R0,(len(JN),1,1)); O=np.zeros((len(JN),3)); PQ=np.zeros((len(JN),3))
        for i,n in enumerate(JN):
            sd=n[-2:]; b=n[:-2]
            if n not in P or n not in Q: continue
            if b in kid and kid[b]+sd in P and kid[b]+sd in Q:
                u=R0@(Q[kid[b]+sd]-Q[n]); v=P[kid[b]+sd]-P[n]; RR[i]=arc(u,v)@R0; 
                if b!='foot': RR[i]=RR[i]@np.eye(3)
            O[i]=P[n]; PQ[i]=Q[n]
        for m in L:
            w=m['W']; q=np.einsum('jab,vjb->vja',RR,(m['V'][:,None]-PQ[None])*s)+O; m['V']=(q*w[...,None]).sum(1); m['N']=np.einsum('vj,jab,vb->va',w,RR,m['N']); m['V']+=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9)*.004*s*2; M.setdefault(m['mat'],tex(g,m['gm'],2048)); m['face']=None
        o=M['SvendWoolTunic']; o.update(ds=True,mask=False,f=[1,1,1,1]); ms+=L; U=hP/1.6
        for m in ms:
            v=m['V']; I=m['I']; W=m['W']; J=lambda *n:W[:,[JN.index(k) for k in n]].sum(1)
            if m['mat']=='Std_Skin_Body': m['I']=I[(v[I][:,:,1].min(1)>P['neck_01'][1]-.055*U)]
            if m['mat']=='Std_Skin_Arm': a=J('hand_l','hand_r')+sum(W[:,k] for k,n in enumerate(JN) if re.search('_0[123]_',n)); m['I']=I[(a[I]>.35).any(1)]
        ms[:]=[m for m in ms if m['mat']!='Std_Skin_Leg' and len(m['I']) and re.match('Std_|Mouth|Teeth|Svend|Beard|Brow',m['mat'])]
    _g2=go
    def go(name,ms,P,M,H,**k): tunic(ms,P,M); return _g2(name,ms,P,M,H,**k)
    cc('balth',B+'src/balth.glb',1.80,{'Std_Skin_Head':2048,'Std_Skin_Arm':1024},lambda k,o:None,drop=('DS_Denim_Jacket',))
if 'three' in who:
    def TH(n):
        n=re.sub(r'_0*\d+$','',n); m=re.match(r'^(\w+)\.([LR])$',n); s='_'+m[2].lower() if m else ''; q=m[1] if m else n
        t={'Pelvis':'pelvis','Spine1':'spine_01','Spine2':'spine_02','Spine3':'spine_03','Neck1':'neck_01','Head':'Head','Shoulder':'clavicle','Arm1':'upperarm','Arm2':'lowerarm','Hand':'hand','Leg1':'thigh','Leg2':'calf','Leg3':'foot','Foot1':'ball'}.get(q)
        if t: return t+s
        f=re.match(r'(Thumb|Point|Mid|P[Ii]nky)([123])$',q); return f"{dict(thumb='thumb',point='index',mid='middle',pinky='pinky')[f[1].lower()]}_0{f[2]}{s}" if f else None
    g=G(B+'src/three.glb'); nm,mp,P=bones(g,TH); ms=grab(g,mp); M={}
    for m in ms: M.setdefault(m['mat'],tex(g,m['gm'],2048)); print(m['name'],m['V'].min(0).round(2),m['V'].max(0).round(2))
    for o in M.values(): o['ds']=True; o['f']=[1,1,1,1]
    go('three',ms,P,M,1.5)

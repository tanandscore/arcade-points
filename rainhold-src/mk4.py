from chr import *
import chr as CH
who=sys.argv[1:]
def cat_eye(k): return 'Std_Eye_' in k and 'Occl' not in k
def person(name,f,drop,H,big,fix,donor=None):
    g,ms,P=fromglb(f,drop,donor); M={m['mat']:tex(g,m['gm'],big.get(m['mat'],512)) for m in ms}
    for k,o in M.items():
        o['f']=o['f'][:3]+[1]
        if k.startswith('Std_Skin'): o['r']=.52; o['m']=0; o['x']=dict(skin=1)
        if k=='Std_Nails': o['r']=.4
        if cat_eye(k): o['r']=.10; o['x']=dict(eye=1)
        if k=='Std_Tongue': o['x']=dict(teeth=1); o['r']=.45
        if 'Teeth' in k: o['x']=dict(teeth=1); o['r']=.3
        if 'ransparency' in k: o['x']=dict(hair=1); o['mask']=True; o['cut']=.32; o['r']=.62; o['ds']=True
        else: o['mask']=False
        if not k.startswith('Std'): o['m']=0
        fix(k,o)
    for m in ms: m['face']='head' if m['mat']=='Std_Skin_Head' else 'eye' if cat_eye(m['mat']) else 'teeth' if 'Teeth' in m['mat'] else None
    for m in ms:
        if len(m['I'])>20000: simp(m,.45)
        elif len(m['I'])>5000 and m['mat'] not in('Std_Skin_Head',): simp(m,.55)
    return build(name,ms,P,M,H)
DR=('Std_Cornea_R','Std_Cornea_L','Std_Eyelash','Std_Tearline_R','Std_Tearline_L','Std_Eye_Occlusion_R','Std_Eye_Occlusion_L','Boxers','Underwear_Bottoms')
if 'osk' in who:
    def fx(k,o):
        if k=='Slacks': o['f']=[.16,.15,.16,1]; o['r']=.9; o['m']=0; o['rm']=None
        if k.startswith('FABRIC'): o['f']=[.62,.56,.50,1]; o['r']=.92; o['m']=0; o['rm']=None; o['ds']=True
        if 'hair' in k or 'Beard' in k: o['f']=[.75,.74,.74,1]
    person('osk','src/osk.glb',DR+('Std_Skin_Leg','Laces'),1.80,{'Std_Skin_Head':2048,'FABRIC_1_FRONT_1289500':2048,'FABRIC_2_FRONT_1289505':1024,'Std_Skin_Arm':1024,'mat_hair_medium_straight_Transparency':1024,'Slacks':1024},fx)
if 'nell' in who:
    z=np.load('/tmp/morph.npz'); DS=np.stack([sum(z['D'][q].astype(float) for q in c) for c in SEL]); donor=lambda V:DS*((np.ptp(V[:,0])/np.ptp(z['V'][:,0])))
    def fx(k,o):
        if k=='Material_001': o['f']=[.30,.36,.40,1]
        if k=='Material_2': o['f']=[.20,.17,.15,1]
        if k=='Material_1': o['f']=[.20,.17,.15,1]
        if k=='Std_Skin_Head':
            a=np.asarray(o['d'].convert('RGB')).astype(np.float32); r,gg,b=a[...,0],a[...,1],a[...,2]; w=np.clip((r-gg*1.55-18)/40,0,1)[...,None]; o['d']=Image.fromarray((a*(1-w)+w*(a.mean(2,keepdims=True)*np.array([1.06,.70,.66]))).clip(0,255).astype(np.uint8))
        if k=='Canvas_shoes': o['f']=[.12,.10,.09,1]
        if k.startswith('Material'):
            from PIL import ImageFilter
            o['r']=.92; o['m']=0; o['rm']=None; o['ds']=True
            if o.get('d') is not None: o['d']=o['d'].convert('RGB').filter(ImageFilter.GaussianBlur(90)).resize((128,128)); o['n']=o['n'].filter(ImageFilter.GaussianBlur(14)) if o.get('n') is not None else None
    person('nell','src/nell.glb',DR+('Std_Skin_Leg',),1.68,{'Std_Skin_Head':2048,'Material_001':1024,'Material_1':1024,'Material_2':1024,'Hair_Transparency_2':1024,'Hair_Transparency':1024,'Std_Skin_Arm':1024},fx,donor)
if 'crane' in who:
    def mx(n):
        n=re.sub(r'_0*\d+$','',n).replace('mixamorig:',''); s='_l' if n.startswith('Left') else '_r' if n.startswith('Right') else ''; b=n.replace('Left','').replace('Right','')
        t=dict(Hips='pelvis',Spine='spine_01',Spine1='spine_02',Spine2='spine_03',Neck='neck_01',Head='Head',HeadTop_End='Head',Shoulder='clavicle',Arm='upperarm',ForeArm='lowerarm',Hand='hand',UpLeg='thigh',Leg='calf',Foot='foot',ToeBase='ball',Toe_End='ball').get(b)
        if t: return t+s
        m=re.match(r'Hand(Thumb|Index|Middle|Ring|Pinky)(\d)',b)
        return f"{m[1].lower()}_0{min(3,int(m[2]))}{s}" if m else 'pelvis'
    g=G('src/crane.glb'); j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[j['nodes'][k]['name'] for k in S['joints']]; P={}
    for n,m in zip(nm,ib):
        t=mx(n)
        if t not in P and n!='_rootJoint' and 'Top' not in n: P[t]=np.linalg.inv(m)[:3,3]
    ms=[]; mp=np.array([JN.index(mx(n)) for n in nm])
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            mt=j['materials'][p['material']]; A=p['attributes']; V=g.acc(A['POSITION']).astype(float); J=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); W=np.zeros((len(V),len(JN)),np.float32)
            for k in range(4): np.add.at(W,(np.arange(len(V)),mp[J[:,k]]),w[:,k])
            n=mt['name']; T=g.acc(p['indices']).reshape(-1,3).astype(int)
            Wn=W/np.maximum(W.sum(1,keepdims=True),1e-6); Nn=g.acc(A['NORMAL']).astype(float); Uv=g.acc(A['TEXCOORD_0']).astype(float)
            if n=='Bodymat' and len(V)>700:
                from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
                _,f0,iv=np.unique(np.round(V,3),axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); t=iv[T]; nc,l=connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(len(f0),)*2),False); l=l[iv]
                for c in range(nc):
                    k=l==c; lo,hi=V[k].min(0),V[k].max(0); ti=T[k[T[:,0]]]; mpv=np.cumsum(k)-1; cy=(lo[1]+hi[1])/2; tag='head' if k.sum()>3000 and lo[1]>150 else 'eye' if lo[1]>167 and hi[0]-lo[0]<4 and k.sum()>300 else 'teeth' if 160<lo[1]<166 else None
                    ms.append(dict(name=f'body{c}',V=V[k],N=Nn[k],uv=Uv[k],I=mpv[ti],W=Wn[k],mat=dict(head='Head',eye='Eye',teeth='Teeth').get(tag,'Bodymat'),gm=mt,face=tag,bias=.012,low=cy<163.2)); print(c,tag,k.sum())
                continue
            ms.append(dict(name=x['name'],V=V,N=Nn,uv=Uv,I=T,W=Wn,mat=n,gm=mt))
    M={m['mat']:tex(g,m['gm'],1024) for m in ms}
    for k,o in M.items(): o['f']=[1,1,1,1]; o['mask']=k=='Bodymat'; o['cut']=.5; o['r']=.6 if k=='Bodymat' else .8; o['m']=0; o['rm']=None
    M['Topmat']['f']=[.62,.66,.72,1]; M['Topmat']['ds']=True; M['Hatmat']['f']=[.5,.5,.55,1]; M['Bodymat']['x']=dict(skin=1); M['Head']['x']=dict(skin=1); M['Head']['r']=.55; M['Eye']['x']=dict(eye=1); M['Eye']['r']=.1; M['Teeth']['x']=dict(teeth=1); M['Teeth']['r']=.35
    build('crane',ms,P,M,1.84,cloth=dict(n=10,l=3,y0=lambda N:N['pelvis'][1]+.02,pick=lambda m:m['mat']=='Topmat'))
b2g=lambda x,y,z:np.array([x,z,-y],float)
if 'rusty' in who:
    g=G('src/rusty.glb'); R0=dict(pelvis=(0,-.05,1.80),spine_01=(0,-.05,1.92),spine_02=(0,-.05,2.1),spine_03=(0,-.05,2.3),neck_01=(0,-.05,2.6),Head=(0,-.05,2.72),
      thigh_l=(.03,.16,1.95),calf_l=(.18,.17,1.6),foot_l=(.36,.17,1.27),ball_l=(.50,.17,1.24),thigh_r=(.02,-.28,1.95),calf_r=(-.14,-.29,1.57),foot_r=(-.28,-.28,1.24),ball_r=(-.15,-.28,1.2),
      clavicle_l=(-.03,.18,2.35),upperarm_l=(-.09,.45,2.33),lowerarm_l=(-.33,.47,2.0),hand_l=(-.14,.57,1.68),clavicle_r=(.03,-.28,2.35),upperarm_r=(.05,-.56,2.33),lowerarm_r=(.20,-.61,1.98),hand_r=(.62,-.68,1.82))
    P={k:b2g(*v) for k,v in R0.items()}
    for s,q in(('l',[(-.05,.68,1.5),(0,.54,1.63),(-.05,.46,1.47)]),('r',[(.80,-.77,1.73),(.86,-.73,1.91),(.82,-.57,1.76)])):
        h=P['hand_'+s]
        for f,c in zip(('index','middle','pinky'),q):
            for k in(1,2,3): P[f'{f}_0{k}_{s}']=h+(b2g(*c)-h)*(.4+.25*k)
    mp={'Object_24':'upperarm_l','Object_25':'upperarm_l','Object_28':'upperarm_l','Object_29':'upperarm_l','Object_32':'hand_l','Object_33':'lowerarm_l','Object_35':'lowerarm_l','Object_39':'index_02_l','Object_43':'middle_02_l','Object_47':'pinky_02_l','Object_51':'thigh_l','Object_54':'calf_l','Object_55':'calf_l','Object_58':'foot_l','Object_7':'calf_l',
        'Object_69':'upperarm_r','Object_70':'upperarm_r','Object_73':'upperarm_r','Object_74':'upperarm_r','Object_77':'lowerarm_r','Object_78':'lowerarm_r','Object_82':'index_02_r','Object_86':'middle_02_r','Object_90':'pinky_02_r','Object_94':'thigh_r','Object_97':'calf_r','Object_98':'calf_r','Object_101':'foot_r','Object_105':'calf_r'}
    ms=[]
    for m in g.meshes():
        W=np.zeros((len(m['V']),len(JN)),np.float32); b=mp.get(m['name'],'spine_02'); W[:,JN.index(b)]=1; mt=g.j['materials'][m['mat']]; V=m['V'];N=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9)
        if b.startswith('foot'):
            c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2][2]; u=u if u[1]>0 else -u; A=arc(u,np.array([0,1.,0])); a=P[b]; V=(V-a)@A.T+a; N=N@A.T; print(b,'tilt',u.round(2))
        ms.append(dict(name=m['name'],V=V,N=N,uv=m['uv'],I=m['I'],W=W,mat=mt['name'],gm=mt))
    M={m['mat']:tex(g,m['gm'],2048 if m['mat']=='Body' else 1024 if m['mat'] in('Claw','Pipe') else 256,tint='opaque') for m in ms}; print({k:(o['r'],o['m'],o['f'],o['ef']) for k,o in M.items()})
    for k,o in M.items(): o['mask']=False
    for k in('Material.003','Material.004'): M[k]=dict(f=[.6,.35,.1,1],r=.3,m=0,ef=[1,.55,.18],x=dict(glow=3.))
    if 'Material.001' in M: del M['Material.001']; ms=[m for m in ms if m['mat']!='Material.001']
    for m in ms:
        if len(m['I'])>3000: simp(m,.45)
    build('rusty',ms,P,M,1.62)
if 'morser' in who:
    g=G('src/morser.glb'); j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[j['nodes'][k]['name'].replace('_Mech_Rig','') for k in S['joints']]; pos={n:np.linalg.inv(m)[:3,3] for n,m in zip(nm,ib)}
    for n in('Hip_Right','UpperLeg_Right','LowerLeg_Right','Shin_Right','Foot_Right','Toe_Right','Spine1','Spine2','Spine3','Head','Shoulder_Right','Upperarm_Right','Lowerarm_Right','Forearm_Right','Hand_Right','Hand_Left','Forearm_Left','GunStock_Left','Gun_Barrel_Left','Root'): print(n,pos[n].round(2) if n in pos else None)
    def mm(n):
        s='_r' if 'ight' in n or 'RIght' in n else '_l' if 'Left' in n or 'LEFT' in n else ''
        if n.startswith('Hip_UpperlegPiston_U') or n.startswith('Hip_UpperlegPiston2_U'): return 'thigh'+s
        s=s or ('_l' if 'Gun' in n else '')
        for k,v in(('Hip_UpperlegPiston','thigh'),('Hip_','pelvis'),('UpperLeg','thigh'),('Uppperleg','thigh'),('LowerLeg_ShinPiston_Lower','calf'),('LowerLeg','calf'),('Shin_','calf'),('Shin','calf'),('Toe','foot'),('Foot','foot'),('Spine1','spine_01'),('Spine2','spine_02'),('Spine3','spine_03'),('Pistons','spine_01'),('Head','Head'),('Chest','spine_03'),('Shoulder','clavicle'),('Upperarm_Shoulder','upperarm'),('Upperarm','upperarm'),('Lowerarm','lowerarm'),('Forearm','lowerarm'),('Hand','hand'),('GunStock','hand'),('Gun','hand')):
            if n.startswith(k): return v+(s if v+'_l' in JN else '')
        if re.search('Thumb|Finger|Index|Middle|Pinky|Ring|Sword|Blade|Weapon',n): return 'hand_r'
        print('?',n); return 'pelvis'
    P=dict(pelvis=(pos['UpperLeg_Right']+pos['UpperLeg_Left'])/2,spine_01=pos['Spine1'],spine_02=pos['Spine2'],spine_03=pos['Spine3'],Head=pos['Head'],neck_01=pos['Spine3']*.3+pos['Head']*.7)
    for a,s in(('Right','_r'),('Left','_l')):
        P.update({'thigh'+s:pos['UpperLeg_'+a],'calf'+s:pos['LowerLeg_'+a],'foot'+s:pos['Foot_'+a],'ball'+s:pos['Toe_'+a],'clavicle'+s:pos['Shoulder_'+a],'upperarm'+s:pos['Upperarm_'+a],'lowerarm'+s:pos['Lowerarm_'+a],'hand'+s:pos.get('Hand_'+a,pos.get('GunStock_'+a))})
    mp=np.array([JN.index(mm(n)) for n in nm]); ms=[]
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            mt=j['materials'][p['material']]; A=p['attributes']; V=g.acc(A['POSITION']).astype(float); J=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); W=np.zeros((len(V),len(JN)),np.float32)
            for k in range(4): np.add.at(W,(np.arange(len(V)),mp[J[:,k]]),w[:,k])
            ms.append(dict(name=x['name'],V=V,N=g.acc(A['NORMAL']).astype(float),uv=g.acc(A['TEXCOORD_0']).astype(float),I=g.acc(p['indices']).reshape(-1,3).astype(int),W=W/np.maximum(W.sum(1,keepdims=True),1e-6),mat=mt['name'],gm=mt))
    M={m['mat']:tex(g,m['gm'],2048 if m['mat']=='Mech_Mat' else 256,tint='opaque') for m in ms}; print({k:(o['r'],o['m'],o['f'],o['ef']) for k,o in M.items()})
    for k,o in M.items(): o['mask']=False
    M['FX_Mat']['x']=dict(glow=2.5)
    build('morser',ms,P,M,3.5)

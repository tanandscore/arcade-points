import math
import sys; A_=sys.argv[1:]; sys.argv=['x']; exec(open('/home/claude/dwtown/w/west.py').read().split("exec(open(W_+'people.py')")[0].replace("MINE=WHO","MINE=[]"))
OUT='/home/claude/dwtown/gl/h/'
def static(name,src,R_,L,org,tri,tx=1024,mats=None,axis=0,skip=None,split=None,q=82):
    g=G(W_+f'src/{src}.glb'); ms={}; 
    for m in g.meshes():
        if skip and skip(m['name']): continue
        v=m['V']@np.array(R_,float).T; n=(m['N'] if m['N'] is not None else normals(m['V'],m['I']))@np.array(R_,float).T; ms.setdefault((split(m) if split else 'a',m['mat']),[]).append((v,n,m['uv'] if m['uv'] is not None else np.zeros((len(v),2)),m['I']))
    P=np.concatenate([q_[0] for l in ms.values() for q_ in l]); lo,hi=P.min(0),P.max(0); s=L/(hi-lo)[axis]; o=np.array(org(lo,hi)); T_=sum(len(q_[3]) for l in ms.values() for q_ in l); M={}; IT={}
    for (part,mi),l in ms.items():
        f=0;I=[]
        for q_ in l: I.append(q_[3]+f); f+=len(q_[0])
        m=dict(V=(np.concatenate([q_[0] for q_ in l])-o)*s,N=np.concatenate([q_[1] for q_ in l]),uv=np.concatenate([q_[2] for q_ in l]),I=np.concatenate(I)); m['N']/=np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9
        key=np.c_[np.round(m['V']/s*2e3),np.round(m['uv']*4096),np.round(m['N']*4)].astype(np.int64); _,fi,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); m={k:(m[k][fi] if k!='I' else iv[m['I']]) for k in m}; w=max(80,int(tri*len(m['I'])/T_)); m=thin(m,w,.02) if len(m['I'])>w else m
        gm=g.j['materials'][mi]; nm=gm.get('name','m')+str(mi); m['mat']=nm; IT.setdefault(part,[]).append(m)
        if nm not in M:
            t=tex(g,gm,tx); pb=gm.get('pbrMetallicRoughness',{}); o_=dict(d=t.get('d'),n=t.get('n'),rm=t.get('rm'),r=pb.get('roughnessFactor',1),m=pb.get('metallicFactor',1),f=pb.get('baseColorFactor',[1,1,1,1]),ds=True); o_.update((mats or {}).get(gm.get('name'),{})); M[nm]=o_
    write(OUT+name+'.glb',[(k,v,None) for k,v in IT.items()],M,q); print(name,os.path.getsize(OUT+name+'.glb')//1024,'KB',sum(len(m['I']) for v in IT.values() for m in v),'tris',((hi-lo)*s).round(3))
from scipy.spatial.transform import Rotation as RT
def world(j,pose=None):
    N=j['nodes'];W={}
    def go(i,M):
        q=N[i]
        if 'matrix' in q: m=np.array(q['matrix'],float).reshape(4,4).T
        else: m=np.eye(4); m[:3,:3]=RT.from_quat(q.get('rotation',[0,0,0,1])).as_matrix()*np.array(q.get('scale',[1,1,1])); m[:3,3]=q.get('translation',[0,0,0])
        W[i]=M@m; [go(c,W[i]) for c in q.get('children',[])]
    for r in j['scenes'][j.get('scene',0)]['nodes']: go(r,np.eye(4))
    return W
def beast(name,src,H,tri,keep,tx=1024,fur=None,cut={},drop=(),fit=False,gait=None,recol=None,turn=0,tone={}):
    f=open(W_+f'src/{src}.glb','rb').read(); k=struct.unpack('<I',f[12:16])[0]; j=json.loads(f[20:20+k]); b=f[20+k+8:]; g=G(W_+f'src/{src}.glb'); buf=bytearray(); bv=[];ac=[]
    def rd(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; T={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32,5120:np.int8,5122:np.int16}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); it=n*T().itemsize; st=v.get('byteStride') or it; x=np.frombuffer(b,np.uint8,count=st*(a['count']-1)+it,offset=o); x=np.lib.stride_tricks.as_strided(x,(a['count'],it),(st,1)).copy().view(T); return x.astype(np.float32)/{5121:255.,5123:65535.}.get(a['componentType'],1) if a.get('normalized') else x
    def view(x):
        while len(buf)%4: buf.append(0)
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(x))); buf.extend(x); return len(bv)-1
    def acc(a,ct,ty,**kw):
        a=np.ascontiguousarray(a); d=dict(bufferView=view(a.tobytes()),componentType=ct,count=len(a),type=ty,**kw)
        if ty in('VEC3','SCALAR') and ct==5126: d['min']=a.min(0).tolist() if a.ndim>1 else [float(a.min())]; d['max']=a.max(0).tolist() if a.ndim>1 else [float(a.max())]
        ac.append(d); return len(ac)-1
    if drop:
        for m in j['meshes']: m['primitives']=[p for p in m['primitives'] if j['materials'][p['material']]['name'] not in drop]
        gone={i for i,m in enumerate(j['meshes']) if not m['primitives']}
        for q in j['nodes']:
            if q.get('mesh') in gone: q.pop('mesh'); q.pop('skin',None)
        mp={}; mm=[]
        for i,m in enumerate(j['meshes']):
            if i not in gone: mp[i]=len(mm); mm.append(m)
        j['meshes']=mm
        for q in j['nodes']:
            if 'mesh' in q: q['mesh']=mp[q['mesh']]
    tot=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']); used=set(); r_=np.random.default_rng(4)
    for m in j['meshes']:
        for p in m['primitives']:
            a=p['attributes']; V=rd(a['POSITION']); N=rd(a['NORMAL']); uv=rd(a['TEXCOORD_0']); I=rd(p['indices']).reshape(-1,3).astype(int); 
            if 'JOINTS_0' not in a: # a loose part such as antlers: tie it to the bone that carries it
                mi=j['meshes'].index(m); ni=[i for i,q in enumerate(j['nodes']) if q.get('mesh')==mi][0]; pr={c:i for i,q in enumerate(j['nodes']) for c in q.get('children',[])}; sk=j['skins'][0]; t=ni
                while t not in sk['joints']: t=pr[t]
                ww=world(j); ji=sk['joints'].index(t); IB=rd(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[ji]; TM=np.linalg.inv(ww[t]@IB)@ww[ni]; V=(np.c_[V,np.ones(len(V))]@TM.T)[:,:3].astype(np.float32); N=N@np.linalg.inv(TM[:3,:3]); N=(N/np.linalg.norm(N,axis=1,keepdims=True)).astype(np.float32); J=np.zeros((len(V),4),np.float32); J[:,0]=ji; W=np.zeros((len(V),4),np.float32); W[:,0]=1; j['nodes'][ni]['skin']=0
            else: J=rd(a['JOINTS_0']); W=rd(a['WEIGHTS_0'])
            mn=j['materials'][p['material']]['name']; used.add(p['material'])
            if fur and fur[0]==mn: # loose tufts: keep a share of them whole, a little larger
                from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_; n=len(V); lb=cc_(coo_matrix((np.ones(2*len(I)),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)),False)[1]; nl=lb.max()+1; kp=r_.random(nl)<fur[1]; print('   tufts',nl,'kept',int(kp.sum())); I=I[kp[lb[I[:,0]]]]; ct=np.bincount(lb,minlength=nl); cen=np.stack([np.bincount(lb,V[:,q],nl)/ct for q in range(3)],1)[lb]; V=(V-cen)*fur[2]+cen; V=V.astype(np.float32); want=10**9
            else: want=max(200,int(cut.get(mn,1)*tri*len(I)/tot))
            q,iv=np.unique(I,return_inverse=True); o=dict(V=V[q],N=N[q],uv=uv[q],I=iv.reshape(-1,3),C=q[:,None]); o=thin(o,want,.05) if len(o['I'])>want else o; ix=o['C'][:,0]; w=W[ix]; wi=np.round(w/ (w.sum(1,keepdims=True)+1e-9)*255).astype(int); wi[:,0]+=255-wi.sum(1); print('  ',mn,len(I),'->',len(o['I']))
            nn=np.c_[np.round(o['N']*127),np.zeros(len(ix))].astype(np.int8); p['attributes']=dict(POSITION=acc(o['V'].astype(np.float32),5126,'VEC3'),NORMAL=acc(nn,5120,'VEC3',normalized=True),TEXCOORD_0=acc(o['uv'].astype(np.float32),5126,'VEC2'),JOINTS_0=acc(J[ix].astype(np.uint8 if J.max()<256 else np.uint16),5121 if J.max()<256 else 5123,'VEC4'),WEIGHTS_0=acc(wi.clip(0,255).astype(np.uint8),5121,'VEC4',normalized=True)); bv[ac[p['attributes']['NORMAL']]['bufferView']]['byteStride']=4; p['indices']=acc(o['I'].astype(np.uint16 if len(ix)<65536 else np.uint32).ravel(),5123 if len(ix)<65536 else 5125,'SCALAR'); p.pop('targets',None)
        m.pop('weights',None)
    if turn: j['nodes'].append(dict(name='turn',children=list(j['scenes'][j.get('scene',0)]['nodes']),rotation=[0,math.sin(turn/2),0,math.cos(turn/2)])); j['scenes'][j.get('scene',0)]['nodes']=[len(j['nodes'])-1]
    if fit:
        W_w=world(j); P=[]
        for q in j['nodes']:
            if 'skin' not in q: continue
            sk=j['skins'][q['skin']]; ib=rd(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); MJ=np.stack([W_w[t]@ib[i] for i,t in enumerate(sk['joints'])])
            for p in j['meshes'][q['mesh']]['primitives']:
                a=p['attributes']; g_=lambda i,T,n: np.frombuffer(bytes(buf),T,offset=bv[ac[i]['bufferView']]['byteOffset'],count=ac[i]['count']*n).reshape(-1,n)
                V=g_(a['POSITION'],np.float32,3); J=g_(a['JOINTS_0'],np.uint8 if ac[a['JOINTS_0']]['componentType']==5121 else np.uint16,4); w=g_(a['WEIGHTS_0'],np.uint8,4)/255.; h=np.c_[V,np.ones(len(V))]; P.append(np.einsum('nk,nkij,nj->ni',w,MJ[J],h)[:,:3])
        P=np.concatenate(P); lo,hi=P.min(0),P.max(0); s_=H/(hi-lo)[1]; print('   size',((hi-lo)*s_).round(2),'scale',round(s_,3)); j['nodes'].append(dict(name='fit',children=list(j['scenes'][j.get('scene',0)]['nodes']),scale=[s_]*3,translation=[0,float(-lo[1]*s_),0])); fitn=len(j['nodes'])-1
    W0=world(j)
    if fit: j['scenes'][j.get('scene',0)]['nodes']=[fitn]
    for s in j['skins']: s['inverseBindMatrices']=acc(rd(s['inverseBindMatrices']).astype(np.float32),5126,'MAT4')
    an=[]
    for a in j['animations']:
        if keep and not any(q==a['name'] or '|' in a['name'] and q in a['name'] for q in keep) and name!='wolf' or keep and name=='wolf' and not any(q in a['name'] for q in keep): continue
        a['channels']=[c for c in a['channels'] if c['target']['path'] in('rotation','translation')]; us=sorted({c['sampler'] for c in a['channels']}); S=[]; tm={}
        for u in us:
            s=a['samplers'][u]; t=rd(s['input']).ravel(); v=rd(s['output']); cub=s.get('interpolation')=='CUBICSPLINE'; v=v.reshape(len(t),3,-1)[:,1] if cub else v; n=max(2,int(round((t[-1]-t[0])*15))+1); tt=np.linspace(t[0],t[-1],n) if len(t)>n else t
            vv=np.stack([np.interp(tt,t,v[:,q]) for q in range(v.shape[1])],1).astype(np.float32); 
            if v.shape[1]==3 and fit and not any(q in a['name'] for q in('Death','Attack')): vv=(vv-np.linspace(0,1,len(vv))[:,None]*(vv[-1]-vv[0])).astype(np.float32) # stay on the spot, the game moves it
            if v.shape[1]==4: vv/=np.linalg.norm(vv,axis=1,keepdims=True)+1e-9
            if np.ptp(vv,axis=0).max()<1e-4: vv=vv[[0,-1]]; tt=tt[[0,-1]]
            ky=(len(tt),round(float(tt[0]),4),round(float(tt[-1]),4)); tm[ky]=tm.get(ky) or acc((tt-t[0]).astype(np.float32)[:,None],5126,'SCALAR')
            if v.shape[1]==4: S.append(dict(input=tm[ky],output=acc(np.round(vv*32767).astype(np.int16),5122,'VEC4',normalized=True),interpolation='LINEAR'))
            else: S.append(dict(input=tm[ky],output=acc(vv,5126,'VEC3'),interpolation='LINEAR'))
        for c in a['channels']: c['sampler']=us.index(c['sampler'])
        an.append(dict(name=a['name'],channels=a['channels'],samplers=S))
    if gait: # a walk and a run made from the real bones, laid over the breathing pose
        a=[a for a in json.loads(f[20:20+k])['animations'] if a['name']==gait['base']][0]; NM={q.get('name'):i for i,q in enumerate(j['nodes'])}; par={c:i for i,q in enumerate(j['nodes']) for c in q.get('children',[])}
        for nm,cyc,A,B,ph in gait['clips']:
            D=gait['T']; n=int(D*24)+1; tt=np.linspace(0,D,n); ti=acc(tt.astype(np.float32)[:,None],5126,'SCALAR'); S=[];CH=[]; L=gait['legs']; hit={NM[x]:(li,z) for li,l in enumerate(L) for z,x in enumerate(l)}
            for c in a['channels']:
                if c['target']['path'] not in('rotation','translation'): continue
                s=a['samplers'][c['sampler']]; t=rd(s['input']).ravel(); v=rd(s['output']); v=v.reshape(len(t),3,-1)[:,1] if s.get('interpolation')=='CUBICSPLINE' else v; vv=np.stack([np.interp(tt/D*(t[-1]-t[0])+t[0],t,v[:,q]) for q in range(v.shape[1])],1); i=c['target']['node']; rot=c['target']['path']=='rotation'
                if rot and i in hit:
                    li,z=hit[i]; p=2*np.pi*(tt/D*cyc+ph[li]); sw=np.sin(p); lift=np.clip(np.cos(p),0,1)**1.2; hind=li%2==0; th=(-A*sw+A*.12 if z==0 else (B*lift*(1.15 if hind else 1.0) if z==1 else B*.7*lift)); Rp=W0[par[i]][:3,:3]; Rp=RT.from_matrix(Rp/np.linalg.norm(Rp,axis=0)); vv=np.tile(vv[:1],(n,1)); vv=(Rp.inv()*RT.from_rotvec(np.c_[th,0*th,0*th])*Rp*RT.from_quat(vv)).as_quat()
                if rot and i==NM.get(gait['neck']): Rp=W0[par[i]][:3,:3]; Rp=RT.from_matrix(Rp/np.linalg.norm(Rp,axis=0)); th=.06*np.sin(4*np.pi*tt/D*cyc); vv=(Rp.inv()*RT.from_rotvec(np.c_[th,0*th,0*th])*Rp*RT.from_quat(vv)).as_quat()
                if rot:
                    for q in range(1,n):
                        if (vv[q]*vv[q-1]).sum()<0: vv[q]*=-1
                    vv/=np.linalg.norm(vv,axis=1,keepdims=True); S.append(dict(input=ti,output=acc(np.round(vv*32767).astype(np.int16),5122,'VEC4',normalized=True),interpolation='LINEAR'))
                else: S.append(dict(input=ti,output=acc(vv.astype(np.float32),5126,'VEC3'),interpolation='LINEAR'))
                CH.append(dict(sampler=len(S)-1,target=c['target']))
            an.append(dict(name=nm,channels=CH,samplers=S))
    imgs=[];tx_=[];MM=[]
    def im(i,qq): z=io.BytesIO(); i.save(z,'WEBP',quality=qq,method=5); imgs.append(dict(bufferView=view(z.getvalue()),mimeType='image/webp')); tx_.append(dict(extensions=dict(EXT_texture_webp=dict(source=len(imgs)-1)))); return dict(index=len(tx_)-1)
    for i,m in enumerate(j['materials']):
        p=dict(m.get('pbrMetallicRoughness',{})); sg=m.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness',{})
        if 'diffuseTexture' in sg: p['baseColorTexture']=sg['diffuseTexture']
        if 'diffuseFactor' in sg: p['baseColorFactor']=sg['diffuseFactor']
        q=dict(name=m['name'],pbrMetallicRoughness=dict(baseColorFactor=[c*t for c,t in zip(p.get('baseColorFactor',[1,1,1,1]),list(tone.get(m['name'],tone.get('*',(1,1,1))))+[1])],roughnessFactor=.85,metallicFactor=0),doubleSided=True)
        if 'baseColorTexture' in p: t=g.img(p['baseColorTexture']['index']); ab=m.get('alphaMode') in('MASK','BLEND'); t=t.convert('RGBA' if ab else 'RGB'); t=recol(t,m['name']) if recol else t; t.thumbnail((tx,tx),Image.LANCZOS); q['pbrMetallicRoughness']['baseColorTexture']=im(t,84); 
        if m.get('alphaMode') in('MASK','BLEND'): q['alphaMode']='MASK'; q['alphaCutoff']=.4
        if 'normalTexture' in m: t=g.img(m['normalTexture']['index']).convert('RGB'); t.thumbnail((tx//2,tx//2),Image.LANCZOS); q['normalTexture']=im(t,78)
        MM.append(q)
    for x in j['nodes']: x.pop('extras',None)
    d=dict(asset=dict(version='2.0'),scene=j.get('scene',0),scenes=j['scenes'],nodes=j['nodes'],meshes=j['meshes'],skins=j['skins'],animations=an,materials=MM,textures=tx_,images=imgs,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'])
    while len(buf)%4: buf.append(0)
    d['buffers'][0]['byteLength']=len(buf); s=json.dumps(d,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(OUT+name+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(buf))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(buf),0x004E4942)+bytes(buf)); print('OK',name,os.path.getsize(OUT+name+'.glb')//1024,'KB',[a['name'] for a in an])
def hereford(t,n):
    if 'eye' in n: return t
    a=np.asarray(t.convert('RGB')).astype(float); l=a.mean(2,keepdims=True)/255; k=np.clip((l-.18)/.5,0,1); d=np.clip(l/.12,.55,1.25); out=(1-k)*np.array([122,58,30])*d+k*np.array([214,200,178])*np.clip(l/.85,.5,1); return Image.fromarray(out.clip(0,255).astype(np.uint8))
def coach():
    old=G.meshes
    def meshes(self):
        for m in list(old(self)):
            if m['name'].startswith(('Wheel_low','Wheel_con')):
                c=m['V'][m['I']].mean(1); 
                for i,(sx,sz) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
                    k=(np.sign(c[:,0])==sx)&(np.sign(c[:,2])==sz); q=dict(m); q['name']='w%d'%i; q['I']=m['I'][k]; u,iv=np.unique(q['I'],return_inverse=True); q['I']=iv.reshape(-1,3)
                    for a in('V','N','uv'):
                        if q[a] is not None: q[a]=q[a][u]
                    yield q
            else: yield m
    G.meshes=meshes
    W0_=[]
    def sp(m): return m['name'] if m['name'] in('w0','w1','w2','w3') else 'a'
    static('coach','stage',((-1,0,0),(0,1,0),(0,0,-1)),5.03,lambda lo,hi:(0,lo[1],(lo[2]+hi[2])/2-.41*100),40000,1024,axis=2,split=sp)
    G.meshes=old
GUN=((0,0,-1),(0,1,0),(1,0,0))
J_=dict(coach=coach,
 rifle=lambda:static('rifle','winchester',GUN,1.09,lambda lo,hi:(lo[0]+(hi[0]-lo[0])*.262,.32,0),9000,512,{'Material.002':dict(f=[.10,.105,.12,1],r=.34,m=.9)}),
 shotgun=lambda:static('shotgun','shotgun',GUN,1.02,lambda lo,hi:(lo[0]+(hi[0]-lo[0])*.315,.012,0),8000,1024),
 tnt=lambda:static('tnt','tnt',((1,0,0),(0,1,0),(0,0,1)),.55,lambda lo,hi:((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2),3500,512),
 stag=lambda:beast('stag','stag',2.15,9000,('Stand_Eating_01','Stand_Breathing_01','WalkSlow','Sprint','Death_Stand_R01'),1024,tone={'*':(0.62, 0.6, 0.58)},fit=True),
 deer=lambda:beast('deer','stag',1.42,7500,('Stand_Eating_01','Stand_Breathing_01','WalkSlow','Sprint','Death_Stand_R01'),1024,drop=('Chifre',),tone={'*':(0.55, 0.5, 0.45)},fit=True),
 bear=lambda:beast('bear','bear',1.45,9000,('Stand_Eating_01','Stand_Breathing_01','Attack_StandAngry_01_High','Walk','Sprint','Death_Stand_R01'),1024,tone={'*':(0.62, 0.52, 0.44)},fit=True),
 donkey=lambda:beast('donkey','donkey',1.6,12000,('H_Idle_01','H_Walk','H_Gallop','H_Eat','H_Death01'),1024,drop=('Saddle_Base','Saddle'),tone={'*':(0.85, 0.83, 0.8)},fit=True,turn=-math.pi/2),
 cow=lambda:beast('cow','cow',1.75,9546,('idle1','idle2','Death'),1024,tone={'*':(0.72, 0.7, 0.68)},fit=True,recol=hereford,gait=dict(base='Armature|idle1',T=3.6,neck='neck2_010',legs=[['lbl1_02','lbl2_03','twb.L_04'],['lfl1_017','lfl2_018','twf.L_019'],['lbr1_031','lbr2_032','twb.R_033'],['lfr1_021','lfr2_022','twf.R_023']],clips=[('gaitw',3,.40,.55,(0,.25,.5,.75)),('gaitr',6,.62,.9,(0,.45,.12,.57))])),
 bison=lambda:beast('bison','bison',1.95,16000,None,1024,fit=True,tone={'*':(.62,.42,.30)},gait=dict(base='Armature|ArmatureAction',T=4.17,neck='Bone.004_04',legs=[['Bone.014.l_010','Bone.015.l_011','Bone.016.l_012'],['Bone.010.l_06','Bone.011.l_07','Bone.012.l_08'],['Bone.014.r_018','Bone.015.r_019','Bone.016.r_020'],['Bone.010.r_014','Bone.011.r_015','Bone.012.r_016']],clips=[('gaitw',3,.32,.5,(0,.25,.5,.75)),('gaitr',7,.55,.85,(0,.45,.12,.57))])), wolf=lambda:beast('wolf','wolf',.85,14000,('Idle','Walk','Gallop','Sniff','Howl','Snarl','Bite'),1024,('Wolf_Fur',.12,1.5),{'Wolf_Mouth':.5},tone={'Wolf_Fur':(.17,.145,.12),'Wolf_Skin':(.34,.30,.26),'Wolf_Head':(.55,.5,.44)}))
for n in(A_ or J_): J_[n]()

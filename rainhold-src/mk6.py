# chapter four people: Marta (photo scan) and the drowned diver; plus the dredger and the boat (mk5 helpers)
import sys; who=sys.argv[1:]
if 'marta' in who or 'diver' in who:
    from chr import *
    def grab_(f,mp_):
        g=G(f); j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[j['nodes'][k]['name'] for k in S['joints']]; P={}; R={}
        for n,m in zip(nm,ib):
            p=np.linalg.inv(m)[:3,3]; R[re.sub(r'_0\d+$','',n)]=p; t=mp_(n)
            if t and t[1] and t[0] not in P: P[t[0]]=p
        ms=[]; mp=np.array([JN.index(mp_(n)[0]) for n in nm])
        for i,x in enumerate(j['nodes']):
            if 'mesh' not in x: continue
            for p in j['meshes'][x['mesh']]['primitives']:
                if 'JOINTS_0' not in p['attributes']: continue
                mt=j['materials'][p['material']]; A=p['attributes']; V=g.acc(A['POSITION']).astype(float); J=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); W=np.zeros((len(V),len(JN)),np.float32)
                for k in range(4): np.add.at(W,(np.arange(len(V)),mp[J[:,k]]),w[:,k])
                rw={}; 
                for b,n in enumerate(nm):
                    q=((J==b)*w).sum(1); 
                    if q.any(): rw[re.sub(r'_0\d+$','',n)]=q
                ms.append(dict(name=x.get('name',''),V=V,N=g.acc(A['NORMAL']).astype(float),uv=g.acc(A['TEXCOORD_0']).astype(float),I=g.acc(p['indices']).reshape(-1,3).astype(int),W=W/np.maximum(W.sum(1,keepdims=True),1e-6),mat=mt['name'],gm=mt,rw=rw))
        return g,ms,P,R
if 'marta' in who:
    def mr(n):
        n=re.sub(r'_0\d+$','',n) if not re.match(r'(thumb|index|middle|ring|pinky)_0\d_[lr]$',n) else n
        n=re.sub(r'_00$','',n)
        t=dict(hip='pelvis',root='pelvis',spine_01='spine_01',spine_02='spine_02',spine_03='spine_03',neck='neck_01',head='Head').get(n)
        if t: return t,n!='root'
        m=re.match(r'(shoulder|upperarm|lowerarm|hand|upperleg|lowerleg|foot|ball|thigh|calf|toe)(_twist)?_([lr])$',n)
        if m: return dict(shoulder='clavicle',upperleg='thigh',lowerleg='calf',toe='ball').get(m[1],m[1])+'_'+m[3],not m[2]
        m=re.match(r'(thumb|index|middle|ring|pinky)_(0\d|end)_([lr])$',n)
        if m: return f"{m[1]}_{m[2] if m[2]!='end' else '03'}_{m[3]}",m[2]!='end'
        if re.match('jaw|eye|mouth|head',n): return 'Head',False
        return 'pelvis',False
    g,ms,P,R=grab_('src/carla.glb',mr); print({k:v.round(1).tolist() for k,v in R.items() if re.match('jaw|eye|mouth|head',k)}); P['jaw']=R['jaw']; m=ms[0]; V=m['V']; rw=m['rw']; z=np.zeros(len(V)); gw=lambda k:rw.get(k,z)
    H=np.ptp(V[:,1])
    up=np.array([0,1.,0]) ; ax=1
    def D(**k):
        d=np.zeros_like(V)
        for b,v in k.items(): d+=gw(b)[:,None]*np.array(v,float)
        return d
    def blink(a):
        d=np.zeros_like(V)
        for s in 'lr':
            p=R['eye_'+s]; w=gw('eyelid_'+s)+gw('eyelid_end_'+s); q=V-p; c,t=np.cos(a),np.sin(a); r=q.copy(); r[:,1]=q[:,1]*c-q[:,2]*t; r[:,2]=q[:,1]*t+q[:,2]*c; d+=w[:,None]*(r-q)
        return d
    sg=np.sign(R['mouth_l'][0]); jw=(gw('jaw')+gw('jaw_end'))*.62
    side=lambda x,y,zz:D(mouth_l=(sg*x,y,zz),mouth_r=(-sg*x,y,zz))
    mbp=-0*V; mbp=jw[:,None]*np.array([0,.25,0]); 
    m['D']=np.stack([0*V,mbp,jw[:,None]*np.array([0,.15,-.35]),side(-.9,.0,.5),side(.6,0,-.2),0*V,D(jaw=(0,-.12,0)),blink(.62),blink(.22),D(eyebrow_l=(0,.45,0),eyebrow_r=(0,.45,0)),D(eyebrow_l=(-sg*.25,-.35,0),eyebrow_r=(sg*.25,-.35,0)),side(.45,.45,-.2)]).astype(np.float32); m['jw']=jw.astype(np.float32); m['face']='head'; m['mat']='Skin'
    t=tex(g,m['gm'],2048); t['r']=.72; t['m']=0; t['x']=dict(skin=1); t['mask']=False; t['ds']=True
    # the scan's teeth are lit like the outside of a face; inside a mouth they sit in shadow
    from PIL import ImageDraw
    mc=(R['mouth_l']+R['mouth_r'])/2; T_=m['I']; ct=V[T_].mean(1); near=(np.linalg.norm((ct-mc)*np.array([.8,1,.6]),axis=1)<3.6); msk=Image.new('L',(2048,2048),0); dr=ImageDraw.Draw(msk)
    for q in T_[near]: dr.polygon([tuple((m['uv'][k]%1)*2048) for k in q],fill=255)
    a=np.asarray(t['d'].convert('RGB')).astype(np.float32); l=a.mean(2); sa=a.max(2)-a.min(2); tm=(np.asarray(msk)>0)&(l>105)&(sa<62); print('teeth texels',tm.sum()); a[tm]*=np.array([.34,.30,.27]); t['d']=Image.fromarray(a.clip(0,255).astype(np.uint8))
    # her office clothes become a drowned city's: darker, older cloth
    a=np.asarray(t['d'].convert('RGB')).astype(np.float32); l=a.mean(2,keepdims=True); sat=(a.max(2,keepdims=True)-a.min(2,keepdims=True)); cloth=np.clip((22-sat)/12,0,1)*np.clip((215-l)/20,0,1); a=a*(1-cloth)+cloth*(l*.55*np.array([1.05,.92,.78])+np.array([8,5,3])); t['d']=Image.fromarray(a.clip(0,255).astype(np.uint8))
    ew=(gw('eye_l')+gw('eye_end_l')+gw('eye_r')+gw('eye_end_r'))>.6; fe=ew[m['I']].all(1); print('eye faces',fe.sum())
    def sub(T,**k): u,iv=np.unique(T,return_inverse=True); q={a:(m[a][u] if a!='D' else m[a][:,u]) for a in('V','N','uv','W','jw','D')}; q.update(name='p',I=iv.reshape(-1,3),gm=m['gm'],**k); return q
    A_=sub(m['I'][~fe],face='head',mat='Skin'); E_=sub(m['I'][fe],face='eye',mat='Eye'); E_['D']=None; E_['jw']=None; te=tex(g,m['gm'],1024); te.update(r=.12,m=0,x=dict(eye=1),mask=False,n=None)
    build('marta',[A_,E_],P,{'Skin':t,'Eye':te},1.70)
if 'diver' in who:
    def mx(n):
        n=re.sub(r'_0*\d+$','',n) if not n.endswith('Joint') else n; n=n.replace('mixamorig:',''); n=re.sub('_end$','',n); s='_l' if n.startswith('Left') else '_r' if n.startswith('Right') else ''; b=n.replace('Left','').replace('Right','')
        t=dict(Hips='pelvis',Spine='spine_01',Spine1='spine_02',Spine2='spine_03',Neck='neck_01',Head='Head',HeadTop_End='Head',Shoulder='clavicle',Arm='upperarm',ForeArm='lowerarm',Hand='hand',UpLeg='thigh',Leg='calf',Foot='foot',ToeBase='ball',Toe_End='ball').get(b)
        if t: return t+s,'Top' not in b and 'Toe_End' not in b
        m=re.match(r'Hand(Thumb|Index|Middle|Ring|Pinky)(\d)',b)
        return (f"{m[1].lower()}_0{min(3,int(m[2]))}{s}",int(m[2])<4) if m else ('pelvis',False)
    g,ms,P,R=grab_('src/diver.glb',mx); print(sorted(P),{k:P[k].round(0).tolist() for k in('pelvis','spine_01','neck_01','Head','foot_l','hand_l')})
    # put the mesh into its standing pose, in the same units as its bones
    j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); par={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])}
    def loc(n):
        if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
        t=np.eye(4); q=n.get('rotation',[0,0,0,1]); x,y,z,w=q; r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); t[:3,:3]=r*np.array(n.get('scale',[1,1,1])); t[:3,3]=n.get('translation',[0,0,0]); return t
    def wd(i): m_=loc(j['nodes'][i]); return wd(par[i])@m_ if i in par else m_
    JW=[wd(k) for k in S['joints']]; P={}
    for k,mw in zip(S['joints'],JW):
        q=mx(j['nodes'][k]['name'])
        if q[1] and q[0] not in P: P[q[0]]=mw[:3,3]
    MM=np.array([a_@b_ for a_,b_ in zip(JW,ib)]); ii=0
    for x in j['nodes']:
        if 'mesh' not in x: continue
        S2=j['skins'][x.get('skin',0)]; ib2=g.acc(S2['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); MM=np.array([wd(k)@b_ for k,b_ in zip(S2['joints'],ib2)]); assert S2['joints']==S['joints']
        for p in j['meshes'][x['mesh']]['primitives']:
            if 'JOINTS_0' not in p['attributes']: continue
            A=p['attributes']; J_=g.acc(A['JOINTS_0']).astype(int); w_=g.acc(A['WEIGHTS_0']).astype(float); w_/=w_.sum(1,keepdims=True); mm=(MM[J_]*w_[:,:,None,None]).sum(1); q=ms[ii]; ii+=1; q['V']=(mm[:,:3,:3]@q['V'][:,:,None])[:,:,0]+mm[:,:3,3]; n_=(mm[:,:3,:3]@q['N'][:,:,None])[:,:,0]; q['N']=n_/np.linalg.norm(n_,axis=1,keepdims=True)
    print({k:P[k].round(2).tolist() for k in('pelvis','spine_01','neck_01','Head','foot_l','hand_l')}, ms[0]['V'].min(0),ms[0]['V'].max(0))
    for m in ms: print('  ',m['mat'],m['V'].min(0).round(2),m['V'].max(0).round(2))
    a,b=P['spine_01'],P['neck_01']; P.setdefault('spine_02',a+(b-a)*.33); P.setdefault('spine_03',a+(b-a)*.66)
    # one spine bone becomes three
    i1,i2,i3=JN.index('spine_01'),JN.index('spine_02'),JN.index('spine_03')
    for m in ms:
        u=np.clip(((m['V']-a)@(b-a))/((b-a)@(b-a)),0,1); w=m['W'][:,i1].copy(); w1=np.clip(1-u*3,0,1); w3=np.clip(u*3-1,0,1); m['W'][:,i1]=w*w1; m['W'][:,i3]+=w*w3; m['W'][:,i2]+=w*(1-w1-w3); m.pop('rw')
    ms=[m for m in ms if m['mat'] not in('Oxygenators','Rebreathers')]
    M={m['mat']:tex(g,m['gm'],1024 if m['mat'] in('Body','Helmet','Chest_Piece') else 512) for m in ms}
    for k,o in M.items(): o['mask']=False; o['f']=[1.25,1.2,1.12,1]
    ms=[m for m in ms if m['mat'] not in('Oxygenators','Rebreathers')]; M={k:v for k,v in M.items() if k not in('Oxygenators','Rebreathers')}
    build('diver',ms,P,M,2.06)
if 'crab' in who or 'boat' in who:
    src=open('mk5.py').read(); exec(src[:src.index("W=sys.argv[1:]")])
if 'crab' in who:
    M=[o for o in load('crab') if o.data.materials]; s=.27; nm={o.name:o.parent.name for o in M}; X=Matrix.Scale(s,4)@Matrix.Translation((0,0,5.6))
    raw={}
    for o in M: raw[o.name]=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
    legs={1:[],2:[],3:[]}
    def seg(o):
        n=nm[o.name]; P=raw[o.name]
        if n in('Cannon',): return 'cannon'
        if n in('MGunTurret','MGunArm','pCube1'): return 'gun'
        k={'LL1P5':(1,0),'LL2P2':(2,0),'LL3P4':(3,0),'LL1P1':(1,1),'LL2P1':(2,1),'LL3P1':(3,1),'LL1P3':(1,2),'LL2P3':(2,2),'LL3P3':(3,2)}.get(n)
        if k: return k
        if 'PBolts' in n:
            c=P.mean(0); y=c[1]; l=1 if y<-3 else 3 if y>3 else 2; z=c[2]; return (l,0 if z>1.35 else 1 if z>-1.5 else 2)
        return 'body'
    sg={o.name:seg(o) for o in M}; J={'body':(np.array([0,0,0.]),None),'cannon':(np.array([.4,-6.2,-.3]),'body'),'gun':(np.array([0,0,4.]),'body')}
    for l in(1,2,3):
        get=lambda k:np.concatenate([raw[o.name] for o in M if sg[o.name]==(l,k) and 'PBolts' not in nm[o.name]])
        co,u,f=[P[P[:,0]>0] for P in(get(0),get(1),get(2))]; hip=co[co[:,0]<np.percentile(co[:,0],8)].mean(0); kn=u[u[:,2]>u[:,2].max()-2.4]; kn=(kn.min(0)+kn.max(0))/2; an=f[f[:,2]>f[:,2].max()-1.4]; an=(an.min(0)+an.max(0))/2; tip=f[f[:,2]<f[:,2].min()+.3].mean(0); print(l,hip.round(1),kn.round(1),an.round(1),tip.round(1))
        for sd,q in(('L',1),('R',-1)):
            m_=np.array([q,1,1]); J[f'h{l}{sd}']=(hip*m_,'body'); J[f'k{l}{sd}']=(kn*m_,f'h{l}{sd}'); J[f'f{l}{sd}']=(an*m_,f'k{l}{sd}')
    ad=bpy.data.armatures.new('rig'); ao=bpy.data.objects.new('rig',ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for k,(p,pa) in J.items(): e=ad.edit_bones.new(k); h=X@Vector(p); e.head=h; e.tail=h+Vector((0,0,.3)); e.parent=ad.edit_bones[pa] if pa else None; print(k,[round(q,2) for q in h])
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in M:
        P=raw[o.name]; q=sg[o.name]; me=o.data.copy(); me.transform(X@o.matrix_world); o.data=me; o.parent=None; o.matrix_world=Matrix.Identity(4)
        if isinstance(q,str): o.vertex_groups.new(name=q).add(list(range(len(P))),1,'REPLACE')
        else:
            for sd,k in(('L',P[:,0]>0),('R',P[:,0]<=0)):
                ix=[int(i) for i in np.where(k)[0]]
                if ix: o.vertex_groups.new(name=f"{'hkf'[q[1]]}{q[0]}{sd}").add(ix,1,'REPLACE')
    M=[o for o in M if 'Antenna' not in nm[o.name]]; g={}
    for o in M: g.setdefault(o.data.materials[0].name,[]).append(o)
    O=[join(l,'m'+str(i)) for i,l in enumerate(g.values())]
    for o in O: o.parent=ao; m=o.modifiers.new('a','ARMATURE'); m.object=ao
    print(bb(O)); out('crab',[ao]+O,True)
if 'boat' in who:
    M=[o for o in load('boat') if o.data.materials]; bake_xf(M,Matrix.Scale(.0113,4)@Matrix.Translation((0,0,1.9))); O=[join([o for o in M],'boat')]; print(bb(O)); out('boat',O)

# gives a standing, boneless figure a skeleton, soft weights and a detail map. python3 auto.py <name> ...
import sys; WHO=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open('/home/claude/bell/py/people.py').read().split("if 'sorrel' in who:")[0])
import bpy,mathutils,time
from glbw import thin,normals,write
def sym(c,half,**k):
    "joints given once for a figure that faces +x and is even on both sides; third number is the distance from the middle"
    P={}
    for n,(x,y,z) in k.items():
        if z==0: P[n]=(x,y,c)
        else: P[n+'_l']=(x,y,c-z); P[n+'_r']=(x,y,c+z)
    return P
C=dict(
 paladin=dict(H=2.0,P=sym(0,0,pelvis=(.045,.50,0),spine_01=(.045,.58,0),spine_03=(.03,.72,0),neck_01=(.03,.84,0),Head=(.05,.88,0),clavicle=(.02,.81,.035),upperarm=(.01,.80,.145),lowerarm=(.0,.655,.19),hand=(.05,.50,.207),thigh=(.04,.49,.065),calf=(.045,.28,.115),foot=(.015,.075,.125),ball=(.09,.02,.155)),
   cut=lambda x,y,z:(x>.142)&(z<-.09)&(y<.63),cape=lambda x,y,z:(x<-.058-(.75-y)*.07)&(y<.8)&~((y>.56)&(abs(z)>.15)&(x>-.1))),
 inquis=dict(H=1.95,P=sym(0,0,pelvis=(0,.52,0),spine_01=(0,.6,0),spine_03=(-.01,.73,0),neck_01=(-.01,.84,0),Head=(.0,.88,0),clavicle=(-.02,.80,.03),upperarm=(-.02,.775,.115),lowerarm=(-.025,.63,.155),hand=(.005,.49,.177),thigh=(0,.50,.055),calf=(0,.28,.085),foot=(-.02,.075,.10),ball=(.04,.02,.13)),skirt=1),
 execu=dict(H=2.2,P=dict(pelvis=(-.06,.50,.04),spine_01=(-.06,.57,.04),spine_03=(-.08,.72,.04),neck_01=(-.06,.84,.04),Head=(-.03,.87,.04),clavicle_l=(-.09,.80,0),clavicle_r=(-.09,.80,.08),upperarm_l=(-.09,.78,-.115),upperarm_r=(-.09,.78,.19),lowerarm_l=(-.07,.60,-.178),lowerarm_r=(-.08,.61,.287),hand_l=(.075,.535,-.165),hand_r=(-.03,.435,.335),thigh_l=(-.06,.48,-.045),thigh_r=(-.06,.48,.125),calf_l=(-.05,.26,-.12),calf_r=(-.05,.26,.2),foot_l=(-.09,.075,-.145),foot_r=(-.09,.075,.22),ball_l=(0,.02,-.16),ball_r=(0,.02,.24)),
   wl=((-.065,.365,.44),(.165,.575,-.30)),wr=.036,wx=lambda x,y,z:(z<-.265)&(x>.09)),
 king=dict(H=2.05,P=dict(pelvis=(.04,.52,-.07),spine_01=(.03,.6,-.07),spine_03=(.01,.73,-.07),neck_01=(0,.84,-.07),Head=(.03,.87,-.065),clavicle_l=(0,.81,-.105),clavicle_r=(0,.81,-.03),upperarm_l=(-.01,.79,-.21),upperarm_r=(-.01,.79,.075),lowerarm_l=(-.02,.64,-.265),lowerarm_r=(-.02,.64,.125),hand_l=(.01,.49,-.29),hand_r=(.02,.48,.155),thigh_l=(.03,.5,-.135),thigh_r=(.03,.5,-.005),calf_l=(.04,.28,-.175),calf_r=(.04,.28,.045),foot_l=(-.01,.075,-.2),foot_r=(-.01,.075,.08),ball_l=(.06,.02,-.23),ball_r=(.06,.02,.10)),
   wl=((-.06,.545,.105),(.32,.06,.43)),wr=.024,wx=lambda x,y,z:((x>.13)&(y<.36)&(z>.17))|((x>-.02)&(x<.13)&(y>.335)&(y<.48)&(z>.165)),cape=lambda x,y,z:(x<-.052-np.clip(.7-y,0,1)**1.3*.25)&(y<.8)&~((y>.56)&((z>.09)|(z<-.24))&(x>-.09))),
 bone=dict(H=2.05,P=dict(pelvis=(.02,.54,-.01),spine_01=(.02,.61,-.01),spine_03=(.02,.74,-.01),neck_01=(.02,.83,-.01),Head=(.02,.86,.04),clavicle_l=(.05,.80,-.01),clavicle_r=(-.01,.80,-.01),upperarm_l=(.15,.79,-.01),upperarm_r=(-.11,.79,-.01),lowerarm_l=(.225,.64,-.02),lowerarm_r=(-.175,.65,-.03),hand_l=(.25,.51,.03),hand_r=(-.215,.51,.03),thigh_l=(.09,.50,.02),thigh_r=(-.05,.50,-.01),calf_l=(.145,.27,.055),calf_r=(-.105,.28,-.055),foot_l=(.16,.08,.045),foot_r=(-.12,.08,-.095),ball_l=(.19,.02,.11),ball_r=(-.155,.02,-.04)),cut=lambda x,y,z:(x<-.145)&(y<.452)&((y>.09)|(x<-.205))),
 monk=dict(H=1.95,skirt=1,P={**{k:(0,y,z) for k,y,z in (('pelvis',.53,0),('spine_01',.61,0),('spine_03',.74,-.02),('neck_01',.83,-.02),('Head',.87,-.02))},**{k+s:(g*x,y,z) for s,g in(('_l',1),('_r',-1)) for k,x,y,z in(('clavicle',.03,.80,-.03),('upperarm',.125,.77,-.03),('lowerarm',.155,.63,-.03),('hand',.175,.48,.03),('thigh',.05,.51,0),('calf',.085,.28,0),('foot',.095,.075,-.01),('ball',.11,.02,.05))}}),
 judge=dict(H=2.2,skirt=1,P=dict(pelvis=(-.055,.52,-.12),spine_01=(-.055,.60,-.12),spine_03=(-.055,.73,-.12),neck_01=(-.055,.83,-.12),Head=(-.055,.87,-.10),clavicle_l=(-.02,.80,-.12),clavicle_r=(-.09,.80,-.12),upperarm_l=(.09,.78,-.12),upperarm_r=(-.20,.78,-.12),lowerarm_l=(.14,.70,-.05),lowerarm_r=(-.25,.64,-.09),hand_l=(.19,.745,.09),hand_r=(-.30,.51,-.01),thigh_l=(0,.50,-.12),thigh_r=(-.11,.50,-.12),calf_l=(.04,.27,-.12),calf_r=(-.15,.27,-.12),foot_l=(.06,.07,-.13),foot_r=(-.18,.07,-.13),ball_l=(.09,.02,-.06),ball_r=(-.215,.02,-.06)),cut=lambda x,y,z:((x>.03)&(y<.737)&(z>.045)&(z>.075-(.7-y)*0))|((x<-.255)&(y<.462)&(z>-.045))|((x<-.29)&(y<.2))),
 hag=dict(H=2.25,P=dict(pelvis=(0,.53,-.13),spine_01=(0,.60,-.13),spine_03=(0,.73,-.06),neck_01=(-.03,.84,.06),Head=(-.045,.87,.13),clavicle_l=(.03,.81,-.03),clavicle_r=(-.06,.81,-.03),upperarm_l=(.10,.81,-.03),upperarm_r=(-.135,.81,-.03),lowerarm_l=(.225,.70,-.10),lowerarm_r=(-.225,.69,-.10),hand_l=(.29,.55,-.02),hand_r=(-.30,.55,-.02),thigh_l=(.075,.52,-.12),thigh_r=(-.09,.52,-.12),calf_l=(.115,.32,0),calf_r=(-.125,.33,0),foot_l=(.13,.08,-.08),foot_r=(-.13,.08,-.08),ball_l=(.17,.02,0),ball_r=(-.17,.02,0))),
 golem=dict(H=3.0,P=sym(0,0,pelvis=(-.06,.50,0),spine_01=(-.06,.57,0),spine_03=(-.05,.72,0),neck_01=(0,.80,0),Head=(.12,.81,0),clavicle=(-.04,.82,.10),upperarm=(-.04,.80,.27),lowerarm=(-.05,.60,.345),hand=(-.04,.36,.40),thigh=(-.05,.46,.105),calf=(-.04,.26,.145),foot=(-.06,.075,.165),ball=(.05,.03,.20))),
 wren=dict(H=1.74,skip=('weapon',),P=dict(pelvis=(.02,.53,.05),spine_01=(.02,.60,.05),spine_03=(.02,.74,.045),neck_01=(.02,.84,.045),Head=(.02,.88,.06),clavicle_r=(0,.82,.045),clavicle_l=(.04,.82,.045),upperarm_r=(-.06,.81,.04),lowerarm_r=(-.14,.68,.05),hand_r=(-.165,.79,.135),upperarm_l=(.105,.81,.04),lowerarm_l=(.14,.635,.02),hand_l=(.19,.49,.055),thigh_r=(-.02,.51,.05),calf_r=(-.015,.29,.05),foot_r=(-.005,.06,.0),ball_r=(-.02,.015,.05),thigh_l=(.06,.51,.05),calf_l=(.08,.30,.08),foot_l=(.075,.08,.06),ball_l=(.075,.03,.10))),
 hob=dict(H=2.75,P={k:v for k,v in dict(pelvis=(0,.42,-.02),spine_01=(0,.50,-.02),spine_03=(0,.66,-.04),neck_01=(0,.745,.04),Head=(0,.77,.1),clavicle_l=(.05,.73,-.02),clavicle_r=(-.05,.73,-.02),upperarm_l=(.17,.69,-.02),upperarm_r=(-.17,.69,-.02),lowerarm_l=(.262,.49,-.03),lowerarm_r=(-.262,.49,-.03),hand_l=(.29,.35,.05),hand_r=(-.29,.35,.05),thigh_l=(.085,.39,-.02),thigh_r=(-.085,.39,-.02),calf_l=(.15,.215,-.01),calf_r=(-.15,.215,-.01),foot_l=(.155,.065,-.06),foot_r=(-.155,.065,-.06),ball_l=(.19,.02,.04),ball_r=(-.19,.02,.04)).items()}),
 wraith=dict(H=2.15,P=dict(pelvis=(-.005,.54,.005),spine_01=(-.015,.62,.005),spine_03=(-.035,.76,.02),neck_01=(-.02,.86,.01),Head=(.015,.90,-.005),clavicle_r=(-.03,.83,.04),clavicle_l=(-.045,.83,0),upperarm_r=(-.03,.80,.088),upperarm_l=(-.09,.80,-.04),lowerarm_r=(-.045,.655,.146),lowerarm_l=(-.146,.64,-.045),hand_r=(.027,.49,.170),hand_l=(-.127,.50,-.112),thigh_r=(.015,.51,.04),thigh_l=(-.025,.51,-.035),calf_r=(.045,.33,.065),calf_l=(-.02,.345,-.065),foot_r=(-.02,.09,.10),foot_l=(-.09,.09,-.047),ball_r=(.06,.02,.12),ball_l=(-.05,.02,-.10))),
)
TREE=dict(spine_01='pelvis',spine_02='spine_01',spine_03='spine_02',neck_01='spine_03',Head='neck_01',clavicle='spine_03',upperarm='clavicle',lowerarm='upperarm',hand='lowerarm',thigh='pelvis',calf='thigh',foot='calf',ball='foot')
def fingers(P):
    lf=P['thigh_l']-P['thigh_r']; lf[1]=0; lf/=np.linalg.norm(lf); fw=np.cross(lf,[0,1,0])
    for sd in 'lr':
        h=P['hand_'+sd]; d=h-P['lowerarm_'+sd]; d/=np.linalg.norm(d); q=fw-d*(fw@d); q/=np.linalg.norm(q)
        for f,o in (('index',.016),('middle',.005),('ring',-.006),('pinky',-.017)):
            for k in(1,2,3): P[f'{f}_0{k}_{sd}']=h+d*(.032+.017*k)+q*o
        for k in(1,2,3): P[f'thumb_0{k}_{sd}']=h+d*(.012+.013*k)+q*(.02+.006*k)
def keep(o):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_
    n=len(o.data.vertices); E=np.zeros(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); k,l=cc_(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),False); b=np.bincount(l).argmax(); print('  pieces',k)
    if k>1:
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if l[v.index]!=b],context='VERTS'); bm.to_mesh(o.data); bm.free()
def heat(X,I,P,h=.011):
    "distance measured through the flesh, never across a gap"
    from scipy import ndimage as nd; from scipy.sparse import coo_matrix,diags; from scipy.sparse.csgraph import dijkstra,connected_components as cc_
    r=np.random.default_rng(1); A,B_,C_=X[I[:,0]],X[I[:,1]],X[I[:,2]]; ar=np.linalg.norm(np.cross(B_-A,C_-A),axis=1)/2; n=np.maximum(1,(ar/(h*h)*6).astype(int)); k=np.repeat(np.arange(len(I)),n); u=r.random((len(k),2)); f=u.sum(1)>1; u[f]=1-u[f]; q=A[k]+(B_-A)[k]*u[:,:1]+(C_-A)[k]*u[:,1:]; q=np.concatenate([q,X]); lo=q.min(0)-h*4; g=((q-lo)/h).astype(int); S=np.zeros(g.max(0)+5,bool); S[tuple(g.T)]=1; F=S.copy()
    for i in range(S.shape[1]): F[:,i]|=nd.binary_fill_holes(S[:,i])
    id_=-np.ones(F.shape,int); id_[F]=np.arange(F.sum()); E=[];D=[]; ij=np.argwhere(F)
    for d in [(a,b,c) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) if (a,b,c)>(0,0,0)]:
        o=id_[tuple((ij+d).T)]; m=o>=0; E.append(np.c_[np.where(m)[0],o[m]]); D.append(np.full(m.sum(),np.linalg.norm(d)*h))
    E=np.concatenate(E);D=np.concatenate(D); N=len(ij); G_=coo_matrix((np.r_[D,D],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(N,N)).tocsr(); ctr=lo+(ij+.5)*h; kd=cKDTree(ctr); lb=cc_(G_,False)[1]; big=np.bincount(lb).argmax(); print('  flesh',N,'joined',round((lb==big).mean(),3)); W=np.zeros((N,len(JN)),np.float32)
    kid={'pelvis':'spine_01','spine_01':'spine_02','spine_02':'spine_03','spine_03':'neck_01','neck_01':'Head'}
    for n in P:
        if 'clavicle' in n or re.search('_0[123]_[lr]',n): continue
        s=n[-2:] if n[-2:] in('_l','_r') else ''; b=n[:-2] if s else n; a=np.array(P[n]); k=kid.get(b) or {'upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot','foot':'ball'}.get(b,'')+s
        if b=='Head': a=a+[0,.02,0]; t=a+[0,.07,0]
        elif b=='hand': d=a-np.array(P['lowerarm'+s]); d/=np.linalg.norm(d); a=a+d*.012; t=a+d*.06
        elif b=='ball': d=a-np.array(P['foot'+s]); d[1]=0; t=a+d/np.linalg.norm(d)*.03
        else: t=np.array(P[k])
        if b in('upperarm','thigh'): a=a+(t-a)*.12
        src=np.unique(kd.query(a+(t-a)*np.linspace(0,.97,14)[:,None])[1]); d=dijkstra(G_,indices=src,min_only=True,directed=False); d[~np.isfinite(d)]=9; W[:,JN.index(n)]=1/(d+.012)**4
        if b=='spine_03':
            W[:,JN.index(n)]*=1.4
    W/=W.sum(1,keepdims=True); K=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(N,N)).tocsr()+diags(np.ones(N)); K=diags(1/np.asarray(K.sum(1)).ravel())@K
    for _ in range(3): W=K@W
    return ctr,np.asarray(W)
def bake(hi,lo,size=2048,old=None):
    "the fine shapes that thinning took away, kept as a bump picture"
    import tempfile
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; O=[]
    for m in(hi,lo):
        me=bpy.data.meshes.new('m'); me.from_pydata(m['V'].tolist(),[],m['I'].tolist()); uv=me.uv_layers.new(name='uv'); f=m['I'].ravel(); u=m['uv'][f].copy(); u[:,1]=1-u[:,1]; uv.data.foreach_set('uv',u.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(m['N'].tolist()); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); O.append(o)
    im=bpy.data.images.new('n',size,size); im.colorspace_settings.name='Non-Color'; mt=bpy.data.materials.new('m'); mt.use_nodes=True; nd=mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image=im; mt.node_tree.nodes.active=nd; O[1].data.materials.append(mt); O[0].select_set(True); O[1].select_set(True); bpy.context.view_layer.objects.active=O[1]
    sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.render.bake.margin=6; sc.render.bake.use_selected_to_active=True; sc.render.bake.cage_extrusion=.006; sc.render.bake.max_ray_distance=.02; bpy.ops.object.bake(type='NORMAL'); a=np.array(im.pixels[:],np.float32).reshape(size,size,4)[::-1,:,:3]
    if old is not None: q=np.asarray(old.convert('RGB').resize((size,size))).astype(np.float32)/255*2-1; a=a*2-1; a=np.dstack([a[...,0]+q[...,0],a[...,1]+q[...,1],a[...,2]*np.maximum(q[...,2],.2)]); a/=np.linalg.norm(a,axis=2,keepdims=True)+1e-6; a=a*.5+.5
    return Image.fromarray((a*255).clip(0,255).astype(np.uint8))
def multi(name,c):
    g=G(B+f'src/{name}.glb'); L=list(g.meshes()); nm=lambda m:g.j['materials'][m['mat']]['name']; K=[m for m in L if nm(m) not in c['skip']]; wp=[m for m in L if m not in K and len(m['I'])>300] if 0 else [m for m in L if nm(m) in c['skip']]
    V=np.concatenate([m['V'] for m in K]); lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; o0=np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]); P={k:np.array(v,float) for k,v in c['P'].items()}; P['spine_02']=(P['spine_01']+P['spine_03'])/2; fingers(P); ms=[];M={}; off=0;I=[]
    for m in K:
        if m['N'] is None: m['N']=normals(m['V'],m['I'])
        m['V']=(m['V']-o0)/H; I.append(m['I']+off); off+=len(m['V'])
    X=np.concatenate([m['V'] for m in K]); Y,W0=heat(X,np.concatenate(I),P)
    for i,m in enumerate(K):
        D,q=cKDTree(Y).query(m['V'],6); w=1/(D+.002)**2; w/=w.sum(1,keepdims=True); W=(W0[q]*w[...,None]).sum(1); gm=g.j['materials'][m['mat']]; M.setdefault(gm['name'],tex(g,gm,2048)); y=m['V'][:,1]; J=lambda n:JN.index(n)
        if 'coat' in m['name'] : W[:]=0; t=np.clip((.82-m['V'][:,1])/.5,0,1); W[:,J('spine_03')]=np.clip(1-t*2,0,1); W[:,J('pelvis')]=np.clip(t*2,0,1)
        if re.search('shirt|touses|belt',m['name']): ak=[J(n) for n in JN if re.search('arm|hand',n)]; k=y<.735; W[np.ix_(k,ak)]=0; z_=W.sum(1)<1e-3; W[z_,J('pelvis')]=1
        if 'mask' in m['name']: m['V']=m['V']+m['N']*.0045
        if re.search('hood|mask|hair|Eyes|Braid',m['name']): k=y>.86; W[k]=0; W[k,J('Head')]=1
        ms.append(dict(name=m['name'],V=m['V'],N=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9),uv=m['uv'],I=m['I'],W=(W/(W.sum(1,keepdims=True)+1e-9)).astype(np.float32),mat=gm['name'],gm=gm)); print('  ',m['name'],gm['name'],gm.get('alphaMode'),len(m['I']))
        if m['name'].startswith('body55_body'): ms[-1]['face']='plain'; ms[-1]['fp']=(.215,.26)
    for o in M.values(): o['ds']=True; o['f']=[1,1,1,1]
    go(name,ms,{k:v.copy() for k,v in P.items()},M,c['H'],cloth=None)
    if wp:
        m=max(wp,key=lambda m:np.ptp(m['V'],axis=0).max()); v=(m['V']-m['V'].mean(0))/H*c['H']; u=np.linalg.svd(v,full_matrices=False)[2]; Q=np.stack([u[1],u[0],np.cross(u[1],u[0])]); print('  weapon',m['name'],np.ptp(v@Q.T,axis=0).round(2)); gm=g.j['materials'][m['mat']]; t=tex(g,gm,1024); N_=m['N'] if m['N'] is not None else normals(v,m['I']); write(B+f'web/public/w/wp_{name}.glb',[('w_'+name,[dict(V=v@Q.T,N=N_@Q.T,uv=m['uv'],I=m['I'],mat=gm['name'])],None)],{gm['name']:dict(d=t['d'].convert('RGB') if t.get('d') else None,r=.7,m=.2,ds=True)})
for name in WHO:
    if name in('wren',): multi(name,C[name]); continue
    c=C[name]; t0=time.time(); g=G(B+f'src/{name}.glb'); L=list(g.meshes()); mt=g.j['materials'][L[0]['mat']]; print('##',name,'has bumps','normalTexture' in mt)
    off=0; V=[];N=[];U=[];I=[]
    for m in L: V.append(m['V']);N.append(m['N'] if m['N'] is not None else normals(m['V'],m['I']));U.append(m['uv']);I.append(m['I']+off);off+=len(m['V'])
    V,N,U,I=map(np.concatenate,(V,N,U,I)); lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; X=(V-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])/H; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    key=np.c_[np.round(X*2e4),np.round(U*8192)].astype(np.int64); _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); X,N,U,I=X[f],N[f],U[f],iv[I]
    x,y,z=X.T; wp=np.zeros(len(X),bool)
    if 'cut' in c: wp|=c['cut'](x,y,z)
    if 'wl' in c:
        a,b=map(np.array,c['wl']); d=b-a; t=(X-a)@d/(d@d); r=np.linalg.norm(X-a-np.outer(t,d),axis=1); wp|=((r<c['wr'])&(t>-.1)&(t<1.1))|c['wx'](x,y,z)
    P={k:np.array(v,float) for k,v in c['P'].items()}; P['spine_02']=(P['spine_01']+P['spine_03'])/2; fingers(P)
    sel=wp[I].sum(1)>=2; print('  weapon tris',int(sel.sum()),'of',len(I)); wI=I[sel]; I=I[~sel]
    if 'wl' in c:  # crumbs of the weapon left hanging in the air
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_; _,pv=np.unique(np.round(X*2e4).astype(np.int64),axis=0,return_inverse=True); pv=pv.ravel(); J_=pv[I]; n_=pv.max()+1; lb=cc_(coo_matrix((np.ones(2*len(I)),(np.r_[J_[:,0],J_[:,1]],np.r_[J_[:,1],J_[:,2]])),shape=(n_,n_)),False)[1]; tl=lb[J_[:,0]]; ct=np.bincount(tl,minlength=lb.max()+1); nr=np.zeros(lb.max()+1); np.add.at(nr,tl,(r[I[:,0]]<.10)*1.); kill=(nr/np.maximum(ct,1)>.6)&(ct<len(I)*.02); print('  crumbs',int(kill[tl].sum())); I=I[~kill[tl]]
    bm=dict(V=X,N=N,uv=U,I=I); full={k:(v.copy()) for k,v in bm.items()}; low=thin(bm,c.get('tri',30000),.03); print('  thin',len(low['I']),round(time.time()-t0))
    if len(I)>40000: 
        mid=thin(dict(full),700000,.0004); nm=bake(mid,low,old=g.img(mt['normalTexture']['index']) if 'normalTexture' in mt else None)
    else: nm=None
    print('  baked',round(time.time()-t0)); Y,W0=heat(low['V'],low['I'],P); D,i=cKDTree(Y).query(low['V'],6); w=1/(D+.002)**2; w/=w.sum(1,keepdims=True); W=(W0[i]*w[...,None]).sum(1); x,y,z=low['V'].T; J=lambda n:JN.index(n)
    def chain(k,ty):  # hangs from the shoulders, sways with hips and legs a little
        W[k]=0; q=np.clip((ty-y[k])/ty,0,1); kk=np.where(k)[0]; W[kk,J('spine_03')]=np.clip(1-q*2.2,0,1); W[kk,J('pelvis')]=1-W[kk,J('spine_03')]; s=np.clip((q-.45)*1.1,0,.36); sd=np.clip(((low['V'][k]-P['pelvis'])@(P['thigh_l']-P['thigh_r'])/np.linalg.norm(P['thigh_l']-P['thigh_r']))/.1*.5+.5,0,1); W[kk,J('thigh_l')]=s*sd; W[kk,J('thigh_r')]=s*(1-sd); W[kk,J('pelvis')]-=s
    if 'cape' in c: k=c['cape'](x,y,z); print('  cape',int(k.sum())); chain(k,.8)
    if name=='hob':
        a_=[J(n) for n in JN if re.search('arm|hand',n)]; l_=[J(n) for n in JN if re.search('thigh|calf|foot|ball',n)]; q=(np.abs(x)<.212)&(y<.44); W[np.ix_(q,a_)]=0; q=(np.abs(x)>.232)&(y>.12); W[np.ix_(q,l_)]=0
    if c.get('skirt') and name!='inquis':
        lf=P['thigh_l']-P['thigh_r']; lf/=np.linalg.norm(lf); la=(low['V']-P['pelvis'])@lf; lg=[J(n) for n in('calf_l','calf_r','foot_l','foot_r')]; top=.52 if name=='judge' else .5; r=np.minimum(*[np.linalg.norm((low['V']-P['calf_'+q])[:,[0,2]],axis=1) for q in 'lr']); m_=(y<top)&(y>.125)&(r>.047); W[m_,J('thigh_l')]+=W[m_][:,J('calf_l')]; W[m_,J('thigh_r')]+=W[m_][:,J('calf_r')]; W[np.ix_(m_,lg)]=0; hr=np.minimum(*[np.linalg.norm(low['V']-P['hand_'+q],axis=1) for q in 'lr']); a_=(y<top)&(y>.1)&(hr>.085); arm=[J(n) for n in JN if re.search('arm|hand',n)]; q=W[np.ix_(a_,arm)].sum(1); W[np.ix_(a_,arm)]=0; W[a_,J('pelvis')]+=q
    if name=='inquis':
        lg=[J(n) for n in('calf_l','calf_r','foot_l','foot_r')]; k=(y<.5)&(y>.19); up=W[:,lg].sum(1); r=np.minimum(*[np.linalg.norm((low['V']-(P['calf_'+s]))[:,[0,2]],axis=1) for s in 'lr']); m_=k&(r>.045); W[m_,J('thigh_l')]+=W[m_][:,J('calf_l')]; W[m_,J('thigh_r')]+=W[m_][:,J('calf_r')]; W[np.ix_(m_,lg)]=0; a_=k&((np.abs(z)<.152)|(y<.405)); arm=[J(n) for n in JN if re.search('arm|hand',n)]; s=W[np.ix_(a_,arm)].sum(1); W[np.ix_(a_,arm)]=0; W[a_,J('pelvis')]+=s
    W/=W.sum(1,keepdims=True)+1e-9; m=dict(name=name,V=low['V'],N=low['N']/(np.linalg.norm(low['N'],axis=1,keepdims=True)+1e-9),uv=low['uv'],I=low['I'],W=W.astype(np.float32),mat=mt['name'],gm=mt); M={mt['name']:tex(g,mt,2048)}; o=M[mt['name']]; o['ds']=True; o['mask']=False; o['f']=[1,1,1,1]
    if nm is not None: o['n']=nm
    if name=='golem': o['x']=dict(lava=1); o['m']=0; o['r']=.9
    if name=='hag': o['m']=0; o['r']=.45
    if name in('wraith','hob'): o['m']=0; o['r']=.62 if name=='wraith' else .85
    go(name,[m],{k:v.copy() for k,v in P.items()},M,c['H'],cloth=None)
    if len(wI)>2000 and 'wl' in c:
        q,iv=np.unique(wI,return_inverse=True); wm=thin(dict(V=X[q],N=N[q],uv=U[q],I=iv.reshape(-1,3)),5000,.02); a,b=map(np.array,c['wl']); u=(b-a)/np.linalg.norm(b-a); hnd=P['hand_r']+(P['hand_r']-P['lowerarm_r'])*.25; o_=a+u*((hnd-a)@u); v=wm['V']-o_; s_=np.array([0,0,1.])-u*u[2]; s_/=np.linalg.norm(s_); Q=np.stack([np.cross(u,s_),u,s_]); mats={mt['name']:dict(d=o['d'].convert('RGB').resize((1024,1024)),rm=o.get('rm'),r=o.get('r',1),m=o.get('m',1),ds=True)}; write(B+f'web/public/w/wp_{name}.glb',[('w_'+name,[dict(V=v@Q.T*c['H'],N=wm['N']@Q.T,uv=wm['uv'],I=wm['I'],mat=mt['name'])],None)],mats)
    print('  done',round(time.time()-t0),flush=True)

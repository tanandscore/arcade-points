# the unremembered (hood, no face), and the Founder: the city's golden statue. Her wings are a mesh of their own, so they can beat
import re; s=open('/home/claude/rain/mk7.py').read(); exec(s[:s.index("who=sys.argv[1:]")])
U='/mnt/user-data/uploads/'; from PIL import Image
def seg(V,P,Q): P,Q=np.array(P,float),np.array(Q,float); t=np.clip(((V-P)@(Q-P))/((Q-P)@(Q-P)),0,1); return np.linalg.norm(V-(P+t[:,None]*(Q-P)),axis=1)
def lums(a): return a@np.array([.3,.59,.11])
def prune(m,fr=.012): # throw away loose crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,iv=np.unique(np.round(m['V'],4),axis=0,return_inverse=True); iv=iv.ravel(); I=iv[m['I']]; n=iv.max()+1; c=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)); _,l=connected_components(c,False); k=np.bincount(l[I[:,0]],minlength=l.max()+1); keep=k[l[I[:,0]]]>len(I)*fr; print('pruned',(~keep).sum(),'of',len(I)); m['I']=m['I'][keep]; return m
who=sys.argv[1:]
if 'husk' in who:
    J=mir(dict(pelvis=(0,-.10,.08),spine_01=(0,-.11,.18),spine_02=(0,-.12,.28),spine_03=(0,-.13,.40),neck_01=(0,-.11,.60),Head=(0,-.12,.66),top=.95,clavicle_r=(-.05,-.10,.56),upperarm_r=(-.235,-.11,.51),lowerarm_r=(-.285,-.15,.25),hand_r=(-.325,-.24,.03),middle_01_r=(-.318,-.29,-.05),thigh_r=(-.11,-.10,.04),calf_r=(-.19,-.15,-.40),foot_r=(-.235,-.17,-.84),ball_r=(-.25,-.32,-.93)))
    def sm(V,W):
        I=JN.index; z=V[:,2]; x=V[:,0]
        arms=[I(k+s) for s in('_l','_r') for k in('hand','lowerarm','upperarm')]; low=(z<.12)&~((np.abs(x)>.262)&(z>-.16)&(V[:,1]<-.12)&(np.abs(x)<.375)); W[np.ix_(low,arms)]=0
        mid=(np.abs(x)<.20)&(z<.42); W[np.ix_(mid,arms)]=0
        leg=np.zeros(len(V),bool)
        for s_,q in(('l',1),('r',-1)):
            W[np.ix_(x*q<-.02,[I(k+'_'+s_) for k in('hand','lowerarm','upperarm','thigh','calf','foot','ball')])]=0
            d=np.minimum(seg(V,J['thigh_'+s_],J['calf_'+s_]),np.minimum(seg(V,J['calf_'+s_],J['foot_'+s_]),seg(V,J['foot_'+s_],J['ball_'+s_]))); leg|=(d<np.where(z<-.8,.13,.092))&(V[:,1]<-.02)&(x*q>.03)
        cl=(z<.06)&~leg&~((np.abs(x)>.262)&(z>-.16)&(V[:,1]<-.12)&(np.abs(x)<.375)); k=np.clip((z+.95)/1.0,0,1); W[cl]=0; W[cl,I('pelvis')]=.45+.55*k[cl]
        for s_,q in(('l',1),('r',-1)): m=cl&(x*q>=0); W[m,I('thigh_'+s_)]=.55*(1-k[m])*np.clip(np.abs(x[m])/.25,0,1); W[m,I('spine_01')]+=.55*(1-k[m])*(1-np.clip(np.abs(x[m])/.25,0,1))
        bk=(z>.06)&(z<.50)&(V[:,1]>.03); W[bk]=0; W[bk,I('spine_02')]=1
        hd=z>.665; W[hd]=0; W[hd,I('Head')]=1; e=W.sum(1)<1e-3; W[e,I('pelvis')]=1; return fists(V,W,J,.075)
    fingers(J,(0,-1,0),.022)
    f=U+'khaivor__the_riftbound.glb'; o,V,W=skin(f,15000,J,lambda c:False,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); t=tex(g,m['gm'],1536,1024); t['mask']=False
    a=np.asarray(t['d'].convert('RGB').resize((1024,1024),3)).astype(float)/255; b=np.clip((a[...,2]-a[...,0]*1.2-.16)*4,0,1); print('veins',b.mean()); t['e']=Image.fromarray((np.stack([b*.06,b*.24,b*.42],-1)*255).astype(np.uint8)); t['ef']=[1,1,1]; t['f']=[1.9,1.95,2.1,1]; build('husk',[m],YU(J),{'Body':t},1.95)
if 'founder' in who:
    J=dict(pelvis=(0,-.10,-.15),spine_01=(0,-.11,-.08),spine_02=(0,-.11,.0),spine_03=(0,-.11,.08),neck_01=(0,-.09,.185),Head=(0,-.10,.225),top=.335,clavicle_r=(-.03,-.08,.165),upperarm_r=(-.122,-.07,.15),lowerarm_r=(-.165,-.04,-.01),hand_r=(-.220,-.115,-.15),middle_01_r=(-.225,-.135,-.195),clavicle_l=(.03,-.08,.165),upperarm_l=(.122,-.07,.15),lowerarm_l=(.165,-.04,-.01),hand_l=(.218,-.10,-.155),middle_01_l=(.225,-.105,-.20),
     thigh_r=(-.05,-.09,-.17),calf_r=(-.045,-.13,-.43),foot_r=(-.02,-.09,-.72),ball_r=(-.02,-.19,-.80),thigh_l=(.05,-.08,-.17),calf_l=(.05,.01,-.43),foot_l=(.035,.13,-.69),ball_l=(.035,.11,-.79))
    def wing(c):
        x,y,z=abs(c.x),c.y,c.z
        if z>-.15: return y>.035 and (x>.05 or y>.07) and not (z>.05 and y<.05 and x<.10)
        return y>.05+max(0,-.25-z)*.42 and x>.075+max(0,-.25-z)*1.0 and z>-.62
    base=lambda c:(c.z<-.545 and (c.y>.20 or abs(c.x)>.24) and not(c.x<-.30 and c.y<-.30) and not(0<c.x<.34 and c.y<.40 and c.z>-.74 and c.y>.0 and c.z>-.60-(c.y)*.45))
    sw=(np.array([-.222,-.14,-.19]),np.array([-.555,-.54,-.655]))
    def sm(V,W):
        I=JN.index; z=V[:,2]; x=V[:,0]; s=(seg(V,*sw)<.034)&((z<-.205)|(seg(V,(-.29,-.13,-.235),(-.19,-.19,-.235))<.02)); print('sword',s.sum())
        for s_,q in(('l',1),('r',-1)): W[np.ix_(x*q<-.015,[I(k+'_'+s_) for k in('hand','lowerarm','upperarm')])]=0
        arms=[I(k+s_) for s_ in('_l','_r') for k in('hand','lowerarm')]; W[np.ix_((np.abs(x)<.125)|(z<-.27),arms)]=0
        leg=np.zeros(len(V),bool)
        for s_ in 'lr': d=np.minimum(seg(V,J['thigh_'+s_],J['calf_'+s_]),np.minimum(seg(V,J['calf_'+s_],J['foot_'+s_]),seg(V,J['foot_'+s_],J['ball_'+s_]))); leg|=(d<(.044 if s_=='r' else .036))&(z<-.40)
        cl=(z<-.17)&~leg&~s&(np.abs(x)<np.where(z>-.27,.165,.5)); k=np.clip((z+.75)/.55,0,1); T=W[cl][:,[I('thigh_l'),I('thigh_r')]].copy(); W[cl]=0; W[cl,I('pelvis')]=.5+.5*k[cl]
        for q,n in((1,'thigh_l'),(-1,'thigh_r')): m=cl&(x*q>=0); W[m,I(n)]=.5*(1-k[m])
        from scipy.spatial import cKDTree as KT
        low=np.where((z<-.20)&~s)[0]; T=KT(V[low]); _,nb=T.query(V[low],k=14)
        D_={s_:np.minimum(np.minimum(seg(V,J['thigh_'+s_],J['calf_'+s_]),seg(V,J['calf_'+s_],J['foot_'+s_])),seg(V,J['foot_'+s_],J['ball_'+s_])) for s_ in 'lr'}; leg|=(z<-.60)&(np.minimum(D_['l'],D_['r'])<.062)&(np.abs(x)<.085)
        for s_,o_ in(('l','r'),('r','l')): # every boot belongs to one leg
            m=leg&(D_[s_]<=D_[o_]); 
            for k_ in('thigh','calf','foot','ball'): W[m,I(k_+'_'+s_)]+=W[m,I(k_+'_'+o_)]; W[m,I(k_+'_'+o_)]=0
            m2=m&(W[:,[I(k_+'_'+s_) for k_ in('calf','foot','ball')]].sum(1)<.6)&(z<-.45); W[m2]=0; f_=z[m2]<J['foot_'+s_][2]; W[np.where(m2)[0][f_],I('foot_'+s_)]=1; W[np.where(m2)[0][~f_],I('calf_'+s_)]=1
        W0=W.copy()
        for _ in range(8): Wl=W[low]; W[low]=.35*Wl+.65*Wl[nb].mean(1)
        W[leg]=.85*W0[leg]+.15*W[leg]
        hd=(z>.20)&(np.abs(x)<.09); W[hd]*=.15; W[hd,I('Head')]+=.85; e=W.sum(1)<1e-3; W[e,I('pelvis')]=1; W=fists(V,W,J,.045); W[s]=0; W[s,I('hand_r')]=1; return W
    fingers(J,(0,-1,0),.013)
    f=U+'golden_seraph.glb'; o=skin(f,15000,J,wing,only='cut'); g=G(f); n=len(o.data.vertices); V=np.array([v.co[:] for v in o.data.vertices]); W=np.zeros((n,len(JN)),np.float32); W[:,JN.index('spine_03')]=1; w=mesh_(o,V,W,g.j['materials'][0]); w['mat']='Wing'; print('wing verts',n)
    o,V,W=skin(f,26000,J,lambda c:wing(c) or base(c),sm=sm); m=mesh_(o,V,W,g.j['materials'][0])
    def gold(t,k,sz):
        a=np.asarray(t['d'].convert('RGB')).astype(float)/255; l=lums(a)[...,None]; t['d']=Image.fromarray((np.clip(a*(1-k)+l**.9*np.array([1.32,.96,.50])*k,0,1)*255).astype(np.uint8)); return a
    m=prune(m); w=prune(w); t=tex(g,m['gm'],2048,1024); gold(t,.62,0); t['mask']=False; t['m']=.86; t['r']=.62; t['f']=[1.05,.95,.80,1]
    u=tex(g,m['gm'],2048,1024); a=gold(u,.35,0); u['mask']=False; u['m']=.5; u['f']=[.95,.88,.78,1]; b=np.clip((a[...,2]-a[...,0]*.98-.02)*9,0,1)*np.clip((lums(a)-.12)*5,0,1); b=np.asarray(Image.fromarray((b*255).astype(np.uint8)).resize((1024,1024),3)).astype(float)/255; print('eyes',b.mean()); u['e']=Image.fromarray((np.stack([b,b*.62,b*.22],-1)*255).astype(np.uint8)); u['ef']=[1,1,1]; u['x']=dict(wing=[1.72,-.18,1.25])
    P=YU(J); ms,N=build('founder',[m,w],P,{'Body':t,'Wing':u},3.2); wv=w['V']; print('wing box',wv.min(0).round(2),wv.max(0).round(2),'spine3',N['spine_03'].round(3),'hd',N['Head'].round(3))

# the Receiver: crimson plate, a crown of nails, and a sword in each hand
import re; s=open('/home/claude/rain/mk7.py').read(); exec(s[:s.index("who=sys.argv[1:]")])
U='/mnt/user-data/uploads/'; from PIL import Image
def seg(V,P,Q): P,Q=np.array(P,float),np.array(Q,float); t=np.clip(((V-P)@(Q-P))/((Q-P)@(Q-P)),0,1); return np.linalg.norm(V-(P+t[:,None]*(Q-P)),axis=1)
def lums(a): return a@np.array([.3,.59,.11])
def prune(m,fr=.012): # throw away loose crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,iv=np.unique(np.round(m['V'],4),axis=0,return_inverse=True); iv=iv.ravel(); I=iv[m['I']]; n=iv.max()+1; c=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)); _,l=connected_components(c,False); k=np.bincount(l[I[:,0]],minlength=l.max()+1); keep=k[l[I[:,0]]]>len(I)*fr; print('pruned',(~keep).sum(),'of',len(I)); m['I']=m['I'][keep]; return m
def pol(V,P): return np.min([seg(V,a,b) for a,b in zip(P,P[1:])],0)
J=dict(pelvis=(0,.03,.55),spine_01=(0,.03,.60),spine_02=(0,.03,.67),spine_03=(0,.035,.75),neck_01=(0,.02,.84),Head=(0,-.03,.875),top=.965,clavicle_l=(.04,.03,.81),upperarm_l=(.17,.05,.79),lowerarm_l=(.232,.055,.62),hand_l=(.27,.015,.475),middle_01_l=(.268,-.005,.435),clavicle_r=(-.04,.03,.81),upperarm_r=(-.17,.05,.79),lowerarm_r=(-.228,.055,.62),hand_r=(-.262,.012,.475),middle_01_r=(-.25,-.008,.435),
 thigh_l=(.085,.035,.50),calf_l=(.18,.0,.27),foot_l=(.222,.02,.07),ball_l=(.24,-.07,.025),thigh_r=(-.085,.035,.50),calf_r=(-.172,.04,.27),foot_r=(-.205,.075,.07),ball_r=(-.23,.0,.025))
SL=[(.265,.03,.465),(.27,-.07,.40),(.28,-.2,.25),(.29,-.345,.10)]; SR=[(-.265,.03,.46),(-.23,-.07,.39),(-.185,-.25,.30),(-.145,-.43,.175)]
def sm(V,W):
    from scipy.spatial import cKDTree as KT; from scipy.sparse import coo_matrix
    I=JN.index; x,y,z=V.T; O=W.copy(); d=lambda p:np.linalg.norm(V-np.array(p),axis=1)
    l=(x>0)&((pol(V,SL)<.05)&(y<-.085)|(y<-.128)&(pol(V,SL)<.10)&(z<.42)|(d((.268,-.015,.435))<.075)&(z<.485)|(pol(V,SL)<.03)&(y<.0)); r=(x<0)&((pol(V,SR)<.05)&(y<-.085)|(y<-.128)&(pol(V,SR)<.10)&(z<.42)|(d((-.255,-.015,.435))<.075)&(z<.485)|(pol(V,SR)<.03)&(y<.0)); print('blades',r.sum(),l.sum())
    arm={s_:np.minimum(seg(V,J['upperarm_'+s_],J['lowerarm_'+s_]),seg(V,J['lowerarm_'+s_],J['hand_'+s_])) for s_ in 'lr'}
    W[:]=0
    def put(m,k,w=1.): W[m,I(k)]+=w if np.isscalar(w) else w[m]
    cape=(y>.115)&(z<.80)|(y>.10)&(z<.60)&(np.abs(x)>.24)|(y>.16); cape&=~((z<.13)&(y<.135)); 
    legz=z<.36
    # body column
    ks=[('pelvis',.55),('spine_01',.60),('spine_02',.67),('spine_03',.76)]; 
    B=np.zeros((len(V),len(JN))); zz=np.clip(z,.55,.76); hs=[h for _,h in ks]
    for i in range(3): t=np.clip((zz-hs[i])/(hs[i+1]-hs[i]),0,1); m=(zz>=hs[i])&(zz<=hs[i+1]); B[m,I(ks[i][0])]=1-t[m]; B[m,I(ks[i+1][0])]=t[m]
    W+=B
    hd=(z>.865)&(np.hypot(x,y+.035)<.115)|(z>.84)&(y<-.02)&(np.abs(x)<.05); W[hd]=0; put(hd,'Head')
    for s_,q in(('l',1),('r',-1)):
        X=x*q; pa=(X>.105+.25*np.clip(.80-z,0,.3))&(z>.66)&(z<.92)&~cape; a=(arm[s_]<.085)&(X>.165)&(z<.74)&~cape|pa; a&=~(l|r)
        # along the arm: shoulder plate, upper arm, forearm
        t=np.clip((z-.60)/.06,0,1); W[a]=0; W[a,I('upperarm_'+s_)]=t[a]; W[a,I('lowerarm_'+s_)]=1-t[a]
        sh=a&(z>.755); k=np.clip((z-.755)/.09,0,1)*.45; W[sh,I('clavicle_'+s_)]=k[sh]; W[sh,I('upperarm_'+s_)]=1-k[sh]
        g=a&(z<.51); k=np.clip((.51-z)/.03,0,1); W[g,I('lowerarm_'+s_)]=1-k[g]; W[g,I('hand_'+s_)]=k[g]
        L=(X>.0)&(z<.50)&~cape&~a&~l&~r; tab=(np.abs(x)<.085)&(y<-.035)&(z<.52); L&=~tab
        t=np.clip((z-.235)/.06,0,1); W[L]=0; W[L,I('thigh_'+s_)]=t[L]; W[L,I('calf_'+s_)]=1-t[L]
        f=L&(z<.10); k=np.clip((.10-z)/.035,0,1); W[f,I('calf_'+s_)]=1-k[f]; W[f,I('foot_'+s_)]=k[f]
        u=L&(z>.36); k=np.clip((z-.36)/.14,0,1); fa=np.where((X>.15)|(y<-.05),.35,0.); k=np.clip(k+fa,0,1); W[u,I('thigh_'+s_)]=1-k[u]; W[u,I('pelvis')]+=k[u]
    tab=(np.abs(x)<.085)&(y<-.035)&(z<.52)&~l&~r; W[tab]=0; put(tab,'pelvis',.72); W[tab,I('thigh_l')]=.14+.8*x[tab]; W[tab,I('thigh_r')]=.14-.8*x[tab]
    W[cape]=0; t=np.clip((z-.35)/.40,0,1); W[cape,I('spine_03')]=t[cape]; W[cape,I('spine_01')]=(1-t[cape])*.6; W[cape,I('pelvis')]=(1-t[cape])*.4
    W=np.maximum(W,0); W/=np.maximum(W.sum(1),1e-9)[:,None]; W[r]=0; W[r,I('hand_r')]=1; W[l]=0; W[l,I('hand_l')]=1
    F=np.array([p.vertices[:] for p in [q for q in __import__('bpy').data.objects if q.type=='MESH' and len(q.data.vertices)==len(V)][0].data.polygons]); n=len(V); e=np.concatenate([F[:,:2],F[:,1:],F[:,::2]]); A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; hard=r|l
    Xx=np.where(hard[:,None],0,W); A=A.multiply((~hard)[None,:]).tocsr(); dg=np.maximum(np.asarray(A.sum(1)).ravel(),1e-9)[:,None]; has=np.asarray(A.sum(1)).ravel()>0
    for i_ in range(9): k_=(.5*(has&~hard))[:,None]; Xx=Xx*(1-k_)+(A@Xx)/dg*k_
    Xx/=np.maximum(Xx.sum(1),1e-9)[:,None]; return np.where(hard[:,None],W,Xx)
un=lambda a:np.array(a,float)/np.linalg.norm(a)
fingers(J,un((.03,-.70,-.66)),.012); JL={k:v for k,v in J.items() if k.endswith('_l')}; fingers(J,un((.20,-.78,-.50)),.012); J.update(JL)
f='/mnt/user-data/uploads/crimson_death_knight_-_dual_falchions.glb'; o,V,W=skin(f,32000,J,lambda c:False,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); w=m['W'][m['I']]; dd=np.max([np.abs(w[:,a]-w[:,b]).sum(1) for a,b in((0,1),(1,2),(0,2))],0); print('cut',(dd>1.1).sum()); m['I']=m['I'][dd<1.1]; m=prune(m,.004); t=tex(g,m['gm'],2048,1024); t['mask']=False; t['f']=[1.5,1.35,1.35,1]; build('recv',[m],YU(J),{'Body':t},2.0)

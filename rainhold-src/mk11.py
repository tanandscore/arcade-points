# the Understudy: twin blades, one fixed to each hand, and a torn cloak
import re; s=open('/home/claude/rain/mk7.py').read(); exec(s[:s.index("who=sys.argv[1:]")])
U='/mnt/user-data/uploads/'; from PIL import Image
def seg(V,P,Q): P,Q=np.array(P,float),np.array(Q,float); t=np.clip(((V-P)@(Q-P))/((Q-P)@(Q-P)),0,1); return np.linalg.norm(V-(P+t[:,None]*(Q-P)),axis=1)
def lums(a): return a@np.array([.3,.59,.11])
def prune(m,fr=.012): # throw away loose crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,iv=np.unique(np.round(m['V'],4),axis=0,return_inverse=True); iv=iv.ravel(); I=iv[m['I']]; n=iv.max()+1; c=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)); _,l=connected_components(c,False); k=np.bincount(l[I[:,0]],minlength=l.max()+1); keep=k[l[I[:,0]]]>len(I)*fr; print('pruned',(~keep).sum(),'of',len(I)); m['I']=m['I'][keep]; return m
def pol(V,P): return np.min([seg(V,a,b) for a,b in zip(P,P[1:])],0)
J=dict(pelvis=(.13,.13,.10),spine_01=(.15,.14,.19),spine_02=(.16,.13,.28),spine_03=(.13,.08,.38),neck_01=(.06,-.02,.47),Head=(.03,-.08,.52),top=.72,clavicle_r=(.06,.10,.48),upperarm_r=(-.11,.17,.52),lowerarm_r=(-.25,.26,.44),hand_r=(-.265,.03,.575),middle_01_r=(-.265,-.03,.61),clavicle_l=(.17,.0,.48),upperarm_l=(.27,-.08,.47),lowerarm_l=(.42,-.12,.28),hand_l=(.44,-.25,.02),middle_01_l=(.435,-.31,-.06),
 thigh_r=(.04,.06,.03),calf_r=(-.05,-.11,-.28),foot_r=(-.04,.08,-.72),ball_r=(-.11,-.04,-.80),thigh_l=(.21,.14,.03),calf_l=(.26,.19,-.36),foot_l=(.30,.44,-.80),ball_l=(.33,.33,-.90))
SR=[(-.40,-.07,.495),(-.22,.0,.62),(.10,.13,.82),(.53,.195,.93)]; SL=[(.52,-.205,.125),(.37,-.345,-.12),(.225,-.48,-.33),(0,-.62,-.54),(-.375,-.81,-.66)]
def sm(V,W):
    I=JN.index; x,y,z=V.T; r=(pol(V,SR)<.062)&(((x>-.225)|(x<-.32))|(pol(V,SR)<.022)); l=(pol(V,SL)<.062)&((z<-.10)|(z>.03)&(x>.475)&(pol(V,SL)<.034)|(pol(V,SL)<.022)); r|=(pol(V,SR)<np.where((x>-.09)&(x<.14),.066,.085))&(x>-.17)&(z>.655+.32*np.clip(x+.12,0,.25)); l|=(z<-.06)&(y<-.24)&(pol(V,SL)<.15)
    from scipy.spatial import cKDTree as KT; pr=KT(V).query_pairs(.03,output_type='ndarray') # crumbs left inside a blade go with it
    np.savez('/tmp/lb.npz',r=r,l=l); print('blades',r.sum(),l.sum())
    al=np.min([seg(V,J['upperarm_l'],J['lowerarm_l']),seg(V,J['lowerarm_l'],J['hand_l'])],0); ar=np.min([seg(V,J['upperarm_r'],J['lowerarm_r']),seg(V,J['lowerarm_r'],J['hand_r'])],0)
    for d,s_ in((al,'l'),(ar,'r')): W[np.ix_(d>.115,[I(k+'_'+s_) for k in('hand','lowerarm')])]=0
    D_={s_:np.minimum(np.minimum(seg(V,J['thigh_'+s_],J['calf_'+s_]),seg(V,J['calf_'+s_],J['foot_'+s_])),seg(V,J['foot_'+s_],J['ball_'+s_])) for s_ in 'lr'}; leg=(z<.0)&(np.minimum(D_['l'],D_['r'])<np.where(z<-.70,.13,.092))
    for s_,o_ in(('l','r'),('r','l')):
        m=leg&(D_[s_]<=D_[o_])
        for k_ in('thigh','calf','foot','ball'): W[m,I(k_+'_'+s_)]+=W[m,I(k_+'_'+o_)]; W[m,I(k_+'_'+o_)]=0
        W[np.ix_(~leg&(z<-.05),[I(k_+'_'+s_) for k_ in('calf','foot','ball')])]=0
    cape=~leg&~r&~l&(al>.09)&(ar>.09)&((z<.05)|(y>.32)|((x<-.17)&(z<.40))); k=np.clip((z+.55)/.9,0,1); W[cape]=0; W[cape,I('spine_02')]=k[cape]; W[cape,I('pelvis')]=1-k[cape]
    from scipy.spatial import cKDTree as KT
    low=np.where(cape|(~leg&~r&~l&(z<.15)&(al>.09)))[0]; _,nb=KT(V[low]).query(V[low],k=12)
    for _ in range(8): Q=W[low]; W[low]=.35*Q+.65*Q[nb].mean(1)
    hd=(z>.40)&(np.linalg.norm(V-np.array([.02,-.12,.55]),axis=1)<.20)&~r&(ar>.08); W[hd]*=.1; W[hd,I('Head')]+=.9
    e=W.sum(1)<1e-3; W[e,I('pelvis')]=1; W=fists(V,W,J,.065)
    for s_ in 'lr':
        h=[I(k) for k in JN if k.endswith('_'+s_) and any(q in k for q in('index','middle','ring','pinky','thumb'))]; W[:,I('hand_'+s_)]+=W[:,h].sum(1); W[:,h]=0
    W[r]=0; W[r,I('hand_r')]=1; W[l]=0; W[l,I('hand_l')]=1
    # let the weights flow over the surface so nothing is torn between one joint and the next
    for s_ in 'lr': W[:,I('foot_'+s_)]+=W[:,I('ball_'+s_)]; W[:,I('ball_'+s_)]=0
    from scipy.sparse import coo_matrix; F=np.array([p.vertices[:] for p in [q for q in __import__('bpy').data.objects if q.type=='MESH' and len(q.data.vertices)==len(V)][0].data.polygons]); n=len(V); e=np.concatenate([F[:,:2],F[:,1:],F[:,::2],KT(V).query_pairs(3e-4,output_type='ndarray')]); A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; hard=r|l
    X=np.where(hard[:,None],0,W); A=A.multiply((~hard)[None,:]).tocsr(); dg=np.maximum(np.asarray(A.sum(1)).ravel(),1e-9)[:,None]; has=np.asarray(A.sum(1)).ravel()>0
    leg2=leg&(z<-.12)
    for i_ in range(26): Y=(A@X)/dg; k_=np.where(leg2,.12,.6)[:,None]*(has&~hard)[:,None]; X=X*(1-k_)+Y*k_
    X/=np.maximum(X.sum(1),1e-9)[:,None]; W=np.where(hard[:,None],W,X)
    dd=np.abs(W[F[:,0]]-W[F[:,1]]).sum(1); dd=np.maximum(dd,np.abs(W[F[:,1]]-W[F[:,2]]).sum(1)); dd=np.maximum(dd,np.abs(W[F[:,0]]-W[F[:,2]]).sum(1)); print('strained faces',(dd>.8).sum(),(dd>1.2).sum()); return W
un=lambda a:np.array(a,float)/np.linalg.norm(a)
BR=un((.8,.16,.35)); BL=un((-.8,-.56,-.68)); fingers(J,BL,.02); JL={k:v for k,v in J.items() if k.endswith('_l')}; fingers(J,BR,.02); J.update(JL)
f='/mnt/user-data/uploads/soul_harvester__the_twin_blades_reaper_1.glb'; o,V,W=skin(f,32000,J,lambda c:False,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); w=m['W'][m['I']]; dd=np.max([np.abs(w[:,a]-w[:,b]).sum(1) for a,b in((0,1),(1,2),(0,2))],0); m['I']=m['I'][dd<.95]; m=prune(m,.004); t=tex(g,m['gm'],2048,1024); t['mask']=False; t['f']=[3.0,2.9,3.0,1]; build('study',[m],YU(J),{'Body':t},2.0)

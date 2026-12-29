# the Lanternkeeper: a statue without bones, measured from its pictures, skinned with heat. His lantern staff belongs to his right hand
import re; s=open('/home/claude/rain/mk7.py').read(); exec(s[:s.index("who=sys.argv[1:]")])
J=dict(pelvis=(0,.03,-.03),spine_01=(0,.03,.09),spine_02=(0,.04,.22),spine_03=(0,.05,.37),neck_01=(0,.02,.58),Head=(0,-.02,.66),clavicle_r=(-.06,.06,.52),upperarm_r=(-.24,.09,.46),lowerarm_r=(-.336,.03,.17),hand_r=(-.395,-.20,.29),middle_01_r=(-.405,-.27,.33),clavicle_l=(.06,.06,.52),upperarm_l=(.265,.09,.455),lowerarm_l=(.375,.05,.175),hand_l=(.42,-.02,-.09),middle_01_l=(.434,-.04,-.17),thigh_r=(-.13,.02,-.17),calf_r=(-.20,-.01,-.47),foot_r=(-.235,.05,-.84),ball_r=(-.255,-.08,-.93),thigh_l=(.15,.02,-.17),calf_l=(.265,-.01,-.48),foot_l=(.32,.05,-.84),ball_l=(.35,-.08,-.93),top=.86)
A,B=np.array([-.250,-.21,-.95]),np.array([-.448,-.277,.95])
def line(V): t=np.clip(((V-A)@(B-A))/((B-A)@(B-A)),0,1); return np.linalg.norm(V-(A+t[:,None]*(B-A)),axis=1)
def sm(V,W):
    d=line(V); st=(d<np.where(V[:,2]>.56,.13,np.where((V[:,2]<.18)&(V[:,2]>-.42),.075,.055))); print('staff',st.sum())
    legs=[JN.index(k+s) for s in('_l','_r') for k in('hand','lowerarm')]; low=(V[:,2]<-.05)&(np.abs(V[:,0])<.33)&~st; W[np.ix_(low,legs)]=0
    for s_,q in(('l',1),('r',-1)): wrong=V[:,0]*q<.02; W[np.ix_(wrong,[JN.index(k+'_'+s_) for k in('hand','lowerarm','thigh','calf','foot','ball')])]*=.0
    cape=(V[:,1]>.17)&(V[:,2]<.45); k=np.clip((V[:,2]+.6)/1.0,0,1); W[cape]=0; W[cape,JN.index('spine_02')]=k[cape]; W[cape,JN.index('pelvis')]=1-k[cape]
    e=W.sum(1)<1e-3; W[e,JN.index('pelvis')]=1; W=fists(V,W,J,.075); W[st]=0; W[st,JN.index('hand_r')]=1; return W
fingers(J,(0,0,1),.03)
f='src/durn.glb'; o,V,W=skin(f,30000,J,lambda c:c.z<-.66 and line(np.array([c[:]]))[0]<.075 and c.y<-.12,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); t=tex(g,m['gm'],2048,1024); t['mask']=False; t['f']=[1.5,1.5,1.5,1]; build('durn',[m],YU(J),{'Body':t},2.0)

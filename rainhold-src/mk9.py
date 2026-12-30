# the Lineman: a statue without bones, measured from its pictures. Twin axes, one fixed to each hand; the cloak hangs from his back
import re; s=open('/home/claude/rain/mk7.py').read(); exec(s[:s.index("who=sys.argv[1:]")])
J=dict(pelvis=(.12,.02,.10),spine_01=(.13,.01,.21),spine_02=(.16,.0,.33),spine_03=(.19,.0,.47),neck_01=(.21,-.05,.64),Head=(.225,-.12,.71),top=.93,
 clavicle_r=(.10,-.03,.60),upperarm_r=(-.10,-.09,.61),lowerarm_r=(-.295,-.12,.40),hand_r=(-.33,-.25,.08),middle_01_r=(-.32,-.31,.01),clavicle_l=(.30,.02,.60),upperarm_l=(.43,.11,.59),lowerarm_l=(.50,.24,.35),hand_l=(.57,.20,.06),middle_01_l=(.555,.18,-.02),
 thigh_r=(.02,-.05,.05),calf_r=(-.22,-.13,-.37),foot_r=(-.41,-.06,-.74),ball_r=(-.43,-.20,-.91),thigh_l=(.25,.02,.05),calf_l=(.49,.05,-.36),foot_l=(.49,.19,-.74),ball_l=(.60,.09,-.91))
AX=dict(r=(np.array([-.52,-.02,.21]),np.array([.05,-.70,-.21])),l=(np.array([.33,.61,.12]),np.array([.87,-.40,-.15])))
def ln(V,k): A,B=AX[k]; t=((V-A)@(B-A))/((B-A)@(B-A)); c=np.clip(t,-.05,1.12); return t,np.linalg.norm(V-(A+c[:,None]*(B-A)),axis=1)
def axe(V,k):
    t,d=ln(V,k); shaft=(d<.034)&(t>-.06)&(t<1.12)
    return (shaft|((d<.40)&(V[:,1]<-.345)&(V[:,0]<.36))) if k=='r' else (shaft|((d<.42)&(V[:,0]>.655)&(V[:,2]>-.45)&(V[:,2]<.09)&(V[:,1]<.13)))
def sm(V,W):
    ar,al=axe(V,'r'),axe(V,'l'); print('axes',ar.sum(),al.sum()); I=JN.index
    legs=[I(k+s) for s in('_l','_r') for k in('hand','lowerarm')]; low=(V[:,2]<-.06)&~ar&~al; W[np.ix_(low,legs)]=0
    for s_,q in(('l',1),('r',-1)): wrong=(V[:,0]-.13)*q<-.02; W[np.ix_(wrong,[I(k+'_'+s_) for k in('hand','lowerarm','upperarm','thigh','calf','foot','ball')])]=0
    for s_ in 'lr': b=(np.abs(V[:,0]-.13)<.24)&(V[:,2]<.42); W[np.ix_(b,[I('lowerarm_'+s_),I('hand_'+s_)])]=0
    cape=((V[:,1]>.20)&(V[:,0]<.40)&(V[:,2]<.50)&(V[:,2]>-.92))|((V[:,0]<-.44)&(V[:,2]<.12)&(V[:,2]>-.70))|((V[:,1]>.07)&(V[:,2]<.0)&(V[:,0]<.33)&(V[:,2]>-.90)); cape&=~ar&~al
    k=np.clip((V[:,2]+.45)/.8,0,1); W[cape]=0; W[cape,I('spine_02')]=k[cape]; W[cape,I('pelvis')]=1-k[cape]
    cl=(np.abs(V[:,0]-.14)<.17)&(V[:,2]<.02)&(V[:,1]<.0)&~ar; W[cl]*=.35; W[cl,I('pelvis')]+=.65*np.clip((V[cl][:,2]+.7)/.6,0,1)
    e=W.sum(1)<1e-3; W[e,I('pelvis')]=1; W=fists(V,W,J,.085); 
    for m_,h in((ar,'hand_r'),(al,'hand_l')): W[m_]=0; W[m_,I(h)]=1
    return W
fingers(J,(0,0,1),.03)
f=D+'korvaden__the_runebound_axemaster.glb'; o,V,W=skin(f,34000,J,lambda c:False,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); t=tex(g,m['gm'],2048,1024); t['mask']=False
from PIL import Image
a=np.asarray(t['d'].convert('RGB').resize((1024,1024),3)).astype(float)/255; b=np.clip((np.minimum(a[...,2],a[...,1])-a[...,0]*1.25-.10)*5,0,1)*np.clip((a[...,2]-.24)*6,0,1); print('runes',b.mean()); t['e']=Image.fromarray((np.stack([b*.16,b*.72,b],-1)*255).astype(np.uint8)); t['ef']=[1,1,1]; t['f']=[2.6,2.6,2.7,1]; t['m']=.55
build('korv',[m],YU(J),{'Body':t},2.0)

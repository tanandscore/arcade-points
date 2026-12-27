# movement: the full CC0 Universal Animation Library 1 and 2 (with travel) plus sword packs, all on one skeleton
import sys; sys.path.insert(0,'/home/claude/rain'); import os; os.chdir('/home/claude/rain')
from mxr import *
import gzip
from scipy.ndimage import gaussian_filter1d
V='/home/claude/val/'; T_='/home/claude/dl/tv/quaternius/'
F={1:G(T_+'universal-animation-library/Unreal-Godot/UAL1_RM.glb'),2:G(T_+'universal-animation-library-2/Unreal-Godot/UAL2_RM.glb')}
def quatn(q): return q/np.linalg.norm(q,axis=-1,keepdims=True)
def clip(g,name):
    j=g.j; nm=[n.get('name') for n in j['nodes']]; ix={n:i for i,n in enumerate(nm)}; a=[a for a in j['animations'] if a['name']==name][0]; tr={}
    for c in a['channels']: s=a['samplers'][c['sampler']]; tr[(nm[c['target']['node']],c['target']['path'])]=(g.acc(s['input'])[:,0],g.acc(s['output']).astype(float),s.get('interpolation','LINEAR'))
    T=max(t[-1] for t,_,_ in tr.values()); n=max(2,int(round(T*30))+1); ts=np.linspace(0,T,n)
    def rot(b):
        if (b,'rotation') not in tr: return np.tile(np.array(j['nodes'][ix[b]].get('rotation',[0,0,0,1]),float),(n,1))
        t,v,ip=tr[(b,'rotation')]; v=quatn(v if ip!='CUBICSPLINE' else v[1::3]).copy()
        for k in range(1,len(v)):
            if v[k]@v[k-1]<0: v[k]*=-1
        return quatn(np.stack([np.interp(ts,t,v[:,c]) for c in range(4)],1))
    def pos(b):
        if (b,'translation') not in tr: return np.tile(np.array(j['nodes'][ix[b]].get('translation',[0,0,0]),float),(n,1))
        t,v,ip=tr[(b,'translation')]; v=v if ip!='CUBICSPLINE' else v[1::3]; return np.stack([np.interp(ts,t,v[:,c]) for c in range(3)],1)
    from scipy.spatial.transform import Rotation as Ro
    R0=Ro.from_quat(rot('root')); rp=pos('root'); Q=np.stack([rot(b) for b in JN],1); base=Ro.from_quat(j['nodes'][ix['root']].get('rotation',[0,0,0,1]))
    # turn of the root itself goes into the pelvis
    rel=(base.inv()*R0); Q[:,0]=(rel*Ro.from_quat(Q[:,0])).as_quat(); w=R0.apply(pos('pelvis'))+rp
    for k in range(1,n):
        s=np.sign((Q[k]*Q[k-1]).sum(-1)); s[s==0]=1; Q[k]*=s[:,None]
    return Q,w,rp,T
out=bytearray(); C={}
def put(k,Q,pel,root,T,v): 
    n=len(pel); a_=len(out); out.extend(np.round(Q*32767).astype(np.int16).tobytes()); b_=len(out); out.extend(pel.astype(np.float32).tobytes()); c_=len(out); out.extend(root.astype(np.float32).tobytes()); C[k]=[a_,b_,n,round(float(T),4),c_,[round(float(x),3) for x in v]]
W1='BackFlip Climb_Down_Loop Climb_Enter Climb_Exit Climb_Idle_Loop Climb_Left_Loop Climb_Right_Loop Climb_Up_Loop ClimbLedge Crouch_Fwd_Loop Crouch_Idle_Loop Death01 Death02 Dodge_Left Dodge_Right Hit_Chest Hit_Head Hit_Stomach Idle_LookAround_Loop Idle_Loop Idle_Tired_Loop Interact Jog_Fwd_Loop Jog_Bwd_Loop Jog_Left_Loop Jog_Right_Loop Jog_Fwd_LeanL_Loop Jog_Fwd_LeanR_Loop Jump_Land Jump_Loop Jump_Start Kick Push_Loop Roll Sprint_Enter Sprint_Exit Sprint_Loop Swim_Fwd_Loop Sword_Enter Sword_Exit Sword_Idle Turn90_L Turn90_R Walk_Loop'.split()
W2='ClimbUp_1m ClimbUp_2m DoubleJump GetOffWall_2m Hit_Knockback JogToFlip KipUp LayToIdle LiftAir_Idle_Loop LiftAir_Fall NinjaJump_Double NinjaJump_Idle_Loop NinjaJump_Land NinjaJump_Start SafetyVault Slide_Exit Slide_Loop Slide_Start StepUp Sword_Aerial_A Sword_Aerial_A_Rec Sword_Aerial_B Sword_Aerial_Combo_Loop Sword_Aerial_Idle_Loop Sword_Block Sword_Dash Sword_GroundPound Sword_Heavy_A Sword_Heavy_A_Rec Sword_Heavy_B Sword_Heavy_B_Rec Sword_Heavy_C Sword_Heavy_C_Rec Sword_Heavy_D Sword_Heavy_Combo Sword_Light_A Sword_Light_A_Rec Sword_Light_B Sword_Light_B_Rec Sword_Light_C Sword_Light_C_Rec Sword_Light_D Sword_Regular_A Sword_Regular_A_Rec Sword_Regular_B Sword_Regular_B_Rec Sword_Regular_C Sword_UpperCut Turn180_L Turn180_R Walk_Bwd_Loop Walk_L_Loop Walk_R_Loop WallRun_Jump_L WallRun_Jump_R WallRun_L_Loop WallRun_R_Loop'.split()
if __name__=='__main__':
    for g,L in((1,W1),(2,W2)):
        for k in L:
            Q,w,rp,T=clip(F[g],k); r=rp[:,[0,2]]-rp[0,[0,2]]; w=w.copy(); w[:,[0,2]]-=r+rp[0,[0,2]]; v=[0,0]
            if k.endswith('_Loop'): v=r[-1]/T; 
            ry=rp[:,1]-rp[0,1]; print(k,len(w),round(T,2),'root',r[-1].round(2),'rise',ry[-1].round(2),'pel y',w[0,1].round(2),w[-1,1].round(2),'max',w[:,1].max().round(2)); w[:,1]-=ry; r=r if not k.endswith('_Loop') else r*0; put(k,Q,w,np.c_[r,ry if not k.endswith('_Loop') else ry*0],T,[*v,ry[-1]/T if k.endswith('_Loop') else 0])
    # Mixamo sword-and-shield and warden moves for the guards
    def loc(G_):
        Rr=np.array([[1,0,0],[0,0,1],[0,-1,0.]]); q=[]
        for t in JN: p=PAR[t]; q.append(m2q((Rr.T if p in(None,'root') else np.swapaxes(G_[p],1,2))@G_[t]))
        Q=np.stack(q,1)
        for i in range(1,len(Q)): s=np.sign((Q[i]*Q[i-1]).sum(-1)); s[s==0]=1; Q[i]*=s[:,None]
        return Q
    s='sword and shield '; A={}
    for k,c in dict(W_Idle='idle',W_Run='run',W_Walk='walk',W_WalkB='walk (2)',W_WalkL='strafe (2)',W_WalkR='strafe',W_BlockI='block idle').items(): A[k]=('ss',s+c,'L')
    for k,c in dict(W_A1='slash',W_A2='slash (3)',W_A3='slash (4)',W_Combo='slash (2)',W_Lunge='attack (2)',W_Over='attack (3)',W_Leap='attack',W_Stab='attack (4)',W_Kick='kick',W_Hit1='impact (2)',W_Hit2='impact (3)',W_BHit='impact',W_Die1='death',W_Die2='death (2)',W_Taunt='power up').items(): A[k]=('ss',s+c,'M')
    g='great sword '
    for k,c in dict(T_Idle='idle',T_Run='run (2)',T_Walk='walk').items(): A[k]=('gs',g+c,'L')
    for k,c in dict(T_S1='slash',T_S2='slash (3)',T_S3='slash (4)',T_Spin='high spin attack',T_Jump='jump attack',T_Slide='slide attack',T_Hit1='impact (2)',T_Death='two').items():
        if k=='T_Death': c='two handed sword death'; A[k]=('gs',c,'M')
        else: A[k]=('gs',g+c,'M')
    for k,(p,c,kind) in A.items():
        r=ret(p,c); n=len(r['pel']); st=2 if r['dt']<.02 or n>80 else 1; ix=np.arange(0,n,st); T=(ix[-1]-ix[0])*r['dt']; G_={t:r['G'][t][ix] for t in JN}; pel=r['pel'][ix].copy(); n=len(ix); root=np.zeros((n,2)); v=[0,0]
        if kind=='L': d=pel[-1]-pel[0]; v=[d[0]/T,d[2]/T]; pel[:,[0,2]]-=np.linspace(0,1,n)[:,None]*d[[0,2]]; pel[:,[0,2]]-=pel[:,[0,2]].mean(0)
        else:
            q=pel[:,[0,2]]-pel[0,[0,2]]; sm=gaussian_filter1d(np.concatenate([np.repeat(q[:1],12,0),q,np.repeat(q[-1:],12,0)]),2.5,axis=0)[12:-12]; root=sm-sm[0]; pel[:,[0,2]]-=root
        put(k,loc(G_),pel,np.c_[root,np.zeros(n)],T,[*v,0])
    open(V+'web/public/anim.bin','wb').write(bytes(out)); json.dump(dict(j=JN,c=C),open(V+'web/public/anim.json','w'),separators=(',',':')); print(len(C),len(out)/1e6,len(gzip.compress(bytes(out),9))/1e6)

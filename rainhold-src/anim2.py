from mxr import *
import gzip
# key : pack, clip, t0, t1, kind (L loop, S in place, M travels), mirror
A={}
def a(k,p,c,kind='M',t0=0,t1=None,mir=False): A[k]=(p,c,t0,t1,kind,mir)
g='great sword '
for k,c in dict(T_Idle='idle',T_Run='run (2)',T_RunB='run',T_RunL='strafe (3)',T_RunR='strafe (4)',T_Walk='walk',T_WalkB='walk (2)',T_WalkL='strafe',T_WalkR='strafe (2)').items(): a(k,'gs',g+c,'L')
a('T_Idle2','gs',g+'idle (3)','S')
a('T_Idle3','gs',g+'idle (5)','S')
for k,c in dict(T_S1='slash',T_Flurry='slash (2)',T_S2='slash (3)',T_S3='slash (4)',T_Thrust='attack',T_Spin='high spin attack',T_Jump='jump attack',T_Slide='slide attack',T_Kick='kick',T_Power='power up',T_Cast='casting',T_Hit1='impact (2)',T_Hit2='impact (3)',T_Block='blocking',T_BlockI='blocking (2)',T_BlockO='blocking (3)',T_180='180 turn (2)').items(): a(k,'gs',g+c)
A['T_BlockI']=('gs',g+'blocking (2)',0,None,'L',False)
a('T_Draw1','gs','draw a great sword 1');a('T_Draw2','gs','draw a great sword 2');a('T_Death','gs','two handed sword death');a('T_Death2','gs','two handed sword death (2)')
# out of battle
for k,c in dict(U_Idle='idle (3)',U_Idle2='idle (2)',U_Walk='walking',U_Run='running').items(): a(k,'aa',c,'L')
a('U_Stop','aa','run to stop');a('U_TurnL','aa','left turn');a('U_TurnR','aa','right turn');a('U_Land','aa','hard landing')
a('U_Sprint','pm','Standing Sprint Forward','L')
a('Roll','sg','Quick Roll To Run','M',.03,1.2)
# Bram
a('B_Quad','sg','Quad Punch');a('B_Hook','sg','Right Hook');a('B_Upper','sg','Surprise Uppercut','M',.55,2.2);a('B_Knee','sg','Flying Knee Punch Combo');a('B_Hurr','sg','Hurricane Kick')
a('B_Hammer','ax','standing melee attack downward');a('B_Gut','ax','standing react large gut');a('B_HitL','ax','standing react large from left');a('B_Roar','ax','standing taunt battlecry');a('B_Thump','ax','standing taunt chest thump')
A['B_Idle']=('sg','Quad Punch',1.62,2.15,'P',False)
for k,c in dict(B_Run='unarmed run forward',B_RunB='unarmed run back',B_Walk='unarmed walk forward',B_WalkB='unarmed walk back',B_WalkL='standing walk left',B_WalkR='standing walk right',B_UIdle='unarmed idle').items(): a(k,'ax',c,'L')
a('B_Look','ax','unarmed idle looking ver. 2','S')
# Ilse
for k,c in dict(I_Idle='standing idle',I_Run='Standing Run Forward',I_RunB='Standing Run Back',I_RunL='Standing Run Left',I_RunR='Standing Run Right',I_Walk='Standing Walk Forward',I_WalkB='Standing Walk Back',I_WalkL='Standing Walk Left',I_WalkR='Standing Walk Right').items(): a(k,'pm',c,'L')
a('I_Idle2','pm','standing idle 02','S')
for i in(1,2,3): a(f'I_A{i}','pm',f'Standing 1H Magic Attack 0{i}')
a('I_Cast1','pm','Standing 2H Cast Spell 01');a('I_Area1','pm','Standing 2H Magic Area Attack 01');a('I_Area2','pm','Standing 2H Magic Area Attack 02')
for i in(1,2,3,4,5): a(f'I_M{i}','pm',f'Standing 2H Magic Attack 0{i}')
a('I_1H','pm','standing 1H cast spell 01')
for k,c in dict(HitF='Small From Front',HitB='Small From Back',HitL='Small From Left',HitR='Small From Right',BigF='Large From Front',BigB='Large From Back',BigL='Large From Left',BigR='Large From Right',DieB='Death Backward',DieF='Death Forward',DieL='Death Left',DieR='Death Right').items(): a('H_'+k,'pm','Standing React '+c)
# wardens
s='sword and shield '
for k,c in dict(W_Idle='idle',W_Run='run',W_RunB='run (2)',W_RunL='strafe (3)',W_RunR='strafe (4)',W_Walk='walk',W_WalkB='walk (2)',W_WalkL='strafe (2)',W_WalkR='strafe',W_BlockI='block idle').items(): a(k,'ss',s+c,'L')
for k,c in dict(W_A1='slash',W_A2='slash (3)',W_A3='slash (4)',W_Combo='slash (2)',W_Lunge='attack (2)',W_Over='attack (3)',W_Leap='attack',W_Stab='attack (4)',W_Kick='kick',W_Power='power up',W_Hit1='impact (2)',W_Hit2='impact (3)',W_BHit='impact',W_Die1='death',W_Die2='death (2)').items(): a(k,'ss',s+c)
# the big machine
for k,c in dict(M_Idle='mutant breathing idle',M_Walk='mutant walking',M_Run='mutant run').items(): a(k,'cr',c,'L')
for k,c in dict(M_Swipe='mutant swiping',M_Punch='mutant punch',M_Jump='mutant jump attack',M_Roar='mutant roaring',M_Die='mutant dying',M_Flex='mutant flexing muscles').items(): a(k,'cr',c)
import re,os
old=json.load(open('w/anim_old.json')); ob=gzip.open('w/anim_old.bin').read(); assert old['j']==JN
use=set(re.findall(r"'([A-Z][A-Za-z0-9_]+)'",' '.join(open(f'web/src/{f}').read() for f in os.listdir('web/src')))); keep=[k for k in old['c'] if k in use]; N=len(JN)
out=bytearray(); C={}; Q16=lambda q:np.round(q*32767).astype(np.int16).tobytes()
def loc(G_):
    # local rotations in the file's frame : pelvis is stored under a root that lies on its back
    Rr=np.array([[1,0,0],[0,0,1],[0,-1,0.]]); q=[]
    for t in JN: p=PAR[t]; q.append(m2q((Rr.T if p in(None,'root') else np.swapaxes(G_[p],1,2))@G_[t]))
    Q=np.stack(q,1)
    for i in range(1,len(Q)): s=np.sign((Q[i]*Q[i-1]).sum(-1)); s[s==0]=1; Q[i]*=s[:,None]
    return Q
for k in keep:
    o,p,n,T=old['c'][k][:4]; a_=len(out); out+=ob[o:o+n*N*8]; b_=len(out); out+=ob[p:p+n*12]; C[k]=[a_,b_,n,T]
def put(k,G_,pel,T,kind):
    n=len(pel); Q=loc(G_); root=np.zeros((n,2)); v=[0,0]
    if kind=='L': d=pel[-1]-pel[0]; v=[d[0]/T,d[2]/T]; lin=np.linspace(0,1,n)[:,None]*d[[0,2]]; pel=pel.copy(); pel[:,[0,2]]-=lin+0; pel[:,[0,2]]-=pel[:,[0,2]].mean(0)
    elif kind=='M':
        r=pel[:,[0,2]]-pel[0,[0,2]]; sm=gaussian_filter1d(np.concatenate([np.repeat(r[:1],12,0),r,np.repeat(r[-1:],12,0)]),2.5,axis=0)[12:-12]; root=sm-sm[0]; pel=pel.copy(); pel[:,[0,2]]-=root
    a_=len(out); out.extend(Q16(Q)); b_=len(out); out.extend(pel.astype(np.float32).tobytes()); c_=len(out); out.extend(root.astype(np.float32).tobytes()); C[k]=[a_,b_,n,round(float(T),4),c_,[round(float(x),3) for x in v]]
for k,(p,c,t0,t1,kind,mir) in A.items():
    r=ret(p,c,mir); dt=r['dt']; i0=int(round(t0/dt)); i1=len(r['pel'])-1 if t1 is None else min(len(r['pel'])-1,int(round(t1/dt))); st=2 if dt<.02 and i1-i0>100 and kind!='P' and k not in('B_Quad','B_Hook','B_Upper') else 1
    ix=np.arange(i0,i1+1,st)
    if kind=='P': ix=np.r_[ix[::2],ix[::2][-2::-1]]; kind='L'; T=(i1-i0)*2*dt*1.15
    else: T=(ix[-1]-ix[0])*dt
    put(k,{t:r['G'][t][ix] for t in JN},r['pel'][ix],T,kind)
open('web/public/anim.bin','wb').write(gzip.compress(bytes(out),6)); json.dump(dict(j=JN,c=C),open('web/public/anim.json','w'),separators=(',',':')); print(len(keep),keep,len(C),len(out)/1e6,os.path.getsize('web/public/anim.bin')/1e6)
for k in C:
    if len(C[k])>4 and C[k][5]!=[0,0]: print(k,C[k][3],C[k][5],end=' ; ')
exec(open('w/phase.py').read().split('from fk')[0]);import subprocess;subprocess.run(['python3','w/phase.py'],stdout=-3)

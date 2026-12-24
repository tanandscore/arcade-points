from chr import *
from scipy.spatial.transform import Rotation as RR
import gzip
m=json.load(open('web/public/anim.json')); b=gzip.open('web/public/anim.bin').read(); N=len(JN); loc={n:np.linalg.inv(UW[PAR[n]])@UW[n] if PAR[n] else UW[n] for n in JN}
def fk(k):
    o,p,n,T=m['c'][k]; q=np.frombuffer(b,np.int16,n*N*4,o).reshape(n,N,4)/32767.; pp=np.frombuffer(b,np.float32,n*3,p).reshape(n,3); W={}
    root=RR.from_euler('x',-90,degrees=True).as_matrix()
    for j,nm in enumerate(JN):
        R_=RR.from_quat(q[:,j]).as_matrix(); pa=PAR[nm]; pa=pa if pa in JN else None
        if pa is None: W[nm]=(root@R_,pp.astype(float))
        else: P=W[pa]; W[nm]=(P[0]@R_,P[1]+np.einsum('nab,b->na',P[0],loc[nm][:3,3]))
    return W,T
if __name__=='__main__':
    for k in ['Sword_Regular_A','Sword_Regular_A_Rec','Sword_Regular_B','Sword_Regular_B_Rec','Sword_Regular_C','Sword_Regular_Combo','Sword_Heavy_Combo','Sword_Attack','Sword_Dash','Punch_Cross','Punch_Jab','Melee_Hook','Spell_Simple_Shoot','OverhandThrow','TreeChopping_Loop','Zombie_Scratch','Shield_OneShot','Shield_Dash']:
        W,T=fk(k); h=W['hand_r'][1]; v=np.linalg.norm(np.diff(h,axis=0),axis=1)*30; v2=np.linalg.norm(np.diff(W['hand_l'][1],axis=0),axis=1)*30; pk=[i for i in range(1,len(v)-1) if v[i]>=v[i-1] and v[i]>v[i+1] and v[i]>4.]; print(k,T,'R',[(round(i/30,2),round(v[i],1)) for i in pk],'L',[(round(i/30,2),round(v2[i],1)) for i in range(1,len(v2)-1) if v2[i]>=v2[i-1] and v2[i]>v2[i+1] and v2[i]>4],'pelz',W['pelvis'][1][[0,len(h)//2,-1],2].round(2))
    for k in('Walk_Loop','Jog_Fwd_Loop','Sprint_Loop','Crouch_Fwd_Loop','Zombie_Walk_Fwd_Loop','Walk_Formal_Loop'):
        W,T=fk(k); f=W['ball_l'][1]; g=f[:,1]<f[:,1].min()+.02; v=np.diff(f[:,2])*30; print(k,T,'stride speed',-np.median(v[g[:-1]]).round(2))

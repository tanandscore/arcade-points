import sys; sys.path.insert(0,'/home/claude/rain')
from chr import *
import cv2
from scipy.ndimage import gaussian_filter1d
D='/home/claude/mocap/cmu/data/'
def eul(o,a): # degrees, bvh order
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); z=np.zeros_like(c); u=z+1
    return np.stack(dict(X=[u,z,z,z,c,-s,z,s,c],Y=[c,z,s,z,u,z,-s,z,c],Z=[c,-s,z,s,c,z,z,z,u])[o],-1).reshape(-1,3,3)
def bvh(f):
    nm=[];off=[];ch=[];par=[];st=[]; L=open(D+f'{int(f.split("_")[0]):03d}/{f}.bvh').read().split('\n'); i=0
    while 'MOTION' not in L[i]:
        w=L[i].split(); i+=1
        if not w: continue
        if w[0] in('ROOT','JOINT'): nm.append(w[1]);off.append(None);ch.append([]);par.append(st[-1] if st else -1);cur=len(nm)-1
        elif w[0]=='End': nm.append(nm[cur]+'_end');off.append(None);ch.append([]);par.append(cur);cur=len(nm)-1
        elif w[0]=='{': st.append(cur)
        elif w[0]=='}': st.pop(); 
        elif w[0]=='OFFSET': off[st[-1]]=np.array(w[1:4],float)
        elif w[0]=='CHANNELS': ch[st[-1]]=w[2:]
    n=int(L[i+1].split()[1]); dt=float(L[i+2].split()[2]); M=np.array([l.split() for l in L[i+3:i+3+n]],float)[1:]; n=len(M); W=[];P=[];k=0
    R0=[];P0=[]
    for j in range(len(nm)):
        R=np.tile(np.eye(3),(n,1,1)); t=np.tile(off[j],(n,1))
        for c in ch[j]:
            if 'pos' in c: t[:,'XYZ'.index(c[0])]=M[:,k]
            else: R=R@eul(c[0],M[:,k])
            k+=1
        p=par[j]
        if p<0: W.append(R);P.append(t);P0.append(np.zeros(3))
        else: W.append(W[p]@R);P.append(P[p]+np.einsum('nij,j->ni',W[p],off[j]));P0.append(P0[p]+off[j])
    return dict(n=nm,W=np.stack(W,1),P=np.stack(P,1),P0=np.array(P0),dt=dt)
MAP=dict(pelvis='Hips',spine_01='LowerBack',spine_02='Spine',spine_03='Spine1',neck_01='Neck1',Head='Head')
for s,S in(('l','Left'),('r','Right')): MAP.update({f'clavicle_{s}':S+'Shoulder',f'upperarm_{s}':S+'Arm',f'lowerarm_{s}':S+'ForeArm',f'hand_{s}':S+'Hand',f'thigh_{s}':S+'UpLeg',f'calf_{s}':S+'Leg',f'foot_{s}':S+'Foot',f'ball_{s}':S+'ToeBase'})
BC=dict(upperarm='ForeArm',lowerarm='Hand',thigh='Leg',calf='Foot',foot='ToeBase')
LOC={n:Pt[n]-Pt[PAR[n]] if PAR[n] else Pt[n] for n in JN}
def m2q(R):
    from scipy.spatial.transform import Rotation as Ro; s=R.shape[:-2]; return Ro.from_matrix(R.reshape(-1,3,3)).as_quat().reshape(*s,4)
FING=None
def retarget(b,mirror=False,smooth=1.5):
    ix={n:i for i,n in enumerate(b['n'])}; W=b['W'];P=b['P'];n=len(W); sc=Pt['pelvis'][1]/(-(b['P0'][ix['LeftFoot']][1]+b['P0'][ix['RightFoot']][1])/2+1.35); G_={}
    for t in JN:
        s=MAP.get(t)
        if s: 
            A=np.eye(3); k=t[:-2]
            if k in BC and t[-2]=='_':
                S='Left' if t[-1]=='l' else 'Right'; a=b['P0'][ix[S+BC[k]]]-b['P0'][ix[s]]; u=Pt[CHN.get(k,'ball')+'_'+t[-1]]-Pt[t]; A=arc(u,a)
                if k=='foot': u2=u.copy();a2=a.copy(); u2[1]=a2[1]=0; A=arc(u2,a2)
            elif k in('hand','ball') : A=lastA.get('lowerarm_'+t[-1] if k=='hand' else 'foot_'+t[-1])
            if k=='clavicle': A=np.eye(3)
            lastA=globals().setdefault('LA',{}); lastA[t]=A
            G_[t]=W[:,ix[s]]@(A@Rt[t])
        else: p=PAR[t]; G_[t]=G_[p]@(Rt[p].T@Rt[t])
    if mirror:
        F=np.diag([-1.,1,1]); H={}
        for t in JN:
            o=t[:-2]+('_r' if t.endswith('_l') else '_l') if t[-2:] in('_l','_r') else t
            H[t]=F@(G_[o]@Rt[o].T)@F@Rt[t]
        G_=H
    pel=P[:,ix['Hips']]*sc
    if mirror: pel=pel*[-1,1,1]
    if smooth: pel=gaussian_filter1d(pel,smooth,axis=0)
    return dict(G=G_,pel=pel,dt=b['dt'])
def fk(G_,pel):
    X={}
    for t in JN:
        p=PAR[t]; X[t]=pel if t=='pelvis' else X[p]+np.einsum('nij,j->ni',G_[p],Rt[p].T@LOC[t])
    return X
SEG=[('pelvis','spine_02'),('spine_02','neck_01'),('neck_01','Head')]+[(a+s,b+s) for s in('_l','_r') for a,b in(('clavicle','upperarm'),('upperarm','lowerarm'),('lowerarm','hand'),('hand','middle_01'),('pelvis','thigh') if 0 else ('thigh','calf'),('calf','foot'),('foot','ball'))]
def sheet(X,G_,dt,t0,t1,N,out,yaw=35,cell=(150,210),cols=12,sword=True,z=80):
    I=np.linspace(t0/dt,min(t1/dt,len(X['pelvis'])-1),N).astype(int); rows=(N+cols-1)//cols; im=np.full((rows*cell[1],cols*cell[0],3),245,np.uint8); a=np.radians(yaw); c,s=np.cos(a),np.sin(a)
    for q,i in enumerate(I):
        o=X['pelvis'][i]*[1,0,1]; ox,oy=(q%cols)*cell[0]+cell[0]//2,(q//cols)*cell[1]+cell[1]-22
        pr=lambda p:(int(ox+((p-o)[0]*c-(p-o)[2]*s)*z),int(oy-(p[1])*z+((p-o)[0]*s+(p-o)[2]*c)*z*.22))
        for u,v in SEG: cv2.line(im,pr(X[u][i]),pr(X[v][i]),(200,60,30) if v.endswith('_l') else (30,40,210) if v.endswith('_r') else (40,40,40),3,cv2.LINE_AA)
        cv2.circle(im,pr(X['Head'][i]+[0,.09,0]),8,(40,40,40),2,cv2.LINE_AA)
        if sword:
            h=X['hand_r'][i]; f=X['index_01_r'][i]-X['pinky_01_r'][i]; f/=np.linalg.norm(f); m=(X['index_01_r'][i]+X['pinky_01_r'][i])/2; cv2.line(im,pr(m),pr(m+f*1.0),(150,150,0),2,cv2.LINE_AA)
        cv2.putText(im,f'{i*dt:.2f}',(ox-60,oy+18),0,.42,(90,90,90),1,cv2.LINE_AA)
    cv2.imwrite(out,im)
if __name__=='__main__':
    f=sys.argv[1]; b=bvh(f); r=retarget(b); X=fk(r['G'],r['pel']); T=len(r['pel'])*r['dt']; t0=float(sys.argv[2]) if len(sys.argv)>2 else 0; t1=float(sys.argv[3]) if len(sys.argv)>3 else T; N=int(sys.argv[4]) if len(sys.argv)>4 else 48
    sheet(X,r['G'],r['dt'],t0,t1,N,f'/tmp/m_{f}.png',yaw=float(sys.argv[5]) if len(sys.argv)>5 else 35)

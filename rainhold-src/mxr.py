import sys; sys.path.insert(0,'/home/claude/rain')
from moc import *
import pickle
MX=dict(pelvis='Hips',spine_01='Spine',spine_02='Spine1',spine_03='Spine2',neck_01='Neck',Head='Head')
for s,S in(('l','Left'),('r','Right')):
    MX.update({f'clavicle_{s}':S+'Shoulder',f'upperarm_{s}':S+'Arm',f'lowerarm_{s}':S+'ForeArm',f'hand_{s}':S+'Hand',f'thigh_{s}':S+'UpLeg',f'calf_{s}':S+'Leg',f'foot_{s}':S+'Foot',f'ball_{s}':S+'ToeBase'})
    for a in('index','middle','ring','pinky','thumb'):
        for k in(1,2,3): MX[f'{a}_0{k}_{s}']=f'{S}Hand{a.title()}{k}'
_c={}
def pk(p):
    if p not in _c: _c[p]=pickle.load(open(f'/home/claude/mocap/mx/{p}.pkl','rb'))
    return _c[p]
def ortho(M): u,_,v=np.linalg.svd(M); return u@v
def src(p,k):
    q=pk(p)[k]; W=q['W'];rest=q['rest']; ix={n:i for i,n in enumerate(q['n'])}
    return ortho(W[...,:3,:3]),W[...,:3,3],ortho(rest[:,:3,:3]),rest[:,:3,3],ix
CH2=dict(CHN); CH2.update(foot='ball')
_A={}
def align(rP,ix):
    A={}
    for t in JN:
        k=t[:-2]; s=t[-2:]
        if s not in('_l','_r'): A[t]=np.eye(3); continue
        c=CH2.get(k)
        if c is None or c.endswith('leaf'):
            A[t]=A.get({'hand':'lowerarm','ball':'foot'}.get(k,k[:-1]+'2')+s,np.eye(3)); continue
        a=rP[ix[MX[c+s]]]-rP[ix[MX[t]]]; u=Pt[c+s]-Pt[t]
        if k=='foot': a=a*[1,0,1]; u=u*[1,0,1]
        A[t]=arc(u,a)
    for s in('_l','_r'): # palms agree too
        def fr(P,g): 
            f=g('middle_01'+s)-g('hand'+s); x=g('index_01'+s)-g('pinky_01'+s); f=f/np.linalg.norm(f); x=x-f*(x@f); x/=np.linalg.norm(x); return np.stack([x,f,np.cross(x,f)],1)
        A['hand'+s]=fr(0,lambda n:rP[ix[MX[n]]])@fr(0,lambda n:Pt[n]).T
        for a in('index','middle','ring','pinky'):
            for k in(1,2,3):
                t=f'{a}_0{k}{s}'; q=A['hand'+s]; c=CHN.get(t[:-2])
                if k<3: u=q@(Pt[f'{a}_0{k+1}{s}']-Pt[t]); v=rP[ix[MX[f'{a}_0{k+1}{s}']]]-rP[ix[MX[t]]]; A[t]=arc(u,v)@q
                else: A[t]=A[f'{a}_02{s}']
    return A
def ret(p,k,mirror=False):
    R,P,rR,rP,ix=src(p,k); 
    if 'A' not in _A: _A['A']=align(rP,ix)
    A=_A['A']; G_={}
    for t in JN: i=ix[MX[t]]; G_[t]=R[:,i]@rR[i].T@(A[t]@Rt[t])
    sc=Pt['pelvis'][1]/rP[ix['Hips']][1]; pel=P[:,ix['Hips']]*sc
    if mirror:
        F=np.diag([-1.,1,1]); G_={t:F@(G_[o]@Rt[o].T)@F@Rt[t] for t in JN for o in[t[:-2]+('_r' if t.endswith('_l') else '_l') if t[-2:] in('_l','_r') else t]}; pel=pel*[-1,1,1]
    return dict(G=G_,pel=pel,dt=1/pk(p)[k]["fps"])
if __name__=='__main__':
    p=sys.argv[1]; names=sys.argv[3:]; r_=[]
    for k in names:
        r=ret(p,k); X=fk(r['G'],r['pel']); n=len(r['pel']); sheet(X,r['G'],r['dt'],0,n*r["dt"],min(24,n),'/tmp/q.png',cols=12); i=cv2.imread('/tmp/q.png'); cv2.putText(i,k,(4,16),0,.55,(0,0,200),2); r_.append(i)
    cv2.imwrite(sys.argv[2],np.vstack(r_))

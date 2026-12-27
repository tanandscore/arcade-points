# the heroine: one download of clothes and skin without bones, given a skeleton
import sys; sys.argv=['x']; exec(open('/home/claude/bell/py/auto.py').read().split('def multi(')[0])
import shutil
V_='/home/claude/val/'; g=G(V_+'glb/maki.glb'); L=list(g.meshes()); nm=lambda m:g.j['materials'][m['mat']]['name']; K=[m for m in L if nm(m) not in('Bow_Arrow','Quiver') and 'Leather' not in m['name']]
A=np.concatenate([m['V'] for m in K]); lo,hi=A.min(0),A.max(0); H=hi[1]-lo[1]; o0=np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])
P=dict(pelvis=(-.012,.535,-.07),spine_01=(-.012,.60,-.07),spine_03=(-.014,.735,-.075),neck_01=(-.015,.822,-.077),Head=(-.012,.862,-.066),clavicle_l=(.012,.795,-.072),clavicle_r=(-.04,.795,-.072),upperarm_l=(.074,.782,-.074),upperarm_r=(-.100,.782,-.074),lowerarm_l=(.092,.655,-.022),lowerarm_r=(-.104,.650,-.022),hand_l=(.094,.592,.098),hand_r=(-.022,.600,.062),thigh_l=(.045,.515,-.07),thigh_r=(-.069,.515,-.07),calf_l=(.055,.285,-.062),calf_r=(-.082,.285,-.062),foot_l=(.060,.050,-.072),foot_r=(-.090,.050,-.072),ball_l=(.062,.012,-.005),ball_r=(-.092,.012,-.005))
P={k:np.array(v,float) for k,v in P.items()}; P['spine_02']=(P['spine_01']+P['spine_03'])/2; fingers(P)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); off=0; I=[]
for m in K: m['V']=(m['V']-o0)/H
# she looks over her shoulder in the file: bring the head round to the front
ey=[m for m in K if nm(m)=='Eyes'][0]['V']; e1=ey[ey[:,0]<np.median(ey[:,0])].mean(0); e2=ey[ey[:,0]>=np.median(ey[:,0])].mean(0); d=e2-e1; yaw=np.arctan2(-d[2],d[0]); print('head turned',np.degrees(yaw).round(1),e1.round(3),e2.round(3)); c0=np.array([-.013,0,-.066])
for m in K:
    v=m['V']; n=nm(m)
    if n in('Head','Eyes','Hood'):
        w=ss(.822,.872,v[:,1]) if n!='Eyes' else np.ones(len(v))
        if n=='Hood': w=ss(.80,.875,v[:,1])
        a=-yaw*w; q=v-c0; m['V']=np.c_[q[:,0]*np.cos(a)+q[:,2]*np.sin(a),q[:,1],-q[:,0]*np.sin(a)+q[:,2]*np.cos(a)]+c0; N=m['N']; m['N']=np.c_[N[:,0]*np.cos(a)+N[:,2]*np.sin(a),N[:,1],-N[:,0]*np.sin(a)+N[:,2]*np.cos(a)]
    I.append(m['I']+off); off+=len(v)
X=np.concatenate([m['V'] for m in K]); Y,W0=heat(X,np.concatenate(I),P); ms=[];M={}; J=lambda n:JN.index(n); arm=[J(n) for n in JN if re.search('arm|hand|clav',n)]
big=dict(Head=1024,Jecket=1024,Hood=1024,Pants=1024,Boots=512,Gloves=512,Wrestle=512,Body=256,Eyes=512)
for m in K:
    n=nm(m); D,q=cKDTree(Y).query(m['V'],6); w=1/(D+.002)**2; w/=w.sum(1,keepdims=True); W=(W0[q]*w[...,None]).sum(1); x,y,z=m['V'].T
    if n in('Pants','Wrestle','Boots'): W[:,arm]=0
    if n=='Jecket':
        W[:,arm]=0; W/=W.sum(1,keepdims=True)+1e-9; v=m['V']; sl=np.zeros(len(v))
        for s in('_l','_r'):
            u=P['upperarm'+s];e=P['lowerarm'+s]; ax=e-u; t=(v-u)@ax/(ax@ax); r=np.linalg.norm(v-u-np.clip(t,0,1.1)[:,None]*ax,axis=1); sg=1 if s=='_l' else -1; k=ss(-.12,.38,t)*(r<.060)*ss(.050,.072,sg*(v[:,0]+.013)); k[(v[:,1]<.664)]=0; W*=(1-k)[:,None]; W[:,J('upperarm'+s)]+=k*.94; W[:,J('clavicle'+s)]+=k*.06; c=ss(.30,-.35,t)*ss(.03,.07,sg*(v[:,0]+.013))*(v[:,1]>.74)*(1-k)*.55; W*=(1-c)[:,None]; W[:,J('clavicle'+s)]+=c
        from scipy.sparse import coo_matrix,diags; key=np.round(v*4e4).astype(np.int64); _,f_,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); T=iv[m['I']]; e_=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; N_=len(f_); A_=coo_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(N_,N_)).tocsr(); A_.data[:]=1; A_=A_+diags(np.ones(N_)*2); A_=diags(1/np.asarray(A_.sum(1)).ravel())@A_; Q_=W[f_]
        for _ in range(9): Q_=A_@Q_
        W=np.asarray(Q_)[iv]
    if n=='Hood':
        W[np.ix_(np.ones(len(y),bool),[J(a+s) for a in('lowerarm','hand') for s in('_l','_r')])]=0; h=ss(.825,.862,y)[:,None]; W=W/(W.sum(1,keepdims=True)+1e-9)*(1-h); W[:,J('Head')]+=h[:,0]
    if n in('Gloves','Body'):
        l=x>.058; W[:]=0
        for s,k in(('_l',l),('_r',~l)):
            u=P['upperarm'+s];e=P['lowerarm'+s];h_=P['hand'+s]; v=m['V'][k]; a=(v-e)@(h_-e)/((h_-e)@(h_-e)); b=(v-e)@(u-e)/((u-e)@(u-e)); hw=ss(.86,1.1,a); uw=ss(-.10,.22,b-a*.6); ii=np.where(k)[0]; W[ii,J('hand'+s)]=hw; W[ii,J('upperarm'+s)]=(1-hw)*uw; W[ii,J('lowerarm'+s)]=(1-hw)*(1-uw)
    if n=='Head': h=ss(.832,.868,y)[:,None]; k=[J('neck_01'),J('spine_03'),J('Head')]; W[:]=0; W[:,J('Head')]=h[:,0]; r=1-h[:,0]; t=ss(.812,.835,y); W[:,J('neck_01')]=r*t; W[:,J('spine_03')]=r*(1-t)
    if n=='Eyes': W[:]=0; W[:,J('Head')]=1
    W/=W.sum(1,keepdims=True)+1e-9; gm=g.j['materials'][m['mat']]
    if n not in M: M[n]=tex(g,gm,big[n])
    q=dict(name=m['name'],V=m['V'],N=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9),uv=m['uv'],I=m['I'],W=W.astype(np.float32),mat=n,gm=gm); q['face']={'Head':'head','Eyes':'eye'}.get(n)
    if n in('Gloves','Pants','Boots'): simp(q,.45 if n!='Pants' else .5)
    if n in('Body','Head'): simp(q,.5 if n=='Body' else .38)
    ms.append(q); print(m['name'],n,len(q['I']))
for o in M.values(): o['f']=[1,1,1,1]; o['mask']=False
for k in('Jecket','Hood','Wrestle'): M[k]['ds']=True; M[k]['m']=M[k].get('m',1)
M['Head']['x']=M['Body']['x']=dict(skin=1); M['Head']['r']=.55; M['Body']['r']=.55; M['Eyes']['x']=dict(eye=1)
build('maki',ms,P,M,1.70,cloth=dict(n=10,l=2,y0=lambda N:N['pelvis'][1]+.0,pick=lambda m:m['mat']=='Jecket',bl=.10))
os.makedirs(V_+'web/public/c',exist_ok=True); shutil.move('/home/claude/rain/web/public/c/maki.glb',V_+'web/public/c/maki.glb'); print(os.path.getsize(V_+'web/public/c/maki.glb')/1e6)

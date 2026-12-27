# the heroine: hooded cloak, wrapped arms and the broken chains still on her wrists
import sys; sys.argv=['x']; src=open('/home/claude/val/py/guards.py').read(); a=src.index("if 'sable' in WHO_:"); b=src.index("def skinned("); c=src.index("if 'brute' in WHO_:"); exec(src[:a]+src[b:c]); from collections import defaultdict
g=G(V_+'glb/witch.glb'); j=g.j; S=j['skins'][0]; ib=g.acc(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
par={}; 
for i,x in enumerate(j['nodes']):
    for k in x.get('children',[]): par[k]=i
def loc(x):
    if 'matrix' in x: return np.array(x['matrix'],float).reshape(4,4).T
    M=np.eye(4); q=x.get('rotation',[0,0,0,1]); X,Y,Z,w=q; R_=np.array([[1-2*(Y*Y+Z*Z),2*(X*Y-Z*w),2*(X*Z+Y*w)],[2*(X*Y+Z*w),1-2*(X*X+Z*Z),2*(Y*Z-X*w)],[2*(X*Z-Y*w),2*(Y*Z+X*w),1-2*(X*X+Y*Y)]]); M[:3,:3]=R_*np.array(x.get('scale',[1,1,1])); M[:3,3]=x.get('translation',[0,0,0]); return M
def world(i):
    M=loc(j['nodes'][i])
    while i in par: i=par[i]; M=loc(j['nodes'][i])@M
    return M
JW=np.array([world(k) for k in S['joints']]); nm=[re.sub(r'_0*\d+$','',j['nodes'][k]['name']) for k in S['joints']]
mp=lambda n:{'spine_01':'spine_01','spine_02':'spine_01','spine_03':'spine_02','spine_04':'spine_03','spine_05':'spine_03','neck_02':'neck_01','head':'Head'}.get(n) or re.sub(r'_twist_0\d','',re.sub(r'_metacarpal','_01',n))
P={}; idx=[]
for n,M in zip(nm,JW):
    t=mp(n); idx.append(J(t) if t in JN else J('pelvis'))
    if t in JN and t not in P: P[t]=M[:3,3]
idx=np.array(idx); ms=[]; A4=lambda V,M:V@M[:3,:3].T+M[:3,3]
for i,x in enumerate(j['nodes']):
    if 'mesh' not in x: continue
    me=j['meshes'][x['mesh']]
    for p in me['primitives']:
        mt=j['materials'][p['material']]; A=p['attributes']; V=g.acc(A['POSITION']).astype(float); I=g.acc(p['indices']).reshape(-1,3).astype(int); N=g.acc(A['NORMAL']).astype(float); W=None
        if 'skin' in x:
            Jn=g.acc(A['JOINTS_0']).astype(int); w=g.acc(A['WEIGHTS_0']).astype(float); w/=np.maximum(w.sum(1,keepdims=True),1e-9); B_=JW@ib; Vw=np.zeros_like(V);Nw=np.zeros_like(V); W=np.zeros((len(V),len(JN)),np.float32)
            for k in range(4): M=B_[Jn[:,k]]; Vw+=w[:,k,None]*(np.einsum('nij,nj->ni',M[:,:3,:3],V)+M[:,:3,3]); Nw+=w[:,k,None]*np.einsum('nij,nj->ni',M[:,:3,:3],N); np.add.at(W,(np.arange(len(V)),idx[Jn[:,k]]),w[:,k])
            V,N=Vw,Nw
        else: M=world(i); V=A4(V,M); N=N@np.linalg.inv(M[:3,:3])
        ms.append(dict(name=me['name'],V=V,N=N,uv=g.acc(A['TEXCOORD_0']).astype(float),I=I,W=W,mat=mt['name'],gm=mt)); print(me['name'],mt['name'],len(I),V.min(0).round(2),V.max(0).round(2))
for m in ms: nn(m)
print({k:v.round(2) for k,v in P.items() if '_0' not in k})
if __name__=='__main__' and 1: exec(open('/home/claude/val/py/sera2.py').read())

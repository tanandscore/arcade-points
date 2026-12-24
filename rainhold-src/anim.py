import sys; sys.path.insert(0,'/home/claude/rain')
from chr import *
out=bytearray(); C={}
def quatn(q): return q/np.linalg.norm(q,axis=-1,keepdims=True)
for f in('UAL1','UAL2'):
    g=G(f'src/{f}_Standard.glb'); j=g.j; nm=[n.get('name') for n in j['nodes']]; ix={n:i for i,n in enumerate(nm)}
    for a in j['animations']:
        tr={}
        for c in a['channels']: s=a['samplers'][c['sampler']]; tr[(nm[c['target']['node']],c['target']['path'])]=(g.acc(s['input'])[:,0],g.acc(s['output']).astype(float),s.get('interpolation','LINEAR'))
        T=max(t[-1] for t,_,_ in tr.values()); n=max(2,int(round(T*30))+1); ts=np.linspace(0,T,n); Q=np.zeros((n,len(JN),4)); rt=np.zeros((n,3)); pt=np.zeros((n,3))
        for b,bn in enumerate(JN):
            base=np.array(j['nodes'][ix[bn]].get('rotation',[0,0,0,1]),float)
            if (bn,'rotation') in tr:
                t,v,ip=tr[(bn,'rotation')]; v=quatn(v if ip!='CUBICSPLINE' else v[1::3]).copy()
                for k in range(1,len(v)):
                    if v[k]@v[k-1]<0: v[k]*=-1
                Q[:,b]=quatn(np.stack([np.interp(ts,t,v[:,c]) for c in range(4)],1))
            else: Q[:,b]=base
        def pos(b):
            base=np.array(j['nodes'][ix[b]].get('translation',[0,0,0]),float)
            if (b,'translation') in tr: t,v,ip=tr[(b,'translation')]; return np.stack([np.interp(ts,t,v[:,c]) for c in range(3)],1)
            return np.tile(base,(n,1))
        root=pos('root'); pel=pos('pelvis')
        # pelvis in world (root carries -90deg X): x, z->y
        Rr=G.loc(g,dict(rotation=j['nodes'][ix['root']].get('rotation',[0,0,0,1])))[:3,:3]
        if ('root','rotation') in tr: 
            q=tr[('root','rotation')][1]; dq=np.abs(q-q[0]).max(); 
            if dq>.01: print('rootrot',a['name'],dq)
            Rr=G.loc(g,dict(rotation=q[0].tolist()))[:3,:3]
        w=pel@Rr.T+root
        o=len(out); out.extend(np.round(Q*32767).astype(np.int16).tobytes()); p=len(out); out.extend(w.astype(np.float32).tobytes()); C[a['name']]=[o,p,n,round(float(T),3)]; print(a['name'],n,round(T,2),'root',(root[-1]-root[0]).round(2),'pel',(w[-1]-w[0]).round(2))
# rest world rotation of root so the skeleton stands without it
import gzip; r=G.loc(UA,dict(rotation=UA.j['nodes'][[n.get('name') for n in UA.j['nodes']].index('root')].get('rotation',[0,0,0,1])))[:3,:3]
print(r.round(2)); open('web/public/anim.bin','wb').write(gzip.compress(bytes(out),6)); json.dump(dict(j=JN,c=C),open('web/public/anim.json','w')); print(len(out)/1e6)

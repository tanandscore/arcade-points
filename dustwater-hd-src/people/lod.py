# a lighter outline for people seen from a distance: same points, fewer triangles, kept inside one patch of the picture
import sys,json,struct,glob,os,numpy as np,meshoptimizer as mo
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
SRC='/home/claude/dwtown/gl/char_h/'; OUT='/home/claude/dwtown/gl/char_l/'
for p in sorted(glob.glob(SRC+'*.glb')) if len(sys.argv)<2 else [SRC+n+'.glb' for n in sys.argv[1:]]:
    f=open(p,'rb').read(); k=struct.unpack('<I',f[12:16])[0]; j=json.loads(f[20:20+k]); b=bytearray(f[28+k:]); nm=os.path.basename(p)
    if nm[:4]=='anim' or not j.get('skins'): open(OUT+nm,'wb').write(f); continue
    def rd(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; T={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32,5120:np.int8,5122:np.int16}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); it=n*T().itemsize; st=v.get('byteStride') or it
        x=np.frombuffer(bytes(b),np.uint8,count=st*(a['count']-1)+it,offset=o); return np.lib.stride_tricks.as_strided(x,(a['count'],it),(st,1)).copy().view(T).astype(float)
    PR=[q for m in j['meshes'] for q in m['primitives']]; tot=sum(j['accessors'][q['indices']]['count']//3 for q in PR); nT=0; bad=0
    for q in PR:
        V=rd(q['attributes']['POSITION']); I=rd(q['indices']).astype(int).reshape(-1,3); n=len(V); c=len(I); want=max(90,int(4600*c/tot))
        if c<=want*1.3: nT+=c; continue
        ex=np.ptp(V,axis=0).max(); _,g=np.unique(np.round(V/ex*2500).astype(int),axis=0,return_inverse=True); g=g.ravel(); isl=cc(coo_matrix((np.ones(2*c),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)),False)[1]
        ng=g.max()+1; P=np.zeros((ng,3),np.float32); P[g]=V; J=g[I]; J=J[(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2])].astype(np.uint32).ravel()
        out=np.zeros(len(J),np.uint32); m_=mo.simplify(out,J.copy(),P,index_count=len(J),vertex_count=ng,target_index_count=want*3,target_error=.25); R=out[:m_].reshape(-1,3).astype(int)
        if len(R)>want*1.6:
            out=np.zeros(len(J),np.uint32); m_=mo.simplify_sloppy(out,J.copy(),P,index_count=len(J),vertex_count=ng,target_index_count=want*3,target_error=.3); R=out[:m_].reshape(-1,3).astype(int)
        cand=[[] for _ in range(ng)]
        for v,x in enumerate(g): cand[x].append(v)
        used=np.zeros(n,bool); used[I.ravel()]=True; O=[]
        for t in R:
            S=[{isl[v]:v for v in cand[x] if used[v]} for x in t]; com=set(S[0])&set(S[1])&set(S[2])
            if com: u=min(com); O.append([(s[u],s[u]) for s in S]); continue
            bad+=1; best=None
            for a_,b_,c_ in((0,1,2),(1,2,0),(2,0,1)):
                m2=set(S[a_])&set(S[b_])
                if m2: best=(a_,b_,c_,min(m2)); break
            if best:
                a_,b_,c_,u=best; r=[0,0,0]; r[a_]=(S[a_][u],)*2; r[b_]=(S[b_][u],)*2; r[c_]=(next(iter(S[c_].values())),S[b_][u]); O.append(r)
            else: z=next(iter(S[0].values())); O.append([(next(iter(s.values())),z) for s in S])
        nT+=len(O); ks={}; X=np.array([ks.setdefault(v,len(ks)) for t in O for v in t]).astype(np.uint16); src_=np.array(list(ks)); lod={}
        def put(raw,**kw):
            while len(b)%4: b.append(0)
            j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(raw),**({'byteStride':kw.pop('st')} if 'st' in kw else {}))); b.extend(raw); j['accessors'].append(dict(bufferView=len(j['bufferViews'])-1,**kw)); return len(j['accessors'])-1
        for an,ai in q['attributes'].items():
            a=j['accessors'][ai]; v=j['bufferViews'][a['bufferView']]; it={'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]*{5126:4,5123:2,5121:1,5120:1,5122:2}[a['componentType']]; st=v.get('byteStride') or it; o=v.get('byteOffset',0)+a.get('byteOffset',0); rows=np.lib.stride_tricks.as_strided(np.frombuffer(bytes(b[o:o+st*(a['count']-1)+it]),np.uint8),(a['count'],it),(st,1)); r=rows[src_[:,1 if an.startswith('TEXCOORD') else 0]]; pad=-it%4; r=np.pad(r,((0,0),(0,pad))) if pad else r
            lod[an]=put(r.tobytes(),st=it+pad,componentType=a['componentType'],count=len(r),type=a['type'],**({'normalized':True} if a.get('normalized') else {}),**({'min':a['min'],'max':a['max']} if 'min' in a else {}))
        lod['i']=put(X.tobytes(),componentType=5123,count=len(X),type='SCALAR'); q.setdefault('extras',{})['lod']=lod
    while len(b)%4: b.append(0)
    j['buffers'][0]['byteLength']=len(b); s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(OUT+nm,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(b))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(b),0x004E4942)+bytes(b)); print(nm,tot,'->',nT,'crossing',bad)

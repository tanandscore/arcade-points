# plain glTF reader: every mesh in the pose it was bound in, with joint names and weights
import json,struct,numpy as np,io
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,f):
        b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.b=b[28+n:]; j=s.j; N=len(j['nodes']); s.par=[-1]*N
        for i,x in enumerate(j['nodes']):
            for c in x.get('children',[]): s.par[c]=i
        s.L=[s.loc(x) for x in j['nodes']]; s.W=[None]*N
        for i in range(N): s.world(i)
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t=CT[a['componentType']]; c=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); z=np.dtype(t).itemsize*c
        if st and st!=z: r=np.stack([np.frombuffer(s.b,t,c,o+k*st) for k in range(a['count'])]) if a['count']<2000 else np.lib.stride_tricks.as_strided(np.frombuffer(s.b,np.uint8,(a['count']-1)*st+z,o),(a['count'],z),(st,1)).copy().view(t).reshape(a['count'],c)
        else: r=np.frombuffer(s.b,t,a['count']*c,o).reshape(a['count'],c)
        if a.get('normalized'): r=r.astype(np.float32)/np.iinfo(t).max
        return r
    def loc(s,x):
        if 'matrix' in x: return np.array(x['matrix'],float).reshape(4,4).T
        M=np.eye(4); q=x.get('rotation',[0,0,0,1]); X,Y,Z,W=q; R=np.array([[1-2*(Y*Y+Z*Z),2*(X*Y-Z*W),2*(X*Z+Y*W)],[2*(X*Y+Z*W),1-2*(X*X+Z*Z),2*(Y*Z-X*W)],[2*(X*Z-Y*W),2*(Y*Z+X*W),1-2*(X*X+Y*Y)]]); M[:3,:3]=R*np.array(x.get('scale',[1,1,1])); M[:3,3]=x.get('translation',[0,0,0]); return M
    def world(s,i):
        if s.W[i] is None: s.W[i]=s.L[i] if s.par[i]<0 else s.world(s.par[i])@s.L[i]
        return s.W[i]
    def meshes(s):
        for i,x in enumerate(s.j['nodes']):
            if 'mesh' not in x: continue
            sk=s.j['skins'][x['skin']] if 'skin' in x else None
            for p in [p for p in s.j['meshes'][x['mesh']]['primitives'] if p.get('mode',4)==4]:
                A=p['attributes']; P=s.acc(A['POSITION']).astype(float); n=len(P); H=np.c_[P,np.ones(n)]; uv=s.acc(A['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in A else np.zeros((n,2)); nr=s.acc(A['NORMAL']).astype(float) if 'NORMAL' in A else None; I=s.acc(p['indices']).reshape(-1,3).astype(int) if 'indices' in p else np.arange(n).reshape(-1,3); J=w=None; nm=None
                if sk:
                    ib=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); M=np.stack([s.W[k]@ib[q] for q,k in enumerate(sk['joints'])]); J=s.acc(A['JOINTS_0']).astype(int); w=s.acc(A['WEIGHTS_0']).astype(float); w=w/np.maximum(w.sum(1,keepdims=True),1e-9); T=(M[J]*w[...,None,None]).sum(1); V=np.einsum('nij,nj->ni',T,H)[:,:3]; nr=np.einsum('nij,nj->ni',T[:,:3,:3],nr) if nr is not None else None; nm=[s.j['nodes'][k].get('name','?') for k in sk['joints']]
                else: V=(H@s.W[i].T)[:,:3]; nr=nr@s.W[i][:3,:3].T if nr is not None else None
                yield dict(name=x.get('name') or s.j['meshes'][x['mesh']].get('name'),V=V,N=nr,uv=uv,I=I,J=J,w=w,jn=nm,mat=p.get('material'))
    def img(s,ti):
        from PIL import Image; im=s.j['images'][s.j['textures'][ti]['source']]; v=s.j['bufferViews'][im['bufferView']]; o=v.get('byteOffset',0); return Image.open(io.BytesIO(s.b[o:o+v['byteLength']]))
if __name__=='__main__':
    import sys; g=G(sys.argv[1])
    for m in g.meshes(): print(m['name'],len(m['I']),m['V'].min(0).round(2),m['V'].max(0).round(2),g.j['materials'][m['mat']]['name'] if m['mat'] is not None else None,'skin' if m['J'] is not None else '')
    for m in g.j.get('materials',[]): print(m['name'],m.get('alphaMode'),{k:v for k,v in m.get('pbrMetallicRoughness',{}).items()},'N',m.get('normalTexture'),'E',m.get('emissiveTexture'),m.get('emissiveFactor'),list(m.get('extensions',{})))
    print([a['name'] for a in g.j.get('animations',[])])

# reads scanned models, thins them, and writes small web files
import sys,json,struct,io,os,numpy as np; sys.path.append('/home/claude/rain')
from PIL import Image
from gl import CT,NC,G
class F(G):
    "a .gltf with its files beside it"
    def __init__(s,f):
        s.dir=os.path.dirname(f); j=s.j=json.load(open(f)); s.b=open(os.path.join(s.dir,j['buffers'][0]['uri']),'rb').read(); N=len(j['nodes']); s.par=[-1]*N
        for i,x in enumerate(j['nodes']):
            for c in x.get('children',[]): s.par[c]=i
        s.L=[s.loc(x) for x in j['nodes']]; s.W=[None]*N
        for i in range(N): s.world(i)
    def img(s,ti): t=s.j['textures'][ti]; return Image.open(os.path.join(s.dir,s.j['images'][t['source']]['uri']))
def thin(m,n,err=.05,lock=False):
    "m V N uv I -> about n triangles"
    import meshoptimizer as mo,ctypes as C; from meshoptimizer import simplifier as SM; z=C.c_size_t; u=C.POINTER(C.c_uint); f=C.POINTER(C.c_float); SM.lib.meshopt_simplifyWithAttributes.argtypes=[u,u,z,f,z,z,f,z,f,z,C.POINTER(C.c_ubyte),z,C.c_float,C.c_uint,f]; SM.lib.meshopt_simplifyWithAttributes.restype=z
    I=m['I'].astype(np.uint32).ravel().copy()
    if len(I)//3<=n: return m
    V=m['V'].astype(np.float32); d=np.zeros_like(I); at=np.c_[m['N'],m['uv']].astype(np.float32); e=np.zeros(1,np.float32)
    k=mo.simplify_with_attributes(d,I,np.ascontiguousarray(V),np.ascontiguousarray(at),np.array([.3,.3,.3,.7,.7],np.float32),target_index_count=int(n)*3,target_error=err,result_error=e); I=d[:k].reshape(-1,3); q,iv=np.unique(I,return_inverse=True); m=dict(m); 
    for a in('V','N','uv','C'):
        if m.get(a) is not None: m[a]=m[a][q]
    m['I']=iv.reshape(-1,3).astype(int); return m
def normals(V,I):
    a=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,I[:,k],a)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def write(out,items,mats,q=82):
    """items: [(name,[mesh...],extras)]; mesh: V N uv I mat C?; mats: name->{d,n,rm,mask,ds,f,r,m,e}"""
    buf=bytearray(); bv=[]; ac=[]; imgs=[]; tx=[]; mj=[]; mid={}
    def view(b,t=None,st=None):
        while len(buf)%4: buf.append(0)
        v=dict(buffer=0,byteOffset=len(buf),byteLength=len(b))
        if t: v['target']=t
        if st: v['byteStride']=st
        bv.append(v); buf.extend(b); return len(bv)-1
    def acc(a,ct,ty,t=None,nz=False,mm=False,st=None):
        a=np.ascontiguousarray(a); d=dict(bufferView=view(a.tobytes(),t,st),componentType=ct,count=len(a),type=ty)
        if nz: d['normalized']=True
        if mm: d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        ac.append(d); return len(ac)-1
    def im(i,qq):
        b=io.BytesIO(); i.save(b,'WEBP',quality=qq,method=5); imgs.append(dict(bufferView=view(b.getvalue()),mimeType='image/webp')); tx.append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(imgs)-1)))); return dict(index=len(tx)-1)
    used={m['mat'] for _,ms,_ in items for m in ms}
    for k,o in mats.items():
        if k not in used: continue
        p=dict(baseColorFactor=list(o.get('f',[1,1,1,1])),roughnessFactor=float(o.get('r',1)),metallicFactor=float(o.get('m',0 if o.get('rm') is None else 1)))
        if o.get('d') is not None: p['baseColorTexture']=im(o['d'],q)
        if o.get('rm') is not None: p['metallicRoughnessTexture']=im(o['rm'],76)
        a=dict(name=k,pbrMetallicRoughness=p,doubleSided=bool(o.get('ds')))
        if o.get('n') is not None: a['normalTexture']=im(o['n'],86)
        if o.get('mask'): a['alphaMode']='MASK';a['alphaCutoff']=o.get('cut',.4)
        if o.get('e'): a['emissiveFactor']=o['e']
        if o.get('x'): a['extras']=o['x']
        mid[k]=len(mj); mj.append(a)
    nodes=[];meshes=[];tot=0
    for nm,ms,ex in items:
        pr=[]
        for m in ms:
            Nb=np.zeros((len(m['V']),4),np.int8); Nb[:,:3]=np.round(np.clip(m['N'],-1,1)*127); A=dict(POSITION=acc(m['V'].astype(np.float32),5126,'VEC3',34962,mm=True),NORMAL=acc(Nb,5120,'VEC4',34962,nz=True,st=4),TEXCOORD_0=acc(m['uv'].astype(np.float32),5126,'VEC2',34962)); ac[A['NORMAL']]['type']='VEC3'
            if m.get('C') is not None: A['COLOR_0']=acc(np.c_[np.round(np.clip(m['C'],0,1)*255),np.full(len(m['C']),255)].astype(np.uint8),5121,'VEC4',34962,nz=True)
            big=len(m['V'])>65535; pr.append(dict(attributes=A,indices=acc(m['I'].astype(np.uint32 if big else np.uint16).ravel(),5125 if big else 5123,'SCALAR',34963),material=mid[m['mat']])); tot+=len(m['I'])
        meshes.append(dict(name=nm,primitives=pr)); nodes.append(dict(name=nm,mesh=len(meshes)-1,**({'extras':ex} if ex else {})))
    j=dict(asset=dict(version='2.0'),extensionsUsed=['EXT_texture_webp','KHR_mesh_quantization'],extensionsRequired=['EXT_texture_webp','KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mj,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)])
    if tx: j['textures']=tx;j['images']=imgs
    while len(buf)%4: buf.append(0)
    j['buffers'][0]['byteLength']=len(buf); js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    open(out,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+bytes(buf)); print(os.path.basename(out),'items',len(items),'tris',tot,'MB',round(len(buf)/1e6,2))
def mats_of(g,size=1024,pre='',rmsize=512):
    o={}
    for m in g.j.get('materials',[]):
        p=m.get('pbrMetallicRoughness',{}); sg=m.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness'); r=dict(f=p.get('baseColorFactor',[1,1,1,1]),r=p.get('roughnessFactor',1),m=p.get('metallicFactor',1),ds=m.get('doubleSided'))
        bt=p.get('baseColorTexture')
        if sg: bt=sg.get('diffuseTexture'); r.update(f=sg.get('diffuseFactor',[1,1,1,1]),r=.85,m=0)
        am=m.get('alphaMode','OPAQUE')
        if bt: i=g.img(bt['index']); r['d']=i.convert('RGBA' if am!='OPAQUE' else 'RGB'); r['d']=r['d'].resize((min(size,i.width),min(size,i.height)),3)
        if am!='OPAQUE': r['mask']=1;r['ds']=1
        if 'normalTexture' in m: i=g.img(m['normalTexture']['index']).convert('RGB'); r['n']=i.resize((min(size,i.width),min(size,i.height)),3)
        if 'metallicRoughnessTexture' in p: i=g.img(p['metallicRoughnessTexture']['index']).convert('RGB'); r['rm']=i.resize((min(rmsize,i.width),min(rmsize,i.height)),3)
        o[pre+m['name']]=r
    return o
def parts(g,pre=''):
    for m in g.meshes():
        if m['N'] is None: m['N']=normals(m['V'],m['I'])
        m['N']=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-12); m['mat']=pre+g.j['materials'][m['mat']]['name'] if m['mat'] is not None else pre+'none'; yield m

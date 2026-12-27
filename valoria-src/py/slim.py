# drops pieces nobody uses and thins the ones that are too fine: slim.py file.glb drop=a,b thin=deb:5000
import sys,json,struct,numpy as np; sys.path.insert(0,'/home/claude/bell/py'); sys.path.insert(0,'/home/claude/val/py'); from glbw import thin
f=sys.argv[1]; A=dict(a.split('=') for a in sys.argv[2:]); drop=set(A.get('drop','').split(',')); th=dict((x.split(':')[0],int(x.split(':')[1])) for x in A.get('thin','').split(',') if x)
b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; CT={5120:np.int8,5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def rd(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=NC[a['type']]; st=v.get('byteStride') or t.itemsize*c; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.lib.stride_tricks.as_strided(np.frombuffer(B,np.uint8,offset=o)[:st*a['count']],(a['count'],t.itemsize*c),(st,1)).copy().view(t)
nb=bytearray(); nbv=[]; nac=[]
def view(x,st=None):
    while len(nb)%4: nb.append(0)
    v=dict(buffer=0,byteOffset=len(nb),byteLength=len(x)); 
    if st: v['byteStride']=st
    nbv.append(v); nb.extend(x); return len(nbv)-1
nodes=[];meshes=[]; used=set()
for nd in j['nodes']:
    if nd['name'] in drop: continue
    m=j['meshes'][nd['mesh']]; T=sum(j['accessors'][p['indices']]['count']//3 for p in m['primitives']); P2=[]
    for p in m['primitives']:
        at={k:rd(i) for k,i in p['attributes'].items()}; I=rd(p['indices']).astype(np.int64).reshape(-1,3)
        if nd['name'] in th:
            q=thin(dict(V=at['POSITION'].astype(float),N=at['NORMAL'][:,:3]/127.,uv=at['TEXCOORD_0'].astype(float),I=I),max(40,int(len(I)*th[nd['name']]/T)),.12); at=dict(POSITION=q['V'].astype(np.float32),NORMAL=np.c_[np.round(np.clip(q['N'],-1,1)*127),np.zeros(len(q['V']))].astype(np.int8),TEXCOORD_0=q['uv'].astype(np.float32)); I=q['I']
        o={}
        if at['NORMAL'].shape[1]==3: at['NORMAL']=np.c_[at['NORMAL'],np.zeros(len(at['NORMAL']),np.int8)].astype(np.int8)
        for k,a in at.items():
            old=j['accessors'][p['attributes'][k]]; d=dict(old,bufferView=view(np.ascontiguousarray(a).tobytes(),4 if k=='NORMAL' else None),count=len(a)); d.pop('byteOffset',None)
            if k=='POSITION': d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
            nac.append(d); o[k]=len(nac)-1
        big=len(at['POSITION'])>65535; nac.append(dict(bufferView=view(I.astype(np.uint32 if big else np.uint16).tobytes()),componentType=5125 if big else 5123,count=I.size,type='SCALAR')); P2.append(dict(p,attributes=o,indices=len(nac)-1)); used.add(p['material'])
    meshes.append(dict(m,primitives=P2)); nodes.append(dict(nd,mesh=len(meshes)-1)); print(nd['name'],T,'->',sum(nac[p['indices']]['count']//3 for p in P2))
mm={o:i for i,o in enumerate(sorted(used))}; M=[json.loads(json.dumps(j['materials'][o])) for o in mm]; tx=[];im=[];tm={}
def tex(r):
    i=r['index']
    if i not in tm:
        t=json.loads(json.dumps(j['textures'][i])); e=t['extensions']['EXT_texture_webp']; v=j['bufferViews'][j['images'][e['source']]['bufferView']]; im.append(dict(j['images'][e['source']],bufferView=view(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))); e['source']=len(im)-1; tx.append(t); tm[i]=len(tx)-1
    r['index']=tm[i]
for m in M:
    p=m['pbrMetallicRoughness']
    for d in(p.get('baseColorTexture'),p.get('metallicRoughnessTexture'),m.get('normalTexture')):
        if d: tex(d)
for x in meshes:
    for p in x['primitives']: p['material']=mm[p['material']]
while len(nb)%4: nb.append(0)
j.update(nodes=nodes,meshes=meshes,materials=M,textures=tx,images=im,accessors=nac,bufferViews=nbv,buffers=[dict(byteLength=len(nb))],scenes=[dict(nodes=list(range(len(nodes))))]); 
if not tx: j.pop('textures');j.pop('images')
s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(nb))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(nb),b'BIN\0')+bytes(nb)); print(f,len(b)/1e6,'->',(28+len(s)+len(nb))/1e6)

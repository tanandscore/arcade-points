# mends the cast: skulls that come through hats, and loose scraps left at the throat and chin
import json,struct,sys,os,glob,numpy as np
D='/home/claude/dwtown/gl/char_l/'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);return j,bytearray(b[20+n+8:])
def save(f,j,B):
    while len(B)%4:B+=b'\0'
    j['buffers'][0]['byteLength']=len(B);s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);open(f,'wb').write(b'glTF'+struct.pack('<II',2,28+len(s)+len(B))+struct.pack('<I',len(s))+b'JSON'+s+struct.pack('<I',len(B))+b'BIN\0'+bytes(B))
def acc(j,B,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);c=NC[a['type']];st=v.get('byteStride',t.itemsize*c);o=v.get('byteOffset',0)+a.get('byteOffset',0);n=a['count']
    r=np.lib.stride_tricks.as_strided(np.frombuffer(B,np.uint8,offset=o)[:1],(n,t.itemsize*c),(st,1)) if 0 else np.stack([np.frombuffer(bytes(B[o+k*st:o+k*st+t.itemsize*c]),t) for k in range(n)]) if st!=t.itemsize*c else np.frombuffer(bytes(B[o:o+n*st]),t).reshape(n,c)
    r=r.astype(np.float64) if a.get('normalized') or t==np.float32 else r
    if a.get('normalized'):r=r/{5120:127,5121:255,5122:32767,5123:65535}[a['componentType']]
    return r
if __name__=='__main__':
    for n in sys.argv[1:]:
        j,B=load(D+n+'.glb');print(n,j.get('extensionsUsed'),[ (m.get('name'),len(m['primitives'])) for m in j['meshes']][:8])
        ni=[i for i,q in enumerate(j['nodes']) if q.get('name')=='Bip01 Head'][0];sk=j['skins'][0];ib=acc(j,B,sk['inverseBindMatrices'])[sk['joints'].index(ni)].reshape(4,4).T;hp=np.linalg.inv(ib)[:3,3];print('head at',hp.round(3))
        for q in j['nodes']:
            if 'mesh' in q:print('node',{k:v for k,v in q.items() if k in('translation','rotation','scale','name')})
        for m in j['meshes']:
            for p in m['primitives']:
                P=acc(j,B,p['attributes']['POSITION']);print(' ',j['materials'][p['material']]['name'],len(P),'tris',j['accessors'][p['indices']]['count']//3,P.min(0).round(2),P.max(0).round(2),p.get('extras',{}).get('lod') and 'lod',m.get('extras') and list(m['extras'])[:3])

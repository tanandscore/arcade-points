# packs every heavy file so that it downloads smaller and opens back exactly the same. public/ -> dist/
import os,sys,json,struct,zlib,glob,shutil,numpy as np
from multiprocessing import Pool
P='/home/claude/bell/web/public/'; O='/home/claude/bell/web/dist/'
def views(b):
    n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); base=20+n+8; im={i['bufferView'] for i in j.get('images',[])}; st={}
    S={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}; N=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
    for a in j.get('accessors',[]):
        if 'bufferView' in a: st[a['bufferView']]=S[a['componentType']]*N[a['type']]
    R=[]
    for k,v in enumerate(j['bufferViews']):
        if k in im: continue
        s=v.get('byteStride') or st.get(k,4)
        if v['byteLength']>=4096: R.append([base+v.get('byteOffset',0),v['byteLength']//s*s,s])
    return R
def shuf(a,s,delta):
    q=a.reshape(-1,s); 
    if delta: q=np.vstack([q[:1],q[1:]-q[:-1]])
    return q.T.ravel()
def one(f):
    b=open(P+f,'rb').read(); a=np.frombuffer(b,np.uint8).copy(); M=[]
    if f.endswith('.glb'):
        for o,l,s in views(b):
            x=a[o:o+l]; best=(len(zlib.compress(x.tobytes(),1)),0,x)
            for d in(1,2):
                y=shuf(x,s,d==1); z=len(zlib.compress(y.tobytes(),1))
                if z<best[0]: best=(z,d,y)
            if best[1]: M.append([o,l,s,best[1]]); a[o:o+l]=best[2]
    c=zlib.compressobj(9,zlib.DEFLATED,-15); z=c.compress(a.tobytes())+c.flush(); h=json.dumps([len(b),M],separators=(',',':')).encode(); h+=b' '*(-len(h)%4); out=b'BWZ1'+struct.pack('<I',len(h))+h+z; g=O+f+('' if f.endswith('.bin') else '.bin'); os.makedirs(os.path.dirname(g),exist_ok=True); open(g,'wb').write(out); return f,len(b),len(out)
if __name__=='__main__':
    shutil.rmtree(O,ignore_errors=True); F=[os.path.relpath(f,P) for f in glob.glob(P+'**/*',recursive=True) if os.path.isfile(f)]
    H=[f for f in F if f.endswith(('.glb','.bin')) and f!='vo.bin']
    with Pool(2) as p: R=p.map(one,H,1)
    print(sum(r[1] for r in R)/1e6,'->',sum(r[2] for r in R)/1e6)
    for f in F:
        if f not in H: os.makedirs(os.path.dirname(O+f) or O,exist_ok=True); shutil.copy(P+f,O+f)
    i=open(O+'index.html').read(); i=i.replace('window.BW_VER=','window.BW_PACK=1;window.BW_VER=',1); assert 'BW_PACK' in i; open(O+'index.html','w').write(i)
    s=0
    for d,_,x in os.walk(O): s+=sum(os.path.getsize(os.path.join(d,q)) for q in x)
    print('dist',s/1e6,'limit 268.4'); json.dump({r[0]:r[2] for r in R},open('/tmp/packs.json','w'))

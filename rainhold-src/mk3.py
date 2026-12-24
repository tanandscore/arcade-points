from chr import *
g=G('src/spider.glb'); j=g.j; ms=[]
an_={c['target']['node'] for a in j['animations'] for c in a['channels']}; JT=[]
for i,x in enumerate(j['nodes']):
    if 'mesh' not in x: continue
    k=i
    while k>=0 and k not in an_: k=g.par[k]
    if k<0: print('static',x.get('name')); continue
    if k not in JT: JT.append(k)
    for p in j['meshes'][x['mesh']]['primitives']:
        mt=j['materials'][p['material']]['name']; nm=x.get('name','')
        if p.get('mode',4)!=4 or mt!='spider': continue
        A=p['attributes']; M=g.W[i]; V=g.acc(A['POSITION']).astype(float)@M[:3,:3].T+M[:3,3]; N=g.acc(A['NORMAL']).astype(float)@np.linalg.inv(M[:3,:3]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; I=g.acc(p['indices']).reshape(-1,3).astype(int); I=I[:,::-1] if np.linalg.det(M[:3,:3])<0 else I; W=np.zeros((len(V),140),np.float32); W[:,JT.index(k)]=1
        ms.append(dict(name=nm,V=V,N=N,uv=g.acc(A['TEXCOORD_0']).astype(float),I=I,W=W,mat='bulb' if 'glass_outside' in nm else 'core' if 'glass_inside' in nm else 'eye' if 'eye_tube_glass' in nm else 'spider',skin=0))
print('joints',len(JT))
print(len(ms),set(m['skin'] for m in ms),len(j['skins']),sum(len(m['I']) for m in ms)); s0=np.ptp(np.concatenate([m['V'] for m in ms]),0); print('bind size',s0)
for m in ms:
    n=len(m['I']); V0=m['V']; m['V']=V0/ s0.max()*7  # metres for the error test
    if n>500: simp(m,.30 if 'bearing' in m['name'] else .5)
    m['V']=m['V']*s0.max()/7
buf=bytearray(); bv=[]; ac=[]
def view(b,**k):
    while len(buf)%4: buf.append(0)
    bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),**k)); buf.extend(b); return len(bv)-1
def acc(a,ct,ty,nz=False,mm=False,**k):
    a=np.ascontiguousarray(a); ac.append(dict(bufferView=view(a.tobytes(),**k),componentType=ct,count=len(a),type=ty,**({'normalized':True} if nz else {}),**({'min':a.min(0).tolist(),'max':a.max(0).tolist()} if mm else {}))); return len(ac)-1
gm=next(m for m in j['materials'] if m['name']=='spider'); o=tex(g,gm,2048); print({k:(v.size if hasattr(v,'size') else v) for k,v in o.items()})
imgs=[];texs=[]
def im(i,q): b=io.BytesIO(); i.convert('RGB').save(b,'WEBP',quality=q,method=5); imgs.append(dict(bufferView=view(b.getvalue()),mimeType='image/webp')); texs.append(dict(extensions=dict(EXT_texture_webp=dict(source=len(imgs)-1)))); return dict(index=len(texs)-1)
mats=[dict(name='spider',pbrMetallicRoughness=dict(baseColorTexture=im(o['d'],86),metallicRoughnessTexture=im(o['rm'],82)),normalTexture=im(o['n'],88)),dict(name='bulb',pbrMetallicRoughness=dict(baseColorFactor=[.3,.5,.6,1])),dict(name='core',pbrMetallicRoughness=dict(baseColorFactor=[.3,.7,1,1])),dict(name='eye',pbrMetallicRoughness=dict(baseColorFactor=[.02,.02,.02,1]),emissiveFactor=[1,.35,.1])]
pr=[]; tot=0
for k,mt in enumerate(['spider','bulb','core','eye']):
    q=[m for m in ms if m['mat']==mt]; off=0; I=[]
    for m in q: I.append(m['I']+off); off+=len(m['V'])
    c=lambda a:np.concatenate([m[a] for m in q]); W=c('W'); O=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,O,1); w/=w.sum(1,keepdims=True)+1e-9; wi=np.floor(w*255+.5).astype(int); wi[:,0]+=255-wi.sum(1); Nb=np.zeros((len(W),4),np.int8); Nb[:,:3]=np.round(c('N')*127); I=np.concatenate(I); tot+=len(I)
    a=dict(POSITION=acc(c('V').astype(np.float32),5126,'VEC3',mm=True,target=34962)); v=view(Nb.tobytes(),target=34962,byteStride=4); ac.append(dict(bufferView=v,componentType=5120,normalized=True,count=len(W),type='VEC3')); a['NORMAL']=len(ac)-1; a['TEXCOORD_0']=acc(c('uv').astype(np.float32),5126,'VEC2',target=34962); a['JOINTS_0']=acc(O.astype(np.uint8),5121,'VEC4',target=34962); a['WEIGHTS_0']=acc(wi.astype(np.uint8),5121,'VEC4',nz=True,target=34962); pr.append(dict(attributes=a,material=k,indices=acc(I.astype(np.uint32).ravel(),5125,'SCALAR',target=34963)))
sk=dict(joints=JT); ibm=acc(np.stack([np.linalg.inv(g.W[k]).T for k in JT]).astype(np.float32).reshape(-1,16),5126,'MAT4'); nodes=[{k:v for k,v in n.items() if k in('name','children','translation','rotation','scale','matrix')} for n in j['nodes']]; nodes.append(dict(name='reckoner',mesh=0,skin=0)); an=[]
for a in j['animations']:
    S=[];Ch=[]; T=max(g.acc(s['input'])[-1,0] for s in a['samplers']); print(a['name'],round(float(T),2),len(a['channels']))
    for c in a['channels']:
        if c['target']['path'] not in('translation','rotation','scale'): continue
        s=a['samplers'][c['sampler']]; t=g.acc(s['input'])[:,0]; v=g.acc(s['output']); 
        if s.get('interpolation')=='CUBICSPLINE': v=v[1::3]
        if np.ptp(v,0).max()<1e-5: t=t[:1]; v=v[:1]
        Ch.append(dict(sampler=len(S),target=c['target'])); S.append(dict(input=acc(t.astype(np.float32),5126,'SCALAR',mm=False),output=acc(v.astype(np.float32),5126,'VEC4' if v.shape[1]==4 else 'VEC3'))); ac[S[-1]['input']]['min']=[float(t[0])]; ac[S[-1]['input']]['max']=[float(t[-1])]
    an.append(dict(name=a['name'].split('spider_')[1],samplers=S,channels=Ch))
J=dict(asset=dict(version='2.0'),extensionsUsed=['EXT_texture_webp','KHR_mesh_quantization'],extensionsRequired=['EXT_texture_webp','KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=j['scenes'][0]['nodes']+[len(nodes)-1])],nodes=nodes,meshes=[dict(primitives=pr)],skins=[dict(joints=sk['joints'],inverseBindMatrices=ibm)],materials=mats,textures=texs,images=imgs,animations=an,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(buf))])
js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
while len(buf)%4: buf.append(0)
open('web/public/c/reckoner.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+bytes(buf)); print('tris',tot,'MB',len(buf)/1e6)

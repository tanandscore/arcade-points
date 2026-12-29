import sys,io;sys.path.insert(0,'/home/claude/dwtown');from fixhead import *;from PIL import Image,ImageDraw;import colorsys,copy
def img(j,B,m):
    t=j['textures'][j['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index']];i=t.get('source',t.get('extensions',{}).get('EXT_texture_webp',{}).get('source'));v=j['bufferViews'][j['images'][i]['bufferView']];return i,Image.open(io.BytesIO(bytes(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]))).convert('RGB')
def putimg(j,B,i,im):
    o=io.BytesIO();im.save(o,'WEBP',quality=88);d=o.getvalue()
    while len(B)%4:B.append(0)
    j['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':len(d)});B+=d;j['images'][i]['bufferView']=len(j['bufferViews'])-1;j['images'][i]['mimeType']='image/webp'
def P_(j,suf):return [p for m in j['meshes'] for p in m['primitives'] if j['materials'][p['material']]['name'].endswith(suf)]
# the open collar shows the same skin as the face above it
def chest(n):
    j,B=load(D+n+'.glb');h=P_(j,'head')[0];HP=acc(j,B,h['attributes']['POSITION']);HU=acc(j,B,h['attributes']['TEXCOORD_0']);_,hi=img(j,B,h['material']);A=np.asarray(hi)/255.
    lo=HP[:,1]<HP[:,1].min()+.05;px=lambda A,U:A[np.clip((U[:,1]%1*A.shape[0]).astype(int),0,A.shape[0]-1),np.clip((U[:,0]%1*A.shape[1]).astype(int),0,A.shape[1]-1)];tg=np.median(px(A,HU[lo&(HP[:,2]>0)]),0)
    c=(HP[:,0].min()+HP[:,0].max())/2;p=P_(j,'w0')[0];P=acc(j,B,p['attributes']['POSITION']);U=acc(j,B,p['attributes']['TEXCOORD_0']);T=acc(j,B,p['indices']).ravel().astype(int).reshape(-1,3);M=P[T].mean(1);k=(M[:,1]>HP[:,1].min()-.24)&(M[:,1]<HP[:,1].min()+.12)&(abs(M[:,0]-c)<.10)&(M[:,2]>-.02);ii,im=img(j,B,p['material']);W,H=im.size
    m=Image.new('L',im.size,0);d=ImageDraw.Draw(m)
    for t in T[k]:d.polygon([(U[q][0]%1*W,U[q][1]%1*H) for q in t],fill=255)
    a=np.asarray(im)/255.;hsv=np.asarray(im.convert('HSV')).astype(int);sk=(np.asarray(m)>0)&((hsv[...,0]<17)|(hsv[...,0]>244))&(hsv[...,1]>45)&(hsv[...,1]<190)&(hsv[...,2]>95)&(a[...,0]>a[...,2]*1.12);print(n,'skin pixels',sk.sum(),'from',np.median(a[sk],0).round(2),'to',tg.round(2))
    if sk.sum()<200:return
    import cv2;w=cv2.GaussianBlur(cv2.dilate(sk.astype(np.float32),np.ones((5,5))),(0,0),2)[...,None];r=tg/np.median(a[sk],0);b=a*(1-w)+np.clip(a*r,0,1)*w;putimg(j,B,ii,Image.fromarray((b*255).astype(np.uint8)));save(D+n+'.glb',j,B)
# one woman was only a face: she gets a whole head of hair
def head(dst,src,tint):
    j,B=load(O+dst+'.glb');k,C=load(O+src+'.glb')
    def cv(v):
        q=dict(k['bufferViews'][v]);o=q.get('byteOffset',0);
        while len(B)%4:B.append(0)
        q['byteOffset']=len(B);B.extend(C[o:o+q['byteLength']]);j['bufferViews'].append(q);return len(j['bufferViews'])-1
    def ca(a):
        q=dict(k['accessors'][a]);q['bufferView']=cv(q['bufferView']);j['accessors'].append(q);return len(j['accessors'])-1
    for suf in('head','opacity'):
        a=P_(j,suf)[0];b=P_(k,suf)[0];a['attributes']={x:ca(y) for x,y in b['attributes'].items()};a['indices']=ca(b['indices']);l=b.get('extras',{}).get('lod');a.pop('extras',None)
        if l:a['extras']={'lod':{x:ca(y) for x,y in l.items()}}
        m=j['materials'][a['material']];n=k['materials'][b['material']];q=copy.deepcopy(n);q['name']=m['name']
        def tx(t):
            s=k['textures'][t['index']];i=s.get('source',s.get('extensions',{}).get('EXT_texture_webp',{}).get('source'));im=dict(k['images'][i]);im['bufferView']=cv(im['bufferView']);j['images'].append(im);r=copy.deepcopy(s)
            if 'source' in r:r['source']=len(j['images'])-1
            if 'extensions' in r:r['extensions']['EXT_texture_webp']['source']=len(j['images'])-1
            j['textures'].append(r);t['index']=len(j['textures'])-1
        if 'baseColorTexture' in q.get('pbrMetallicRoughness',{}):tx(q['pbrMetallicRoughness']['baseColorTexture'])
        if 'normalTexture' in q:tx(q['normalTexture'])
        if suf=='opacity':q['pbrMetallicRoughness']['baseColorFactor']=tint+[1]
        j['materials'][a['material']]=q
    jn=lambda s:[s['nodes'][i]['name'] for i in s['skins'][0]['joints']];print('same bones',jn(j)==jn(k));save(D+dst+'.glb',j,B)
import os,shutil
O='/home/claude/dwtown/gl/char_l0/'
if __name__=='__main__':head('wom2','judge',[.45,.33,.25])
if __name__=='__main__':
    for n in('town1','beard','town4','farmer','hand','town2'):chest(n)

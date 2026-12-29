# hands take the colour of the face they belong to
import sys;sys.path.insert(0,'/home/claude/dwtown');from fixhead import *;from fixhead3 import img,P_
for f in sorted(glob.glob(D+'*.glb')):
    n=os.path.basename(f)[:-4]
    if 'anim' in n or n in('horse','hero'):continue
    j,B=load(f);h=P_(j,'head');s=P_(j,'skinhand')
    if not h or not s:continue
    def med(p,low=False):
        P=acc(j,B,p['attributes']['POSITION']);U=acc(j,B,p['attributes']['TEXCOORD_0']);_,im=img(j,B,p['material']);A=np.asarray(im)/255.;c=A[np.clip((U[:,1]%1*A.shape[0]).astype(int),0,A.shape[0]-1),np.clip((U[:,0]%1*A.shape[1]).astype(int),0,A.shape[1]-1)]**2.2
        if low:e=hp=[np.linalg.inv(acc(j,B,j['skins'][0]['inverseBindMatrices'])[j['skins'][0]['joints'].index([i for i,q in enumerate(j['nodes']) if q.get('name')=='Bip01 Head'][0])].reshape(4,4).T)][0][:3,3];k=(P[:,1]>e[1]+.055)&(P[:,1]<e[1]+.10)&(P[:,2]>e[2]+.05);c=c[k]
        return np.median(c,0)
    a,b=med(h[0],True),med(s[0]);r=np.clip(a/b,.12,1.25);m=j['materials'][s[0]['material']]['pbrMetallicRoughness'];o=m.get('baseColorFactor',[1,1,1,1]);dv=abs(r-1).max()
    m.pop('baseColorFactor',None)
    if dv<=.18:save(f,j,B)
    if dv>.18:m['baseColorFactor']=[float(min(1,x)) for x in r]+[1];save(f,j,B)
    print(n,a.round(2),b.round(2),r.round(2),'was',[round(x,2) for x in o[:3]],'' if dv>.18 else 'kept')

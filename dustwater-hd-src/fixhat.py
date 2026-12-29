# a leather band round every hat, closing the gap where the crown was scanned apart from the brim
import sys;sys.path.insert(0,'/home/claude/dwtown');from fixhead import *;from fixhead3 import img
def add(j,B,arr,ty,ct,tgt=34962,mm=False,norm=False):
    while len(B)%4:B.append(0)
    j['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':arr.nbytes,'target':tgt});B.extend(arr.tobytes());a={'bufferView':len(j['bufferViews'])-1,'componentType':ct,'count':len(arr) if ty!='SCALAR' else arr.size,'type':ty}
    if mm:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    if norm:a['normalized']=True
    j['accessors'].append(a);return len(j['accessors'])-1
def run(n):
    j,B=load(D+n+'.glb');sk=j['skins'][0];N=[j['nodes'][i]['name'] for i in sk['joints']];hi=N.index('Bip01 Head');hp=np.linalg.inv(acc(j,B,sk['inverseBindMatrices'])[hi].reshape(4,4).T)[:3,3]
    if any(q.get('name')==n+'band' for q in j['materials']):print(n,'has one');return
    j0,B0=load('/home/claude/dwtown/gl/char_l0/'+n+'.glb');hd=None;hat=[]
    for m in j0['meshes']:
        for p in m['primitives']:
            nm=j0['materials'][p['material']]['name'];P=acc(j0,B0,p['attributes']['POSITION'])
            if nm.endswith('head'):hd=P
            elif 'w' in nm[len(n):] and not nm.endswith(('opacity','hand')) and P[:,1].min()>hp[1]+.015:hat.append((P,acc(j0,B0,p['indices']).ravel().astype(int),acc(j0,B0,p['attributes']['TEXCOORD_0']),p['material']))
    if hd is None or not hat:print(n,'no separate hat');return
    top=hd[:,1].max();hat=[h for h in hat if h[0][:,1].max()>top-.03]
    if not hat:print(n,'none');return
    q=hd[hd[:,1]>top-.10];cx=(hd[:,0].min()+hd[:,0].max())/2;cz=(q[:,2].min()+q[:,2].max())/2
    r=np.random.default_rng(1).random((60,2));r[r.sum(1)>1]=1-r[r.sum(1)>1];X=np.concatenate([np.concatenate([H[:,0]*(1-a-b)+H[:,1]*a+H[:,2]*b for a,b in r]) for H in [P[I].reshape(-1,3,3) for P,I,_,_ in hat]]);dx=X[:,0]-cx;dz=X[:,2]-cz;an=np.arctan2(dx,dz);ra=np.hypot(dx,dz)
    K=48;zz=np.full(K,np.nan);rs=np.zeros(K);cr=np.full(K,np.nan);hx=hd[hd[:,1]>top-.13];ha=np.arctan2(hx[:,0]-cx,hx[:,2]-cz);hr=np.hypot(hx[:,0]-cx,hx[:,2]-cz)
    dst=lambda A,a:np.abs((A-a+np.pi)%(2*np.pi)-np.pi)
    for k in range(K):
        a=-np.pi+(k+.5)*2*np.pi/K;m=dst(ha,a)<.2;R=hr[m].max() if m.any() else .08;rs[k]=R;s=(dst(an,a)<.10)&(ra>R-.012)&(ra<R+.05)
        if s.sum()>3:zz[k]=np.percentile(X[s,1],25)
    g=~np.isnan(zz);ii=np.arange(K);zz=np.interp(ii,ii[g],zz[g],period=K)
    sm=lambda v,t:(lambda f:f(f,v,t))(lambda f,v,t:v if t==0 else f(f,(np.roll(v,1)+2*v+np.roll(v,-1))/4,t-1))
    zz=sm(zz,5);rs=sm(rs,3);BH=.052
    for k in range(K):
        a=-np.pi+(k+.5)*2*np.pi/K;s=(dst(an,a)<.10)&(X[:,1]>zz[k]+BH-.006)&(X[:,1]<zz[k]+BH+.020)&(ra<rs[k]*1.22)
        if s.sum()>3:cr[k]=np.percentile(ra[s],92)
    g=~np.isnan(cr)
    cr=np.interp(ii,ii[g],cr[g],period=K) if g.sum()>8 else rs*.95
    cr=sm(cr,3);V=[];NR=[];rows=[(-.010,0),(.004,0),(.018,.25),(.036,.65),(BH,1),(BH+.002,1.0)]
    for h,t in rows:
        for k in range(K):
            a=-np.pi+(k+.5)*2*np.pi/K;rad=(rs[k]+.005)*(1-t)+(cr[k]+.0035)*t
            if h==BH+.002:rad-=.008
            V.append((cx+np.sin(a)*rad,zz[k]+h,cz+np.cos(a)*rad));sl=(rs[k]-cr[k])/BH*.8;v=np.array([np.sin(a),sl if h<=BH else 1.5,np.cos(a)]);NR.append(v/np.linalg.norm(v))
    V=np.array(V,np.float32);NR=np.array(NR,np.float32);F=[]
    for r_ in range(len(rows)-1):
        for k in range(K):
            a=r_*K+k;b=r_*K+(k+1)%K;F+=[a,b,a+K,b,b+K,a+K]
    F=np.array(F,np.uint16);c=len(V);U=np.zeros((c,2),np.float32);J=np.zeros((c,4),np.uint16);J[:,0]=hi;W=np.zeros((c,4),np.float32);W[:,0]=1
    P,I,Uh,mt=max(hat,key=lambda h:len(h[0]));_,im=img(j0,B0,mt);A=np.asarray(im)/255.;px=A[np.clip((Uh[:,1]%1*A.shape[0]).astype(int),0,A.shape[0]-1),np.clip((Uh[:,0]%1*A.shape[1]).astype(int),0,A.shape[1]-1)]**2.2;col=np.median(px,0)*.42;f0=j0['materials'][mt]['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])
    j['materials'].append({'name':n+'band','doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[float(col[i]*f0[i]) for i in range(3)]+[1],'metallicFactor':0,'roughnessFactor':.62}})
    pr={'attributes':{'POSITION':add(j,B,V,'VEC3',5126,mm=True),'NORMAL':add(j,B,NR,'VEC3',5126),'TEXCOORD_0':add(j,B,U,'VEC2',5126),'JOINTS_0':add(j,B,J,'VEC4',5123),'WEIGHTS_0':add(j,B,W,'VEC4',5126)},'indices':add(j,B,F,'SCALAR',5123,34963),'material':len(j['materials'])-1}
    j['meshes'][0]['primitives'].append(pr);save(D+n+'.glb',j,B);print(n,'band',(zz-hp[1]).min().round(3),(zz-hp[1]).max().round(3),'skull',rs.mean().round(3),'crown',cr.mean().round(3),'colour',col.round(3))
for f in sorted(glob.glob(D+'*.glb')):
    n=os.path.basename(f)[:-4]
    if 'anim' in n or n in('horse','hero'):continue
    run(n)

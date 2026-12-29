import sys,os,shutil,numpy as np
sys.path.insert(0,'/home/claude/dwtown');from fixhead import *
O='/home/claude/dwtown/gl/char_l0/';os.makedirs(O,exist_ok=True)
def comps(P,I):
    k=np.round(P,4);_,u=np.unique(k,axis=0,return_inverse=True);u=u.ravel();T=u[I].reshape(-1,3);par=np.arange(u.max()+1)
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for a,b,c in T:
        a,b,c=f(a),f(b),f(c);par[b]=a;par[f(c)]=a
    return np.array([f(a) for a in T[:,0]])
def putidx(j,B,ai,I):
    a=j['accessors'][ai];I=I.ravel();t=CT[a['componentType']];o=len(B)
    while len(B)%4:B.append(0)
    o=len(B);B+=I.astype(t).tobytes();j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':len(I)*np.dtype(t).itemsize,'target':34963});a['bufferView']=len(j['bufferViews'])-1;a['byteOffset']=0;a['count']=len(I);a.pop('min',None);a.pop('max',None)
def run(n,dry=False):
    if not os.path.exists(O+n+'.glb'):shutil.copy(D+n+'.glb',O+n+'.glb')
    j,B=load(O+n+'.glb');ni=[i for i,q in enumerate(j['nodes']) if q.get('name')=='Bip01 Head'][0];sk=j['skins'][0];ib=acc(j,B,sk['inverseBindMatrices'])[sk['joints'].index(ni)].reshape(4,4).T;hp=np.linalg.inv(ib)[:3,3];S=[]
    for m in j['meshes']:
        for p in m['primitives']:
            nm=j['materials'][p['material']]['name'];sets=[(p['attributes']['POSITION'],p['indices'])];l=p.get('extras',{}).get('lod') or (p.get('extras') or {}).get('userData',{}).get('lod') if p.get('extras') else None
            if l:sets.append((l['POSITION'],l['i']))
            S.append((nm,sets))
    hatT=[];hd=None
    for nm,s in S:
        P=acc(j,B,s[0][0])
        if nm.endswith('head'):hd=P
    if hd is None:print(n,'one piece, left alone');return
    c=np.array([(hd[:,0].min()+hd[:,0].max())/2,0,0]);top=hd[:,1].max();q=hd[hd[:,1]>top-.10];c[2]=(q[:,2].min()+q[:,2].max())/2;out=[]
    for nm,s in S:
        if 'w' in nm[len(n):] and not nm.endswith(('head','opacity','hand')):
            P=acc(j,B,s[0][0]);I=acc(j,B,s[0][1]).ravel().astype(int)
            if P[:,1].min()>hp[1]+.015 and P[:,1].max()>top-.03:hatT.append((nm,P,I))
    # scraps at the throat
    for nm,s in S:
        if any(nm==h[0] for h in hatT) or nm.endswith(('head','opacity','skinhand')):continue
        for pi,(a,b) in enumerate(s):
            P=acc(j,B,a);I=acc(j,B,b).ravel().astype(int);
            if P[:,1].max()<hp[1]-.14:continue
            C=comps(P,I);T=I.reshape(-1,3);keep=np.ones(len(T),bool)
            for k in np.unique(C):
                t=T[C==k];v=P[t.ravel()];lo,hi=v.min(0),v.max(0);e=(hi-lo).max()
                if hi[1]>hp[1]-.12 and e<.15 and abs((lo+hi)[0]/2-c[0])<.08 and (lo+hi)[2]/2>c[2]-.02 and len(t)<500:
                    keep[C==k]=False;out.append((nm,pi,len(t),lo.round(3).tolist(),hi.round(3).tolist()))
            if not keep.all() and not dry:putidx(j,B,b,T[keep])
    # skull under the hat
    if hatT:
        H=np.concatenate([P[I].reshape(-1,3,3) for _,P,I in hatT]);
        # sample the hat finely, then for each direction find the lowest hat point close to the skull
        r=np.random.default_rng(1).random((40,2));r[r.sum(1)>1]=1-r[r.sum(1)>1];X=np.concatenate([H[:,0]*(1-a-b)+H[:,1]*a+H[:,2]*b for a,b in r]);dx=X[:,0]-c[0];dz=X[:,2]-c[2];an=np.arctan2(dx,dz);ra=np.hypot(dx,dz);N=36;z=np.full(N,np.nan)
        hx=hd[hd[:,1]>top-.13];ha=np.arctan2(hx[:,0]-c[0],hx[:,2]-c[2]);hr=np.hypot(hx[:,0]-c[0],hx[:,2]-c[2])
        for k in range(N):
            a0=-np.pi+(k+.5)*2*np.pi/N;m=np.abs((ha-a0+np.pi)%(2*np.pi)-np.pi)<.2;R=hr[m].max() if m.any() else .08;q=(np.abs((an-a0+np.pi)%(2*np.pi)-np.pi)<.12)&(ra>R-.012)&(ra<R+.05)
            if q.sum()>3:z[k]=np.percentile(X[q,1],25)
        g=~np.isnan(z);ii=np.arange(N);z=np.interp(ii,ii[g],z[g],period=N);z=(np.roll(z,1)+2*z+np.roll(z,-1))/4
        for nm,s in S:
            if not nm.endswith(('head','opacity')):continue
            for a,b in s:
                P=acc(j,B,a);T=acc(j,B,b).ravel().astype(int).reshape(-1,3);M=P[T].mean(1);a_=np.arctan2(M[:,0]-c[0],M[:,2]-c[2]);k=np.floor((a_+np.pi)/(2*np.pi)*N).astype(int)%N;cut=P[T].min(1)[:,1]>z[k]+.010;out.append((nm,'cut',int(cut.sum()),len(T)))
                if not dry:putidx(j,B,b,T[~cut])
        out.append(('brim',z.min().round(3),z.max().round(3),'top',round(top,3)))
    if not dry:save(D+n+'.glb',j,B)
    print(n,hp.round(2),[h[0] for h in hatT]);[print('   ',o) for o in out]
if __name__=="__main__":
  names=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(D+'*.glb') if 'anim' not in f and 'horse' not in f and 'hero' not in f)
  for n in names:run(n)

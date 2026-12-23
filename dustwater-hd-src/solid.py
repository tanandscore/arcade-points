import numpy as np
def raster(parts,cell,base=None):
    """parts: list of (V n*3 z-up, T m*3). returns ix,iy,lo,hi,fl  (heights above ground in cm, 0=none)"""
    K=[];Z=[];UP=[]
    acc={}
    def add(p,up):
        g=base(p[:,0],p[:,1]) if base is not None else 0; r=p[:,2]-g; k=(r>.05)&(r<6); p=p[k];r=r[k];up=up[k]
        ix=np.floor(p[:,0]/cell).astype(np.int64); iy=np.floor(p[:,1]/cell).astype(np.int64); key=(ix+40000)*100000+(iy+40000)
        for nm,m,val,fn in(('lo',(r>.5)&(r<2.2),r,'min'),('hi',(r>.5)&(r<2.2),r,'max'),('fl',(r<=.62)&up,r,'max')):
            kk=key[m]; v=val[m]
            if not len(kk): continue
            o=np.lexsort((v if fn=='min' else -v,kk)); kk=kk[o]; v=v[o]; u,i=np.unique(kk,return_index=True); acc.setdefault(nm,[]).append((u,v[i]))
    for V,T in parts:
        a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; e=np.maximum(np.maximum(np.linalg.norm(b-a,axis=1),np.linalg.norm(c-b,axis=1)),np.linalg.norm(a-c,axis=1)); n=np.clip(np.ceil(e/(cell*.95)),1,160).astype(int); N=np.cross(b-a,c-a); up=np.abs(N[:,2])>.8*np.maximum(np.linalg.norm(N,axis=1),1e-12)
        for q in np.unique(n):
            I=np.where(n==q)[0]; u,v=np.meshgrid(np.arange(q+1),np.arange(q+1)); k=u+v<=q; u=u[k]/q; v=v[k]/q; w=1-u-v
            for s in range(0,len(I),max(1,3000000//len(u))):
                J=I[s:s+max(1,3000000//len(u))]; P=(a[J][:,None]*w[None,:,None]+b[J][:,None]*u[None,:,None]+c[J][:,None]*v[None,:,None]).reshape(-1,3); add(P,np.repeat(up[J],len(u)))
    def fin(nm,mx):
        L=acc.get(nm,[]); 
        if not L: return np.zeros(0,np.int64),np.zeros(0)
        k=np.concatenate([x[0] for x in L]); v=np.concatenate([x[1] for x in L]); o=np.lexsort((-v if mx else v,k)); k=k[o];v=v[o]; u,i=np.unique(k,return_index=True); return u,v[i]
    kl,vl=fin('lo',0); kh,vh=fin('hi',1); kf,vf=fin('fl',1); A=np.union1d(kl,kf); lo=np.zeros(len(A));hi=np.zeros(len(A));fl=np.zeros(len(A)); lo[np.searchsorted(A,kl)]=vl; hi[np.searchsorted(A,kh)]=vh; fl[np.searchsorted(A,kf)]=vf
    ix=A//100000-40000; iy=A%100000-40000; c=lambda v:np.clip(np.round(v*100),0,255).astype(np.uint8); return ix.astype(np.int16),iy.astype(np.int16),c(lo),c(hi),c(fl)

import sys,json,gzip,math; sys.path.insert(0,'/home/claude/rain')
import importlib,kitr,numpy as np,os
MOD=sys.argv[1] if len(sys.argv)>1 else 'city'; BK=sys.argv[2] if len(sys.argv)>2 else 'bake'; OUT=sys.argv[3] if len(sys.argv)>3 else 'city'
city=importlib.import_module(MOD)
B=np.load('w/'+BK+'.npz'); BD=np.load('w/'+BK+'_day.npz') if os.path.exists('w/'+BK+'_day.npz') else None; dout=bytearray()
PX,PY,GX,GY,GS=getattr(city,'PROBE',(-20,-4,85,65,2.0)); CH=getattr(city,'CELL',26.)
def smooth(q,n,sg,r):
    k=np.round(q/.012).astype(np.int64); nk=np.round(n*3).astype(np.int64); nk=np.where((sg>0)[:,None],0,nk); key=np.c_[k,nk,sg]; _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.ravel(); c=np.bincount(iv).astype(float); o=np.empty_like(r)
    for i in range(3): o[:,i]=(np.bincount(iv,r[:,i])/c)[iv]
    return o
out=bytearray(); parts=[]
def put(a):
    while len(out)%4: out.append(0)
    o=len(out); out.extend(np.ascontiguousarray(a).tobytes()); return o
yup=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)
ENC=lambda r:np.round(np.clip(r/6.,0,1)**(1/2.4)*255).astype(np.uint8)
for m,l in kitr.P.items():
    q=np.array([a[0] for a in l]).reshape(-1,3); uv=np.array([a[1] for a in l],float).reshape(-1,2); n=np.array([a[2] for a in l]).reshape(-1,3); t=np.array([np.tile(a[3],(4,1)) if np.ndim(a[3])==1 else a[3] for a in l],float).reshape(-1,3); sg=np.repeat([a[4] for a in l],4); al=np.repeat([a[5] for a in l],4)
    r=B['R_'+m] if 'R_'+m in B.files else np.zeros((len(q),3)); r=np.maximum(r,0)
    if 'R_'+m in B.files:
        # a corner buried in another solid reads black: lift it towards its quad's brightest corner
        g=r.reshape(-1,4,3); mx=g.max(1,keepdims=True); r=np.maximum(g,mx*.35).reshape(-1,3); r=smooth(q,n,sg,r); print(m,len(q),r.mean(0).round(3))
    if BD is not None:
        rd=np.maximum(BD['R_'+m],0) if 'R_'+m in BD.files else np.zeros((len(q),3))
        if 'R_'+m in BD.files: g=rd.reshape(-1,4,3); mx=g.max(1,keepdims=True); rd=np.maximum(g,mx*.35).reshape(-1,3); rd=smooth(q,n,sg,rd)
    P=yup(q); N=yup(n); ce=P.reshape(-1,4,3).mean(1); fl=m in('glass','sign','far','scar')
    cell=(np.floor(ce[:,0]/CH)*1000+np.floor(ce[:,2]/CH)).astype(int) if m not in('far','far2','water') else np.zeros(len(ce),int)
    for c in np.unique(cell):
        s=np.repeat(cell==c,4); p=P[s]; lo=p.min(0); ex=np.maximum(p.max(0)-lo,1e-3); u=uv[s]
        e=dict(m=m,n=int(s.sum()),lo=lo.round(4).tolist(),ex=ex.round(4).tolist())
        z=np.zeros((len(p),4),np.uint16); z[:,:3]=np.round((p-lo)/ex*65535); e['p']=put(z)
        z=np.zeros((len(p),4),np.int8); z[:,:3]=np.round(N[s]*127); e['nm']=put(z)
        if fl: e['uf']=1; e['u']=put(u.astype(np.float32))
        else:
            u=u.reshape(-1,4,2); u=(u-np.floor(u.min(1,keepdims=True))).reshape(-1,2) if m not in('ground','gfloor','groof','plain') else u.reshape(-1,2); u0=u.min(0); ue=np.maximum(u.max(0)-u0,1e-4); e['uv']=[*u0.round(5).tolist(),*ue.round(5).tolist()]; e['u']=put(np.round((u-u0)/ue*65535).astype(np.uint16))
        z=np.zeros((len(p),4),np.uint8); z[:,:3]=np.round(np.clip(t[s]/2,0,1)*255); z[:,3]=np.round(al[s]*255); e['c']=put(z)
        z=np.zeros((len(p),4),np.uint8); z[:,:3]=ENC(r[s]); e['i']=put(z); parts.append(e)
        if BD is not None: z=np.zeros((len(p),4),np.uint8); z[:,:3]=ENC(rd[s]); e['j']=len(dout); dout.extend(z.tobytes())
PI=B['PI']; pr=smooth(np.zeros((0,3)),np.zeros((0,3)),np.zeros(0),np.zeros((0,3))) if 0 else B['R_probe'].reshape(-1,6,4,3).mean(2)
def grid(pr):
    from scipy.ndimage import distance_transform_edt as D
    g=np.zeros((GX*GY,6,3),np.float32); ok=np.zeros(GX*GY,bool); ix=PI[:,1]*GX+PI[:,0]; g[ix]=pr; ok[ix]=True; _,(iy,ixx)=D(~ok.reshape(GY,GX),return_indices=True); return g.reshape(GY,GX,6,3)[iy,ixx].astype(np.float32)
g=grid(pr)
if BD is not None:
    while len(dout)%4: dout.append(0)
    pdo=len(dout); dout.extend(np.ascontiguousarray(grid(np.maximum(BD['R_probe'],0).reshape(-1,6,4,3).mean(2))).tobytes())
from scipy.ndimage import distance_transform_edt as D
po=put(g.astype(np.float32))
man=dict(parts=parts,probe=dict(o=po,nx=GX,ny=GY,x=PX,y=PY,s=GS,**({'d':pdo} if BD is not None else {})),col=[[k[0]]+[float(v) for v in k[1:]] for k in kitr.COL],lamps=[[*map(lambda v:round(float(v),2),[p[0],p[2],-p[1]]),*[round(float(c),3) for c in col],round(float(e),1),round(float(r),2)] for p,col,e,r in kitr.LAMP],smoke=[[round(s[0],2),round(s[2],2),round(-s[1],2),*[float(v) for v in s[3:]]] for s in kitr.SMOKE],area=[[round(float(v),2) for v in(p[0],p[2],-p[1],n[0],-n[1],W,H,*c,e)] for p,n,W,H,c,e in kitr.AREA if max(c)>0 and e>=8])
if hasattr(city,'RODS'): man['rods']=city.RODS
import os; os.makedirs('web/public',exist_ok=True); z=gzip.compress(bytes(out),7); open(f'web/public/{OUT}.bin','wb').write(z); json.dump(man,open(f'web/public/{OUT}.json','w'),separators=(',',':')); print('raw',len(out)/1e6,'gz',len(z)/1e6,'parts',len(parts))

if BD is not None: z=gzip.compress(bytes(dout),7); open(f'web/public/{OUT}_day.bin','wb').write(z); print('day',len(z)/1e6)

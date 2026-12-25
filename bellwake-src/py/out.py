# the land around a scanned place, made to meet its edges. python3 out.py <name> <roll> <rise>
import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *; from scipy import ndimage as nd
O='/home/claude/bell/web/public/w/'
def land(name,roll=1.,rise=.10,cut=True):
    z=np.load(f'/home/claude/bell/src/{name}_nav.npz'); T=z['T']; ox,oz=float(z['ox']),float(z['oz']); cov=nd.binary_closing(np.pad(z['cov'],12),iterations=10 if name!='pits' else 3)[12:-12,12:-12]; cov=nd.binary_fill_holes(cov) if name!='pits' else cov; H,W=T.shape
    low=nd.minimum_filter(np.where(z['cov'],T,99),31); low=np.where(low>50,np.nan,low); idx=nd.distance_transform_edt(np.isnan(low),return_distances=False,return_indices=True); low=low[tuple(idx)]; low=nd.gaussian_filter(low,14)
    R=max(W,H)*.05+4; ax=np.concatenate([np.linspace(-300,-R,30)[:-1],np.linspace(-R,R,int(R*2/.8)),np.linspace(R,300,30)[1:]]); X,Z=np.meshgrid(ax,ax); cx,cz=ox+W*.05,oz+H*.05; X=X+cx; Z=Z+cz
    fi=(X-ox)/.1; fj=(Z-oz)/.1; i=np.clip(fi.astype(int),0,W-1); j=np.clip(fj.astype(int),0,H-1); D=nd.distance_transform_edt(~cov)*.1; din=nd.distance_transform_edt(cov)*.1
    d=D[j,i]+np.hypot(np.maximum(0,np.maximum(-fi,fi-W+1)),np.maximum(0,np.maximum(-fj,fj-H+1)))*.1; inn=(din[j,i]>1.1)&(d<.05); near=low[j,i]
    def noise(s,seed): g=np.random.default_rng(seed).normal(size=(64,64)); g=nd.gaussian_filter(g,1.2,mode='wrap'); g/=g.std(); return nd.map_coordinates(g,[(Z/s)%64,(X/s)%64],order=1,mode='wrap')
    rim=np.median(low[cov&(din<2)]) if (cov&(din<2)).any() else np.median(low); k=np.clip(d/26,0,1); k=k*k*(3-2*k); nr=nd.gaussian_filter(near,1.5); near=near*np.clip(1-d/5,0,1)+nr*np.clip(d/5,0,1)
    Y=near*(1-k)+(rim+noise(9,1)*.5*roll+noise(30,2)*2.0*roll+np.clip(d-22,0,240)*rise)*k+noise(4,3)*.10*np.clip(d/3,0,1); Y=np.where(inn,-30.,Y-.05) if cut else Y
    n=len(ax); V=np.stack([X,Y,Z],-1).reshape(-1,3); q=np.arange(n*n).reshape(n,n); a,b,c,e=q[:-1,:-1].ravel(),q[:-1,1:].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(); I=np.concatenate([np.stack([a,c,b],1),np.stack([b,c,e],1)]); bad=(V[I][:,:,1]<-25).any(1); I=I[~bad]; N=normals(V,I); 
    write(O+name+'_h.glb',[('hills',[dict(V=V,N=N,uv=V[:,[0,2]]/3.2,I=I,mat='g')],dict(n=n))],dict(g=dict(r=1,m=0))); return ax,X,Y,Z
if __name__=='__main__': land(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]))

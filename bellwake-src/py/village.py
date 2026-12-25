# a drowned village: five real timber houses set along one street, on ground made for them
import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *; from scipy import ndimage as nd
import meshoptimizer as mo
rng=np.random.default_rng(3)
def ns(s,seed,X,Z): g=np.random.default_rng(seed).normal(size=(64,64)); g=nd.gaussian_filter(g,1.2,mode='wrap'); g/=g.std(); return nd.map_coordinates(g,[(Z/s)%64,(X/s)%64],order=1,mode='wrap')
def ground(X,Z):
    r=ground_(np.atleast_1d(X),np.atleast_1d(Z)); return r if np.ndim(X) else r[0]
def ground_(X,Z):  # a street running north, a mill pond to the east, banks at the sides
    X=np.asarray(X,float);Z=np.asarray(Z,float); st=np.exp(-((X-2.2*np.sin(Z*.09))/3.2)**2); y=.55+ns(11,1,X,Z)*.22+ns(3.1,2,X,Z)*.07; y=y*(1-st)+(.12+ns(5,4,X,Z)*.05)*st; pd=np.hypot((X-21)/9,(Z+6)/11); y=y-1.5*np.clip(1.25-pd,0,1); y+=np.clip(np.hypot(X/34,Z/36)-1,0,3)*3.2; return y
H=[('h3',-11.5,15,1.75),('h6',11,17,-1.4),('h8',-12.5,-1,1.5),('h12',-12,-18,1.9),('h17',9.5,-22,-1.0),('h6',22,15,2.6),('h3',-24,8,.3)]
MM={};L=[];cache={}
for k,(h,x,z,ry) in enumerate(H):
    if h not in cache:
        g=G(f'/home/claude/bell/src/{h}.glb'); ms=list(parts(g,h+'|')); V=np.concatenate([m['V'] for m in ms]); 
        # these scans were laid down z-up in places: find the up axis as the thinnest of the three that has a floor
        cache[h]=(g,ms); mm=mats_of(g,2048,h+'|')
        for o in mm.values(): o.update(r=1.,m=0,rm=None,ds=False,mask=False)
        MM.update(mm)
    g,ms=cache[h]; V=np.concatenate([m['V'] for m in ms]); lo=np.percentile(V,1,axis=0); hi=np.percentile(V,99,axis=0); c=np.array([(lo[0]+hi[0])/2,np.percentile(V[:,1],3),(lo[2]+hi[2])/2]); cs,sn=np.cos(ry),np.sin(ry); R=np.array([[cs,0,sn],[0,1,0],[-sn,0,cs]]); y=float(ground(x,z)); print(h,(hi-lo).round(1),'at',x,z,round(y,2))
    for m in ms:
        v=(m['V']-c); keep=(v[m['I']][:,:,1].max(1)>.12); L.append(dict(V=v@R.T+[x,y-.05,z],N=m['N']@R.T,uv=m['uv'],I=m['I'][keep],mat=m['mat']))
O='/home/claude/bell/web/public/w/'; items=[]; TV={}; Us=[];off=0;UV=[];UI=[];UC=[]
for k,m in enumerate(L):
    q=thin(m,30000,.01); items.append((f'village{k}',[q],None)); TV[f'V{k}']=m['V'];TV[f'I{k}']=m['I']; w=thin(m,14000,.01); a=np.asarray(MM[m['mat']]['d'].convert('RGB').resize((512,512),3)).astype(float)/255; u=w['uv']%1; col=a[np.minimum((u[:,1]*512).astype(int),511),np.minimum((u[:,0]*512).astype(int),511)]; UV.append(w['V']-normals(w['V'],w['I'])*.055);UI.append(w['I']+off);UC.append(col);off+=len(w['V'])
write(O+'village.glb',items,MM,q=82)
ax=np.arange(-38,38.01,.5); X,Z=np.meshgrid(ax,ax); n=len(ax); V=np.stack([X,ground(X,Z),Z],-1).reshape(-1,3); q=np.arange(n*n).reshape(n,n); a,b,c,e=q[:-1,:-1].ravel(),q[:-1,1:].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(); I=np.concatenate([np.stack([a,c,b],1),np.stack([b,c,e],1)]); TV[f'V{len(L)}']=V; TV[f'I{len(L)}']=I
UV.append(V-[0,.06,0]);UI.append(I+off);UC.append(np.full((len(V),3),.22)); V_=np.concatenate(UV);I_=np.concatenate(UI);C_=np.concatenate(UC); C_=np.where(C_<=.04045,C_/12.92,((C_+.055)/1.055)**2.4); write(O+'village_u.glb',[('village_u',[dict(V=V_,N=normals(V_,I_),uv=np.zeros((len(V_),2)),I=I_,mat='under',C=C_)],None)],{'under':dict(r=1,m=0,ds=True)})
np.savez('/home/claude/bell/src/village.npz',**TV)
ax=np.concatenate([np.linspace(-300,-38,30)[:-1],np.arange(-38,38.01,.4),np.linspace(38,300,30)[1:]]); X,Z=np.meshgrid(ax,ax); r=np.hypot(X,Z); Y=ground(X,Z)*np.clip(1-(r-40)/30,0,1)+(4.2+ns(30,2,X,Z)*2.2+np.clip(r-60,0,240)*.06)*np.clip((r-40)/30,0,1); n=len(ax); V=np.stack([X,Y,Z],-1).reshape(-1,3); q=np.arange(n*n).reshape(n,n); a,b,c,e=q[:-1,:-1].ravel(),q[:-1,1:].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(); I=np.concatenate([np.stack([a,c,b],1),np.stack([b,c,e],1)]); write(O+'village_h.glb',[('hills',[dict(V=V,N=normals(V,I),uv=V[:,[0,2]]/3.2,I=I,mat='g')],dict(n=n,full=1))],dict(g=dict(r=1,m=0)))

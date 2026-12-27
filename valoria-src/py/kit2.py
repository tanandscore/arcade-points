# second set: honeycomb, lattice, carved doors, tiled dome, cushions
import sys; sys.path.insert(0,'/home/claude/bell/py'); sys.path.insert(0,'/home/claude/val/py'); from kit import *; import kit,cv2; from tiles import cut; from PIL import Image
def relief(name,n,x,y,w,h,W,tris,size,seam=0,flat=0,tone=(.86,.77,.63),depth=1.,step=6,trim=None,keep=False):
    "a scanned carving as a thin solid front: true depth, thinned"
    c,N,ao,hm,_=cut(n,x,y,w,h,'=',None,None,seam,flat=flat,tone=tone,depth=depth)
    from tiles import load
    C,H=load(n); H=H[y:y+h,x:x+w].copy(); 
    if keep: c=C[y:y+h,x:x+w]
    if trim is not None: H=np.maximum(H,trim)
    H-=np.percentile(H,1); H=cv2.medianBlur(np.maximum(H,0).astype(np.float32),5); g=cv2.resize(cv2.GaussianBlur(H,(0,0),step*.5),(w//step+1,h//step+1),interpolation=cv2.INTER_AREA); a,b=g.shape; Y,X=np.mgrid[0:a,0:b]; k=W/w; V=np.c_[(X.ravel()/(b-1)-.5)*W,(1-Y.ravel()/(a-1))*h*k,g.ravel()*k]; uv=np.c_[X.ravel()/(b-1),Y.ravel()/(a-1)]; q=(Y[:-1,:-1]*b+X[:-1,:-1]).ravel(); I=np.concatenate([np.c_[q,q+b,q+b+1],np.c_[q,q+b+1,q+1]]); m=dict(V=V,uv=uv,I=I,mat=name,N=kit.normals(V,I)); m=thin(m,tris,.03)
    # the small-scale facing goes in the picture, the large shape in the mesh
    lo=cv2.GaussianBlur(H,(0,0),14); fi=H-lo; gx=cv2.Sobel(fi,cv2.CV_32F,1,0,ksize=3)/8*depth; gy=cv2.Sobel(fi,cv2.CV_32F,0,1,ksize=3)/8*depth; N=np.dstack([-gx,gy,np.ones_like(gx)]); N/=np.linalg.norm(N,axis=2,keepdims=True)
    im=lambda a,s:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize(s,3); hs=(size[0]//2,size[1]//2) if size[0]>600 else size
    M={name:dict(d=im(c*np.clip(ao,.35,1)[...,None]**.5,size),n=im(N*.5+.5,size),rm=im(np.dstack([ao,.55+.3*(1-hm),hm*0]),hs),f=[1,1,1,1],r=1,m=1,ds=False)}; I_[name]=([m],M); print(name,'size',np.ptp(m['V'],axis=0).round(2),'tris',len(m['I']))
import tiles; tiles.OUT='web/public/t/'
relief('corn','al1',778,14,1013,1140,1.75,2600,(768,864),flat=0)
relief('wdoor','al_door',432,905,1535,3345,2.5,4200,(768,1536),keep=True,step=8)
p2=np.pi/2; S5=small(512)
print({k:[(m['mat'],len(m['I']),np.ptp(m['V'],axis=0).round(2)) for m in parts(G('glb/'+k+'.glb'))][:12] for k in('mq_arch','mq_pil','mq_wall','pan5','pan8','dom','ottable','pillows','dprops','mpav')})
if __name__=='__main__' and len(sys.argv)>1: exec(open('py/kit2b.py').read())

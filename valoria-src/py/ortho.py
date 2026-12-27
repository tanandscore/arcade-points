# lays a scanned carving flat: colour, height and facing, straight on
import trimesh,numpy as np,sys,io; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
f,out,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); s=trimesh.load(f,force='scene'); P=[];U=[];T=[];M=[];im=[];n=0
for node in s.graph.nodes_geometry:
    tf,g=s.graph[node]; g=s.geometry[g]; v=trimesh.transform_points(g.vertices,tf); P.append(v);U.append(g.visual.uv if g.visual.uv is not None else np.zeros((len(v),2)));T.append(g.faces+n);n+=len(v); m=g.visual.material; t=getattr(m,'baseColorTexture',None); im.append(np.asarray(t.convert('RGB')) if t is not None else np.full((4,4,3),200,np.uint8)); M.append(np.full(len(g.faces),len(im)-1)); print(node,len(g.faces),v.min(0).round(2),v.max(0).round(2),t.size if t else None,flush=True)
P=np.concatenate(P);U=np.concatenate(U);T=np.concatenate(T);M=np.concatenate(M); e=np.ptp(P,axis=0); ax=int(np.argmin(e)); FN=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); sg=np.sign(FN[:,ax].sum()); FN/=np.linalg.norm(FN,axis=1,keepdims=True)+1e-12
up=1 if ax!=1 else 2; ri=3-ax-up; print('axis',ax,'sign',sg,'up',up,'right',ri)
lo,hi=P.min(0),P.max(0); H=int(W*e[up]/e[ri]); sc=rs.EmbreeScene(); TriangleMesh(sc,P[T].astype(np.float32)); C=np.zeros((H,W,3),np.uint8);D=np.zeros((H,W),np.float32); hits=np.zeros((H,W),bool)
r=np.zeros(3);r[ri]=1;u=np.zeros(3);u[up]=1;fw=np.zeros(3);fw[ax]=sg; hand=np.sign(np.dot(np.cross(r,u),fw)); print('hand',hand)
for y0 in range(0,H,256):
    yy,xx=np.mgrid[y0:min(H,y0+256),0:W]; k=yy.size; O=np.zeros((k,3),np.float32); fx=(xx.ravel()+.5)/W; fx=fx if hand>0 else 1-fx; O[:,ri]=lo[ri]+fx*e[ri]; O[:,up]=hi[up]-(yy.ravel()+.5)/H*e[up]; O[:,ax]=(hi if sg>0 else lo)[ax]+sg*1.; d=np.zeros_like(O); d[:,ax]=-sg
    q=sc.run(O,d,query='INTERSECT',output=True,dists=np.full(k,1e6,np.float32)); id_=q['primID']; ok=id_>=0; b1,b2=q['u'][ok],q['v'][ok]; t=T[id_[ok]]; uv=U[t[:,0]]*(1-b1-b2)[:,None]+U[t[:,1]]*b1[:,None]+U[t[:,2]]*b2[:,None]; c=np.zeros((ok.sum(),3),np.uint8); mm=M[id_[ok]]
    for i,I in enumerate(im):
        z=mm==i
        if z.any(): h,w=I.shape[:2]; c[z]=I[((1-uv[z,1])%1*h).astype(int).clip(0,h-1),(uv[z,0]%1*w).astype(int).clip(0,w-1)]
    a=C[y0:y0+256].reshape(-1,3); a[ok]=c; C[y0:y0+256]=a.reshape(-1,W,3); de=np.full(k,np.nan,np.float32); de[ok]=-q['tfar'][ok]; D[y0:y0+256]=de.reshape(-1,W); 
D=np.nan_to_num(D-np.nanmin(D)); D*=W/e[ri]   # height in pixels
np.save(out+'_h.npy',D.astype(np.float32)); Image.fromarray(C).save(out+'_c.png'); print(W,H,'height px',np.percentile(D,[1,50,99]))

# cuts repeating pieces out of the flat scans: colour with the photo's own shading taken out, facing, and one sheet of shade/polish/height
import numpy as np,cv2; from PIL import Image
OUT='web/public/t/'
def load(n): return cv2.cvtColor(cv2.imread(f'rel/{n}_c.png'),cv2.COLOR_BGR2RGB).astype(np.float32)/255,np.load(f'rel/{n}_h.npy')
def period(h,p,r=.06):
    d=h-cv2.GaussianBlur(h,(0,0),25); best=(-9,0)
    for q in range(int(p*(1-r)),int(p*(1+r))):
        a,b=d[:,:-q],d[:,q:]; c=(a*b).mean()/np.sqrt((a*a).mean()*(b*b).mean()); best=max(best,(c,q))
    return best
def cut(n,x,y,w,h,name,size,per=None,seam=60,mirror=False,depth=1.,flat=80,tone=(.86,.77,.63)):
    C,H=load(n); c=C[y:y+h]; hh=H[y:y+h]
    if per: s,p=period(hh[:,max(0,x-10):],per); k=round(w/per); w=p*k; print(name,'period',p,'match',round(s,2))
    c=c[:,x:x+w+seam].copy(); hh=hh[:,x:x+w+seam].copy(); hh-=cv2.GaussianBlur(hh,(0,0),flat*3) if flat else hh.min()
    if c.shape[1]>=w+seam and seam:
        t=np.linspace(0,1,seam)[None,:]; t=t*t*(3-2*t); hh[:,:seam]=hh[:,:seam]*t+hh[:,w:w+seam]*(1-t); c[:,:seam]=c[:,:seam]*t[...,None]+c[:,w:w+seam]*(1-t[...,None])
    c,hh=c[:,:w],hh[:,:w]; c=c**2.2
    pad=lambda a:np.concatenate([a[:,-200:],a,a[:,:200]],1); un=lambda a:a[:,200:-200]
    lum=c.mean(2); lo=un(cv2.GaussianBlur(pad(lum),(0,0),70,borderType=cv2.BORDER_REFLECT)); c=c/lo[...,None]*.42; m=c.reshape(-1,3).mean(0); c=c*(np.array(tone)**2.2/m)*(.95)
    H2=pad(hh); gx=cv2.Sobel(H2,cv2.CV_32F,1,0,ksize=3)/8*depth; gy=cv2.Sobel(H2,cv2.CV_32F,0,1,ksize=3)/8*depth; N=np.dstack([-gx,gy,np.ones_like(gx)]); N/=np.linalg.norm(N,axis=2,keepdims=True); N=un(N)
    ao=np.ones_like(H2)
    for s,k in((4,.10),(12,.05),(32,.025)): ao*=np.clip(1-np.maximum(0,cv2.GaussianBlur(H2,(0,0),s)-H2)*k*depth,.25,1)
    ao=un(ao); loc=H2-cv2.GaussianBlur(H2,(0,0),45); loc=un(cv2.GaussianBlur(loc,(0,0),1.2)); a,b=np.percentile(loc,[12,72]); hm=np.clip((loc-a)/(b-a),0,1); c=c/np.clip(ao,.5,1)[...,None]**.35
    if name[0]=='=': return np.clip(c,0,1)**(1/2.2),N,ao,hm,hh
    W,Hh=size; rs=lambda a:cv2.resize(a.astype(np.float32),(W,Hh),interpolation=cv2.INTER_AREA); c=np.clip(rs(c),0,1)**(1/2.2); N=rs(N); N/=np.linalg.norm(N,axis=2,keepdims=True); ro=.62+.25*(1-rs(hm))
    Image.fromarray((c*255).astype(np.uint8)).save(OUT+name+'_d.webp',quality=82,method=6); Image.fromarray(((N*.5+.5)*255).astype(np.uint8)).save(OUT+name+'_n.webp',quality=88,method=6); Image.fromarray((np.dstack([rs(ao),ro,rs(hm)])*255).clip(0,255).astype(np.uint8)).save(OUT+name+'_a.webp',quality=80,method=6); print(name,w,h,'->',size)
if __name__=='__main__':
    cut('al3',60,62,824,920,'z_rose',(1024,1024),824)
    cut('al3',60,1052,1332,440,'z_dado',(1024,336),333)
    cut('al1',778,1185,1013,455,'z_knot',(1024,460),None,0)
    cut('al1',535,1700,1505,500,'z_vine',(1024,340),None,0)
    cut('al2',480,20,1188,325,'z_crest',(1024,280),297)
    cut('al_door',345,585,1700,285,'z_nich',(1024,172),188)

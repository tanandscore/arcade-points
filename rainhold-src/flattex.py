# two pictures for the glass plain: how it cracked (R edge distance, G plate id, B hairline cracks), and a strike scar
import numpy as np, math; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter, zoom; from PIL import Image
N=1024; g=np.random.default_rng(5); y,x=np.mgrid[0:N,0:N]/N
def wn(s,amp,seed):
    r=np.random.default_rng(seed).normal(0,1,(N,N)); f=np.fft.fft2(r); k=np.fft.fftfreq(N)*N; K=np.hypot(*np.meshgrid(k,k)); f*=np.exp(-(K/s)**2); n=np.fft.ifft2(f).real; return n/n.std()*amp
def vor(n,seed,wob):
    p=np.random.default_rng(seed).random((n,2)); P=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); X=np.stack([x+wn(7,wob,seed+1)+wn(40,wob*.16,seed+3),y+wn(7,wob,seed+2)+wn(40,wob*.16,seed+4)],-1).reshape(-1,2); d,i=cKDTree(P).query(X,k=2)
    a,b=P[i[:,0]],P[i[:,1]]; e=((b-a)*( (a+b)/2-X)).sum(1)/np.linalg.norm(b-a,axis=1); return np.abs(e).reshape(N,N),(i[:,0]%n).reshape(N,N)
e,i=vor(17,3,.012); e2,i2=vor(120,9,.006); idr=np.random.default_rng(1).random(17)[i]
R=np.clip(e/.030,0,1)**.7; use=(np.random.default_rng(4).random(17)>.45)[i]; B=1-np.clip(1-e2/.0022,0,1)*np.where(use,1,.12)
Image.fromarray((np.stack([R,idr,B],-1)*255).astype(np.uint8)).save('web/public/t/plate.webp',lossless=True)
# strike scar: branches grown outward from the middle
M=np.zeros((N,N),np.float32); D=np.full((N,N),9.,np.float32); g=np.random.default_rng(12)
def br(p,a,L,w,lv,run):
    n=int(L/2); 
    for k in range(n):
        t=k/n; a+=g.normal(0,.13); p=p+2*np.array([math.cos(a),math.sin(a)]); ix,iy=int(p[0]),int(p[1])
        if not(4<ix<N-4 and 4<iy<N-4): return
        r=max(1,int(w*(1-t)+.6)); M[iy-r:iy+r+1,ix-r:ix+r+1]=np.maximum(M[iy-r:iy+r+1,ix-r:ix+r+1],(1-t*.5)*(.95**lv)); 
        if lv<5 and g.random()<.055: br(p.copy(),a+g.choice([-1,1])*g.uniform(.35,.95),L*(1-t)*g.uniform(.4,.8),w*.62,lv+1,run+k*2)
for k in range(9): br(np.array([N/2,N/2]),2*math.pi*k/9+g.normal(0,.18),g.uniform(330,480),4.2,0,0)
s=np.maximum(gaussian_filter(M,1.0),0); gl=gaussian_filter(M,9)*2.2; r=np.hypot(x-.5,y-.5)*2; fade=np.clip(1.05-r,0,1)**.5
Image.fromarray((np.stack([np.clip(s*1.3,0,1)*fade,np.clip(gl,0,1)*fade,np.clip(r,0,1)],-1)*255).astype(np.uint8)).save('web/public/t/scar.webp',quality=92)

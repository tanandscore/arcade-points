# turns the pictures into pencil drawings in a notebook
import cv2,numpy as np,glob,os
O='public/sk/'; r=np.random.default_rng(4); W,H=720,480
def hatch(a,seed,sp=6.6):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); q=np.random.default_rng(seed); wob=cv2.GaussianBlur(q.normal(0,1,(H,W)).astype(np.float32),(0,0),22)*55; u=x*np.cos(a)+y*np.sin(a)+wob*.16; k=.5+.5*np.sin(u*2*np.pi/sp); g=cv2.GaussianBlur(q.random((H,W)).astype(np.float32),(0,0),.8); g2=cv2.GaussianBlur(q.random((H,W)).astype(np.float32),(0,0),9); g2=(g2-g2.mean())/g2.std(); return np.clip((k-.50)*2.6,0,1)*np.clip(.75+g2*.35,.15,1)*np.clip(.55+g*.8,0,1)
hs=[hatch(.78,1),hatch(-.62,2),hatch(1.5,3,5.6)]
for f in sorted(glob.glob('/tmp/sk/*.jpg')):
    im=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_AREA); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; g=cv2.bilateralFilter(g,9,.12,6); lo,hi=np.percentile(g,2),np.percentile(g,97); g=np.clip((g-lo)/(hi-lo),0,1)**.85
    b=cv2.GaussianBlur(g,(0,0),1.1); e=np.clip((cv2.GaussianBlur(g,(0,0),2.2)-b)*9,0,1)+np.clip(np.hypot(cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1))*1.25-.10,0,1)*.85
    # the hand is never quite steady
    y,x=np.mgrid[0:H,0:W].astype(np.float32); n=[cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),14)*22 for _ in range(4)]; e1=cv2.remap(e,x+n[0],y+n[1],1); e2=cv2.remap(e,x+n[2]+1.4,y+n[3]-1,1); ln=np.clip(np.maximum(e1,e2*.55),0,1); t=1-g; t=cv2.GaussianBlur(t,(0,0),2)
    sh=np.clip((t-.30)/.35,0,1)*hs[0]*.55+np.clip((t-.55)/.3,0,1)*hs[1]*.55+np.clip((t-.76)/.2,0,1)*hs[2]*.6; gr=cv2.GaussianBlur(r.random((H,W)).astype(np.float32),(0,0),.7); ink=np.clip(ln*1.0+sh,0,1)*np.clip(.55+(gr-.35)*2.2,.35,1.1)
    # fades out before the paper ends
    cx,cy=(x/W-.5)*2,(y/H-.5)*2; ed=(np.abs(cx)**3.2+np.abs(cy)**3.2)+cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),16)*4.5*.35; ink*=np.clip((1.02-ed)/.30,0,1); out=255*(1-ink[...,None]*(1-np.array([.24,.21,.20]))); cv2.imwrite(O+os.path.basename(f)[:-4]+'.webp',np.clip(out,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,62])
print(len(glob.glob(O+'*.webp')),sum(os.path.getsize(q) for q in glob.glob(O+'*.webp'))/1e6)

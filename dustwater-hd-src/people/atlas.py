import cv2,numpy as np
def cell(f,g=1.12):
    m=cv2.imread(f,-1).astype(np.float32); a=m[...,3:]/255; w=cv2.GaussianBlur(a[...,0],(0,0),18)[...,None]; bl=cv2.GaussianBlur(m[...,:3]*a,(0,0),18)/np.maximum(w,1e-3); w2=cv2.GaussianBlur(a[...,0],(0,0),90)[...,None]; b2=cv2.GaussianBlur(m[...,:3]*a,(0,0),90)/np.maximum(w2,1e-4); bl=np.where(w>.02,bl,b2); rgb=(m[...,:3]*a+bl*(1-a)); o=cv2.resize(np.dstack([rgb,np.clip(a*g,0,1)*255]),(512,512),interpolation=cv2.INTER_AREA); o[:3,:,3]=0; o[:,:3,3]=o[:,-3:,3]=0; return o
at=np.zeros((512,2048,4),np.uint8)
for i in range(4): at[:,i*512:i*512+512]=np.clip((cell(f'/tmp/imp_{i}.png',1.35)*np.array([1.55,1.6,1.5,1] if i<2 else [1.0,1.12,1.0,1])),0,255)
cv2.imwrite('/home/claude/dwtown/web/public/t/trees.webp',at,[cv2.IMWRITE_WEBP_QUALITY,88])
L=cv2.imread('/home/claude/dwtown/web/public/t/leaf.webp',-1)
import os
if not os.path.exists('leaf0.webp'): open('leaf0.webp','wb').write(open('/home/claude/dwtown/web/public/t/leaf.webp','rb').read())
L=cv2.imread('leaf0.webp',-1)
for c,n,t in((5,'g5',(.80,1.03,1.02)),(6,'g6',(.72,1.0,.90))):
    q=cell(f'/tmp/imp_{n}.png',1.0); g=(q[...,:3]@[.11,.59,.3])[...,None]; q[...,:3]=(q[...,:3]*.55+g*.45*np.array(t))*np.array(t)*1.12; y,x=(c//4)*512,(c%4)*512; L[y:y+512,x:x+512]=np.clip(q,0,255)
cv2.imwrite('/home/claude/dwtown/web/public/t/leaf.webp',L,[cv2.IMWRITE_WEBP_QUALITY,88])
s=cv2.imread('sunflowers_puresky.jpg'); H,W=s.shape[:2]; s=np.roll(s[:H//2],int((.894-.601)*W),1).astype(np.float32); g=(s@[.11,.59,.3])[...,None]; s=(s*.86+g*.14)*np.array([.97,.99,1.06]); cv2.imwrite('/home/claude/dwtown/web/public/t/sky.webp',np.clip(s,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])

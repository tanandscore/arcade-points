import OpenEXR, numpy as np, cv2, sys
n=sys.argv[1]; f=OpenEXR.File(f'/tmp/r_{n}.exr'); ch={}
for p in f.parts:
    for k,v in p.channels.items(): ch[(p.name() or '')+'|'+k]=v.pixels
if len(sys.argv)>2: print(list(ch))
def g(s): return [v for k,v in ch.items() if s in k][0]
try: im=g('Combined')
except: im=np.dstack([[v for k,v in ch.items() if k.endswith('Combined.'+c)][0] for c in 'RGB'])
im=np.asarray(im)[...,:3].astype(np.float32); m=np.asarray(g('Mist')).astype(np.float32); m=m[...,0] if m.ndim==3 else m
dist=12+m*900; sky=m>.999; h=im.shape[0]; yy=np.linspace(0,1,h)[:,None]
fog=1-np.exp(-(dist-12)/330); fog=np.where(sky,.55*np.clip((yy-.15)/.38,0,1),fog)[...,None]
hz=np.array([1.0,.80,.58])*0.62; x=im*(1-fog)+hz*fog
x*=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
b=np.clip(x-1,0,4); b=cv2.GaussianBlur(b,(0,0),h/40)*.35+cv2.GaussianBlur(b,(0,0),h/150)*.25; x=x+b
A=np.array([[.59719,.35458,.04823],[.076,.90834,.01566],[.0284,.13383,.83777]]);O=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]])
v=x@A.T; v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.432951)+.238081); x=np.clip(v@O.T,0,1)**(1/2.2)
l=x.mean(2,keepdims=True); x=l+(x-l)*.9; x=x*np.array([1.02,1.,.965])
r=np.hypot(np.linspace(-1,1,im.shape[1])[None],np.linspace(-1,1,h)[:,None]); x*=(1-.22*np.clip(r-.45,0,1)**1.5)[...,None]
cv2.imwrite(f'/tmp/{n}.jpg',(np.clip(x,0,1)[...,::-1]*255).astype(np.uint8),[1,93])

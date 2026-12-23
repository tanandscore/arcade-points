import numpy as np, cv2, random
P='/home/claude/wildwest/game/assets/ph/'
rng=np.random.default_rng(4)
def rd(n): return cv2.imread(P+n)
def tnoise(n,scales,seed):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); w=0
    for s,a in scales:
        g=r.random((s[1],s[0])).astype(np.float32); g=np.pad(g,2,mode='wrap')
        b=cv2.resize(g,None,fx=n/s[0],fy=n/s[1],interpolation=cv2.INTER_CUBIC)
        oy=int(2*n/s[1]);ox=int(2*n/s[0]); o+=a*b[oy:oy+n,ox:ox+n]; w+=a
    return o/w
N=1024
g=cv2.resize(rd('brown_planks_03_diff.jpg'),(N,N)); gn=cv2.resize(rd('brown_planks_03_nor_gl.jpg'),(N,N)); ga=cv2.resize(rd('brown_planks_03_arm.jpg'),(N,N))
def out(name,d,n=None,r=None):
    cv2.imwrite(f'tex/{name}_d.jpg',np.clip(d,0,255).astype(np.uint8),[1,93])
    if n is not None: cv2.imwrite(f'tex/{name}_n.jpg',n,[1,93])
    if r is not None: cv2.imwrite(f'tex/{name}_r.jpg',np.clip(r,0,255).astype(np.uint8),[1,93])
gf=g.astype(np.float32); lum=gf.mean(2)/gf.mean()
warm=gf*np.array([0.72,0.93,1.12])*1.25          # sun-browned timber
out('wood',warm,gn,ga[:,:,1])
out('woodgrey',gf*np.array([0.92,1.0,1.06])*1.25,gn,ga[:,:,1])
out('wooddark',gf*np.array([0.42,0.58,0.78])*0.9,gn,ga[:,:,1])
det=lum-cv2.GaussianBlur(lum,(0,0),25)
flake=tnoise(N,[((40,8),1),((120,30),.8),((300,90),.6)],7)-det*0.35
def paint(name,rgb,cover,seed):
    f=np.roll(flake,seed*137,0); t=np.quantile(f,cover); m=np.clip((t-f)/0.035,0,1)
    edge=np.clip(1-np.abs(t-f)/0.03,0,1)
    dirt=tnoise(N,[((12,4),1),((50,10),.6)],seed)[...,None]
    col=np.array(rgb[::-1],np.float32)*(0.80+0.28*dirt)*(0.75+0.25*np.clip(lum,0.4,1.3))[...,None]
    d=warm*0.95*(1-m[...,None])+col*m[...,None]; d*=1-0.25*edge[...,None]
    h=cv2.GaussianBlur(m,(0,0),1.2); gx=cv2.Sobel(h,cv2.CV_32F,1,0); gy=cv2.Sobel(h,cv2.CV_32F,0,1)
    n=gn.astype(np.float32).copy(); n[:,:,2]-=gx*28; n[:,:,1]+=gy*28
    out(name,d,np.clip(n,0,255).astype(np.uint8),ga[:,:,1]*(1-m)+150*m)
paint('pwhite',(205,196,176),.80,1); paint('pred',(106,52,40),.74,2); paint('pgreen',(84,96,76),.78,3)
paint('pochre',(172,140,90),.76,4); paint('pblue',(92,112,122),.72,5); paint('pbrown',(74,46,30),.85,6)
# brick: 1 tile = 2 m, 8 bricks x 26 courses
H=np.zeros((N,N),np.float32); D=np.zeros((N,N,3),np.float32); cr=26; cw=N/8
mort=np.array([122,142,152],np.float32); D[:]=mort
nz=tnoise(N,[((60,60),1),((200,200),1),((400,400),.7)],9)
for i in range(cr):
    y0=int(i*N/cr)+4; y1=int((i+1)*N/cr)-3
    for j in range(-1,9):
        x0=int(j*cw+(i%2)*cw/2)+4; x1=int(x0+cw-8); k=rng.random(); c=np.array([58,74,122])*(0.62+0.55*k)+rng.normal(0,2.5,3)
        a,b=max(x0,0),min(x1,N)
        if b>a: D[y0:y1,a:b]=c; H[y0:y1,a:b]=1
D*= (0.72+0.56*nz)[...,None]
h=cv2.GaussianBlur(H,(0,0),1.6)+nz*0.35; gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)
v=np.dstack([-gx*1.3,gy*1.3,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True)
out('brick',D,((v[:,:,::-1]*.5+.5)*255).astype(np.uint8),np.full((N,N),225.)-H*15)
for n,s in [('dirt_floor','dirt'),('brown_mud_dry','mud'),('aerial_sand','sand'),('cliff_side','cliff'),('dense_sand','dsand')]:
    out(s,rd(n+'_diff.jpg').astype(np.float32),rd(n+'_nor_gl.jpg'),rd(n+'_arm.jpg')[:,:,1])
im=np.hstack([cv2.resize(cv2.imread(f'tex/{k}_d.jpg'),(330,330)) for k in ['wood','pwhite','pred','pgreen','pochre','brick']]); cv2.imwrite('/tmp/t2.jpg',im)

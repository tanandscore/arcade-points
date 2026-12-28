import numpy as np, cv2
exec(open('maketex2.py').read().split('N=1024; rng')[0]); N=1536; rng=np.random.default_rng(8)
dirt=rd('dirt',N); mud=rd('mud',N); cl=cv2.imread(T+'cliff_d.jpg').astype(np.float32)
lum=lambda a:a@np.array([.2,.4,.4],np.float32)
g=tn(N,[((7,7),1),((18,18),.7),((50,50),.4)],3); f=tn(N,[((200,200),1),((520,520),.9)],4)
dl=lum(dirt); dl/=cv2.GaussianBlur(dl,(0,0),40); ml=lum(mud); ml/=cv2.GaussianBlur(ml,(0,0),40)
k=np.clip((g-.42)/.18,0,1); det=dl*(1-k)+ml*k
base=np.array([92,122,150],np.float32)*(det**1.25)[...,None]*(.80+.34*g+.12*(f-.5))[...,None]
H=(det-1)*.9+f*.25
def wrapblit(cx,cy,R,fn):
    s=int(R*1.8); y,x=np.mgrid[-s:s+1,-s:s+1].astype(np.float32); iy=(int(cy)+np.arange(-s,s+1))%N; ix=(int(cx)+np.arange(-s,s+1))%N; fn(np.ix_(iy,ix),x,y)
# hoof prints: a pressed horseshoe with a pushed up rim, some half trodden away
for i in range(19):
    R=rng.uniform(26,31); a=rng.uniform(0,6.28); st=rng.uniform(.2,.95)**1.4
    def fn(I,x,y,R=R,a=a,st=st):
        u=x*np.cos(a)+y*np.sin(a); v=-x*np.sin(a)+y*np.cos(a); r=np.hypot(u,v*.88); an=np.arctan2(u,-v); ring=np.exp(-((r-R*.78)/(R*.17))**2)*np.clip((2.45-np.abs(an))/.4,0,1); bowl=np.exp(-(r/(R*.85))**4)*.35; rim=np.exp(-((r-R*1.12)/(R*.14))**2)*.55
        H[I]+=(-ring*1.6-bowl+rim)*st; base[I]*=(1-.62*ring*st-.16*bowl*st+.16*rim*st)[...,None]
    wrapblit(*rng.uniform(0,N,2),R,fn)
# boot marks
for i in range(10):
    a=rng.uniform(0,6.28); st=rng.uniform(.3,.7)
    def fn(I,x,y,a=a,st=st):
        u=x*np.cos(a)+y*np.sin(a); v=-x*np.sin(a)+y*np.cos(a); s=np.clip(1-((u/14)**2+((v+16)/26)**2),0,1)**.4+np.clip(1-((u/11)**2+((v-24)/11)**2),0,1)**.4; H[I]-=s*st; base[I]*=(1-.16*s*st)[...,None]
    wrapblit(*rng.uniform(0,N,2),48,fn)
# pebbles pressed into the dirt, cut from real rock
n=1050
for i in range(n):
    R=min(26,2.5+rng.exponential(3.6)); a=rng.uniform(0,3.14); e=rng.uniform(.6,.95); ph=rng.uniform(0,6.28,3); b=rng.uniform(.75,1.35); ox,oy=rng.integers(0,cl.shape[0]-90,2)
    def fn(I,x,y):
        u=x*np.cos(a)+y*np.sin(a); v=(-x*np.sin(a)+y*np.cos(a))/e; t=np.arctan2(v,u); q=R*(1+.12*np.sin(t*2+ph[0])+.08*np.sin(t*3+ph[1])+.05*np.sin(t*5+ph[2])); r=np.hypot(u,v)/q; m=np.clip((1-r)*R*.7,0,1); s=np.clip(1-r*r,0,1)**.5; sh=np.clip(1.35-r,0,.35)/.35*(1-m)
        c=cl[oy:oy+m.shape[0],ox:ox+m.shape[1]]; l=lum(c); c=(l/max(1,l.mean()))[...,None]*np.array([98,120,140],np.float32)*b*(.7+.35*s)[...,None]; base[I]=base[I]*(1-.35*sh)[...,None]*(1-m)[...,None]+c*m[...,None]; H[I]=H[I]*(1-m)+(H[I]*.3+s*min(2.2,.5+R*.09))*m
    wrapblit(*rng.uniform(0,N,2),R,fn)
nn=nrm(cv2.GaussianBlur(H.astype(np.float32),(0,0),1.3),1.5); W='web/public/t/'
cv2.imwrite(W+'road_d.webp',np.clip(base,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(W+'road_n.webp',nn,[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite('/tmp/rt.jpg',np.hstack([np.clip(base,0,255).astype(np.uint8)[:900,:900],nn[:900,:900]])); print(base.mean((0,1)))

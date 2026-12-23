import cv2,numpy as np
P='/home/claude/ph/'; N=1024; O='/home/claude/dwtown/tex/'
def rd(n,s): return cv2.resize(cv2.imread(P+n+'_'+s+'.jpg'),(N,N),interpolation=cv2.INTER_AREA)
def rot(d,n,r): # rotate 90 so the grain runs sideways; the normal's x and y swap with it
    d=cv2.rotate(d,cv2.ROTATE_90_CLOCKWISE); r=cv2.rotate(r,cv2.ROTATE_90_CLOCKWISE); m=cv2.rotate(n,cv2.ROTATE_90_CLOCKWISE).astype(np.int16); B,G,R=m[...,0],m[...,1],m[...,2]; return d,np.dstack([B,255-R,G]).clip(0,255).astype(np.uint8),r
from kit_str import STR
def seams(d): # where the gaps between planks are (planks run sideways here)
    g=cv2.cvtColor(np.clip(d,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32).mean(1); g=g-cv2.GaussianBlur(g[:,None],(1,0) if 0 else (1,81),0)[:,0]; o=[]
    for y in np.argsort(g):
        if g[y]>-9: break
        if all(abs(y-q)>34 for q in o): o.append(int(y))
    return sorted(o)
def relay(k,d,n,r): # lay the scanned planks out in the nine board strips the buildings use, grain running up
    d=np.clip(d,0,255).astype(np.uint8); r=r if r.ndim==2 else r[...,1]; S=seams(SRC.get(k,d)); P=[(a+5,b-5) for a,b in zip(S,S[1:]) if b-a>40]; md=np.median([b-a for a,b in P]) if P else 0; P=[p for p in P if p[1]-p[0]>md*.7]
    if len(P)<3: P=[(i*110+10,i*110+110) for i in range(9)]
    d,n2,r=rot(d,n,r); D=np.zeros_like(d)+18; M=np.zeros_like(n)+np.array([255,128,128],np.uint8); R=np.full_like(r,230); q=np.random.default_rng(len(k)*7+ord(k[1])); od=[i%len(P) for i in range(9)]; q.shuffle(od)
    for (u0,u1),i in zip(STR,od):
        a,b=P[i]; a,b=N-b,N-a; x0,x1=int(u0*N)-1,int(u1*N)+1; sh=int(q.integers(0,N)); f=int(q.integers(0,2))
        for A,B in((d,D),(n2,M),(r,R)):
            c=np.roll(A[:,a:b],sh,0); c=cv2.resize(c,(x1-x0,N),interpolation=cv2.INTER_AREA); B[:,max(0,x0):min(N,x1)]=c[:,:min(N,x1)-max(0,x0)]
    return D,M,R
SRC={}
def out(k,d,n,r):
    if k!='brick': d,n,r=relay(k,d,n,r)
    cv2.imwrite(O+k+'_d.jpg',np.clip(d,0,255).astype(np.uint8),[1,94]); cv2.imwrite(O+k+'_n.jpg',n,[1,94]); cv2.imwrite(O+k+'_r.jpg',np.clip(r if r.ndim==2 else r[...,1],0,255).astype(np.uint8),[1,92])
def tone(d,m,sat=1,con=1): d=d.astype(np.float32); g=d.mean(2,keepdims=True); d=g+(d-g)*sat; mu=d.mean((0,1)); return (d/mu-1)*con*np.array(m[::-1],np.float32)+np.array(m[::-1],np.float32)
a=[rd('weathered_brown_planks',s) for s in 'dnr']; out('wood',tone(a[0],(128,98,70),.8,1.05),a[1],a[2])
b=rot(*[rd('wood_planks_grey',s) for s in 'dnr']); out('woodgrey',tone(b[0],(128,118,104),.7,1.1),b[1],b[2])
c=[rd('weathered_plank_siding',s) for s in 'dnr']; out('wooddark',tone(c[0],(62,46,34),.9,1.0),c[1],c[2])
g=[rd('green_rough_planks',s) for s in 'dnr']; bl=[rd('blue_painted_planks',s) for s in 'dnr']; pe=[rd('wood_peeling_paint_weathered',s) for s in 'dnr']; ti=rot(*[rd('weathered_peeling_timber',s) for s in 'dnr'])
base=tone(b[0],(122,104,84),.8,1.15)
def paint(k,src,rgb,mask,wear=1.,grime=.35,seed=1):
    d=src[0].astype(np.float32); L=d.mean(2); m=np.clip(mask,0,1); mu=(L*m).sum()/m.sum(); q=(L/mu)[...,None]; q=1+(q-1)*.85
    r=np.random.default_rng(seed); z=cv2.resize(r.random((6,6)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(r.random((3,60)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*.4
    col=np.array(rgb[::-1],np.float32)*q; dirt=np.array((88,108,128),np.float32)*q; col=col*(1-grime*z[...,None])+dirt*grime*z[...,None]
    bare=base*np.clip(q,.4,1.0); o=bare*(1-m[...,None])+col*m[...,None]; SRC[k]=src[0]; out(k,o,src[1],src[2])
gd=g[0].astype(np.float32); mg=1-np.clip((np.minimum(gd[...,2],gd[...,0])-112)/28,0,1); mg*=np.clip((gd.mean(2)-28)/26,0,1)
bd=bl[0].astype(np.float32); mb=np.clip((bd[...,0]-bd[...,2]-4)/14,0,1)*np.clip((bd.mean(2)-30)/25,0,1)
pd=pe[0].astype(np.float32); mp=1-np.clip((pd[...,2]-pd[...,0]-2)/22,0,1)
mg2=cv2.GaussianBlur(mg,(0,0),.7)
paint('pgreen',g,(82,96,74),mg2,seed=1); paint('pblue',bl,(104,122,130),mb,seed=2); paint('pwhite',g,(206,198,180),np.roll(mg2,300,1),grime=.42,seed=3); paint('pred',bl,(112,46,36),np.maximum(mb,.55*(bd.mean(2)>60)),seed=4); paint('pochre',g,(168,138,88),np.roll(mg2,520,1),seed=5); paint('pbrown',pe,(74,50,36),mp,seed=6,grime=.3)
k=[rd('brick_wall_006',s) for s in 'dnr']; out('brick',tone(k[0],(122,72,54),.75,1.05),k[1],k[2])
def big(k,src,m,sat,con,s=2048):
    d,n,r=[cv2.imread(P+src+'_'+q+'.jpg') for q in 'dnr']; d=tone(d,m,sat,con); cv2.imwrite(O+k+'_d.jpg',np.clip(d,0,255).astype(np.uint8),[1,93]); cv2.imwrite(O+k+'_n.jpg',n,[1,93]); cv2.imwrite(O+k+'_r.jpg',r[...,1],[1,90])
big('dirt','dry_ground_rocks',(158,122,84),.85,1.0); big('mud','gravelly_sand',(150,112,76),.85,1.15); big('cliff','rock_face_03',(158,118,86),1.0,1.1)
im=np.hstack([cv2.resize(cv2.imread(f'{O}{k}_d.jpg'),(300,300)) for k in('wood','woodgrey','wooddark','pwhite','pred','pgreen')]); im2=np.hstack([cv2.resize(cv2.imread(f'{O}{k}_d.jpg'),(300,300)) for k in('pochre','pblue','pbrown','brick','dirt','cliff')]); cv2.imwrite('/tmp/t2.jpg',np.vstack([im,im2]))

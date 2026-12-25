import numpy as np,sys,json; from scipy import ndimage as nd
from PIL import Image,ImageDraw
name=sys.argv[1]; z=np.load(f'/home/claude/bell/src/{name}.npz'); P=[]
for k in range(len(z.files)//2):
    V,I=z[f'V{k}'],z[f'I{k}']; a,b,c=V[I[:,0]],V[I[:,1]],V[I[:,2]]; n=np.cross(b-a,c-a); up=n[:,1]/(np.linalg.norm(n,axis=1)+1e-12); q=up>.25
    for w in((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45)): P.append((a*w[0]+b*w[1]+c*w[2])[q])
P=np.concatenate(P); lo=P.min(0); hi=P.max(0); S=.1; ox,oz=np.floor(lo[0]),np.floor(lo[2]); W,H=int((hi[0]-ox)/S)+2,int((hi[2]-oz)/S)+2; W+=(-W)%5; H+=(-H)%5; T=np.full(W*H,-99.); i=((P[:,0]-ox)/S).astype(int)+((P[:,2]-oz)/S).astype(int)*W; np.maximum.at(T,i,P[:,1]); T=T.reshape(H,W); hole=T<-50; cov=~hole
idx=nd.distance_transform_edt(hole,return_distances=True,return_indices=True); far=idx[0]>4; T=T[tuple(idx[1])]
h,w=H//5,W//5; B=T.reshape(h,5,w,5).transpose(0,2,1,3).reshape(h,w,25); C=np.median(B,2); lo_,hi_=np.percentile(B,12,axis=2),np.percentile(B,88,axis=2); F=far.reshape(h,5,w,5).transpose(0,2,1,3).reshape(h,w,25).mean(2)>.3; RG,STP=dict(caves=(1.15,.8)).get(name,(.62,.42))
if name=='caves': C=nd.gaussian_filter(C,.8)*.6+C*.4
blk=(hi_-lo_>RG)|F
e=nd.binary_erosion(~F,iterations=3); blk|=~e
LINK=dict(ring=[((15.3,3.2),(28.,3.2),1.3)]).get(name,[])
for (xa,za),(xb,zb),wd in LINK:
    n=80; ya=C[int((za-oz)/.5),int((xa-ox)/.5)]; yb=C[int((zb-oz)/.5),int((xb-ox)/.5)]; print('link',ya,yb)
    for j in range(h):
        for i in range(w):
            x,z_=ox+(i+.5)*.5,oz+(j+.5)*.5; t=((x-xa)*(xb-xa)+(z_-za)*(zb-za))/((xb-xa)**2+(zb-za)**2)
            if 0<=t<=1 and np.hypot(x-xa-(xb-xa)*t,z_-za-(zb-za)*t)<wd: C[j,i]=ya+(yb-ya)*t; blk[j,i]=False; T[j*5:j*5+5,i*5:i*5+5]=C[j,i]
# reachable from the biggest walkable area
def comp(blk):
    lab=np.zeros((h,w),int); n=0; best=[]
    for j in range(h):
        for i in range(w):
            if blk[j,i] or lab[j,i]: continue
            n+=1; st=[(j,i)]; lab[j,i]=n; c=0
            while st:
                y,x=st.pop(); c+=1
                for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
                    a,b=y+dy,x+dx
                    if 0<=a<h and 0<=b<w and not blk[a,b] and not lab[a,b] and abs(C[a,b]-C[y,x])<STP: lab[a,b]=n; st.append((a,b))
            best.append((c,n))
    return lab,sorted(best)[::-1]
lab,best=comp(blk); print('grid',w,h,'origin',ox,oz,'areas',best[:8]); reach=np.isin(lab,[n for c,n in best if c>60])
np.savez(f'/home/claude/bell/src/{name}_nav.npz',C=C,B=~reach|blk,ox=ox,oz=oz,lab=lab,T=T,cov=cov)
im=Image.new('RGB',(w*10,h*10)); d=ImageDraw.Draw(im); q=(C-C.min())/(np.percentile(C,99)-C.min()); col=[(80,200,120),(230,180,60),(90,140,240),(220,90,200),(120,220,220),(240,120,80)]; rk={n:k for k,(c,n) in enumerate(best)}
for j in range(h):
    for i in range(w):
        g=int(40+200*min(1,q[j,i])); c=(g,g,g)
        if reach[j,i]: k=rk[lab[j,i]]; cc=col[min(k,5)]; c=tuple(int(x*(.45+.55*min(1,q[j,i]*2))) for x in cc)
        d.rectangle([i*10,j*10,i*10+9,j*10+9],fill=c)
for i in range(0,w,10): d.text((i*10+1,1),f'{ox+i*.5:.0f}',fill=(255,60,60))
for j in range(0,h,10): d.text((1,j*10+1),f'{oz+j*.5:.0f}',fill=(255,60,60))
im.save(f'/tmp/{name}_nav.png')
import struct
fl=(~reach|blk).astype(np.uint8); hf=np.round((C)*1000).astype(np.int32); ft=np.round(np.clip(T,-30,30)*1000).astype(np.int16)
tall=(C>nd.minimum_filter(C,9)+1.3)&(fl>0); fl[tall]|=2
hd=json.dumps(dict(step=STP,w=w,h=h,ox=float(ox),oz=float(oz),fw=W,fh=H,fs=S)).encode(); hd+=b' '*(-len(hd)%4)
open(f'/home/claude/bell/web/public/w/{name}.bin','wb').write(struct.pack('<I',len(hd))+hd+hf.astype('<i4').tobytes()+ft.astype('<i2').tobytes()+fl.tobytes()); print('nav',w,h,W,H)

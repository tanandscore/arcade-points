import numpy as np, cv2, sys
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/dwtown/'; T=D+'tex/'
def tn(n,sc,seed):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32); w=0
    for (sx,sy),a in sc:
        g=np.pad(r.random((sy,sx)).astype(np.float32),2,mode='wrap'); b=cv2.resize(g,None,fx=n/sx,fy=n/sy,interpolation=cv2.INTER_CUBIC); oy,ox=int(2*n/sy),int(2*n/sx); o+=a*b[oy:oy+n,ox:ox+n]; w+=a
    return o/w
def nrm(h,k): 
    h=np.pad(h,4,mode='wrap'); gx=cv2.Sobel(h,cv2.CV_32F,1,0)[4:-4,4:-4]; gy=cv2.Sobel(h,cv2.CV_32F,0,1)[4:-4,4:-4]; v=np.dstack([-gx*k,gy*k,np.ones_like(gx)]); v/=np.linalg.norm(v,axis=2,keepdims=True); return ((v[:,:,::-1]*.5+.5)*255).astype(np.uint8)
def out(n,d,nn=None,r=None):
    cv2.imwrite(T+n+'_d.jpg',np.clip(d,0,255).astype(np.uint8),[1,92])
    if nn is not None: cv2.imwrite(T+n+'_n.jpg',nn,[1,92])
    if r is not None: cv2.imwrite(T+n+'_r.jpg',np.clip(r,0,255).astype(np.uint8),[1,90])
rd=lambda n,s:cv2.resize(cv2.imread(T+n+'_d.jpg'),(s,s),interpolation=cv2.INTER_AREA).astype(np.float32)
N=1024; rng=np.random.default_rng(5)
# --- field stone: irregular cells, each cut from its own piece of real rock photo
cl=rd('cliff',1024); cln=cv2.resize(cv2.imread(T+'cliff_n.jpg'),(1024,1024)).astype(np.float32); sd=rd('sand',1024)
pts=[];rows=8
for j in range(rows):
    n=6+(j%2); o=rng.random()
    for i in range(n): pts.append(((i+o+rng.uniform(-.2,.2))/n%1*N,(j+.5+rng.uniform(-.24,.24))/rows*N))
P=np.array(pts); W=np.concatenate([P+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)]); wid=np.tile(np.arange(len(P)),9)
from scipy.spatial import cKDTree
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); w1=tn(N,[((9,9),1),((22,22),.5)],1)-.5; w2=tn(N,[((9,9),1),((22,22),.5)],2)-.5
q=np.stack([(xx+w1*60)*.74,(yy+w2*60)],-1).reshape(-1,2); dd,ii=cKDTree(W*[.74,1]).query(q,k=2); e=(dd[:,1]-dd[:,0]).reshape(N,N).astype(np.float32); id_=wid[ii[:,0]].reshape(N,N)
m=np.clip((e-9)/9,0,1); m=m*m*(3-2*m); col=np.zeros((N,N,3),np.float32); nd=np.zeros((N,N,3),np.float32)
for k in range(len(P)):
    s=id_==k; ox,oy=rng.integers(0,1024,2); a=np.roll(cl,(ox,oy),(0,1))[s]; g=a.mean(1,keepdims=True); br=rng.uniform(.72,1.18); t=np.array([rng.uniform(.86,1.0),rng.uniform(.95,1.02),rng.uniform(1.0,1.14)]); col[s]=(a*.18+g*np.array([.90,1.0,1.05])*.82)*br*t*1.12; nd[s]=np.roll(cln,(ox,oy),(0,1))[s]-128
mort=sd*np.array([.72,.74,.76]); c=col*m[...,None]+mort*(1-m[...,None]); c*=(.62+.38*np.clip((e+4)/30,0,1))[...,None]
h=np.clip(e/34,0,1)**.5*1.0; nn=nrm(cv2.GaussianBlur(h.astype(np.float32),(0,0),2.2),2.6).astype(np.float32); nn+=nd*.7*m[...,None]; out('stone',c,np.clip(nn,0,255).astype(np.uint8),np.full((N,N),225.)-m*18)
# --- lime plaster and mud daub
b=tn(N,[((5,5),1),((14,14),.7),((40,40),.4)],11); f=tn(N,[((160,160),1),((400,400),.8)],12); st=tn(N,[((60,3),1),((130,6),.6)],13)
cr=np.zeros((N,N),np.uint8)
for k in range(16):
    x,y=rng.uniform(0,N,2); a=rng.uniform(0,6.28)
    for i in range(int(rng.uniform(20,70))):
        a+=rng.uniform(-.5,.5); x2,y2=x+np.cos(a)*9,y+np.sin(a)*9; cv2.line(cr,(int(x)%N,int(y)%N),(int(x2)%N,int(y2)%N),255,1) if abs((x%N)-(x2%N))<20 and abs((y%N)-(y2%N))<20 else None; x,y=x2,y2
cr=cv2.GaussianBlur(cr.astype(np.float32)/255,(0,0),.8); 
pl=np.array([172,194,206],np.float32)*(.80+.26*b+.10*f)[...,None]*(1-.10*np.clip(st-.55,0,1)*4)[...,None]*(1-.45*cr)[...,None]; ph=b*1.6+f*.35-cr*.6; out('plaster',pl,nrm(cv2.GaussianBlur(ph,(0,0),1),3.2),np.full((N,N),235.))
sw=np.zeros((N,N),np.float32)
for k in range(1500): x,y=rng.uniform(0,N,2); a=rng.uniform(0,3.14); L=rng.uniform(10,34); cv2.line(sw,(int(x),int(y)),(int(x+np.cos(a)*L),int(y+np.sin(a)*L)),float(rng.uniform(.4,1)),1,cv2.LINE_AA)
dbt=np.array([92,122,150],np.float32)*(.72+.35*b+.2*f)[...,None]; dbt=dbt*(1-.5*sw[...,None])+np.array([120,170,200])*.5*sw[...,None]; out('daub',dbt,nrm(cv2.GaussianBlur(b*2+f*.8+sw*.25,(0,0),.9),3.),np.full((N,N),238.))
# --- rusty roof sheet (streaks run down the slope = v)
r1=tn(N,[((40,4),1),((110,7),.8),((300,20),.5)],21); r2=tn(N,[((7,7),1),((20,20),.7),((60,60),.4)],22); r3=tn(N,[((300,300),1)],23); k=np.clip((r1*.55+r2*.6-.53)/.16,0,1)[...,None]
zn=np.array([138,140,136],np.float32)*(.78+.34*r3)[...,None]*(.85+.25*r1)[...,None]; ru=(np.array([34,62,112],np.float32)*(1-r2[...,None])+np.array([52,98,160],np.float32)*r2[...,None])*(.65+.6*r3)[...,None]; tin=zn*(1-k)+ru*k; hh=np.zeros((N,N),np.float32); hh[::512]=0; out('tin',tin,nrm(cv2.GaussianBlur(k[...,0]*.6+r3*.6,(0,0),1.1),1.6),(120+k[...,0]*110))
# --- fired clay
t=tn(N,[((8,8),1),((30,30),.8),((120,120),.5)],31); out('tile',np.array([62,92,158],np.float32)*(.62+.62*t+.15*(f-.5))[...,None]+np.array([26,28,24])*np.clip(r2-.5,0,1)[...,None]*2,nrm(cv2.GaussianBlur(t+f*.5,(0,0),1),2.),np.full((N,N),228.))
# --- wall papers
def paper(n,bg,fg,fg2,kind,seed):
    M=512; im=Image.new('RGB',(M*2,M*2),bg); d=ImageDraw.Draw(im); s=M*2//4
    for j in range(-1,5):
        for i in range(-1,5):
            cx,cy=i*s+s/2+(s/2 if j%2 else 0),j*s+s/2
            if kind=='damask':
                for q in range(6): 
                    a=q*np.pi/3; L=[(cx+np.cos(a+u)*r,cy+np.sin(a+u)*r*1.25) for u,r in((0,s*.36),(.35,s*.2),(0,s*.08),(-.35,s*.2))]; d.polygon(L,fill=fg)
                d.ellipse((cx-s*.08,cy-s*.1,cx+s*.08,cy+s*.1),fill=fg2)
                for q in range(6): a=q*np.pi/3+.52; x,y=cx+np.cos(a)*s*.3,cy+np.sin(a)*s*.38; d.ellipse((x-7,y-9,x+7,y+9),fill=fg2)
            if kind=='stripe' and j==0:
                x=i*s; [d.rectangle((x+a*s/2,0,x+a*s/2+s*.22,M*2),fill=fg) for a in(0,1)]; [d.line((x+a*s/2+s*.34,0,x+a*s/2+s*.34,M*2),fill=fg2,width=5) for a in(0,1)]
            if kind=='sprig':
                d.line((cx,cy+s*.24,cx+8,cy-s*.1),fill=fg,width=6)
                for q in(-1,1): d.ellipse((cx+q*s*.13-22,cy+s*.02,cx+q*s*.13+22,cy+s*.02+26),fill=fg)
                for q in range(5): a=q*1.257; x,y=cx+8+np.cos(a)*20,cy-s*.16+np.sin(a)*20; d.ellipse((x-15,y-15,x+15,y+15),fill=fg2)
    a=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),1.1); g=tn(1024,[((4,4),1),((11,11),.7)],seed); s2=tn(1024,[((26,3),1),((70,5),.5)],seed+1); a*=(.72+.36*g)[...,None]; a*=np.array([1-.0,1,1])*(1-.35*np.clip(s2-.6,0,1)*3)[...,None]; out(n,a*(.92+.16*f)[...,None])
paper('wallA',(150,146,120),(126,128,98),(150,92,72),'sprig',41); paper('wallB',(116,58,48),(92,42,36),(150,110,62),'damask',43); paper('wallC',(108,118,104),(88,98,84),(160,130,78),'stripe',45)
# --- cloth: linen, quilt, rug
wv=(np.sin(xx*1.6)*.5+np.sin(yy*1.6)*.5).astype(np.float32); out('linen',np.array([176,192,200],np.float32)*(.82+.2*b+.05*wv)[...,None],nrm(b*1.2+wv*.10,2.5))
qi=np.zeros((N,N,3),np.float32); C=[(150,60,48),(60,84,120),(196,176,136),(92,110,78),(176,128,60),(120,84,100),(206,196,176)]; g=8; s=N//g
for j in range(g):
    for i in range(g):
        a=np.zeros((s,s,3),np.float32); c1,c2=[np.array(C[z][::-1],np.float32) for z in rng.choice(7,2,replace=False)]; u,v=np.meshgrid(np.arange(s)/s,np.arange(s)/s); k=(rng.integers(0,3)); z=(u+v>1) if k==0 else ((np.abs(u-.5)+np.abs(v-.5))<.5) if k==1 else ((u*2).astype(int)+(v*2).astype(int))%2==1; a[:]=c1; a[z]=c2; qi[j*s:(j+1)*s,i*s:(i+1)*s]=a
u=(xx%s)/s; v=(yy%s)/s; edge=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v)); puff=np.sqrt(np.clip(edge*2,0,1)); out('quilt',qi*(.62+.4*puff)[...,None]*(.85+.25*b)[...,None],nrm(puff.astype(np.float32)*9+wv*.1,1.6))
ru=Image.new('RGB',(1024,1024),(110,38,32)); d=ImageDraw.Draw(ru)
for k,(o,c) in enumerate(((0,(44,34,40)),(36,(168,132,82)),(52,(36,50,66)),(130,(168,132,82)),(146,(112,36,30)))): d.rectangle((o,o,1023-o,1023-o),fill=c)
for i in range(12):
    for side in range(4):
        t=80+i*72; x,y=((t+36,91),(t+36,932),(91,t+36),(932,t+36))[side]; d.polygon([(x-22,y),(x,y-22),(x+22,y),(x,y+22)],fill=(176,140,88)); d.polygon([(x-10,y),(x,y-10),(x+10,y),(x,y+10)],fill=(120,40,34))
for r,c in((300,(36,50,66)),(262,(168,132,82)),(240,(120,44,34)),(150,(36,50,66)),(118,(176,140,88)),(80,(110,38,32))): d.polygon([(512-r,512),(512,512-int(r*1.2)),(512+r,512),(512,512+int(r*1.2))],fill=c)
for sx in(-1,1):
    for sy in(-1,1): x,y=512+sx*250,512+sy*270; d.polygon([(x-60,y),(x,y-60),(x+60,y),(x,y+60)],fill=(168,132,82)); d.polygon([(x-36,y),(x,y-36),(x+36,y),(x,y+36)],fill=(36,50,66))
ra=cv2.cvtColor(np.asarray(ru),cv2.COLOR_RGB2BGR).astype(np.float32); ra=cv2.resize(cv2.resize(ra,(256,256),interpolation=cv2.INTER_AREA),(1024,1024),interpolation=cv2.INTER_LINEAR); out('rug',ra*(.66+.42*b+.1*wv)[...,None]*(1-.25*np.clip(r2-.5,0,1)*2)[...,None],nrm(wv*.2+b,2.))
# --- packed goods: 16 labels of our own
names=[('PEACHES','in syrup'),('PINE HILL','coffee'),('BEANS','No. 2'),('GOLDEN','baking powder'),('TOMATOES','whole'),('BLUE MESA','tobacco'),('SALMON','river caught'),('SODA','crackers'),('LARD','pure leaf'),('DR. FENN’S','stomach drops'),('OATS','rolled'),('SOAP','carbolic'),('MATCHES','safety'),('CONDENSED','milk'),('SHELLS','12 gauge'),('.44','cartridges')]
G=Image.new('RGB',(1024,1024)); fo=lambda n,s:ImageFont.truetype(D+n+'.ttf',s); pal=[((150,40,30),(226,206,160)),((40,58,48),(220,186,110)),((190,160,104),(60,34,24)),((38,48,76),(224,206,164)),((206,192,160),(150,40,30)),((60,34,26),(212,160,90)),((92,108,110),(236,224,196)),((176,120,50),(40,26,20))]
for i,(a,b_) in enumerate(names):
    bg,fg=pal[(i*5)%8]; im=Image.new('RGB',(256,256),bg); d=ImageDraw.Draw(im); d.rectangle((8,14,247,241),outline=fg,width=4); d.ellipse((78,128,178,212),outline=fg,width=4); 
    for q in range(12): t=q*np.pi/6; d.line((128+np.cos(t)*20,170+np.sin(t)*16,128+np.cos(t)*42,170+np.sin(t)*34),fill=fg,width=4)
    s=58
    while d.textlength(a,font=fo('rye',s))>214: s-=2
    d.text((128,58),a,font=fo('rye',s),fill=fg,anchor='mm'); s=28; d.text((128,104),b_,font=fo('ultra',20),fill=fg,anchor='mm'); G.paste(im,((i%4)*256,(i//4)*256))
ga=cv2.cvtColor(np.asarray(G),cv2.COLOR_RGB2BGR).astype(np.float32); out('goods',ga*(.72+.3*b+.1*f)[...,None])
# --- small painted landscapes, all generated here
PI=Image.new('RGB',(1024,512)); 
for i in range(8):
    r=np.random.default_rng(100+i); im=np.zeros((256,256,3),np.float32); Y=np.linspace(0,1,256)[:,None]; sky=[((226,196,150),(120,140,160)),((236,170,110),(90,96,130)),((200,206,196),(120,140,150))][i%3]; im[:]=(np.array(sky[1])*(1-Y)+np.array(sky[0])*Y)[:,None,:].reshape(256,1,3)
    for L in range(4):
        y=110+L*34; h=y+sum(np.sin(np.arange(256)*r.uniform(.01,.06)*(q+1)+r.random()*6)*r.uniform(6,20)/(q+1) for q in range(4)); c=np.array([(120,116,120),(96,98,90),(92,86,56),(70,60,38)][L])*r.uniform(.8,1.15)
        for x in range(256): im[int(max(0,h[x])):,x]=c
    if i in(6,7): im[:]=(196,176,132)
    p=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); d=ImageDraw.Draw(p)
    if i in(6,7):
        d.text((128,40),'WANTED',font=fo('rye',50),fill=(50,30,20),anchor='mm'); d.ellipse((84,78,172,176),fill=(120,96,70)); d.rectangle((74,92,182,102),fill=(60,42,30)); d.rectangle((98,70,158,96),fill=(60,42,30)); d.pieslice((66,160,190,260),180,360,fill=(80,60,44)); d.rectangle((0,212,256,256),fill=(196,176,132)); d.text((128,232),['$400','$250'][i-6]+' REWARD',font=fo('ultra',26),fill=(50,30,20),anchor='mm')
    else:
        for q in range(5): x,y=r.uniform(20,236),r.uniform(170,240); hh=r.uniform(16,40); d.polygon([(x-hh*.3,y),(x,y-hh),(x+hh*.3,y)],fill=(44,52,34))
        if i%2: d.polygon([(150,190),(150,170),(166,156),(182,170),(182,190)],fill=(110,70,50))
    PI.paste(p.filter(__import__('PIL.ImageFilter',fromlist=['x']).MedianFilter(5)),((i%4)*256,(i//4)*256))
pa=cv2.cvtColor(np.asarray(PI),cv2.COLOR_RGB2BGR).astype(np.float32)*np.array([.8,.92,1.0]); cv2.imwrite(T+'pics_d.jpg',np.clip(pa*(.7+.3*cv2.resize(b,(1024,512)))[...,None],0,255).astype(np.uint8),[1,90])

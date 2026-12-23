# the whole land on one 1024 grid: heights plus greenery, pines, shade, sun, road and river maps
import numpy as np,math,json,gzip,layout as L,ground as G
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,gaussian_filter1d,uniform_filter
N=1024; SP=3400.; ss=G.ss; vn=G.vn; fbm=G.fbm; sn=G.sn
def samples(P,step=4.):
    o=[]
    for (a,b),(c,d) in zip(P,P[1:]):
        n=max(1,int(math.hypot(c-a,d-b)/step)); o+=[(a+(c-a)*i/n,b+(d-b)*i/n) for i in range(n)]
    return np.array(o+[P[-1]])
def smooth(P,it=2): # round the corners the same way the game does
    for _ in range(it):
        Q=[P[0]]
        for a,b in zip(P,P[1:]): Q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        P=Q[:1]+Q[1:]+[P[-1]] if Q[-1]!=P[-1] else Q
    return P
RDS={k:smooth(v) for k,v in L.RD.items()}
RANGES=[[(400,430),(640,700),(960,1060),(1250,1300)],[(430,-420),(700,-700),(860,-900),(1200,-1240)],[(-430,-400),(-640,-420),(-860,-620),(-1250,-900)],[(-430,430),(-660,520),(-860,820),(-1150,1150)],[(560,440),(830,430),(1060,610)],[(-560,120),(-700,150),(-820,320)],[(150,-560),(330,-700)],[(-200,560),(-300,640),(-240,900)],[(1080,-560),(1300,-300)]]
def rough(x,y):
    r=np.hypot(x,y-30); dR=G.pd(x,y,L.RIVER)
    d=np.maximum(np.abs(x)-122,0)+np.maximum(np.abs(y-32)-78,0); s=np.clip(d/60,0,1); s2=ss(20,170,d)
    el=(24*ss(560,840,y+.12*np.abs(x))+30*ss(600,850,-x)*ss(900,500,np.abs(y))+8*ss(900,1200,np.hypot(x-200,y)))*ss(40,260,dR)
    green=np.clip(ss(520,760,r)*(1-.9*ss(-450,-700,y)),0,1)
    rl=(vn(x/95+4,y/95+9,81)-.42)*17+(vn(x/41,y/41,82)-.5)*5; rl2=(vn(x/150+7,y/150+2,83)-.42)*46+(vn(x/64,y/64,84)-.5)*11
    b=s*(1.6*sn(x/18,y/18,1)*.6+.8*sn(x/9,y/9,2)*.6)+rl*s2*(1-green)+rl2*green*s2+el
    rg=fbm(x/210,y/210,40,6,True); det=fbm(x/45,y/45,60,5,True); m=fbm(x/260+3,y/260+9,50,4)+.10*fbm(x/38,y/38,55,4)
    band=ss(440,575,r)*(1-ss(600,760,r)); e=np.clip((m-.50)/.055,0,1); e=e*e*(3-2*e); mt=band*(rg**1.5*98+det*20)*(1-.55*e)+band*e*(78+26*vn(x/300,y/300,70))
    for k,P in enumerate(RANGES): q=G.pd(x,y,P)+40*(vn(x/120,y/120,90+k)-.5); w=np.exp(-(q/108)**2); mt=np.maximum(mt,w*(38+92*rg**1.2+24*det))
    r2g=fbm(x/430,y/430,43,6,True); out=ss(1300,1640,r); mt=mt*(1-.7*out)+out*(60+250*r2g**1.5)
    return b,mt
def full(x,y,withroads=True):
    b,mt=rough(x,y); K=[]; allr=np.concatenate([samples(P) for P in RDS.values()]+[samples(L.RAIL+L.RAIL[:1])]); q=cKDTree(allr).query(np.stack([x.ravel(),y.ravel()],1))[0].reshape(x.shape)
    q2=q+26*(vn(x/38,y/38,95)-.5); pf=.13+.87*ss(8,120,q2); fl=1.; 
    for a,c,r0,r1,h in L.FLAT: fl=fl*ss(r0,r1*1.25,np.hypot(x-a,y-c))
    h=b+mt*pf*(.05+.95*fl); top=np.zeros_like(h); nz=fbm(x/46,y/46,55,5)-.5; f2=fbm(x/13,y/13,75,4,True)
    for k,(bx,by,R,H) in enumerate(L.BUTTES):
        d=np.hypot(x-bx,(y-by)*(1.12 if k%2 else .9))+nz*R*.75+f2*R*.10; wl=ss(R+R*.10+4,R-1,d); lo=ss(R*.72,R*.62,d+nz*8); tal=np.clip((R*1.85-d)/(R*.85),0,1)**2.0*H*.34
        top=np.maximum(top,np.maximum(tal,tal*.4+wl*H*(.70+.05*vn(x/20,y/20,71+k))+lo*H*.24)*ss(5,22,q))
    h=h+top
    dR=G.pd(x,y,L.RIVER)+2.2*sn(x/23,y/23,31)
    def places(h):
        for a,c,r0,r1,hh in L.FLAT: k=1-ss(r0,r1,np.hypot(x-a,y-c)); h=h*(1-k)+k*(hh+.05*sn(x*1.3,y*1.3,21))
        k=1-ss(0,26,np.maximum(np.maximum(np.abs(x)-118,np.abs(y-32)-76),0)); return h*(1-k)
    h=places(h)
    def riv(h): k=ss(60,15,dR); h=h*(1-k)+k*(.25+.10*sn(x*.6,y*.6,33)); dl=np.hypot(x-L.LAKE[0],y-L.LAKE[1])+14*sn(x/31,y/31,35); k=ss(L.LAKE[3]+30,L.LAKE[2]+6,dl); h=h*(1-k)+.2*k; return h
    a0=.35+.25*sn(x/31,y/31,37); h=a0+.5*((h-a0)+np.sqrt((h-a0)**2+.8)) ; h=places(h); h=riv(h); xs=(np.arange(N)+.5)/N*SP-SP/2
    # grade the roads: follow a smoothed line along each one
    from scipy.ndimage import map_coordinates
    at=lambda P,h: map_coordinates(h,[(P[:,1]-xs[0])/(xs[1]-xs[0]),(P[:,0]-xs[0])/(xs[1]-xs[0])],order=1)
    if withroads:
        for it in range(2):
            A=[];V=[];W=[]
            for k,P in [*RDS.items(),('rail',L.RAIL+L.RAIL[:1])]:
                p=samples(P,3.); v=at(p,h); sg=26 if k=='rail' else 24 if k in('southwest','northwest','ridge') else 13; v=gaussian_filter1d(np.r_[v[-60:],v,v[:60]] if k=='rail' else v,sg,mode='nearest'); v=v[60:-60] if k=='rail' else v; A.append(p);V.append(v)
            A=np.concatenate(A);V=np.concatenate(V); dd,ii=cKDTree(A).query(np.stack([x.ravel(),y.ravel()],1),k=4); w=1/(dd+.5)**2; hv=((V[ii]*w).sum(1)/w.sum(1)).reshape(x.shape); q=dd[:,0].reshape(x.shape); k=(1-ss(4.5,24,q))*ss(4,14,dR); h=h*(1-k)+hv*k
        h=places(h); h=riv(h)
    h=h-2.0*ss(12.5,4.5,dR); dl=np.hypot(x-L.LAKE[0],y-L.LAKE[1])+14*sn(x/31,y/31,35); h=h-3.2*ss(L.LAKE[2]+2,L.LAKE[2]-24,dl); return h,q,dR
if __name__=='__main__':
    import cv2
    c=(np.arange(N)+.5)/N*SP-SP/2; X,Y=np.meshgrid(c,c); h,q,dR=full(X,Y); d=c[1]-c[0]; gy,gx=np.gradient(h,d); sl=np.hypot(gx,gy); print(h.min(),h.max())
    # slope along roads
    from scipy.ndimage import map_coordinates
    for k,P in RDS.items():
        p=samples(P,6.); v=map_coordinates(h,[(p[:,1]-c[0])/d,(p[:,0]-c[0])/d],order=1); g=np.abs(np.diff(v))/6; 
        if g.max()>.3: print('steep',k,round(g.max(),2),p[g.argmax()].round())
    AZ,EL=math.radians(232),math.radians(27); sx,sy,tz=math.sin(AZ),math.cos(AZ),math.tan(EL); vis=np.ones_like(h); j,i=np.meshgrid(np.arange(N),np.arange(N),indexing='ij')
    for t in np.concatenate([np.arange(1,30,1),np.arange(30,160,3)]):
        a=np.clip(i+sx*t,0,N-1); b=np.clip(j+sy*t,0,N-1); a0=a.astype(int); b0=b.astype(int); vis=np.minimum(vis,np.clip(1-(h[b0,a0]-(h+.6+t*d*tz))/(1.2+t*d*.02),0,1))
    ao=np.ones_like(h)
    for s,w in((3,.05),(9,.018),(26,.007)): ao=np.minimum(ao,1-np.clip((gaussian_filter(h,s)-h)*w,0,.65))
    ao=gaussian_filter(ao,.7); r=np.hypot(X,Y-30); nz=fbm(X/70,Y/70,120,5); 
    south=ss(-430,-700,Y+.15*np.abs(X)); west=ss(-560,-760,X)
    g=np.clip(.42+1.0*(nz-.46)*2.6,0,1)*.80; g=np.maximum(g,ss(470,760,r)*(.80+.9*(nz-.5))); g=g*(1-.86*south)*(1-.35*west); g=np.maximum(g,(1-ss(16,95,dR+60*(nz-.5)))*.95); g=np.maximum(g,(1-ss(150,280,np.hypot(X-L.LAKE[0],Y-L.LAKE[1])))*.95)
    g=g*ss(1.35,.75,sl)*ss(2.5,8,q); 
    for a,b_,r0,r1,_ in L.FLAT[9:14]: g=g*(.25+.75*ss(r0*.55,r0*1.05,np.hypot(X-a,Y-b_)))
    g=g*(.12+.88*ss(-2,30,np.maximum(np.abs(X)-118,np.abs(Y-32)-76)+0)); g=np.clip(g,0,1)
    pn=np.clip(np.maximum(ss(500,700,Y+.1*np.abs(X))*(.9),np.maximum(ss(650,900,-X)*ss(-300,50,Y)*.55,ss(300,480,r)*.85*(1-south)))*np.clip((fbm(X/110,Y/110,140,4)-.36)*4.8,0,1),0,1)*ss(1.45,.95,sl)*ss(9,20,q)*(1-south)*ss(12,26,dR)
    for a,b_,r0,r1,_ in L.FLAT: pn=pn*ss(r0+4,r0+22,np.hypot(X-a,Y-b_))
    road=1-ss(2.2,5.2,q); wet=(ss(24,14,dR)+ss(180,150,np.hypot(X-L.LAKE[0],Y-L.LAKE[1]))).clip(0,1)
    lo,hi=float(h.min()),float(h.max()); H=np.round((h-lo)/(hi-lo)*65535).astype(np.uint16); u=lambda a:np.round(np.clip(a,0,1)*255).astype(np.uint8)
    M=2048; cc=(np.arange(M)+.5)/M*SP-SP/2; XX,YY=np.meshgrid(cc,cc); segs=[]
    for k,P in RDS.items():
        for a,b_ in zip(P,P[1:]): segs.append((*a,*b_))
    D2=np.full((M,M),9.,np.float32); SG=np.zeros((M,M),np.float32); f=M/SP
    for ax,ay,bx,by in segs:
        i0,i1=[int(np.clip((v+SP/2)*f,0,M)) for v in(min(ax,bx)-9,max(ax,bx)+10)]; j0,j1=[int(np.clip((v+SP/2)*f,0,M)) for v in(min(ay,by)-9,max(ay,by)+10)]
        x_,y_=XX[j0:j1,i0:i1],YY[j0:j1,i0:i1]; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
        if L2<1e-6: continue
        t=np.clip(((x_-ax)*dx+(y_-ay)*dy)/L2,0,1); q_=np.hypot(x_-ax-dx*t,y_-ay-dy*t); sd=((x_-ax)*dy-(y_-ay)*dx)/L2**.5; w=q_<D2[j0:j1,i0:i1]-1e-4; D2[j0:j1,i0:i1][w]=q_[w]; SG[j0:j1,i0:i1][w]=np.clip(sd[w],-8,8)
    inb=(np.abs(XX)<7.5)&(YY>-14)&(YY<58); D2[inb]=9
    rb=np.round(np.clip(D2/8,0,1)*255).astype(np.uint8).tobytes()+np.round((SG/8*.5+.5)*255).astype(np.uint8).tobytes()
    # split the height bytes so it packs well
    hb=np.stack([(H>>8).astype(np.uint8),(H&255).astype(np.uint8)]); dh=np.diff(H.astype(np.int32),axis=1,prepend=0).astype(np.int16).view(np.uint16); raw=(dh>>8).astype(np.uint8).tobytes()+(dh&255).astype(np.uint8).tobytes()+b''.join(u(a).tobytes() for a in(g,pn,ao,vis,road,wet))+rb
    b=gzip.compress(raw,9); open('gl/terr.bin','wb').write(b); np.save('gl/terr.npy',h); json.dump({'n':N,'sp':SP,'lo':lo,'hi':hi},open('gl/terr.json','w')); print('MB',len(b)/1e6)
    sh=np.clip(.62+(-gx*.8*sx*-1-gy*.8*sy*-1)*.0+(gx*sx+gy*sy)*-.9,0,1.3)*(.45+.55*vis)*ao; base=np.dstack([95+0*g,150-10*g,190-70*g])*(1-g[...,None]*.45)
    im=base*sh[...,None]; im[pn>.35]=im[pn>.35]*.45+np.array((20,50,25))*.4; im[h<-.78]=(150,100,60); im[road>.5]=(90,170,235); im=np.clip(im,0,255).astype(np.uint8)[::-1].copy()
    for p,a,b_,_ in L.B:
        if p not in('fence',): cv2.circle(im,(int((a/SP+.5)*N),int((.5-b_/SP)*N)),1,(60,60,220),-1)
    cv2.imwrite('/tmp/map.jpg',im)

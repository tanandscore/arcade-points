# The Kilns: a rail yard, a hall of furnaces with a river of molten glass, a cooling court and the round floor where the Mother burns
import re; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
for n in('ground','crate','barrel','hallwall'): exec(grab(n).replace('for z in np.arange(.4,13,.5):','for z in ():') if n=='hallwall' else grab(n),globals())
from math import sin,cos,pi
IT=(.17,.24,.24); FIRE=(1,.42,.12); BRK=(.62,.50,.44); PALE=(.72,.70,.66)
PROBE=(-6,-6,68,58,2.0); SKY=(.24,.40,.52,1); SKYS=.24
def inside(x,y): return (0<x<60 and 0<y<44) or (64<x<124 and 0<y<56) or (64<x<124 and 60<y<104) or (0<x<60 and 60<y<104) or (24<x<36 and 40<y<64) or (58<x<66 and 16<y<28) or (58<x<66 and 76<y<88) or (80<x<88 and 54<y<62) or (104<x<112 and 54<y<62)
def area(c,n,w,h,col,e): AREA.append((np.array(c,float),np.array(n,float),w,h,col,e))
# ---- the parts a glassworks is made of
def melt(x0,y0,x1,y1,z=.13):
    nx,ny=max(1,round((x1-x0)/2)),max(1,round((y1-y0)/2))
    for i in range(nx):
        for j in range(ny): a,b,c,d=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*j/ny,y0+(y1-y0)*(j+1)/ny; quad('melt',(a,c,z),(b,c,z),(b,d,z),(a,d,z))
    for k in range(max(1,int((x1-x0)/6))): area([x0+(k+.5)*(x1-x0)/max(1,int((x1-x0)/6)),(y0+y1)/2,z+.05],[0,0,1],5.,y1-y0,FIRE,150)
def channel(x0,x1,y,w=1.5):
    melt(x0,y-w,x1,y+w)
    f=F(x0,y-w,0); f.box('stone',0,x1-x0,-.5,.34,0,.5,'',PALE,bev=.05,st=2); f=F(x1,y+w,180); f.box('stone',0,x1-x0,-.5,.34,0,.5,'',PALE,bev=.05,st=2)
    for x,a in((x0,-90),(x1,90)): g=F(x,y+(w+.5 if a<0 else -w-.5),a); g.box('stone',0,2*w+1,-.5,.34,0,.5,'',PALE,bev=.05,st=2)
    for s in(-1,1):
        for u in np.arange(x0+.6,x1,2.4): lathe('iron',(u,y+s*(w+.28),.34),[(.05,0),(.05,.55),(.07,.58),(0,.62)],8,IT)
        tube('iron',[(x0+.4,y+s*(w+.28),.86),(x1-.4,y+s*(w+.28),.86)],.022,6,IT)
    col_box(x0-.5,y-w-.5,x1+.5,y+w+.5)
def slab(x0,x1,y,w=2.): f=F(x0,y-w,0); f.box('grate',0,x1-x0,-.02,.03,-2*w,0,'d',(.5,.46,.42),st=1.2); [f.box('iron',u,u+.12,-.02,.05,-2*w,0,'d',IT) for u in(0,x1-x0-.12)]
def kiln(x,y,face,r=3.1,h=5.2,lit=1.):
    pr=[(r+.22,0),(r+.22,.45),(r,.55),(r,2.2)]+[(r*cos(a)**.8,2.2+(h-2.2)*sin(a)) for a in np.linspace(.15,1.30,8)]+[(.85,h),(.85,h+4.6),(1.02,h+4.7),(1.02,h+5.1),(.7,h+5.1)]
    lathe('fbrick',(x,y,0),pr,28,BRK)
    for z,q in((.62,r+.05),(1.5,r+.05),(2.35,r+.03),(3.4,r*.86),(4.3,r*.62)): lathe('iron',(x,y,z),[(q-.05,-.07),(q+.05,-.06),(q+.05,.06),(q-.05,.07)],28,IT)
    f=F(x,y,face); g=f.sub(0,0,r-.35)
    g.box('conc',-1.25,-.85,0,1.7,0,.75,'b',PALE,bev=.04); g.box('conc',.85,1.25,0,1.7,0,.75,'b',PALE,bev=.04)
    for k in range(8):
        a,b=pi*k/8,pi*(k+1)/8; p=lambda t,q,w:g.p(-q*cos(t),1.7+q*sin(t),w)
        quad('conc',p(a,.85,.75),p(b,.85,.75),p(b,1.25,.75),p(a,1.25,.75),PALE); quad('conc',p(b,.85,.75),p(a,.85,.75),p(a,.85,0),p(b,.85,0),PALE); quad('conc',p(a,1.25,.75),p(b,1.25,.75),p(b,1.25,0),p(a,1.25,0),PALE)
        quad('melt',g.p(-.85*cos(a),1.7+.85*sin(a),.12),g.p(-.85*cos(b),1.7+.85*sin(b),.12),g.p(0,1.7,.12),g.p(0,1.7,.12))
    g.q('melt',-.85,.35,.85,1.7,.12,(1,1,1),1.); g.box('iron',-.95,.95,.25,.38,.1,.8,'b',IT,bev=.02)
    c=g.p(0,1.3,.9); area(c,list(f.w),1.7,1.9,FIRE,190*lit); LAMP.append((np.array(g.p(0,1.5,1.4)),FIRE,46*lit,.4))
    for s in(-1,1): tube('rust',bend([g.p(s*2.1,0,-.9),g.p(s*2.1,3.4,-.9),g.p(s*1.2,4.2,-1.6)],.4),.14,10,(.5,.42,.36))
    SMOKE.append([x,y,h+5.3]); col_c(x,y,r+.25); q=g.p(0,0,.35); col_box(q[0]-1.2,q[1]-.55,q[0]+1.2,q[1]+.55) if face%180==0 else col_box(q[0]-.55,q[1]-1.2,q[0]+.55,q[1]+1.2)
def rack(x,y,a,n=5,L=4.6): # cooling racks full of new lamps
    f=F(x,y,a); W=.9
    for u in(0,L/2,L): 
        for w in(0,-W): f.box('iron',u-.04,u+.04,0,2.3,w-.04,w+.04,'d',IT)
    for v in(.35,1.0,1.65,2.25): f.box('gwood',-.06,L+.06,v,v+.05,-W-.04,.04,'',(.6,.5,.42),st=1.2)
    cs=[(1,.62,.28),(.40,.85,1.1),(1,.45,.20),(.55,1.05,.75)]
    for v in(.40,1.05,1.70):
        for i in range(int(L/.42)):
            if R.random()<.3: continue
            q=f.p(.22+i*.42,v,-W*.5+R.uniform(-.2,.2)); k=R.uniform(.8,1.25); c=R.choice(cs); lit=R.random()<.45
            lathe('glow' if lit else 'glassy' if 0 else 'conc',q,[(.09*k,0),(.115*k,.14*k),(.045*k,.29*k),(.045*k,.36*k)],7,tuple(z*(.9 if lit else .55) for z in c))
    LAMP.append((np.array(f.p(L/2,1.4,.5)),(1,.70,.42),20,.3)); p0,p1=f.p(-.1,0,.1),f.p(L+.1,0,-W-.1); col_box(min(p0[0],p1[0]),min(p0[1],p1[1]),max(p0[0],p1[0]),max(p0[1],p1[1]))
def wagon(x,y,L=7.4,m='green',t=(.6,.7,.62),op=0): # goods wagon lying along x
    f=F(x-L/2,y-1.25,0); f.box('iron',0,L,.75,.98,-2.5,0,'',IT,bev=.03)
    for u in(1.3,L-1.3):
        for w in(-.35,-2.15): lathe('iron',f.p(u-.42,.42,w),[(0,0),(.40,0),(.42,.04),(.42,.12),(.10,.14),(0,.16)],20,(.3,.32,.33),ax=np.stack([f.w,np.array([0,0,1.]),f.u],1) if 0 else np.stack([f.u,np.array([0,0,1.]),f.w],1))
    if op: f.box('gwood',0,L,.98,1.75,-2.5,0,'d',(.7,.58,.48),bev=.02); [lathe('conc',f.p(.8+i*1.15,1.55,-1.25+R.uniform(-.4,.4)),[(0,0),(.62,.0),(.5,.4),(.2,.62),(0,.66)],12,(.16,.15,.15)) for i in range(int(L/1.15))]
    else:
        f.box(m,0,L,.98,3.1,-2.5,0,'d',t,st=1.8,bev=.03)
        for u in np.arange(0,L+.01,L/6): f.box('trim',u-.05,u+.05,.98,3.12,0,.06,'b',(.2,.24,.24)); F(x+L/2,y+1.25,180).box('trim',u-.05,u+.05,.98,3.12,0,.06,'b',(.2,.24,.24))
        for i in range(8): a,b=pi*i/8,pi*(i+1)/8; quad('corr',f.p(-.12,3.1+.42*sin(a),-1.25+1.35*cos(a)),f.p(L+.12,3.1+.42*sin(a),-1.25+1.35*cos(a)),f.p(L+.12,3.1+.42*sin(b),-1.25+1.35*cos(b)),f.p(-.12,3.1+.42*sin(b),-1.25+1.35*cos(b)),(.42,.44,.44))
        for g in(f,F(x+L/2,y+1.25,180)): g.box('gwood',L/2-1.1,L/2+1.1,1.05,2.95,.02,.10,'b',(.62,.46,.38),bev=.02,st=1.2); g.box('iron',L/2-1.5,L/2+1.5,2.98,3.06,0,.14,'b',IT)
    for u,s in((0,-1),(L,1)): lathe('iron',f.p(u,.86,-.6),[(.1,0),(.1,.28),(.2,.30),(.2,.36),(0,.37)],10,IT,ax=np.stack([f.w,np.array([0,0,1.]),f.u*s],1)); lathe('iron',f.p(u,.86,-1.9),[(.1,0),(.1,.28),(.2,.30),(.2,.36),(0,.37)],10,IT,ax=np.stack([f.w,np.array([0,0,1.]),f.u*s],1))
    col_box(x-L/2-.3,y-1.3,x+L/2+.3,y+1.3)
def track(y,x0,x1):
    for s in(-.72,.72): F(x0,y+s-.04,0).box('iron',0,x1-x0,-.02,.035,-.08,0,'db',(.42,.44,.46),st=3)
    for u in np.arange(x0+.4,x1,.9): F(u,y-1.15,0).box('gwood',0,.24,-.05,.012,-2.3,0,'d',(.34,.29,.26))
def stack(x,y,r=2.0,h=26): # a works chimney
    lathe('red',(x,y,0),[(r*1.35,0),(r*1.35,1.6),(r*1.2,1.8),(r*1.2,2.2),(r,2.5),(r*.72,h),(r*.92,h+.3),(r*.92,h+1.0),(r*.6,h+1.0)],24,(.46,.40,.36))
    for z in np.arange(4,h,4.2): q=r-(r*.28)*(z-2.5)/(h-2.5); lathe('iron',(x,y,z),[(q-.03,-.09),(q+.05,-.08),(q+.05,.08),(q-.03,.09)],24,IT)
    lathe('glow',(x,y,h+.55),[(r*.93,0),(r*.95,.12),(r*.93,.24)],24,(1.1,.22,.10)); SMOKE.append([x,y,h+1.2]); col_c(x,y,r*1.38)
# ------------------------------------------------------------------ A: the yard, x 0..60, y 0..44
ground(0,60,0,44,.8); ground(24,36,44,60,.8); ground(56,64,16,28,.8)
for y in(8,16,28,36): track(y,0,60)
wagon(12,8); wagon(20.6,8,7.4,'rust',(.7,.6,.55)); wagon(44,8,7.4,'blue',(.8,.9,1.0)); wagon(9,16,7.4,op=1); wagon(35,16,7.4,'green'); wagon(50,28,7.4,'rust',(.75,.62,.55)); wagon(16,28,7.4,'blue',(.7,.8,.9)); wagon(24.4,28,7.0,op=1); wagon(41,36,7.4,op=1); wagon(12,36,7.4,'green',(.55,.6,.52))
for x,y in((3,22),(28,22),(52,22),(30,3.2),(56,36),(4,41),(38,31.8),(14,12.2),(42,12.2),(14,32),(26,40.5),(54,3.2),(4,3.2),(40,22)): post(x,y,4.6,e=150,arms=2 if x in(28,52) else 0)
for x,y in((26,12),(27,12.5),(33,24),(56,12),(6,12),(46,40.6),(20,40.8)): crate(x,y,.95,R.uniform(-20,20)); crate(x+.1,y+.1,.7,R.uniform(0,40),.77)
for x,y in((25.4,11.2),(34.2,24.6),(57,13),(47.2,40.4),(5,12.8)): barrel(x,y)
x=0
for W,fl,mi,st in((16,1,1,2),(14,2,6,2),(15,1,0,2),(15,2,1,2)): block(F(x,44.6,0) if not(20<x+W/2<40) else F(x,44.6,0),W,8,fl,st,mi,2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0) if x+W<=24 or x>=36 else None; x+=W
for x,W in((0,12),(12,12),(36,12),(48,12)): block(F(x,44.6,0),W,9,1+(x//12)%2,2,[1,6,1,0][(x//12)%4],2,[dict(kind=1)],roof='tank' if x==12 else 'flat',H0=5.2,sides=True,bal=0)
for x,W in((60,15),(45,15),(30,15),(15,15)): block(F(x,-.6,180),W,8,1,2,[6,1,1,3][(x//15)%4],2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0)
for y,W in((44,15),(29,15),(14,14)): block(F(-.6,y,90) if 0 else F(-.6,y-W,90),W,8,2,2,1,2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0)
for y0,y1 in((0,16),(28,44)): f=F(60.6,y1,-90); f.q('fbrick',0,0,y1-y0,12.5,0,BRK,2.4); [f.box('fbrick',u,u+.9,0,12.6,0,.35,'b',BRK,st=2) for u in np.arange(.4,y1-y0-.6,4.6)]; cornice(f,0,y1-y0,12.6,1.4)
col_box(-9,44,24,60.4); col_box(36,44,64,60.4); col_box(-9,-9,69,-.1); col_box(-9,-9,-.1,60); col_box(60.2,-9,64,16); col_box(60.2,28,64,60.4)
# the great door between the yard and the hall
f=F(60.6,28,-90)
for u in(0,11.2): f.box('conc',u,u+.8,0,8,-3.4,.6,'d',PALE,bev=.05,st=2)
f.box('conc',0,12,8,9.3,-3.4,.6,'',PALE,bev=.05,st=2); f.q('fbrick',0,9.3,12,12.5,0,BRK,2.4)
for u in(1.6,10.4): lantern(f.p(u,5.2,1.0),1.7,(1,.56,.24),110)
f.box('iron',-2.8,0.0,0,7.6,.4,.62,'b',(.30,.36,.36),st=1.8); f.box('iron',12.,14.8,0,7.6,.4,.62,'b',(.30,.36,.36),st=1.8)
# street between A and E
for x,a in((23.6,90),(36.4,-90)):
    f=F(x,44 if a>0 else 60,a); m=1.2
for y in(48,56): lantern((25.0,y,3.6),1.4,(1,.6,.28),80); lantern((35.,y,3.6),1.4,(1,.6,.28),80); tube('iron',[(24,y,4.6),(25,y,4.5)],.03,6,IT); tube('iron',[(36,y,4.6),(35,y,4.5)],.03,6,IT)
block(F(24,60,90) if 0 else F(24,44.6,90),15.4,3,1,2,1,2,[dict(kind=0,lit=True)],roof='flat',H0=5.2,sides=False,bal=0); block(F(36,60,-90),15.4,3,1,2,6,2,[dict(kind=0,lit=True)],roof='flat',H0=5.2,sides=False,bal=0)
# ------------------------------------------------------------------ B: the furnace hall, x 64..124, y 0..56
ground(63.5,124.5,-.5,56.5,1.2,'gfloor')
X0,X1,Y0,Y1=64,124,0,56
hallwall(F(X1,Y1,180) if 0 else F(X0,Y1,0),16); hallwall(F(88,Y1,0),16); hallwall(F(112,Y1,0),12); hallwall(F(X1,Y0,180),60); hallwall(F(X1,Y1,-90),56); 
for y0,y1 in((0,16),(28,56)): hallwall(F(X0,y0,90),y1-y0)
for x in(80,104):
    f=F(x,Y1,0); f.q('fbrick',0,7.4,8,13,0,(.62,.58,.55),1.8); f.box('conc',0,8,6.8,7.4,-3.6,.3,'',PALE,st=2)
    for u in(0,7.5): f.box('conc',u,u+.5,0,6.8,-3.6,.3,'d',PALE,st=2)
    g=F(x+8,60,180); g.q('fbrick',0,7.4,8,12,0,BRK,2); g.box('conc',0,8,6.8,7.4,0,.3,'b',PALE,st=2)
    for u in(1.2,6.8): lantern(f.p(u,4.6,.9),1.4,(1,.56,.24),70); lantern(g.p(u,4.6,.9),1.4,(1,.56,.24),70)
    for s,xx in((-1,x),(1,x+8)): h=F(xx,56,90) if s<0 else F(xx,60,-90); h.q('fbrick',0,0,4,7,0,BRK,2)
for x in np.arange(X0+3,X1,6.):
    for s in(-1,1):
        yc=28; a=np.array([x,yc+s*28,13.]); b=np.array([x,yc,20.]); tube('iron',[a,b],.15,6,IT); tube('iron',[a,np.array([x,yc,14.6])],.09,6,IT)
        for k in range(1,6): t=k/6; p=a+(b-a)*t; q=np.array([x,yc+s*28*(1-t),13+1.6*t]); tube('iron',[p,q],.05,6,IT,cap=False)
for s in(-1,1):
    for i in range(20):
        for j in range(8):
            a,b=j/8,(j+1)/8; x0,x1=X0+3*i,X0+3*(i+1); q=[(x0,28+s*28*(1-a),13.1+7*a),(x1,28+s*28*(1-a),13.1+7*a),(x1,28+s*28*(1-b),13.1+7*b),(x0,28+s*28*(1-b),13.1+7*b)]; gl=j in(4,5); quad('skylight' if gl else 'corr',*(q[::-1] if s<0 else q),(.3,.42,.46) if gl else (.32,.34,.34)); q2=[(a_,b_,c_+.1) for a_,b_,c_ in q]; quad('corr',*(q2 if s<0 else q2[::-1]),(.4,.42,.42))
for a,b in((68,76),(80,94),(98,112),(116,121)): channel(a,b,28)
slab(76,80,28); slab(94,98,28); slab(112,116,28)
for i,x in enumerate((71,82,93,104,116)): kiln(x,5.0,180); kiln(x,50.2,0) if x not in(82,104) and i not in(1,3) else None
kiln(76.5,50.2,0,2.4,4.6); kiln(99.5,50.2,0,2.6,4.8)
for x in(74,86,98,110):
    for y in(16,40): lathe('iron',(x,y,0),[(.45,0),(.45,.3),(.28,.4),(.22,1.),(.2,9),(.3,9.3),(.5,9.7),(.2,13)],16,IT); col_c(x,y,.45); lantern((x,y+(.75 if y<28 else -.75),4.4),1.3,(1,.62,.30),60); tube('iron',[(x,y,5.4),(x,y+(.75 if y<28 else -.75),5.3)],.03,6,IT)
for x,y,a in((78,12,0),(88.5,12,0),(100,12,0),(67,35,0),(88.4,43,0),(108,36,0)): rack(x,y,a)
for y in(20.5,35.5): f=F(64,y,0); f.box('iron',0,60,9.6,10.1,-.15,.15,'',IT,st=3)
f=F(86,20.2,0,0) # travelling ladle on the crane rail, full
lathe('iron',(90,28,5.6),[(0,0),(1.1,0),(1.35,.3),(1.45,1.9),(1.58,2.),(1.58,2.15),(1.3,2.15),(1.25,1.8)],24,(.3,.32,.32)); lathe('melt',(90,28,7.35),[(1.27,0),(0,.02)],24); LAMP.append((np.array([90,28,8.4]),FIRE,130,.8)); [cable((90+sx*1.3,28,7.6),(90+sx*.6,28,13.6),0,.035,2) for sx in(-1,1)]; F(82,28.4,0).box('iron',0,16,13.4,14.,-.8,0,'',(.42,.34,.16),st=2.5)
for a in((62,55.8,80,60.2),(88,55.8,104,60.2),(112,55.8,128,60.2),(62,-6,128,.4),(123.6,-6,130,60),(60.2,-4,64.4,16),(60.2,28,64.4,60)): col_box(*a)
for x,s in((X0,1),(X1,-1)): # the gable ends
    q=[(x,0,13),(x,56,13),(x,28,20.1),(x,28,20.1)]; quad('fbrick',*(q if s<0 else [q[1],q[0],q[2],q[3]]),(.55,.50,.46)); quad('fbrick',*([q[1],q[0],q[2],q[3]] if s<0 else q),(.55,.50,.46))
# ------------------------------------------------------------------ D: the cooling court, x 64..124, y 60..104
ground(64,124,60,104,.8); ground(56,64,76,88,.8)
stack(72,96); stack(94,97,2.4,32); stack(116,96)
for x,y,a in((70,66,0),(77,66,0),(92,66,0),(98,66,0),(115,66,0),(68,74,90),(68,82,90),(84,76,0),(84,82,0),(102,76,0),(102,82,0),(118,74,90),(118,84,90)): rack(x,y,a,L=4.6)
channel(80,110,90,1.2) if 0 else None
for x,y in((66,70),(90,72),(98.5,88),(112,72),(80,88),(108,90),(122,92),(66,100)): post(x,y,4.6,e=100)
for x,y in((88,88),(89,88.6),(110,80),(76,90),(121,66)): crate(x,y,.95,R.uniform(-30,30)); barrel(x+1.2,y+.3)
for x,W,fl in((64,15,2),(79,15,1),(94,15,2),(109,15,1)): block(F(x,104.6,0),W,9,fl,2,[1,6,0,1][(x//15)%4],2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0)
for y in(60,75,90): block(F(124.6,y+15,-90),15,9,2,2,[1,6,3][y//15%3],2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0)
for x0,x1 in((64,80),(88,104),(112,124)): f=F(x1,60,180); f.q('fbrick',0,0,x1-x0,12,0,BRK,2.4); cornice(f,0,x1-x0,12,1.4); [f.box('fbrick',u,u+.9,0,12.1,0,.35,'b',BRK,st=2) for u in np.arange(.3,x1-x0-.8,4.9)]
for a in((60,104,130,112),(124,60,132,110),(60.2,60,64.2,76),(60.2,88,64.2,110)): col_box(*a)
for y0,y1 in((60,76),(88,104)):
    f=F(64,y0,90); f.q('fbrick',0,0,y1-y0,11,0,BRK,2.4); cornice(f,0,y1-y0,11,1.3); f=F(60,y1,-90); f.q('fbrick',0,0,y1-y0,11,0,BRK,2.4); cornice(f,0,y1-y0,11,1.3)
for x,a in((60,-90),(64,90)): 
    f=F(x,88 if a<0 else 76,a); f.box('conc',0,12,6.6,7.6,-4.,.4,'',PALE,st=2) if a<0 else f.box('conc',0,12,6.6,7.6,0,.4,'b',PALE,st=2); f.q('fbrick',0,7.6,12,11,0,BRK,2.4); [lantern(f.p(u,4.8,.9),1.5,(1,.56,.24),90) for u in(.8,11.2)]
# ------------------------------------------------------------------ E: the round floor, x 0..60, y 60..104, and the Mother
ground(0,60,60,104,.8)
c=np.array([30.,83.,0]); lathe('stone',c,[(6.2,0),(6.2,.5),(5.6,.6),(5.4,1.2)],40,PALE); lathe('fbrick',c,[(5.4,1.2),(5.2,4.6),(4.7,7.),(3.6,9.2),(2.2,10.8),(2.0,16),(2.4,16.3),(2.4,17.2),(1.6,17.2)],40,BRK)
for z,q in((1.6,5.42),(3.0,5.34),(4.5,5.24),(6.4,4.9),(8.2,4.2),(12.5,2.16)): lathe('iron',c+[0,0,z],[(q-.05,-.1),(q+.08,-.09),(q+.08,.09),(q-.05,.1)],40,IT)
for k in range(8):
    a=k*pi/4+pi/8; d=np.array([cos(a),sin(a),0]); f=F(*(c+d*5.2)[:2],math.degrees(a)+90); f.box('conc',-1.0,-.7,.6,2.6,-.4,.5,'b',PALE,bev=.03); f.box('conc',.7,1.0,.6,2.6,-.4,.5,'b',PALE,bev=.03); f.box('conc',-1.05,1.05,2.6,2.95,-.4,.55,'b',PALE,bev=.03); f.q('melt',-.7,.75,.7,2.6,.12,(1,1,1),1.); area(c+d*5.7+[0,0,1.7],list(d),1.4,1.8,FIRE,170); LAMP.append((c+d*6.8+[0,0,1.6],FIRE,40,.4)); tube('rust',bend([c+d*5.2+[0,0,5.2],c+d*8+[0,0,6.4],c+d*11+[0,0,9.4],c+d*18+[0,0,9.8]],.9),.22,10,(.5,.42,.36))
SMOKE.append([30,83,17.6]); LAMP.append((c+[0,0,18.4],FIRE,160,.8)); col_c(30,83,6.3)
for k in range(4): # four short channels run out of her
    a=k*pi/2+pi/4; d=np.array([cos(a),sin(a)]); 
for x0,x1,y in((8,20,70),(40,52,70),(8,20,96),(40,52,96)): channel(x0,x1,y,1.1)
for x,y in((6,64),(54,64),(6,83),(54,79),(6,100),(54,100),(30,101),(24,66),(36,66)): post(x,y,4.6,e=100)
for x,y in((3,72),(3,73),(57,70),(57,96),(16,101.5),(44,101.6)): crate(x,y,.95,R.uniform(-30,30)); barrel(x+(1.1 if x<30 else -1.1),y)
for x,W,fl in((0,15,2),(15,15,1),(30,15,1),(45,15,2)): block(F(x,104.6,0),W,9,fl,2,[1,0,6,1][x//15],2,[dict(kind=1)],roof='tank' if x==15 else 'flat',H0=5.2,sides=False,bal=0)
for y in(60,75,90): block(F(-.6,y,90),15,9,2,2,[6,1,3][y//15%3],2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0)
for x,W in((24,12),(12,12),(60,12),(48,12)): block(F(x,59.4,180),W,5,1,2,[1,6][x//12%2],2,[dict(kind=1)],roof='flat',H0=5.2,sides=False,bal=0)
for a in((-9,60,-.1,112),(-9,104,64,112)): col_box(*a)
# strings of lamps and cables over everything
for a,b in(((2,22,7.5),(58,22,7.5)),((2,2,8),(58,42,8)),((2,64,8),(28,83,12)),((58,64,8),(32,83,12)),((2,102,8),(28,84,12)),((58,102,8),(32,84,12)),((72,96,12),(94,97,14)),((94,97,14),(116,96,12))): cable(a,b,1.6,.02,16)
for k in range(7): x=6+k*8; lantern((x,22,6.6-.9*sin(pi*(x-2)/56)),.75,(1,.62,.28),26,1)
# far away: the city, and the spire
rr=random.Random(5)
for i in range(110):
    a=rr.uniform(0,2*pi); d=rr.uniform(105,330); x,y=62+d*1.1*cos(a),52+d*sin(a); w=rr.uniform(9,24); h=rr.uniform(20,58)+d*.12
    if -25<x<148 and -25<y<128: continue
    for g in(F(x-w/2,y-w/2,0),F(x+w/2,y-w/2,90),F(x+w/2,y+w/2,180),F(x-w/2,y+w/2,-90)): raw('far',np.array([g.p(0,-3),g.p(w,-3),g.p(w,h),g.p(0,h)]),np.array([[0,0],[w,0],[w,h+3],[0,h+3]]),np.tile(g.w,(4,1)),(rr.random(),rr.random(),1),0)
    if rr.random()<.45: lathe('far2',(x,y,h),[(w*.12,0),(w*.09,rr.uniform(8,26)),(w*.12,rr.uniform(26,28))],8)
X=(-150,190); lathe('far2',(*X,0),[(26,0),(24,18),(17,22),(16,60),(12.5,64),(11.5,112),(14,116),(14,120),(9,124),(7.5,168),(10,171),(10,174),(5,178),(3.4,214),(.6,250)],24)
for z,r in((40,16.6),(88,12.6),(118,14.5),(146,8.7),(172.5,10.6),(196,4.7)): tube('glow',[np.array([X[0]+r*cos(a),X[1]+r*sin(a),z]) for a in np.linspace(0,2*pi,33)[:-1]],.42,6,(.45,.95,1.25),True)
print('verts',sum(len(l) for l in kitr.P.values())*4,{k:len(v) for k,v in kitr.P.items()},'lamps',len(LAMP),'areas',len(AREA))

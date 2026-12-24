# Under the Row: the drowned street, Marta's ballroom kitchen, the pump gallery, the cart tunnel, the great cistern
import re,json,random; src=open('/home/claude/rain/city.py').read(); s3=open('/home/claude/rain/city3.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
A1=((.62,.15,.11),(.86,.80,.68)); A2=((.10,.34,.34),(.86,.80,.68)); A3=((.68,.42,.12),(.30,.18,.10))
for n in('pal','crate','barrel','ground','turbine','bench'): exec(grab(n),globals())
IT=(.17,.24,.24); GOLD=(.95,.70,.34); DW=(.62,.50,.44); MAR=(.80,.74,.66); HH=11.
FLO=[]; WET=(.55,.60,.52)
PROBE=(-10,-4,140,60,2.0); SKY=(.10,.20,.24,1); SKYS=.02
def inside(x,y): return (abs(x)<7 and 0<y<100) or(29<x<64 and 39<y<73) or(79<x<113 and -1<y<61) or(137<x<151 and 0<y<114) or(199<x<255 and 0<y<56)
def water(x0,x1,y0,y1): 
    n=max(1,int((x1-x0)//12)); m=max(1,int((y1-y0)//12))
    for i in range(n):
        for j in range(m): a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; c,d=y0+(y1-y0)*j/m,y0+(y1-y0)*(j+1)/m; quad('water',(a,c,0),(b,c,0),(b,d,0),(a,d,0))
def vault(x0,x1,y0,y1,z,h,mt='fbrick',col=(.62,.56,.50),n=18,ribs=6.):
    cx,w=(x0+x1)/2,(x1-x0)/2; pt=lambda a,y:np.array([cx-w*math.cos(a),y,z+h*math.sin(a)]); L=int((y1-y0)//3); 
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n; g=w*1.4/n
        for j in range(L): ya,yb=y0+j*(y1-y0)/L,y0+(j+1)*(y1-y0)/L; quad(mt,pt(a,yb),pt(a,ya),pt(b,ya),pt(b,yb),col,n=np.array([math.cos((a+b)/2),0,-math.sin((a+b)/2)]),uv=np.array([[i*g/2.,yb/2.],[i*g/2.,ya/2.],[(i+1)*g/2.,ya/2.],[(i+1)*g/2.,yb/2.]]))
    for y in np.arange(y0+ribs/2,y1,ribs):
        for i in range(n):
            a,b=math.pi*i/n,math.pi*(i+1)/n; k=lambda a,r,dy:np.array([cx-(w-r)*math.cos(a),y+dy,z+(h-r)*math.sin(a)]); nn=np.array([math.cos((a+b)/2),0,-math.sin((a+b)/2)])
            quad('stone',k(a,.38,.45),k(a,.38,-.45),k(b,.38,-.45),k(b,.38,.45),(.62,.58,.52),n=nn)
            for sd in(-1,1): quad('stone',k(a,0,sd*.45),k(a,.38,sd*.45),k(b,.38,sd*.45),k(b,0,sd*.45),(.5,.47,.43),n=np.array([0,sd,0.]))
def weed(f,W,h=1.2): f.box('stone2',0,W,-.6,.18,-.3,.10,'',(.30,.38,.26),bev=.05,st=1.4)
# ------------------------------------------------------------------ A: the drowned street x -8..8, y 0..98
R.seed(41); y=0.; mats=[('fbrick',(.70,.62,.55),0),('plas2',(.58,.52,.44),1),('red',(.80,.74,.70),3),('plas',(.50,.54,.50),2)]
for sd in(-1,1):
    y=0.; i=0 if sd<0 else 2
    while y<97:
        W=[14.4,10.8,18.,14.4][i%4]; W=min(W,98-y); m,t,ti=mats[i%4]; f=F(-8,y,90) if sd<0 else F(8,y+W,-90); pal(f,W,2,m,t,TR[ti],4.6,3.5); weed(f,W); y+=W; i+=1
for k in range(17): # walkways of planks and pallets, a step above the water, broken in places
    yy=2+k*5.7; sd=-1 if (k//4)%2 else 1
    f=F(sd*5.4-1.1,yy,0); 
    for j in range(11): f.box('gwood',j*.2,j*.2+.185,.10,.16,-4.6,0,'',(.85,.76,.62),st=2)
    for j in(0,2.1): 
        for q in(-.3,-4.3): lathe('gwood',f.p(j,-.8,q),[(.07,0),(.07,1.55),(0,1.57)],8,(.6,.52,.42))
    FLO.append([round(sd*5.4-1.15,2),round(yy,2),round(sd*5.4+1.15,2),round(yy+4.6,2),.16])
for k in range(11): # lantern strings from side to side
    yy=5+k*8.6; cable((-7.8,yy,6.2),(7.8,yy+1.2,6.6),1.0,.012,14)
    for j in range(5): u=(j+.7)/5.4; z=6.2+.4*u-4*1.0*u*(1-u); lantern((-7.8+15.6*u,yy+1.2*u,z-.62),.72,(1,.62,.28) if (j+k)%3 else (.35,.95,.80),20,1 if (j+k)%2 else 0)
for x,yy,a in((-2.6,14,.3),(2.2,31,-.4),(-1.8,52,.2),(2.7,71,.5)): # little candle rafts
    f=F(x,yy,math.degrees(a)); 
    for j in range(4): f.box('gwood',j*.22,j*.22+.2,-.05,.05,-.9,0,'',(.8,.7,.56)); 
    for q in range(6): c=f.p(.1+R.random()*.7,.05,-.1-R.random()*.7); h=.06+R.random()*.16; lathe('plas2',c,[(.035,0),(.035,h),(0,h)],10,(1.5,1.4,1.2)); lathe('glow',c+[0,0,h],[(0,0),(.012,.02),(.006,.05),(0,.065)],8,(1,.68,.3))
    LAMP.append((f.p(.45,.45,-.45),(1,.58,.26),26,.2)); col_c(*f.p(.45,0,-.45)[:2],.62)
vault(-8.6,8.6,-3,101,10.6,5.2); water(-8.4,8.4,-3,101)
# a drowned tram, nose down
exec(grab('tram'),globals()); 
for x0,x1 in((-12,-7.75),(7.75,12)): col_box(x0,-6,x1,104)
col_box(-9,-6,9,.4); 
f=F(8.6,0,180); f.q('fbrick',0,-1,17.2,16,0,(.5,.45,.4),2); 
f=F(-8.6,98.6,0); f.q('fbrick',0,-1,5.6,16,0,(.5,.45,.4),2); f.q('fbrick',11.6,-1,17.2,16,0,(.5,.45,.4),2); f.q('fbrick',5.6,5.4,11.6,16,0,(.5,.45,.4),2); f.box('stone',5.0,5.6,-1,5.6,-.4,.5,'',(.7,.66,.6),bev=.06); f.box('stone',11.6,12.2,-1,5.6,-.4,.5,'',(.7,.66,.6),bev=.06); f.box('stone',5.0,12.2,5.4,6.1,-.4,.6,'',(.7,.66,.6),bev=.06); sign(f,'lamp',7.2,6.4,.1,1.1,e=26) if 1 else 0
col_box(-9,98.3,9,102); quad('plas2',(-3,99.3,-1),(3,99.3,-1),(3,99.3,5.5),(-3,99.3,5.5),(.05,.05,.05),n=np.array([0,-1,0.]))
for yy in(26,60,88):
    for sd in(-1,1): post(sd*3.3,yy,3.9,arms=2,ang=0,e=70,col=(1,.58,.26))
for x,yy in((-5.6,9.4),(5.2,22.),(-5.0,38.),(5.5,47),(-5.3,63.),(5.0,79),(-5.4,90)): crate(x,yy,.8,R.random()*40,.0); barrel(x+.9*(1 if x<0 else -1),yy+.7,1.)
# ------------------------------------------------------------------ B: the ballroom kitchen x 30..62, y 40..72
exec(grab('marble',s3),globals()); exec(grab('column',s3),globals()); X0,X1,Y0,Y1=30,62,40,72
marble(F(X0,Y1,0),32); marble(F(X1,Y0,180),32); marble(F(X1,Y1,-90),32); marble(F(X0,Y0,90),32)
ground(X0-1,X1+1,Y0-1,Y1+1,1.4,'gfloor')
for i in range(8):
    for j in range(8): x,y=X0+2+i*4,Y0+2+j*4; quad('plas2',(x-2,y+2,HH),(x+2,y+2,HH),(x+2,y-2,HH),(x-2,y-2,HH),(.50,.46,.40)); [quad('dwood',(x+a,y+d,HH-.3),(x+b,y+d,HH-.3),(x+b,y+c,HH-.3),(x+a,y+c,HH-.3),(.6,.48,.4)) for a,b,c,d in((-2,2,-2,-1.75),(-2,-1.75,-1.75,2))]
for x in(35.5,56.5):
    for yy in(46,56,66): column(x,yy,HH-1.2,.5); lantern((x+(.8 if x<46 else -.8),yy,3.0),1.1,(1,.70,.40),40)
for r,z,n in((2.0,6.6,14),(1.2,7.4,9)): # the chandelier, candles in it now
    c0=np.array([46,56,0.]); tube('brass',[(46+r*math.cos(a),56+r*math.sin(a),z) for a in np.linspace(0,2*math.pi,33)[:-1]],.045,8,GOLD,True)
    for k in range(n): a=2*math.pi*k/n; c=(46+r*math.cos(a),56+r*math.sin(a),z+.02); lathe('plas2',c,[(.03,0),(.03,.2),(0,.2)],8,(1.5,1.4,1.2)); lathe('glow',np.array(c)+[0,0,.2],[(0,0),(.018,.03),(.008,.08),(0,.1)],8,(1,.72,.36))
    for k in range(4): a=k*math.pi/2; tube('brass',[(46+r*math.cos(a),56+r*math.sin(a),z),(46,56,z+1.9)],.016,6,GOLD)
tube('brass',[(46,56,8.8),(46,56,HH)],.03,6,GOLD); LAMP.append((np.array([46,56,6.2]),(1,.70,.40),520,1.0))
for k in range(2): # long tables, soup pots, bowls
    f=F(37.5,68.6-k*25.2,0); f.box('dwood',0,17,.78,.86,-1.,0,'',DW,bev=.02,st=2)
    for u in(.6,5.8,11.2,16.4): f.box('dwood',u-.06,u+.06,0,.78,-.95,-.05,'td',DW)
    for q in range(16): c=f.p(.8+q*1.0,.86,-.25-.5*(q%2)); lathe('plas2',c,[(.05,0),(.11,.05),(.125,.09),(.11,.085),(.04,.03),(0,.03)],14,(1.2,1.1,.95))
    for u in(3.2,9.,14.6): c=f.p(u,.86,-.5); lathe('iron',c,[(.22,0),(.26,.05),(.26,.34),(.28,.36),(.24,.36),(.22,.1),(0,.1)],18,(.3,.3,.32)); 
    c=f.p(8.5,0,-.5); col_box(c[0]-8.6,c[1]-.6,c[0]+8.6,c[1]+.6)
    for q in range(5): c=f.p(1.6+q*3.4,.86,-.5); lathe('plas2',c,[(.04,0),(.04,.16),(0,.16)],10,(1.5,1.4,1.2)); lathe('glow',c+[0,0,.16],[(0,0),(.014,.02),(.007,.06),(0,.08)],8,(1,.68,.32)); LAMP.append((c+[0,0,.5],(1,.62,.30),14,.1))
for x,yy,a in((33.2,50,90),(33.2,54,90),(33.2,60,90),(58.8,50,-90),(58.8,61,-90)): bench(x,yy,a)
for a in((X0-3,Y0-3,X1+3,Y0+.3),(X0-3,Y1-.3,X1+3,Y1+3),(X0-3,Y0-3,X0+.3,Y1+3),(X1-.3,Y0-3,X1+3,Y1+3)): col_box(*a)
# ------------------------------------------------------------------ C: the pump gallery x 80..112, y 0..60, flooded floor, dry walk round the wheels
X0,X1,Y0,Y1=80,112,0,60; vault(X0-.5,X1+.5,-1,61,6.2,7.2,'fbrick',(.58,.52,.47),22,7.5); water(X0-1,X1+1,-1,61)
for f,W in((F(X0,Y1,0),32),(F(X1,Y0,180),32),(F(X1,Y1,-90),60),(F(X0,Y0,90),60)):
    f.q('fbrick',0,-1,W,14 if W<40 else 6.4,0,(.60,.54,.48),2); weed(f,W); n=int(W//6)
    for i in range(n+1): u=min(max(i*W/n,.6),W-.6); f.box('stone',u-.5,u+.5,-1,6.2,0,.5,'b',(.62,.58,.52),bev=.05,st=2); f.box('stone',u-.7,u+.7,5.8,6.4,0,.7,'',(.7,.66,.6),bev=.05)
    for i in range(n): lantern(f.p((i+.5)*W/n,3.4,.4),1.2,(1,.66,.36),44)
for x,yy in((88,15),(104,15),(88,45),(104,45)): turbine(x,yy,0 if yy<30 else 0,1.); LAMP.append((np.array([x,yy,5.4]),(.5,.85,1),90,.5))
for k in range(6): pipe(F(X0,6+k*9.6,90),[(0,4.4+.4*(k%2),.7),(6,4.4,.7),(6,4.4,3.)],.22,'rust',(.60,.48,.40))
for x0,y0,x1,y1 in((93,2,99,58),(81.5,27,110.5,33)): # iron walks
    f=F(x0,y0,0); f.box('grate',0,x1-x0,.10,.16,-(y1-y0),0,'',(.6,.62,.62),st=1.2); FLO.append([x0,y0,x1,y1,.16])
for a in((X0-3,-3,X1+3,.3),(X0-3,Y1-.3,X1+3,Y1+3),(X0-3,-3,X0+.4,Y1+3),(X1-.4,-3,X1+3,Y1+3)): col_box(*a)
# ------------------------------------------------------------------ D: the cart tunnel, four equal lengths of 24 m, x 138..150
def tun(y0):
    R.seed(9); cx=144.; n=22; r=4.6; pt=lambda a:np.array([cx-r*math.cos(a),0,.4+r*math.sin(a)])
    for i in range(n):
        a,b=-.35+(math.pi+.7)*i/n,-.35+(math.pi+.7)*(i+1)/n; g=r*(math.pi+.7)/n
        for j in range(8): ya,yb=y0+j*3,y0+j*3+3; q=[pt(a)+[0,yb,0],pt(a)+[0,ya,0],pt(b)+[0,ya,0],pt(b)+[0,yb,0]]; quad('fbrick',*q,(.60,.53,.47),n=np.array([math.cos((a+b)/2),0,-math.sin((a+b)/2)]),uv=np.array([[i*g/2,yb/2],[i*g/2,ya/2],[(i+1)*g/2,ya/2],[(i+1)*g/2,yb/2]]))
        for ry in(2,8,14,20):
            k=lambda a,d,dy:np.array([cx-(r-d)*math.cos(a),y0+ry+dy,.4+(r-d)*math.sin(a)]); nn=np.array([math.cos((a+b)/2),0,-math.sin((a+b)/2)]); quad('iron',k(a,.16,.16),k(a,.16,-.16),k(b,.16,-.16),k(b,.16,.16),(.4,.34,.30),n=nn)
            for sd in(-1,1): quad('iron',k(a,0,sd*.16),k(a,.16,sd*.16),k(b,.16,sd*.16),k(b,0,sd*.16),(.34,.3,.27),n=np.array([0,sd,0.]))
    for k in range(20): F(cx-4.2,y0+k*1.2+.2,0).box('gwood',0,8.4,-.14,-.02,-.34,0,'',(.55,.48,.40),st=2)
    for x in(-3.2,-1.8,-.7,.7,1.8,3.2): f=F(cx+x,y0,90); f.box('iron',0,24,-.02,.12,-.04,.04,'',(1.1,1.1,1.1),st=3)
    for x in(-3.9,3.9):
        lantern((cx+x,y0+6,2.7),1.1,(1,.62,.30),130); lantern((cx+x,y0+18,2.7),1.1,(.4,.95,.85) if x>0 else (1,.62,.30),120)
    pipe(F(cx-4.3,y0,90),[(0,3.6,0.),(24,3.6,0.)],.14,'rust',(.6,.48,.4),False); pipe(F(cx-4.2,y0,90),[(0,3.2,0.),(24,3.2,0.)],.08,'brass',BR,False)
for p in range(5): tun(p*24)
ground(139,149,0,120,1.4,'groof')
# ------------------------------------------------------------------ E: the great cistern x 200..254, y 0..54: a forest of columns standing in black water
X0,X1,Y0,Y1=200,254,0,54; water(X0-1,X1+1,Y0-1,Y1+1)
for f in(F(X0,Y1,0),F(X1,Y0,180),F(X1,Y1,-90),F(X0,Y0,90)): f.q('stone2',0,-1,54,13,0,(.55,.54,.50),2.4); weed(f,54); [f.box('stone',u-.5,u+.5,-1,9.2,0,.5,'b',(.62,.60,.55),bev=.06,st=2) for u in range(3,54,6)]
CP=[(206+i*6,6+j*6) for i in range(8) for j in range(8)]
for x,yy in CP:
    ring=2<=round((x-206)/6)<=5 and 2<=round((yy-6)/6)<=5
    for sx,sy in((1,0),(0,1)):
        nx,ny=x+6*sx,yy+6*sy
        if nx>250 or ny>50: continue
        for i in range(8): # arches carry the roof
            a,b=math.pi*i/8,math.pi*(i+1)/8; P_=lambda a,o,z=0:np.array([x+sx*(3-2.55*math.cos(a))+sy*o,yy+sy*(3-2.55*math.cos(a))+sx*o,8.6+2.3*math.sin(a)+z]); nn=np.array([sx*math.cos((a+b)/2),sy*math.cos((a+b)/2),-math.sin((a+b)/2)]); quad('stone',P_(a,-.4),P_(a,.4),P_(b,.4),P_(b,-.4),(.62,.60,.55),n=nn)
            for o in(-.4,.4): q=[P_(a,o),P_(b,o),np.r_[P_(b,o)[:2],11.2],np.r_[P_(a,o)[:2],11.2]]; quad('stone',*q,(.58,.56,.52),n=np.array([sy*np.sign(o),sx*np.sign(o),0.]))
    if ring: # the middle has fallen in long ago: stumps only
        lathe('stone',(x,yy,-1),[(.75,0),(.75,.9),(.55,1.0),(.52,1.0+.4+.5*((x*7+yy*3)%5)/5),(0,1.9)],18,(.7,.68,.62)); col_c(x,yy,.72); continue
    lathe('stone',(x,yy,-1),[(.95,0),(.95,.8),(.80,1.0),(.62,1.2)],24,(.66,.64,.58)); lathe('stone',(x,yy,0),[(.56,.2),(.54,4),(.50,7.6)],24,(.74,.71,.65)); lathe('stone',(x,yy,7.6),[(.50,0),(.60,.1),(.55,.25),(.85,.7),(.95,.8),(.95,1.0)],24,(.78,.75,.68)); col_c(x,yy,.8)
    if (x*5+yy)%4<1.5: lantern((x,yy-.95 if yy>27 else yy+.95,2.7),1.15,(1,.60,.28) if (x+yy)%5<3 else (.35,.95,.85),52)
for i in range(9):
    for j in range(9):
        x,yy=203+i*6,3+j*6
        if 218<x<242 and 18<yy<36: continue
        quad('stone2',(x-3,yy+3,11.2),(x+3,yy+3,11.2),(x+3,yy-3,11.2),(x-3,yy-3,11.2),(.42,.40,.37))
# the hole to the sky, and what comes down it
SK=[]; 
for i in range(4):
    a=[(218,18),(242,18),(242,36),(218,36)]; p,q=a[i],a[(i+1)%4]; f=F(q[0],q[1],math.degrees(math.atan2(p[1]-q[1],p[0]-q[0]))); f.q('stone2',0,10.8,24 if i%2==0 else 18,24,0,(.5,.48,.44),2.4)
AREA.append((np.array([230,27,22.]),np.array([0,0,-1.]),20,15,(.42,.72,.95),2600)); 
for a in((X0-3,-3,X1+3,.4),(X0-3,Y1-.4,X1+3,Y1+3),(X0-3,-3,X0+.4,Y1+3),(X1-.4,-3,X1+3,Y1+3)): col_box(*a)
for m,l in kitr.P.items():
    for i,a in enumerate(l):
        if np.shape(a[2])!=(3,): continue
        q=np.array(a[0],float); n=np.array(a[2],float); fn=np.cross(q[2]-q[0],q[3]-q[1]); a=list(a)
        if fn@n<0: a[0]=q[::-1]; a[1]=np.array(a[1])[::-1]
        a[2]=np.tile(n,(4,1)); l[i]=tuple(a)
json.dump(FLO,open('/home/claude/rain/w/flo4.json','w'))
print('verts',sum(len(l) for l in kitr.P.values())*4,{k:len(v) for k,v in kitr.P.items()},'lamps',len(LAMP),'areas',len(AREA))

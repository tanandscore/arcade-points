# Halcyon Heights: the avenue the tram runs through, the head office, the archive, and the roof
import re,json,random; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n):
    i=src.index('def '+n+'('); j=i
    for l in src[i:].split('\n')[1:]:
        if l and not l[0].isspace(): break
        j+=0
    m=re.match(r'def [^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src[i:]); return m.group(0)
A1=((.62,.15,.11),(.86,.80,.68)); A2=((.10,.34,.34),(.86,.80,.68)); A3=((.68,.42,.12),(.30,.18,.10))
for n in('pal','crate','barrel','ground'): exec(grab(n),globals())
IT=(.17,.24,.24); MAR=(.86,.84,.80); GOLD=(.95,.70,.34); DW=(.62,.50,.44)
PROBE=(-14,-4,226,82,2.0); SKY=(.17,.36,.50,1); SKYS=.075
def inside(x,y): return (abs(x)<9 and 0<y<192) if 0 else ((abs(x)<9 and 0<y<158) or(30<x<84 and -1<y<41) or(98<x<112 and -1<y<152) or(136<x<176 and 0<y<42) or(384<x<436 and 20<y<72))
# ------------------------------------------------------------------ the avenue: four equal lengths of 48 m, so the tram can run for ever
AV=48; NP=4; PALS=[]
def avenue(y0):
    R.seed(77)
    for sd in(-1,1):
        fr=(lambda y,W:F(-12.5,y0+y,90)) if sd<0 else (lambda y,W:F(12.5,y0+y+W,-90))
        if sd<0: B=[(25.2,4,'plas2',(.66,.62,.56),0),(21.6,5,'stone',(.62,.60,.58),1)]
        else: B=[(21.6,5,'plas',(.60,.62,.60),3),(25.2,4,'stone',(.70,.66,.58),4)]
        y=.6
        for W,fl,m,t,ti in B: H=pal(fr(y,W),W,fl,m,t,TR[ti],5.6,3.9); y+=W
        # awnings of glass and brass over the doors
        for u in(8,31):
            f=fr(u,6); f.box('trim',0,6,3.9,4.05,0,2.2,'b',(.10,.12,.12),bev=.02); quad('glass',f.p(.1,4.4,.05),f.p(5.9,4.4,.05),f.p(5.9,4.06,2.15),f.p(.1,4.06,2.15),(1,.72,.40),uv=np.array([[0,0],[6,0],[6,2.2],[0,2.2]])) if 0 else None
            for k in range(7): lathe('glow',f.p(.5+k*.83,3.86,2.0),[(0,-.07),(.05,-.05),(.055,0)],8,(1,.74,.42)); 
            LAMP.append((f.p(3,3.5,1.6),(1,.68,.36),70,.4)); 
            for x in(.1,5.9): tube('brass',[f.p(x,4.0,2.1),f.p(x,6.0,.05)],.025,6,BR)
        for k in range(3):
            yy=y0+8+k*16; post(sd*7.6,yy,5.2,arms=2,ang=math.pi/2,e=95,col=(1,.66,.34))
        for k in range(6): # clipped planters and bollards along the kerb
            yy=y0+4+k*8; lathe('stone',(sd*8.6,yy,0),[(.42,0),(.46,.05),(.40,.12),(.55,.62),(.60,.66),(.60,.72),(.5,.72),(.5,.62),(0,.62)],18,(.7,.68,.64)); lathe('cloth',(sd*8.6,yy,.62),[(.44,0),(.60,.22),(.66,.5),(.52,.86),(.28,1.12),(0,1.2)],14,(.10,.20,.10))
        for k in range(16): # pavement
            f=F(-12.5 if sd<0 else 8.0,y0+k*3,0,0); f.box('stone2',0,4.5,-.05,.13,-3.,0,'fb',(.74,.74,.74),st=1.5)
    # gantries that carry the wire, low enough to take a head off
    for yy,z in((y0+14,6.55),(y0+38,6.55)):
        for s in(-1,1): lathe('iron',(s*6.4,yy,0),[(.34,0),(.34,.5),(.2,.6),(.16,3),(.16,z+1.0),(.24,z+1.1),(0,z+1.4)],14,IT); 
        g=F(-6.4,yy,0); 
        for v in(z,z+.7): g.box('iron',0,12.8,v,v+.11,-.09,.09,'',IT,st=2)
        for k in range(12): a,b=12.8*k/12,12.8*(k+1)/12; tube('iron',[g.p(a,z+.05),g.p(b,z+.75)] if k%2 else [g.p(a,z+.75),g.p(b,z+.05)],.028,6,IT,cap=False)
        for u in(5.0,7.8): lathe('glow',g.p(u,z-.14),[(0,-.12),(.09,-.08),(.1,0)],10,(1,.30,.16)); 
        LAMP.append((np.array([0,yy,z-.4]),(1,.34,.18),26,.2)); sign(g,'hal2',4.2,z+1.0,.05,.9,e=10)
    for x in(-.72,.72): cable((x*2,y0,8.2),(x*2,y0+AV,8.2),.0,.018,2)
    for k in range(4): yy=y0+6+k*12; cable((-12.4,yy,11+k%2),(12.4,yy+1,11.4+k%2),1.1,.014,14)
for p in range(NP): avenue(p*AV)
ground(-13,13,0,NP*AV,1.3)
for x0,x1 in((-20,-9.6),(9.6,20)): col_box(x0,-4,x1,196)
# ------------------------------------------------------------------ the hall of accounts  x 32..82, y 0..40
X0,X1,Y0,Y1=32,82,0,40; HH=15.
def marble(f,W,doors=()):
    n=round(W/5.); bw=W/n
    for i in range(n):
        a,b=i*bw,(i+1)*bw; bay(f,'plas2',MAR,a,b,0,HH,2.6,7.2,4.6,(.30,.22,.12),'brass',True,False,.45,1,(.92,.90,.86)); f.box('dwood',a,b,0,1.3,0,.06,'b',DW); f.box('brass',a,b,1.3,1.36,0,.09,'b',GOLD); 
        for k in range(3): f.box('dwood',a+.25+k*(bw-.4)/3,a+(k+1)*(bw-.4)/3,.2,1.12,.06,.085,'b',(.75,.6,.52),bev=.02)
        f.prof('conc',a,b,[(3.9,0),(3.95,.1),(4.1,.14),(4.2,.3),(4.3,.32),(4.32,0)],(.9,.88,.84))
    for i in range(n+1):
        u=min(max(i*bw,.5),W-.5); f.box('stone',u-.42,u+.42,0,HH-1.6,0,.22,'b',(.86,.83,.78),bev=.04,st=2); f.box('brass',u-.36,u+.36,HH-2.1,HH-1.6,.22,.34,'b',GOLD,bev=.05); f.box('brass',u-.5,u+.5,0,.5,0,.32,'b',(.6,.45,.25),bev=.04)
    cornice(f,0,W,HH-.9,2.,(.92,.90,.86)); dent(f,0,W,HH-1.2,1.6,(.92,.90,.86))
nw=F(X0,Y1,0); sw=F(X1,Y0,180); ew=F(X1,Y1,-90); ww=F(X0,Y0,90)
marble(nw,50); marble(sw,50); marble(ew,40); marble(ww,40)
for i in range(10): # coffered ceiling with lit panels
    for j in range(8):
        x,y=X0+2.5+i*5,Y0+2.5+j*5; q=lambda a,b,z:(x+a,y+b,z)
        quad('plas2',q(-2.5,2.5,HH),q(2.5,2.5,HH),q(2.5,-2.5,HH),q(-2.5,-2.5,HH),(.62,.60,.57)); 
        for (a,b,c,d) in((-2.5,2.5,-2.5,-2.1),(-2.5,2.5,2.1,2.5),(-2.5,-2.1,-2.1,2.1),(2.1,2.5,-2.1,2.1)): quad('dwood',q(a,d,HH-.55),q(b,d,HH-.55),q(b,c,HH-.55),q(a,c,HH-.55),(.7,.55,.46))
        for s in(-1,1): quad('dwood',q(s*2.1,-2.1*s,HH-.55),q(s*2.1,2.1*s,HH-.55),q(s*2.1,2.1*s,HH),q(s*2.1,-2.1*s,HH),(.6,.48,.4)); quad('dwood',q(2.1*s,s*2.1,HH-.55),q(-2.1*s,s*2.1,HH-.55),q(-2.1*s,s*2.1,HH),q(2.1*s,s*2.1,HH),(.6,.48,.4))
def column(x,y,h=HH-1.4,r=.62):
    F(x,y-.95,0).box('conc',-.95,.95,0,.35,-1.9,0,'d',(.92,.88,.80),bev=.04)
    n=20; pr=[(r*1.32,.35),(r*1.36,.47),(r*1.18,.6),(r*1.26,.72),(r*1.05,.82)]; lathe('conc',(x,y,0),pr,36,(.95,.90,.82)); lathe('conc',(x,y,0),[(r,.82),(r*1.01,h*.3),(r*.98,h*.55),(r*.88,h-1.2)],40,(.78,.80,.76)); lathe('brass',(x,y,0),[(r*.88,h-1.2),(r*.98,h-1.1),(r*.92,h-1.0),(r*1.0,h-.8),(r*1.35,h-.35),(r*1.5,h-.2),(r*1.5,h)],28,GOLD); col_c(x,y,.95)
for x in(40,48.5,57,65.5,74):
    for y in(9.5,30.5): column(x,y); lantern((x+(0),y+(1.0 if y<20 else -1.0),3.3),1.2,(1,.72,.42),46); tube('brass',[(x,y+(.55 if y<20 else -.55),3.6),(x,y+(1.0 if y<20 else -1.0),3.95)],.03,6,BR)
for x in(44,57,70): # chandeliers: rings of lamps
    for r,z,n in((2.3,8.6,16),(1.45,9.5,10)):
        tube('brass',[(x+r*math.cos(a),20+r*math.sin(a),z) for a in np.linspace(0,2*math.pi,33)[:-1]],.05,8,GOLD,True)
        for k in range(n): a=2*math.pi*k/n; c=(x+r*math.cos(a),20+r*math.sin(a),z+.02); lathe('brass',c,[(.03,0),(.09,.05),(.05,.1)],10,GOLD); lathe('glow',c,[(.045,.1),(.085,.2),(.06,.32),(0,.38)],10,(1,.80,.52))
        for k in range(4): a=k*math.pi/2; tube('brass',[(x+r*math.cos(a),20+r*math.sin(a),z),(x,20,z+2.2)],.018,6,GOLD)
    tube('brass',[(x,20,10.5),(x,20,HH)],.03,6,GOLD); LAMP.append((np.array([x,20,8.2]),(1,.76,.48),420,1.2))
def desk(x,y,a,W=6.): # counters with brass grilles and green lamps
    f=F(x,y,a); f.box('dwood',-W/2,W/2,0,1.12,-.8,0,'d',DW,bev=.03); f.box('stone',-W/2-.08,W/2+.08,1.12,1.2,-.88,.1,'',(.35,.42,.40),bev=.02); n=int(W/1.5)
    for i in range(n):
        u=-W/2+(i+.5)*W/n; f.box('dwood',u-W/n/2+.1,u+W/n/2-.1,.16,.98,0,.03,'b',(.8,.64,.55),bev=.03); f.box('brass',u-W/n/2,u-W/n/2+.05,1.2,2.2,-.05,0,'',GOLD); 
        for k in range(12): f.box('brass',u-W/n/2+.05+k*W/n/12,u-W/n/2+.065+k*W/n/12,1.5,2.14,-.032,-.018,'td',GOLD)
        q=f.p(u,1.2,-.5); lathe('brass',q,[(.09,0),(.1,.02),(.02,.04),(.018,.34)],12,GOLD); lathe('glow',q,[(.16,.34),(.12,.44),(.05,.48)],14,(.25,.75,.42)); LAMP.append((q+[0,0,.3],(1,.80,.50),7,.05))
    f.box('brass',-W/2,W/2,2.14,2.22,-.06,.01,'',GOLD); c=f.p(0,0,-.4); w,d=(W/2+.1,.55) if a%180==0 else (.55,W/2+.1); col_box(c[0]-w,c[1]-d,c[0]+w,c[1]+d)
for x in(44.2,57,69.8): desk(x,14.2,0,5.4); desk(x,25.8,180,5.4)
f=F(X1-.2,24.5,-90); sign(f,'hal',1.4,5.4,.3,2.0,glow=.9,e=30)
for k in range(5): F(X1-6-k*0.0,Y1/2+5-.0,0) # raised dais at the far end
ground(X0-1,X1+1,Y0-1,Y1+1,1.4,'gfloor')
for a in((X0-2,-3,X1+2,.25),(X0-2,Y1-.25,X1+2,Y1+3),(X0-3,-2,X0+.25,Y1+2),(X1-.25,-2,X1+3,Y1+2)): col_box(*a)
# ------------------------------------------------------------------ the archive: a canyon of ledgers  x 101..109, y 0..150
AX0,AX1,AL=101.,109.,150.
BK=[(.32,.10,.08),(.12,.17,.13),(.10,.13,.20),(.30,.21,.10),(.20,.12,.10),(.36,.30,.22),(.16,.16,.17),(.24,.08,.10)]
def shelf(f,L,H=9.2):
    B=random.Random(int(f.o[0]*7+f.o[1])); n=round(L/2.5); bw=L/n; f.box('dwood',0,L,H,H+.3,-.6,.12,'b',DW); f.q('dwood',0,0,L,H,-.52,(.22,.18,.16),2.5)
    for i in range(n+1): u=min(max(i*bw,.05),L-.05); f.box('dwood',u-.06,u+.06,0,H,-.52,.06,'b',DW,rot=1); 
    z=.12
    while z<H-.5:
        h=.56 if z<3.2 else .62; f.box('dwood',0,L,z-.06,z,-.52,.02,'b',DW,st=2.5)
        for i in range(n):
            u=i*bw+.08; e=(i+1)*bw-.08
            while u<e-.05:
                if B.random()<.05: u+=B.uniform(.1,.5); continue
                w=B.uniform(.045,.10); bh=B.uniform(.62,.90)*(h-.08); d=B.uniform(-.14,-.04); t=B.choice(BK); k=B.uniform(.8,1.35); t=tuple(x*k*1.9 for x in t); u1=min(u+w,e)
                quad('dwood',f.p(u,z,d),f.p(u1,z,d),f.p(u1,z+bh,d),f.p(u,z+bh,d),t,off=(B.random(),B.random())); 
                if z<4.5: quad('dwood',f.p(u,z+bh,d),f.p(u1,z+bh,d),f.p(u1,z+bh,-.4),f.p(u,z+bh,-.4),(1.5,1.4,1.2)); quad('dwood',f.p(u1,z,d),f.p(u1,z,-.2),f.p(u1,z+bh,-.2),f.p(u1,z+bh,d),tuple(x*.7 for x in t))
                if B.random()<.55 and z<5: quad('brass',f.p(u+.006,z+bh*.70,d+.003),f.p(u1-.006,z+bh*.70,d+.003),f.p(u1-.006,z+bh*.80,d+.003),f.p(u+.006,z+bh*.80,d+.003),(1.1,.8,.4))
                u=u1+.004
        z+=h+.06
shelf(F(AX0,0,90),AL); shelf(F(AX1,AL,-90),AL)
for y in np.arange(6,AL,12.):
    c=np.array([105.,y,6.4]); lathe('brass',c,[(.30,.28),(.34,.26),(.14,.42),(.03,.5),(.02,3.4)],16,GOLD); lathe('glow',c,[(0,0),(.16,.02),(.25,.14),(.28,.27)],16,(1,.78,.48)); LAMP.append((c-[0,0,.15],(1,.72,.42),120,.3))
    for s in(-1,1): f=F(105,y+6,0); f.box('iron',-4,4,9.5,9.8,-.12,.12,'',IT,st=2)
for i in range(30): y=i*5.; quad('plas2',(AX0-1,y+5,10.4),(AX1+1,y+5,10.4),(AX1+1,y,10.4),(AX0-1,y,10.4),(.30,.28,.26)); quad('cloth',(103.4,y,.03),(106.6,y,.03),(106.6,y+5,.03),(103.4,y+5,.03),(.46,.10,.09)); 
for s in(103.4,106.6): F(s,0,90).box('brass',0,AL,0,.034,-.05,.05,'d',GOLD,st=5)
ground(AX0-1,AX1+1,-1,AL+1,1.4,'gfloor'); 
for y,W in((0,8.),(AL,8.)): f=F(AX0,y,0) if y else F(AX1,y,180); f.q('plas2',0,0,8,10.4,0,(.5,.47,.42)); f.box('dwood',2.4,5.6,0,4.2,0,.12,'b',DW,bev=.04); f.box('brass',2.2,5.8,4.2,4.4,0,.2,'b',GOLD,bev=.03)
for x,y in((102.6,18),(107.4,33),(102.6,52),(107.3,70),(102.7,92),(107.4,112),(102.6,131)): # ladders, trolleys
    crate(x,y,.8,8); crate(x+.05,y+.1,.55,30,.64)
col_box(AX0-3,-3,AX0+.12,AL+3); col_box(AX1-.12,-3,AX1+3,AL+3); col_box(AX0-1,-3,AX1+1,.2); col_box(AX0-1,AL-.2,AX1+1,AL+3)
# ------------------------------------------------------------------ the sky room: a glass house on top of the building  x 138..174, y 2..38
SX,SY,SR=156.,20.,16.5
for k in range(16):
    a0,a1=2*math.pi*k/16,2*math.pi*(k+1)/16; P0,P1=np.array([SX+SR*math.cos(a0),SY+SR*math.sin(a0),0]),np.array([SX+SR*math.cos(a1),SY+SR*math.sin(a1),0]); d=P0-P1; W=np.linalg.norm(d); f=F(P1[0],P1[1],math.degrees(math.atan2(d[1],d[0])))
    if (np.array([SX,SY,0])-P0)@f.w<0: f=F(P0[0],P0[1],math.degrees(math.atan2(-d[1],-d[0])))
    f.box('stone',0,W,0,.9,-.3,.05,'d',(.72,.70,.66),bev=.03); f.box('brass',0,W,.9,.98,-.34,.09,'',GOLD); f.box('iron',-.09,.09,0,5.4,-.12,.12,'',IT)
    for v in(2.4,3.9,5.3): f.box('iron',0,W,v,v+.07,-.04,.04,'',IT)
    for u in(W/3,2*W/3): f.box('iron',u-.02,u+.02,.98,5.3,-.03,.03,'td',IT)
    K=7; pt=lambda a,j:np.array([SX+SR*math.cos(a)*math.cos(j/K*math.pi/2*.93),SY+SR*math.sin(a)*math.cos(j/K*math.pi/2*.93),5.35+8.2*math.sin(j/K*math.pi/2*.93)])
    tube('iron',[pt(a0,j) for j in range(K+1)],.075,8,IT)
    for j in(2,4,6): tube('iron',[pt(a0+(a1-a0)*t/3,j) for t in range(4)],.03,6,IT,cap=False)
    if k%2: lantern(f.p(.0,3.0,.45),1.1,(1,.72,.42),34)
tube('brass',[(SX+1.9*math.cos(a),SY+1.9*math.sin(a),13.5) for a in np.linspace(0,2*math.pi,25)[:-1]],.12,8,GOLD,True); LAMP.append((np.array([SX,SY,9.]),(.55,.72,1),160,1.5))
ground(SX-18,SX+18,SY-18,SY+18,1.5,'gfloor')
for k in range(24): a=2*math.pi*k/24; col_c(SX+(SR+1.6)*math.cos(a),SY+(SR+1.6)*math.sin(a),2.2)
# ------------------------------------------------------------------ the roof: open to the storm  x 390..430, y 26..66
RX0,RX1,RY0,RY1=390,430,26,66
ground(RX0-2,RX1+2,RY0-2,RY1+2,1.6,'groof')
for f,W in((F(RX0,RY1,0),40),(F(RX1,RY0,180),40),(F(RX1,RY1,-90),40),(F(RX0,RY0,90),40)):
    f.box('stone',0,W,0,1.05,-.5,0,'d',(.66,.63,.58),bev=.04,st=2); f.box('conc',-.1,W+.1,1.05,1.22,-.62,.12,'',ST,st=2); 
    for u in np.arange(2.5,W,5): f.box('stone',u-.4,u+.4,0,1.6,-.6,.14,'d',(.7,.67,.62),bev=.04); lathe('conc',f.p(u,1.6,-.23),[(.3,0),(.34,.08),(.16,.2),(.3,.5),(.34,.7),(.2,.95),(0,1.0)],14,ST)
    for v in range(3): pal_y=0
for a in((RX0-3,RY0-3,RX1+3,RY0+.2),(RX0-3,RY1-.2,RX1+3,RY1+3),(RX0-3,RY0-3,RX0+.2,RY1+3),(RX1-.2,RY0-3,RX1+3,RY1+3)): col_box(*a)
for x,y in((397,33),(423,33),(397,59),(423,59)): # skylight domes and vents
    lathe('brass',(x,y,0),[(1.9,0),(1.9,.5),(1.7,.55)],24,(.45,.6,.52)); lathe('glow',(x,y,0),[(1.7,.55),(1.55,1.0),(1.1,1.45),(.5,1.7),(0,1.75)],24,(.95,.62,.34)); col_c(x,y,1.95); LAMP.append((np.array([x,y,2.3]),(1,.66,.36),90,.8))
    for k in range(8): a=k*math.pi/4; tube('iron',[(x+r*math.cos(a),y+r*math.sin(a),z) for r,z in((1.72,.55),(1.58,1.02),(1.13,1.48),(.5,1.74),(0,1.8))],.03,6,IT)
c=np.array([410.,70.,0]); lathe('iron',c,[(3.2,0),(3.2,5),(2.6,5.4),(2.4,9)],28,IT); lathe('storm',c+[0,0,9],[(1.6,0),(1.9,3),(1.6,9),(.9,13),(0,14)],24,(.45,.75,1)); lathe('brass',c+[0,0,22],[(1.4,-1),(1.5,0),(.7,.6),(.4,8),(0,9)],20,BR); LAMP.append((c+[0,-3.5,6],(.45,.72,1),620,1.)); sign(F(405.2,66.6,0),'hal',0,2.6,.4,2.4,W=9.6,glow=1.,e=60)
for k in range(5): x=394+k*8; pipe(F(x,RY1-.6,0),[(0,.25,0),(3.5,.25,0),(3.5,.25,-.4)],.12,'rust',(.5,.44,.38))
# the city below and beyond
rr=random.Random(5)
for cx,cy,lo in((410,46,-70),(156,20,-70)):
    for i in range(110):
        a=rr.uniform(0,2*math.pi); d=rr.uniform(34,240); x,y=cx+d*math.cos(a),cy+d*math.sin(a); w=rr.uniform(10,24)
        if cx==156 and (x<130 or x>300): continue
        if cx==410 and x<330: continue
        h=rr.uniform(-46,-12) if d<90 else rr.uniform(-30,34)
        if cx==156 and abs(y-20)<24+w/2 and abs(x-156)<24+w/2: continue
        if abs(x-410)<24+w/2 and abs(y-50)<30+w/2: continue
        for g,W in((F(x-w/2,y-w/2,0),w),(F(x+w/2,y-w/2,90),w),(F(x+w/2,y+w/2,180),w),(F(x-w/2,y+w/2,-90),w)): raw('far',np.array([g.p(0,lo),g.p(W,lo),g.p(W,h),g.p(0,h)]),np.array([[0,0],[W,0],[W,h-lo],[0,h-lo]]),np.tile(g.w,(4,1)),(rr.random(),rr.random(),1),0)
        q=F(x-w/2,y-w/2,0); quad('far',q.p(0,h),q.p(w,h),q.p(w,h,-w),q.p(0,h,-w),(0,0,0),uv=np.zeros((4,2)))
        if rr.random()<.4: lathe('far2',(x,y,h),[(w*.3,0),(w*.26,5),(w*.12,8),(.3,9),(.1,20)],8)
print('verts',sum(len(l) for l in kitr.P.values())*4,{k:len(v) for k,v in kitr.P.items()},'lamps',len(LAMP),'areas',len(AREA))

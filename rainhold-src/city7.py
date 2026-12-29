# Above the lamps: six roofs, seven bridges, and the storm
import re; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
for n in('ground','crate','barrel'): exec(grab(n),globals())
from math import sin,cos,pi
IT=(.17,.24,.24); PALE=(.72,.70,.66); BRK=(.58,.48,.42)
PROBE=(-4,-4,64,50,2.0); SKY=(.22,.42,.52,1); SKYS=.17
RF=[(0,0,34,30,'fbrick'),(44,0,80,34,'red'),(90,4,118,40,'fbrick'),(0,42,36,76,'red'),(48,46,84,84,'fbrick'),(94,52,120,88,'red')]
BR_=[('x',34,44,14,17.4),('x',80,90,18,21.4),('y',30,42,14,17.4),('y',34,46,60,63.4),('y',40,52,102,105.4),('x',36,48,58,61.4),('x',84,94,66,69.4)]
def inside(x,y): return any(a<x<c and b<y<d for a,b,c,d,_ in RF) or any((a<=x<=b and c<y<d) if k=='x' else (a<=y<=b and c<x<d) for k,a,b,c,d in BR_)
def area(c,n,w,h,col,e): AREA.append((np.array(c,float),np.array(n,float),w,h,col,e))
def holes(side,i): # openings in the parapet of roof i on a side
    a,b,c,d,_=RF[i]; o=[]
    for k,p,q,u,v in BR_:
        if k=='x' and side=='E' and abs(p-c)<.1 and b<=u<=d: o.append((u,v))
        if k=='x' and side=='W' and abs(q-a)<.1 and b<=u<=d: o.append((u,v))
        if k=='y' and side=='N' and abs(p-d)<.1 and a<=u<=c: o.append((u,v))
        if k=='y' and side=='S' and abs(q-b)<.1 and a<=u<=c: o.append((u,v))
    return sorted(o)
for i,(a,b,c,d,m) in enumerate(RF):
    ground(a,c,b,d,.9,'groof')
    for side,x,y,ang,L,s0 in(('S',a,b,0,c-a,a),('N',c,d,180,c-a,a),('E',c,b,90,d-b,b),('W',a,d,-90,d-b,b)):
        f=F(x,y,ang); mp=(lambda u:u-s0) if side in 'SE' else (lambda u:s0+L-u); H=[tuple(sorted((mp(u),mp(v)))) for u,v in holes(side,i)]; H.sort(); u=0
        for h0,h1 in H+[(L,L)]:
            if h0-u>.3:
                f.box(m,u,h0,-1.4,.82,-.42,0,'d',BRK,st=2); f.box('conc',u-.04,h0+.04,.82,.98,-.52,.10,'',PALE,bev=.03,st=2); cornice(f,u,h0,-.55,1.2)
                p,q=f.p(u,0,.6),f.p(h0,0,-.45); col_box(p[0],p[1],q[0],q[1])
            u=h1
        # the wall below, down to the street
        g=f; raw('far',np.array([g.p(0,-32),g.p(L,-32),g.p(L,-1.0),g.p(0,-1.0)]),np.array([[0,0],[L,0],[L,31],[0,31]]),np.tile(g.w,(4,1)),(R.random(),R.random(),1),0)
for k,a,b,u,v in BR_: # bridges: planks on iron, with rails
    if k=='x': f=F(a-.5,u,0); L=b-a+1; f2=F(b+.5,v,180)
    else: f=F(u,b+.5,-90) if 0 else F(v,a-.5,90); L=b-a+1; f2=F(u,b+.5,-90)
    W=v-u; n=int(L/.42)
    for q in range(n): f.box('gwood',q*L/n+.02,(q+1)*L/n-.02,-.09,.012+R.uniform(0,.018),-W,0,'',(.52+R.uniform(-.08,.08),.45,.38),st=2)
    for g in(f,f2):
        g.box('iron',0,L,-.42,-.09,-.10,0,'',IT,st=2.5); rail(g,.3,L-.3,0,-.05,1.05,IT,True)
        p,q=g.p(-.1,0,.12),g.p(L+.1,0,-.16); p,q=(g.p(.45,0,.4),g.p(L-.45,0,-.12)); col_box(p[0],p[1],q[0],q[1])
    for q in np.arange(1.2,L,2.6): tube('iron',[f.p(q,-.42,-.05),f.p(q,-2.2,-W/2),f.p(q,-.42,-W+.05)],.05,6,IT)
    c=f.p(L/2,0,-W/2)
    for g,uu in((f,.5),(f2,.5)): lantern(g.p(uu,1.35,-.05),1.2,(1,.60,.27),70); tube('iron',[g.p(uu,0,-.05),g.p(uu,1.35,-.05)],.05,8,IT)
def light(x,y,L,W,a=0): # a long glass ridge lit from the rooms below
    f=F(x-L/2,y-W/2,0) if a==0 else F(x+W/2,y-L/2,90); f.box('conc',0,L,0,.42,-W,0,'d',PALE,bev=.03,st=2); g=.95
    n=int(L/.8)
    for s in(0,1):
        for i in range(n):
            u0,u1=.08+i*(L-.16)/n,.08+(i+1)*(L-.16)/n; w0=-.06 if s==0 else -W+.06; q=[f.p(u0+.03,.44,w0),f.p(u1-.03,.44,w0),f.p(u1-.03,.42+g,-W/2),f.p(u0+.03,.42+g,-W/2)]; q=q if s==0 else [q[1],q[0],q[3],q[2]]; c=R.choice([(1,.66,.34),(.85,.56,.30),(1,.72,.42),(.35,.24,.15)]); quad('glow',*q,c)
            tube('iron',[f.p(u0,.44,w0),f.p(u0,.44+g,-W/2)],.028,5,IT,cap=False)
    tube('iron',[f.p(0,.46+g,-W/2),f.p(L,.46+g,-W/2)],.05,6,IT)
    for u in(0.02,L-.02): quad('iron',f.p(u,.42,0),f.p(u,.42,-W),f.p(u,.42+g,-W/2),f.p(u,.42+g,-W/2),IT); quad('iron',f.p(u,.42,-W),f.p(u,.42,0),f.p(u,.42+g,-W/2),f.p(u,.42+g,-W/2),IT)
    c=f.p(L/2,1.6,-W/2); area(c,[0,0,1],L if a==0 else W,W if a==0 else L,(1,.66,.36),L*W*9); p,q=f.p(-.05,0,.05),f.p(L+.05,0,-W-.05); col_box(p[0],p[1],q[0],q[1])
def tank(x,y,s=1.,h=2.4):
    for k in range(4): q=np.array([x+1.15*s*cos(k*pi/2+.78),y+1.15*s*sin(k*pi/2+.78),0]); tube('iron',[q,q+[0,0,h]],.075,6,IT); r=np.array([x+1.15*s*cos((k+1)*pi/2+.78),y+1.15*s*sin((k+1)*pi/2+.78),0]); tube('iron',[q+[0,0,.3],r+[0,0,h-.1]],.03,5,IT,cap=False)
    lathe('gwood',(x,y,h),[(0,0),(1.5*s,0),(1.55*s,.1),(1.5*s,1.3*s),(1.45*s,2.7*s),(1.6*s,2.75*s),(1.6*s,2.85*s),(0,4.0*s)],22,(.6,.5,.42)); [lathe('iron',(x,y,h+z*s),[(1.5*s,-.04),(1.57*s,-.03),(1.57*s,.03),(1.5*s,.04)],22,IT) for z in(.35,1.0,1.7,2.4)]
    tube('rust',bend([(x,y,h),(x,y,.5),(x+1.8*s,y,.5),(x+1.8*s,y,0)],.25),.11,8); col_c(x,y,1.45*s)
def stacks(x,y,a=0,n=3):
    f=F(x,y,a); L=.7*n+.3; f.box('red',0,L,0,2.1,-1.0,0,'d',BRK,st=1.6); f.box('conc',-.08,L+.08,2.1,2.28,-1.08,.08,'',PALE,bev=.03)
    for i in range(n): lathe('conc',f.p(.5+i*.7,2.28,-.5),[(.19,0),(.15,.5),(.20,.58),(.20,.72),(.13,.72)],12,(.62,.42,.34)); SMOKE.append([*map(float,f.p(.5+i*.7,3.2,-.5))]) if i%2==0 else 0
    p,q=f.p(0,0,0),f.p(L,0,-1.); col_box(p[0],p[1],q[0],q[1])
def hut(x,y,a): # the head of a stair
    f=F(x,y,a); W,D=2.8,3.2; f.box('fbrick',0,W,0,2.7,-D,0,'d',BRK,st=1.6); 
    quad('slate',f.p(-.2,2.65,.25),f.p(W+.2,2.65,.25),f.p(W+.2,3.4,-D-.2),f.p(-.2,3.4,-D-.2),(.5,.52,.55)); f.box('fbrick',0,W,2.7,3.3,-D,-D+.2,'d',BRK); f.box('green',.75,2.05,.05,2.25,0,.06,'b',(.6,.75,.68),bev=.02); f.box('conc',.6,2.2,2.25,2.42,0,.16,'b',PALE); f.q('glow',1.0,1.45,1.8,2.05,.07,(1,.68,.36),1); lantern(f.p(2.45,1.9,.3),1.,(1,.60,.27),60); p,q=f.p(0,0,.1),f.p(W,0,-D); col_box(p[0],p[1],q[0],q[1])
def vent(x,y,s=1.): lathe('corr',(x,y,0),[(.3*s,0),(.3*s,.9*s),(.5*s,1.0*s),(.52*s,1.35*s),(.36*s,1.62*s),(0,1.7*s)],16,(.5,.55,.55)); col_c(x,y,.42*s); SMOKE.append([x,y,1.7*s,1.])
def board(x,y,a,id,h,w=None,z=1.6): # a sign on scaffolding, facing along the frame
    asp=kitr.SIGNUV[id][4]; W=w or h*asp; f=F(x,y,a); sign(f,id,-W/2,z,0,h,W=w,glow=1.15,e=70)
    for u in np.linspace(-W/2+.3,W/2-.3,max(2,int(W/2.4))): tube('iron',[f.p(u,0,-.25),f.p(u,z+h,-.25)],.06,6,IT); tube('iron',[f.p(u,0,-1.9),f.p(u,z+h*.8,-.3)],.045,6,IT); 
    for v in(z-.1,z+h+.05): tube('iron',[f.p(-W/2,v,-.25),f.p(W/2,v,-.25)],.05,6,IT)
    p,q=f.p(-W/2,0,.1),f.p(W/2,0,-2.0); col_box(p[0],p[1],q[0],q[1])
def lamp(x,y): post(x,y,3.4,e=80)
def wash(x0,y0,x1,y1):
    a,b=np.array([x0,y0,2.3]),np.array([x1,y1,2.3])
    for p in(a,b): tube('iron',[p-[0,0,2.3],p+[0,0,.1]],.04,6,IT)
    cable(a,b,.18,.01,10); d=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); u=.5
    while u<L-1.2:
        w=R.uniform(.6,1.1); h=R.uniform(.7,1.2); c=R.choice([(.62,.58,.50),(.40,.12,.10),(.18,.26,.32),(.55,.42,.22),(.7,.68,.64)]); z=2.24-.16*4*(u/L)*(1-u/L); p=a+d*u; q=a+d*(u+w); quad('cloth',(p[0],p[1],z-h),(q[0],q[1],z-h),(q[0],q[1],z),(p[0],p[1],z),c); quad('cloth',(q[0],q[1],z-h),(p[0],p[1],z-h),(p[0],p[1],z),(q[0],q[1],z),c); u+=w+R.uniform(.12,.5)
# ---- 1: the tea house roof
light(10,8,9,2.4); light(24,22,2.4*4,2.4,1); tank(6,23); stacks(27,5.4); hut(18.5,29.2,0) if 0 else hut(2.2,16,90) if 0 else hut(12.5,27.4,180); vent(20,6); vent(30.5,13); vent(17,14,1.2); lamp(4,3); lamp(31,27); lamp(20,18); crate(3,12,.9,12); crate(3.9,12.4,.7,-20); wash(4,16.5,14,18.5); board(17,29.0,0,'num',1.6)
# ---- 2: under the great sign
light(54,7,10,2.6); light(71,12,10,2.6); light(56,26,9,2.4); tank(76,28,1.1); tank(48,17); stacks(66,24); hut(77,6,180); vent(62,14,1.3); vent(49,29); lamp(46.5,3); lamp(66,19); lamp(77,16); lamp(52,31.4); board(69,32.6,0,'hal2',4.2); crate(60,4,.9,30); barrel(61.2,4.2); wash(50,21,58,20)
# ---- 3: the clock
light(97,12,2.4*3.6,2.4,1); light(111,14,8,2.4); tank(114,34); stacks(92.4,33); vent(104,8,1.2); vent(108,26); lamp(93,7); lamp(115,8); lamp(100,24); lamp(108,37)
c=np.array([104.,33.5,0]) if 0 else np.array([98.,31.,0]); f=F(95.2,29.0,0); f.box('fbrick',0,5.6,0,8.4,-5.6,0,'d',BRK,st=2); f.box('conc',-.2,5.8,8.4,8.8,-5.8,.2,'',PALE,bev=.05,st=2)
for a in(0,90,180,270):
    g=F(*{0:(95.2,29.0),90:(100.8,29.0),180:(100.8,34.6),270:(95.2,34.6)}[a],a); q=g.p(2.8,5.9,.10); ax=np.stack([g.u,np.array([0,0,1.]),g.w],1); lathe('glow',q,[(0,0.02),(1.7,0)][::-1],36,(1,.84,.56),ax=ax); lathe('brass',q,[(1.68,-.05),(1.70,.14),(1.92,.14),(1.94,-.05)],36,BR,ax=ax); 
    for k in range(12): t=k*pi/6; p0=g.p(2.8+1.32*sin(t),5.9+1.32*cos(t),.14); p1=g.p(2.8+1.58*sin(t),5.9+1.58*cos(t),.14); tube('iron',[p0,p1],.035,5,(.05,.05,.05))
    for t,l,r in((2.2,1.25,.035),(5.1,.85,.05)): tube('iron',[g.p(2.8,5.9,.17),g.p(2.8+l*sin(t),5.9+l*cos(t),.17)],r,5,(.05,.05,.05))
    area(g.p(2.8,5.9,.5),list(g.w),3,3,(1,.84,.56),200); [g.box('conc',u,u+.5,0,8.4,0,.14,'b',PALE,bev=.03,st=2) for u in(0,5.1)]
col_box(95.2,29.0,100.8,34.6); lathe('slate',(98,31.8,8.8),[(3.9,0),(2.2,2.2),(.4,6.2),(.1,6.6),(.06,9)],4,(.42,.46,.48)) 
# ---- 4: washing day
wash(6,52,18,55); wash(6,56,18,59); wash(20,68,32,66); wash(5,70,14,72); light(28,50,9,2.4); light(9,64,2.4*3.4,2.4,1); tank(31,72); tank(4,46,.9); hut(20,75.0,180) if 0 else hut(33.4,57.6,-90) if 0 else hut(17,64,90); stacks(22,46); vent(25,58,1.2); vent(12,47); lamp(3,58); lamp(18,48); lamp(33,45); lamp(26,63); lamp(10,74); crate(24,72,.9,14); crate(25,72.4,.8,-8); crate(24.4,72.2,.7,30,.72); barrel(14,60)
# ---- 5: the mast, a round clear floor for the worst fights
c=np.array([66.,79.5,0]); 
for k in range(4):
    a=k*pi/2+pi/4; b=c+[2.6*cos(a),2.6*sin(a),0]; t=c+[.35*cos(a),.35*sin(a),24]; tube('iron',[b,t],.13,8,IT)
    for j in range(8):
        a2=(k+1)*pi/2+pi/4; b2=c+[2.6*cos(a2),2.6*sin(a2),0]; t2=c+[.35*cos(a2),.35*sin(a2),24]; u,v=j/8,(j+1)/8; tube('iron',[b+(t-b)*u,b2+(t2-b2)*v],.05,5,IT,cap=False); tube('iron',[b+(t-b)*v,b2+(t2-b2)*v],.05,5,IT,cap=False)
lathe('storm',c+[0,0,24],[(0,0),(.7,.3),(.9,1.2),(.7,2.2),(0,2.8)],20,(.45,.8,1)); LAMP.append((c+[0,0,25],(.42,.76,1),620,.6)); LAMP.append((c+[0,-3.4,3],(.42,.76,1),120,.4)); col_c(66,79.5,2.7); [lathe('brass',c+[0,0,z],[(q,-.1),(q+.25,0),(q,.1)],20,BR) for z,q in((6,2.1),(12,1.5),(18,.9))]
light(52,52,2.4*2.4,2.2,1); light(80,52,2.4*2.4,2.2,1); tank(52,80); tank(80.5,80); vent(50.5,70); vent(81.6,61); lamp(50,48); lamp(82,48); lamp(50,64); lamp(82,73); lamp(57,82); lamp(75,82); stacks(72,47.4); stacks(54,47.4)
# ---- 6: the last roof before the sky
light(100,60,9,2.4); light(114,72,2.4*4,2.4,1); tank(98,83); tank(116,56,.9); hut(106,87,180); stacks(110,84); vent(104,70,1.3); vent(116,86); lamp(96,56); lamp(118,64); lamp(97,75); lamp(108,78); board(107,86.4,0,'glassw',2.0) if 0 else None; crate(110,57,.9,20); barrel(111,57.6); wash(97,64,97,72)
for a,b in(((17,29,5),(20,48,5)),((69,32,6.5),(66,79,15)),((66,79.5,20),(18,64,4)),((66,79.5,20),(108,84,4)),((98,34,8.6),(107,86,4)),((33,20,3.4),(50,17,4.6))): cable(a,b,1.4,.018,16)
for k in range(8): t=(k+.5)/8; p=np.array([34+10*t,15.7,3.0-.6*4*t*(1-t)]); lantern(p,.62,(1,.62,.28),16,1)
# ---- the streets far below, and the city round about
quad('asph',(-60,-60,-32),(190,-60,-32),(190,160,-32),(-60,160,-32),(.5,.5,.5)); rr=random.Random(11)
for (x0,y0,x1,y1) in((39,-40,39,130),(85,-40,85,130),(-40,37,160,37),(-40,-6,160,-6),(-40,92,160,92),(125,-40,125,130),(-6,-40,-6,130)):
    L=np.hypot(x1-x0,y1-y0)
    for k in range(int(L/7)):
        t=(k+.5)/int(L/7); x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
        if any(a-1<x<c+1 and b-1<y<d+1 for a,b,c,d,_ in RF): continue
        for s in(-2.2,2.2): p=np.array([x+(s if x0==x1 else 0),y+(0 if x0==x1 else s),-28.5]); lathe('glow',p,[(.0,0),(.34,.2),(.34,.7),(0,.9)],6,rr.choice([(1,.62,.28),(1,.55,.22),(.5,.85,1)]))
        q=np.array([x,y,-31.9]); quad('glow',q+[-1.6,-1.6,0],q+[1.6,-1.6,0],q+[1.6,1.6,0],q+[-1.6,1.6,0],(.16,.10,.05))
for i in range(210):
    a=rr.uniform(0,2*pi); d=rr.uniform(20,330); x,y=60+(d+62)*1.05*cos(a),44+(d+48)*sin(a); w=rr.uniform(10,24); top=rr.uniform(-12,4)+max(0,d-40)*.11+(rr.random()<.12)*rr.uniform(8,26)
    if any(p-7-w/2<x<r+7+w/2 and q-7-w/2<y<s+7+w/2 for p,q,r,s,_ in RF): continue
    if abs(x-196)<34 and abs(y-60)<34: continue
    for g in(F(x-w/2,y-w/2,0),F(x+w/2,y-w/2,90),F(x+w/2,y+w/2,180),F(x-w/2,y+w/2,-90)): raw('far',np.array([g.p(0,-32),g.p(w,-32),g.p(w,top),g.p(0,top)]),np.array([[0,0],[w,0],[w,top+32],[0,top+32]]),np.tile(g.w,(4,1)),(rr.random(),rr.random(),1),0)
    q=F(x-w/2,y-w/2,0); quad('far2',q.p(0,top),q.p(w,top),q.p(w,top,-w),q.p(0,top,-w))
    if rr.random()<.4: lathe('far2',(x,y,top),[(w*.4,0),(w*.33,3),(w*.12,6),(.3,7),(.1,15)],8)
    elif rr.random()<.5: lathe('far2',(x+w*.2,y,top),[(1.2,0),(1.0,3+rr.random()*4),(1.3,3.2+rr.random()*4)],8)
X=(196,60); lathe('far2',(*X,-32),[(26,0),(24,18),(17,22),(16,60),(12.5,64),(11.5,112),(14,116),(14,120),(9,124),(7.5,168),(10,171),(10,174),(5,178),(3.4,214),(.6,250)],24)
for k in range(12): a=k*pi/6; d=np.array([cos(a),sin(a),0]); q=np.array([*X,-32]); tube('far2',[q+d*34,q+d*27+[0,0,30],q+d*18+[0,0,64],q+d*15+[0,0,114]],1.3,6)
for z,r in((40,16.6),(88,12.6),(118,14.5),(146,8.7),(172.5,10.6),(196,4.7)): tube('glow',[np.array([X[0]+r*cos(a),X[1]+r*sin(a),z-32]) for a in np.linspace(0,2*pi,33)[:-1]],.42,6,(.45,.95,1.25),True)
R2=random.Random(9)
for z in range(26,214,7):
    r=np.interp(z,[22,60,64,112,124,168,178,214],[17,16,12.5,11.5,9,7.5,5,3.4])
    for k in range(9): a=k*.7+z*.31; p=np.array([X[0]+(r+.15)*cos(a),X[1]+(r+.15)*sin(a),z-32]); t=np.array([-sin(a),cos(a),0])*.55; quad('glow',p-t-[0,0,.9],p+t-[0,0,.9],p+t+[0,0,.9],p-t+[0,0,.9],R2.choice([(.8,.5,.25),(.25,.6,.7),(.05,.05,.05)]))
print('verts',sum(len(l) for l in kitr.P.values())*4,{k:len(v) for k,v in kitr.P.items()},'lamps',len(LAMP),'areas',len(AREA))

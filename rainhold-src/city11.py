# The Long Bridge on the longest night: the city gate, two spans, a market street with houses on it, the toll square, the quay, and the hall where the company keeps the light it took
import re; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
A1=((.62,.15,.11),(.86,.80,.68))
for n in('ground','crate','barrel','stall','bench','boat'): exec(grab(n),globals())
c9=open('/home/claude/rain/city9.py').read()
for n in('statue','tower'): exec(grab(n,c9),globals())
from math import sin,cos,pi,hypot
rnd=R.uniform; STA=np.load('/home/claude/rain/w/statue.npz'); CELL=40.; PROBE=(14,4,77,39,2.0); SKY=(.20,.34,.44,1); SKYS=.26
WARM=(1,.62,.28); FIRE_=(1,.46,.16); IT=(.18,.19,.19); STN=(.62,.60,.56); GOLD=(1.05,.76,.36); COLD=(.03,.045,.05)
# nobody has a lamp tonight: windows are dark unless somebody has found a candle
_gl=kitr.glass
def dark(f,u0,v0,u1,v1,w,lit=None,st=9,shop=0):
    k=R.random()<.09; return _gl(f,u0,v0,u1,v1,w,k,st,shop)
kitr.glass=dark; glass=dark
def inside(x,y):
    if 17<x<27 and 28<y<36: return True
    if 26<x<66 and 20<y<44: return True
    if 66<=x<=98 and 26<y<38: return True
    if 98<x<132 and 14<y<50: return True
    if 131<x<136 and 28<y<36: return True
    if 135<x<163 and 18<y<46: return True
    if 111<x<119 and 49<y<54: return True
    return 98<x<134 and 53<y<78
def area(c,n,w,h,col,e): AREA.append((np.array(c,float),np.array(n,float),w,h,col,e))
def lampL(p,col,e,r=.3): LAMP.append((np.array(p,float),col,e,r))
def deadpost(x,y,h=3.6): post(x,y,h,e=0,col=COLD); COL[-1].append(5) if len(COL[-1])==4 else None
def candle(x,y,z,e=9):
    lathe('conc',(x,y,z),[(.05,0),(.05,.13),(.03,.15),(0,.15)],5,(1.2,1.1,.9)); lathe('glow',(x,y,z+.15),[(.026,.03),(0,.12)],4,(1.5,.95,.42)); e and lampL((x,y,z+.35),WARM,e,.1)
def candles(x,y,z,n,r,e=30):
    for i in range(n): a=rnd(0,2*pi); q=r*R.random()**.5; candle(x+q*cos(a),y+q*sin(a),z+rnd(-.02,0),0)
    lampL((x,y,z+.7),WARM,e,.25)
FIRES=[]
def brazier(x,y,e=150):
    lathe('rust',(x,y,0),[(.42,0),(.42,.02),(.38,.06),(.40,.5),(.42,.52),(.40,.58),(.41,1.0),(.45,1.04),(.36,1.04),(.34,.86),(0,.84)],16,(.5,.36,.28)); 
    for k in range(5): a=k*1.3; tube('gwood',[(x+.25*cos(a),y+.25*sin(a),.8),(x-.12*cos(a+.5),y-.12*sin(a+.5),1.25)],.05,6,(.2,.13,.1))
    for k in range(7): a=k*.9; lathe('glow',(x+.18*cos(a),y+.18*sin(a),.86),[(.09,0),(.06,.05),(0,.08)],6,(1.4,.42,.10))
    lampL((x,y,1.75),FIRE_,e,.35); col_c(x,y,.5); FIRES.append([round(x,1),round(y,1),.42,1.0])
def para(x0,x1,y,s): # the parapet along one side, stone, with urns
    f=F(x0,y,0) if s>0 else F(x1,y,180); L=x1-x0; f.box('conc',0,L,0,1.0,-.45,0,'d',STN,st=2); f.box('conc',-.02,L+.02,1.0,1.18,-.58,.12,'',(.70,.68,.62),bev=.05,st=2)
    n=max(1,round(L/4))
    for i in range(n+1): u=L*i/n; f.box('conc',u-.32,u+.32,0,1.32,-.6,.14,'',(.68,.66,.60),bev=.05)
    for i in range(n): u=L*(i+.5)/n; f.box('conc',u-1.2,u+1.2,.25,.82,0,.03,'b',(.52,.50,.47))
    # the outside, down to the river, with the piers
    g=F(x1,y+(.5 if s>0 else -.5),180) if s>0 else F(x0,y-.5,0); g.q('stone',0,-7,L,0,0,(.40,.44,.44),2.4)
    col_box(x0,y if s>0 else y-1.4,x1,y+1.4 if s>0 else y)
def barricade(x,y0,y1,gap=None): # carts, doors, barrels, whatever the street had
    y=y0
    while y<y1:
        if gap and gap[0]-.6<y<gap[1]: y=gap[1]+.1; continue
        k=R.random(); t=tuple(rnd(.45,.8)*np.array([.75,.6,.48]))
        if k<.34:
            for i in range(3): crate(x+rnd(-.5,.5),y+.5,rnd(.7,1.0),rnd(-20,20),z=i*.72 if i<2 else 1.4)
        elif k<.56: barrel(x+rnd(-.3,.3),y+.4); barrel(x+.75,y+.55); barrel(x+.2,y+.45,z=.95)
        elif k<.82: # a door, leaning
            quad('gwood',(x+.7,y,0),(x+.7,y+1.0,0),(x-.1,y+1.0,2.0),(x-.1,y,2.0),t); quad('gwood',(x-.18,y,2.0),(x-.18,y+1.0,2.0),(x+.62,y+1.0,0),(x+.62,y,0),t); tube('gwood',[(x-.9,y+.5,0),(x-.05,y+.5,1.7)],.07,6,t)
        else:
            for i in range(4): f=F(x-.55+rnd(-.08,.08),y,90+rnd(-4,4)); f.box('gwood',0,1.0,.05+i*.42,.40+i*.42,-.9,0,'d',(.40,.38,.32),bev=.1)
        if R.random()<.45: tube('gwood',[(x+rnd(-.4,.4),y+rnd(0,.8),.2),(x+rnd(1.1,1.7),y+rnd(-.2,1.),rnd(1.5,2.1))],.055,6,t)
        y+=rnd(.95,1.15)
    for a,b in(((y0,gap[0]),(gap[1],y1)) if gap else((y0,y1),)): col_box(x-.75,a,x+.95,b)
# ================================================================ the city gate (you come through it at the start)
ground(16,28,26,38,1.4); 
f=F(26,36,-90) if 0 else None
def gate(x0,x1,lit=1): # a gatehouse across the bridge, passage y 28..36
    for a,x,flip in((90,x1,0),(-90,x0,1)):
        g=F(x,16 if not flip else 48,a)
        for u0,u1 in((0,12),(20,32)): g.q('stone',u0,0,u1,13,0,(.52,.54,.52),2.6); g.box('conc',u0,u1,0,.9,0,.22,'',STN,bev=.06,st=2)
        g.q('stone',12,6.2,20,13,0,(.52,.54,.52),2.6)
        for k in range(8): # arch head
            a0,a1=pi*k/8,pi*(k+1)/8; p=lambda t,r,w=.14:g.p(16-r*cos(t),3.6+r*.66*sin(t),w); quad('conc',p(a0,4.0),p(a1,4.0),p(a1,4.7),p(a0,4.7),(.72,.69,.62)); tp=lambda t:g.p(16-4*cos(t),6.25,.0); quad('stone',p(a0,4.0,0),p(a1,4.0,0),tp(a1),tp(a0),(.52,.54,.52))
        course(g,0,32,7.4); cornice(g,-.1,32.1,13,1.3); dent(g,0,32,12.8,1.2)
        for u in(3,8.4,23.6,29): glass(g,u-.5,8.6,u+.5,10.8,.03,None); g.box('conc',u-.75,u+.75,8.3,8.6,0,.2,'',STN,bev=.03); g.box('conc',u-.75,u+.75,10.8,11.1,0,.18,'',STN,bev=.03)
        for u in range(0,32,2): g.box('conc',u+.3,u+1.5,13.5,14.5,-.7,0,'',STN,bev=.05)
        for u in(.0,31.): tower_(*g.p(u+.5,0,-.4)[:2])
    for y,a in((28,0),(36,180)): F(x0 if a==0 else x1,y,a).q('stone',0,0,x1-x0,6.2,0,(.46,.48,.46),2.4) if 0 else None
    F(x1,28,180).q('stone',0,0,x1-x0,6.2,0,(.44,.46,.44),2.4); F(x0,36,0).q('stone',0,0,x1-x0,6.2,0,(.44,.46,.44),2.4); quad('stone',(x0,36,5.6),(x1,36,5.6),(x1,28,5.6),(x0,28,5.6),(.36,.38,.36))
    quad('asph',(x0,16,13.4),(x1,16,13.4),(x1,48,13.4),(x0,48,13.4),(.3,.3,.3)); col_box(x0,12,x1,28); col_box(x0,36,x1,52)
def tower_(x,y): lathe('stone',(x,y,0),[(2.1,0),(2.0,.8),(1.9,1.),(1.9,14.8),(2.3,15.4),(2.3,16.4),(2.0,16.4),(1.7,16.8),(.9,19.6),(0,21.6)],18,(.50,.52,.50)); col_c(x,y,2.1)
# fix the way walls face in the passage
gate(18,26); lampL((22,32,4.2),WARM,40,.4); lathe('glow',(22,32,4.6),[(.05,0),(.09,.1),(.05,.22)],8,(1.2,.8,.4)); tube('iron',[(22,32,4.8),(22,32,5.6)],.02,4,IT); col_box(13,26,18.2,38)
F(18.05,28,90).box('green',0,8,0,5.6,-.3,0,'',(.34,.42,.40),st=1.); [F(18.05,28,90).box('iron',0,8,v,v+.18,0,.06,'b',IT) for v in(.6,2.4,4.2)]
# ================================================================ first span
ground(26,66,20,44,1.4); para(26,66,44,1); para(26,66,20,-1)
for x in(33,43,53,63):
    for y in(21.4,42.6): deadpost(x,y)
barricade(47,20.6,43.4,(29.6,34.4)); barricade(59.5,20.6,43.4,(24,28.6))
for x,y in((38,24.5),(44.2,37.5),(52,23.5),(56.5,40)): brazier(x,y)
candles(31,42.9,1.19,9,.5,22); candles(50,42.9,1.19,12,.7,26); candles(36,21.0,1.19,8,.5,22)
for x,y in((30,40),(41,41.2),(64,22.4)): bench(x,y,0 if y>30 else 180)
for x,y,a in((40,28,.5),(55.5,34.5,-.3)): # overturned carts
    f=F(x,y,math.degrees(a)); f.box('gwood',0,2.6,.35,.5,-1.2,0,'d',(.6,.48,.38)); f.box('gwood',0,2.6,.5,1.1,-.08,0,'d',(.6,.48,.38)); f.box('gwood',0,2.6,.5,1.1,-1.2,-1.12,'d',(.6,.48,.38)); 
    for u in(.6,2.0): lathe('gwood',f.p(u,.5,.08),[(.50,0),(.55,0),(.55,.08),(.50,.08),(.5,0)],16,(.4,.3,.24),ax=np.stack([[cos(a),sin(a),0],[0,0,1],[sin(a),-cos(a),0]],1)); 
    c=f.p(1.3,0,-.6); col_c(c[0],c[1],1.15)
# ================================================================ the market: houses standing on the bridge
ground(66,98,24,40,1.4)
HS=[(66,8,3,0,2,'mans',dict(sg='noodle',aw=A1)),(74,8,2,1,5,'mans',dict(sg='tea',kind=2)),(82,8,3,3,0,'mans',dict(sg='clock',aw=((.16,.30,.28),(.80,.76,.64)))),(90,8,2,0,7,'mans',dict(sg='pawn',kind=2))]
for i,(x,w,fl,st,mi,rf,sh) in enumerate(HS):
    sh={k:v for k,v in sh.items() if k!='sg' or v in kitr.SIGNUV}; sh['lit']=False
    R.seed(700+i); block(F(x,38,0),w,8,fl,st,mi,i%5,[sh],rf,bal=.2); R.seed(720+i); block(F(x+w,26,180),w,8,(fl%3)+2,(st+1)%4 if st!=1 else 0,(mi+3)%8,(i+2)%5,[{**sh,'aw':None}],rf,bal=.2)
for x,y,a in((66,38,-90),(66,18,-90),(98,46,90),(98,26,90)): pass
F(66,46,-90).q('fbrick',0,0,8,16,0,(.44,.40,.38),3.); F(66,26,-90).q('fbrick',0,0,8,16,0,(.44,.40,.38),3.); F(98,38,90).q('fbrick',0,0,8,14,0,(.44,.40,.38),3.); F(98,18,90).q('fbrick',0,0,8,14,0,(.44,.40,.38),3.)
col_box(66,38,98,47); col_box(66,17,98,26)
for x in(71,87): # rooms built across the street
    g=F(x,26,90); h=F(x+4,38,-90)
    for q in(g,h): 
        pass
    a=F(x+4,26,90); b=F(x,38,-90)
    for q in(a,b):
        q.q('red',0,5.6,12,9.6,0,(.52,.42,.38),2.2); q.box('gwood',0,12,5.2,5.7,-.3,.16,'d',(.42,.32,.26)); cornice(q,0,12,9.6,1.)
        for u in(2.2,5.,8.,10.6): glass(q,u-.55,6.5,u+.55,8.6,.03,None); q.box('trim',u-.7,u+.7,6.3,6.5,0,.14,'b',(.3,.28,.25)); q.box('trim',u-.7,u+.7,8.6,8.8,0,.14,'b',(.3,.28,.25)); q.box('trim',u-.03,u+.03,6.5,8.6,.02,.07,'b',(.3,.28,.25))
    quad('gwood',(x,38,5.2),(x+4,38,5.2),(x+4,26,5.2),(x,26,5.2),(.36,.28,.22)); quad('asph',(x,26,10),(x+4,26,10),(x+4,38,10),(x,38,10),(.4,.38,.36))
    for y in(26.4,37.6): F(x+.1,y+.15,0).box('gwood',0,.3,0,5.2,-.3,0,'d',(.42,.32,.26)); F(x+3.6,y+.15,0).box('gwood',0,.3,0,5.2,-.3,0,'d',(.42,.32,.26))
for x,y,a,g in((70,36.6,180,1),(80,27.5,0,2),(85,36.5,180,3),(94,27.6,0,1)): stall(x,y,a,A1 if g%2 else ((.16,.30,.28),(.80,.76,.64)),g) ; col_box(x-1.2,y-.7,x+1.2,y+.7)
for x,y in((77.5,34.5),(93.5,34.2)): brazier(x,y,130)
for x,y in((68,28),(78.4,37),(83,26.9),(91.4,37.2),(96.6,28.3)): candles(x,y,.0,8,.45,20)
barricade(81.2,26.2,37.8,(30.2,34.4))
# ================================================================ the toll square, on the widest pier
ground(98,133,14,50,1.4); para(98,111,50,1); para(119,132,50,1); para(98,132,14,-1)
for x,y0,y1 in((98,46,50),(98,14,18)): col_box(97,y0,98.1,y1)
for x,y in((106,22),(124,22),(106,42),(124,42)): # the four great lamps
    lathe('conc',(x,y,0),[(1.25,0),(1.25,.35),(1.0,.45),(.85,1.1),(1.0,1.25),(.5,1.4)],20,(.66,.64,.58)); lathe('green',(x,y,1.35),[(.40,0),(.30,.3),(.18,.6),(.15,2.8),(.26,3.0),(.14,3.2),(.5,3.7)],14,(.34,.46,.42)); lathe('iron',(x,y,5.0),[(.5,0),(.56,.1),(.52,.2)],14,IT); 
    for k in range(6): a=k*pi/3; tube('iron',[(x+.5*cos(a),y+.5*sin(a),5.1),(x+.62*cos(a),y+.62*sin(a),6.1),(x+.1*cos(a),y+.1*sin(a),6.7)],.035,5,IT)
    lathe('iron',(x,y,6.5),[(.66,0),(.4,.3),(.1,.5),(.04,.9),(0,1.0)],14,IT); col_c(x,y,1.2); COL[-1].append(6)
for y,a in((28.4,0),(35.6,0)): # toll booths either side of the way in to the tower
    x=128.6; f=F(x-1.1,y+1.1,0); 
    for q,(px,py,aa) in enumerate(((x-1.1,y-1.1,0),(x+1.1,y-1.1,90),(x+1.1,y+1.1,180),(x-1.1,y+1.1,-90))): g=F(px,py,aa); g.q('green',0,0,2.2,1.1,0,(.42,.54,.50),1.); glass(g,.1,1.1,2.1,2.4,-.02,None); g.box('green',0,2.2,2.4,2.9,-.1,.08,'d',(.42,.54,.50)); g.box('green',0,.12,0,2.4,-.1,.05,'d',(.42,.54,.50)); g.box('green',2.08,2.2,0,2.4,-.1,.05,'d',(.42,.54,.50))
    lathe('green',(x,y,2.9),[(1.75,0),(1.6,.15),(.3,1.1),(.1,1.5),(0,1.9)],4,(.42,.54,.50),pi/4,pi/4+2*pi); col_box(x-1.15,y-1.15,x+1.15,y+1.15)
for x,y,a in((101,17,.8),(101,47,2.4),(129,17,-.8),(129,47,-2.4)): lathe('conc',(x,y,0),[(1.2,0),(1.2,.6),(.95,.7),(.95,1.9),(1.15,2.0),(0,2.0)],16,(.62,.60,.56)); statue(x,y,2.0,a,'conc',(.50,.56,.54),.9); col_c(x,y,1.25); COL[-1].append(5)
for x,y in((102,27),(115,17),(121,47)): brazier(x,y,170)
for x in(112,): candles(x,15.0,1.19,16,.9,28)
candles(105,49.0,1.19,12,.7,26)
for y in(24,40): barricade(99.8,y-3,y+3)
# ================================================================ the quay below the toll square: down a wide ramp that is level enough
ground(111,119,50,54,1.4); 
for x,a in((111,90),(119,-90)): F(x,50 if a>0 else 54,a).box('conc',0,4,0,1.1,-.5,0,'',STN,bev=.05,st=2); col_box(x-.6 if a>0 else x,50,x if a>0 else x+.6,54)
for i in range(18):
    for j in range(12): t=rnd(.5,.72); a,b,c,d=98+i*2,98+(i+1)*2,54+j*2,54+(j+1)*2; quad('gwood',(a,c,0),(b,c,0),(b,d,0),(a,d,0),(t,t*.84,t*.70))
for x0,y0,x1,y1 in((98,54,98,78),(134,78,134,54),(134,78,98,78)): 
    L=hypot(x1-x0,y1-y0); a=math.degrees(math.atan2(y1-y0,x1-x0)); g=F(x0,y0,a); n=round(L/3)
    for i in range(n+1): u=L*i/n; lathe('gwood',g.p(u,-5,0),[(.24,0),(.24,6.1),(.20,6.2),(0,6.2)],10,(.42,.34,.28))
    for i in range(n): p,q=g.p(L*i/n,.9,0),g.p(L*(i+1)/n,.9,0); cable(p,q,.22,.03,8,(.6,.52,.4))
F(98,54,0).q('stone',0,-6,13,0,0,(.4,.44,.44)) if 0 else None
F(111,54,180).q('stone',0,-7,13,0.,0,(.4,.44,.44),2.4) if 0 else None
col_box(95,52,111,54.4); col_box(119,52,137,54.4); col_box(95,54,98.3,80); col_box(133.7,54,137,80); col_box(95,77.7,137,81)
for x,y,a in((104,74,0),(107,75,20),(103,71.6,40),(128,60,10),(130,62.4,0),(127.4,63,60),(116,75.6,0),(129,74,0)):
    for z in range(R.randrange(1,4)): crate(x+rnd(-.1,.1),y+rnd(-.1,.1),1.15,a+rnd(-9,9),z=z*1.12)
for x,y in((101,58),(101.8,59),(124.6,75.8),(125.6,76.2),(131.4,67)): barrel(x,y)
# a harbour crane
cx,cy=121,66
for a in range(4): q=(cx+1.5*cos(a*pi/2+.78),cy+1.5*sin(a*pi/2+.78),0); tube('rust',[q,(cx+.6*cos(a*pi/2+.78),cy+.6*sin(a*pi/2+.78),6)],.11,6,(.50,.40,.34))
for z in(1.5,3.,4.5): r=1.5-.9*z/6; tube('rust',[(cx+r*cos(a*pi/2+.78),cy+r*sin(a*pi/2+.78),z) for a in range(5)],.06,5,(.5,.4,.34))
F(cx-1.4,cy-1.2,0).box('green',0,2.8,6,8.3,-2.4,0,'',(.36,.46,.42),bev=.05); tube('rust',[(cx,cy,7.6),(cx-9,cy+5,13.5)],.16,6,(.5,.4,.34)); tube('rust',[(cx,cy,8.6),(cx-9,cy+5,13.7)],.05,5,(.5,.4,.34)); tube('iron',[(cx-9,cy+5,13.5),(cx-9,cy+5,5.2)],.025,4,IT); crate(cx-9,cy+5,1.5,20,z=3.6); col_box(cx-1.6,cy-1.6,cx+1.6,cy+1.6)
for x,y in((110,60),(127,70),(106,66)): brazier(x,y,150)
candles(115,57,0,10,.6,26)
boat(108,84,13,3.6,z=-4.6); boat(126,85,11,3.,(.30,.16,.14),z=-4.6); boat(90,60,10,3.,z=-4.6)
# ================================================================ the company's hall
ground(131,136,27,37,1.4)
def hallpanel(f,u0,u1,H):
    n=max(1,round((u1-u0)/4)); W=(u1-u0)/n; f.q('conc',u0,0,u1,H,0,(.50,.52,.52),2.6); f.q('dwood',u0,0,u1,1.5,.02,(.38,.27,.22),1.4); f.box('brass',u0,u1,1.5,1.58,0,.06,'b',GOLD); f.box('conc',u0,u1,H-1.1,H-.6,0,.3,'b',STN,bev=.05); f.box('brass',u0,u1,H-.6,H-.5,0,.36,'b',GOLD)
    for i in range(n+1): u=u0+i*W; f.box('conc',max(u0,u-.4),min(u1,u+.4),0,H-1.1,0,.34,'b',STN,bev=.05,st=2)
gate(132,136) if 0 else None
f=F(132,14,-90) if 0 else None
g=F(132,48,-90) # the front of the tower, seen from the square
for u0,u1 in((0,12),(20,36)): pass
fr=F(132,50,-90) 
for u0,u1 in((0,14),(22,36)): fr.q('stone2',u0,0,u1,22,0,(.50,.50,.50),2.8); fr.box('conc',u0,u1,0,1.2,0,.3,'',STN,bev=.06,st=2)
fr.q('stone2',14,6,22,22,0,(.50,.50,.50),2.8); fr.box('brass',13.6,14,0,6,-.2,.34,'',GOLD,bev=.06); fr.box('brass',22,22.4,0,6,-.2,.34,'',GOLD,bev=.06); fr.box('brass',13.4,22.6,6,6.7,-.2,.45,'',GOLD,bev=.08); 
for v in(8.,15.): course(fr,0,36,v)
for u in(2,7,11.5,18,24.5,29,34): 
    fr.box('conc',u-.5+(-.45),u-.5,1.2,21,0,.4,'b',STN,bev=.05,st=2)
    for v in(9.4,16.4): fr.box('glow',u+.2,u+2.0,v,v+4.2,-.02,.02,'b',(.75,.50,.22)); fr.box('iron',u+1.05,u+1.15,v,v+4.2,.02,.08,'b',IT); [fr.box('iron',u+.2,u+2.0,v+k,v+k+.08,.02,.08,'b',IT) for k in(1.4,2.8)]
cornice(fr,-.2,36.2,22,2.); lampL((130.6,22,12),WARM,90,1.2); lampL((130.6,42,12),WARM,90,1.2); lampL((130.6,32,7.6),WARM,60,.8)
col_box(131.9,14,136,28); col_box(131.9,36,136,50)
F(136,28,180).q('conc',0,0,4,6,0,(.5,.5,.5)); F(132,36,0).q('conc',0,0,4,6,0,(.5,.5,.5)); quad('dwood',(132,36,6),(136,36,6),(136,28,6),(132,28,6),(.3,.22,.18))
for i in range(28):
    for j in range(28): a,c=135+i,18+j; quad('gfloor',(a,c,.0),(a+1,c,.0),(a+1,c+1,.0),(a,c+1,.0),uv=np.array([[a,c],[a+1,c],[a+1,c+1],[a,c+1]])/2.)
hallpanel(F(136,46,0),0,27,12.); hallpanel(F(163,18,180),0,27,12.); hallpanel(F(163,46,-90),0,28,12.)
hl=F(136,18,90); 
hl.q('conc',0,0,10,12,0,(.5,.52,.52),2.6); hl.q('conc',18,0,28,12,0,(.5,.52,.52),2.6); hl.q('conc',10,6,18,12,0,(.5,.52,.52),2.6); hl.box('brass',9.6,18.4,6,6.5,0,.2,'b',GOLD)
for a in range(7):
    for b in range(7): x,y=136+a*3.86,18+b*4; quad('conc',(x,y+4,12),(x+3.86,y+4,12),(x+3.86,y,12),(x,y,12),(.36,.36,.36))
for i in range(4): F(141+i*6,46,0).box('conc',-.3,.3,11.2,12,0,28,'d',STN)
for x in(142,150,158):
    for y in(24.,40.): 
        lathe('conc',(x,y,0),[(.95,0),(.95,.4),(.7,.55),(.62,.8),(.56,10.4),(.8,10.9),(.95,11.4),(.95,12)],18,(.44,.46,.46)); lathe('brass',(x,y,.5),[(.74,0),(.74,.1),(.66,.16)],18,GOLD); col_c(x,y,.9); COL[-1].append(6)
# racks of other people's lamps: the only bright place in the city
def rack(f,L,H=6.0):
    for v in np.arange(.5,H,1.1):
        f.box('gwood',0,L,v-.06,v,-.62,0,'',(.42,.32,.26))
        for u in np.arange(.35,L-.1,.52):
            if R.random()<.10: continue
            s=rnd(.8,1.1); p=f.p(u+rnd(-.05,.05),v,-.3); k=rnd(.55,1.15); c=(1.1*k,rnd(.62,.74)*k,rnd(.26,.40)*k) if R.random()<.88 else (.45*k,.85*k,1.0*k)
            lathe('iron',p,[(.11*s,0),(.12*s,.05*s)],8,IT); lathe('glow',p+[0,0,.05*s],[(.085*s,0),(.11*s,.12*s),(.11*s,.22*s),(.05*s,.34*s)],8,c); lathe('iron',p+[0,0,.38*s],[(.11*s,0),(.05*s,.08*s),(0,.14*s)],8,IT)
        for u in np.arange(1.,L,2.4): lampL(f.p(u,v+.35,.55),WARM,13,.4)
    for u in np.linspace(0,L,max(2,round(L/2.6)+1)): f.box('gwood',u-.06,u+.06,0,H+.3,-.64,.02,'',(.40,.30,.24))
    f.box('gwood',0,L,H+.2,H+.34,-.66,.06,'',(.42,.32,.26)); a,b=f.p(0,0,.05),f.p(L,0,-.7); col_box(a[0],a[1],b[0],b[1])
rack(F(138,45.2,0),10); rack(F(151,45.2,0),10); rack(F(148,18.8,180),10); rack(F(161,18.8,180),10)
rack(F(162.2,30,-90),10); rack(F(162.2,44.6,-90),6)
f=F(163,36,-90); lathe('brass',(162.7,33,3.2),[(0,0),(2.4,0),(2.5,.2),(2.3,.35),(1.0,.42),(.9,.6),(0,.62)][::-1],30,GOLD,ax=np.stack([[0,1,0],[0,0,1],[-1,0,0]],1).astype(float)) if 0 else None
for x,y in((146,32),(154,32)): 
    F(x-1.3,y+.8,0).box('dwood',0,2.6,0,1.0,-1.6,0,'',(.42,.28,.22),bev=.05); F(x-1.4,y+.9,0).box('brass',0,2.8,1.0,1.08,-1.8,0,'d',GOLD); col_box(x-1.35,y-.85,x+1.35,y+.85); lampL((x,y,1.8),WARM,24,.3)
    for k in range(3): p=np.array([x-.8+k*.8,y+rnd(-.4,.4),1.08]); lathe('glow',p,[(.09,0),(.12,.13),(.12,.24),(.05,.36)],8,(1.1,.7,.32)); lathe('iron',p+[0,0,.36],[(.11,0),(0,.14)],8,IT)
col_box(135,45.9,166,49); col_box(135,15,166,18.1); col_box(162.8,16,166,48); col_box(135,18,136.1,28); col_box(135,36,136.1,46)
# the outside of the hall
F(166,14,90).q('stone2',0,0,36,22,0,(.42,.42,.42),3.); F(132,14,0).q('stone2',0,-7,34,22,0,(.42,.42,.42),3.); F(166,50,180).q('stone2',0,-7,34,22,0,(.42,.42,.42),3.); lathe('green',(149,32,22),[(17,0),(17,1.4),(14,2.6),(12,8),(9,9),(8,15),(3,17),(1,24),(0,30)],8,(.34,.46,.42),pi/8,pi/8+2*pi)
# ================================================================ the river, and the city with every light out
for i in range(18):
    for j in range(18): a,c=-140+i*26,-200+j*26; quad('water',(a,c,-5.6),(a+26,c,-5.6),(a+26,c+26,-5.6),(a,c+26,-5.6))
R.seed(9); n0=len(P.get('far2',[]))
for i in range(210):
    x,y=rnd(-150,330),rnd(-190,270)
    if -20<y<96 and x>-8: continue
    if x<=6 and -30<y<100 and x>-6: continue
    d=max(abs(x-90)/120,abs(y-34)/90); tower(x,y,rnd(12,24),rnd(12,24),rnd(8,16)+d*rnd(4,26))
P['far']=[(e[0],e[1],e[2],(e[3][0],e[3][1],0. if i%41 else 1.),e[4],e[5]) for i,e in enumerate(P['far'])]
for m in('far','far2'):
    L=P.get(m,[]); print(m,len(L),[type(z).__name__ for z in L[0]] if L else '')
F(-9,80,-90) 
print('FIRES',FIRES)
print('quads',{k:len(v) for k,v in P.items()},sum(map(len,P.values())),'lamps',len(LAMP),'col',len(COL))

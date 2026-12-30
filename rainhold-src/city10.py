# The Halcyon Grand: foyer, a gold house with three tiers of boxes, the stage, the scene dock, the drowned machinery under it, and the roof
import re; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
for n in('ground','crate','barrel'): exec(grab(n),globals())
c9=open('/home/claude/rain/city9.py').read()
for n in('statue','tower'): exec(grab(n,c9),globals())
from math import sin,cos,pi,hypot
rnd=R.uniform; STA=np.load('/home/claude/rain/w/statue.npz'); CELL=36.; PROBE=(14,-2,48,59,2.0); SKY=(.26,.46,.58,1); SKYS=.30
GOLD=(1.05,.76,.36); RED=(.52,.055,.065); CREAM=(.94,.86,.70); DARK=(.20,.15,.13); WARM=(1,.68,.34); IT=(.20,.19,.18)
HC=(40,46); HR=20.  # the horseshoe
def inside(x,y):
    if 20<x<60 and 0<y<20: return True                                  # foyer
    if 36<x<44 and 19<y<28: return True
    if hypot(x-HC[0],y-HC[1])<HR and y<=HC[1] or (20<x<60 and 46<=y<64): return True   # house
    if 22<x<58 and 64<=y<86: return True                                # stage
    if 20<x<60 and 90<y<112: return True                                # dock
    if 36<x<44 and 85<y<91: return True
    if 66<x<104 and 66<y<92: return True                                # understage
    if 57<x<67 and 72<y<78: return True
    if 66<x<106 and 16<y<56: return True                                # roof
    return 82<x<88 and 55<y<67
def area(c,n,w,h,col,e): AREA.append((np.array(c,float),np.array(n,float),w,h,col,e))
def lampL(p,col,e,r=.3): LAMP.append((np.array(p,float),col,e,r))
def floor(x0,x1,y0,y1,m,st=1.,t=(1,1,1),z=0.):
    nx,ny=max(1,round((x1-x0)/st)),max(1,round((y1-y0)/st))
    for i in range(nx):
        for j in range(ny): a,b,c,d=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*j/ny,y0+(y1-y0)*(j+1)/ny; quad(m,(a,c,z),(b,c,z),(b,d,z),(a,d,z),t,uv=np.array([[a,c],[b,c],[b,d],[a,d]])/2.)
def ceil(x0,x1,y0,y1,z,m='conc',t=CREAM,st=4):
    for a in np.arange(x0,x1-.01,st):
        for c in np.arange(y0,y1-.01,st): b,d=min(a+st,x1),min(c+st,y1); quad(m,(a,d,z),(b,d,z),(b,c,z),(a,c,z),t)
def sconce(f,u,v,e=26): # gilt bracket, two globes
    tube('brass',[f.p(u,v-.25,.02),f.p(u,v-.1,.22)],.03,6,GOLD); f.box('brass',u-.10,u+.10,v-.42,v+.08,0,.03,'b',GOLD)
    for s in(-.16,.16): tube('brass',[f.p(u,v-.12,.20),f.p(u+s,v-.05,.24),f.p(u+s,v+.04,.24)],.014,5,GOLD); lathe('glow',f.p(u+s,v+.04,.24),[(.03,0),(.085,.06),(.085,.13),(.03,.19)],9,(1.05,.70,.34))
    lampL(f.p(u,v+.1,.6),WARM,e,.2)
def panel(f,u0,u1,H,wall='cloth',t=RED,dado=1.1,ar=1): # a grand wall: dado, silk, gilt frames, cornice
    n=max(1,round((u1-u0)/3.2)); W=(u1-u0)/n
    f.q('dwood',u0,0,u1,dado,0,(.55,.40,.32),1.2); f.box('brass',u0,u1,dado,dado+.07,0,.05,'b',GOLD); f.box('dwood',u0,u1,0,.22,0,.05,'b',(.4,.3,.25)); f.q(wall,u0,dado,u1,H-.9,0,t,1.6); f.box('conc',u0,u1,H-.9,H-.55,0,.16,'b',CREAM,bev=.04); f.box('brass',u0,u1,H-.55,H-.42,0,.30,'b',GOLD); f.box('conc',u0,u1,H-.42,H,0,.42,'b',CREAM,bev=.06)
    for i in range(n+1): u=u0+i*W; a,b=max(u0,u-.22),min(u1,u+.22); f.box('conc',a,b,0,H-.9,0,.14,'b',CREAM,bev=.03,st=1.5); f.box('brass',a-.02,b+.02,H-1.25,H-.98,0,.20,'b',GOLD); f.box('brass',a-.02,b+.02,.05,.25,0,.18,'b',GOLD)
    for i in range(n):
        a,b=u0+i*W+.5,u0+(i+1)*W-.5
        for p,q,r,s in((a,b,dado+.35,dado+.40),(a,b,H-1.5,H-1.45),(a,a+.05,dado+.35,H-1.45),(b-.05,b,dado+.35,H-1.45)): f.box('brass',p,q,r,s,0,.03,'b',GOLD)
        if ar and i%ar==0: sconce(f,(a+b)/2,2.6)
def column(x,y,h,r=.46,m='conc',t=CREAM):
    lathe('stone2',(x,y,0),[(r*1.7,0),(r*1.7,.28),(r*1.35,.34)],20,(.6,.58,.55)); n=18
    for k in range(n): # fluted
        a0,a1=2*pi*k/n,2*pi*(k+1)/n; am=(a0+a1)/2; p=lambda a,q,z:(x+q*cos(a),y+q*sin(a),z); g=r*.90
        for u,v,ru,rv in((a0,am,r,g),(am,a1,g,r)): quad(m,p(u,ru*1.06,.34),p(v,rv*1.06,.34),p(v,rv*.9,h-.7),p(u,ru*.9,h-.7),t)
    lathe('brass',(x,y,.30),[(r*1.32,0),(r*1.34,.10),(r*1.12,.2)],18,GOLD); lathe('brass',(x,y,h-.75),[(r*.92,0),(r*1.05,.12),(r*1.0,.2),(r*1.5,.62),(r*1.62,.75)],18,GOLD); col_c(x,y,r*1.55); COL[-1].append(5)
def chandelier(x,y,z,s=1.,e=300,chain=6):
    tube('brass',[(x,y,z+1.5*s),(x,y,z+chain)],.04*s,6,GOLD); lathe('brass',(x,y,z-.9*s),[(0,0),(.16*s,.1*s),(.10*s,.4*s),(.24*s,.8*s),(.12*s,1.2*s),(.20*s,1.9*s),(.05*s,2.4*s)],14,GOLD)
    for r,h,n in((1.9,0,18),(1.35,.62,12),(.8,1.2,8)):
        lathe('brass',(x,y,z+h*s),[(r*s-.05,-.04),(r*s+.05,-.03),(r*s+.05,.03),(r*s-.05,.04)],30,GOLD)
        for k in range(n):
            a=2*pi*k/n; p=np.array([x+r*s*cos(a),y+r*s*sin(a),z+h*s]); lathe('brass',p,[(.02,0),(.07*s,.06*s),(.05*s,.1*s)],6,GOLD); lathe('glow',p+[0,0,.1*s],[(.045*s,0),(.06*s,.09*s),(.0,.26*s)],7,(1.15,.80,.42)); lathe('conc',p-[0,0,.34*s],[(0,0),(.045*s,.1*s),(.02*s,.28*s)],5,(1.5,1.6,1.7))
            if k%3==0: tube('brass',[(x+.16*s*cos(a),y+.16*s*sin(a),z+h*s+.3*s),(x+r*.6*s*cos(a),y+r*.6*s*sin(a),z+h*s-.12*s),tuple(p)],.022*s,5,GOLD)
    for a in(0,2.1,4.2): lampL((x+1.4*s*cos(a),y+1.4*s*sin(a),z-.3*s),WARM,e/3,1.)
def drape(p,q,z0,z1,folds=9,d=.22,t=RED,m='cloth',tie=None): # a hanging curtain from p to q
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); u=(q-p)/L; w=np.array([u[1],-u[0]]); n=folds*6; rows=8; SG[0]+=1; sg=SG[0]
    def P_(i,j):
        s=i/n; v=j/rows; z=z0+(z1-z0)*v; g=1.
        if tie is not None: k=math.exp(-((z-tie[0])/1.5)**2)*.62; s=s*(1-k)+tie[1]*k
        a=s*L; ww=d*sin(i/n*folds*2*pi)*(1-.45*v)+.05*sin(i*1.7+j); return np.array([*(p+u*a+w*ww),z])
    for i in range(n):
        for j in range(rows):
            f=[P_(i,j),P_(i+1,j),P_(i+1,j+1),P_(i,j+1)]; nn=nrm(f); quad(m,*f,t,n=np.tile(nn,(4,1)),sg=sg,uv=np.array([[i*.1,j*.4],[i*.1+.1,j*.4],[i*.1+.1,j*.4+.4],[i*.1,j*.4+.4]]))
            quad(m,*f[::-1],tuple(c*.6 for c in t))
def seat(f,u): # a velvet stall seat
    f.box('cloth',u+.05,u+.55,.40,.50,-.50,0,'',RED,bev=.03,st=.6); f.box('cloth',u+.03,u+.57,.50,1.02,-.60,-.50,'',RED,bev=.04,st=.6); f.box('dwood',u-.02,u+.04,0,.66,-.55,-.02,'d',(.4,.28,.22)); f.box('brass',u+.03,u+.57,1.02,1.05,-.61,-.49,'d',GOLD)
# ================================================================ the foyer
floor(20,60,0,20,'gfloor',1.); 
panel(F(20,20,0),0,16,9.); panel(F(20,20,0),24,40,9.); panel(F(60,0,180),0,40,9.); panel(F(20,0,90),0,20,9.); panel(F(60,20,-90),0,20,9.)
ceil(20,60,0,20,9.)
for i in range(5): F(20+i*8,20,0).box('conc',3.6,4.4,8.5,9.,-0.,20,'d',CREAM,bev=.05)
for x in(27,34,46,53):
    for y in(5.,15.): column(x,y,8.5)
chandelier(40,10,5.9,1.15,520,3); chandelier(27,10,6.2,.7,200,3); chandelier(53,10,6.2,.7,200,3)
f=F(36,20,0); f.box('brass',-.5,0,0,6.,-.2,.32,'',GOLD,bev=.06); f.box('brass',8,8.5,0,6.,-.2,.32,'',GOLD,bev=.06); f.box('brass',-.7,8.7,5.6,6.4,-.2,.45,'',GOLD,bev=.08); f.q('cloth',0,6.4,8,8.1,0,RED)
drape((36.0,20.4),(37.6,20.4),0,5.7,4,.14); drape((42.4,20.4),(44,20.4),0,5.7,4,.14)
for x,s in((24,1),(56,-1)): # box office
    g=F(x-1.6,3.4,0) ; g.box('dwood',0,3.2,0,1.15,-1.,0,'',(.6,.42,.34),bev=.04,st=1.2); g.box('brass',-.05,3.25,1.15,1.22,-1.05,.05,'d',GOLD); [g.box('brass',u,u+.03,1.22,2.5,-.03,0,'',GOLD) for u in np.arange(.1,3.2,.22)]; g.box('dwood',0,3.2,2.5,2.9,-1.,.06,'d',(.5,.36,.3)); lampL(g.p(1.6,2.,-.5),WARM,40); col_box(x-1.7,3.3,x+1.7,4.5)
col_box(18,18.9+1,36,24); col_box(44,19.9,62,24); col_box(18,-3,62,.1); col_box(17,-3,20.1,21); col_box(59.9,-3,63,21)
# passage into the house
floor(36,44,20,28,'gfloor',1.); 
for a,x,y in((90,36,20),(-90,44,28)): F(x,y,a).q('cloth',0,0,8,5.6,0,RED); sconce(F(x,y,a),2.6,2.6,34); 
ceil(36,44,20,28,5.6,'dwood',(.5,.36,.3)); col_box(33.5,20,36,28); col_box(44,20,46.5,28)
# ================================================================ the house
floor(20,60,26,64,'dwood',1.,(.70,.50,.42))
def ring(m,pr,t,z,n=40,a0=pi,a1=2*pi,r=HR): lathe(m,(*HC,z),[(r+q,h) for q,h in pr][::-1],n,t,a0,a1)
GAP=.205
for a0,a1 in((pi,1.5*pi-GAP),(1.5*pi+GAP,2*pi)):
    ring('dwood',[(0,0),(0,1.2)],(.5,.36,.30),0,20,a0,a1); ring('brass',[(0,1.2),(-.06,1.22),(-.06,1.3),(0,1.32)],GOLD,0,20,a0,a1); ring('cloth',[(0,1.3),(0,4.0)],RED,0,20,a0,a1)
for tz in(3.9,7.5,11.1): # three tiers of boxes
    ring('conc',[(-1.9,-.25),(-2.15,-.05),(-2.15,.18),(-2.28,.28),(-2.28,.86),(-2.12,.95)],CREAM,tz,48); ring('brass',[(-2.17,-.02),(-2.22,.02),(-2.22,.10),(-2.17,.14)],GOLD,tz,48); ring('brass',[(-2.12,.92),(-2.34,.94),(-2.34,1.04),(-2.05,1.06)],GOLD,tz,48)
    lathe('conc',(*HC,tz-.25),[(HR-1.9,0),(HR,0)][::-1],40,CREAM,pi,2*pi); lathe('cloth',(*HC,tz),[(HR-2.0,0),(HR,0)],40,(.4,.05,.06),pi,2*pi); ring('cloth',[(0,0),(0,3.4)],(.44,.05,.06),tz,40)
    for k in range(17):
        a=pi+pi*(k+.0)/16; p=lambda r,z:(HC[0]+r*cos(a),HC[1]+r*sin(a),z); q=np.array(p(HR-2.05,tz+1.05)); tube('brass',[q,q+[0,0,2.35]],.05,8,GOLD); lathe('brass',q+[0,0,2.1],[(.05,0),(.14,.16),(.16,.25)],8,GOLD)
        c,s=cos(a),sin(a); quad('cloth',p(HR-1.95,tz+.2),p(HR,tz+.2),p(HR,tz+3.3),p(HR-1.2,tz+3.3),RED); quad('cloth',p(HR-1.2,tz+3.3),p(HR,tz+3.3),p(HR,tz+.2),p(HR-1.95,tz+.2),RED)
        if k<16:
            b=a+pi/32; g=np.array([HC[0]+(HR-2.42)*cos(b),HC[1]+(HR-2.42)*sin(b),tz+.52]); lathe('brass',g,[(.03,-.12),(.10,-.02),(.05,.04)],8,GOLD); lathe('glow',g,[(.03,.03),(.095,.11),(.095,.19),(.03,.27)],9,(1.1,.74,.38)); lampL(g-np.array([cos(b)*.35,sin(b)*.35,-.1]),WARM,22,.15)
            if k%2==0 or tz<4: h=np.array([HC[0]+(HR-.35)*cos(b),HC[1]+(HR-.35)*sin(b),tz+2.2]); lampL(h,WARM,20,.3)
            for z_ in(0,): # swag over every box
                for m_ in range(6): u0,u1=a+pi/16*m_/6,a+pi/16*(m_+1)/6; sg=lambda u:tz+3.35-.55*sin((u-a)/(pi/16)*pi)*1.; e=lambda u,z:(HC[0]+(HR-2.06)*cos(u),HC[1]+(HR-2.06)*sin(u),z); quad('cloth',e(u1,sg(u1)),e(u0,sg(u0)),e(u0,tz+3.5),e(u1,tz+3.5),RED)
ring('cloth',[(0,0),(0,1.9)],RED,14.4,48); ring('conc',[(0,1.2),(-1.8,1.3)],CREAM,14.4,48)
ring('conc',[(-1.8,0),(-2.2,.3),(-2.2,.7),(-1.2,1.3)],CREAM,14.5,48); ring('brass',[(-2.2,.3),(-2.28,.34),(-2.28,.5),(-2.2,.54)],GOLD,14.5,48)
# dome
for r0,r1,z0,z1,m,t in((19.5,16.5,15.6,17.6,'conc',CREAM),(16.5,16.2,17.6,17.9,'brass',GOLD),(16.2,11.5,17.9,20.4,'conc',(.44,.58,.66)),(11.5,11.2,20.4,20.6,'brass',GOLD),(11.2,3.2,20.6,22.4,'conc',CREAM),(3.2,.1,22.4,22.6,'brass',GOLD)): lathe(m,(40,47,0),[(r1,z1),(r0,z0)],48,t)
for k in range(16): a=2*pi*k/16; tube('brass',[(40+r*cos(a),47+r*sin(a),z-.06) for r,z in((19.4,15.7),(16.4,17.65),(13.8,19.3),(11.3,20.5),(7,21.5),(3.2,22.35))],.07,5,GOLD)
for k in range(48): # flat ceiling between the dome and the arch
    a,b=2*pi*k/48,2*pi*(k+1)/48; c=lambda t,r:(40+r*cos(t),47+r*sin(t))
    def out(t): r=min((20.2/abs(cos(t))) if abs(cos(t))>1e-6 else 99,(17/sin(t)) if sin(t)>1e-6 else (22/max(1e-6,-sin(t)))); return c(t,max(19.5,r))
    p,q,u,v=c(a,19.5),c(b,19.5),out(b),out(a); quad('conc',(*v,16.4),(*u,16.4),(*q,15.7),(*p,15.7),CREAM)
quad('conc',(19.8,64.4,16.3),(27.5,64.4,16.3),(19.8,55.5,16.3),(19.8,55.5,16.3),CREAM); quad('conc',(52.5,64.4,16.3),(60.2,64.4,16.3),(60.2,55.5,16.3),(60.2,55.5,16.3),CREAM)
for x0,x1 in((20,22.5),(57.5,60)): F(x0,46.5,0).box('conc',0,x1-x0,3.55,16.2,0,.6,'',CREAM,bev=.05); F(x0,46.6,0).box('conc',0,x1-x0,3.55,16.2,-.1,-.08,'',CREAM) if 0 else None
chandelier(40,45,12.6,2.5,1900,9)
for x,a in((20,90),(60,-90)): # side walls up to the stage: three stage boxes one above another
    f=F(x,46 if a>0 else 64,a); f.q('dwood',0,0,18,1.2,0,(.5,.36,.3)); f.q('cloth',0,1.2,18,16.4,0,RED,1.6); f.box('brass',0,18,1.2,1.32,0,.06,'b',GOLD); 
    for u in(0.2,6,12,17.4): f.box('conc',u,u+.5,0,15.6,0,.25,'b',CREAM,bev=.05); f.box('brass',u-.05,u+.55,14.9,15.4,0,.34,'b',GOLD)
    f.box('conc',0,18,15.6,16.4,0,.5,'b',CREAM,bev=.1)
    for u in(3.3,9.2,15): sconce(f,u,2.7,34)
    for tz in(3.9,7.5,11.1):
        for u in(1.,6.8,12.7): f.box('conc',u,u+4.6,tz-.1,tz+.95,0,1.3,'',CREAM,bev=.08); f.box('brass',u-.04,u+4.64,tz+.95,tz+1.05,-0,1.36,'',GOLD); f.box('brass',u+.4,u+4.2,tz+.25,tz+.65,1.3,1.34,'b',GOLD); lampL(f.p(u+2.3,tz+1.9,.7),WARM,16)
for s in(-1,1): # the stalls: rows either side of a wide open middle
    for r in range(7):
        y=49.5+r*1.5-(0); 
        for i in range(4): 
            if R.random()<.10: continue
            seat(F(40+s*(13.6)+(-1.2),y,180) if 0 else F(40+s*14.9-1.3+0,y,180).sub(-.64*(i+1)+0),0)
    col_box(40+s*14.9-1.35,48.7,40+s*14.9+1.3,59.4)
for k in range(28): a=pi+pi*(k+.5)/28; (abs(a-1.5*pi)>GAP+.03) and col_c(HC[0]+(HR+.85)*cos(a),HC[1]+(HR+.85)*sin(a),1.3)
col_box(16,46,20.1,66); col_box(59.9,46,64,66)
# ================================================================ the arch and the stage
f=F(20,64,0)
for u0,u1 in((0,6.5),(33.5,40)): f.box('conc',u0,u1,0,16.4,-1.6,0,'b',CREAM,bev=.08); f.box('brass',u0+.5,u1-.5,.6,.8,0,.08,'b',GOLD); f.box('cloth',u0+.9,u1-.9,1.2,13.6,0,.03,'b',RED,st=1.6)
for u in(6.0,33.2): f.box('brass',u,u+.8,0,12.4,-1.7,.45,'',GOLD,bev=.12); 
f.box('brass',6,34,12.0,13.0,-1.7,.55,'',GOLD,bev=.16); f.box('conc',6.5,33.5,13.0,16.4,-1.6,0,'b',CREAM); statue(40,63.4,12.9,0,'brass',GOLD,.72)
for u in(4.,36.): column(20+u,62.9,11.6,.55,'brass',GOLD)
drape((26.8,65.6),(32.6,65.6),.02,12.,9,.26,RED,'cloth',(2.6,.12)); drape((47.4,65.6),(53.2,65.6),.02,12.,9,.26,RED,'cloth',(2.6,.88))
for i in range(6): # the valance, in swags
    x0=26.8+i*4.4; n=14
    for j in range(n): a,b=j/n,(j+1)/n; g=lambda t:10.6-1.5*sin(t*pi); w=lambda t:.18*sin(t*pi*7); quad('cloth',(x0+a*4.4,65.2+w(a),g(a)),(x0+b*4.4,65.2+w(b),g(b)),(x0+b*4.4,65.2,12.1),(x0+a*4.4,65.2,12.1),RED); quad('brass',(x0+a*4.4,65.18+w(a),g(a)-.16),(x0+b*4.4,65.18+w(b),g(b)-.16),(x0+b*4.4,65.18+w(b),g(b)),(x0+a*4.4,65.18+w(a),g(a)),GOLD)
floor(22,58,64,86,'gwood',1.,(.92,.74,.58)); 
for i in range(19): # footlights
    x=27.4+i*1.4; lathe('brass',(x,64.15,0),[(.16,0),(.18,.10),(.12,.14)],8,GOLD,-pi,0) if 0 else lathe('brass',(x,64.1,-.02),[(.15,0),(.15,.06),(.1,.08)],8,GOLD); lathe('glow',(x,64.1,.05),[(.08,0),(.05,.06),(0,.08)],7,(1.1,.8,.45))
    if i%2==0: lampL((x,64.6,.45),WARM,20,.12)
# painted flats: a street that is not there
def flat(x0,x1,y,h,k,z=0):
    e=np.array([[x0,y,z],[x1,y,z],[x1,y,h],[x0,y,h]],float); raw('far',e,np.array([[0,0],[x1-x0,0],[x1-x0,h],[0,h]])/1.1,np.tile(nrm(e),(4,1)),(R.random(),R.random(),1),0); quad('gwood',(x1,y+.06,z),(x0,y+.06,z),(x0,y+.06,h),(x1,y+.06,h),(.6,.5,.4)); quad('gwood',(x1,y,z),(x1,y+.06,z),(x1,y+.06,h),(x1,y,h),(.6,.5,.4)); quad('gwood',(x0,y+.06,z),(x0,y,z),(x0,y,h),(x0,y+.06,h),(.6,.5,.4))
for x0,x1,y,h in((23,27.5,76,8.2),(52.5,57,76,7.6),(24,29.5,81,10),(50.5,56,81,9.4),(26,31,85,7),(31,35.5,85.3,9.2),(44.5,49,85.3,8.4),(49,54,85,10.5)): flat(x0,x1,y,h,0); col_box(x0,y-.1,x1,y+.25)
lathe('glow',(47,84.6,8.6),[(0,-1.),(.7,-.72),(1.,0),(.7,.72),(0,1.)],22,(.95,1.0,1.05)); lampL((47,83,8.4),(.72,.86,1.),240,.8)
for x in(26,33.3,40,46.6,54): # house lamps on a bar, pointing down
    tube('iron',[(x,68,12.6),(x,68,11.9)],.05,6,IT); lathe('iron',(x,68.2,11.2),[(.34,0),(.30,.5),(.16,.7)],12,IT); lathe('glow',(x,68.2,11.19),[(0,0),(.29,.01)][::-1],12,(1.2,1.0,.7)); area((x,68.2,11.),(0,.25,-1),1.2,1.2,(1,.82,.58),300)
tube('iron',[(22,68,12.6),(58,68,12.6)],.06,8,IT)
for y in(72,77,82): tube('iron',[(22,y,13),(58,y,13)],.05,6,IT); drape((24,y+.3),(56,y+.3),9.8,13.,24,.16,(.10,.02,.03))
for x,a in((22,90),(58,-90)): F(x,64 if a>0 else 86,a).q('fbrick',0,0,22,15,0,(.42,.36,.33))
F(22,86,0).q('fbrick',0,0,14,15,0,(.42,.36,.33)); F(22,86,0).q('fbrick',22,0,36,15,0,(.42,.36,.33)); F(22,86,0).q('fbrick',14,5,22,15,0,(.42,.36,.33)); ceil(22,58,64,86,15.,'dwood',(.18,.14,.12))
for y0,y1 in((64,72),(78,86)): col_box(57.9,y0,60,y1)
col_box(20,64,22.1,88); col_box(22,85.9,36,90.1); col_box(44,85.9,60,90.1); col_box(20,63.6,26.7,65.9); col_box(53.3,63.6,60,65.9)
# ================================================================ the scene dock
floor(20,60,86,112,'gwood',1.,(.66,.55,.46)); floor(36,44,86,90,'gwood',1.,(.66,.55,.46)) if 0 else None
for a,x,y,L in((0,20,112,40),(90,20,90,22),(-90,60,112,22),): F(x,y,a).q('fbrick',0,0,L,11,0,(.56,.48,.43)); 
f=F(60,90,180); f.q('fbrick',0,0,16,11,0,(.56,.48,.43)); f.q('fbrick',24,0,40,11,0,(.56,.48,.43)); f.q('fbrick',16,5,24,11,0,(.56,.48,.43)); ceil(20,60,90,112,11,'corr',(.30,.30,.30)); ceil(36,44,86,90,5,'dwood',(.4,.3,.25))
for x,a in((36,90),(44,-90)): F(x,86 if a>0 else 90,a).q('fbrick',0,0,4,5,0,(.5,.42,.38))
for i in range(5): F(20,92+i*4.6,0).box('iron',0,40,9.6,10.,-.12,.12,'d',IT)
def leaning(x,y,w,h,back=1): # scenery stacked against a wall
    quad('far',(x,y,0),(x+w,y,0),(x+w,y+.9,h),(x,y+.9,h),(R.random(),R.random(),1),uv=np.array([[0,0],[w,0],[w,h],[0,h]])/1.1)
for x,w,h in((21,4,6),(25.4,3.4,5),(50,4.6,6.4),(55,4,5.4)): leaning(x,110.6,w,h)
col_box(20,110.4,29,112); col_box(49.8,110.4,60,112)
for x,y in((24,94),(56,94),(24,106),(56,105)): 
    for k in range(3): crate(x+rnd(-1,1),y+rnd(-1,1),rnd(.8,1.2),rnd(0,90))
for x,y,a in((31,107,.6),(50,98,2.6),(28,99,1.2)): statue(x,y,.25,a,'conc',(.80,.74,.62),.62); lathe('gwood',(x,y,0),[(.9,0),(.9,.25),(0,.25)],12,(.6,.5,.4)); col_c(x,y,1.05)
for x,y,e in((30,96,90),(50,104,90),(40,101,120),(25,103,60),(56,99,60)): tube('iron',[(x,y,10),(x,y,6.4)],.015,4,IT); lathe('iron',(x,y,6.),[(.42,0),(.10,.35),(.05,.45)],12,(.16,.28,.26)); lathe('glow',(x,y,5.92),[(0,0),(.12,.06),(.10,.14)],8,(1.1,.72,.36)); lampL((x,y,5.6),WARM,e*2.4,.3)
for i in range(14): tube('gwood',[(21+i*.35,91.0,9.6),(21+i*.35,90.5,1.2)],.018,5,(.8,.7,.5)) # fly ropes
col_box(17,88,20.1,115); col_box(59.9,88,63,115); col_box(17,111.9,63,115)
# ================================================================ under the stage: the machinery, up to its ankles
for i in range(10):
    for j in range(7): a,b,c,d=66+i*3.8,66+(i+1)*3.8,66+j*26/7,66+(j+1)*26/7; quad('water',(a,c,.02),(b,c,.02),(b,d,.02),(a,d,.02))
floor(58,66,72,78,'grate',1.,(.6,.55,.5),.03)
for a,x,y,L,gp in((0,66,92,38,None),(180,104,66,38,(16,22)),(90,66,66,26,(6,12)),(-90,104,92,26,None)):
    f=F(x,y,a)
    for u0,u1 in(((0,L),) if gp is None else((0,gp[0]),(gp[1],L))): f.q('stone',u0,0,u1,6.4,0,(.46,.50,.48),2.4)
    if gp: f.q('stone',gp[0],3.9,gp[1],6.4,0,(.46,.50,.48),2.4)
for a,x,y in((180,66,72),(0,58,78)): F(x,y,a).q('stone',0,0,8,3.9,0,(.4,.44,.42))
ceil(58,66,72,78,3.9,'dwood',(.3,.25,.22)); ceil(66,104,66,92,6.4,'gwood',(.34,.28,.24)); col_box(57.8,69,66,72.05); col_box(57.8,77.95,66,81)
for x in np.arange(70,104,5.6):
    for y in(71,79,87): f=F(x-.2,y+.2,0); f.box('gwood',0,.4,0,6.2,-.4,0,'',(.5,.42,.36),st=1.5); col_c(x,y,.42)
    F(x-.18,92,0).box('gwood',0,.36,5.8,6.3,0,26,'d',(.42,.35,.30),st=2)
def wheel(x,y,z,r,w,ax='y',teeth=22,t=(.60,.44,.30)):
    A=np.stack([[1,0,0],[0,0,1],[0,-1,0]],1).astype(float) if ax=='y' else np.stack([[0,1,0],[0,0,1],[1,0,0]],1).astype(float); c=np.array([x,y,z],float)
    lathe('rust',c,[(r-.35,0),(r,0),(r,w),(r-.35,w),(r-.35,0)],36,t,ax=A); lathe('rust',c,[(.1,-.1),(.34,-.1),(.34,w+.1),(.1,w+.1)],14,t,ax=A)
    for k in range(6): a=k*pi/3; tube('rust',[c+A@np.array([.3*cos(a),.3*sin(a),w/2]),c+A@np.array([(r-.2)*cos(a),(r-.2)*sin(a),w/2])],.09,6,t)
    for k in range(teeth): a=2*pi*k/teeth; p=c+A@np.array([(r+.09)*cos(a),(r+.09)*sin(a),w/2]); tube('rust',[p-A@np.array([0,0,w/2]),p+A@np.array([0,0,w/2])],.10,5,t)
for x,y,z,r in((74,91.2,2.6,2.4),(79.2,91.2,3.4,1.9),(92,91.2,2.4,2.6),(98,91.2,3.6,1.8),(70,67.2,2.8,2.2),(98,67.2,2.8,2.4)): wheel(x,y,z,r,.35)
for x0,x1 in((68,102),): tube('rust',[(x0,90.4,3.2),(x1,90.4,3.2)],.12,10,(.5,.4,.34)); tube('rust',[(x0,67.9,2.9),(82,67.9,2.9)],.12,10,(.5,.4,.34))
for x,y in((85,79),(76.5,75),(94.5,83)): # capstans
    lathe('gwood',(x,y,0),[(1.3,0),(1.3,.25),(.6,.4),(.5,1.5),(.75,1.7),(.75,1.95),(0,1.95)],16,(.66,.52,.42)); [tube('gwood',[(x,y,1.8),(x+1.9*cos(k*pi/2+.4),y+1.9*sin(k*pi/2+.4),1.8)],.07,7,(.7,.56,.44)) for k in range(4)]; col_c(x,y,1.35)
for x,y,e in((72,75,1),(80,83,1),(89,72,1),(97,79,1),(85,86.5,1),(101,88,1),(69,88,1)): lantern((x,y,3.8),1.2,(.62,1.,.80) if (x+y)%2 else WARM,130); tube('iron',[(x,y,4.5),(x,y,6.2)],.02,4,IT)
col_box(63,63,82,66.1); col_box(88,63,107,66.1); col_box(103.9,63,107,95); col_box(63,91.9,107,95); col_box(63,65,66.1,72); col_box(63,78,66.1,95)
# stair passage up to the roof (dark, and wet)
floor(82,88,56,66,'grate',1.,(.6,.55,.5)); 
for a,x,y in((90,82,56),(-90,88,66)): F(x,y,a).q('stone',0,0,10,4.2,0,(.42,.45,.45))
ceil(82,88,56,66,4.2,'stone',(.3,.3,.3)); lantern((85,61,3.),1.,WARM,60); col_box(79.6,56,82,66); col_box(88,56,90.4,66)
# ================================================================ the roof
ground(64,108,14,56,1.4,'groof')
def parapet(x0,y0,x1,y1):
    L=hypot(x1-x0,y1-y0); a=math.degrees(math.atan2(y1-y0,x1-x0)); f=F(x0,y0,a); f.box('conc',0,L,0,.9,-.4,.0,'',(.62,.60,.56),bev=.05,st=2); f.box('conc',-.05,L+.05,.9,1.06,-.5,.1,'',(.7,.68,.63),bev=.05,st=2)
parapet(66,16.4,106,16.4); parapet(106,16,106,56); parapet(66,56,66,16) 
F(66,56,0).q('fbrick',0,0,16,5.4,0,(.5,.44,.4)); F(66,56,0).q('fbrick',22,0,40,5.4,0,(.5,.44,.4)); F(66,56,0).q('fbrick',16,4.2,22,5.4,0,(.5,.44,.4)); F(66,56,0).box('conc',-.1,40.1,5.4,5.8,0,.3,'',(.62,.6,.56))
col_box(62,12,110,16.6); col_box(105.8,12,110,58); col_box(62,12,66.4,58); col_box(62,55.9,82,58); col_box(88,55.9,110,58)
for x,y,a in((69.5,19.5,.6),(102.5,19.5,-.6),(102.5,52,-2.4),(69.5,52,2.4)): lathe('conc',(x,y,0),[(1.3,0),(1.3,.5),(1.0,.6),(1.0,1.5),(1.2,1.6),(0,1.6)],16,(.60,.60,.58)); statue(x,y,1.6,a,'conc',(.52,.60,.58),.9); col_c(x,y,1.35); COL[-1].append(5)
def skylight(x,y,w,d): 
    f=F(x-w/2,y-d/2,0); g=F(x+w/2,y+d/2,180); 
    for q in(f,g): q.box('iron',0,w,0,.7,-.08,0,'b',IT); quad('glow',q.p(0,.7,0),q.p(w,.7,0),q.p(w,1.9,-d/2),q.p(0,1.9,-d/2),(.62,.40,.18)); [tube('iron',[q.p(u,.72,.02),q.p(u,1.92,-d/2)],.035,5,IT) for u in np.linspace(0,w,8)]; tube('iron',[q.p(0,1.3,-d/4),q.p(w,1.3,-d/4)],.03,5,IT)
    for a,x_ in((90,x+w/2),(-90,x-w/2)): h=F(x_,y-d/2 if a>0 else y+d/2,a); h.box('iron',0,d,0,.7,-.08,0,'b',IT); quad('glow',h.p(0,.7,0),h.p(d,.7,0),h.p(d/2,1.9,0),h.p(d/2,1.9,0),(.62,.40,.18))
    for s in(-1,1): lampL((x+s*w*.3,y-d/2-1.2,1.4),WARM,70,.6); lampL((x+s*w*.3,y+d/2+1.2,1.4),WARM,70,.6)
    col_box(x-w/2,y-d/2,x+w/2,y+d/2)
skylight(77,28,7,4.4); skylight(95,28,7,4.4); skylight(77,46,7,4.4); skylight(95,46,7,4.4)
for x,y in((86,20),(70,36.5),(102,36.5),(86,52.5)): post(x,y,3.4,e=110)
lathe('green',(40,47,16.8),[(20.8,0),(20.8,1.2),(19,3.2),(14,5.8),(7,7.4),(2,7.9),(2,9.4),(1.2,10.8),(.2,13)],40,(.55,.75,.68)); F(20,20,0) # the dome from outside
f=F(61.6,-2,90); f.q('fbrick',0,0,68,16.4,0,(.50,.44,.40)); f.box('conc',0,68,16.2,16.9,0,.4,'',(.60,.58,.54)); f.box('conc',0,68,5.8,6.1,0,.12,'',(.60,.58,.54))
for i in range(9): f.box('conc',19+i*5.6,19.7+i*5.6,0,16.2,0,.22,'',(.60,.58,.54),st=2)
quad('conc',(20,46,16.6),(61.6,46,16.6),(61.6,66,16.6),(20,66,16.6),(.3,.3,.3)); quad('conc',(20,-2,9.4),(61.6,-2,9.4),(61.6,26,9.4),(20,26,9.4),(.3,.3,.3))
lathe('fbrick',(40,46,0),[(21.4,0),(21.4,16.8)],40,(.5,.44,.4),pi,2*pi)
for i in range(8): glass(F(61.62,17.6+2.9+i*5.6,90),0,3.,7.4,12.4,.03,.95)
quad('groof',(16,-4,16.7),(62,-4,16.7),(62,66,16.7),(16,66,16.7)) if 0 else None
R.seed(5)
for i in range(150):
    x,y=rnd(-120,260),rnd(-150,230)
    if -4<x<128 and -14<y<130: continue
    d=max(abs(x-64)/70,abs(y-56)/70); tower(x,y,rnd(10,20),rnd(10,20),rnd(8,16)+d*rnd(4,24))
print('quads',{k:len(v) for k,v in P.items()},sum(map(len,P.values())),'lamps',len(LAMP),'col',len(COL))

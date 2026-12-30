# Nine Calders: the same square nine times, each as she lost it. And one more overhead, upside down
import re; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
A1=((.62,.15,.11),(.86,.80,.68))
for n in('ground','crate','barrel','stall','bench'): exec(grab(n),globals())
c8=open('/home/claude/rain/city8.py').read()
for n in('slab','heave','fulg'): exec(grab(n,c8),globals())
from math import sin,cos,pi,hypot
rnd=R.uniform; SN=(1.35,1.46,1.72); IT=(.17,.22,.22); TEAL=(.32,.86,1.); FG=np.load('/home/claude/rain/w/fulg.npz'); STA=np.load('/home/claude/rain/w/statue.npz')
CELL=40.; PROBE=(16,-8,64,64,2.0); SKY=(.24,.42,.54,1); SKYS=.32
HX,HY=14,13; CX=(40,80,120); CY=(19,57,95)
C={1:(40,19),2:(80,19),3:(120,19),4:(120,57),5:(80,57),6:(40,57),7:(40,95),8:(80,95),9:(120,95)}
def inside(x,y):
    for cx,cy in C.values():
        if abs(x-cx)<HX+1 and abs(y-cy)<HY+1: return True
        if abs(x-cx)<4 and cy+HY<=y<=cy+HY+12 and cy<90: return True
        if abs(y-cy)<4 and cx+HX<=x<=cx+HX+12 and cx<110: return True
    return abs(x-40)<4 and -7<y<7
def area(c,n,w,h,col,e): AREA.append((np.array(c,float),np.array(n,float),w,h,col,e))
def mark(): return {k:len(v) for k,v in P.items()},len(LAMP),len(AREA)
def fate(mk,f,lamp=None): # what happened to everything built since the mark
    n0,l0,a0=mk
    for m in list(P):
        L=P[m]; k=n0.get(m,0); new=[]
        for e in L[k:]:
            r=f(m,e)
            if r is not None: new.append(r)
        P[m]=L[:k]
        for e in new: P.setdefault(e[6] if len(e)>6 else m,[]).append(e[:6])
    if lamp is not None: LAMP[l0:]=[x for x in(lamp(l) for l in LAMP[l0:]) if x is not None]; AREA[a0:]=[]
def tint(e,k): t=np.asarray(e[3],float); return(e[0],e[1],e[2],tuple(np.clip(t*np.array(k),0,2)) if t.ndim==1 else np.clip(t*np.array(k),0,2),e[4],e[5])
def lit(e,a): return(e[0],e[1],e[2],e[3],e[4],a)
hz=lambda e:float(np.mean(e[0][:,2]))
import math as _m
def ruin(e,cx,cy,lv,sd): # how many floors of the front still stand, half a house at a time
    x,y=float(np.mean(e[0][:,0])),float(np.mean(e[0][:,1])); a=_m.floor((x-cx+220)/5.6); b=_m.floor((y-cy+220)/5.2); h=abs(_m.sin(a*12.9898+b*78.233+sd)*43758.5453)%1; return lv[int(h*len(lv))]
# ---- the one square everybody remembers: eight buildings, always the same eight
WING=[(11,3,0,3,3,[dict(sg='lamp',aw=A1,kind=2)],'mans'),(11,2,1,2,0,[dict(sg='clock')],'mans'),(10,3,3,5,1,[dict(sg='noodle',aw=((.16,.30,.28),(.80,.76,.64)))],'mans'),(10,3,0,0,2,[dict(sg='tea',kind=2)],'mans'),
      (11,3,1,1,4,[dict(sg='rainco')],'mans'),(11,3,0,6,0,[dict(kind=1),dict(sg='open')],'flat'),(10,2,3,4,3,[dict(sg='radio')],'mans'),(10,3,1,7,1,[dict(sg='pawn',kind=2)],'mans')]
WING=[(w,f,s,m,t,[{k:v for k,v in q.items() if k!='sg' or v in kitr.SIGNUV} for q in sh],r) for w,f,s,m,t,sh,r in WING]
FR=lambda cx,cy:dict(N=(F(cx-HX,cy+HY,0),2*HX),S=(F(cx+HX,cy-HY,180),2*HX),E=(F(cx+HX,cy+HY,-90),2*HY),W=(F(cx-HX,cy-HY,90),2*HY))
def square(c,gaps,cheap=0):
    cx,cy=C[c]
    for i,(s,(f,L)) in enumerate(FR(cx,cy).items()):
        w=(L-6)/2
        for j,u in((0,0),(1,L-w)):
            W,fl,st,mi,ti,sh,rf=WING[i*2+j]; R.seed(100+i*2+j); H_=block(f.sub(u),w,6,fl,st,mi,ti,sh,rf,bal=.05); f.sub(u+w,0,-5.98,180).q('fbrick',0,0,w,H_+(3.4 if rf=='mans' else 1.),0,(.44,.40,.38),3.4); a,b=f.p(u,0,.05),f.p(u+w,0,-6); col_box(a[0],a[1],b[0],b[1])
        g=f.sub(w); R.seed(300+i)
        if s in gaps: # the way through to the next one: a low covered passage, dark in the middle
            if s in 'NE':
                g.box('conc',-.1,6.1,4.5,5.0,-12.1,.12,'',(.60,.58,.54),bev=.05,st=2); g.box('fbrick',0,6,5.0,8.2,-12,0,'d',(.50,.46,.42),st=2); cornice(g,-.05,6.05,8.2,1.); h=g.sub(6,0,-12,180); cornice(h,-.05,6.05,8.2,1.)
                for q in(g,h):
                    for k in range(5): a0,a1=pi*k/5,pi*(k+1)/5; p=lambda a,r:q.p(3-r*cos(a),3.1+r*.52*sin(a),.13); quad('conc',p(a0,2.75),p(a1,2.75),p(a1,3.15),p(a0,3.15),(.70,.67,.60))
                for w_ in(-3,-9): lantern(g.p(3,3.95,w_),1.1,(1,.60,.28),34,1)
                for u_ in(.12,5.88): pipe(g,[(u_,3.9,-.2),(u_,3.9,-11.8)],.09,'rust')
        else: # closed: a gate that never opened
            g.box('fbrick',0,6,0,9.5,-3,-1.2,'d',(.46,.42,.40),st=2); cornice(g,0,6,9.5,1.); g.sub(0,0,-1.2).box('green',1.0,5.0,.05,3.6,0,.10,'b',(.42,.52,.48),bev=.03,st=1.); lantern(g.p(3,4.4,-.8),1.1,(1,.6,.28),40)
            for k in range(5): g.sub(0,0,-1.2).box('iron',1.0+k*.95,1.12+k*.95,.05,3.6,.1,.16,'b',IT)
            a,b=g.p(0,0,-1.0),g.p(6,0,-3); col_box(a[0],a[1],b[0],b[1])
def lamps(c,e=74,col=(1,.6,.26),n=4,k=1.): 
    cx,cy=C[c]
    for i in range(n): a=pi/4+i*2*pi/n; post(cx+10.4*cos(a),cy+9.6*sin(a),3.9,e=e,col=col)
def plinth(c,t=(.72,.70,.66),mat='conc',r=1.9,h=1.5):
    cx,cy=C[c]; lathe('stone2',(cx,cy,0),[(r+.9,0),(r+.9,.18),(r+.45,.2),(r+.45,.38),(r,.4)],24,(.62,.62,.62)); lathe(mat,(cx,cy,.4),[(r-.25,0),(r-.25,.12),(r-.45,.2),(r-.5,h-.35),(r-.3,h-.2),(r-.25,h),(0,h)],24,t); col_c(cx,cy,r+.35); COL[-1].append(5); return h+.4
def statue(x,y,z,a,mat,t,s=1.,lie=0,cut=None):
    V,Fc,Nn=STA['sv']*s,STA['sf'],STA['sn']; ca,sa=cos(a),sin(a); M=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]]); 
    if lie: M=M@np.array([[1,0,0],[0,cos(lie),-sin(lie)],[0,sin(lie),cos(lie)]])
    V=V@M.T+np.array([x,y,z]); Nn=Nn@M.T; SG[0]+=1; sg=SG[0]
    for i,j,l in Fc:
        q=np.array([V[i],V[j],V[l],V[l]])
        if cut and cut(q.mean(0)-np.array([x,y,z])): continue
        n=np.array([Nn[i],Nn[j],Nn[l],Nn[l]]); h=np.argmax(abs(n[:3].mean(0))); u=[(1,2),(0,2),(0,1)][h]; raw(mat,q,q[:,u]/1.4,n,t,sg,0.)
def lan(p,s,col,e):
    lathe('glow',p,[(.07*s,-.20*s),(.17*s,-.10*s),(.19*s,.02*s),(.15*s,.14*s),(.06*s,.20*s)],9,col); lathe('brass',np.array(p)+[0,0,.20*s],[(.07*s,0),(.05*s,.05*s),(0,.07*s)],7,(.5,.4,.25)); LAMP.append((np.array(p,float),col,e,.12))
def strings(c,k=1.,n=9,e=9):
    cx,cy=C[c]
    for i in range(n):
        y=cy-HY+1.5+i*(2*HY-3)/(n-1); z=6.2+(i%3)*.8; a,b=np.array([cx-HX+.1,y,z+.6]),np.array([cx+HX-.1,y+rnd(-2,2),z+rnd(.2,1)]); cable(a,b,1.3,.012,16)
        for q in range(1,10): t=q/10; s=rnd(.8,1.3); p=a+(b-a)*t-np.array([0,0,1.3*4*t*(1-t)+.46*s]); lan(p,s,R.choice([(1,.55,.20),(1,.36,.16),(1,.68,.34),(1,.46,.22)]),e*s)
def pave(c,m,st=1.,z=0,t=None): cx,cy=C[c]; n0=len(P.get(m,[])); ground(cx-HX-.1,cx+HX+.1,cy-HY-.1,cy+HY+.1,st,m)
def mess(c,n,f): 
    cx,cy=C[c]
    for i in range(n):
        for _ in range(20):
            x,y=cx+rnd(-HX+1.6,HX-1.6),cy+rnd(-HY+1.6,HY-1.6)
            if hypot(x-cx,y-cy)>7.5 and abs(x-cx)>3.4 and abs(y-cy)>3.4 and not any(k[0]=='c' and hypot(x-k[1],y-k[2])<k[3]+1. for k in COL): f(x,y); break
for g in(((20,3),),): pass
# passages underfoot, and the gate back to the flats
for cx,cy in C.values():
    if cy<90: ground(cx-3.1,cx+3.1,cy+HY,cy+HY+12,1.0,'ground')
    if cx<110: ground(cx+HX,cx+HX+12,cy-3.1,cy+3.1,1.0,'ground')
ground(36.9,43.1,-6,6,1.,'plain'); col_box(34,-9,46,-5.4); 
# ---------------------------------------------------------------- 1 the first: a feast night
m=mark(); square(1,'NES'); pave(1,'ground',.7); lamps(1,86); strings(1,n=9,e=10); h=plinth(1); statue(*C[1],h,2.4,'conc',(.86,.83,.76)); stall(31,26,150); stall(49.5,27,-150); stall(30.5,12.5,60); crate(49,11,.8,20); barrel(50,12); bench(35,24,0) if 0 else None
# ---------------------------------------------------------------- 2 the second: drowned
m=mark(); square(2,'WEN'); lamps(2,60,(.62,.86,.72)); h=plinth(2); statue(*C[2],h,2.4,'conc',(.62,.72,.62))
fate(m,lambda k,e:(lit(tint(e,(.5,.7,.62)),0. if hz(e)<5.5 or R.random()<.6 else e[5]) if k=='glass' else tint(e,(.42,.60,.50) if hz(e)<3.4+.5*sin(e[0][0][0]*1.3+e[0][0][1]) else (.70,.82,.80)) if k not in('glow','sign') else tint(e,(.5,.8,.7))),lambda l:(l[0],(.55,.86,.74),l[2]*1.7,l[3]))
cx,cy=C[2]
for i in range(3):
    for j in range(3): quad('water',(cx-14+i*28/3,cy-13+j*26/3,.02),(cx-14+(i+1)*28/3,cy-13+j*26/3,.02),(cx-14+(i+1)*28/3,cy-13+(j+1)*26/3,.02),(cx-14+i*28/3,cy-13+(j+1)*26/3,.02))
mess(2,5,lambda x,y:barrel(x,y,1.,(.40,.44,.34),z=0)); mess(2,4,lambda x,y:crate(x,y,.8,rnd(0,90)))
for x,y,a in((71,27,20),(90,11,-35)): # a rowing boat where a rowing boat should not be
    f=F(x,y,a); K=9
    for s in(-1,1):
        for i in range(K):
            u0,u1=-2.3+4.6*i/K,-2.3+4.6*(i+1)/K; b=lambda u:.78*(1-abs(u/2.4)**2.6)**.7+.02; r=lambda u:.62+.18*abs(u/2.3)**2
            q=[f.p(u0,.02,s*b(u0)*.5),f.p(u1,.02,s*b(u1)*.5),f.p(u1,r(u1),s*b(u1)),f.p(u0,r(u0),s*b(u0))]; q=q if s>0 else q[::-1]; quad('dwood',*q,(.8,.9,.8)); quad('dwood',*q[::-1],(.6,.7,.6))
    for u in(-1,.6): f.box('gwood',u,u+.24,.36,.41,-.68,.68,'',(.7,.7,.6))
    col_c(*f.p(-1.1,0,0)[:2],.8); col_c(*f.p(1.1,0,0)[:2],.8)
# ---------------------------------------------------------------- 3 the third: the winter that did not stop
m=mark(); square(3,'WN'); lamps(3,78,(.66,.84,1.)); h=plinth(3); statue(*C[3],h,2.4,'conc',(.95,1.,1.1))
def ice(k,e):
    if k=='glass': return lit(tint(e,(.62,.80,1.15)),e[5] if R.random()<.28 else 0.)
    if k in('glow','sign'): return tint(e,(.55,.8,1.2))
    n=nrm(e[0]); up=n[2]>.55; return (*tint(e,(0,0,0))[:3],SN,e[4],e[5],'plas2') if up else tint(e,(.80,.92,1.10))
fate(m,ice,lambda l:(l[0],(.62,.82,1.),l[2]*2.6,l[3]))
cx,cy=C[3]; ng=34
for i in range(ng):
    for j in range(ng):
        p=lambda a,b:(cx-14.1+28.2*a/ng,cy-13.1+26.2*b/ng,.015+.05*(1+sin(a*.9+b*.37)*cos(b*.7-a*.2))); quad('plas2',p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1),SN)
for i in range(120): # icicles
    s,(f,L)=R.choice(list(FR(cx,cy).items())); u=rnd(.3,L-.3); 
    if abs(u-L/2)<3.1: continue
    v=R.choice([4.55,4.6]); lathe('gslab',f.p(u,v,.16),[(0,-rnd(.3,1.0)),(rnd(.03,.06),0)],6,(1.6,1.9,2.1))
for i in range(26): # drifts against the walls
    s,(f,L)=R.choice(list(FR(cx,cy).items())); u=rnd(1,L-1); 
    if abs(u-L/2)<4: continue
    q=f.p(u,0,.2); lathe('plas2',(q[0],q[1],-.05),[(rnd(1.,1.9),0),(.9,.22),(.4,.36),(0,.40)],14,SN)
mess(3,4,lambda x,y:heave(x,y,.9,4) or col_c(x,y,1.0))
# ---------------------------------------------------------------- 4 the fourth: burnt
m=mark(); square(4,'WSN'); h=plinth(4); statue(*C[4],h,2.4,'conc',(.20,.18,.17))
def burnt(k,e):
    if k=='glass': return lit(tint(e,(1.5,.52,.16)),.95 if R.random()<.34 else 0.)
    if k in('glow','sign','cloth'): return None
    s=rnd(.8,1.1)*.42*(.7+.5*min(1,abs(sin(hz(e)*1.1+e[0][0][0]*.6)))); return tint(e,(s*1.05,s,s*.95))
fate(m,burnt,lambda l:None)
pave(4,'groof',1.); cx,cy=C[4]
for x,y,e in((-9,8,420),(9.5,-7,420),(-9.5,-8,340),(10,8,460),(2.5,10.8,260)): LAMP.append((np.array([cx+x,cy+y,1.3]),(1,.40,.12),e,.6)); lathe('glow',(cx+x,cy+y,.02),[(1.1,0),(.6,.08),(0,.1)],14,(1.1,.36,.08)); [slab((cx+x+rnd(-1,1),cy+y+rnd(-1,1),.12),rnd(.3,.7),.14,rnd(0,6),rnd(-.6,.6),rnd(-.5,.5)) for _ in range(4)]; [tube('dwood',[(cx+x+rnd(-1,1),cy+y+rnd(-1,1),.05),(cx+x+rnd(-.9,.9),cy+y+rnd(-.9,.9),rnd(.5,1.5))],[.10,.07],6,(.16,.14,.13)) for _ in range(5)]; SMOKE.append([cx+x,cy+y,.7]); col_c(cx+x,cy+y,1.0)
FIRES=[(cx+x,cy+y) for x,y in((-9,8),(9.5,-7),(-9.5,-8),(10,8),(2.5,10.8))]
# ---------------------------------------------------------------- 5 the fifth: struck
m=mark(); square(5,'NSEW'); lamps(5,46,(.62,.86,1.),2); plinth(5,(.4,.44,.46)); 
def struck(k,e):
    if k in('glow','sign'): return tint(e,(.3,.7,.9))
    j=ruin(e,80,57,(4.7,8.15,8.15,11.6),1.)
    if k in('glass','trim','rust','corr') and hz(e)>j-.1 or k in('slate','red') and hz(e)>11.7: return None
    if k=='glass': return lit(tint(e,(.6,.95,1.1)),e[5] if R.random()<.14 else 0.)
    return None if hz(e)>j+.12 else tint(e,(.52,.62,.66))
fate(m,struck,lambda l:(l[0],(.55,.86,1.),l[2]*1.8,l[3])); pave(5,'plain',1.); cx,cy=C[5]
fulg('d',cx,cy,1.05,.4,.05,1.25,0,0)
for k,x,y,s in(('b',-9,7,.9),('a',9.5,8,1.),('d',9,-8,.8),('a',-10,-7,.9),('c',-3.6,10.4,1.1)): fulg(k,cx+x,cy+y,s,None,rnd(0,.2),1.15,1.,46)
c8q=grab('scar',c8); exec(c8q,globals())
for x,y,s in((0,0,9),(-8,6,5),(9,-7,5),(8,7,5)): scar(cx+x,cy+y,s)
mess(5,3,lambda x,y:heave(x,y,1.,5) or col_c(x,y,1.15))
# the walls behind the broken fronts
for s,(f,L) in FR(cx,cy).items():
    w=(L-6)/2
    for u in(0,L-w):
        for q in range(int(w/1.1)):
            a,b=u+q*1.1,min(u+w,u+(q+1)*1.1); hh=3.2+2.6*abs(sin(a*.8+u))+rnd(0,1.2); g=f; quad('fbrick',g.p(a,0,-3.2),g.p(b,0,-3.2),g.p(b,hh,-3.2),g.p(a,hh+rnd(-.4,.4),-3.2),(.36,.36,.36))
# ---------------------------------------------------------------- 6 the sixth: the lamps went out
m=mark(); square(6,'NSE'); h=plinth(6); statue(*C[6],h,2.4,'conc',(.42,.46,.50)); lamps(6,60)
fate(m,lambda k,e:(lit(tint(e,(.5,.6,.7)),0.) if k=='glass' else tint(e,(.06,.07,.08)) if k in('glow','sign') else tint(e,(.62,.68,.74))),lambda l:None)
pave(6,'ground',.7); cx,cy=C[6]; [LAMP.append((np.array([cx+x,cy+y,7.]),(.42,.66,.86),150,1.)) for x,y in((-6,5),(5,7),(-5,-7))]; q=np.array([cx+6.5,cy-5.2,2.6]); post(cx+6.5,cy-5.2,2.7,e=120,col=(1,.66,.32)); mess(6,6,lambda x,y:crate(x,y,.85,rnd(0,90))); mess(6,4,barrel)
# ---------------------------------------------------------------- 7 the seventh: everything for sale
m=mark(); square(7,'SE'); pave(7,'ground',.7); h=plinth(7,(.80,.66,.40),'brass'); statue(*C[7],h,2.4,'brass',(1.15,.86,.42)); lamps(7,70); strings(7,n=5,e=11); cx,cy=C[7]
for x,y,a in((-8.5,9.2,170),(-4.6,9.6,180),(5.2,9.8,184),(9.0,8.8,205),(-10.6,-3.6,95),(10.8,-4.2,-92),(-8.8,-9.6,20),(8.4,-9.4,-15)): stall(cx+x,cy+y,a,R.choice([A1,((.14,.32,.40),(.84,.80,.66)),((.52,.36,.10),(.84,.78,.60)),((.24,.34,.18),(.82,.78,.64))])); col_c(cx+x,cy+y,1.35)
for i in range(16): # lamps for rent, by the hundred
    x,y=cx+rnd(-12,12),cy+rnd(-11,11)
    if hypot(x-cx,y-cy)<5 or abs(x-cx)<3.3 or abs(y-cy)<3.3: continue
    [lan((x+rnd(-.5,.5),y+rnd(-.5,.5),.24),rnd(.9,1.3),R.choice([(1,.6,.26),(.5,.8,1.),(1,.45,.2)]),7) for _ in range(3)]
# ---------------------------------------------------------------- 8 the eighth: fallen
m=mark(); square(8,'WES'); lamps(8,50,(.80,.80,.86),2); plinth(8,(.5,.5,.5)); cx,cy=C[8]
def fallen(k,e):
    j=ruin(e,80,95,(3.2,4.7,4.7,8.15),3.)
    if k in('glass','trim','rust','corr') and hz(e)>j-.1 or k in('slate',) or hz(e)>j+.12: return None
    if k=='glass': return lit(tint(e,(.6,.62,.66)),0.)
    return tint(e,(.10,.10,.10) if k in('glow','sign') else (.72,.70,.68))
fate(m,fallen,lambda l:(l[0],(.72,.80,1.),l[2]*3.,l[3])); pave(8,'groof',1.); statue(cx+4.2,cy-2.0,.75,.9,'conc',(.60,.58,.55),1.,1.35)
for q in((3.0,-3.8),(4.6,-2.2),(6.2,-.8)): col_c(cx+q[0],cy+q[1],1.0)
def rubble(x,y,k=1.):
    for i in range(int(16*k)): a=rnd(0,6.28); r=rnd(0,1.6)*k; f=F(x+r*cos(a),y+r*sin(a),rnd(0,180),rnd(0,.7)*(1-r/2/k)); w,h,d=rnd(.15,.5),rnd(.12,.3),rnd(.15,.5); f.box(R.choice(['fbrick','conc','red','stone2']),-w,w,0,h,-d,d,'',(rnd(.5,.8),)*3,bev=.02,st=1.)
    for i in range(3): a=rnd(0,6.28); tube('dwood',[(x+rnd(-1,1)*k,y+rnd(-1,1)*k,.1),(x+2*k*cos(a),y+2*k*sin(a),rnd(.8,2.)*k)],.10,6,(.4,.36,.33))
    col_c(x,y,1.35*k)
mess(8,8,lambda x,y:rubble(x,y,rnd(.8,1.15)))
for s,(f,L) in FR(cx,cy).items():
    w=(L-6)/2
    for u in(0,L-w):
        for q in range(int(w/.9)): a,b=u+q*.9,min(u+w,u+(q+1)*.9); hh=2.5+4.4*abs(sin(a*.6+u*2))+rnd(0,1.); quad('red',f.p(a,0,-4),f.p(b,0,-4),f.p(b,hh+rnd(-.4,.4),-4),f.p(a,hh,-4),(.40,.36,.34))
# ---------------------------------------------------------------- 9 the ninth: gilded
m=mark(); square(9,'WS'); lamps(9,110,(1,.74,.40)); 
def gild(k,e):
    if k=='glass': return lit(tint(e,(1.25,.95,.55)),e[5] if R.random()<.5 else .9)
    if k in('conc','trim'): return (*e[:3],(1.05,.78,.40),e[4],e[5],'brass')
    if k in('red','fbrick','plas','plas2'): return tint(e,(1.25,1.02,.66))
    return tint(e,(1.2,.96,.6))
fate(m,gild,lambda l:(l[0],(1,.74,.40),l[2]*2.,l[3])); pave(9,'gfloor',.8); plinth(9,(1.1,.82,.42),'brass',2.3,.55); cx,cy=C[9]; COL.pop()
for sx in(-1,1):
    for sy in(-1,1):
        x,y=cx+sx*7.6,cy+sy*6.8; lathe('brass',(x,y,0),[(1.05,0),(1.05,.35),(.86,.45)]+[(.72,.5),(.66,4.8),(.80,5.0),(.98,5.3),(.98,5.6),(0,5.6)],20,(1.1,.82,.42)); col_c(x,y,.98); COL[-1].append(5); LAMP.append((np.array([x+sx*1.4,y+sy*1.3,3.]),(1,.74,.40),190,.5)); lathe('glow',(x,y,5.6),[(.5,0),(.34,.5),(0,.95)],12,(1.1,.66,.26)); LAMP.append((np.array([x,y,6.6]),(1,.72,.36),210,.4))
for s,(f,L) in FR(cx,cy).items(): 
    for u in(1.2,L-1.2): g=f.sub(u,0,.10); quad('cloth',g.p(-.7,4.2,0),g.p(.7,4.2,0),g.p(.7,9.0,0),g.p(-.7,9.0,0),(.56,.11,.09)); quad('cloth',g.p(-.7,3.6,0),g.p(0,4.2,0),g.p(.7,4.2,0),g.p(-.7,4.2,0),(.56,.11,.09))
# ---------------------------------------------------------------- the rest of it, going away in every direction. And the one overhead
def tower(x,y,w,d,h,up=0,top=0.):
    Pp=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]; k=(R.random(),R.random(),1); z0,z1=(0,h) if not up else (top-h,top)
    for i in range(4): p,q=Pp[i],Pp[(i+1)%4]; L=hypot(q[0]-p[0],q[1]-p[1]); e=np.array([[*p,z0],[*q,z0],[*q,z1],[*p,z1]],float); raw('far',e,np.array([[0,0],[L,0],[L,h],[0,h]])/1.6,np.tile(nrm(e),(4,1)),k,0)
    e=[(*Pp[0],z1),(*Pp[1],z1),(*Pp[2],z1),(*Pp[3],z1)] if not up else [(*Pp[3],z0),(*Pp[2],z0),(*Pp[1],z0),(*Pp[0],z0)]; quad('far2',*e,(.5,.5,.5)); 
    if R.random()<.35: # spires
        r=w*.32; zz=z1 if not up else z0; t=(x,y,zz+(14 if not up else -14)); b=[(x-r,y-r,zz),(x+r,y-r,zz),(x+r,y+r,zz),(x-r,y+r,zz)]
        for i in range(4): v=(b[i],b[(i+1)%4],t,t); quad('far2',*(v if not up else (v[1],v[0],t,t)),(.5,.5,.5))
R.seed(77)
for i in range(210):
    a=rnd(0,6.28); d=rnd(1.0,2.7); x,y=80+cos(a)*86*d,57+sin(a)*82*d
    if 14<x<146 and -14<y<120: continue
    tower(x,y,rnd(9,17),rnd(9,17),rnd(8,15)+(d-1)*rnd(4,26))
for i in range(330):
    x,y=rnd(-130,196),rnd(-120,240)
    if x>120 and 10<y<130: continue
    if (x%38)<7 or (y%36)<6: continue
    tower(x,y,rnd(8,15),rnd(8,15),rnd(12,30)+(18 if R.random()<.1 else 0),1,104+rnd(-2,2))
for i in range(-4,6):
    for j in range(-4,7):
        x,y=i*38+22,j*36+20
        if x>105 and 0<y<130: continue
        quad('far2',(x-15.5,y+15,104),(x+15.5,y+15,104),(x+15.5,y-15,104),(x-15.5,y-15,104),(.4,.4,.4))
for m in('trim','conc','brass','iron','dwood','rust'): # small print nobody will read from the street
    P[m]=[e for e in P[m] if not(hz(e)>5.2 and max(np.linalg.norm(e[0][0]-e[0][1]),np.linalg.norm(e[0][1]-e[0][2]))<.17)]
print('quads',{k:len(v) for k,v in P.items()},sum(map(len,P.values())),'lamps',len(LAMP),'col',len(COL)); print('fires',FIRES)

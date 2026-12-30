# The Glass Flats: where the storm has been striking the same ground for thirty years. Nine camps, all of them hers
import re; src=open('/home/claude/rain/city.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
for n in('ground','crate','barrel'): exec(grab(n),globals())
from math import sin,cos,pi,hypot,atan2
IT=(.30,.33,.33); RU=(.62,.50,.42); X0,X1,Y0,Y1=20,150,0,100
CELL=44.; PROBE=(16,-4,69,54,2.0); SKY=(.26,.46,.60,1); SKYS=.26
def inside(x,y): return X0<x<X1 and Y0<y<Y1
def area(c,n,w,h,col,e): AREA.append((np.array(c,float),np.array(n,float),w,h,col,e))
rnd=R.uniform; FG=np.load('/home/claude/rain/w/fulg.npz'); TEAL=(.32,.86,1.)
# ---------------------------------------------------------------- the glass
ground(X0-2,X1+2,Y0-2,Y1+2,1.25,'plain')
for a,b,c,d in((-220,X0-2,-260,380),(X1+2,420,-260,380),(X0-2,X1+2,-260,Y0-2),(X0-2,X1+2,Y1+2,380)): ground(a,b,c,d,24,'plain')
def scar(x,y,s,a=None):
    a=rnd(0,6.28) if a is None else a; q=[(x+s*(cos(a)*u-sin(a)*v),y+s*(sin(a)*u+cos(a)*v),.015) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; quad('scar',*q,(1,1,rnd(0,1)),uv=np.array([[0,0],[1,0],[1,1],[0,1]]))
# ---------------------------------------------------------------- broken plates, thrown up like pack ice
def slab(c,s,t,yaw,tilt,roll,n=None,far=0):
    n=n or R.randint(4,6); long=rnd(1.,1.9); c=np.array(c,float); A=sorted(2*pi*(k+rnd(-.32,.32))/n for k in range(n)); P=[np.array([cos(a)*s*rnd(.55,.95),sin(a)*s*rnd(.55,1.)*long]) for a in A]
    cy,sy,ct,st,cr,sr=cos(yaw),sin(yaw),cos(tilt),sin(tilt),cos(roll),sin(roll); M=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])@np.array([[1,0,0],[0,ct,-st],[0,st,ct]])@np.array([[cr,0,sr],[0,1,0],[-sr,0,cr]]); g=lambda p,z:c+M@np.array([p[0],p[1],z]); b=min(.06,t*.3); tc=(rnd(.8,1.15),)*3; uo=(rnd(0,9),rnd(0,9))
    def face(z,s_,zz):
        ce=np.zeros(2); I=[p*(1-b/ (np.linalg.norm(p)+.01)) for p in P]; O=P
        for k in range(n):
            q,r=I[k],I[(k+1)%n]; m=(q+r)/2; f=[g(ce,z),g(q,z),g(m,z),g(r,z)]; uv=np.array([ce,q,m,r])/3.+uo
            if s_<0: f=f[::-1]; uv=uv[::-1]
            quad('gslab',*f,tc,uv=uv); e=[g(q,z),g(O[k],zz),g(O[(k+1)%n],zz),g(r,z)]; e=e if s_>0 else e[::-1]; raw('gslab',np.array(e),np.array([[0,0],[0,.03],[.5,.03],[.5,0]])+uo,np.tile(nrm(e),(4,1)),tc,0,.6)
    face(t/2,1,t/2-b)
    if not far: face(-t/2,-1,-t/2+b)
    for k in range(n):
        p,q=P[k],P[(k+1)%n]; L=np.linalg.norm(q-p); e=[g(p,-t/2+b),g(q,-t/2+b),g(q,t/2-b),g(p,t/2-b)]; raw('gslab',np.array(e),np.array([[0,0],[L,0],[L,t],[0,t]])/1.4+uo,np.tile(nrm(e),(4,1)),tc,0,1.)
def heave(x,y,k=1.,n=5,far=0): # one eruption of plates
    a0=rnd(0,6.28)
    for i in range(n): a=a0+i*2*pi/n+rnd(-.4,.4); r=rnd(.15,.75)*k; s=rnd(.8,1.7)*k; slab((x+cos(a)*r,y+sin(a)*r,s*rnd(.25,.55)),s,rnd(.07,.20)*min(k,1.6)**.5,a+pi/2+rnd(-.6,.6),rnd(.45,1.35),rnd(-.35,.35),far=far)
    for i in range(int(n*.8)*(not far)): a=rnd(0,6.28); r=rnd(1.,2.1)*k; slab((x+cos(a)*r,y+sin(a)*r,.05),rnd(.2,.5),.08,rnd(0,6),rnd(-.2,.2),rnd(-.2,.2))
def ridge(P,k=1.,step=1.7,col=True,far=0):
    P=[np.array(p,float) for p in P]
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a); n=max(1,int(L/(step*k)))
        for i in range(n):
            p=a+(b-a)*(i+.5)/n+np.array([rnd(-.4,.4),rnd(-.4,.4)])*k; heave(p[0],p[1],k*rnd(.8,1.25),R.randint(3,4) if not far else 3,far)
            if col: col_c(p[0],p[1],1.15*k)
# ---------------------------------------------------------------- frozen lightning
def fulg(k,x,y,s=1.,a=None,lean=0,glow=1.,col=1.1,e=0):
    a=rnd(0,6.28) if a is None else a; V,Fc,Nn=FG[k+'v']*s,FG[k+'f'],FG[k+'n']; c_,s_=cos(a),sin(a); Rz=np.array([[c_,-s_,0],[s_,c_,0],[0,0,1]]); b=rnd(0,6.28); ax=np.array([cos(b),sin(b),0]); K=np.array([[0,0,ax[1]],[0,0,-ax[0]],[-ax[1],ax[0],0]]); L=(np.eye(3)+sin(lean)*K+(1-cos(lean))*K@K)@Rz; V=V@L.T+np.array([x,y,0]); Nn=Nn@L.T; SG[0]+=1; sg=SG[0]; hz=V[:,2].max()
    for i,j,l in Fc:
        q=np.array([V[i],V[j],V[l],V[l]]); n=np.array([Nn[i],Nn[j],Nn[l],Nn[l]]); h=np.argmax(abs(n[:3].mean(0))); u=[(1,2),(0,2),(0,1)][h]; raw('fulg',q,q[:,u]/1.6,n,(glow,rnd(.9,1.1),1),sg,0.)
    if col: col_c(x,y,col*s)
    if e: LAMP.append((np.array([x+1.5*s,y-1.2*s,1.5]),TEAL,e,.4)); LAMP.append((np.array([x-1.4*s,y+1.3*s,3.2]),TEAL,e*.8,.4))
# ---------------------------------------------------------------- her camps
def tent(x,y,a,lit=1,W=2.7,D=3.6,H=1.95,open_=1):
    f=F(x,y,a); nu,nv=16,18; sd=rnd(0,99); col=np.array(R.choice([(.62,.47,.30),(.54,.44,.34),(.44,.42,.34),(.58,.38,.27)])); mat='tent' if lit else 'cloth'
    def P(i,j,side): # side -1/1: from the ridge to the pegs, sagging between them
        u=j/nv; v=i/nu; z=H*(1-v)+.06*v; w=side*(W/2+.25)*v; z-=.17*sin(pi*v)*(1+.5*sin(u*pi)); z-=.11*sin(pi*u)*(1-v); wr=.028*sin(u*31+v*4+sd)*v+.022*sin(u*17-v*9+sd*2)+.018*sin(v*23+u*6+sd); return f.p(w+wr*side*.6,z+wr,-u*D+.08*sin(v*pi)*(1 if j in(0,nv) else 0))
    for side in(-1,1):
        for i in range(nu):
            for j in range(nv):
                q=[P(i+1,j,side),P(i+1,j+1,side),P(i,j+1,side),P(i,j,side)]; q=q if side<0 else q[::-1]; uv=np.array([[j*.2,i*.12],[j*.2+.2,i*.12],[j*.2+.2,i*.12+.12],[j*.2,i*.12+.12]]); c=np.mean(q,0); d=np.linalg.norm(c-f.p(-.3,.7,-D*.45)); patch=1. if (int(j/5)*7+int(i/6)*3+int(sd))%5 else .72; t=np.clip(col*patch*(1.9/(1+.9*d*d)+.28 if lit else 1.),0,2)
                n=nrm(q); raw(mat,np.array(q),uv,np.tile(n,(4,1)),t,int(9e5+sd*100+side),0.); raw(mat if lit else 'cloth',np.array(q)[::-1],uv[::-1],np.tile(-n,(4,1)),t*(1.25 if lit else 1),int(9e5+sd*100+side+3),0.)
    for w,op in((-D,0),(0,open_)): # ends: closed behind, one flap tied back in front
        for side in(-1,1):
            for i in range(9):
                v0,v1=i/9,(i+1)/9; k=.30 if op else 0.; o=lambda v,s:f.p(side*(W/2+.2)*v*s+(side*.0),H*(1-v)+.06*v-.17*sin(pi*v),w+.03*sin(v*19+sd))
                for m0,m1 in((k+(1-k)*0,k+(1-k)*.5),(k+(1-k)*.5,1.)):
                    q=[o(v0,m0),o(v1,m0),o(v1,m1),o(v0,m1)]; lo=[np.array([p[0],p[1],p[2]]) for p in q]; q=lo; fw=(side>0)==(w==0); q=q if fw else q[::-1]; t=np.clip(col*(.85 if lit else .9),0,2); raw(mat,np.array(q),np.zeros((4,2))+[[0,0],[.2,0],[.2,.2],[0,.2]],np.tile(nrm(q),(4,1)),t,0,0.); raw(mat,np.array(q[::-1]),np.zeros((4,2))+[[0,0],[.2,0],[.2,.2],[0,.2]],np.tile(-nrm(q),(4,1)),t,0,0.)
    for w in(.02,-D-.02): tube('gwood',[f.p(0,0,w),f.p(0,H+.12,w)],.035,7,(.7,.6,.5))
    tube('gwood',[f.p(0,H+.02,.2),f.p(0,H+.02,-D-.2)],.03,7,(.7,.6,.5))
    for w in(1.25,-D-1.25): cable(f.p(0,H+.05,.1 if w>0 else -D-.1),f.p(0,.02,w),.03,.008,5)
    for s_ in(-1,1):
        for u in(.1,.5,.9): cable(f.p(s_*(W/2+.2),.10,-u*D),f.p(s_*(W/2+.75),.01,-u*D),.0,.007,3); tube('iron',[f.p(s_*(W/2+.72),-.03,-u*D),f.p(s_*(W/2+.80),.16,-u*D)],.014,5,IT)
    # bedroll and what she left
    B=f.sub(-.45,0,-.5); 
    for i in range(10): lathe('cloth',B.p(0,.0,-i*.2),[(0,0)]*2,4) if 0 else None
    f.box('cloth',-.95,-.15,.02,.14,-2.6,-.7,'b',(.30,.26,.24),bev=.04,st=.5); f.box('cloth',-.9,-.2,.14,.27,-2.6,-2.2,'',(.50,.46,.38),bev=.05)
    if lit: lantern(f.p(.55,.34,-1.3),.85,(1,.62,.28),26); area(f.p(0,.9,.35),list(f.w),1.6,1.3,(1,.60,.28),26); LAMP.append((f.p(0,.55,1.4),(1,.6,.28),16,.3))
    p=[f.p(-W/2,0,.0),f.p(W/2,0,-D)]; ca,sa=abs(cos(math.radians(a))),abs(sin(math.radians(a))); cx,cy=f.p(0,0,-D/2)[:2]; col_c(*f.p(0,0,-.95)[:2],1.28); col_c(*f.p(0,0,-D+.95)[:2],1.28)
def fire(x,y):
    for k in range(9): a=2*pi*k/9+rnd(-.15,.15); slab((x+.52*cos(a),y+.52*sin(a),.09),rnd(.15,.22),.16,a,rnd(-.3,.3),rnd(-.3,.3))
    for k in range(5): a=2*pi*k/5; tube('gwood',[(x+.40*cos(a),y+.40*sin(a),.05),(x-.05*cos(a),y-.05*sin(a),.30)],[.045,.03],6,(.20,.16,.14))
    lathe('glow',(x,y,.01),[(.36,0),(.22,.06),(0,.09)],12,(1.1,.42,.10)); LAMP.append((np.array([x,y,.75]),(1,.50,.18),66,.35)); SMOKE.append([x,y,.5,1.]); col_c(x,y,.6)
RODS=[]
def rod(x,y,h=6.5): # her lightning rods: scaffold pole, copper crown, a hook for the chain
    tube('iron',[(x,y,0),(x+.10,y,h)],[.06,.035],8,IT); lathe('brass',(x+.10,y,h-.05),[(.05,0),(.16,.05),(.05,.18),(.02,.9),(.0,1.15)],8,(1,.75,.55))
    for k in range(6): a=k*pi/3; tube('brass',[(x+.1,y,h+.1),(x+.1+.30*cos(a),y+.30*sin(a),h+.38)],[.018,.005],5,(1,.75,.55))
    for k in range(3): a=2*pi*k/3+.4; cable((x+.06,y,h*.72),(x+1.9*cos(a),y+1.9*sin(a),.02),.05,.01,6)
    lathe('gwood',(x,y,0),[(.42,0),(.40,.10),(.14,.16),(.12,.5),(.07,.52)],10,(.6,.5,.4)); col_c(x,y,.42); RODS.append([round(float(x),2),round(float(y),2),h])
def lamp(x,y,e=80): post(x,y,3.0,e=e)
def camp(x,y,a,n=1,lit=1,fire_=1,num=None):
    f=F(x,y,a); tent(*f.p(-1.2,0,-1.6)[:2],a+rnd(-8,8),lit)
    if n>1: tent(*f.p(3.4,0,-1.2)[:2],a+38,0,2.4,3.2,1.75)
    if fire_: fire(*f.p(.4,0,1.9)[:2])
    rod(*f.p(-4.0,0,-2.6)[:2]); c=f.p(1.6,0,-.4); crate(c[0],c[1],.72,a+12); c=f.p(1.75,0,-1.25); crate(c[0],c[1],.6,a-9); c=f.p(-3.3,0,.2); barrel(c[0],c[1],1.); c=f.p(-3.1,0,-.65); barrel(c[0],c[1],.95)
    if num: # nine marks painted on a plank, one for each camp
        g=f.sub(2.9,0,1.2,-14); g.box('gwood',-.55,.55,.75,1.35,-.05,0,'',(.85,.74,.6),bev=.01,st=.6); tube('gwood',[g.p(-.35,0,-.06),g.p(-.33,1.45,-.06)],.035,6,(.6,.5,.4)); tube('gwood',[g.p(.35,0,-.06),g.p(.36,1.42,-.06)],.035,6,(.6,.5,.4))
        for k in range(num): u=-.42+k*.105; g.box('glow',u,u+.028,.88+.02*(k%2),1.22+.02*(k%3),0,.012,'b',(.62,.90,.95))
CAMPS=[(29,9,150),(50,32,200),(27,46,95),(33,82,60),(62,88,15),(84,9,170),(108,34,215),(141,14,250),(121,76,20)]
for i,(x,y,a) in enumerate(CAMPS): camp(x,y,a,2 if i in(0,4,5,8) else 1,1,i not in(2,6),i+1)
for x,y in((72,62),(90.5,53.5),(86,70),(74,49),(40,40),(60,42),(44,26),(66,14),(90,18),(104,24),(122,32),(128,72),(110,82)): rod(x,y)
# ---------------------------------------------------------------- pylons: the line that fed the city
def lattice(p,q,w0,w1,n,r=.045,t=RU,up=None):
    p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]); a/=np.linalg.norm(a); b=np.cross(d,a); C=lambda i:[p+(q-p)*i/n+(a*sx+b*sy)*(w0+(w1-w0)*i/n) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4): tube('rust',[C(i)[k] for i in range(n+1)],r*1.5,6,t)
    for i in range(n):
        A,B=C(i),C(i+1)
        for k in range(4): l=(k+1)%4; tube('rust',[A[k],B[l]],r*.8,4,t,cap=False); tube('rust',[A[l],B[k]],r*.8,4,t,cap=False); tube('rust',[B[k],B[l]],r*.8,4,t,cap=False)
def pylon(x,y,a,H=17,lean=0.,ld=0,cut=1.,col=1):
    ca,sa=cos(a),sin(a); T=lambda u,w,v:np.array([x+ca*u-sa*w+v*sin(lean)*cos(ld),y+sa*u+ca*w+v*sin(lean)*sin(ld),v*cos(lean)])
    top=H*cut; lattice(T(0,0,0),T(0,0,min(top,H*.62)),1.75,.62,6)
    if cut>.62: lattice(T(0,0,H*.62),T(0,0,H),.62,.22,5,.036)
    E=[]
    for v,w in((.66,3.9),(.80,3.1),(.93,2.2)):
        if v>cut: continue
        for s in(-1,1): 
            tip=T(s*w,0,H*v+.15); tube('rust',[T(0,-.45,H*v),tip],.05,5,RU); tube('rust',[T(0,.45,H*v),tip],.05,5,RU); tube('rust',[T(0,0,H*v+1.),tip],.04,5,RU)
            for k in range(3): u=(k+1)/4; tube('rust',[T(s*w*u,-.45*(1-u),H*v+.04),T(s*w*u,.45*(1-u),H*v+.04)],.025,4,RU,cap=False); tube('rust',[T(s*w*u,0,H*v+.04),T(s*w*u,0,H*v+1-.85*u)],.025,4,RU,cap=False)
            for k in range(6): lathe('brass',tip-[0,0,.18+k*.11],[(.0,0),(.11,.02),(.11,.05),(.03,.08)],8,(.35,.5,.5)); 
            E.append(tip-[0,0,.85])
    if col:
        for u,w in((-1.6,-1.6),(1.6,-1.6),(1.6,1.6),(-1.6,1.6)): p=T(u,w,0); col_c(p[0],p[1],.38); lathe('conc',(p[0],p[1],0),[(.42,0),(.40,.30),(.30,.36),(0,.36)],10,(.55,.55,.53))
    return E
PY=[pylon(58,14,.35,17,.05,1.),pylon(79,24,.35,17,.10,2.4),pylon(100,14,.35,17,.03,0,.86),pylon(125,23,.35,17,.07,-1.)]
for a,b in zip(PY,PY[1:]):
    for p,q in list(zip(a,b))[::1]:
        if R.random()<.72: cable(p,q,rnd(1.6,3.4),.018,18)
        else: g=p+(q-p)*rnd(.25,.5); g[2]=.03; cable(p,g,1.2,.018,12)
# the fallen one: lies across the plain, with the ground grown over it
lattice((61,47,.55),(74,41,.75),1.5,.6,7); lattice((74,41,.75),(81,37.6,.35),.6,.2,5,.036)
for u in np.arange(0,1.01,.085): col_c(61+20*u,47-9.4*u,1.25-.6*u)
for p,q in(((70,43,1.2),(68.6,39.4,.1)),((71,42.6,1.2),(73.4,46.6,2.4)),((75,40.6,.9),(77,43.4,1.7))): tube('rust',[p,q],.06,6,RU)
# ---------------------------------------------------------------- the spires
for k,x,y,s,g,e in(('d',118,52,1.,1.15,60),('b',124,47,1.,1,0),('a',113,57,1.05,1,0),('b',129,56,1.1,1.1,55),('d',136,49,.95,1,0),('a',122,60,.9,1,0),('c',131,43,1.2,1,0),('a',140,57,1.1,1,40),('c',126,63,1.,1,0),('b',143,44,.9,1,0),('a',134,62,1.,1,0),
  ('d',44,50,1.05,1.15,60),('a',40,55,1,1,0),('b',47,14,.95,1.1,45),('a',68,6,.9,1,0),('c',72,15,1.1,1,0),('b',93,26,1,1.1,45),('a',38,24,1.05,1,40),('c',24,30,1.2,1,0),('d',24,66,1.,1,50),('a',45,72,1.05,1.1,40),('b',50,92,.95,1,0),('a',78,94,1.1,1,45),('d',96,90,1,1.1,55),('c',92,80,1.1,1,0),('a',104,72,.95,1,0),('b',146,30,1,1,45),('c',112,8,1.2,1,0),('a',146,72,1.1,1,0),('b',106,96,1.1,1,0)):
    fulg(k,x,y,s,None,rnd(.03,.16),g,1.0 if k!='c' else .8,e); scar(x,y,rnd(5.5,8)*s)
for i in range(46): # young ones, knee high
    x,y=rnd(X0+2,X1-2),rnd(Y0+2,Y1-2)
    if hypot(x-82,y-60)<17 or any(hypot(x-a,y-b)<7 for a,b,_ in CAMPS) or any(k[0]=='c' and hypot(x-k[1],y-k[2])<k[3]+1.2 for k in COL): continue
    fulg('e',x,y,rnd(.7,1.15),None,rnd(0,.25),1,.42,0)
for x,y,s in((82,60,13),(34,15,7),(66,26,8),(100,44,8),(60,70,9),(138,30,8),(36,66,7),(110,88,9),(90,40,7),(120,12,8),(74,78,7)): scar(x,y,s)
# ---------------------------------------------------------------- the tree: the first strike, still standing
TX,TY=133,86; fulg('T',TX,TY,1.,.6,.0,1.5,0,0); col_c(TX,TY,5.2); scar(TX,TY,24,.3)
for k in range(11): a=2*pi*(k+.1)/11+.6; col_c(TX+6.4*cos(a),TY+6.4*sin(a),1.0)
for k in range(7): a=2*pi*k/7; LAMP.append((np.array([TX+8.4*cos(a),TY+8.4*sin(a),3.2]),TEAL,150,1.)); 
LAMP.append((np.array([TX+3,TY-9,12.]),TEAL,900,2.)); LAMP.append((np.array([TX-9,TY-2,12.]),TEAL,900,2.))
# ---------------------------------------------------------------- the great crater: open ground, ringed with what it threw out
for k in range(26):
    a=2*pi*k/26; 
    if k%26 in(2,3,9,10,15,16,17,22,23): continue
    r=19.5+rnd(-.8,.8); heave(82+r*cos(a),60+r*sin(a)*.92,rnd(1.,1.5),4); col_c(82+r*cos(a),60+r*sin(a)*.92,1.45)
for x,y,k in((35,34,1.1),(58,58,1.1),(36,30,1.),(66,34,1.1),(90,36,1.2),(104,60,1.3),(70,84,1.2),(44,64,1.),(56,78,1.3),(98,22,1.),(116,20,1.2),(132,32,1.2),(112,66,1.1),(88,86,1.2),(100,82,1.),(30,58,1.1),(30,72,1.),(62,22,1.),(44,6,1.1),(98,6,1.2),(72,28,1.),(128,8,1.1),(52,44,1.),(108,46,1.1)):
    heave(x,y,k,5); col_c(x,y,1.25*k); t=rnd(0,6.28); heave(x+1.9*k*cos(t),y+1.9*k*sin(t),k*.8,4); col_c(x+1.9*k*cos(t),y+1.9*k*sin(t),1.*k)
# ---------------------------------------------------------------- the edge of the walkable plain: a pressure ridge
ridge([(X0,Y0),(X1,Y0)],1.35,1.75,0); ridge([(X1,Y0),(X1,Y1)],1.35,1.75,0); ridge([(X1,Y1),(X0,Y1)],1.35,1.75,0); ridge([(X0,Y1),(X0,Y0)],1.35,1.75,0)
col_box(X0-3,Y0-3,X1+3,Y0+1.2); col_box(X0-3,Y1-1.2,X1+3,Y1+3); col_box(X0-3,Y0-3,X0+1.2,Y1+3); col_box(X1-1.2,Y0-3,X1+3,Y1+3)
# beyond it: more of the same, out into the dark
for i in range(150):
    a=rnd(0,6.28); d=rnd(1.12,2.6); x,y=85+cos(a)*72*d,50+sin(a)*58*d; heave(x,y,rnd(1.6,4.2),3,1)
for i in range(34):
    a=rnd(0,6.28); d=rnd(1.2,2.5); x,y=85+cos(a)*74*d,50+sin(a)*62*d; fulg(R.choice(['af','bf','df']),x,y,rnd(1.4,3.4),None,rnd(0,.15),1.1,0,0)
for x,y,k in((168,34,0),(196,46,1),(228,56,0),(-2,4,0),(-34,-8,1),(-70,-20,0),(262,70,1)): pylon(x,y,.35,17,rnd(0,.12),rnd(0,6),.9 if k else 1,0)
# lamps between the camps, so there is a way across
for x,y in((38,12),(56,24),(70,20),(92,16),(116,14),(134,20),(24,56),(36,46),(38,74),(52,84),(72,92),(90,72),(74,48),(94,50),(102,38),(116,42),(108,82),(112,74),(142,36),(62,64),(48,24)): lamp(x,y,78)
# ---------------------------------------------------------------- the city, seen from outside for the first time
def tower(x,y,w,d,h):
    P=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]; k=(R.random(),R.random(),1)
    for i in range(4): p,q=P[i],P[(i+1)%4]; L=hypot(q[0]-p[0],q[1]-p[1]); e=np.array([[*p,0],[*q,0],[*q,h],[*p,h]],float); raw('far',e,np.array([[0,0],[L,0],[L,h],[0,h]])/1.6,np.tile(nrm(e),(4,1)),k,0)
    e=[(*P[0],h),(*P[1],h),(*P[2],h),(*P[3],h)]; quad('far2',*e,(.5,.5,.5))
for i in range(95):
    y=rnd(-190,250); x=-120-abs(rnd(0,150)); m=math.exp(-((y-20)/95)**2); tower(x,y,rnd(12,26),rnd(12,26),rnd(14,34)+m*rnd(10,95))
for i in range(60): y=-215+i*8; tower(-108+rnd(-1,1),y,8,8.4,13+rnd(0,2)) # the wall
print('quads',{k:len(v) for k,v in P.items()},sum(map(len,P.values())),'lamps',len(LAMP),'col',len(COL))
print('rods',RODS)

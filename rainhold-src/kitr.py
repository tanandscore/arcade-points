import numpy as np, math, random
TILE=dict(red=2.2,fbrick=2.4,plas=3.2,plas2=3.4,iron=2.0,blue=2.6,rust=2.2,green=2.4,corr=2.0,shut=1.8,dwood=1.6,gwood=1.7,slate=3.2,tiles=3.0,stone=2.6,cob=3.2,cob8=3.0,grate=1.6,asph=4.,plank=2.0,cloth=1.2,trim=1.7,brass=1.5,conc=3.2)
P={}; SG=[0]; COL=[]; LAMP=[]; AREA=[]; WID=[0]; SMOKE=[]; SIGNUV={}
R=random.Random(7)
def raw(mat,q,uv,n=None,t=(1,1,1),sg=0,a=0.):
    P.setdefault(mat,[]).append((q,uv,n,t,sg,a))
def nrm(q):
    q=np.asarray(q,float); n=np.cross(q[2]-q[0],q[3]-q[1]); l=np.linalg.norm(n); return n/l if l>1e-12 else np.array([0,0,1.])
def quad(mat,a,b,c,d,t=(1,1,1),n=None,sg=0,uv=None,off=(0,0),rot=0):
    q=np.array([a,b,c,d],float)
    N=nrm(q)
    if uv is None:
        s=TILE.get(mat,2.); ax=np.argmax(abs(N))
        if ax==2: uv=q[:,:2]/s
        else:
            h=np.array([-N[1],N[0]]); L=np.hypot(*h); h=h/L if L>1e-6 else np.array([1.,0])
            sl=math.sqrt(max(1e-6,1-N[2]**2)); uv=np.stack([q[:,:2]@h,q[:,2]/max(sl,.25)],1)/s
        if rot: uv=uv[:,::-1]
        uv=uv+np.array(off)
    raw(mat,q,np.asarray(uv,float),n if n is not None else np.tile(N,(4,1)),t,sg)
class F:
    "wall frame: u right, v up, w outwards"
    def __init__(s,x,y,a,z=0): s.o=np.array([x,y,z],float); r=math.radians(a); s.u=np.array([math.cos(r),math.sin(r),0]); s.w=np.array([math.sin(r),-math.cos(r),0]); s.a=a; s.off=(R.random()*7,R.random()*7)
    def p(s,u,v,w=0): return s.o+s.u*u+s.w*w+np.array([0,0,v])
    def sub(s,u,v=0,w=0,da=0): q=s.p(u,v,w); return F(q[0],q[1],s.a+da,q[2])
    def q(s,m,u0,v0,u1,v1,w=0,t=(1,1,1),st=1.4,uv=None):
        if u1-u0<1e-4 or v1-v0<1e-4: return
        nu=max(1,round((u1-u0)/st)); nv=max(1,round((v1-v0)/st)); U=np.linspace(u0,u1,nu+1); V=np.linspace(v0,v1,nv+1)
        for i in range(nu):
            for j in range(nv): quad(m,s.p(U[i],V[j],w),s.p(U[i+1],V[j],w),s.p(U[i+1],V[j+1],w),s.p(U[i],V[j+1],w),t,off=s.off)
    def box(s,m,u0,u1,v0,v1,w0,w1,skip='b',t=(1,1,1),st=1.6,bev=0,rot=0):
        p=s.p; b=bev
        nu=max(1,round((u1-u0)/st)); nv=max(1,round((v1-v0)/st)); nw=max(1,round((w1-w0)/st))
        def g(f,n1,n2,k):
            if k in skip: return
            for i in range(n1):
                for j in range(n2): quad(m,f(i/n1,j/n2),f((i+1)/n1,j/n2),f((i+1)/n1,(j+1)/n2),f(i/n1,(j+1)/n2),t,off=s.off,rot=rot)
        L=lambda a,c,x:a+(c-a)*x
        g(lambda x,y:p(L(u0+b,u1-b,x),L(v0+b,v1-b,y),w1),nu,nv,'f'); g(lambda x,y:p(L(u1-b,u0+b,x),L(v0+b,v1-b,y),w0),nu,nv,'b')
        g(lambda x,y:p(u1,L(v0+b,v1-b,y),L(w1-b,w0+b,x)),nw,nv,'r'); g(lambda x,y:p(u0,L(v0+b,v1-b,y),L(w0+b,w1-b,x)),nw,nv,'l')
        g(lambda x,y:p(L(u0+b,u1-b,x),v1,L(w1-b,w0+b,y)),nu,nw,'t'); g(lambda x,y:p(L(u0+b,u1-b,x),v0,L(w0+b,w1-b,y)),nu,nw,'d')
        if b:
            Q=lambda *a:quad(m,*a,t,off=s.off)
            if 't' not in skip: Q(p(u0+b,v1-b,w1),p(u1-b,v1-b,w1),p(u1-b,v1,w1-b),p(u0+b,v1,w1-b)); Q(p(u1-b,v1-b,w0),p(u0+b,v1-b,w0),p(u0+b,v1,w0+b),p(u1-b,v1,w0+b)); Q(p(u1,v1-b,w1-b),p(u1,v1-b,w0+b),p(u1-b,v1,w0+b),p(u1-b,v1,w1-b)); Q(p(u0,v1-b,w0+b),p(u0,v1-b,w1-b),p(u0+b,v1,w1-b),p(u0+b,v1,w0+b))
            if 'd' not in skip: Q(p(u0+b,v0,w1-b),p(u1-b,v0,w1-b),p(u1-b,v0+b,w1),p(u0+b,v0+b,w1))
            Q(p(u1-b,v0+b,w1),p(u1,v0+b,w1-b),p(u1,v1-b,w1-b),p(u1-b,v1-b,w1)); Q(p(u0,v0+b,w1-b),p(u0+b,v0+b,w1),p(u0+b,v1-b,w1),p(u0,v1-b,w1-b))
            if 'b' not in skip: Q(p(u1,v0+b,w0+b),p(u1-b,v0+b,w0),p(u1-b,v1-b,w0),p(u1,v1-b,w0+b)); Q(p(u0+b,v0+b,w0),p(u0,v0+b,w0+b),p(u0,v1-b,w0+b),p(u0+b,v1-b,w0))
    def prof(s,m,u0,u1,pts,t=(1,1,1),st=1.6,caps=True):
        "moulding: pts (v,w) from bottom to top, swept along u"
        n=max(1,round((u1-u0)/st)); U=np.linspace(u0,u1,n+1)
        for (v0,w0),(v1,w1) in zip(pts,pts[1:]):
            for i in range(n): quad(m,s.p(U[i],v0,w0),s.p(U[i+1],v0,w0),s.p(U[i+1],v1,w1),s.p(U[i],v1,w1),t,off=s.off)
        if caps:
            c=(sum(v for v,_ in pts)/len(pts),0)
            for (v0,w0),(v1,w1) in zip(pts,pts[1:]):
                quad(m,s.p(u1,v0,w0),s.p(u1,v0,0),s.p(u1,v1,0),s.p(u1,v1,w1),t); quad(m,s.p(u0,v0,0),s.p(u0,v0,w0),s.p(u0,v1,w1),s.p(u0,v1,0),t)
def tube(m,pts,r,n=8,t=(1,1,1),closed=False,cap=True):
    pts=[np.array(p,float) for p in pts]; SG[0]+=1; sg=SG[0]; K=len(pts); rs=r if hasattr(r,'__len__') else [r]*K
    up=None; rings=[]; nor=[]; L=0; Ls=[]
    for i,p in enumerate(pts):
        d=(pts[(i+1)%K]-pts[i-1]) if closed else pts[min(i+1,K-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d)+1e-9
        if up is None: up=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0])
        a=np.cross(d,up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,d); up=b
        k=[(math.cos(2*math.pi*j/n),math.sin(2*math.pi*j/n)) for j in range(n+1)]; N=[a*c+b*s for c,s in k]; nor.append(N); rings.append([p+q*rs[i] for q in N])
        if i: L+=np.linalg.norm(p-pts[i-1])
        Ls.append(L)
    s=TILE.get(m,2.); rng=range(K if closed else K-1)
    for i in rng:
        j=(i+1)%K; l1=Ls[j] if j else Ls[-1]+.5
        for k in range(n):
            c=2*math.pi*max(rs[i],.03)/n
            raw(m,np.array([rings[i][k],rings[i][k+1],rings[j][k+1],rings[j][k]][::-1]),np.array([[k*c,Ls[i]],[(k+1)*c,Ls[i]],[(k+1)*c,l1],[k*c,l1]][::-1])/s,np.array([nor[i][k],nor[i][k+1],nor[j][k+1],nor[j][k]][::-1]),t,sg)
    if cap and not closed:
        for i,sgn in((0,1),(K-1,-1)):
            g=rings[i]
            for k in range(0,n,2):
                q=[pts[i],g[(k+2)%n],g[k+1],g[k]]; quad(m,*(q if sgn>0 else q[::-1]),t)
def bend(pts,r=.15,k=4):
    pts=[np.array(p,float) for p in pts]; o=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        d1=(a-b); d2=(c-b); l=min(r,np.linalg.norm(d1)*.45,np.linalg.norm(d2)*.45); s=b+d1/np.linalg.norm(d1)*l; e=b+d2/np.linalg.norm(d2)*l
        for i in range(k+1): x=i/k; o.append(s*(1-x)**2+2*b*x*(1-x)+e*x*x)
    return o+[pts[-1]]
def lathe(m,c,pr,n=16,t=(1,1,1),a0=0,a1=2*math.pi,ax=None):
    "pr: (r,z) bottom to top; ax: optional 3x3 frame columns"
    SG[0]+=1; sg=SG[0]; c=np.array(c,float); s=TILE.get(m,2.); A=np.eye(3) if ax is None else ax; L=0
    sm=[]
    for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
        l=math.hypot(r1-r0,z1-z0)
        if l<1e-6: continue
        nr,nz=(z1-z0)/l,-(r1-r0)/l; SG[0]+=1
        for k in range(n):
            q=[];N=[];U=[]
            for r,z,kk,ll in((r0,z0,k,L),(r0,z0,k+1,L),(r1,z1,k+1,L+l),(r1,z1,k,L+l)):
                a=a0+(a1-a0)*kk/n; ca,sa=math.cos(a),math.sin(a); q.append(c+A@np.array([r*ca,r*sa,z])); N.append(A@np.array([nr*ca,nr*sa,nz])); U.append([a*max(r0,r1,.05)/s,ll/s])
            raw(m,np.array(q),np.array(U),np.array(N),t,SG[0])
        L+=l
def col_box(x0,y0,x1,y1): COL.append(['b',round(min(x0,x1),2),round(min(y0,y1),2),round(max(x0,x1),2),round(max(y0,y1),2)])
def col_c(x,y,r): COL.append(['c',round(x,2),round(y,2),round(r,2)])
# ---------------------------------------------------------------- windows
WARM=[(1,.62,.27),(1,.70,.38),(1,.55,.22),(.95,.78,.52),(.62,.85,.80)]
def glass(f,u0,v0,u1,v1,w,lit=None,st=9,shop=0):
    WID[0]+=1; i=WID[0]%997
    if lit is None: lit=R.random()<.46
    c=R.choice(WARM) if lit else (.05,.07,.08); k=R.uniform(.45,1.) if lit else 1; c=tuple(x*k for x in c)
    W,H=u1-u0,v1-v0
    raw('glass',np.array([f.p(u0,v0,w),f.p(u1,v0,w),f.p(u1,v1,w),f.p(u0,v1,w)]),np.array([[i*8,0],[i*8+W,0],[i*8+W,H],[i*8,H]]),np.tile(f.w,(4,1)),c,0,(.6 if shop else 1.) if lit else 0.)
    if lit and W*H>.8: AREA.append((f.p((u0+u1)/2,(v0+v1)/2,w+.05),f.w,W,H,c,5.0*k))
def frame(f,m,t,u0,v0,u1,v1,w,mu=2,mv=2,b=.055,d=.07):
    f.box(m,u0,u0+b,v0,v1,w,w+d,'bl',t); f.box(m,u1-b,u1,v0,v1,w,w+d,'br',t); f.box(m,u0+b,u1-b,v0,v0+b,w,w+d,'bdlr',t); f.box(m,u0+b,u1-b,v1-b,v1,w,w+d,'btlr',t)
    for i in range(1,mu): u=u0+(u1-u0)*i/mu; f.box(m,u-.02,u+.02,v0+b,v1-b,w,w+d*.7,'btd',t)
    for j in range(1,mv): v=v0+(v1-v0)*j/mv; f.box(m,u0+b,u1-b,v-.02,v+.02,w,w+d*.7,'blr',t)
def bay(f,m,mt,u0,u1,v0,v1,ww,wh,sill,tt,tm='trim',arch=False,lit=None,rec=.24,style=0,stone=(.75,.72,.66)):
    "one wall bay with one recessed window"
    c=(u0+u1)/2; a,b=c-ww/2,c+ww/2; s=v0+sill; h=s+wh
    f.q(m,u0,v0,a,v1,0,mt); f.q(m,b,v0,u1,v1,0,mt); f.q(m,a,v0,b,s,0,mt)
    if arch:
        r=ww/2; ah=r*.72; K=10; pts=[(c-r*math.cos(math.pi*i/K),h-ah+ah*math.sin(math.pi*i/K)) for i in range(K+1)]
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            quad(m,f.p(x0,y0),f.p(x1,y1),f.p(x1,v1),f.p(x0,v1),mt,off=f.off)
            quad(m,f.p(x0,y0,-rec),f.p(x1,y1,-rec),f.p(x1,y1),f.p(x0,y0),mt)
            q=lambda x,y,k,w:f.p(c+(x-c)*k,(h-ah)+(y-h+ah)*k,w); k1=1+.17/r
            quad('conc',q(x0,y0,1,.06),q(x1,y1,1,.06),q(x1,y1,k1,.06),q(x0,y0,k1,.06),stone); quad('conc',q(x0,y0,k1,.06),q(x1,y1,k1,.06),q(x1,y1,k1,0),q(x0,y0,k1,0),stone); quad('conc',q(x0,y0,1,-.02),q(x1,y1,1,-.02),q(x1,y1,1,.06),q(x0,y0,1,.06),stone)
        f.box('conc',c-.1,c+.1,h-.03,h+.26,0,.11,'b',stone,bev=.015); top=h-ah
        for x0,x1,k in((a,a,1),(b,b,-1)):
            (quad(m,f.p(a,s,0),f.p(a,s,-rec),f.p(a,top,-rec),f.p(a,top,0),mt) if k>0 else quad(m,f.p(b,s,-rec),f.p(b,s,0),f.p(b,top,0),f.p(b,top,-rec),mt))
    else:
        f.q(m,a,h,b,v1,0,mt)
        quad(m,f.p(a,s,0),f.p(a,s,-rec),f.p(a,h,-rec),f.p(a,h,0),mt); quad(m,f.p(b,s,-rec),f.p(b,s,0),f.p(b,h,0),f.p(b,h,-rec),mt); quad(m,f.p(a,h,-rec),f.p(b,h,-rec),f.p(b,h,0),f.p(a,h,0),mt)
        if style==0: f.prof('conc',a-.14,b+.14,[(h+.0,0),(h+.0,.07),(h+.2,.07),(h+.24,.15),(h+.3,.15),(h+.33,0)],stone)
        elif style==1:
            f.box('conc',a-.12,b+.12,h,h+.18,0,.07,'b',stone)
            quad('conc',f.p(a-.12,h+.18,.12),f.p(b+.12,h+.18,.12),f.p(c,h+.5,.12),f.p(c,h+.5,.12),stone); quad('conc',f.p(b+.12,h+.18,.12),f.p(b+.12,h+.18,0),f.p(c,h+.5,0),f.p(c,h+.5,.12),stone); quad('conc',f.p(a-.12,h+.18,0),f.p(a-.12,h+.18,.12),f.p(c,h+.5,.12),f.p(c,h+.5,0),stone); f.box('conc',a-.12,b+.12,h+.14,h+.18,.07,.12,'bt',stone)
        elif style==2: f.box('iron',a-.1,b+.1,h,h+.2,0,.04,'b',(.6,.55,.5))
    f.box('conc',a-.1,b+.1,s-.1,s,-rec,.1,'b',stone,bev=.015)
    if style!=2:
        for x in(a,b): f.box('conc',x-.07-(.03 if x==a else -.03),x+.07-(.03 if x==a else -.03),s,(h-ww*.36 if arch else h),0,.045,'bd',stone)
    glass(f,a,s,b,h,-rec+.02,lit)
    frame(f,tm,tt,a,s,b,h-(ww*.36 if arch else 0),-rec+.02,2,3 if wh>1.8 else 2)
def rail(f,u0,u1,v,w,h=1.,t=(.16,.16,.17),orn=True):
    tube('trim',[f.p(u0,v+h,w),f.p(u1,v+h,w)],.028,8,t); tube('trim',[f.p(u0,v+.1,w),f.p(u1,v+.1,w)],.018,6,t); tube('trim',[f.p(u0,v+h-.14,w),f.p(u1,v+h-.14,w)],.014,6,t)
    n=max(2,round((u1-u0)/.13))
    for i in range(n+1): u=u0+(u1-u0)*i/n; k=(i%10==0); f.box('trim',u-(.018 if k else .008),u+(.018 if k else .008),v,v+h-(0 if k else .0),w-(.018 if k else .008),w+(.018 if k else .008),'td' ,t)
    if orn:
        for i in range(0,n,2):
            u=u0+(u1-u0)*(i+1)/n; r=min(.06,(u1-u0)/n*.9); tube('trim',[f.p(u+r*math.cos(x),v+h-.14-.09+r*math.sin(x),w) for x in np.linspace(0,2*math.pi,9)[:-1]],.007,4,t,True)
def balcony(f,u0,u1,v,d=.95,t=(.16,.16,.17)):
    f.box('conc',u0,u1,v-.14,v,0,d,'b',(.55,.54,.5),bev=.02)
    for u in(u0+.2,u1-.2): f.prof('conc',u-.07,u+.07,[(v-.6,0),(v-.5,.12),(v-.32,.3),(v-.2,.62),(v-.14,.75)],(.55,.54,.5))
    rail(f,u0+.05,u1-.05,v,d-.06,1.,t)
    for u,s in((u0+.05,1),(u1-.05,-1)):
        g=f.sub(u,0,0,-90 if s>0 else 90); 
        if s>0: rail(g,-d+.06,0,v,0,1.,t,False)
        else: rail(g,0,d-.06,v,0,1.,t,False)
def ac(f,u,v):
    t=R.choice([(.62,.62,.58),(.5,.52,.5),(.6,.55,.45)]); f.box('corr',u-.42,u+.42,v,v+.6,.12,.5,'b',t,bev=.03)
    q=f.p(u-.1,v+.3,.505); ax=np.stack([f.u,np.array([0,0,1.]),f.w],1); lathe('trim',q,[(.24,0),(.24,.02),(.22,.03),(.21,0)],16,(.12,.12,.12),ax=ax); lathe('trim',q,[(.05,.01),(0,.02)],8,(.1,.1,.1),ax=ax)
    for k in range(6): a=k*math.pi/6; tube('trim',[q+ax@np.array([.22*math.cos(a),.22*math.sin(a),.015]),q-ax@np.array([.22*math.cos(a),.22*math.sin(a),-.015])],.004,4,(.1,.1,.1),cap=False)
    f.box('trim',u-.4,u-.36,v-.12,v,0,.5,'b',(.2,.2,.2)); f.box('trim',u+.36,u+.4,v-.12,v,0,.5,'b',(.2,.2,.2)); tube('trim',bend([f.p(u+.3,v+.1,.15),f.p(u+.3,v-.5,.06),f.p(u+.3,v-2.2,.06)],.1),.018,6,(.5,.48,.44))
def pipe(f,pts,r=.07,m='rust',t=(.55,.5,.45),fl=True):
    q=bend([f.p(*p) for p in pts],r*2.6); tube(m,q,r,10,t)
    if fl:
        for a,b in zip(pts,pts[1:]):
            a,b=f.p(*a),f.p(*b); L=np.linalg.norm(b-a); d=(b-a)/L
            for k in range(1,int(L/2.2)+1):
                c=a+d*k*L/(int(L/2.2)+1); tube(m,[c-d*.035,c+d*.035],r*1.45,10,tuple(x*.8 for x in t))
def lantern(c,s=1.,col=(1,.6,.25),e=22,kind=0):
    c=np.array(c,float)
    if kind==0: # brass street lantern head
        lathe('brass',c,[(.05*s,-.08*s),(.13*s,0),(.14*s,.03*s)],8,(.8,.58,.3)); lathe('glow',c,[(.118*s,.03*s),(.166*s,.36*s)],8,col); lathe('brass',c,[(.20*s,.36*s),(.20*s,.40*s),(.12*s,.5*s),(.05*s,.56*s),(.05*s,.6*s),(0,.66*s)],8,(.8,.58,.3))
        for k in range(8): a=k*math.pi/4; tube('brass',[c+np.array([.125*s*math.cos(a),.125*s*math.sin(a),.03*s]),c+np.array([.178*s*math.cos(a),.178*s*math.sin(a),.37*s])],.009*s,4,(.8,.58,.3),cap=False)
        LAMP.append((c+np.array([0,0,.2*s]),col,e,.12*s))
    elif kind==1: # hanging globe of ribbed paper-glass
        pr=[(.05*s,-.3*s)]+[(.05*s+.22*s*math.sin(math.pi*(i+.5)/18)**.8*(1 if i%2 else .955),-.3*s+.6*s*(i+.5)/18) for i in range(18)]+[(.05*s,.3*s)]
        lathe('glow',c,pr,22,col); lathe('brass',c,[(.0,-.36*s),(.06*s,-.34*s),(.07*s,-.29*s)],10,(.8,.58,.3)); lathe('brass',c,[(.07*s,.29*s),(.06*s,.34*s),(.015*s,.36*s),(.0,.46*s)],10,(.8,.58,.3)); LAMP.append((c,col,e,.2*s))
def post(x,y,h=4.2,t=(.13,.15,.15),arms=0,ang=0,e=60,col=(1,.6,.26)):
    lathe('trim',(x,y,.0),[(.24,0),(.24,.1),(.19,.16),(.19,.5),(.15,.56),(.17,.62),(.1,.7),(.075,1.),(.09,1.06),(.07,1.12),(.05,h-.5),(.08,h-.45),(.05,h-.38),(.05,h)],14,t)
    if arms==0: lantern((x,y,h+.06),1.5,col,e)
    else:
        for s in((1,-1) if arms==2 else (1,)):
            d=np.array([math.cos(ang)*s,math.sin(ang)*s,0]); b=np.array([x,y,h-.3]); tube('trim',[b,b+d*.3+[0,0,.28],b+d*.65+[0,0,.34],b+d*.95+[0,0,.22]],.026,8,t); tube('trim',[b-[0,0,.4],b+d*.35+[0,0,-.05],b+d*.5+[0,0,.26]],.014,6,t); lantern(b+d*.95+np.array([0,0,-.62]),1.25,col,e/arms); tube('trim',[b+d*.95+[0,0,.22],b+d*.95+[0,0,.12]],.012,5,t)
        lathe('trim',(x,y,h),[(.05,0),(.07,.05),(.03,.12),(0,.25)],10,t)
    col_c(x,y,.26)
def cable(a,b,sag=.5,r=.012,n=10,t=(.05,.05,.05)):
    a,b=np.array(a,float),np.array(b,float); tube('trim',[a+(b-a)*k/n-np.array([0,0,sag*4*(k/n)*(1-k/n)]) for k in range(n+1)],r,5,t,cap=False)
def sign(f,id,u,v,w,h,W=None,glow=1.,box=.1,dbl=False,e=8,fr=(.1,.1,.1)):
    x0,y0,x1,y1,asp,col=SIGNUV[id]; W=W or h*asp
    def face(g,uu):
        raw('sign',np.array([g.p(uu,v,0),g.p(uu+W,v,0),g.p(uu+W,v+h,0),g.p(uu,v+h,0)]),np.array([[x0,y1],[x1,y1],[x1,y0],[x0,y0]]),np.tile(g.w,(4,1)),(glow,)*3,0)
        if e: AREA.append((g.p(uu+W/2,v+h/2,.06),g.w,W,h,col,e*glow))
    if box: f.box('trim',u-.05,u+W+.05,v-.05,v+h+.05,w-box,w-.01,'' if dbl else 'b',fr,bev=.02)
    face(f.sub(0,0,w),u)
    if dbl: g=f.sub(u+W,0,w-box-.005,180); face(g,0)
def neon(pts,col,r=.018,closed=False,e=0):
    tube('glow',pts,r,6,tuple(c*1.25 for c in col),closed)
    if e: c=np.mean(np.array(pts),0); LAMP.append((c,col,e,.15))

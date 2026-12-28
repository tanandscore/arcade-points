# houses, shops and bars of the wider valley: every one a different design, every one with real rooms inside
import sys,time; sys.path.insert(0,'/home/claude/dwtown')
import protos,kit,town,places
from protos import *
from mathutils import Vector,Matrix
Q=kit.quad; V3=Vector; kit.WOOD|={'P','T','D','R'}
SH={};IN={};PN={}          # outside, inside, dark window backs
LOD=0; SPOT=[]; ROOM=[]; GLOW=[]
def use(d): kit.B=d
def bx(*a,**k): kit.box(*a,**k)
def Zr(a): return R_(a,4,'Z')
def bk(M,d): return M@Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1)))
def tri_area(p): return (p[1]-p[0]).cross(p[2]-p[0]).length
# a flat wall skin with holes, following any roof line; flip = seen from inside
def sheet(m,X,x0,x1,z0,g,ops=(),y=0.,flip=False,st=1.0,sc=2.,sh=.0,tn=(1,1,1),ax=0):
    if not callable(g): h=g; g=lambda x:h
    if LOD: st=max(st,2.4)
    xs={x0,x1}; 
    for o in ops: xs|={max(x0,min(x1,o[0])),max(x0,min(x1,o[1]))}
    xs=sorted(xs); xx=[]
    for a,b in zip(xs,xs[1:]):
        n=max(1,math.ceil((b-a)/st)); xx+=[a+(b-a)*i/n for i in range(n)]
    xx.append(xs[-1]); mid=(x0+x1)/2
    if any(abs(g(a+.01)-g(b-.01))>.01 for a,b in zip(xx,xx[1:])) and not any(abs(q-mid)<.02 for q in xx): xx=sorted(xx+[mid])
    for a,b in zip(xx,xx[1:]):
        if b-a<.004: continue
        zt=max(g(a+1e-3),g(b-1e-3)); zs={z0,zt}
        for o in ops:
            if o[0]<b-.003 and o[1]>a+.003: zs|={min(zt,max(z0,o[2])),min(zt,max(z0,o[3]))}
        zs=sorted(zs); zz=[]
        for c,d in zip(zs,zs[1:]):
            n=max(1,math.ceil((d-c)/st)); zz+=[(c+(d-c)*i/n,c+(d-c)*(i+1)/n) for i in range(n)]
        for c,d in zz:
            if d-c<.004 or any(o[0]<b-.003 and o[1]>a+.003 and o[2]<d-.003 and o[3]>c+.003 for o in ops): continue
            ta,tb=min(d,g(a+1e-3)),min(d,g(b-1e-3))
            if max(ta,tb)<=c+.004: continue
            ta=max(ta,c);tb=max(tb,c); k=1-sh*max(0,1-(c-z0)/.9); p=[X@V3(q) for q in((a,y,c),(b,y,c),(b,y,tb),(a,y,ta))]; uv=[(q/sc,w/sc) if not ax else (w/sc,q/sc) for q,w in((a,c),(b,c),(b,tb),(a,ta))]
            if flip: p=p[::-1];uv=uv[::-1]
            Q(m,p,uv,(k*tn[0],k*tn[1],k*tn[2]))
def limf(g,x0,x1):
    def L(z):
        n=60; a=[x0+(x1-x0)*i/n for i in range(n+1)]; k=[x for x in a if g(min(x1-1e-3,max(x0+1e-3,x)))>=z]
        return (min(k),max(k)) if k else (0,0)
    return L
def logs_(X,x0,x1,z0,g,ops,corner=.35):
    h=.27; z=z0; L=limf(g,x0,x1) if callable(g) else (lambda z:(x0,x1)); top=g if not callable(g) else max(g(x0+(x1-x0)*i/20) for i in range(21))
    sheet('daub',X,x0,x1,z0,g,ops,.02)
    if LOD:
        sheet('wood',X,x0,x1,z0,g,ops,-.08,ax=1); return
    i=0
    while z<top-.1:
        a,b=L(z+h*.7)
        for p,q in kit.cuts(a,b,[(o[0]-.04,o[1]+.04) for o in ops if o[2]<z+h*.7 and o[3]>z+h*.35]):
            e0=corner if p==x0 else 0; e1=corner if q==x1 else 0; r=kit.rnd.uniform(.128,.145); w=(q-p)+e0+e1
            k=min(1,.72+(z-z0)*.2); t=kit.tint(.16); cyl('wood',X,(p-e0,-.02,z+h/2),r,r*kit.rnd.uniform(.93,1.0),w,7,True,(t[0]*k,t[1]*k,t[2]*k),axis='x')
        z+=h; i+=1
def quoins(X,x,z0,z1,s):
    if LOD: return
    z=z0;i=0
    while z<z1-.1: w=.46 if i%2 else .3; bx('stone',X,(x+s*w/2-s*.02,.0,z+.17),(w,.12,.32),0,'+y',col=kit.tint(.2)); z+=.34;i+=1
def wall(kind,X,x0,x1,z0,g,ops):
    f=g if callable(g) else (lambda x:g)
    if kind=='clap': kit.mode_clap(X,'P',x0,x1,z0,max(f(x0+(x1-x0)*i/40) for i in range(41)) ,ops,limf(f,x0,x1) if callable(g) else None)
    elif kind in('vert','rough'): m='P' if kind=='vert' else 'woodgrey'; protos.vert(X,m,x0,x1,z0,None if callable(g) else g,ops,f if callable(g) else None)
    elif kind=='bb':
        sheet('P',X,x0,x1,z0,g,ops,-.01,sh=.25)
        if not LOD:
            n=round((x1-x0)/.36)
            for i in range(n+1):
                x=x0+(x1-x0)*i/n; x=min(x1-.03,max(x0+.03,x))
                for p,q in kit.cuts(z0,f(min(x1-1e-3,max(x0+1e-3,x))),[(o[2],o[3]) for o in ops if o[0]<x+.04 and o[1]>x-.04]): bx('P',X,(x,-.025,(p+q)/2),(.055,.03,q-p),2,'+y')
    elif kind=='log': logs_(X,x0,x1,z0,g,ops)
    elif kind in('stone','brick'): sheet(kind,X,x0,x1,z0,g,ops,0,st=.8,sh=.3)
    elif kind=='adobe': sheet('adobe',X,x0,x1,z0,g,ops,0,st=.8,sc=2.5,sh=.28)
    elif kind=='lime': sheet('plaster',X,x0,x1,z0,g,ops,0,st=.8,sc=2.5,sh=.35)
kit.mode_clap=lambda X,m,x0,x1,z0,z1,ops,lim:protos.clap(X,m,x0,x1,z0,z1,ops,lim)
THK=dict(clap=.17,vert=.15,rough=.15,bb=.15,log=.2,stone=.42,brick=.32,adobe=.44,lime=.42)
# ---------- roofs: a four cornered slope, eave a-b, ridge c-d, in frame F with x along the eave
def slope(F,mat,xa,xb,ya,za,xc,xd,yb,zb,under=True):
    L=math.hypot(yb-ya,zb-za); an=math.atan2(zb-za,yb-ya); P=lambda x,t,o=0.:F@V3((x,ya+(yb-ya)*t-math.sin(an)*o,za+(zb-za)*t+math.cos(an)*o)); ed=lambda t:(xa+(xc-xa)*t,xb+(xd-xb)*t)
    if under: p=[P(xa,0,-.05),P(xb,0,-.05),P(xd,1,-.05),P(xc,1,-.05)]; Q('wooddark',p[::-1],[(0,0),(3,0),(3,2),(0,2)],(.7,.7,.7))
    if LOD or mat=='flatq':
        n=max(1,round((xb-xa)/2.6))
        for i in range(n):
            a0,b0=xa+(xb-xa)*i/n,xa+(xb-xa)*(i+1)/n; a1,b1=xc+(xd-xc)*i/n,xc+(xd-xc)*(i+1)/n; g=kit.rnd.uniform(.74,.9); m='R' if mat in('shingle','board') else mat; Q(m,[P(a0,0,.04),P(b0,0,.04),P(b1,1,.04),P(a1,1,.04)],[(0,a0/2),(0,b0/2),(L/2,b1/2),(L/2,a1/2)] if mat!='tin' else [(a0/2,0),(b0/2,0),(b1/2,L/2),(a1/2,L/2)],(g,g,g))
        return
    if mat=='shingle':
        n=max(1,round(L/.29))
        for i in range(n):
            t0,t1=i/n-.02,min(1.0,(i+1.25)/n); a,b=ed(max(0,t0)); x=a-kit.rnd.random()*.2
            while x<b:
                w=kit.rnd.uniform(.17,.36); u,v=max(a,x),min(b,x+w-.012); x+=w
                if v-u<.03: continue
                r=kit.rnd.random(); j=kit.rnd.uniform(0,.04)/L; o=.045+kit.rnd.uniform(0,.014); c=kit.tint(.28,.05); s=kit.STR[kit.rnd.randrange(9)]; k=min(1,(v-u)/.2)
                if kit.rnd.random()<.002: continue
                q=[P(u,t0-j,o),P(v,t0-j,o),P(v,t1,o-.022),P(u,t1,o-.022)]; Q('R',q,[(s[0],r),(s[0]+(s[1]-s[0])*k,r),(s[0]+(s[1]-s[0])*k,r+.2),(s[0],r+.2)],c); Q('R',[P(u,t0-j,o-.028),P(v,t0-j,o-.028),q[1],q[0]],[(s[0],r),(s[1],r),(s[1],r+.01),(s[0],r+.01)],tuple(z*.6 for z in c))
    elif mat=='tin':
        pit=.17; nr=max(1,math.ceil(L/2.2)); 
        for r in range(nr):
            t0,t1=r/nr-(.02 if r else 0),(r+1)/nr; a0,b0=ed(max(0,t0)); a1,b1=ed(t1); n=max(2,round((b0-a0)/pit)); of=.03+.012*(r%2); sh=1.
            for i in range(n):
                if i%5==0: sh=kit.rnd.uniform(.72,1.12); w_=kit.rnd.uniform(-.06,.06)
                for h,(u,v) in enumerate(((0,.5),(.5,1))):
                    f=lambda A,B:A+(B-A); x0,x1=a0+(b0-a0)*(i+u)/n,a0+(b0-a0)*(i+v)/n; y0,y1=a1+(b1-a1)*(i+u)/n,a1+(b1-a1)*(i+v)/n; o0,o1=(of,of+.045) if h==0 else (of+.045,of)
                    Q('tin',[P(x0,t0,o0),P(x1,t0,o1),P(y1,t1,o1),P(y0,t1,o0)],[(x0/2,t0*L/2),(x1/2,t0*L/2),(y1/2,t1*L/2),(y0/2,t1*L/2)],(sh*(1+w_),sh,sh*(1-w_)))
    elif mat=='tile':
        pit=.24; nr=max(1,round(L/.42)); n=max(2,round((xb-xa)/pit))
        for r in range(nr):
            t0,t1=r/nr-.012,min(1,(r+1.1)/nr); a0,b0=ed(max(0,t0)); a1,b1=ed(t1)
            for i in range(n):
                c=kit.rnd.uniform(.72,1.15); w_=kit.rnd.uniform(-.08,.08); C=(c*(1+w_),c,c*(1-w_)); pr=None
                for h,(u,o) in enumerate(((0,.0),(.22,.075),(.5,.1),(.78,.075),(1,.0))):
                    q=(P(a0+(b0-a0)*(i+u*.93)/n,t0,o+.045),P(a1+(b1-a1)*(i+u*.93)/n,t1,o+.02),u)
                    if pr: Q('tile',[pr[0],q[0],q[1],pr[1]],[(pr[2]*.12+i*.13,r*.2),(q[2]*.12+i*.13,r*.2),(q[2]*.12+i*.13,r*.2+.2),(pr[2]*.12+i*.13,r*.2+.2)],C)
                    pr=q
    elif mat=='board':
        x=xa; 
        while x<xb-.02:
            w=min(xb-x,kit.rnd.uniform(.2,.3)); u,v=(x-xa)/(xb-xa),(x+w-.01-xa)/(xb-xa); o=.03+kit.rnd.uniform(0,.02); c=kit.tint(.22); s=kit.STR[kit.rnd.randrange(9)]; r=kit.rnd.random()
            Q('R',[P(xa+(xb-xa)*u,-.01,o),P(xa+(xb-xa)*v,-.01,o),P(xc+(xd-xc)*v,1,o),P(xc+(xd-xc)*u,1,o)],[(s[0],r),(s[1],r),(s[1],r+L/2),(s[0],r+L/2)],c); x+=w
def bargeb(X,p,q,m='T',y=-.13,w=.2):
    L=math.hypot(q[0]-p[0],q[1]-p[1]); a=math.atan2(q[1]-p[1],q[0]-p[0]); bx(m,X,((p[0]+q[0])/2,y,(p[1]+q[1])/2),(L+.03,.07,w),0,rot=('Y',-a))
def roof(M,w,d,h,kind,rise,mat,ov=.4,y0=0.,ff=0):
    """returns g_front(x), g_side(x) wall tops"""
    B=bk(M,d); A=side(M,1,w,d); C=side(M,-1,w,d); flat=lambda x:h; o=ov
    if kind=='gx':
        k=rise/(d/2)
        for F in(M,B): slope(F,mat,-w/2-o,w/2+o,-o,h-k*o,-w/2-o,w/2+o,d/2,h+rise)
        for F in(A,C): bargeb(F,(-o,h-k*o),(d/2,h+rise)); bargeb(F,(d/2,h+rise),(d+o,h-k*o))
        bx('R',M,(0,d/2,h+rise+.05),(w+2*o,.24,.05),0); g=lambda x:h+rise*(1-abs(x-d/2)/(d/2)); return flat,g,flat,(lambda x,y:h+rise*(1-abs(y-d/2)/(d/2)))
    if kind=='salt':
        r=d*.36; k=rise/r; zb=h-(d-r-0)*.0-.2; k2=(h+rise-zb)/(d-r)
        slope(M,mat,-w/2-o,w/2+o,-o,h-k*o,-w/2-o,w/2+o,r,h+rise); slope(B,mat,-w/2-o,w/2+o,-o,zb-k2*o,-w/2-o,w/2+o,d-r,h+rise)
        g=lambda y:h+rise*y/r if y<r else h+rise-(y-r)*k2
        for F,s in((A,1),(C,-1)): f=(lambda y:y) if s>0 else (lambda y:d-y); bargeb(F,(f(-o),h-k*o),(f(r),h+rise)); bargeb(F,(f(r),h+rise),(f(d+o),zb-k2*o))
        return flat,('salt',g),lambda x:zb,(lambda x,y:g(y))
    if kind=='gy':
        k=rise/(w/2)
        fa=-o if not ff else .12
        slope(A,mat,fa,d+o,-o,h-k*o,fa,d+o,w/2,h+rise); slope(C,mat,-o,d-fa,-o,h-k*o,-o,d-fa,w/2,h+rise)
        for F in((M,B) if not ff else (B,)): bargeb(F,(-w/2-o,h-k*o),(0,h+rise),y=-o+.02); bargeb(F,(0,h+rise),(w/2+o,h-k*o),y=-o+.02)
        g=lambda x:h+rise*(1-abs(x)/(w/2)); return g,flat,g,(lambda x,y:g(x))
    if kind=='hip':
        r=min(w,d)/2; k=rise/r; e=h-k*o
        for F,L in((M,w),(B,w)): slope(F,mat,-L/2-o,L/2+o,-o,e,-(L/2-r),(L/2-r),r,h+rise) if w>=d else slope(F,mat,-L/2-o,L/2+o,-o,e,-.01,.01,r,h+rise)
        for F in(A,C): slope(F,mat,-o,d+o,-o,e,(r if d>w else d/2-.01),(d-r if d>w else d/2+.01),r,h+rise)
        for F,L in((M,w),(B,w)): bx('T',F,(0,-o+.02,e-.02),(L+2*o,.06,.16),0)
        for F in(A,C): bx('T',F,(d/2,-o+.02,e-.02),(d+2*o,.06,.16),0)
        return flat,flat,flat,(lambda x,y:h+k*min(w/2-abs(x),y,d-y,r))
    if kind=='gam':
        y1=d*.17; z1=h+rise*.62; k=(z1-h)/y1
        for F in(M,B): slope(F,mat,-w/2-o,w/2+o,-.25,h-.25*k*.6,-w/2-o,w/2+o,y1,z1); slope(F,mat,-w/2-o,w/2+o,y1,z1,-w/2-o,w/2+o,d/2,h+rise)
        g=lambda y:h+(z1-h)*min(y,d-y)/y1 if min(y,d-y)<y1 else z1+(h+rise-z1)*(min(y,d-y)-y1)/(d/2-y1)
        for F in(A,C): [bargeb(F,p,q) for p,q in(((-.25,h-.15*k),(y1,z1)),((y1,z1),(d/2,h+rise)),((d/2,h+rise),(d-y1,z1)),((d-y1,z1),(d+.25,h-.15*k)))]
        return flat,g,flat,(lambda x,y:g(y))
    if kind=='shed': # high at the front, falling to the back
        slope(B,mat,-w/2-o,w/2+o,-o,h-rise*o/d,-w/2-o,w/2+o,d+o,h+rise*(1+o/d)); g=lambda y:h+rise*(1-y/d)
        return (lambda x:h+rise),('salt',g),flat,(lambda x,y:g(y))
    if kind=='flat': 
        bx('R' if mat!='adobe' else 'adobe',M,(0,d/2,h-.05),(w-.2,d-.2,.12),0,scale=2.5,col=(.8,.78,.74)); return (lambda x:h+.45),(lambda x:h+.45),(lambda x:h+.45),(lambda x,y:h)
def chim(M,x,y,z0,z1,m='brick',s=.62):
    c=M@T_((x,y,0)); 
    for f in range(4): sheet(m,c@Zr(f*math.pi/2),-s/2,s/2,z0,z1,(),-s/2,st=.7)
    bx(m,c,(0,0,z1+.05),(s+.16,s+.16,.12)); bx('inside',c,(0,0,z1+.115),(s*.55,s*.55,.02))
def chimx(M,s,w,y,h,top,m='stone'): # against an end wall, wide at the hearth
    X=side(M,s,w,0)@(Matrix() if s>0 else Matrix()); c=M@T_((s*(w/2+.34),y,0))
    for f in range(4):
        F=c@Zr(f*math.pi/2); a,b=(.75,.36) if f%2==0 else (.36,.75); sheet(m,F,-a,a,-.3,1.7,(),-b,st=.7); 
        a2,b2=(.42,.32) if f%2==0 else (.32,.42); sheet(m,F,-a2,a2,2.15,top,(),-b2,st=.7); Q(m,[F@V3(q) for q in((-a,-b,1.7),(a,-b,1.7),(a2,-b2,2.15),(-a2,-b2,2.15))],[(0,0),(.7,0),(.55,.25),(.15,.25)],(.95,.95,.95))
    bx(m,c,(0,0,top+.05),(.98,.78,.13)); bx('inside',c,(0,0,top+.12),(.5,.36,.02))
def stovepipe(M,x,y,z0,z1): cyl('iron',M,(x,y,z0),.085,.085,z1-z0,9); cyl('iron',M,(x,y,z1),.16,.03,.14,9)
# ---------- openings
def win(X,o,trim='T',t=.17,**k):
    use(SH); kit.window(X,o,trim,back=False,**k) if not LOD else winL2(X,o,trim); 
    if LOD: return
    use(PN); kit.panel('winp',X,o[0]-.02,o[1]+.02,.10,o[2]-.02,o[3]+.02); use(SH)
def winL2(M,o,trim):
    x0,x1,z0,z1=o; w=x1-x0; cx=(x0+x1)/2; h=z1-z0
    for x in(x0-.05,x1+.05): protos._box(trim,M,(x,-.05,z0+h/2),(.13,.07,h),2,'+y -z +z')
    protos._box(trim,M,(cx,-.07,z1+.1),(w+.34,.12,.2),0,'+y'); protos._box(trim,M,(cx,-.08,z0-.03),(w+.3,.16,.07),0,'+y'); protos._box(trim,M,(cx,.03,z0+h/2),(w,.05,.07),0,'+y'); protos._box(trim,M,(cx,.03,z0+h/2),(.04,.04,h),2,'+y')
    kit.panel('winp',M,x0,x1,.06,z0,z1)
def reveal(X,o,t,m,floor=True):
    a,b,c,d=o
    if LOD: return
    for p,uv in(([(a,0,c),(a,t,c),(a,t,d),(a,0,d)],0),([(b,t,c),(b,0,c),(b,0,d),(b,t,d)],0),([(a,0,d),(a,t,d),(b,t,d),(b,0,d)],1),([(a,t,c),(a,0,c),(b,0,c),(b,t,c)],1)):
        k=[X@V3(q) for q in p]
        if X.to_3x3().determinant()<0: k=k[::-1]
        Q(m,k,[(0,0),(t/2,0),(t/2,.8),(0,.8)],(.8,.8,.8))
def odoor(X,o,t,open_=1,glass=True,sg=1,batw=False):
    x0,x1,z0,z1=o; w=x1-x0; cx=(x0+x1)/2
    for x in(x0-.06,x1+.06): bx('T',X,(x,-.05,(z0+z1)/2),(.15,.08,z1-z0),2,'+y')
    bx('T',X,(cx,-.06,z1+.1),(w+.34,.1,.2),0); bx('T',X,(cx,-.1,z1+.22),(w+.5,.2,.05),0)
    if LOD: kit.panel('inside',X,x0,x1,.1,z0,z1); return
    bx('wooddark',X,(cx,t/2,z0+.012),(w,t+.06,.024),0)
    if batw:
        for s in(-1,1):
            Y=X@T_((cx+s*w/2,t*.5,0))@Zr(s*kit.rnd.uniform(1.15,1.35)); L=w/2-.03; c=-s*L/2
            for e in(-1,1): bx('D',Y,(c+e*(L/2-.05),0,z0+1.2),(.09,.04,1.2),2)
            for q in(.62,1.2,1.78): bx('D',Y,(c,0,z0+q),(L-.1,.035,.1),0)
            k=z0+.7
            while k<z0+1.74: bx('D',Y,(c,0,k),(L-.16,.012,.055),0,rot=('X',.7)); k+=.07
        return
    lw=w if w<1.3 else w/2
    for s in((sg,) if w<1.3 else(-1,1)):
        Y=X@T_((cx+s*(w/2-.02),t+.03,0))@Zr(-s*1.52); c=-s*lw/2; H=z1-z0
        bx('D',Y,(c,0,z0+H/2),(lw-.03,.036,H-.02),2)
        for f in(-1,1):
            for e in(-1,1): bx('D',Y,(c+e*(lw/2-.08),f*.026,z0+H/2),(.11,.02,H-.03),2)
            for q in(z0+.12,z0+H*.42,z1-.1): bx('D',Y,(c,f*.026,q),(lw-.24,.02,.14),0)
        if glass: kit.panel('glass',Y,c-lw/2+.14,c+lw/2-.14,-.04,z0+H*.42+.08,z1-.18)
        cyl('brass',Y,(c-s*(lw/2-.08),-.07,z0+1.0),.03,.03,.14,8,axis='y')
# ---------- inside skins
def inner(X,x0,x1,z0,zt,ops,t,style,wains=0,trim='wood'):
    """X is the outside frame of this wall; draw its inner face at depth t"""
    use(IN); Y=X@T_((0,t,0))@Zr(math.pi); o2=[(-b,-a,c,d) for a,b,c,d in ops]; a,b=-x1,-x0
    def skin(z0,z1,st):
        if st=='log': logs_(Y@T_((0,.0,0)),a,b,z0,z1,o2,0)
        elif st in('plaster','wallA','wallB','wallC','adobe','stone','brick'): sheet(st,Y,a,b,z0,z1,o2,0,st=.9,sc=1.6 if st[:4]=='wall' else 2.2,sh=.12)
        else: protos.vert(Y,st,a,b,z0,z1,o2,None,.24)
    if wains: skin(z0,z0+wains,trim if trim not in('T',) else 'T'); skin(z0+wains,zt,style)
    else: skin(z0,zt,style)
    if wains:
        for p,q in kit.cuts(a,b,[(o[0]-.1,o[1]+.1) for o in o2 if o[2]<z0+wains+.05]): bx(trim,Y,((p+q)/2,-.03,z0+wains),(q-p,.05,.06),0,'+y')
    if style not in('log','adobe','stone'):
        for p,q in kit.cuts(a,b,[(o[0]-.1,o[1]+.1) for o in o2 if o[2]<z0+.2]): bx(trim,Y,((p+q)/2,-.025,z0+.07),(q-p,.04,.14),0,'+y')
    for o in o2:
        w=o[1]-o[0]; c=(o[0]+o[1])/2
        if style!='adobe':
            for s in(-1,1): bx(trim,Y,(c+s*(w/2+.05),-.03,(o[2]+o[3])/2),(.11,.05,o[3]-o[2]+.02),2,'+y')
            bx(trim,Y,(c,-.035,o[3]+.06),(w+.26,.06,.12),0,'+y')
        if o[2]>z0+.3: bx(trim,Y,(c,-.05,o[2]-.03),(w+.26,.12,.05),0,'+y')
    use(SH)
# ---------- furniture. a room R: x0,x1,y0,y1 inner faces, f floor, h ceiling
class Rm: pass
def spot(k,x,y,dx,dy,z=0.): SPOT.append([k,x,y,z,math.atan2(dx,-dy)])
def lampl(p,e=40): GLOW.append((V3(p),e))
def hang(R,x,y,e=70,ring=0):
    z=R.h-.95 if R.h-R.f>2.6 else R.h-.7; cyl('iron',I,(x,y,z+.2),.008,.008,R.h-z-.2,5,False)
    if ring:
        X=T_((x,y,z)); n=16; r=.45
        for i in range(n): bx('wood',X@Zr((i+.5)*math.tau/n),(r,0,0),(.05,2*r*math.tan(math.pi/n)+.01,.05),1)
        for i in range(2): bx('wood',X@Zr(i*1.57),(0,0,0),(2*r,.03,.03),0)
        for i in range(4): town.oil(X@Zr(i*1.57+.4),r,0,.03)
    else: town.oil(I,x,y,z); cyl('iron',I,(x,y,z+.28),.2,.04,.09,12,False)
    lampl((x,y,z+.12),e)
def seat(X,k='sit'): # chair in frame X, and the place to sit
    town.chair(X); p=X@V3((0,0,0)); d=X.to_3x3()@V3((0,-1,0)); spot(k,p.x,p.y,d.x,d.y)
def tabler(R,x,y,n=4,a0=.3,r=.5,k='sit',cards=0,cups=1):
    X=T_((x,y,R.f)); cyl('wood',X,(0,0,.72),r,r,.04,18); cyl('wooddark',X,(0,0,.08),.06,.05,.65,8); [bx('wooddark',X@Zr(q*1.57),(.18,0,.05),(.38,.07,.07),0) for q in range(4)]
    for i in range(n): a=a0+i*math.tau/n; seat(X@T_(((r+.28)*math.cos(a),(r+.28)*math.sin(a),0))@Zr(a-math.pi/2),k)
    if cups: town.bottle(X,.05,.1,.762); town.tumbler(X,.24,.1,.762); town.tumbler(X,-.22,-.16,.762)
    if cards:
        for q in range(12): a=kit.rnd.random()*6.28; s=kit.rnd.uniform(.08,.36); bx('linen',X@T_((s*math.cos(a),s*math.sin(a),.764+q*.0006))@Zr(kit.rnd.random()*3),(0,0,0),(.062,.088,.0006),0,'-z')
def tableq(R,x,y,w=1.5,d=.8,a=0,n=2,set_=1,cl=0):
    X=T_((x,y,R.f))@Zr(a); planks(X,'wood',-w/2,w/2,-d/2,d/2,.76,.2,.04); [bx('wood',X,(s*(w/2-.09),q*(d/2-.09),.36),(.07,.07,.72),2) for s in(-1,1) for q in(-1,1)]; [bx('wood',X,(0,q*(d/2-.09),.67),(w-.2,.03,.1),0) for q in(-1,1)]
    if cl: bx('linen',X,(0,0,.768),(w*.98,d*1.02,.008),0)
    P=[(-w/4,-1),(w/4,1),(w/4,-1),(-w/4,1)] if w>1.2 else [(0,-1),(0,1)]
    for i in range(n): px,s=P[i%len(P)]; seat(X@T_((px,s*(d/2+.2),0))@Zr(0 if s>0 else math.pi))
    if set_:
        for i in range(min(n,3)): px,s=P[i%len(P)]; cyl('tinw',X,(px,s*d*.27,.762),.09,.11,.018,12); cyl('tinw',X,(px+.17,s*d*.2,.762),.035,.035,.08,9)
        town.oil(X,0,0,.762); p=X@V3((0,0,.95)); lampl(p,16)
def bed(R,x,y,a=0,w=1.05,k='bed',iron=0,q=None):
    X=T_((x,y,R.f))@Zr(a); L=2.0; m='iron' if iron else 'wood'  # head at +y
    if iron:
        for y_,h in((L/2,1.15),(-L/2,.8)):
            for s in(-1,1): cyl('iron',X,(s*w/2,y_,0),.02,.02,h,7); cyl('brass',X,(s*w/2,y_,h),.03,.03,.04,8)
            for z in(h-.05,.42): cyl('iron',X,(-w/2,y_,z),.013,.013,w,6,axis='x')
            for i in range(1,7): cyl('iron',X,(-w/2+w*i/7,y_,.42),.007,.007,h-.47,5,False)
    else:
        for y_,h in((L/2,1.0),(-L/2,.62)): [bx('wood',X,(s*w/2,y_,h/2),(.08,.08,h),2) for s in(-1,1)]; bx('wood',X,(0,y_,h*.72),(w,.04,h*.45),0)
    bx(m if not iron else 'wooddark',X,(0,0,.3),(w,L-.06,.12),1); bx('linen',X,(0,0,.44),(w-.04,L-.1,.18),1,j=.01); bx('quilt',X,(0,-.28,.505),(w+.03,L-.62,.1),0,j=.012,scale=1.2,col=q or (1,1,1)); bx('linen',X,(0,L/2-.28,.6),(w*.72,.36,.13),0,j=.02)
    p=X@V3((w/2+.45,.0,0)); r=X@V3((0,0,0)); spot(k,p.x,p.y,r.x-p.x,r.y-p.y)
def bunk(R,x,y,a=0):
    X=T_((x,y,R.f))@Zr(a)
    for z in(.35,1.25): bx('wood',X,(0,0,z),(.85,2.0,.08),1); bx('linen',X,(0,0,z+.1),(.8,1.9,.12),1,j=.01); bx('burlap',X,(0,-.25,z+.17),(.84,1.4,.05),0,col=kit.tint(.3)); bx('linen',X,(0,.75,z+.2),(.5,.3,.1),0,j=.02)
    [bx('wood',X,(s*.43,q*1.0,.95),(.08,.08,1.9),2) for s in(-1,1) for q in(-1,1)]; p=X@V3((.85,0,0)); r=X@V3((0,0,0)); spot('bed',p.x,p.y,r.x-p.x,r.y-p.y)
def shelf(R,x,y,a,w=1.6,h=2.0,rows=4,kind='mix',d=.32): # against wall, front faces local -y
    X=T_((x,y,R.f))@Zr(a); [bx('wood',X,(s*(w/2-.02),0,h/2),(.04,d,h),2) for s in(-1,1)]; bx('wooddark',X,(0,d/2-.01,h/2),(w,.02,h),2)
    for i in range(rows+1):
        z=.12+(h-.16)*i/rows; bx('wood',X,(0,0,z),(w-.04,d,.03),0)
        if i==rows: break
        gap=(h-.16)/rows; u=-w/2+.1
        while u<w/2-.1:
            k=kind if kind!='mix' else kit.rnd.choice(('tin','jar','box','bot','sack','cloth')); u+=item(X,k,u,-.02,z+.015,gap,w/2-u-.06)+kit.rnd.uniform(.01,.05)
def lab(): return (kit.rnd.randrange(4)/4,kit.rnd.randrange(4)/4)
def item(X,k,u,y,z,gap,room):
    r=kit.rnd
    if k=='tin': q=.045; h=r.uniform(.1,.14); n=r.choice((1,1,2)); [gcyl(X,u+q,y,z+i*h,q,h-.004) for i in range(n) if (i+1)*h<gap-.05]; return 2*q+.01
    if k=='jar': q=.05; h=.16; cyl('bottle',X,(u+q,y,z),q,q,h,9,True,r.choice(((1.1,.6,.2),(.7,.25,.15),(.5,.7,.35),(1.1,1.0,.8)))); cyl('linen',X,(u+q,y,z+h),q*1.05,q*.9,.03,9); return 2*q+.02
    if k=='box':
        w=min(r.uniform(.16,.3),room); h=r.uniform(.12,min(.26,gap-.06)); 
        if w<.08: return .1
        gbox(X,u+w/2,y,z+h/2,w,.22,h); return w
    if k=='bot': town.bottle(X,u+.04,y,z); return .09
    if k=='sack': 
        if room<.3: return .3
        kit.sack(X,u+.17,y,z,0,.5); return .34
    if k=='cloth':
        w=min(.42,room); 
        if w<.2: return .3
        for i in range(3):
            if (i+1)*.09<gap-.04: bx('linen',X,(u+w/2,y,z+.045+i*.09),(w,.24,.08),0,j=.006,col=r.choice(((.9,.35,.3),(.4,.55,.8),(.95,.85,.6),(.45,.6,.42),(.8,.8,.8),(.6,.42,.6))))
        return w
    if k=='book': 
        w=r.uniform(.03,.055); h=r.uniform(.17,.24); c=r.choice(((.5,.2,.14),(.2,.28,.2),(.2,.24,.36),(.5,.36,.18),(.25,.18,.14))); bx('cloth',X,(u+w/2,y,z+h/2),(w,.16,h),2,col=c); return w-.02
    if k=='plate': cyl('tinw',X,(u+.12,y+.08,z+.13),.11,.11,.015,12,True,(1.5,1.5,1.45),axis='y'); return .25
    if k=='gun': return .2
    return .2
def gcyl(X,x,y,z,r,h):
    u,v=lab(); n=9; a=[(x+r*math.cos(t*math.tau/n),y+r*math.sin(t*math.tau/n)) for t in range(n)]
    for i in range(n):
        p,q=a[i],a[(i+1)%n]; s0,s1=(i/n*.5)%.25,((i+1)/n*.5)%.25 or .25; 
        if s1<s0: s1=.25
        Q('goods',[X@V3((*p,z)),X@V3((*q,z)),X@V3((*q,z+h)),X@V3((*p,z+h))],[(u+s0,v+.01),(u+s1,v+.01),(u+s1,v+.24),(u+s0,v+.24)])
    Q('tinw',[X@V3((*p,z+h)) for p in a],[(0,0)]*n)
def gbox(X,x,y,z,w,d,h):
    u,v=lab(); C=[X@V3((x+sx*w/2,y+sy*d/2,z+sz*h/2)) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; uv=[(u+.005,v+.005),(u+.245,v+.005),(u+.245,v+.245),(u+.005,v+.245)]; k=kit.rnd.uniform(.85,1.1)
    for i in((0,1,5,4),(1,2,6,5),(3,0,4,7)): Q('goods',[C[j] for j in i],uv,(k,k,k))
    Q('wood',[C[j] for j in(4,5,6,7)],[(0,0),(.1,0),(.1,.1),(0,.1)])
def counter(R,x,y,a,L=3.,d=.6,h=1.0,front='wood',top='wood',keep=1,k='shop',glassc=0): # customer side is local -y
    X=T_((x,y,R.f))@Zr(a); n=max(2,round(L/.5))
    for i in range(n): bx(front,X,(-L/2+(i+.5)*L/n,-d/2+.02,h/2),(L/n-.012,.035,h-.04),2)
    for s in(-1,1): bx(front,X,(s*(L/2-.02),0,h/2),(.04,d,h),2)
    bx(front,X,(0,-d/2-.01,.08),(L,.05,.16),0); bx(top,X,(0,0,h+.02),(L+.1,d+.1,.05),0)
    if keep: p=X@V3((0,d/2+.42,0)); q=X@V3((0,0,0)); spot('keep',p.x,p.y,q.x-p.x,q.y-p.y)
    p=X@V3((.0,-d/2-.45,0)); q=X@V3((0,0,0)); spot(k,p.x,p.y,q.x-p.x,q.y-p.y); return X
def scale(X,x,y,z): bx('iron',X,(x,y,z+.03),(.3,.16,.06),0); cyl('brass',X,(x,y,z+.06),.015,.015,.26,7); cyl('brass',X,(x-.2,y,z+.3),.01,.01,.4,6,axis='x'); [cyl('brass',X,(x+s*.19,y,z+.12),.03,.08,.03,10) for s in(-1,1)]
def till(X,x,y,z): bx('brass',X,(x,y,z+.12),(.32,.3,.24),0,col=(.8,.75,.7)); bx('brass',X,(x,y+.06,z+.3),(.32,.1,.16),0,rot=('X',-.3)); bx('linen',X,(x,y-.1,z+.2),(.24,.02,.04),0)
def barc(R,x,y,a,L=4.2,back=1,stools=4,mir=1): # a bar; customers at local -y, shelves behind at +y .95
    X=counter(R,x,y,a,L,.6,1.08,'wooddark','wood',1,'bar'); f=R.f; cyl('brass',X,(-L/2+.05,-.42,.2),.02,.02,L-.1,8,axis='x')
    for i in range(3): town.tumbler(X,-L/2+.6+i*L/3.4,-.1,1.13)
    town.bottle(X,-.3,.05,1.13); town.bottle(X,L*.3,.08,1.13); town.oil(X,L/2-.25,.05,1.13); p=X@V3((L/2-.25,.05,1.4)); lampl(p,26)
    for i in range(stools):
        u=-L/2+.5+i*(L-1.)/max(1,stools-1); Y=X@T_((u,-.75,0)); cyl('wooddark',Y,(0,0,.70),.17,.17,.045,12); [cyl('wooddark',Y@Zr(k*1.57)@T_((.05,0,.7))@R_(2.98,4,'Y'),(0,0,0),.02,.02,.71,5,False) for k in range(4)]; p=X@V3((u,-.72,0)); q=X@V3((u,0,0)); spot('stool',p.x,p.y,q.x-p.x,q.y-p.y)
    if back:
        W=X@T_((0,1.28,0)); bx('wooddark',W,(0,0,.45),(L,.34,.9),0); bx('wood',W,(0,0,.92),(L+.1,.42,.05),0)
        for z in(1.36,1.78): bx('wood',W,(0,.05,z),(L,.24,.035),0)
        for u in(-L/2,-.75,.75,L/2): bx('wood',W,(u,.05,1.55),(.07,.28,1.3),2)
        bx('wood',W,(0,.0,2.22),(L+.2,.36,.12),0)
        for z in(.945,1.38,1.8):
            u=-L/2+.12
            while u<L/2-.1:
                if mir and abs(u)<.72 and z<2: u+=.1; continue
                if kit.rnd.random()<.9: town.bottle(W,u,.02+kit.rnd.uniform(-.04,.04),z)
                u+=kit.rnd.uniform(.1,.2)
        if mir: kit.panel('mirror',W,-.7,.7,-.02,1.0,2.1); [bx('brass',W,(s*.72,-.03,1.55),(.05,.05,1.2),2) for s in(-1,1)]
    return X
def stove(R,x,y,pipe=1):
    X=T_((x,y,R.f)); [cyl('iron',X@Zr(k*2.09+.5),(.18,0,0),.02,.025,.2,6,False) for k in range(3)]; cyl('iron',X,(0,0,.18),.23,.27,.32,14,False); cyl('iron',X,(0,0,.5),.27,.2,.32,14); cyl('iron',X,(0,0,.82),.13,.1,.06,12)
    bx('lit',X,(0,-.262,.36),(.18,.02,.12),0,'+y'); cyl('iron',X,(0,0,.85),.07,.07,R.h-R.f-.83,10,False); lampl(X@V3((0,-.5,.4)),10); spot('warm',x,y-.85,0,1)
def cookst(R,x,y,a): # cooking stove against a wall
    X=T_((x,y,R.f))@Zr(a); bx('iron',X,(0,0,.45),(.95,.6,.55),0); [bx('iron',X,(s*.4,q*.22,.09),(.06,.06,.18),2) for s in(-1,1) for q in(-1,1)]; bx('iron',X,(0,0,.74),(1.02,.68,.04),0); bx('iron',X,(0,.24,1.15),(1.0,.18,.05),0); [bx('iron',X,(s*.46,.27,.95),(.04,.06,.4),2) for s in(-1,1)]
    bx('lit',X,(-.22,-.305,.42),(.24,.02,.12),0,'+y'); bx('iron',X,(.2,-.31,.45),(.36,.02,.3),0); cyl('iron',X,(.25,-.05,.76),.13,.14,.15,12,False); cyl('iron',X,(.25,-.05,.91),.14,.03,.04,12); cyl('tinw',X,(-.22,.0,.76),.1,.06,.18,10); cyl('iron',X,(.3,.2,.76),.07,.07,R.h-R.f-.74,9,False); p=X@V3((0,-.6,.5)); lampl(p,10); p=X@V3((0,-.75,0)); spot('cook',p.x,p.y,*(X.to_3x3()@V3((0,1,0))).xy)
def hearth(R,x,y,a,m='stone',w=1.7): # fireplace, front local -y, its back on the wall
    X=T_((x,y,R.f))@Zr(a); sheet(m,X,-w/2,w/2,0,1.45,[(-w*.27,w*.27,0,.85)],-.42,st=.7); [sheet(m,X@T_((s*w/2,-.42 if s>0 else 0,0))@Zr(s*math.pi/2),0,.42,0,1.45,(),0,st=.7) for s in(-1,1)]; bx('wood',X,(0,-.25,1.5),(w+.3,.62,.1),0); sheet(m,X,-w*.33,w*.33,1.5,R.h-R.f,(),-.3,st=.7); [sheet(m,X@T_((s*w*.33,-.3 if s>0 else 0,0))@Zr(s*math.pi/2),0,.3,1.5,R.h-R.f,(),0) for s in(-1,1)]
    kit.panel('inside',X,-w*.27,w*.27,-.06,0,.85); [Q('stone',[X@V3(q) for q in((s*w*.27,-.42,0),(s*w*.27,-.06,0),(s*w*.27,-.06,.85),(s*w*.27,-.42,.85))][::s],[(0,0),(.2,0),(.2,.4),(0,.4)],(.35,.32,.3)) for s in(-1,1)]; bx(m,X,(0,-.62,.03),(w+.2,.5,.06),0)
    for i in range(3): cyl('wooddark',X,(-.28,-.2-.06*i,.06+.09*(i%2)),.055,.05,.56,7,axis='x',col=(.4,.35,.3))
    bx('lit',X,(0,-.24,.13),(.42,.16,.05),0,col=(3,3,3)); bx('lit',X,(.05,-.22,.24),(.2,.06,.16),0,col=(4,4,4)); p=X@V3((0,-.75,.45)); lampl(p,34)
    for u,k in((-.6,0),(-.35,1),(.5,0),(.65,2)): (cyl('brass',X,(u*w/1.7,-.25,1.55),.035,.02,.16,9) if k==0 else town.bottle(X,u*w/1.7,-.25,1.55) if k==1 else cyl('tinw',X,(u*w/1.7,-.25,1.55),.06,.06,.12,10))
    p=X@V3((0,-1.25,0)); spot('warm',p.x,p.y,*(X.to_3x3()@V3((0,1,0))).xy)
def rug(R,x,y,w,d,a=0,c=(1,1,1)): X=T_((x,y,R.f+.012))@Zr(a); Q('rug',[X@V3(q) for q in((-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0))],[(0,0),(1,0),(1,1),(0,1)],c)
def armch(R,x,y,a,c=(.6,.25,.2)):
    X=T_((x,y,R.f))@Zr(a); bx('cloth',X,(0,-.02,.36),(.6,.58,.2),0,j=.02,col=c); bx('cloth',X,(0,.3,.72),(.62,.14,.72),0,j=.03,col=c); [bx('cloth',X,(s*.34,.0,.48),(.13,.6,.34),1,j=.02,col=c) for s in(-1,1)]; [cyl('wooddark',X,(s*.28,q*.24,0),.025,.035,.26,7) for s in(-1,1) for q in(-1,1)]; p=X@V3((0,-.04,0)); d=X.to_3x3()@V3((0,-1,0)); spot('sit',p.x,p.y,d.x,d.y)
def cupb(R,x,y,a,w=1.1,h=1.95,c='wood'):
    X=T_((x,y,R.f))@Zr(a); bx(c,X,(0,0,h/2),(w,.48,h),2); [bx(c,X,(s*w/4,-.25,h/2+.04),(w/2-.04,.03,h-.2),2) for s in(-1,1)]; [bx(c,X,(s*w/4,-.27,z),(w/2-.2,.02,h*.32),2,col=(.8,.8,.8)) for s in(-1,1) for z in(h*.28,h*.72)]; [cyl('brass',X,(s*.06,-.3,h*.5),.018,.018,.04,7,axis='y') for s in(-1,1)]; bx(c,X,(0,-.02,h+.03),(w+.12,.56,.07),0)
def desk(R,x,y,a,w=1.5,ch=1):
    X=T_((x,y,R.f))@Zr(a); bx('wood',X,(0,0,.76),(w,.75,.045),0); [bx('wooddark',X,(s*(w/2-.22),0,.37),(.4,.68,.72),2) for s in(-1,1)]; [bx('wood',X,(s*(w/2-.22),.35,z),(.34,.02,.18),0) for s in(-1,1) for z in(.17,.4,.62)]; bx('wooddark',X,(0,-.32,.45),(w-.8,.03,.55),0)
    town.oil(X,w/2-.2,-.1,.785); lampl(X@V3((w/2-.2,-.1,1.0)),18); [bx('linen',X@T_((kit.rnd.uniform(-.4,.2),kit.rnd.uniform(-.1,.2),.786+i*.002))@Zr(kit.rnd.uniform(-.5,.5)),(0,0,0),(.21,.29,.002),0,'-z') for i in range(5)]; bx('cloth',X,(-w/2+.25,-.1,.83),(.2,.27,.08),0,col=(.4,.2,.15)); cyl('bottle',X,(.12,-.15,.785),.03,.03,.05,8)
    if ch: seat(X@T_((0,.75,0)),'keepsit')
    return X
def washst(R,x,y,a): X=T_((x,y,R.f))@Zr(a); bx('wood',X,(0,0,.4),(.6,.42,.76),2); bx('wood',X,(0,0,.8),(.68,.48,.04),0); cyl('linen',X,(0,0,.82),.1,.19,.1,14); cyl('linen',X,(.2,.1,.82),.06,.08,.2,10); kit.panel('mirror',X,-.2,.2,.19,1.15,1.65); [bx('wood',X,(s*.23,.2,1.4),(.05,.04,.6),2) for s in(-1,1)]; [bx('wood',X,(0,.2,z),(.5,.04,.05),0) for z in(1.12,1.68)]
def trunk(R,x,y,a): X=T_((x,y,R.f))@Zr(a); bx('wooddark',X,(0,0,.24),(.85,.48,.46),0); cyl('wooddark',X,(-.425,0,.46),.24,.24,.85,12,True,axis='x'); [bx('iron',X,(s*.3,0,.25),(.05,.5,.5),2) for s in(-1,1)]
def pic(X,x,z,w=.55,i=None): # framed picture on inner wall frame X
    i=kit.rnd.randrange(6) if i is None else i; u,v=(i%4)/4,(i//4)/2; h=w*.75; Q('pics',[X@V3(q) for q in((x-w/2,-.03,z-h/2),(x+w/2,-.03,z-h/2),(x+w/2,-.03,z+h/2),(x-w/2,-.03,z+h/2))],[(u,v),(u+.25,v),(u+.25,v+.5),(u,v+.5)])
    for s in(-1,1): bx('wooddark',X,(x,-.03,z+s*h/2),(w+.08,.05,.05),0); bx('wooddark',X,(x+s*w/2,-.03,z),(.05,.05,h),2)
def pegs(X,x,z): 
    bx('wood',X,(x,-.02,z),(.9,.03,.09),0); [cyl('wood',X,(x+q,-.1,z),.012,.012,.1,6,axis='y') for q in(-.33,0,.33)]; bx('cloth',X,(x-.33,-.1,z-.45),(.36,.1,.85),2,j=.03,col=(.3,.25,.2)); cyl('cloth',X,(x+.33,-.1,z+.0),.17,.17,.015,12,True,(.35,.28,.2),axis='y'); cyl('cloth',X,(x+.33,-.2,z+.0),.08,.09,.1,10,True,(.35,.28,.2),axis='y')
def pianoo(R,x,y,a):
    X=T_((x,y,R.f))@Zr(a); bx('wooddark',X,(0,.08,.62),(1.5,.45,1.24),0); bx('wood',X,(0,.05,1.26),(1.58,.56,.05),0); bx('wooddark',X,(0,-.27,.70),(1.46,.30,.10),0); bx('linen',X,(0,-.30,.757),(1.26,.17,.02),0)
    for k in range(36):
        if k%7 not in(2,6): bx('inside',X,(-.60+k*.0342,-.265,.775),(.016,.10,.02),1,col=(1,1,1))
    [bx('wood',X,(s*.70,-.34,.36),(.08,.10,.70),2) for s in(-1,1)]; bx('linen',X,(0,-.13,1.0),(.42,.02,.28),0); cyl('wood',X,(0,-.85,.46),.18,.18,.05,12); cyl('wooddark',X,(0,-.85,.0),.10,.04,.46,8); town.oil(X,-.55,.02,1.285); lampl(X@V3((-.55,.02,1.5)),20); p=X@V3((0,-.85,0)); d=X.to_3x3()@V3((0,1,0)); spot('piano',p.x,p.y,d.x,d.y)
def bench(R,x,y,a,L=1.8,back=1,k='sit'):
    X=T_((x,y,R.f))@Zr(a); bx('wood',X,(0,0,.45),(L,.38,.05),0); [bx('wood',X,(s*(L/2-.12),0,.22),(.06,.34,.43),1) for s in(-1,1)]
    if back: bx('wood',X,(0,.2,.8),(L,.035,.26),0); [bx('wood',X,(s*(L/2-.12),.2,.62),(.06,.05,.66),2) for s in(-1,1)]
    n=max(1,int(L/.85)); d=X.to_3x3()@V3((0,-1,0))
    for i in range(n): p=X@V3((-L/2+(i+.5)*L/n,0,0)); spot(k,p.x,p.y,d.x,d.y)
def part(R,y,dx,style,h=None): # wall across the room with a doorway
    o=(dx-.5,dx+.5,R.f,R.f+2.15); h=R.h
    for F,q in((T_((0,y-.05,0)),0),(T_((0,y+.05,0))@Zr(math.pi),1)): 
        op=[o] if not q else [(-o[1],-o[0],o[2],o[3])]; a,b=(R.x0,R.x1) if not q else (-R.x1,-R.x0)
        if style in('log',): style='woodgrey'
        if style in('plaster','wallA','wallB','wallC','adobe'): sheet(style,F,a,b,R.f,h,op,0,st=.9,sc=1.6 if style[:4]=='wall' else 2.2)
        else: protos.vert(F,style,a,b,R.f,h,op,None,.24)
        c=(op[0][0]+op[0][1])/2; [bx('wood',F,(c+s*.55,-.02,R.f+1.08),(.11,.05,2.16),2) for s in(-1,1)]; bx('wood',F,(c,-.02,R.f+2.21),(1.22,.05,.12),0)
    for s in(-1,1): p=[V3((dx+s*.5,y-.05,R.f)),V3((dx+s*.5,y+.05,R.f)),V3((dx+s*.5,y+.05,R.f+2.15)),V3((dx+s*.5,y-.05,R.f+2.15))]; Q('wood',p[::-s],[(0,0),(.05,0),(.05,1),(0,1)])
def wallf(R,s): # inner wall frames for hanging things: 'f','b','l','r' ; x along wall, room is at -y
    return {'b':T_((0,R.y1,0)),'f':T_((0,R.y0,0))@Zr(math.pi),'r':T_((R.x1,0,0))@Zr(-math.pi/2),'l':T_((R.x0,0,0))@Zr(math.pi/2)}[s]
def stairs(R,x,y,a,n=9):
    X=T_((x,y,R.f))@Zr(a)
    for i in range(n): bx('wood',X,(i*.27,0,.19*(i+1)-.02),(.3,.9,.04),1); bx('wooddark',X,(i*.27-.13,0,.19*(i+.5)),(.02,.9,.19),1)
    for s in(-1,1): bx('wood',X,(n*.135-.13,s*.46,.19*n/2+.0),(math.hypot(n*.27,n*.19)+.1,.04,.3),0,rot=('Y',-math.atan2(.19,.27)))
# ---------- what is in the rooms
def fill(R,t):
    x0,x1,y0,y1,f=R.x0,R.x1,R.y0,R.y1,R.f; W=x1-x0; D=y1-y0; dx=R.dx; B=wallf(R,'b'); L=wallf(R,'l'); Rr=wallf(R,'r'); c=(x0+x1)/2
    if t=='cabin': # one room
        hearth(R,x1,(y0+y1)/2+.3,-math.pi/2); bed(R,x0+.62,y1-1.12,0); tableq(R,dx-(.0 if W<5.4 else -.2),(y0+y1)/2+.15,1.1,.75,0,2); rug(R,x1-1.6,(y0+y1)/2+.3,1.3,1.8); shelf(R,c+.5,y1-.18,0,1.3,1.8,4,'mix'); trunk(R,x0+.5,y0+.35 if D>4 else y0+.3,math.pi); pegs(B,x0+1.9,f+1.7)
    elif t=='shack':
        stove(R,x1-.55,y1-.6); bed(R,x0+.55,y1-1.1,0,.85); tableq(R,x1-.8,y0+1.1,.9,.7,1.57,1); kit.crate(I,c+.2,y1-.35,f,.5); kit.sack(I,x0+.4,y0+.4,f,.6); pegs(B,c+.1,f+1.7)
    elif t in('house','rich'):
        p=y0+D*.56; bdx=x1-1.0 if dx<c+.1 else x0+1.0; part(R,p,bdx,R.sty); S=1 if bdx>c else -1
        if t=='rich': armch(R,c-S*(W/2-.75),y0+D*.28,S*1.2+math.pi/2*0+(math.pi if 0 else 0)); pianoo(R,c-S*(W/2-1.05),p-.36,0); 
        else: cookst(R,c-S*(W/2-.85),p-.4,0)
        tx=max(x0+1.05,min(x1-1.05,dx+S*2.05)); tableq(R,tx,y0+D*.25,1.3,.75,0,2 if W<5.6 else 3,1,t=='rich'); rug(R,tx,y0+D*.25,2.1,1.6); 
        cupb(R,c-S*(W/2-.3),y0+.75,S*math.pi/2,1.0) if W>6 and t!='rich' and abs(dx-(c-S*W/2))>1.6 else None
        bed(R,c-S*(W/2-.75),y1-1.1,0,1.3,'bed',t=='rich'); washst(R,c+S*(W/2-.3),y1-.9,-S*math.pi/2) if W>5.4 else None; trunk(R,c+S*.35,y1-.32,0)
        pic(B,c+S*.6,f+1.75); pic(L if S>0 else Rr,-(y0+D*.3) if S>0 else y0+D*.3,f+1.75,.6) if 0 else None; hang(R,c,y0+D*.27,46); hang(R,c,(p+y1)/2,40)
    elif t=='casa':
        hearth(R,x0,y0+D*.42,math.pi/2,'adobe',1.4); tx=max(x0+1.45,min(x1-.95,dx+(1.65 if dx<=0 else -1.65))); tableq(R,tx,y0+D*.42,1.2,.7,1.57,2); bed(R,x1-.7,y1-1.15,0,1.1,q=(1.1,.7,.5)); rug(R,tx,y0+D*.42,1.6,2.0,0,(1.15,.8,.7)); shelf(R,c-.6,y1-.18,0,1.2,1.5,3,'jar'); [cyl('tile',I,(x0+.35+q*.42,y1-.35,f),.1,.16,.25,12) or cyl('tile',I,(x0+.35+q*.42,y1-.35,f+.25),.16,.08,.2,12) for q in(0,1)]; bench(R,x1-1.0 if x1-1.0-dx>1.35 else dx-1.6,y0+.28,math.pi,1.3,0)
    elif t=='barA': # long bar on the left, tables right
        barc(R,x0+1.72,y0+D*.5,math.pi/2,min(5.2,D-3.4)); n=2 if D>8.4 else 1
        for i in range(2): tabler(R,x1-1.25,y0+1.9+i*(D-3.9),4,.4+i,.5,'cards' if i else 'sit',i)
        pianoo(R,x0+W*.58,y1-.4,0); stove(R,c+.55,y0+D*.5); hang(R,c+.4,y0+D*.3,90,1); hang(R,c+.4,y0+D*.7,90,1); pic(Rr,-(y0+D*.5),f+1.8,.8); kit.barrel(I,x0+.4,y0+.45,f); kit.barrel(I,x0+.4,y1-.45,f)
    elif t=='barB': # bar across the back
        barc(R,c,y1-1.72,0,min(5.0,W-2.2)); tabler(R,x0+1.2,y0+D*.3,4,.5,.5,'cards',1); tabler(R,x1-1.2,y0+D*.3,4,.2); stove(R,x0+.6,y0+D*.55); hang(R,c,y0+D*.32,110,1); pic(L,(y0+D*.5),f+1.8,.8); pic(Rr,-(y0+D*.5),f+1.8,.7); kit.barrel(I,x1-.42,y1-.45,f); kit.barrel(I,x1-.42,y1-1.1,f); hang(R,c,y1-2.2,40)
    elif t=='barC': # cantina / miners' bar: rough bar on barrels at right
        for q in(-1.6,0,1.6): kit.barrel(I,x1-1.55,y0+D*.55+q,f,.34,1.0)
        L_=4.4 if D>6 else 3.6; bx('wood',I,(x1-1.55,y0+D*.55,f+1.06),(.75,L_,.08),1); X=T_((x1-1.55,y0+D*.55,f))@Zr(-math.pi/2); spot('keep',x1-.75,y0+D*.55,-1,0); spot('bar',x1-2.45,y0+D*.55,1,0); town.bottle(X,.4,0,1.1); town.bottle(X,.55,.1,1.1); [town.tumbler(X,u,-.1,1.1) for u in(-.9,-.2,1.2)]; shelf(R,x1-.17,y0+D*.55,-math.pi/2,2.6,1.9,4,'bot'); town.oil(X,-1.3,0,1.1); lampl(X@V3((-1.3,0,1.35)),26)
        tabler(R,x0+1.2,y0+1.55,4,.3); tabler(R,x0+1.2,y1-1.4,4,.8,.5,'cards',1); hearth(R,x0,(y0+y1)/2,math.pi/2,R.hm,1.3) if D>7.6 else stove(R,x0+.5,(y0+y1)/2); hang(R,c-.4,y0+D*.33,70,1); hang(R,c-.4,y0+D*.7,70,1); bench(R,c-.2,y1-.26,0,1.6,0); kit.barrel(I,x1-.42,y0+.42,f)
    elif t=='store':
        X=counter(R,x0+1.5,y0+D*.5,math.pi/2,D*.46); till(X,.6,.05,1.045); scale(X,-.7,.05,1.045); n=int((D-1.2)/1.7); [shelf(R,x0+.18,y0+1.0+i*(D-1.6)/max(1,n-.0)+.4,math.pi/2,1.6,2.2,5) for i in range(n)]; shelf(R,c+.6,y1-.18,0,2.4,2.2,5,'mix'); shelf(R,x1-.18,y0+D*.35,-math.pi/2,2.0,2.0,4,'cloth'); shelf(R,x1-.18,y0+D*.68,-math.pi/2,1.8,2.0,4,'box')
        for i,(u,v) in enumerate(((0,0),(.62,.1),(.3,.55))): kit.barrel(I,c+.9+u,y0+D*.42+v,f)
        kit.sack(I,c+1.0,y0+D*.6,f,.2); kit.sack(I,c+1.4,y0+D*.62,f,1.); kit.sack(I,c+1.2,y0+D*.61,f+.22,.5); kit.crate(I,x1-.8,y0+.6,f,.6,.1); kit.crate(I,x1-1.5,y0+.55,f,.5,-.2); hang(R,c,y0+D*.33,70); hang(R,c,y0+D*.7,60); stove(R,c+.3,y1-1.6); [cyl('tinw',I,(x1-.6-.35*i,y0+D*.5,R.h-.55),.12,.15,.2,10,False) for i in range(2)]
    elif t=='gun':
        X=counter(R,c,y0+D*.52,0,W-2.0,.6,.98); k0=len(SPOT); rack(R,c,y1-.1,0,W-1.6); shelf(R,x0+.18,y0+D*.78,math.pi/2,1.4,1.9,4,'box'); till(X,W/2-1.4,.05,1.03); [pistol(X,-1.0+i*.42,-.02,1.05) for i in range(4)]; cupb(R,x1-.28,y0+D*.25,-math.pi/2,1.2); seat(T_((x0+.6,y0+1.0,f))@Zr(math.pi/2)); hang(R,c,y0+D*.3,60); hang(R,c,y0+D*.75,60); pic(L,(y0+D*.5),f+1.7,.7); stove(R,x0+.55,y0+D*.42)
    elif t=='bank':
        X=counter(R,c-.4,y0+D*.5,0,W-1.4,.6,1.05,'wooddark','wood',1,'bank')
        for i in range(int((W-1.4)/.12)): cyl('brass',X,(-(W-1.4)/2+.1+i*.12,-.05,1.1),.008,.008,.95,5,False)
        bx('wood',X,(0,-.05,2.1),(W-1.4,.12,.12),0); [bx('wood',X,(u,-.05,1.55),(.1,.12,1.05),2) for u in(-(W-1.4)/2,-.5,.5,(W-1.4)/2)]
        S=T_((x0+.75,y1-.6,f)); bx('iron',S,(0,0,.75),(1.1,.9,1.5),2,col=(.5,.55,.5)); bx('iron',S,(0,-.47,.75),(.9,.05,1.3),2,col=(.6,.65,.6)); cyl('brass',S,(.0,-.56,.85),.1,.1,.06,14,axis='y'); [cyl('brass',S@T_((0,-.53,.85))@R_(q*1.05,4,'Y'),(-.17,0,0),.012,.012,.34,6,axis='x') for q in range(3)]; desk(R,x1-1.2,y1-1.25,math.pi); bench(R,x0+.25,y0+D*.25,-math.pi/2*-1,1.6); hang(R,c,y0+D*.27,70); hang(R,c,y0+D*.78,60); pic(B,c+.2,f+1.9,.8); rug(R,c,y0+D*.25,2.4,1.5); shelf(R,c+.3,y1-.16,0,1.3,2.,5,'book',.26)
    elif t=='law':
        p=y0+D*.58
        for i in range(int((W)/.13)+1):
            u=x0+.05+i*.13
            if abs(u-(x1-1.1))<.42: continue
            cyl('iron',I,(u,p,f),.016,.016,R.h-f,6,False)
        for z in(.12,1.2,2.3): 
            for a,b in kit.cuts(x0,x1,[(x1-1.52,x1-.68)]): bx('iron',I,((a+b)/2,p,f+z),(b-a,.05,.04),0)
        D_=T_((x1-1.52,p,f))@Zr(2.0); [cyl('iron',D_,(.04+q*.13,0,.05),.014,.014,2.2,6,False) for q in range(7)]; [bx('iron',D_,(.42,0,z),(.84,.05,.05),0) for z in(.06,1.1,2.24)]
        m=(x0+x1)/2-.3
        for q in range(int((y1-p)/.13)): cyl('iron',I,(m,p+.05+q*.13,f),.016,.016,R.h-f,6,False)
        for z in(1.2,): bx('iron',I,(m,(p+y1)/2,f+z),(.05,y1-p,.04),1)
        for u,s in((x0+.5,1),(x1-.5,-1)): bx('wood',I,(u,y1-1.05,f+.42),(.75,1.9,.06),1); bx('burlap',I,(u,y1-1.05,f+.48),(.7,1.8,.08),1); 
        spot('sit',x1-.55,y1-1.0,-1,0); desk(R,x0+1.35,y0+D*.32,math.pi*0+math.pi/2*0); rack(R,x1-.1,y0+D*.3,-math.pi/2,1.5); seat(T_((x1-1.6,y0+.75,f))@Zr(2.5)); pic(L,(y0+D*.5),f+1.7,.6,6); pic(L,(y0+D*.5)-.8,f+1.65,.45,7); hang(R,c-.3,y0+D*.3,70); stove(R,c+.5,p-.7)
    elif t=='doc':
        p=y0+D*.52; part(R,p,x1-1.0,R.sty); desk(R,x0+1.2,p-1.15,0); [seat(T_((x1-.45,y0+.8+i*.75,f))@Zr(-math.pi/2)) for i in range(2)]; shelf(R,x0+.17,y0+.95,math.pi/2,1.3,2.1,5,'jar',.26); pic(wallf(R,'l'),(p-1.0),f+1.8,.5,5); hang(R,c,y0+D*.27,60)
        X=T_((c-.3,p+(y1-p)/2,f)); bx('wood',X,(0,0,.42),(.65,1.8,.8),1); bx('linen',X,(0,0,.86),(.72,1.9,.08),1); cupb(R,x0+.28,y1-.9,math.pi/2,1.1,1.95,'pwhite'); washst(R,c+.6,y1-.26,0); hang(R,c-.3,p+(y1-p)/2,60); spot('doc',x1-1.0,p+.8,-1,.4)
    elif t=='barber':
        for i in range(2):
            y=y0+D*.24+i*1.7; X=T_((x0+1.25,y,f))@Zr(math.pi/2); bx('cloth',X,(0,0,.5),(.6,.6,.14),0,col=(.45,.12,.1)); bx('cloth',X,(0,.3,.95),(.56,.12,.8),0,col=(.45,.12,.1),rot=('X',-.15)); cyl('brass',X,(0,0,0),.24,.1,.1,14); cyl('iron',X,(0,0,.1),.07,.07,.34,10); [bx('wood',X,(s*.34,-.02,.72),(.07,.5,.05),1) for s in(-1,1)]; bx('iron',X,(0,-.5,.25),(.4,.25,.04),0); spot('shave',x0+1.25,y,1,0)
            kit.panel('mirror',wallf(R,'l'),y-.45,y+.45,-.03,f+1.05,f+2.0); bx('wood',wallf(R,'l'),(y,-.03,f+2.03),(1.0,.06,.08),0); bx('wood',wallf(R,'l'),(y,-.12,f+.98),(1.1,.26,.04),0); [town.bottle(wallf(R,'l'),y-.4+q*.16,-.12,f+1.0) for q in range(5)]
        spot('keep',x0+2.05,y0+D*.24+.85,-1,0); p=y0+D*.66; part(R,p,x1-1.,R.sty)
        for u in(x0+1.0,x0+2.5):
            X=T_((u,y1-1.0,f)); n=18
            for i in range(n): a,b=i*math.tau/n,(i+1)*math.tau/n; g=lambda t,k:(k*.42*math.cos(t),k*.78*math.sin(t)); Q('tinw',[X@V3((*g(a,.86),.05)),X@V3((*g(b,.86),.05)),X@V3((*g(b,1),.62)),X@V3((*g(a,1),.62))],[(0,0)]*4); Q('tinw',[X@V3((*g(a,1),.62)),X@V3((*g(b,1),.62)),X@V3((*g(b,.93),.62)),X@V3((*g(a,.93),.62))],[(0,0)]*4); Q('tinw',[X@V3((*g(b,.8),.06)),X@V3((*g(a,.8),.06)),X@V3((*g(a,.93),.62)),X@V3((*g(b,.93),.62))],[(0,0)]*4)
            Q('glass',[X@V3((.36*math.cos(i*math.tau/n),.68*math.sin(i*math.tau/n),.46)) for i in range(n)],[(0,0)]*n); spot('bath',u+.72,y1-1.0,-1,0)
        hang(R,c,y0+D*.33,80); hang(R,c,y0+D*.83,50); bench(R,x1-.28,y0+1.2,-math.pi/2,1.5)
    elif t=='under':
        coffin(T_((x0+1.0,y0+1.9,f+.55)),1); [bx('wood',I,(x0+1.0,y0+1.9+s*.6,f+.27),(.8,.08,.54),2) for s in(-1,1)]; coffin(T_((x0+.75,y1-.32,f+1.05))@R_(-1.42,4,'X'),0); coffin(T_((x0+1.6,y1-.32,f+1.05))@R_(-1.42,4,'X'),0); tableq(R,x1-1.0,y0+D*.55,1.8,.8,1.57,0,0); counter(R,c+.4,y0+D*.3,0,2.0); hang(R,c,y0+D*.35,46); hang(R,c,y0+D*.75,40); [bx('wood',I,(x1-.25,y1-1.6+q*.05,f+1.2),(.24,.03,2.3),2,rot=('Y',.06)) for q in range(6)]; stove(R,x1-.6,y0+.9); pic(L,(y0+D*.5),f+1.8,.6,4)
    elif t in('wire','assay'):
        X=counter(R,c,y0+D*.48,0,W-1.8,.55,1.05); shelf(R,x0+.18,y0+D*.78,math.pi/2,1.6,2.1,5,'box' if t=='wire' else 'jar'); 
        if t=='wire': [bx('brass',X,(-.8,0,1.09),(.22,.14,.04),0),cyl('brass',X,(-.8,-.03,1.11),.02,.02,.05,8),cyl('bottle',X,(-.5,.05,1.07),.06,.06,.16,10)]; pigeon(R,c+.3,y1-.16,0)
        else: scale(X,-.8,0,1.07); scale(X,.5,0,1.07); hearth(R,c+.4,y1,0,'brick',1.5)
        desk(R,x1-1.1,y1-1.9,math.pi/2*0); bench(R,x0+.3,y0+1.1,math.pi/2,1.4); hang(R,c,y0+D*.3,60); hang(R,c,y0+D*.75,60); pic(Rr,-(y0+D*.5),f+1.7,.8,3)
    elif t=='hotel':
        X=counter(R,x0+1.45,y0+D*.25,math.pi/2,2.4,.6,1.08,'wooddark','wood',1,'room'); bx('cloth',X,(0,-.05,1.13),(.5,.36,.05),0,col=(.5,.3,.2)); pigeon(R,x0+.16,y0+D*.25,math.pi/2,1.8); armch(R,x1-.6,y0+1.2,-math.pi/2,(.3,.38,.3)); armch(R,x1-.6,y0+2.3,-math.pi/2,(.3,.38,.3)); rug(R,c+.6,y0+D*.24,2.6,2.0); stairs(R,x1-2.8,y0+D*.43-.0,0,9) if W>8 else None; hang(R,c+.3,y0+D*.24,90,1); p=y0+D*.55; part(R,p,c-.7,R.sty)
        m=c-.7; # hall, two rooms
        for s in(-1,1): 
            u=m+s*.75; F=T_((u,0,0))@Zr(-s*math.pi/2) if 0 else None
            dy=(p+.9,p+1.85)
            for a,b in((p+.05,dy[0]),(dy[1],y1)):
                bx('wooddark',I,(u,(a+b)/2,f+.5),(.08,b-a,1.0),1); bx(R.sty if R.sty in('pwhite','pgreen','wood','woodgrey') else 'plaster',I,(u,(a+b)/2,(f+1.0+R.h)/2),(.07,b-a,R.h-f-1.0),1); 
            bx('wood',I,(u,(dy[0]+dy[1])/2,(f+2.15+R.h)/2),(.08,dy[1]-dy[0],R.h-f-2.15),1); [bx('wood',I,(u,q,f+1.08),(.12,.08,2.16),2) for q in dy]
        bed(R,x0+.62,y1-1.15,0,1.05,'bed',1); washst(R,x0+.28,p+.6,math.pi/2); bed(R,x1-.7,y1-1.15,0,1.2,'bed',1,(.8,.9,1.2)); washst(R,x1-.28,p+.6,-math.pi/2); hang(R,m,p+1.4,40); hang(R,x1-1.4,p+1.6,40); hang(R,x0+.9,p+1.6,30); pic(B,x1-1.4,f+1.8,.6); rug(R,x1-1.9,y1-1.2,1.0,1.6)
    elif t=='bunk':
        for i in range(4): bunk(R,x0+.6+i*1.75 if i<2 else x1-.6-(i-2)*1.75,y1-1.1,0)
        stove(R,c,y1-1.2); tableq(R,c-1.9,y0+1.25,1.9,.8,0,4); tableq(R,c+2.0,y0+1.25,1.9,.8,0,4); hang(R,c-1.9,y0+1.25,60); hang(R,c+2.,y0+1.25,60); pegs(B,c+1.3,f+1.7); [trunk(R,x0+.6+q*1.75,y1-2.5,0) for q in(0,)]
    elif t=='cafe':
        counter(R,c,y1-2.0,0,W-2.4,.6,1.0,'P','wood',1,'eat'); cookst(R,c-1.0,y1-.4,0); shelf(R,c+1.0,y1-.18,0,1.6,2.0,4,'plate'); [tableq(R,q,y0+v,1.2,.75,1.57,2,1,1) for q in(x0+1.25,x1-1.25) for v in((1.4,D-4.2) if D>7.4 else (1.7,))]; hang(R,c,y0+D*.25,70); hang(R,c,y0+D*.6,70); pic(L,(y0+D*.5),f+1.7,.6); pic(Rr,-(y0+D*.5),f+1.7,.6)
    elif t=='dress':
        counter(R,x0+1.5,y0+D*.55,math.pi/2,2.6); shelf(R,x0+.18,y0+D*.55,math.pi/2,2.8,2.1,5,'cloth'); [form(R,x1-.8,y0+1.2+i*1.3,c_) for i,c_ in enumerate(((.55,.2,.22),(.3,.4,.55),(.8,.76,.66)))]; kit.panel('mirror',B,c-.3,c+.5,-.05,f+.3,f+2.); [bx('wood',B,(c+.1+s*.44,-.05,f+1.15),(.08,.06,1.8),2) for s in(-1,1)]; tableq(R,c+.6,y0+D*.5,1.3,.8,0,1,0,1); rug(R,c+.4,y0+D*.3,2.2,1.6); hang(R,c,y0+D*.3,70); hang(R,c,y0+D*.7,60)
    elif t=='smith':
        X=T_((c,y1-1.1,f)); [sheet('brick',X@Zr(q*math.pi/2),-.7,.7,0,.85,(),-.55 if q%2==0 else -.7) if 0 else None for q in range(4)]; bx('brick',X,(0,0,.42),(1.5,1.1,.85),0); bx('lit',X,(0,-.05,.87),(.6,.5,.06),0,col=(3,3,3)); Q('iron',[X@V3(q) for q in((-.8,-.6,1.6),(.8,-.6,1.6),(.35,.0,2.5),(-.35,.0,2.5))],[(0,0)]*4); bx('iron',X,(0,.1,2.2),(.6,.5,1.6),2); lampl(X@V3((0,-.5,1.2)),50)
        A=T_((c-.2,y0+D*.45,f)); cyl('wood',A,(0,0,0),.26,.24,.5,12); bx('iron',A,(0,0,.62),(.5,.16,.14),0); bx('iron',A,(0,0,.54),(.22,.14,.1),0); cyl('iron',A,(.25,0,.63),.07,.01,.26,8,axis='x'); spot('keep',c-.2,y0+D*.45+.55,0,-1); tableq(R,x1-.7,y0+D*.5,2.0,.7,1.57,0,0); kit.barrel(I,x0+.5,y1-.6,f); [cyl('iron',wallf(R,'b'),(x0+.6+q*.28,-.06,f+1.8),.1,.1,.02,12,axis='y') for q in range(5)]; [wheel_(T_((x0+.2,y0+1.0+q*.9,f+.62)),.6) for q in range(2)]; hang(R,c,y0+D*.35,50)
    elif t=='church':
        n=int((D-3.6)/1.05)
        for i in range(n): [bench(R,c+s*(W/4+.1),y0+1.5+i*1.05,math.pi*0+math.pi if 0 else 0,W/2-.95,1,'pew') for s in(-1,1)]
        bx('wood',I,(c,y1-1.0,f+.1),(W-.6,1.9,.2),0); X=T_((c,y1-1.0,f+.2)); bx('wood',X,(0,0,.55),(.7,.5,1.1),2); bx('wood',X,(0,-.05,1.15),(.8,.6,.05),0,rot=('X',.2)); bx('linen',X,(0,-.05,1.2),(.4,.3,.05),0,rot=('X',.2)); C_=wallf(R,'b'); bx('wood',C_,(c,-.08,f+2.0),(.14,.1,1.7),2); bx('wood',C_,(c,-.08,f+2.35),(1.0,.1,.14),0); spot('pray',c,y1-2.4,0,1); [hang(R,c,y0+D*q,60) for q in(.25,.6)]; [cyl('linen',X,(s*1.2,.3,.6),.03,.03,.3,8) for s in(-1,1)]; [bx('wood',X,(s*1.2,.3,.3),(.4,.4,.6),2) for s in(-1,1)]; lampl(X@V3((0,.0,1.7)),30)
    elif t=='barn':
        for s in(-1,1):
            n=3; g=(D-1.6)/n
            for i in range(n+1): u=c+s*(W/2-1.35); y=y0+.8+i*g; planks_v(u,y,2.6)
            for i in range(n):
                y=y0+.8+(i+.5)*g; bx('wood',I,(c+s*(W/2-2.62),y,f+1.2),(.08,g-1.1,.12),1); straw(c+s*(W/2-1.3),y,1.8); 
        for q in(.3,.75): [bx('wood',I,(c+s*(W/2-2.68),y0+D*q,(R.h)/2),(.2,.2,R.h),2) for s in(-1,1)]
        hay3(c-.2,y1-1.1); hang(R,c,y0+D*.35,60); hang(R,c,y0+D*.7,50); kit.barrel(I,c+1.3,y0+.9,f); spot('hay',c-.2,y1-2.2,0,1); [bx('wood',I,(x0+.12,y0+1.4+q*.2,f+1.4),(.04,.04,2.4),2,rot=('X',.1)) for q in range(4)]; bx('wood',I,(c-1.6,y1-1.6,f+1.6),(.5,.06,3.6),2,rot=('X',-.2)) if 0 else None
def planks_v(u,y,L):
    for z in(.35,.65,.95,1.25): bx('woodgrey',I,(u,y,.02+z),(L,.05,.26),0)
def straw(x,y,s):
    X=T_((x,y,.03))@Zr(kit.rnd.random()*6); Q('burlap',[X@V3((s*.5*math.cos(a)*kit.rnd.uniform(.8,1.1),s*.6*math.sin(a),0)) for a in[i*math.tau/12 for i in range(12)]],[(.5+.5*math.cos(i*.52),.5+.5*math.sin(i*.52)) for i in range(12)],(1.3,1.15,.7))
def hay3(x,y):
    for k,(a,b,z,r) in enumerate([(-.6,0,0,.05),(.6,.1,0,-.1),(0,.55,0,.02),(-.1,.1,.45,1.5),(.5,.4,.45,.3),(1.6,.2,0,.4)]): X=T_((x+a,y+b,z))@Zr(r); bx('burlap',X,(0,0,.23),(1.05,.5,.45),0,j=.02,col=(1.25,1.15,.75)); [bx('rope',X,(q,0,.23),(.03,.52,.47),1) for q in(-.3,.3)]
def rack(R,x,y,a,w): 
    X=T_((x,y,R.f))@Zr(a); bx('wooddark',X,(0,.02,1.25),(w,.03,1.5),2); [bx('wood',X,(0,-.05,z),(w,.1,.06),0) for z in(.72,1.55)]; n=int(w/.26)
    for i in range(n): u=-w/2+.16+i*.26; bx('wood',X,(u,-.07,.92),(.045,.05,.34),2,rot=('X',.0)); cyl('iron',X,(u,-.07,1.08),.014,.012,.85,6); bx('iron',X,(u,-.07,1.1),(.03,.05,.16),2)
def pistol(X,x,y,z): bx('iron',X,(x,y,z+.02),(.18,.03,.03),0); bx('wood',X,(x+.1,y-.04,z+.02),(.04,.1,.03),1); cyl('iron',X,(x+.03,y,z+.0),.022,.022,.045,8)
def coffin(X,lid): 
    P=[(-.2,-.95),(.2,-.95),(.32,.45),(.2,.95),(-.2,.95),(-.32,.45)]; n=6
    for i in range(n): a,b=P[i],P[(i+1)%n]; Q('wood',[X@V3((*a,0)),X@V3((*b,0)),X@V3((*b,.38)),X@V3((*a,.38))],[(0,0),(0,.6),(.18,.6),(.18,0)],kit.tint(.15))
    Q('wood',[X@V3((p[0]*1.05,p[1]*1.02,.4)) for p in P],[(p[0]/2+.5,p[1]/2) for p in P]); Q('wood',[X@V3((p[0],p[1],0)) for p in P[::-1]],[(p[0]/2+.5,p[1]/2) for p in P]); [cyl('brass',X,(s*.3,.0,.2),.015,.015,.03,6,axis='x') for s in(-1,1)]
def pigeon(R,x,y,a,w=1.6): 
    X=T_((x,y,R.f))@Zr(a); bx('wooddark',X,(0,.1,1.55),(w,.03,1.1),0); n=int(w/.18)
    for i in range(n+1): bx('wood',X,(-w/2+i*w/n,0,1.55),(.02,.22,1.1),2)
    for k in range(6): bx('wood',X,(0,0,1.0+k*.22),(w,.22,.02),0)
    for i in range(n):
        for k in range(5):
            if kit.rnd.random()<.5: bx('linen',X,(-w/2+(i+.5)*w/n,-.01,1.04+k*.22),(w/n-.05,.16,.03),0,j=.008)
def form(R,x,y,c): 
    X=T_((x,y,R.f)); cyl('wood',X,(0,0,0),.16,.03,.06,10); cyl('wood',X,(0,0,.05),.02,.02,.7,7); cyl('cloth',X,(0,0,.12),.36,.15,.85,14,False,c); cyl('cloth',X,(0,0,.97),.15,.19,.3,14,False,c); cyl('cloth',X,(0,0,1.27),.19,.07,.18,14,False,c); cyl('wood',X,(0,0,1.45),.05,.03,.1,8)
def wheel_(X,r):
    for i in range(20): bx('wood',X@R_((i+.5)*math.tau/20,4,'X'),(0,0,r-.04),(.05,2*r*math.tan(math.pi/20)+.01,.08),1)
    for i in range(10): bx('wood',X@R_(i*math.tau/10,4,'X'),(0,0,r/2),(.035,.04,r-.08),2)
    cyl('wood',X,(-.08,0,0),.08,.08,.16,10,axis='x')
# ---------- signs
def sgn(M,i,cx,z,w,y,h=None,hang_=0):
    h=h or w/4; u,v1=(i%2)/2,1-(i//2)/8; v0=v1-1/8; X=M@T_((cx,y,z)); Q('S',[X@V3(q) for q in((-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2))],[(u,v0),(u+.5,v0),(u+.5,v1),(u,v1)])
    if hang_: Q('S',[X@V3(q) for q in((w/2,.06,-h/2),(-w/2,.06,-h/2),(-w/2,.06,h/2),(w/2,.06,h/2))],[(u,v0),(u+.5,v0),(u+.5,v1),(u,v1)])
    bx('wooddark',X,(0,.03,0),(w,.055,h),0,'-y'+(' +y' if hang_ else ''))
    for s in(-1,1): bx('wooddark',X,(0,.02 if hang_ else -.01,s*h/2),(w+.1,.1,.07),0); bx('wooddark',X,(s*w/2,.02 if hang_ else -.01,0),(.07,.1,h+.06),2)
def awn(M,x0,x1,z,d=1.7,c=(.9,.3,.25)):
    n=max(4,round((x1-x0)/.32))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; k=c if i%2 else (1.25,1.18,1.0); pr=None
        for t in range(5):
            u=t/4; q=(-.05-d*u,z-.72*u-.10*math.sin(math.pi*u)); 
            if pr: Q('linen',[M@V3((a,q[0],q[1])),M@V3((b,q[0],q[1])),M@V3((b,pr[0],pr[1])),M@V3((a,pr[0],pr[1]))],[(0,0),(.2,0),(.2,.3),(0,.3)],k); Q('linen',[M@V3((a,pr[0],pr[1]-.01)),M@V3((b,pr[0],pr[1]-.01)),M@V3((b,q[0],q[1]-.01)),M@V3((a,q[0],q[1]-.01))],[(0,0),(.2,0),(.2,.3),(0,.3)],tuple(v*.8 for v in k))
            pr=q
        Q('linen',[M@V3((a,-.05-d,z-.92)),M@V3((b,-.05-d,z-.92)),M@V3((b,-.05-d,z-.72)),M@V3((a,-.05-d,z-.72))],[(0,0),(.2,0),(.2,.1),(0,.1)],k)
    for x in(x0+.05,x1-.05): cyl('iron',M,(x,-d-.02,0.05),.03,.03,z-.72,7)
def porch2(M,w,cx,dep,zf,ph,kind='shed',roofm='shingle',rail_=1,step=0,m='T',fl='woodgrey',hipd=0):
    X=M@T_((cx,0,0)); s0=step-cx
    if kind!='ramada':
        planks(X,fl,-w/2,w/2,-dep,0,zf,.2); bx('wooddark',X,(0,-dep+.04,zf-.2),(w,.08,.36),0); [bx('wooddark',X,(s*(w/2-.03),-dep/2,zf-.2),(.06,dep,.36),1) for s in(-1,1)]
        bx('wood',X,(s0,-dep-.22,zf*.45),(1.7,.36,.05),0); [bx('wooddark',X,(s0+s*.75,-dep-.2,zf*.2),(.06,.34,zf*.45),1) for s in(-1,1)]
    if kind=='none': return
    n=max(1,round(w/2.5)); xs=[-w/2+.12+i*(w-.24)/n for i in range(n+1)]; yy=-dep+.2
    if kind=='arcade':
        for x in xs: [sheet('plaster',X@T_((x,yy-.012,0))@Zr(q*math.pi/2),-.2,.2,0,ph,(),-.2,sc=2.5) for q in range(4)]; bx('plaster',X,(x,yy,ph-.1),(.52,.52,.12)); bx('plaster',X,(x,yy,zf+.08),(.5,.5,.16))
        for a,b in zip(xs,xs[1:]):
            r=(b-a-.4)/2; c=(a+b)/2
            for F,q in((X@T_((0,yy-.2,0)),0),(X@T_((0,yy+.2,0)),1)): sheet('plaster',F,a+.0,b,ph,ph+r*.9+.35,[],0,flip=bool(q),st=.16,sc=2.5) if 0 else [Q('plaster',[F@V3(z) for z in(((c+r*math.cos(t0),0,ph+r*.8*math.sin(t0)),(c+r*math.cos(t1),0,ph+r*.8*math.sin(t1)),(c+r*math.cos(t1),0,ph+r*.8+.35),(c+r*math.cos(t0),0,ph+r*.8+.35))[::(1 if q else -1)])],[(c+r*math.cos(t0),0),(c+r*math.cos(t1),0),(c+r*math.cos(t1),.5),(c+r*math.cos(t0),.5)]) for t0,t1 in[(i*math.pi/10,(i+1)*math.pi/10) for i in range(10)]]+[kit.panel('plaster',F,x-.2 if x>xs[0] else x-.2,x+.2,0,ph,ph+r*.8+.35,2.5,flip=bool(q)) for x in((a,b) if a==xs[0] else (b,))]
            for i in range(10): t0,t1=i*math.pi/10,(i+1)*math.pi/10; Q('plaster',[X@V3(z) for z in((c+r*math.cos(t0),yy-.2,ph+r*.8*math.sin(t0)),(c+r*math.cos(t0),yy+.2,ph+r*.8*math.sin(t0)),(c+r*math.cos(t1),yy+.2,ph+r*.8*math.sin(t1)),(c+r*math.cos(t1),yy-.2,ph+r*.8*math.sin(t1)))][::-1],[(0,0),(.2,0),(.2,.1),(0,.1)],(.8,.8,.8))
            zt=ph+r*.8+.35
        slope(X,roofm,-w/2-.2,w/2+.2,-dep-.15,zt,-w/2-.2,w/2+.2,.05,zt+.75); return
    for x in xs: post(X,m,x,yy,zf if kind!='ramada' else 0,ph,.13) if kind!='ramada' else cyl('wood',X,(x,yy,-.2),.1,.09,ph+.2,8)
    if kind=='ramada':
        cyl('wood',X,(-w/2-.2,yy,ph+.08),.1,.1,w+.4,8,axis='x'); n=int(w/.45); [cyl('wood',X,(-w/2+.1+i*(w-.2)/n,yy-.45,ph+.2),.045,.04,dep+.4,6,axis='y') for i in range(n+1)]; [bx('burlap',X,(0,yy-.2+i*.36,ph+.27),(w+.3,.3,.03),0,j=.02,col=(1.1,.95,.6)) for i in range(int((dep)/.36))]; return
    if m=='T' and not LOD:
        for a,b in zip(xs,xs[1:]): brace(X,m,a,yy,ph,1); brace(X,m,b,yy,ph,-1)
    if rail_:
        for a,b in zip(xs,xs[1:]):
            if not(a-.2<=s0<=b+.2): rail(X,m,a+.07,b-.07,yy,zf,.9) if rail_==1 else [bx('wood',X,((a+b)/2,yy,zf+q),(b-a-.1,.06,.08),0) for q in(.45,.85)]
    bx(m,X,(0,yy,ph+.09),(w,.13,.2),0)
    if kind=='shed': slope(X,roofm,-w/2-.18,w/2+.18,-dep-.2,ph+.2,-w/2-.18,w/2+.18,.02,ph+.85)
    if kind=='hipp': 
        slope(X,roofm,-w/2-.25,w/2+.25,-dep-.25,ph+.2,-w/2+.6,w/2-.6,.02,ph+.85); [slope(X@T_((s*w/2,0,0))@Zr(s*math.pi/2),roofm,-dep-.25 if s>0 else -.02,.02 if s>0 else dep+.25,-.25,ph+.2,-.02 if s>0 else -.02,.02,.6,ph+.85) for s in(-1,1)]
    if kind=='gab': 
        A=X@Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))); rs=min(1.1,w*.32)
        for s in(-1,1): F=X@Matrix(((0,-s,0,s*w/2),(s,0,0,-dep-.25 if s>0 else .3),(0,0,1,0),(0,0,0,1))); slope(F,roofm,0,dep+.55,-.25,ph+.12,0,dep+.55,w/2,ph+.2+rs)
        sheet('P',X,-w/2,w/2,ph+.18,lambda x:ph+.18+rs*(1-abs(x)/(w/2)),(),-dep+.12,ax=1); bargeb(X,(-w/2-.25,ph+.1),(0,ph+.24+rs),m,y=-dep-.2); bargeb(X,(0,ph+.24+rs),(w/2+.25,ph+.1),m,y=-dep-.2)
def dormer(M,x,y,z,w=1.2,mat='shingle'):
    X=M@T_((x,y,z)); sheet('P',X,-w/2,w/2,-.4,lambda u:1.0+.5*(1-abs(u)/(w/2)),[(-.3,.3,.15,.95)],0,ax=1); win(X,(-.3,.3,.15,.95),'T'); 
    for s in(-1,1):
        F=X@Matrix(((0,-s,0,s*w/2),(s,0,0,0 if s>0 else 1.7),(0,0,1,0),(0,0,0,1))); sheet('P',F,0,1.7,-.4,1.0,(),0,ax=1); slope(F,mat,-.2 if s>0 else 0,1.7 if s>0 else 1.9,-.15,.88,-.2 if s>0 else 0,1.7 if s>0 else 1.9,w/2,1.55)
    bargeb(X,(-w/2-.15,.86),(0,1.55),y=-.18,w=.14); bargeb(X,(0,1.55),(w/2+.15,.86),y=-.18,w=.14)
def prof(kind,w,top): # false fronts
    a=w/2
    if kind=='flat': return lambda x:top
    if kind=='step': return lambda x:top if abs(x)<w*.3 else top-.75
    if kind=='step2': return lambda x:top if abs(x)<w*.18 else top-.5 if abs(x)<w*.34 else top-1.0
    if kind=='peak': return lambda x:top-1.0*abs(x)/a
    if kind=='curve': return lambda x:top-.95+.95*math.sqrt(max(0,1-(x/(w*.37))**2)) if abs(x)<w*.37 else top-.95
    if kind=='round': return lambda x:top-1.1+1.1*math.sqrt(max(0,1-(x/(a*1.02))**2))
    if kind=='mission': return lambda x:top if abs(x)<w*.14 else top-.35-.55*(1-math.sqrt(max(0,1-((abs(x)-w*.14)/(w*.2))**2))) if abs(x)<w*.34 else top-1.05
def cornice(M,g,w,m='T',big=1):
    n=28; pts=[(-w/2-.05+(w+.1)*i/n) for i in range(n+1)]; P=[(x,g(max(-w/2+1e-3,min(w/2-1e-3,x)))) for x in pts]; k=0
    while k<n:
        j=k+1; s=(P[j][1]-P[k][1])
        while j<n and abs((P[j+1][1]-P[j][1])-s)<1e-4 and abs(s)<.12: j+=1
        a,b=P[k],P[j]; L=math.hypot(b[0]-a[0],b[1]-a[1]); r=('Y',-math.atan2(b[1]-a[1],b[0]-a[0])); bx(m,M,((a[0]+b[0])/2,-.12*big,(a[1]+b[1])/2+.03),(L+.06,.34*big,.08),0,rot=r); bx(m,M,((a[0]+b[0])/2,-.07,(a[1]+b[1])/2-.06),(L+.03,.18,.1),0,rot=r); k=j
# ---------- the builder
def make(w,d,h=3.2,wl='clap',rf='gx',rise=1.7,rm='shingle',st=1,f=.32,dx=0.,dw=1.0,nw=2,ww=.95,wz=None,inn='house',sty='plaster',wains=0,floor='wood',po=None,ch=(),shut=0,ff=None,top=None,sg=None,sgy=None,bal=0,awning=None,dorm=(),cl=(),lit=0,ext=None,bat=False,sw=2,op=0,hm='stone',col3=None,ov=.4,shell=1,bake_only=0,corner=1,nofloor=0,dh=None):
    global LOD
    use(SH); t=THK[wl]; M=I; B=bk(M,d); hc=(f+3.05 if ff or st>1 else min(h-(.32 if rf=='salt' else .04),f+2.95)); SHH=3.3; 
    if st>1: h=f+st*SHH
    # a stone footing that reaches down, so nothing hangs in the air on a slope
    for X,L in((M,w),(B,w)): sheet('stone',X,-L/2,L/2,-1.5,.03 if wl in('stone','adobe','brick','lime','log') else f*.5,(),.03,st=1.5)
    for s in(-1,1): sheet('stone',side(M,s,w,d),0,d,-1.5,.03 if wl in('stone','adobe','brick','lime','log') else f*.5,(),.03,st=1.5)
    if po and po.get('kind')!='ramada': pw,pd=po.get('w',w),po.get('dep',2.4 if f==.38 else 2.1); X=M@T_((po.get('cx',0),-pd+.08,0)); sheet('stone',X,-pw/2+.05,pw/2-.05,-1.5,.0,(),0,st=1.5); [sheet('stone',side(X,s,pw-.1,pd),0,pd,-1.5,.0,(),0,st=1.5) for s in(-1,1)]
    # openings
    zs=(f+(.55 if ww>1.3 else .85),f+2.45 if ff else f+2.3)
    if op: ops=[(-w/2+.6,w/2-.6,0,f+2.7)]; dr=ops[0]
    else:
        dr=(dx-dw/2,dx+dw/2,f,f+(dh or (2.3 if not ff else 2.5))); ops=[dr]
    wn=[]
    if not op and ww>.1:
        for s in(-1,1):
            span=(w/2-.45)-(s*dx+dw/2+.35); n=nw if span>2.*ww+.7 else 1
            if span<ww: continue
            for i in range(n): c=s*dx+dw/2+.35+(i+.5)*span/n; wn.append((s*c-ww/2,s*c+ww/2,*zs))
    up=[]; upd=[]
    for k in range(1,st):
        n=max(2,int(w/2.4))
        for i in range(n):
            c=-w/2+(i+.5)*w/n; z=f+k*SHH
            if bal and i==n//2 and n%2: upd.append((c-.5,c+.5,z+.03,z+2.3))
            else: up.append((c-.46,c+.46,z+.7,z+2.25))
    so=[]; 
    for i in range(sw): c=d*(i+1)/(sw+1) if sw>1 else d*.3; so.append((c-.42,c+.42,f+.9,f+2.25))
    if ext: so=[o for o in so if not(abs((o[0]+o[1])/2-ext[1])<1.25)] 
    su=[(d*.5-.42,d*.5+.42,f+SHH+.75,f+SHH+2.2)] if st>1 else []
    bo=[(-w*.22-.4,-w*.22+.4,f+1.0,f+2.2)] if inn in('house','rich','casa','bunk') and h-f>2.4 else []
    # roof first, it says how high the walls go
    gf,gs,gb,hy=roof(M,w,d if not ff else d,h,rf,rise,rm,ov if not ff else .3,ff=bool(ff))
    if ff: gt=top or h+1.6; gf=prof(ff,w,gt)
    allf=ops+wn+up+upd
    wall(wl,M,-w/2,w/2,.0 if wl in('adobe','stone','brick','lime','log') else (0 if op else f-.05),gf if not(wl=='clap' and ff in('flat',None) and rf not in('gy',)) else gf(0),allf)
    if ff: # back of the false front, seen over the roof
        sheet('woodgrey' if wl not in('brick','stone','adobe','lime') else wl,B@T_((0,d-.12,0)),-w/2,w/2,h-.3,lambda x:gf(-x),(),0,ax=1); [Q('woodgrey',[M@V3(q) for q in ((s*w/2,-.01,h-.3),(s*w/2,.13,h-.3),(s*w/2,.13,gf(w/2-.01)),(s*w/2,-.01,gf(w/2-.01)))[::s]],[(0,0),(.07,0),(.07,1),(0,1)],(.8,.8,.8)) for s in(-1,1)]; cornice(M,gf,w)
        if ff=='flat' and not LOD: brackets(M,'T',-w/2+.15,w/2-.15,-.03,gf(0)-.12,max(5,int(w/.75)),.3)
    for s in(-1,1):
        X=side(M,s,w,d); g=gs
        if isinstance(gs,tuple): q_=gs[1]; g=(lambda x,q_=q_:q_(x)) if s>0 else (lambda x,q_=q_:q_(d-x))
        o=so if s>0 else [(d-b,d-a,c,e) for a,b,c,e in so]; o=list(o)
        if ext and ext[0]!=s and ext: o=[(d-b,d-a,c,e) if s<0 else (a,b,c,e) for a,b,c,e in[(d*(i+1)/(sw+1)-.42,d*(i+1)/(sw+1)+.42,f+.9,f+2.25) for i in range(sw)]]
        if inn in('gun','law') and sw>1: o=[q for q in o if (q[0]+q[1])/2<d*.5] if s>0 else [q for q in o if (q[0]+q[1])/2>d*.5]
        if inn in('barA','barC','store','hotel','barber','dress','wire','assay') : o=[] if (s<0 and inn!='barC') or (s>0 and inn=='barC') else o
        k2='rough' if wl in('clap','vert','bb') and ff else wl; wall(k2 if wl!='clap' or ff else 'clap',X,0,d,0 if wl in('adobe','stone','brick','lime','log') else f-.05,g if callable(g) else g,o+su)
        for q in o: win(X,q,'T',t,curtain=inn not in('barn','smith')); reveal(X,q,t,'wood' if wl not in('adobe','lime') else 'plaster')
        for q in su: win(X,q,'T'); 
        if shell and not nofloor and not op or inn=='smith': inner(X,t if 1 else 0,d-t,f,hc,o,t,sty,wains)
        if wl not in('adobe','stone','brick','lime','log'): bx('wooddark' if not col3 else 'stone',X,(d/2,.03,f/2-.25),(d,.06,f+.45),0)
        if s==-1: SL=o
        else: SR=o
    k2='rough' if wl in('clap','vert','bb') and ff else wl; wall(k2,B,-w/2,w/2,0 if wl in('adobe','stone','brick','lime','log') else f-.05,(gb if rf!='gy' else gb) if callable(gb) else gb,bo)
    for q in bo: win(B,q,'T',t); reveal(B,q,t,'wood' if wl not in('adobe','lime') else 'plaster')
    if wl not in('adobe','stone','brick','lime','log'):
        for X in(M,B): (None if op and X is M else bx('wooddark' if not col3 else 'stone',X,(0,.03,f/2-.25),(w,.06,f+.45),0))
        if corner and wl!='log':
            zt=min(gf(w/2-.02),h+9); [bx('T',M,(s*(w/2-.03),-.045,(zt+f)/2),(.17,.09,zt-f-.02),2,'+y') for s in(-1,1)]
            for s in(-1,1): X=side(M,s,w,d); [bx('T',X,(x,-.03,(h+f)/2),(.15,.07,h-f),2,'+y') for x in(.05,d-.05)]
    if wl=='brick' and not LOD: [quoins(M,s*w/2,0,h if not ff else gf(w/2-.01)-.2,-s) for s in(-1,1)] if col3 else None
    for i,o in enumerate(wn+up): win(M,o,'T',t,shutter=('D' if shut else None),curtain=inn not in('store','barn')); reveal(M,o,t,'wood' if wl not in('adobe','lime') else 'plaster')
    for o in upd: use(SH); kit.door(M,o,'T','D') if not LOD else protos.doorL(M,o,'T','D')
    use(SH)
    if op: [bx('T',M,(s*(w/2-.55),-.05,(f+2.7)/2),(.2,.12,f+2.7),2) for s in(-1,1)]; bx('T',M,(0,-.05,f+2.8),(w-.8,.12,.24),0); (kit.panel('inside',M,ops[0][0],ops[0][1],.3,0,f+2.7) if LOD else None)
    else: odoor(M,dr,t,glass=wl!='log' and inn not in('shack','bunk'),batw=bat,sg=-1 if dx>0 else 1); reveal(M,dr,t,'wood')
    if not LOD and not op: use(PN); kit.panel('inside',M,dr[0],dr[1],t+.02,f,dr[3]); use(SH)
    # inside shell
    R=Rm(); R.x0,R.x1,R.y0,R.y1,R.f,R.h,R.dx,R.sty,R.hm=-w/2+t,w/2-t,t,d-t,f,hc,dx,(sty if not wains else sty),hm
    if not LOD and shell:
        use(IN); inner(M,-w/2+t,w/2-t,f,hc,ops+wn,t,sty,wains); inner(B,-w/2+t,w/2-t,f,hc,bo,t,sty,wains); use(IN)
        if floor=='earth': sheet('daub',Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,f),(0,0,0,1)))@Matrix(((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1))),R.x0,R.x1,R.y0,R.y1,(),0,st=1.2,sc=2.2)
        elif floor=='tile': n=int((R.x1-R.x0)/.42); m=int((R.y1-R.y0)/.42); [bx('tile',I,(R.x0+(i+.5)*(R.x1-R.x0)/n,R.y0+(j+.5)*(R.y1-R.y0)/m,f-.02),((R.x1-R.x0)/n-.02,(R.y1-R.y0)/m-.02,.04),0,'-z -x +x -y +y',col=kit.tint(.25)) for i in range(n) for j in range(m)]; bx('daub',I,(0,d/2,f-.03),(w-2*t,d-2*t,.04),0,'-z')
        else: planks(I,floor,R.x0,R.x1,R.y0,R.y1,f+.002,w=.24,a=.22)
        # ceiling: boards on beams
        x=R.x0; 
        while x<R.x1-.02: ww_=min(.32,R.x1-x); bx('wood' if floor!='earth' else 'woodgrey',I,(x+ww_/2,(R.y0+R.y1)/2,hc+.02),(ww_-.008,R.y1-R.y0,.03),1,'+z -x +x',col=tuple(c*.8 for c in kit.tint(.2))); x+=ww_
        nb=max(2,round((R.y1-R.y0)/1.3)); [bx('wooddark',I,(0,R.y0+(i+.5)*(R.y1-R.y0)/nb,hc-.07),(R.x1-R.x0,.11,.15),0) for i in range(nb)]
        fill(R,inn); ROOM.append([R.x0,R.x1,R.y0,R.y1,f,hc,dx]); use(SH)
    # outside fittings
    if po: porch2(M,**{**dict(w=w,cx=0,dep=2.1,zf=f,ph=f+2.55,roofm=rm if rm!='flatq' else 'shingle',step=dx),**po})
    else: bx('wood' if wl not in('adobe','stone','lime') else 'stone',M,(dx,-.42,f*.5),(1.5,.7,f*.55),0) if not op else None
    if bal and not LOD or bal:
        zf=f+SHH; dep=2.1; n=max(2,round(w/2.5)); xs=[-w/2+.12+i*(w-.24)/n for i in range(n+1)]; yy=-dep+.2; planks(M,'woodgrey',-w/2-.05,w/2+.05,-dep-.05,0,zf); bx('T',M,(0,yy-.18,zf-.12),(w+.1,.05,.26),0); [rail(M,'T',a+.07,b-.07,yy,zf) for a,b in zip(xs,xs[1:])]
        for i in range(int(w/.7)+1): bx('wood',M,(-w/2+.06+i*(w-.12)/int(w/.7),-dep/2,zf-.13),(.06,dep,.16),1)
        if bal==2: z2=zf+2.6; [post(M,'T',x,yy,zf,z2,.12) for x in xs]; bx('T',M,(0,yy,z2+.09),(w,.13,.2),0); slope(M,rm,-w/2-.18,w/2+.18,-dep-.15,z2+.2,-w/2-.18,w/2+.18,.02,z2+.75)
    for c in ch: 
        if c[0]=='p': stovepipe(M,c[1],c[2],hy(c[1],c[2])-.2,hy(c[1],c[2])+1.0)
        else: chim(M,c[1],c[2],hy(c[1],c[2])-.4,max(h+rise,hy(c[1],c[2]))+.7,c[0])
    if ext: chimx(M,ext[0],w,ext[1],h,h+(rise if rf in('gx','gam','salt') else .4)+.6,ext[2])
    for x,y,z in dorm: dormer(M,x,y,z,mat=rm)
    if sg is not None:
        ph=f+2.55+.9 if po and po.get('kind','shed') in('shed','hipp') else f+2.75; tz=gf(0); sz=sgy or (((ph+tz)/2-.12) if st==1 else (f+st*SHH+tz)/2-.1); hh=min(1.0,max(.45,(tz-ph)-.5 if st==1 else tz-(f+st*SHH)-.45)); sw_=min(w*.76,hh*4.4) if ff or rf!='gy' else 2.7; sgn(M,sg,0,sz,sw_,-.13,min(hh,sw_/4+.2))
    if awning: awn(M,-w/2+.25,w/2-.25,f+2.95,1.8,awning)
    for k,x,y in cl: town.clutter(M@T_((0,0,(f-.38) if y>-2.1 and po else (-.0))),w,[(k,x,y)]) if not(y>-2.1 and not po) else None
    use(SH)
def K(**k): return lambda:make(**k)
KD={}
# homes
KD['n01']=K(w=8.4,d=6.8,wl='clap',rise=1.9,inn='house',sty='wallA',wains=.95,po=dict(),ch=(('brick',2.4,4.2),),cl=(('n',2.4,-.45),('b',-3.6,-.5)))
KD['n02']=K(w=6.6,d=7.4,wl='clap',rf='gy',rise=2.3,h=3.2,inn='house',sty='plaster',dx=-1.4,ww=1.0,po=dict(kind='gab',w=2.6,cx=-1.4,dep=1.7),ch=(('brick',1.6,4.4),),shut=1)
KD['n03']=K(w=7.8,d=7.2,wl='clap',rf='hip',rise=2.0,h=3.3,inn='rich',sty='wallB',wains=.9,po=dict(kind='hipp',w=7.8),ch=(('brick',-1.8,4.6),),dorm=((0,1.0,3.75),))
KD['n04']=K(w=6.6,d=5.2,wl='log',rise=1.6,h=2.75,f=.3,inn='cabin',sty='log',sw=1,ww=.75,ext=(1,2.9,'stone'),dx=-.9,rm='shingle',cl=())
KD['n05']=K(w=7.4,d=5.4,wl='log',rf='salt',rise=1.5,h=2.95,f=.3,inn='cabin',sty='log',sw=1,ww=.75,ext=(1,2.9,'stone'),dx=-.7,rm='board',po=dict(kind='shed',m='wood',dep=1.9,rail_=2,ph=2.5),cl=(('b',-3.0,-.5),))
KD['n06']=K(w=7.2,d=6.,wl='stone',rise=1.9,h=2.9,inn='cabin',sty='plaster',sw=1,ext=(1,3.3,'stone'),dx=-.6,shut=1,rm='shingle')
KD['n07']=K(w=7.8,d=7.2,wl='brick',st=2,rf='hip',rise=1.6,inn='rich',sty='wallC',wains=.9,po=dict(kind='gab',w=2.6,dep=1.6),ch=(('brick',2.6,4.),('brick',-2.6,4.)),shut=1,col3=1)
KD['n08']=K(w=7.2,d=6.8,wl='clap',rf='salt',rise=1.8,h=3.3,inn='house',sty='pwhite',dx=.9,ch=(('stone',-.6,3.2),),po=None,shut=1)
KD['n09']=K(w=7.4,d=6.6,wl='bb',rf='gam',rise=2.5,h=2.95,inn='house',sty='wood',dx=0,po=dict(kind='shed',w=4.2,dep=1.7),ch=(('p',2.2,4.6),),dorm=())
KD['n10']=K(w=5.4,d=7.6,wl='clap',rf='gy',rise=1.8,h=3.0,inn='house',sty='wallA',dx=-1.1,ww=.85,po=dict(kind='shed',dep=1.8),ch=(('brick',1.1,4.6),))
KD['n11']=K(w=5.6,d=4.6,wl='rough',rf='shed',rise=.75,h=2.55,rm='tin',inn='shack',sty='woodgrey',sw=1,ww=.75,dx=-.9,corner=0,ch=(('p',1.9,3.6),),floor='woodgrey')
KD['n12']=K(w=8.2,d=6.8,wl='clap',st=2,rf='gx',rise=1.8,inn='house',sty='wallB',wains=.95,po=dict(kind='hipp',dep=2.2),ch=(('brick',-3.3,3.4),('brick',3.3,3.4)),cl=(('n',-2.4,-.45),))
KD['n13']=K(w=8.6,d=6.6,wl='bb',rf='gx',rise=2.2,h=3.0,inn='house',sty='plaster',dx=1.1,po=dict(kind='shed',w=5.2,cx=1.5,dep=1.9),dorm=((-2.4,.55,3.15),(1.4,.55,3.15)),ch=(('stone',-3.0,4.0),))
KD['n14']=K(w=5.2,d=5.6,wl='rough',rf='gy',rise=2.0,h=2.7,rm='tin',inn='shack',sty='woodgrey',sw=1,ww=.75,dx=-.7,ch=(('p',1.7,4.5),),floor='woodgrey',po=dict(kind='shed',w=2.4,cx=-.7,dep=1.2,m='wood',rail_=0,ph=2.45,rm=None) if 0 else None)
KD['n15']=K(w=8.0,d=6.4,wl='vert',rf='hip',rise=1.7,h=3.0,rm='tin',inn='house',sty='pwhite',dx=-.8,po=dict(kind='hipp',dep=2.0),ch=(('p',2.2,4.4),),cl=(('cc',3.0,-.6),))
KD['n16']=K(w=6.4,d=5.4,wl='stone',rf='gy',rise=1.9,h=2.8,rm='board',inn='cabin',sty='stone',sw=1,ext=(1,2.9,'stone'),dx=-.9,ww=.75)
KD['n17']=K(w=7.8,d=7.0,wl='clap',rf='gam',rise=2.7,h=3.0,inn='house',sty='wallC',wains=.9,dx=-1.0,po=dict(kind='hipp',w=7.8,dep=2.1),ch=(('brick',2.6,4.4),),cl=(('n',2.0,-.45),))
KD['n18']=K(w=6.6,d=7.4,wl='clap',st=2,rf='gy',rise=2.1,inn='house',sty='wallA',wains=.95,dx=-1.2,po=dict(kind='shed',dep=1.9),ch=(('brick',1.9,4.2),),shut=1)
KD['n19']=K(w=8.0,d=6.4,wl='brick',rf='gx',rise=2.0,h=3.1,inn='rich',sty='plaster',dx=.0,shut=1,po=dict(kind='gab',w=2.8,dep=1.6),ch=(('brick',-3.4,3.2),('brick',3.4,3.2)),col3=1)
KD['n20']=K(w=6.8,d=7.0,wl='bb',rf='gy',rise=3.0,h=3.0,inn='house',sty='wood',dx=1.2,ww=.9,po=dict(kind='gab',w=2.8,cx=1.2,dep=2.0),ch=(('stone',-1.6,4.0),),cl=(('b',-2.6,-.5),))
KD['n21']=K(w=7.4,d=6.6,wl='stone',st=2,rf='gx',rise=1.7,inn='rich',sty='plaster',dx=-.7,sw=1,po=dict(kind='shed',w=4.0,cx=-.7,dep=1.7),ch=(('stone',3.0,3.3),))
KD['n22']=K(w=6.8,d=6.2,wl='vert',rf='hip',rise=1.9,h=2.95,rm='shingle',inn='house',sty='pwhite',dx=.9,po=None,shut=1,ch=(('brick',-1.4,3.6),))
KD['a01']=K(w=5.8,d=5.2,wl='adobe',rf='flat',rm='adobe',h=2.95,inn='casa',sty='adobe',sw=1,ww=.7,dx=-.6,floor='earth',rise=0)
KD['a02']=K(w=8.4,d=5.6,wl='adobe',rf='flat',rm='adobe',h=3.1,inn='casa',sty='plaster',sw=1,ww=.8,dx=.7,floor='tile',rise=0,po=dict(kind='ramada',dep=2.3,ph=2.6),cl=())
KD['a03']=K(w=7.6,d=6.,wl='lime',rf='gx',rise=1.5,rm='tile',h=3.0,inn='casa',sty='plaster',sw=1,floor='tile',dx=-.5,shut=1)
KD['a04']=K(w=8.4,d=6.,wl='lime',rf='gx',rise=1.7,rm='tile',h=3.7,inn='casa',sty='plaster',sw=1,floor='tile',dx=0,po=dict(kind='arcade',dep=2.0,ph=1.95))
KD['a05']=K(w=6.2,d=6.4,wl='lime',rf='gy',rise=1.4,rm='tile',h=3.1,inn='casa',sty='adobe',sw=1,floor='earth',dx=1.0,ww=.75)
KD['a06']=K(w=7.0,d=5.2,wl='adobe',rf='shed',rise=.6,rm='board',h=2.8,inn='casa',sty='adobe',sw=1,floor='earth',dx=.9,ww=.7,po=dict(kind='ramada',w=3.6,cx=.9,dep=1.8,ph=2.5))
# shops and bars
S_=dict(f=.38)
def SP(**k): return K(**{**dict(f=.38,rf='gy',rise=1.2,h=3.7,po=dict(dep=2.4,rail_=0)),**k})
KD['s01']=SP(w=8.8,d=10,wl='clap',st=2,ff='flat',top=9.0,sg=0,inn='barA',sty='wallC',wains=1.1,dw=1.6,bat=True,bal=2,lit=1,ch=(('brick',2.4,6),),cl=(('b',-3.7,-.5),('n',2.9,-.45)))
KD['s02']=SP(w=7.8,d=9.4,wl='vert',ff='step',top=6.1,sg=0,inn='barB',sty='pgreen',wains=1.1,dw=1.5,bat=True,ch=(('p',-3.0,5.2),),cl=(('b',3.2,-.5),('b',2.6,-.55)))
KD['s03']=SP(w=8.2,d=8.8,wl='log',h=3.4,ff='peak',top=5.9,sg=0,inn='barC',sty='log',dw=1.5,bat=True,sw=1,po=dict(dep=2.2,m='wood',rail_=2),ch=(('stone',-3.4,4.6),))
KD['s04']=SP(w=8.6,d=7.2,wl='adobe',rf='flat',rm='adobe',rise=0,h=3.3,ff='mission',top=5.0,sg=0,inn='barC',sty='plaster',dw=1.4,sw=1,ww=.85,floor='tile',hm='adobe',po=dict(kind='ramada',dep=2.4,ph=2.75))
KD['s05']=SP(w=8.4,d=9.4,wl='clap',ff='flat',top=6.3,sg=1,inn='store',sty='pwhite',dw=1.5,ww=1.8,nw=1,cl=(('cc',3.0,-.6),('b',-3.5,-.5),('s',-2.6,-.6)))
KD['s06']=SP(w=8.0,d=9.6,wl='brick',ff='round',top=6.0,sg=1,inn='store',sty='plaster',dw=1.5,ww=1.7,nw=1,po=None,awning=(.25,.45,.35),rf='gy',ch=(('brick',2.6,6),))
KD['s07']=SP(w=7.2,d=8.6,wl='vert',ff='step2',top=6.0,sg=5,inn='gun',sty='wood',ww=1.6,nw=1,cl=(('cc',2.6,-.6),))
KD['s08']=SP(w=9.2,d=10.8,wl='clap',st=2,ff='curve',top=9.2,sg=4,inn='hotel',sty='wallA',wains=1.0,dw=1.5,bal=1,shut=1,ch=(('brick',-2.8,7),),cl=(('n',2.8,-.45),))
KD['s09']=SP(w=8.2,d=10,wl='brick',st=2,rf='hip',rise=1.6,sg=4,sgy=3.65,inn='hotel',sty='wallB',wains=1.0,dw=1.3,po=dict(kind='shed',dep=2.0,ph=2.75),ch=(('brick',2.8,6),),col3=1)
KD['s10']=SP(w=8.2,d=9.2,wl='brick',ff='peak',top=6.4,sg=2,inn='bank',sty='wallC',wains=1.1,dw=1.4,po=None,col3=1,h=3.9)
KD['s11']=SP(w=7.4,d=8.8,wl='stone',ff='step',top=5.8,sg=2,inn='bank',sty='plaster',wains=1.0,po=None,sw=1)
KD['s12']=SP(w=7.6,d=8.4,wl='stone',rf='hip',rise=1.7,h=3.4,sg=3,sgy=3.0,inn='law',sty='stone',dx=-.8,sw=2,po=dict(dep=2.0,rail_=0,ph=2.8),ff=None)
KD['s13']=SP(w=7.6,d=8.6,wl='bb',ff='flat',top=5.8,sg=3,inn='law',sty='wood',dx=.6,cl=(('n',-2.4,-.45),))
KD['s14']=SP(w=7.2,d=8.6,wl='clap',rf='gy',rise=2.4,h=3.4,ff=None,sg=11,sgy=4.35,inn='doc',sty='pwhite',dx=-.8,po=dict(kind='hipp',dep=2.0),ch=(('brick',2.0,5),))
KD['s15']=SP(w=7.0,d=9.0,wl='clap',ff='curve',top=5.9,sg=6,inn='barber',sty='plaster',wains=1.1,po=None,awning=(.8,.2,.2),ww=1.5,nw=1)
KD['s16']=SP(w=7.4,d=8.8,wl='vert',ff='round',top=5.8,sg=8,inn='under',sty='woodgrey',ww=1.5,nw=1,dw=1.4)
KD['s17']=SP(w=7.0,d=8.4,wl='clap',ff='step',top=5.9,sg=10,inn='wire',sty='pwhite',po=dict(dep=2.0,rail_=0,kind='hipp'),dx=.5)
KD['s18']=SP(w=7.4,d=8.2,wl='log',h=3.4,ff='step2',top=5.6,sg=9,inn='assay',sty='wood',sw=1,ch=(('brick',.4,7.6),),po=dict(dep=2.0,m='wood',rail_=0))
KD['s19']=SP(w=7.8,d=7.8,wl='rough',rf='gy',rise=1.7,h=3.3,rm='tin',sg=7,sgy=4.0,inn='smith',sty='woodgrey',op=1,f=.06,po=None,floor='earth',ff=None,ch=(('brick',0,6.6),),corner=0)
KD['s20']=SP(w=7.2,d=8.2,wl='clap',ff='peak',top=6.0,sg=13,inn='dress',sty='wallA',wains=.9,ww=1.7,nw=1,po=dict(dep=2.0,rail_=0,kind='gab',w=3.0))
KD['s21']=SP(w=8.0,d=9.0,wl='bb',ff='step',top=5.9,sg=12,inn='cafe',sty='pwhite',wains=1.0,ww=1.5,nw=1,po=None,awning=(.35,.5,.7),ch=(('p',-1.2,8.2),))
KD['s22']=SP(w=8.4,d=8.8,wl='rough',rm='tin',ff='flat',top=5.6,sg=0,inn='barB',sty='woodgrey',floor='woodgrey',dw=1.4,bat=True,po=dict(dep=2.2,m='wood',rail_=2,roofm='tin'),ch=(('p',-3.0,5.2),),corner=0)
KD['s23']=SP(w=7.8,d=8.6,wl='clap',st=2,ff='step2',top=8.7,sg=15,inn='hotel',sty='plaster',wains=1.0,dx=0,dw=1.2,ch=(('brick',2.4,6),))
KD['s24']=SP(w=8.2,d=7.4,wl='lime',rf='flat',rm='adobe',rise=0,h=3.4,ff='mission',top=5.1,sg=1,inn='store',sty='plaster',ww=1.1,nw=1,floor='tile',po=dict(kind='ramada',dep=2.2,ph=2.75),dw=1.3)
KD['bunk']=K(w=13,d=5.4,wl='rough',rise=1.7,h=3.0,inn='bunk',sty='woodgrey',floor='woodgrey',nw=3,ww=.85,sw=1,po=dict(dep=2.0,m='wood',rail_=2),ch=(('p',0,3.9),),corner=0)
KD['bunk2']=K(w=11.6,d=5.6,wl='log',rise=1.7,h=3.0,rm='board',inn='bunk',sty='log',nw=2,ww=.8,sw=1,po=dict(dep=1.9,m='wood',rail_=0,w=5),ch=(('p',0,3.9),))
KD['chap']=lambda:chap('clap','P','pwhite')
KD['chap2']=lambda:chap('stone','stone','plaster')
def chap(wl,m,sty):
    make(w=6.4,d=10.4,wl=wl,rf='gy',rise=3.0,h=4.0,f=.32,inn='church',sty=sty,dw=1.4,ww=.8,nw=1,sw=3,ov=.35,po=None)
    X=T_((0,1.5,0))
    for q in range(4): F=X@Zr(q*math.pi/2); sheet('P' if wl=='clap' else 'stone',F,-.85,.85,5.6,8.7,[(-.4,.4,7.0,8.2)],-.85,ax=1); kit.panel('inside',F,-.4,.4,-.5,7.0,8.2); [bx('T',F,(s*.85,-.85,7.15),(.12,.12,3.1),2) for s in(-1,1)]; slope(F,'shingle',-1.1,1.1,-1.1,8.55,-.03,.03,0,11.2,False)
    bx('wood',X,(0,0,11.8),(.08,.08,1.3),2); bx('wood',X,(0,0,12.0),(.6,.08,.08),0)
def barnk(rf,wl,w,d,rise,rm):
    def f():
        global LOD
        make(w=w,d=d,wl=wl,rf=rf,rise=rise,h=4.0,rm=rm,f=.05,inn='barn',sty='woodgrey',op=0,dw=3.4,dh=3.0,floor='earth',sw=3,nw=1,ww=.01,po=None,ov=.5)
    return f
KD['barn1']=barnk('gy','vert',10.6,10.,3.0,'shingle'); KD['barn2']=barnk('gam','vert',10.,10.4,3.4,'tin') ; KD['barn3']=barnk('gy','rough',9.6,9.4,2.6,'board')
# a house going up: bare frame first, then half boarded with ladders and staging
def frame_(stage):
    w,d,h,f=8.4,6.8,3.3,.32; use(SH); W='wood'
    for X,L in((I,w),(bk(I,d),w)): sheet('stone',X,-L/2,L/2,-1.5,f*.6,(),.03,st=1.5)
    for s in(-1,1): sheet('stone',side(I,s,w,d),0,d,-1.5,f*.6,(),.03,st=1.5)
    planks(I,W,-w/2,w/2,0,d,f,.22)
    def studs(X,x0,x1,ops):
        n=round((x1-x0)/.5)
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            for p,q in kit.cuts(f,h,[(o[2],o[3]) for o in ops if o[0]<x<o[1]]): bx(W,X,(x,.05,(p+q)/2),(.06,.1,q-p),2)
        for z in(f+.03,h-.03,h+.04): bx(W,X,((x0+x1)/2,.05,z),(x1-x0,.1,.06),0)
        for o in ops:
            for z in(o[2],o[3]): z>f+.1 and bx(W,X,((o[0]+o[1])/2,.05,z),(o[1]-o[0],.1,.07),0)
            for x in o[:2]: bx(W,X,(x,.05,(f+h)/2),(.06,.1,h-f),2)
    fo=[(-.5,.5,f,f+2.3),(-3.2,-2.2,f+.85,f+2.3),(2.2,3.2,f+.85,f+2.3)]; so=[(2.,2.9,f+.9,f+2.25),(4.2,5.1,f+.9,f+2.25)]
    studs(I,-w/2,w/2,fo); studs(bk(I,d),-w/2,w/2,[]); [studs(side(I,s,w,d),0,d,so) for s in(-1,1)]
    for s in(-1,1): X=side(I,s,w,d); bx(W,X,(1.,.0,(f+h)/2),(2.9,.03,.14),0,rot=('Y',-1.05)); 
    if stage:
        rise=1.9; n=17
        for i in range(n):
            x=-w/2+i*w/(n-1)
            for s in(-1,1): L=math.hypot(d/2+.4,rise*(1+.4/(d/2))); bx(W,I,(x,d/2+s*(d/4+.2),h+rise/2-.1),(.05,L,.13),1,rot=('X',-s*math.atan2(rise,d/2)))
        bx(W,I,(0,d/2,h+rise+.02),(w,.05,.18),0)
        wall('clap',I,-w/2,w/2,f-.05,f+1.7,fo); wall('clap',side(I,1,w,d),0,d,f-.05,h,so); sheet('woodgrey',side(I,1,w,d)@T_((0,.02,0))@Zr(math.pi),-d,0,f,h,[(-b,-a,c,e) for a,b,c,e in so],0); slope(bk(I,d),'board',-w/2-.3,w/2-1.8,-.4,h-.22,-w/2-.3,w/2-1.8,d/2,h+rise)
        for x in(-3.6,0,3.6): # staging in front
            for y in(-.7,-1.7): cyl('wood',I,(x,y,-.3),.06,.05,4.4,7)
            bx('wood',I,(x,-1.2,1.75),(.07,1.2,.1),1)
        planks(I,'woodgrey',-4.1,4.1,-1.65,-.75,1.85,.22,.05,'x'); L=math.hypot(1.1,2.6)
        for s in(-1,1): bx(W,I,(2.0+s*.22,-2.1,1.2),(.06,.07,2.9),2,rot=('X',.35))
        for i in range(8): bx(W,I,(2.0,-2.58+i*.12,.12+i*.32),(.44,.05,.05),0)
    X=T_((-w/2-1.9,1.6,0))
    for r in range(3 if stage else 6):
        for k in range(5): bx('wood',X,((k-2)*.2,1.2,.1+r*.09),(.18,3.4,.06),1,j=.01)
    bx('wood',T_((w/2+1.3,.8,0)),(0,0,.72),(1.6,.3,.07),0); [bx('wood',T_((w/2+1.3,.8,0)),(s*.6,q*.2,.36),(.07,.07,.8),2,rot=('X',q*.25)) for s in(-1,1) for q in(-1,1)]; kit.barrel(I,w/2+1.2,2.0); kit.crate(I,w/2+1.9,2.3,0,.6,.3)
KD['fr1']=lambda:frame_(0); KD['fr2']=lambda:frame_(1)
# rooms only, for the buildings of the first town, whose outsides are made in town.py
def ins(w,d,f,hc,dr,wn,sr,sl,inn,sty,wains=0,floor='wood',bo=(),shut_=None):
    use(SH); t=.16; g=hc+.4 # a plain box so that the light is right
    B=bk(I,d); sheet('wood',I,-w/2,w/2,0,g,[dr,*wn]); sheet('wood',B,-w/2,w/2,0,g,bo); Q('wood',[V3(q) for q in((-w/2,0,g),(w/2,0,g),(w/2,d,g),(-w/2,d,g))],[(0,0)]*4)
    for s,o in((1,sr),(-1,sl)): X=side(I,s,w,d); sheet('wood',X,0,d,0,g,o); inner(X,t,d-t,f,hc,o,t,sty,wains); use(PN); [kit.panel('winp',X,q[0],q[1],.1,q[2],q[3]) for q in o]; use(SH)
    use(IN); odoor(I,dr,t,glass=dr[1]-dr[0]<1.3); [reveal(X,q,t,'wood') for X,L in((I,[dr,*wn]),(side(I,1,w,d),sr),(side(I,-1,w,d),sl),(B,bo)) for q in L]
    inner(I,-w/2+t,w/2-t,f,hc,[dr,*wn],t,sty,wains); inner(B,-w/2+t,w/2-t,f,hc,list(bo),t,sty,wains); use(IN); R=Rm(); R.x0,R.x1,R.y0,R.y1,R.f,R.h,R.dx,R.sty,R.hm=-w/2+t,w/2-t,t,d-t,f,hc,(dr[0]+dr[1])/2,sty,'brick'
    if floor=='earth': sheet('daub',Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,f),(0,0,0,1))),R.x0,R.x1,R.y0,R.y1,(),0,st=1.2,sc=2.2)
    else: planks(I,floor,R.x0,R.x1,R.y0,R.y1,f+.002,w=.24,a=.22)
    x=R.x0
    while x<R.x1-.02: ww_=min(.32,R.x1-x); bx('wood',I,(x+ww_/2,d/2,hc+.02),(ww_-.008,d-2*t,.03),1,'+z -x +x',col=tuple(c*.8 for c in kit.tint(.2))); x+=ww_
    nb=max(2,round(d/1.3)); [bx('wooddark',I,(0,R.y0+(i+.5)*(R.y1-R.y0)/nb,hc-.07),(R.x1-R.x0,.11,.15),0) for i in range(nb)]
    fill(R,inn); ROOM.append([R.x0,R.x1,R.y0,R.y1,f,hc,R.dx]); use(PN); kit.panel('inside',I,dr[0],dr[1],t+.02,f,dr[3]); [kit.panel('winp',I,o[0],o[1],.1,o[2],o[3]) for o in wn]; [kit.panel('winp',B,o[0],o[1],.1,o[2],o[3]) for o in bo]; use(SH)
def tk(w,d,inn,sty,wains=0,win='std',dbl=False,floor='wood'):
    f=.38; dw=1.7 if dbl else 1.05; wn=[]; sw=(w/2-dw/2-.5)
    for s in(-1,1):
        n=2 if sw>3 else 1
        for i in range(n): cw=min(1.7 if win=='shop' else 1.05,sw/n-.35); cx=s*(dw/2+.45+(i+.5)*sw/n); wn.append((cx-cw/2,cx+cw/2,f+(.55 if win=='shop' else .85),f+2.6))
    so=[(d*.3,d*.3+.95,f+.95,f+2.4),(d*.68,d*.68+.95,f+.95,f+2.4)]
    return lambda:ins(w,d,f,f+3.15,(-dw/2,dw/2,f,f+2.65),wn,so,so,inn,sty,wains,floor)
KD['t01']=tk(7.4,10,'gun','wood',0,'shop'); KD['t02']=tk(8.6,11,'hotel','wallC',1.0); KD['t03']=tk(7.2,9,'wire','pwhite'); KD['t04']=tk(8.4,10,'under','woodgrey'); KD['t05']=tk(8.4,11,'store','pwhite',0,'shop',True); KD['t06']=tk(8.0,10,'bank','wallB',1.1); KD['t07']=tk(7.0,9,'barber','plaster',1.1); KD['t08']=tk(8.6,10,'law','wood'); KD['t09']=tk(9.4,12,'barn','woodgrey',0,'std',True,'earth'); KD['t10']=tk(7.6,10,'doc','pwhite'); KD['t11']=tk(7.6,10,'assay','wood')
KD['t12']=lambda:ins(8,14,.32,5.0,(-.8,.8,.32,3.3),[(-2.9,-2.0,1.6,4.2),(2.0,2.9,1.6,4.2)],[(x,x+.9,1.6,4.2) for x in(2,5.3,8.6,11.5)],[(x,x+.9,1.6,4.2) for x in(2,5.3,8.6,11.5)],'church','pwhite',1.0)
KD['t13']=lambda:ins(10.5,7.6,.38,3.35,(-.55,.55,.38,2.65),[(-3.9,-2.9,1.1,2.75),(2.9,3.9,1.1,2.75)],[(2.736,3.686,1.15,2.55)],[(2.736,3.686,1.15,2.55)],'house','wallA',.95,bo=[(-3,-2,1.1,2.6),(2,3,1.1,2.6)])
if __name__=='__main__':
    pass

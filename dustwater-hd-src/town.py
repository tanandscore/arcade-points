import sys; sys.path.insert(0,'/home/claude/dwtown')
from kit import *
import kit
ZB=.38; W=7.2; WALK=2.5
def frame(side,y): 
    if isinstance(side,Matrix): return side
    return Matrix(((0,1,0,W),(-1,0,0,y),(0,0,1,0),(0,0,0,1))) if side>0 else Matrix(((0,-1,0,-W),(1,0,0,y),(0,0,1,0),(0,0,0,1)))
def side(M,s,w,d): # frame of side wall, x along wall, facing outward
    return M@Matrix(((0,1*-s*1,0,s*w/2),(s,0,0,0 if s>0 else d),(0,0,1,0),(0,0,0,1))) if True else None
def ffront(w,top,kind):
    if kind=='step': return lambda z:(-w/2,w/2) if z<top-.75 else (-w*.3,w*.3)
    if kind=='curve': return lambda z:(-w/2,w/2) if z<top-.9 else (-w/2*math.sqrt(max(.02,1-((z-top+.9)/.95)**2))*.72,)*1+(w/2*math.sqrt(max(.02,1-((z-top+.9)/.95)**2))*.72,)
    return None
INT=[]; ROCKS=[]; TREES=[]
def chair(X,m='wood'):
    c=tint(.2)
    for x in(-.19,.19):
        for y in(-.18,.18): cyl(m,X,(x,y,0),.02,.022,.45 if y<0 else .95,7,False,c)
    box(m,X,(0,0,.46),(.44,.42,.035),0,col=c)
    for z in(.62,.75,.90): box(m,X,(0,.18,z),(.38,.022,.07),0,col=c)
    for y in(-.18,.18): box(m,X,(0,y,.2),(.38,.02,.025),0,col=c)
def bottle(X,x,y,z,k=None):
    c=k or rnd.choice(((.30,.62,.30),(1.15,.55,.16),(.75,.32,.10),(.9,.95,.85),(.22,.36,.20))); r=rnd.uniform(.032,.042); h=rnd.uniform(.17,.24)
    cyl('bottle',X,(x,y,z),r,r,h,9,False,c); cyl('bottle',X,(x,y,z+h),r,.013,.05,9,False,c); cyl('bottle',X,(x,y,z+h+.05),.013,.014,.07,8,True,c)
    if rnd.random()<.7: cyl('cloth',X,(x,y,z+.05),r+.001,r+.001,.08,9,False,(1.3,1.2,1.0))
def tumbler(X,x,y,z): cyl('bottle',X,(x,y,z),.030,.036,.085,9,False,(.95,.95,.9)); cyl('bottle',X,(x,y,z+.005),.030,.033,.04,9,True,(1.2,.6,.15))
def oil(X,x,y,z): cyl('brass',X,(x,y,z),.075,.05,.07,12); cyl('brass',X,(x,y,z+.07),.03,.045,.04,10); cyl('lit',X,(x,y,z+.11),.035,.045,.08,10,False,(3,3,3)); cyl('lit',X,(x,y,z+.19),.045,.022,.13,10,False,(3,3,3))
def saloon(M,w,d,wn,do_):
    f=ZB; H_=3.3; D=10.6; hw=w/2-.14
    planks(M,'wood',-hw,hw,0,D,f+.002,w=.21,a=.22)
    for i in range(12): box('wooddark',M,(0,.5+i*.92,f+H_-.09),(2*hw,.12,.18),0)
    y=0.
    while y<D: box('wood',M,(0,y+.12,f+H_+.02),(2*hw,.235,.03),0,'+z',col=tuple(c*.8 for c in tint(.2))); y+=.24
    R180=Matrix.Rotation(math.pi,4,'Z')
    def lining(X,x0,x1,ops):
        vert(X,'wooddark',x0,x1,f,f+1.12,[o for o in ops]); vert(X,'pgreen',x0,x1,f+1.12,f+H_,[o for o in ops],w=.2)
        for p,q in cuts(x0,x1,[(o[0]-.1,o[1]+.1) for o in ops if o[2]<f+1.2]): box('wood',X,((p+q)/2,-.045,f+1.14),(q-p,.06,.07),0)
        for p,q in cuts(x0,x1,[(o[0]-.1,o[1]+.1) for o in ops if o[2]<f+.2]): box('wood',X,((p+q)/2,-.04,f+.08),(q-p,.05,.16),0)
        for o in ops:
            if o[2]>f+.3:
                for s in(-1,1): box('wood',X,((o[0]+o[1])/2+s*((o[1]-o[0])/2+.05),-.05,(o[2]+o[3])/2),(.11,.06,o[3]-o[2]+.1),2)
                for z in(o[2]-.04,o[3]+.05): box('wood',X,((o[0]+o[1])/2,-.06,z),(o[1]-o[0]+.24,.08,.10),0)
    lining(M@Matrix.Translation((0,.20,0))@R180,-hw,hw,[(-o[1],-o[0],o[2],o[3]) for o in wn+[do_]])
    lining(M@Matrix.Translation((0,D,0)),-hw,hw,[(2.9,3.8,f,f+2.2)])
    door(M@Matrix.Translation((0,D+.05,0)),(2.9,3.8,f,f+2.2),'wood','pbrown',False)
    for s in(-1,1):
        X=side(M,s,w,d); so=[(d*.3,d*.3+.95,ZB+.95,ZB+2.4),(d*.68,d*.68+.95,ZB+.95,ZB+2.4)]
        Y=X@Matrix.Translation((0,.14,0))@R180; a,b=(-D,0) if s>0 else (-d,-(d-D)); lining(Y,a,b,[(-o[1],-o[0],o[2],o[3]) for o in so])
    # bar along the left wall
    bx=-2.75; b0,b1=2.6,8.6; L=b1-b0; ym=(b0+b1)/2
    for i in range(int(L/.30)): box('wooddark',M,(bx+.27,b0+.15+i*.30,f+.52),(.03,.285,.95),2)
    for i in range(5): box('wood',M,(bx+.29,b0+.1+i*(L-.2)/4,f+.52),(.05,.12,1.0),2)
    box('wood',M,(bx+.02,ym,f+1.07),(.72,L+.12,.07),1); box('wooddark',M,(bx+.30,ym,f+.98),(.06,L,.10),1); cyl('brass',M,(bx+.42,b0+.05,f+.20),.022,.022,L-.1,10,axis='y')
    box('wooddark',M,(bx+.0,b0,f+.5),(.55,.05,1.0),2); box('wooddark',M,(bx+.0,b1,f+.5),(.55,.05,1.0),2)
    wx=-hw+.17; box('wooddark',M,(wx,ym,f+.45),(.34,L,.9),1); box('wood',M,(wx,ym,f+.92),(.42,L+.1,.05),1)
    for z in(1.38,1.80,2.22): box('wood',M,(wx-.03,ym,f+z),(.26,L,.035),1)
    for y in(b0,ym-1.05,ym+1.05,b1): box('wood',M,(wx-.02,y,f+1.72),(.28,.07,1.6),2)
    box('wood',M,(wx,ym,f+2.62),(.40,L+.25,.14),1); box('wood',M,(wx+.05,ym,f+2.73),(.5,L+.4,.06),1)
    for z in(.945,1.40,1.82,2.24):
        y=b0+.12
        while y<b1-.1:
            if z<2.2 and abs(y-ym)<.98: y+=.1; continue
            if rnd.random()<.9: bottle(M,wx+rnd.uniform(-.06,.05),y,f+z)
            y+=rnd.uniform(.09,.17)
    panel('mirror',M@Matrix.Translation((wx-.12,ym,0))@Matrix.Rotation(-math.pi/2,4,'Z')@R180,-.98,.98,0,f+1.0,f+2.18); 
    for y in(3.4,4.7,6.9): tumbler(M,bx+.12,y,f+1.105)
    bottle(M,bx-.05,4.9,f+1.105); bottle(M,bx-.1,7.2,f+1.105); oil(M,bx-.05,b1-.35,f+1.105); INT.append((M@Vector((bx-.05,b1-.35,f+1.35)),34))
    for y in(3.3,4.5,5.7,6.9,8.0): X=M@Matrix.Translation((bx+.78,y,f)); cyl('wooddark',X,(0,0,.70),.17,.17,.045,14); [cyl('wooddark',X@Matrix.Rotation(k*1.57,4,'Z')@Matrix.Translation((.05,0,.7))@Matrix.Rotation(2.98,4,'Y'),(0,0,0),.02,.02,.71,6,False) for k in range(4)]
    # card tables
    for (tx,ty,n,a0) in((2.35,2.7,4,.4),(2.55,5.9,4,.9),(.55,8.3,3,.2)):
        X=M@Matrix.Translation((tx,ty,f)); cyl('wood',X,(0,0,.72),.55,.55,.04,26); cyl('wooddark',X,(0,0,.08),.06,.05,.65,10); [box('wooddark',X@Matrix.Rotation(k*1.57,4,'Z'),(.2,0,.06),(.42,.07,.07),0) for k in range(4)]
        for k in range(n): a=a0+k*math.tau/n; chair(X@Matrix.Translation((.83*math.cos(a),.83*math.sin(a),0))@Matrix.Rotation(a-math.pi/2+rnd.uniform(-.08,.08),4,'Z')); SEATS.append((tx+.83*math.cos(a),ty+.83*math.sin(a),a))
        bottle(X,.05,.12,.762); tumbler(X,.28,.1,.762); tumbler(X,-.25,-.18,.762)
        for k in range(14): a=rnd.random()*6.28; r=rnd.uniform(.1,.42); box('cloth',X@Matrix.Translation((r*math.cos(a),r*math.sin(a),.7635+k*.0006))@Matrix.Rotation(rnd.random()*3,4,'Z'),(0,0,0),(.062,.088,.0006),0,'-z',col=(1.55,1.5,1.4))
    # piano
    X=M@Matrix.Translation((.2+1.0,D-.42,f)); box('wooddark',X,(0,.08,.62),(1.5,.45,1.24),0); box('wood',X,(0,.05,1.26),(1.58,.56,.05),0); box('wooddark',X,(0,-.27,.70),(1.46,.30,.10),0); box('cloth',X,(0,-.30,.757),(1.26,.17,.02),0,col=(1.7,1.65,1.5))
    for k in range(36):
        if k%7 not in(2,6): box('inside',X,(-.60+k*.0342,-.265,.775),(.016,.10,.02),1,col=(1,1,1))
    for s in(-1,1): box('wood',X,(s*.70,-.34,.36),(.08,.10,.70),2)
    box('cloth',X,(0,-.13,1.0),(.42,.02,.28),0,col=(1.5,1.4,1.2)); cyl('wood',X,(0,-.85,.46),.18,.18,.05,14); cyl('wooddark',X,(0,-.85,.0),.10,.04,.46,10); oil(X,-.55,.02,1.285); INT.append((X@Vector((-.55,.02,1.5)),30))
    # stove, rug, barrels, hanging wheel lamps
    X=M@Matrix.Translation((hw-.6,8.9,f)); cyl('iron',X,(0,0,.18),.24,.28,.35,16,False,(.5,.5,.5)); cyl('iron',X,(0,0,.53),.28,.2,.35,16,True,(.5,.5,.5)); cyl('iron',X,(0,0,.88),.075,.075,H_-.85,12,False,(.5,.5,.5)); [cyl('iron',X@Matrix.Rotation(k*2.09,4,'Z'),(.2,0,0),.02,.02,.2,6,False) for k in range(3)]
    for x,y in((hw-.5,.75),(hw-.45,10.1)): barrel(M,x,y,f)
    for lx,ly in((1.0,3.6),(1.2,7.3)):
        X=M@Matrix.Translation((lx,ly,f+2.42)); 
        for i in range(20): a=(i+.5)*math.tau/20; box('wood',X@Matrix.Rotation(a,4,'Z'),(.56,0,0),(.06,.185,.06),1)
        for i in range(6): box('wood',X@Matrix.Rotation(i*math.tau/6,4,'Z'),(.28,0,0),(.54,.035,.04),0)
        cyl('iron',X,(0,0,.0),.008,.008,.86,6,False)
        for i in range(4): oil(X@Matrix.Rotation(i*math.pi/2+.4,4,'Z'),.56,0,.03)
        INT.append((M@Vector((lx,ly,f+2.30)),120))
    for y in(3.6,7.6): X=M@Matrix.Translation((hw-.12,y-1.45,f+1.85)); box('brass',X,(0,0,-.03),(.2,.05,.03),0); oil(X,-.08,0,0); INT.append((X@Vector((-.2,0,.15)),30))
SEATS=[]
def bld(sd,y,w,d,st,top,paint,trim,sg,kind='flat',porch='shed',sidemat='wood',win='std',shutter=None,brick=False,lit=False,roofm='woodgrey',dbl=False,inn=False,op2=True):
    op2=op2 and not inn
    M=frame(sd,y); SH=3.5; h=ZB+st*SH
    ops=[]; doors=[]
    dw=1.7 if dbl else 1.05
    ops.append((-dw/2,dw/2,ZB,ZB+2.65)); wn=[]
    sw=(w/2-dw/2-.5); 
    for s in(-1,1):
        n=2 if sw>3 else 1
        for i in range(n):
            cw=min(1.7 if win=='shop' else 1.05,sw/n-.35); cx=s*(dw/2+.45+(i+.5)*sw/n); wn.append((cx-cw/2,cx+cw/2,ZB+(.55 if win=='shop' else .85),ZB+2.6))
    for k in range(1,st):
        n=max(2,int(w/2.4)); 
        for i in range(n):
            cx=-w/2+(i+.5)*w/n
            if porch=='balcony' and abs(cx)<.6: doors.append((cx-.5,cx+.5,ZB+k*SH+.05,ZB+k*SH+2.45))
            else: wn.append((cx-.48,cx+.48,ZB+k*SH+.75,ZB+k*SH+2.4))
    allo=ops+doors+wn; lim=ffront(w,top,kind)
    if brick: brickwall(M,-w/2,w/2,0,top,allo)
    else: 
        clap(M,paint,-w/2,w/2,ZB,top,allo,lim); box('wooddark',M,(0,.02,ZB/2),(w,.05,ZB),0)
        for s in(-1,1): box(trim,M,(s*(w/2-.02),-.05,(top-(.9 if kind!='flat' else 0)+ZB)/2),(.17,.1,top-(.9 if kind!='flat' else 0)-ZB),2)
    for i,o in enumerate(wn): window(M,o,trim,back=not((inn or op2) and o[2]<ZB+1.5),shutter=shutter if o[2]>ZB+SH and porch!='balcony' else None,lit=lit and i%2==0)
    for o in doors: door(M,o,trim,'pbrown')
    if inn:
        o=ops[0]
        for s in(-1,1): box(trim,M,(s*(dw/2+.05),-.02,ZB+1.33),(.16,.3,2.66),2)
        box(trim,M,(0,-.03,ZB+2.75),(dw+.4,.3,.22),0); box(trim,M,(0,-.1,ZB+2.88),(dw+.55,.2,.05),0)
        kit.SEG=.62; saloon(M,w,d,[q for q in wn if q[2]<ZB+1.5],ops[0]); kit.SEG=0
    elif sg==0: # batwing doors
        o=ops[0]; 
        for s in(-1,1): box(trim,M,(s*(dw/2+.05),-.05,ZB+1.33),(.16,.09,2.66),2)
        box(trim,M,(0,-.06,ZB+2.75),(dw+.4,.1,.22),0); box(trim,M,(0,-.1,ZB+2.88),(dw+.55,.2,.05),0)
        for s in(-1,1):
            X=M@Matrix.Translation((s*dw/2,.03,0))@Matrix.Rotation(s*rnd.uniform(.12,.3),4,'Z'); L=dw/2-.03; c=-s*L/2
            for e in(-1,1): box('pbrown',X,(c+e*(L/2-.05),0,ZB+1.2),(.09,.04,1.25),2)
            for q in(.62,1.2,1.78): box('pbrown',X,(c,0,ZB+q),(L-.1,.035,.1),0)
            k=ZB+.7
            while k<ZB+1.74: box('pbrown',X,(c,0,k),(L-.16,.012,.06),0,rot=('X',.7)); k+=.062
        panel('lit',M,-dw/2,dw/2,2.4,ZB,ZB+2.66)
        for s in(-1,1): p=[Vector((s*dw/2,.05,ZB)),Vector((s*dw/2,2.4,ZB)),Vector((s*dw/2,2.4,ZB+2.65)),Vector((s*dw/2,.05,ZB+2.65))]; quad('inside',[M@q for q in (p if s<0 else p[::-1])],[(0,0)]*4)
    elif op2: # stands open; the leaf and the room come with the inside
        x0,x1,z0,z1=ops[0]
        for s in(-1,1): box(trim,M,(s*(dw/2+.06),-.05,(z0+z1)/2),(.15,.08,z1-z0),2,'+y')
        box(trim,M,(0,-.06,z1+.1),(dw+.34,.1,.2),0); box(trim,M,(0,-.1,z1+.22),(dw+.5,.2,.05),0)
    else: door(M,ops[0],trim,'pbrown',double=dbl)
    # the back of the false front, seen over the roof
    tp=(lambda x:top) if kind=='flat' else (lambda x:top if abs(x)<w*.3 else top-.75) if kind=='step' else (lambda x:top-.9+.95*math.sqrt(max(0,1-(x/(w*.36))**2)) if abs(x)<w*.36 else top-.9)
    vert(M@Matrix.Translation((0,.16,0))@Matrix.Rotation(math.pi,4,'Z'),'woodgrey',-w/2,w/2,h-.35,None,(),tp)
    for s in(-1,1): e_=tp(w/2-.01); p=[Vector((s*w/2,-.01,h-.3)),Vector((s*w/2,.17,h-.3)),Vector((s*w/2,.17,e_)),Vector((s*w/2,-.01,e_))]; quad('woodgrey',[M@q for q in(p if s>0 else p[::-1])],[(0,0),(.08,0),(.08,1),(0,1)],(.8,.8,.8))
    # cornice
    if kind=='flat':
        box(trim,M,(0,-.1,top-.5),(w+.12,.14,.14),0); box(trim,M,(0,-.2,top+.02),(w+.5,.46,.09),0); box(trim,M,(0,-.13,top-.07),(w+.3,.3,.09),0); brackets(M,trim,-w/2+.12,w/2-.12,-.03,top-.1,max(5,int(w/.75)),.34)
    elif kind=='step':
        for (a,b,z) in((-w/2-.12,-w*.3,top-.75),(w*.3,w/2+.12,top-.75),(-w*.3-.12,w*.3+.12,top)): box(trim,M,((a+b)/2,-.1,z+.03),(b-a,.26,.08),0); box(trim,M,((a+b)/2,-.05,z-.06),(b-a,.12,.12),0)
        for s in(-1,1): box(trim,M,(s*w*.3,-.05,top-.38),(.12,.08,.76),2)
    else:
        pr=None
        for i in range(17):
            t=math.pi*i/16; p=(w/2*.74*math.cos(t),top-.9+.95*math.sin(t))
            if pr: L=math.hypot(p[0]-pr[0],p[1]-pr[1]); box(trim,M,((p[0]+pr[0])/2,-.07,(p[1]+pr[1])/2),(L+.05,.2,.11),0,rot=('Y',-math.atan2(p[1]-pr[1],p[0]-pr[0])))
            pr=p
        for s in(-1,1): box(trim,M,(s*w*.435,-.1,top-.87),(w*.13+.12,.26,.08),0)
    # sign
    ph=ZB+3.0
    swd=min(w*.78,6.2); sz=(ph+.95+top)/2-.1 if st==1 else ZB+st*SH+(top-ZB-st*SH)/2-.12
    if sg is not None: sign(M,sg,0,sz,swd,-.13,min(swd/4,top-(ZB+st*SH if st>1 else ph+.7)-.75))
    # sides/back/roof
    e=h+.15; rg=h+min(1.5,w*.17)
    for s in(-1,1):
        X=side(M,s,w,d); o=[(d*.3,d*.3+.95,ZB+.95,ZB+2.4),(d*.68,d*.68+.95,ZB+.95,ZB+2.4)]+([(d*.45,d*.45+.95,ZB+SH+.8,ZB+SH+2.2)] if st>1 else [])
        if brick: brickwall(X,0,d,0,e,o)
        else: vert(X,sidemat,0,d,0,e,o)
        for q in o: window(X,q,trim,curtain=False,back=not((inn or op2) and q[2]<ZB+1.5))
    Bk=M@Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))); vert(Bk,sidemat,-w/2,w/2,0,rg,(),lambda x:e+(rg-e)*(1-abs(x)/(w/2)))
    R=M@Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))
    for s in(-1,1):
        shingles(R,roofm,.12,d+.35,s*(w/2+.35),e-.2,0,rg)
        p=[Vector((.1,s*(w/2+.3),e-.22)),Vector((d+.3,s*(w/2+.3),e-.22)),Vector((d+.3,0,rg-.03)),Vector((.1,0,rg-.03))]; quad('wooddark',[R@q for q in(p if s<0 else p[::-1])],[(0,0),(4,0),(4,2),(0,2)],(.5,.5,.5))
    box('wooddark',R,(d/2,0,rg+.05),(d+.4,.2,.04),0)
    cx=w*.27; 
    for i in range(1): 
        c=M@Matrix.Translation((cx,d*.62,0)); 
        for f in range(4): panel('brick',c@Matrix.Rotation(f*math.pi/2,4,'Z'),-.28,.28,-.28,h-.5,rg+1.0)
        box('brick',c,(0,0,rg+1.05),(.7,.7,.12))
    # boardwalk
    planks(M,'woodgrey',-w/2-.02,w/2+.02,-WALK,0,ZB)
    box('wooddark',M,(0,-WALK+.04,ZB-.16),(w,.08,.2),0); 
    for i in range(int(w/1.6)+1): box('wooddark',M,(-w/2+.15+i*(w-.3)/int(w/1.6),-WALK+.12,ZB/2-.08),(.16,.16,ZB),2)
    box('wood',M,(0,-WALK-.24,.17),(1.8,.36,.05),0); 
    for s in(-1,1): box('wooddark',M,(s*.8,-WALK-.2,.07),(.06,.34,.16),1)
    n=max(2,round(w/2.7)); xs=[-w/2+.12+i*(w-.24)/n for i in range(n+1)]
    if porch in('shed','balcony'):
        yy=-WALK+.2
        for x in xs: post(M,trim,x,yy,ZB,ph)
        for a,b in zip(xs,xs[1:]): brace(M,trim,a,yy,ph,1); brace(M,trim,b,yy,ph,-1)
        box(trim,M,(0,yy,ph+.09),(w,.13,.2),0)
        if porch=='shed':
            for i in range(int(w/.6)+1): x=-w/2+.06+i*(w-.12)/int(w/.6); box('wood',M,(x,-WALK/2,ph+.42),(.06,WALK+.35,.12),1,rot=('X',.21))
            shingles(M,roofm,-w/2-.1,w/2+.1,-WALK-.15,ph+.24,0,ph+.82); p=[(-w/2-.08,-WALK-.1,ph+.23),(w/2+.08,-WALK-.1,ph+.23),(w/2+.08,0,ph+.79),(-w/2-.08,0,ph+.79)]; quad('wood',[M@Vector(q) for q in p[::-1]],[(0,0),(0,1),(1.2,1),(1.2,0)],(.8,.8,.8))
            if rnd.random()<.5:
                for a,b in list(zip(xs,xs[1:])):
                    if not a<0<b and not(a<=0<=b): rail(M,trim,a+.07,b-.07,yy,ZB)
        else:
            zf=ZB+SH; 
            for i in range(int(w/.6)+1): box('wood',M,(-w/2+.06+i*(w-.12)/int(w/.6),-WALK/2,zf-.13),(.06,WALK,.16),1)
            planks(M,'woodgrey',-w/2-.05,w/2+.05,-WALK-.05,0,zf); box(trim,M,(0,yy-.18,zf-.12),(w+.1,.05,.26),0)
            for a,b in zip(xs,xs[1:]): rail(M,trim,a+.07,b-.07,yy,zf)
            z2=zf+2.75
            for x in xs: post(M,trim,x,yy,zf,z2,.12)
            for a,b in zip(xs,xs[1:]): brace(M,trim,a,yy,z2,1); brace(M,trim,b,yy,z2,-1)
            box(trim,M,(0,yy,z2+.09),(w,.13,.2),0); shingles(M,roofm,-w/2-.15,w/2+.15,-WALK-.15,z2+.22,0,z2+.75)
            p=[(-w/2-.08,-WALK-.1,z2+.21),(w/2+.08,-WALK-.1,z2+.21),(w/2+.08,0,z2+.72),(-w/2-.08,0,z2+.72)]; quad('wood',[M@Vector(q) for q in p[::-1]],[(0,0),(0,1),(1.2,1),(1.2,0)],(.8,.8,.8))
    LAMPS.append(M@Vector((xs[1] if n>1 else xs[0],-WALK+.2,ph-.45)))
    return M
LAMPS=[]
def clutter(M,w,items):
    for i,(k,x,y) in enumerate(items):
        if k=='b': barrel(M,x,y,ZB if y>-WALK else 0)
        if k=='c': crate(M,x,y,ZB if y>-WALK else 0,rnd.uniform(.45,.65),rnd.uniform(-.3,.3))
        if k=='cc': z=ZB if y>-WALK else 0; crate(M,x,y,z,.62,.1); crate(M,x+.05,y,z+.63,.48,-.35)
        if k=='s': z=ZB if y>-WALK else 0; sack(M,x,y,z,rnd.random()); sack(M,x+.3,y+.12,z,1.2); sack(M,x+.12,y+.05,z+.22,.4)
        if k=='h': # hitching rail
            for s in(-1,1): cyl('wood',M,(x+s*1.2,y,0),.075,.065,1.12,9)
            cyl('wood',M,(x-1.45,y,1.0),.05,.045,2.9,9,axis='x')
        if k=='t': # trough
            box('wood',M,(x,y-.28,.32),(1.9,.05,.45),0); box('wood',M,(x,y+.28,.32),(1.9,.05,.45),0); box('wood',M,(x,y,.12),(1.9,.56,.05),0)
            for s in(-1,1): box('wood',M,(x+s*.93,y,.32),(.05,.56,.45),1); box('wooddark',M,(x+s*.65,y,.06),(.12,.75,.12),1)
            panel2=[(x-.9,y-.25,.47),(x+.9,y-.25,.47),(x+.9,y+.25,.47),(x-.9,y+.25,.47)]; quad('glass',[M@Vector(q) for q in panel2],[(0,0)]*4)
        if k=='n': # bench
            box('wood',M,(x,y,ZB+.45),(1.7,.36,.05),0); box('wood',M,(x,y+.2,ZB+.78),(1.7,.04,.2),0)
            for s in(-1,1): box('wood',M,(x+s*.7,y,ZB+.22),(.06,.34,.44),2); box('wood',M,(x+s*.7,y+.2,ZB+.6),(.06,.05,.6),2)
def wagon(X):
    for y in(-1.25,1.25):
        r=.62 if y<0 else .75
        for s in(-1,1): wheel(X,(s*.92,y,r),r)
        cyl('wood',X,(-.9,y,r),.05,.05,1.8,8,axis='x')
    planks(X,'wood',-.72,.72,-1.9,1.9,1.02)
    for s in(-1,1):
        for k in range(3): box('wood',X,(s*.74,0,1.13+k*.19),(.035,3.8,.18),1)
        for y in(-1.8,-.6,.6,1.8): box('wooddark',X,(s*.78,y,1.25),(.05,.08,.7),2)
    for y in(-1.9,1.9):
        for k in range(3): box('wood',X,(0,y,1.13+k*.19),(1.46,.035,.18),0)
    box('wood',X,(0,-1.35,1.82),(1.4,.4,.05),0)
    for s in(-1,1): box('wooddark',X,(s*.6,-1.35,1.72),(.05,.3,.2),1); box('wood',X,(s*.42,-3.2,.72),(.07,2.6,.09),1)
    for i in range(4): sack(X,rnd.uniform(-.3,.3),.1+i*.42,1.03+(i%2)*.1,rnd.random()*3)
    barrel(X,.3,-.5,1.02); crate(X,-.32,-.45,1.02,.55,.2)
def leafcard(c,s,r,lo=0):
    n=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.5,1))).normalized(); a=n.orthogonal().normalized(); a=Matrix.Rotation(r.random()*6.28,3,n)@a; b=n.cross(a); g=r.uniform(.72,1.25); q=r.randrange(2)*.5
    quad('leaf',[c-a*s-b*s,c+a*s-b*s,c+a*s+b*s,c-a*s+b*s],[(q,0),(q+.5,0),(q+.5,1),(q,1)],(g*1.05,g,g*.8))
def bush(x,y,s,seed):
    r=random.Random(seed); z=gz(x,y)
    for k in range(7): a=r.random()*6.28; X=Matrix.Translation((x,y,z-.05))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(r.uniform(.2,.8),4,'Y'); cyl('wooddark',X,(0,0,0),.022*s,.008*s,.75*s,5,False,(.9,.85,.8))
    for k in range(int(20+12*s)): a=r.random()*6.28; q=r.random()**.6; leafcard(Vector((x+math.cos(a)*q*.62*s,y+math.sin(a)*q*.62*s,z+s*(.16+.62*r.random()*(1.1-q*.55)))),r.uniform(.15,.26)*s**.5,r)
def tree(x,y,h,seed):
    r=random.Random(seed)
    def br(p,d,L,rad,dep):
        n=4
        for i in range(n):
            q=p+d*L/n; ax=d.to_track_quat('Z','Y').to_matrix().to_4x4(); cyl('wooddark',Matrix.Translation(p)@ax,(0,0,0),rad*(1-.18*i/n*1.5),rad*(1-.18*(i+1)/n*1.5),(q-p).length*1.04,7 if dep<2 else 5,False,(.8,.8,.8))
            p=q; d=(d+Vector((r.uniform(-.2,.2),r.uniform(-.2,.2),r.uniform(-.02,.14)))).normalized()
        if dep<5:
            for k in range(r.choice((2,3)) ): br(p,(d+Vector((r.uniform(-.9,.9),r.uniform(-.9,.9),r.uniform(-.15,.5)))).normalized(),L*r.uniform(.6,.8),rad*.6,dep+1)
        if dep>=3:
            for k in range(9 if dep==5 else 4): leafcard(p+Vector((r.gauss(0,.30),r.gauss(0,.30),r.gauss(0,.22))),r.uniform(.26,.44),r)
    br(Vector((x,y,-.1)),Vector((0,0,1)),h*.3,h*.032,0)
def pole(x,y,h=7.5):
    I=Matrix.Translation((x,y,0)); cyl('wood',I,(0,0,-.2),.13,.09,h,10); 
    for k in(.35,.95): box('wood',I,(0,.0,h-.2-k),(1.7,.09,.11),0); [cyl('glass',I,(q,0,h-.14-k),.03,.022,.1,6) for q in(-.75,-.4,.4,.75)]
def wire(a,b,sag=.55):
    n=14; pr=None
    for i in range(n+1):
        t=i/n; p=a.lerp(b,t)-Vector((0,0,sag*4*t*(1-t)))
        if pr: d=p-pr; cyl('iron',Matrix.Translation(pr)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),(0,0,0),.013,.013,d.length,4,False,(.4,.4,.4))
        pr=p
# ---- layout, camera looks along +y
A=[]
A.append(bld(1,7,9.6,12,2,10.9,'pred','pwhite',0,'flat','balcony','wood',dbl=True,lit=True,inn=True))
A.append(bld(1,17.2,7.4,10,1,6.3,'pochre','pbrown',5,'step','shed','woodgrey','shop'))
A.append(bld(1,27.4,8.6,11,2,9.2,'pwhite','pgreen',4,'curve','shed','wood',shutter='pgreen',lit=True))
A.append(bld(1,37.5,7.2,9,1,6.1,'pblue','pwhite',10,'flat','shed','woodgrey'))
A.append(bld(1,47.4,8.4,10,1,6.6,'wood','pbrown',8,'step','shed','wood'))
A.append(bld(-1,6.2,8.4,11,1,6.8,'pgreen','pwhite',1,'curve','shed','wood','shop',dbl=True))
A.append(bld(-1,16.8,8.0,10,2,9.4,'x','pwhite',2,'flat','none','brick',brick=True,lit=True))
A.append(bld(-1,26.4,7.0,9,1,6.0,'pwhite','pbrown',6,'step','shed','woodgrey',dbl=False))
A.append(bld(-1,36.4,8.6,10,1,6.6,'woodgrey','wood',3,'flat','shed','woodgrey',lit=True))
A.append(bld(-1,47.2,9.4,12,2,9.0,'pbrown','pochre',7,'flat','shed','wood',dbl=True))
A.append(bld(-1,-4.4,7.6,10,1,6.2,'pochre','pwhite',11,'flat','shed','wood'))
A.append(bld(1,-4.4,7.6,10,1,6.4,'pgreen','pochre',9,'step','shed','woodgrey'))
cl=[[('b',-3.9,-.5),('b',-3.2,-.55),('n',2.9,-.5),('h',2.6,-3.6),('t',-2.6,-3.7),('cc',4.2,-.6)],[('cc',-3.0,-.6),('b',3.1,-.5),('s',2.2,-.5),('h',0,-3.6)],[('n',-2.5,-.45),('b',3.8,-.5),('h',-1.5,-3.6)],[('c',-3,-.6),('b',2.9,-.5)],[('cc',3.4,-3.1),('n',2.2,-.45)],
 [('s',-3.3,-.55),('b',-2.4,-.5),('b',3.6,-.5),('cc',2.8,-.55),('s',3.4,-1.5),('h',1.5,-3.6)],[('h',-2,-3.6),('t',2,-3.6)],[('n',-2,-.45),('b',2.8,-.5)],[('n',2.4,-.45),('b',-3.7,-.5),('h',0,-3.6)],[('cc',-4,-3),('b',-3.2,-3.1),('b',4,-.5)],[('b',3,-.5),('b',2.3,-.5),('n',-2,-.45)],[('cc',-3,-.6),('s',2.4,-.6)]]
for M,c in zip(A,cl): clutter(M,0,c)
wagon(Matrix.Translation((3.1,21,0))@Matrix.Rotation(math.pi+.12,4,'Z')); wagon(Matrix.Translation((-3.0,33,0))@Matrix.Rotation(-.2,4,'Z'))
P=[]
for y in(-6,12.3,31.8,52): pole(-4.35,y); P.append(y)
for a,b in zip(P,P[1:]):
    for q in(-.75,-.4,.4,.75):
        for k in(.35,.95): wire(Vector((-4.35+q,a,7.4-k)),Vector((-4.35+q,b,7.4-k)))
for l in LAMPS: # hanging lanterns
    I=Matrix.Translation(l); cyl('iron',I,(0,0,-.02),.075,.07,.03,10); cyl('lit',I,(0,0,.01),.05,.05,.15,10); cyl('iron',I,(0,0,.16),.08,.02,.08,10)
    for a in range(4): cyl('iron',I,(.07*math.cos(a*1.57),.07*math.sin(a*1.57),0),.005,.005,.17,4,False)
    cyl('iron',I,(0,0,.24),.004,.004,.24,4,False)
# church closing the street
C=Matrix.Translation((0,70,0)); ch=(-4,4)
def gl(z): 
    k=max(.02,(1-max(0,z-5.2)/4.0))*4; return(-k,k)
co=[(-.8,.8,.5,3.3),(-2.9,-2.0,1.6,4.2),(2.0,2.9,1.6,4.2)]
clap(C,'pwhite',-4,4,.2,9.1,co,gl); [window(C,o,'pwhite',curtain=False,back=False) for o in co[1:]]; [box('pwhite',C,(s*.86,-.05,1.9),(.15,.08,2.8),2,'+y') for s in(-1,1)]; box('pwhite',C,(0,-.08,3.4),(2.1,.14,.2),0); vert(C@Matrix(((-1,0,0,0),(0,-1,0,14),(0,0,1,0),(0,0,0,1))),'pwhite',-4,4,.2,5.2,(),lambda x:5.2+4.0*(1-abs(x)/4))
for s in(-1,1):
    X=C@Matrix(((0,-s,0,s*4),(s,0,0,0 if s>0 else 14),(0,0,1,0),(0,0,0,1))); so=[(x,x+.9,1.6,4.2) for x in(2,5.3,8.6,11.5)]; clap(X,'pwhite',0,14,.2,5.2,so); [window(X,o,'pwhite',curtain=False,back=False) for o in so]
    R=C@Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))); shingles(R,'woodgrey',-.35,14.3,s*4.35,4.85,0,9.25)
    L=math.hypot(4.3,4.35); box('pwhite',C,(s*2.17,-.2,7.05),(L,.12,.26),0,rot=('Y',s*math.atan2(4.35,4.3)))
Tm=C@Matrix.Translation((0,1.6,0))
for f in range(4):
    X=Tm@Matrix.Rotation(f*math.pi/2,4,'Z')@Matrix.Translation((0,-1.3,0)); clap(X,'pwhite',-1.3,1.3,7.4,12.4,[(-.55,.55,9.9,11.7)]); box('pwhite',X,(-1.3,0,9.9),(.16,.16,5),2); panel('inside',X,-.6,.6,.5,9.8,11.8)
    for k in range(10): box('pwhite',X,(0,.08,10+k*.18),(1.1,.02,.13),0,rot=('X',.6))
    box('pwhite',X,(0,-.1,12.45),(3.0,.35,.12),0)
    n=16
    for i in range(n):
        z0=12.5+i*.32; r0=1.45*(1-i/n); r1=1.45*(1-(i+1)/n); quad('woodgrey',[X@Vector(q) for q in((-r0,1.3-r0,z0),(r0,1.3-r0,z0),(r1,1.3-r1,z0+.32),(-r1,1.3-r1,z0+.32))],[(0,i*.12),(r0*.6,i*.12),(r0*.6,i*.12+.12),(0,i*.12+.12)],tint(.25))
box('wood',Tm,(0,0,18.3),(.09,.09,1.8),2); box('wood',Tm,(0,0,18.6),(.9,.09,.09),0)
# water tower
Q=Matrix.Translation((13.5,60,0))
for a in range(8): 
    t=a*math.pi/4; cyl('wood',Q,(2.1*math.cos(t),2.1*math.sin(t),0),.12,.11,7.2,8)
    X=Q@Matrix.Rotation(t+math.pi/8,4,'Z'); 
    for k in(0,1): box('wood',X,(1.95,0,2+k*3),(.05,3.0,.12),1,rot=('X',.95*(1 if a%2 else -1)))
planks(Q,'wood',-2.6,2.6,-2.6,2.6,7.35); n=34
for i in range(n): X=Q@Matrix.Rotation(i*2*math.pi/n,4,'Z'); box('wood',X,(2.3,0,8.9),(.06,2*2.3*math.tan(math.pi/n)-.01,3.1),2)
cyl('wooddark',Q,(0,0,7.36),2.27,2.27,3.0,24,True,(.7,.7,.7))
for z in(7.7,8.4,9.2,10.1): cyl('iron',Q,(0,0,z),2.35,2.35,.06,34,False,(.8,.6,.5))
cyl('woodgrey',Q,(0,0,10.45),2.6,.1,1.3,26,False)
for i,(x,y,h) in enumerate([(-17,-1,8),(15.5,33,7),(-15,41.5,8.5),(9.5,57.5,6.5),(-26,58,8),(-27,71,9),(20,52,8)]): TREES.append((x,y,0,h))
import ground, numpy as np
gz=lambda x,y: float(ground.hgt(np.float64(x),np.float64(y)))
COL=[]  # [x,y,r] blender coords

COL+=[(x,y,.35) for x,y in((-17,-1),(15.5,33),(-15,41.5),(9.5,57.5),(-26,58),(-27,71),(20,52))]
def rock(x,y,r,h=.75,seed=None):
    if abs(x)<121 and -48<y<112: return # INTOWN: streets here now
    q=np.random.default_rng(seed if seed is not None else rnd.randrange(10**6)); n,k=22,13; z=gz(x,y); P=[]; ph=q.uniform(0,6.28,8); st=q.uniform(.75,1.25,2)
    for i in range(k+1):
        t=i/k*math.pi
        for j in range(n):
            u=j/n*2*math.pi; d=Vector((math.sin(t)*math.cos(u),math.sin(t)*math.sin(u),-math.cos(t)))
            f=1+.13*math.sin(d.x*2.6+ph[0])*math.sin(d.y*2.3+ph[1])+.09*math.sin(d.z*3.4+ph[2]+d.x*2)+.05*math.sin(d.x*7+ph[3])*math.sin(d.y*6+ph[4])+.04*math.sin(d.z*9+ph[5]+d.y*5); g=max(abs(d.x*math.cos(ph[6])+d.y*math.sin(ph[6])),abs(d.y*math.cos(ph[6])-d.x*math.sin(ph[6])),abs(d.z)); f*=.72+.28*(.80/max(g,.6))
            P.append((x+d.x*r*f*st[0],y+d.y*r*f*st[1],z-.12*r+d.z*r*f*h*1.25 if d.z>-.25 else z-.12*r-.31*r*h))
    b=mb('cliff'); o=len(b.v); b.v+=P; c=.8+.35*q.random(); b.c+=[(c,c*.96,c*.9,1)]*len(P); b.uv+=[((i%n)/n*r*1.0*math.tau/3.2,(i//n)/k*r*math.pi/3.2) for i in range(len(P))]
    for i in range(k):
        for j in range(n): b.f.append((o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j))
    COL.append((x,y,r*.95)); ROCKS.append((x,y,z,r,h))
def at(x,y,a=0): return Matrix.Translation((x,y,gz(x,y)))@Matrix.Rotation(a,4,'Z')
def tent(X,w=2.6,l=3.4,h=2.0):
    for y in(-l/2,l/2):
        for s in(-1,1): L=math.hypot(w/2,h)+.25; box('wood',X,(s*w/4,y,h/2),(.05,.05,L),2,rot=('Y',-s*math.atan2(w/2,h)))
    box('wood',X,(0,0,h),(.05,l+.3,.05),1); m=8
    for s in(-1,1):
        for i in range(m):
            for j in range(m):
                def p(a,b): t=b/m; yy=-l/2+a/m*l; sag=.10*math.sin(math.pi*t)*(.5+.5*math.sin(math.pi*a/m)); return X@Vector((s*(w/2*(1-t)-sag),yy,h*t+.02-sag*.4))
                q=[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)]; g=rnd.uniform(.9,1.05)*(.7+.5*j/m); quad('cloth',q if s>0 else q[::-1],[(0,0),(1,0),(1,1),(0,1)],(g*1.25,g*1.15,g))
    q=[X@Vector(v) for v in((-w/2,l/2,0),(w/2,l/2,0),(0,l/2,h))]; quad('cloth',q[::-1],[(0,0)]*3,(.6,.55,.45))
# --- camp
cx,cy=ground.CAMP
tent(at(cx-6,cy+5,.7)); tent(at(cx+3.5,cy+8,-.35)); tent(at(cx-8.5,cy-3,1.5))
for i in range(11): a=i/11*math.tau; X=at(cx+.62*math.cos(a),cy+.62*math.sin(a)); rock(cx+.62*math.cos(a),cy+.62*math.sin(a),.17,.8); COL.pop()
F=at(cx,cy)
for i in range(6): cyl('wooddark',F@Matrix.Rotation(i*1.05,4,'Z')@Matrix.Rotation(.95,4,'Y'),(0,0,-.05),.05,.04,.6,7,col=(.35,.3,.28))
for a in(.4,2.3,4.0): X=at(cx+1.9*math.cos(a),cy+1.9*math.sin(a),a+math.pi/2); cyl('wooddark',X,(-.9,0,.2),.2,.18,1.8,12,axis='x',col=(1.3,1.2,1.1))
wagon(at(cx+9,cy+1,.8)); COL.append((cx+9,cy+1,1.7))
for x,y,k in((5,-4,'cc'),(-3,-7,'cc'),(8,5.5,'b'),(8.7,5,'b'),(-5.5,1,'s'),(6,-4.6,'b'),(-3.9,-7.2,'b'),(1.5,5.6,'c')):
    X=at(cx+x,cy+y,rnd.random()*6); COL.append((cx+x,cy+y,.55))
    if k=='cc': crate(X,0,0,0,.75,.1); crate(X,.1,.0,.76,.55,-.3)
    if k=='c': crate(X,0,0,0,.6)
    if k=='b': barrel(X,0,0)
    if k=='s': sack(X,0,0,0); sack(X,.3,.1,0,1); sack(X,.1,.05,.22,.5)
for i,(x,y,r) in enumerate([(-13,-7,2.4),(-15,2,3.2),(-12,11,3.6),(-3,15,4.),(8,14,3.4),(15,8,3.0),(17,-1,2.1),(-7,-11,1.5),(3.5,-10.5,1.3),(11,-8,1.5),(-1.5,-15,1.1),(8,-15,1.0),(-11,-14,1.3)]): rock(cx+x,cy+y,r,.95,i+50)
hx,hy=cx+13,cy-4.5; X=at(hx,hy,.5)
for s in(-1,1): cyl('wood',X,(s*1.4,0,-.1),.075,.065,1.25,9)
cyl('wood',X,(-1.7,0,1.05),.05,.045,3.4,9,axis='x')
# --- corral beside the stable
CR=(-23.,60.,-10.,72.)
def fence(x0,y0,x1,y1):
    L=math.hypot(x1-x0,y1-y0); n=max(1,round(L/2.4)); a=math.atan2(y1-y0,x1-x0); X=at(x0,y0,a)
    for i in range(n+1): cyl('wood',X,(L*i/n,0,-.15),.08,.07,1.55,9)
    for i in range(n):
        for z in(.45,.85,1.25): cyl('wood',X@Matrix.Translation((L*i/n-.1,.07*(1 if i%2 else -1),z+rnd.uniform(-.03,.03))),(0,0,0),.045,.04,L/n+.2,7,axis='x')
fence(CR[0],CR[1],CR[0],CR[3]); fence(CR[0],CR[3],CR[2],CR[3]); fence(CR[2],CR[3],CR[2],CR[1]); fence(CR[2],CR[1],CR[0],CR[1])
X=at(-16.5,60.9); 
for q in(-.28,.28): box('wood',X,(0,q,.32),(1.9,.05,.45),0)
for s in(-1,1): box('wood',X,(s*.93,0,.32),(.05,.56,.45),1)
# --- valley rocks and trees
r2=random.Random(41); n=0
while n<70:
    a=r2.random()*math.tau; d=r2.uniform(48,235); x,y=d*math.cos(a),30+d*math.sin(a)
    if (abs(x)<30 and -24<y<96) or math.hypot(x-cx,y-cy)<30: continue
    t=max(0,min(1,((x)*(cx)+(y-78)*(cy-78))/(cx*cx+(cy-78)**2))); 
    if math.hypot(x-cx*t,y-78-(cy-78)*t)<5: continue
    n+=1; r=r2.choice((.5,.7,.9,1.4,2.2,3.4)); rock(x,y,r,r2.uniform(.55,1.))
    if r>1.2: 
        for _ in range(3): rock(x+r2.uniform(-1.6,1.6)*r,y+r2.uniform(-1.6,1.6)*r,r*r2.uniform(.15,.4))
# trail signs
for x,y,a in((4.6,64,.3),(-18,93,.7),(-60,124,.7)):
    X=at(x,y,a); box('wood',X,(0,0,1.1),(.1,.1,2.4),2); box('wood',X,(-.3,-.07,1.85),(1.1,.03,.24),0,rot=('Y',.05)); box('wood',X,(.1,-.07,1.5),(.8,.03,.2),0,rot=('Y',-.06)); COL.append((x,y,.2))
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs=flush('town'); print('tris',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs),{o.name:len(o.data.polygons) for o in obs})
    import numpy as np
    np.save('lamps.npy',np.array(LAMPS)); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/dwtown/town.blend')

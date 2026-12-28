# ranch, mine, Crowe's house, hideouts, bridge, roadside: everything outside town
from town import *
import town, kit, ground, bpy, math, random
R_=Matrix.Rotation; T_=Matrix.Translation; PLAT=[]; BOX=[]; FIRES=[]
def gable(M,w,d,h,paint,trim,ops_f=(),ops_s=(),rise=1.6,roof='woodgrey',wall='clap',over=.45,found=.25,bk_=True):
    # long front along x facing -y, ridge along x
    W=clap if wall=='clap' else vert
    for f in(0,1):
        X=M if f==0 else M@Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))); W(X,paint,-w/2,w/2,found,h,ops_f if f==0 else ops_s)
        box('wooddark',X,(0,.02,found/2-.2),(w,.05,found+.4),0)
        for s in(-1,1): box(trim,X,(s*(w/2-.02),-.05,(h+found)/2),(.16,.10,h-found),2)
        for o in(ops_f if f==0 else ops_s):
            if o[2]>found+.3: window(X,o,trim,back=bk_)
    for s in(-1,1):
        X=side(M,s,w,d); L=lambda z:(0,d) if z<h else ((z-h)/rise*d/2,d-(z-h)/rise*d/2)
        o=[(d*.36,d*.36+.95,found+.9,found+2.3)]
        if wall=='clap': clap(X,paint,0,d,found,h+rise-.05,o,L)
        else: vert(X,paint,0,d,found,h+rise,o,lambda x:h+rise*(1-abs(x-d/2)/(d/2)))
        window(X,o[0],trim,back=bk_); box('wooddark',X,(d/2,.02,found/2-.2),(d,.05,found+.4),0)
        L2=math.hypot(d/2+over,rise*(1+2*over/d)); a=math.atan2(rise,d/2)
        for q in(-1,1): box(trim,X,(d/2+q*(d/4+over/2),-.14,h+rise/2-rise*over/d+.02),(L2,.08,.2),0,rot=('Y',q*a))
    k=rise/(d/2); shingles(M,roof,-w/2-over,w/2+over,-over,h-k*over+.06,d/2,h+rise+.06)
    B=M@Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))); shingles(B,roof,-w/2-over,w/2+over,-over,h-k*over+.06,d/2,h+rise+.06)
    for X in(M,B): p=[Vector((-w/2-over,-over,h-k*over)),Vector((w/2+over,-over,h-k*over)),Vector((w/2+over,d/2,h+rise)),Vector((-w/2-over,d/2,h+rise))]; quad('wooddark',[X@q for q in p[::-1]],[(0,0),(4,0),(4,2),(0,2)],(.6,.6,.6))
    box('wooddark',M,(0,d/2,h+rise+.10),(w+2*over,.2,.05),0)
def porch(M,w,ph,trim,dep=2.4,zb=.38,step=0,railing=True):
    planks(M,'woodgrey',-w/2,w/2,-dep,0,zb); box('wooddark',M,(0,-dep+.04,zb-.2),(w,.08,.36),0)
    box('wood',M,(step,-dep-.24,.17),(1.8,.36,.05),0); [box('wooddark',M,(step+s*.8,-dep-.2,.07),(.06,.34,.16),1) for s in(-1,1)]
    n=max(2,round(w/2.6)); xs=[-w/2+.12+i*(w-.24)/n for i in range(n+1)]
    for x in xs: post(M,trim,x,-dep+.2,zb,ph)
    for a,b in zip(xs,xs[1:]):
        brace(M,trim,a,-dep+.2,ph,1); brace(M,trim,b,-dep+.2,ph,-1)
        if railing and not(a-.3<=step<=b+.3): rail(M,trim,a+.07,b-.07,-dep+.2,zb)
    box(trim,M,(0,-dep+.2,ph+.08),(w,.13,.2),0); shingles(M,'woodgrey',-w/2-.15,w/2+.15,-dep-.2,ph+.2,0,ph+.85)
    p=[(-w/2-.1,-dep-.12,ph+.19),(w/2+.1,-dep-.12,ph+.19),(w/2+.1,0,ph+.80),(-w/2-.1,0,ph+.80)]; quad('wood',[M@Vector(q) for q in p[::-1]],[(0,0),(0,1),(1.2,1),(1.2,0)],(.8,.8,.8))
    LAMPS.append(M@Vector((xs[1],-dep+.2,ph-.45))); lantern(M@Vector((xs[1],-dep+.2,ph-.45)))
def lantern(l):
    I=T_(l); cyl('iron',I,(0,0,-.02),.075,.07,.03,10); cyl('lit',I,(0,0,.01),.05,.05,.15,10); cyl('iron',I,(0,0,.16),.08,.02,.08,10); cyl('iron',I,(0,0,.24),.004,.004,.24,4,False)
def chimney(M,x,y,h):
    c=M@T_((x,y,0)); 
    for f in range(4): panel('brick',c@R_(f*math.pi/2,4,'Z'),-.34,.34,-.34,-.3,h)
    box('brick',c,(0,0,h+.05),(.84,.84,.14))
def rect(M,x0,y0,x1,y1,big=1):
    P=[M@Vector((x,y,0)) for x in(x0,x1) for y in(y0,y1)]; BOX.append((min(p.x for p in P),min(p.y for p in P),max(p.x for p in P),max(p.y for p in P),big))
def plat(M,x0,y0,x1,y1,h):
    P=[M@Vector((x,y,0)) for x in(x0,x1) for y in(y0,y1)]; z=M.translation.z; PLAT.append((min(p.x for p in P),min(p.y for p in P),max(p.x for p in P),max(p.y for p in P),z+h))
def bale(x,y,a=0,n=1):
    for k in range(n): X=at(x,y,a+k*.3)@T_((0,0,.45*k)); box('burlap',X,(0,0,.23),(1.05,.5,.45),0,j=.02,col=(1.25,1.15,.75)); [box('rope',X,(q,0,.23),(.03,.52,.47),1) for q in(-.3,.3)]
def cover(x,y,k,a=0):
    X=at(x,y,a); COL.append((x,y,1.0 if k!='w' else 1.7))
    if k=='c': crate(X,-.45,0,0,.85,.1); crate(X,.45,.1,0,.8,-.2); crate(X,-.05,.05,.86,.7,.3)
    if k=='b': [barrel(X,q*.62-.62,(q%2)*.35) for q in range(3)]; barrel(X,-.2,.2,.89)
    if k=='h': COL.pop(); COL.append((x,y,1.0)); bale(x-.5,y,a,2); bale(x+.6,y+.15,a+.15,2)
    if k=='s': [sack(X,-.7+q*.35,.1*(q%2),0,q) for q in range(5)]; [sack(X,-.5+q*.35,.05,.22,q+1) for q in range(4)]; [sack(X,-.35+q*.35,.05,.44,q+2) for q in range(3)]
    if k=='w': wagon(X)
def campfire(x,y):
    for i in range(10): a=i/10*math.tau; rock(x+.62*math.cos(a),y+.62*math.sin(a),.17,.8); COL.pop()
    F=at(x,y); [cyl('wooddark',F@R_(i*1.05,4,'Z')@R_(.95,4,'Y'),(0,0,-.05),.05,.04,.6,7,col=(.35,.3,.28)) for i in range(6)]
    for a in(.4,2.5): cyl('wooddark',at(x+1.9*math.cos(a),y+1.9*math.sin(a),a+math.pi/2),(-.9,0,.2),.2,.18,1.8,12,axis='x',col=(1.3,1.2,1.1))
    FIRES.append((x,y))
def ranch():
    M=at(334,148,-math.pi/2); f=.25 # house, front faces west
    ops=[(-.55,.55,f+.12,f+2.4),(-3.9,-2.9,1.1,2.75),(2.9,3.9,1.1,2.75)]
    gable(M,10.5,7.6,3.5,'pwhite','pgreen',ops,[(-3,-2,1.1,2.6),(2,3,1.1,2.6)],1.9,bk_=False); [box('pgreen',M,(s*.61,-.05,1.5),(.15,.08,2.3),2,'+y') for s in(-1,1)]; box('pgreen',M,(0,-.06,2.75),(1.45,.1,.2),0); porch(M,10.5,2.75,'pwhite',2.6); chimney(M,3.4,5.2,6.1); plat(M,-5.25,-2.6,5.25,0,.38)
    clutter(M@T_((0,0,.0)),0,[('n',2.6,-.45),('b',-4.4,-.5),('s',-3.4,-.55)])
    B=at(349,174.5,0) # barn, front faces south
    o=[(-1.9,1.9,0,3.4)]; L=lambda x:4.4+3.0*(1-abs(x)/6.5)
    vert(B,'pred',-6.5,6.5,0,7.4,o,L); Bk=B@Matrix(((-1,0,0,0),(0,-1,0,11.5),(0,0,1,0),(0,0,0,1))); vert(Bk,'pred',-6.5,6.5,0,7.4,(),L)
    for s in(-1,1):
        X=side(B,s,13,11.5); vert(X,'pred',0,11.5,0,4.4,[(3,3.9,1.5,2.5),(7.5,8.4,1.5,2.5)]); [window(X,q,'pwhite') for q in[(3,3.9,1.5,2.5),(7.5,8.4,1.5,2.5)]]
        S=B@Matrix(((0,1*-1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))) if 0 else B@R_(math.pi/2,4,'Z')
        X2=B@Matrix(((0,-s,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))); 
        shingles(B@Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))),'woodgrey',-.5,12,s*7.0,4.25,0,7.5)
        p=[Vector((s*7.0,-.5,4.17)),Vector((s*7.0,12,4.17)),Vector((0,12,7.42)),Vector((0,-.5,7.42))]; quad('wooddark',[B@q for q in(p if s<0 else p[::-1])],[(0,0),(4,0),(4,2),(0,2)],(.5,.5,.5))
        box('pwhite',B,(s*3.3,-.1,5.95),(math.hypot(6.6,3.05),.1,.24),0,rot=('Y',s*math.atan2(3.0,6.5)))
        D=B@T_((s*3.1,-.12,0)); [box('pred',D,((k-2.5)*.38,0,1.7),(.36,.05,3.3),2) for k in range(6)]; [box('pwhite',D,(0,-.05,z),(2.2,.05,.18),0) for z in(.35,1.7,3.1)]; box('pwhite',D,(0,-.05,1.02),(2.5,.045,.16),0,rot=('Y',.52)); box('pwhite',D,(0,-.05,2.4),(2.5,.045,.16),0,rot=('Y',-.52))
        box('pwhite',B,(s*6.45,-.05,2.2),(.2,.12,4.4),2)
    box('pwhite',B,(0,-.1,3.5),(4.2,.12,.22),0); box('inside',B,(0,.25,5.6),(1.3,.1,1.3),0); box('pwhite',B,(0,.05,6.3),(1.7,.16,.14),0); box('pwhite',B,(0,.05,4.9),(1.7,.16,.14),0)
    panel('inside',B,-1.9,1.9,.9,0,3.4); rect(B,-6.6,-.1,6.6,11.6)
    X0,Y0,X1,Y1=318,164,336,182; fence(X0,Y0,X0,Y1); fence(X0,Y1,X1,Y1); fence(X1,Y1,X1,Y0); fence(X0,Y0,X0+4.8,Y0); fence(X1-4.8,Y0,X1,Y0)
    for q in((X0-.1,Y0,X0+.1,Y1),(X0,Y1-.1,X1,Y1+.1),(X1-.1,Y0,X1+.1,Y1),(X0,Y0-.1,X0+4.8,Y0+.1),(X1-4.8,Y0-.1,X1,Y0+.1)): BOX.append((*q,0))
    clutter(at(337,158.2,.0),0,[('t',0,0)]); BOX.append((336,157.8,338,158.6,0))
    W=at(345,160,0) # wind pump
    for a in range(4):
        X=W@R_(a*math.pi/2,4,'Z'); d=Vector((1.15,1.15,0)); e=Vector((.16,.16,8.6)); v=e-d; cyl('wood',X@T_(d)@v.to_track_quat('Z','Y').to_matrix().to_4x4(),(0,0,-.2),.075,.06,v.length+.2,8)
        for z in(1.6,3.6,5.6): r=1.15-(1.0*z/8.6); box('wood',X,(0,r,z),(2*r,.05,.09),0); box('wood',X,(0,r,z+.95),(2.5*r,.035,.06),0,rot=('Y',.75))
    V=W@T_((0,0,8.7))@R_(-.7,4,'Z'); cyl('iron',V,(0,-.5,0),.09,.09,.18,10,axis='y')
    for k in range(16): Q=V@T_((0,-.6,0))@R_(k*math.tau/16,4,'Y'); box('iron',Q,(0,0,.78),(.22,.012,.95),2,rot=('Z',.5),col=(1.7,1.7,1.7))
    for r in(.45,1.15): [box('iron',V@T_((0,-.6,0))@R_(k*math.tau/16,4,'Y'),(0,0,r),(2*r*math.tan(math.pi/16),.02,.02),0) for k in range(16)]
    box('iron',V,(0,.7,0),(.03,1.5,.04),1); box('pred',V,(0,1.6,0),(.03,.8,.6),1); COL.append((345,160,1.2))
    for x,y,k,a in((341,170.6,'h',0),(355.6,171,'h',.5),(315.5,158,'c',.3),(320,139,'w',1.2),(341.5,139.5,'b',0),(311,152,'h',1.2),(324.5,160.6,'h',.1)): cover(x,y,k,a)
    G=at(309,143,math.pi*.28); [cyl('wood',G,(s*3,0,-.3),.14,.12,4.5,10) for s in(-1,1)]; cyl('wood',G,(-3.5,0,4.0),.11,.1,7,10,axis='x'); box('wood',G,(0,-.05,3.4),(3.4,.05,.55),0); [cyl('iron',G,(s*1.4,0,3.65),.01,.01,.4,5) for s in(-1,1)]; [COL.append(tuple((G@Vector((s*3,0,0))).xy)+(.2,)) for s in(-1,1)]
    fence(306,146,300,164); fence(300,164,306,186); fence(311,139,322,128); fence(322,128,346,126); fence(346,126,362,138); fence(362,138,364,160)
    TREES.extend([(327,137,0,8),(341,156,0,7),(361,150,0,8.5),(303,172,0,7)]); COL.extend([(x,y,.35) for x,y in((327,137),(361,150),(303,172))])
SH=(-368,341)
def mine():
    a=math.atan2(326-341,-352+368); X=at(SH[0],SH[1],a+math.pi/2) # portal opens toward the yard along -y
    for s in(-1,1): box('wood',X,(s*1.55,0,1.45),(.34,.34,3.1),2); box('wood',X,(s*1.55,1.6,1.45),(.3,.3,3.1),2)
    box('wood',X,(0,0,3.1),(4.0,.4,.38),0); box('wood',X,(0,1.6,3.1),(3.8,.34,.34),0); box('wood',X,(0,-.24,3.62),(2.8,.05,.5),0)
    for s in(-1,1): p=[Vector((s*1.45,.1,-.2)),Vector((s*1.45,7,-.2)),Vector((s*1.45,7,3)),Vector((s*1.45,.1,3))]; quad('inside',[X@q for q in(p if s<0 else p[::-1])],[(0,0)]*4)
    panel('inside',X,-1.5,1.5,7,-.2,3); p=[Vector((-1.5,.1,2.95)),Vector((1.5,.1,2.95)),Vector((1.5,7,2.95)),Vector((-1.5,7,2.95))]; quad('inside',[X@q for q in p],[(0,0)]*4)
    for s in(-1,1): rock(*(X@Vector((s*3.4,1.2,0))).xy,2.5,1.25,900+s); rock(*(X@Vector((s*4.6,4.4,0))).xy,4.4,1.2,910+s); rock(*(X@Vector((s*2.6,-.4,0))).xy,1.0,1.,930+s)
    v=X@Vector((0,4.6,0)); z=gz(v.x,v.y); b=len(ROCKS); 
    q=X@Vector((0,5.4,0)); rock(q.x,q.y,3.8,1.0,940); COL.pop(); ROCKS[-1]=(q.x,q.y,X.translation.z+3.4,3.9,1.0); COL.append((q.x,q.y,3.0))
    n=30 # rails out to the ore dock
    for i in range(n): box('wooddark',X,(0,-1.0-i*.62,.03),(1.5,.17,.10),0)
    for s in(-1,1): box('iron',X,(s*.42,-1.0-n*.31,.12),(.05,n*.62,.07),1)
    for y in(-7.5,-15):
        C=X@T_((0,y,0)); 
        for s in(-1,1):
            box('iron',C,(s*.55,0,.78),(.04,1.6,.75),1); [cyl('iron',C,(s*.42-.03,q,.31),.19,.19,.06,14,axis='x') for q in(-.5,.5)]
            box('iron',C,(0,s*.8,.78),(1.1,.04,.75),0)
        box('iron',C,(0,0,.42),(1.1,1.6,.05),1); c=C.translation; COL.append((c.x,c.y,.95)); [rock(c.x+rnd.uniform(-.3,.3),c.y+rnd.uniform(-.3,.3),.33,.9,950+k) or COL.pop() for k in range(3)]
        for k in range(3): r=ROCKS[-1-k]; ROCKS[-1-k]=(r[0],r[1],c.z+1.0,r[3],r[4])
    H_=at(-345,334,.3) # headframe
    for s in(-1,1):
        for q in(-1,1): d=Vector((s*2.2,q*1.6,0)); v=Vector((s*.7,q*.6,10.5))-d; cyl('wood',H_@T_(d)@v.to_track_quat('Z','Y').to_matrix().to_4x4(),(0,0,-.3),.17,.14,v.length+.3,9)
        for z in(2.5,5,7.5): w=2.2-1.5*z/10.5; box('wood',H_,(s*w,0,z),(.12,2*(1.6-z/10.5),.16),1); 
    for q in(-1,1):
        for z in(2.5,5,7.5): w=2.2-1.5*z/10.5; box('wood',H_,(0,q*(1.6-z/10.5),z),(2*w,.12,.16),0); box('wood',H_,(0,q*(1.6-z/10.5),z+1.2),(2.9*w,.07,.12),0,rot=('Y',.9))
    planks(H_,'woodgrey',-1.4,1.4,-1.2,1.2,10.5); wheel(H_,(0,0,11.4),.95,axis='x',sp=8); COL.append((-345,334,2.2))
    M=at(-339,318,math.pi*.62); ops=[(-.5,.5,.15,2.35),(1.3,2.2,1.0,2.2)]; gable(M,6.4,4.6,2.9,'woodgrey','wood',ops,[],1.3,'wood','vert',.4,.1); door(M,ops[0],'wood','wooddark'); rect2(M,3.3,-.1,4.7)
    M=at(-362,310,math.pi*1.02); ops=[(-.5,.5,.15,2.35),(-2.9,-2,1.0,2.2),(1.8,2.7,1.0,2.2)]; gable(M,7.6,5,3.0,'wood','wooddark',ops,[],1.5,'woodgrey','vert',.4,.1); door(M,ops[0],'wooddark','pbrown'); rect2(M,3.9,-.1,5.1)
    for x,y,k,a in((-350,320,'c',.2),(-357,323,'s',.9),(-346,326,'b',0),(-364,322,'c',1),(-341,328,'w',.4),(-352,314,'b',1),(-368,330,'s',.2)): cover(x,y,k,a)
    campfire(-360.5,330.5)
    for i in range(16): a=i*2.4; rock(-352+(34+i%4*5)*math.cos(a),326+(34+i%4*5)*math.sin(a),1.2+(i*7%5)*.55,1.,960+i)
def rect2(M,hw,y0,y1): # rotated building: circles along its length
    n=max(2,int(hw*2/1.6)); 
    for i in range(n+1):
        for y in(y0+1.0,(y0+y1)/2,y1-1.0): p=M@Vector((-hw+1.0+i*(2*hw-2.0)/n,y,0)); COL.append((p.x,p.y,1.15))
def crowe():
    M=at(-342,-170,math.pi/2); bld(M,0,13,11,2,10.4,'pwhite','pgreen',None,'flat','balcony','wood',dbl=True,lit=True,shutter='pgreen'); rect(M,-6.6,-.1,6.6,11.2); plat(M,-6.5,-2.8,6.5,0,.38); chimney(M,4.2,7,10.6); chimney(M,-4.2,7,10.6)
    S=at(-331,-190,math.pi); ops=[(-3.2,-.8,.1,2.6),(.8,3.2,.1,2.6)]; gable(S,9,5.5,3.2,'pbrown','wood',ops,[],1.6,'woodgrey','vert',.4,.1); [panel('inside',S,o[0],o[1],.7,0,2.6) for o in ops]; rect(S,-4.6,-.1,4.6,5.6)
    for a,b,c,d in((-306,-156,-306,-146),(-306,-176,-306,-196),(-306,-196,-322,-203),(-306,-146,-322,-139),(-322,-139,-344,-139)): fence(a,b,c,d)
    G=at(-306,-166,math.pi/2); 
    for s in(-1,1): [panel('brick',G@T_((s*4.2,0,0))@R_(f*math.pi/2,4,'Z'),-.45,.45,-.45,-.3,2.5) for f in range(4)]; box('pwhite',G@T_((s*4.2,0,0)),(0,0,2.56),(1.1,1.1,.14)); p=G@Vector((s*4.2,0,0)); COL.append((p.x,p.y,.6)); lantern(p+Vector((0,0,2.72)))
    for x,y,k,a in((-312,-160,'c',.2),(-314,-173,'b',.3),(-319,-164,'w',1.9),(-321,-179,'h',.3),(-327,-158,'s',.2),(-326,-168.5,'c',.9),(-330,-182,'b',0),(-333,-154,'h',.4),(-317,-150,'c',.5),(-317,-186,'s',1)): cover(x,y,k,a)
    TREES.extend([(-322,-148,0,9),(-350,-150,0,10),(-352,-190,0,9),(-311,-190,0,8)]); COL.extend([(x,y,.4) for x,y in((-322,-148),(-350,-150),(-352,-190),(-311,-190))])
def hide():
    for n,(x,y) in enumerate(((-130,420),(-430,60),(330,-260),(300,390))):
        tent(at(x-5.5,y+4,.7+n)); tent(at(x+4,y+6.5,-.4-n)); campfire(x,y); cover(x+7,y-3,'c',.3); cover(x-6,y-5,'b',n); cover(x-1,y+9,'s' if n%2 else 'c',.4)
        for i in range(9): a=i*.70+n; r=12.5+(i*5%4)*1.2; 
        for i in range(8): a=i*math.tau/8+n*.4; r=13+(i*5%4)*1.3; (i!=(5 if n<3 else 6)) and rock(x+r*math.cos(a),y+r*math.sin(a),1.6+(i*3%4)*.7,1.,700+n*20+i)
def bridge():
    X=at(188,20,0); z0=X.translation.z; X=T_((188,20,0)); planks(X,'woodgrey',-18,18,-2.3,2.3,.62,.24,.08,along='y')
    for s in(-1,1):
        box('wood',X,(0,s*2.0,.42),(36,.24,.3),0); box('wood',X,(0,s*2.2,1.62),(36,.1,.12),0); box('wood',X,(0,s*2.2,1.15),(36,.06,.12),0)
        for i in range(13): box('wood',X,(-18+i*3,s*2.2,1.15),(.13,.13,1.05),2)
    for i in range(7):
        x=-15+i*5
        for s in(-1,1): cyl('wood',X@T_((x,s*1.8,-3))@R_(-s*.10,4,'X'),(0,0,0),.17,.15,3.4,9)
        box('wood',X,(x,0,.2),(.28,4.6,.26),1); box('wood',X,(x,0,-.9),(.08,4.4,.16),1,rot=('X',.45))
    for s in(-1,1): p=[Vector((s*18,-2.2,.62)),Vector((s*18,2.2,.62)),Vector((s*23,2.2,.12)),Vector((s*23,-2.2,.12))]; quad('woodgrey',[X@q for q in(p if s<0 else p[::-1])],[(0,0),(2,0),(2,2.4),(0,2.4)])
def polez(x,y): z=gz(x,y); I=T_((x,y,z)); cyl('wood',I,(0,0,-.4),.13,.09,7.6,8); box('wood',I,(0,0,6.8),(1.5,.09,.11),0); [cyl('glass',I,(q,0,6.85),.03,.022,.1,6) for q in(-.62,.62)]; COL.append((x,y,.16)); return z
def road():
    for P,off in((ground.RD['ranch'],5.2),(ground.RD['crowe'],-5.2),(ground.RD['mine'][3:],5.5)):
        D=[0]; [D.append(D[-1]+math.hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(P,P[1:])]; q=26 if P[0][0]==0 else 6; pr=None
        while q<D[-1]-6:
            k=max(i for i in range(len(P)-1) if D[i]<=q); a,b=P[k],P[k+1]; L=D[k+1]-D[k]; t=(q-D[k])/L; nx,ny=-(b[1]-a[1])/L,(b[0]-a[0])/L; x,y=a[0]+(b[0]-a[0])*t+nx*off,a[1]+(b[1]-a[1])*t+ny*off; z=polez(x,y)
            if pr: [wire(Vector((pr[0]+u,pr[1],pr[2]+6.93)),Vector((x+u,y,z+6.93)),.8) for u in(-.62,.62)]
            pr=(x,y,z); q+=34
    for x,y,a in((40,-22,.2),(-46,-55,.8),(262,96,.4),(-140,172,.8),(-240,-141,1.2)): X=at(x,y,a); box('wood',X,(0,0,1.1),(.1,.1,2.4),2); box('wood',X,(-.3,-.07,1.85),(1.1,.03,.24),0,rot=('Y',.05)); box('wood',X,(.1,-.07,1.5),(.8,.03,.2),0,rot=('Y',-.06)); COL.append((x,y,.2))
    r=random.Random(9); n=0
    while n<150: # boulders over the whole valley
        x,y=r.uniform(-520,520),r.uniform(-490,560)
        if math.hypot(x,y-30)>510 or (abs(x)<121 and -48<y<112) or any(math.hypot(x-a,y-b)<c+16 for a,b,c,_,_ in ground.FLAT): continue
        if min(float(ground.pd(np.float64(x),np.float64(y),P)) for P in[*ground.RD.values(),ground.RIVER])<9: continue
        n+=1; s=r.choice((.8,1.2,1.8,2.6,3.8,5)); rock(x,y,s,r.uniform(.7,1.1),2000+n)
PLACES=dict(ranch=ranch,mine=mine,crowe=crowe,hide=hide,bridge=bridge,road=road)
def build():
    obs=[]
    for n,f in PLACES.items():
        kit.B.clear(); f(); obs+=kit.flush(n); print('place',n,sum(len(o.data.polygons) for o in obs if o.name.startswith(n+'_')),flush=True)
    return obs
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); build(); print(len(COL),len(ROCKS),len(TREES),PLAT,BOX)

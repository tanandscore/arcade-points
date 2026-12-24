from kitr import *
import kitr, json
kitr.SIGNUV.update(json.load(open('/home/claude/rain/w/signs.json')))
ST=(.62,.6,.56); IR=(.15,.17,.18); BR=(.8,.58,.3)
BM=[('red',(.62,.55,.52)),('fbrick',(.62,.58,.56)),('plas',(.72,.70,.64)),('red',(.42,.40,.42)),('plas2',(.46,.56,.54)),('plas2',(.60,.44,.36)),('fbrick',(.40,.44,.46)),('plas',(.52,.60,.62))]
TR=[(.16,.24,.23),(.30,.12,.10),(.12,.13,.15),(.34,.30,.22),(.14,.20,.28)]
def cornice(f,u0,u1,v,s=1.,t=ST):
    f.prof('conc',u0,u1,[(v-.5*s,0),(v-.5*s,.08*s),(v-.34*s,.10*s),(v-.30*s,.2*s),(v-.18*s,.24*s),(v-.12*s,.42*s),(v,.46*s),(v+.05*s,.44*s),(v+.05*s,0)],t)
def dent(f,u0,u1,v,s=1.,t=ST):
    n=int((u1-u0)/(.42*s)); 
    for i in range(n): u=u0+(i+.5)*(u1-u0)/n; f.box('conc',u-.09*s,u+.09*s,v-.3*s,v-.18*s,.08,.34*s,'bt',t)
def course(f,u0,u1,v,t=ST): f.prof('conc',u0,u1,[(v-.16,0),(v-.14,.07),(v,.12),(v+.05,.10),(v+.07,0)],t)
def pilaster(f,u,v0,v1,w=.5,t=ST,d=.12):
    f.box('conc',u-w/2,u+w/2,v0+.4,v1-.35,0,d,'btd',t,bev=.02); f.box('conc',u-w/2-.06,u+w/2+.06,v0,v0+.4,0,d+.07,'bd',t,bev=.03); f.prof('conc',u-w/2-.05,u+w/2+.05,[(v1-.35,d),(v1-.3,d+.05),(v1-.22,d+.05),(v1-.1,d+.13),(v1,d+.15),(v1,0)],t)
def awning(f,u0,u1,v,d=1.25,t=(.6,.16,.12),t2=(.85,.80,.68)):
    n=max(2,round((u1-u0)/.32)); 
    for i in range(n):
        a,b=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n; c=t if i%2 else t2; K=5; z=lambda k:(v-.62*(k/K)**1.35,d*k/K+.03)
        for k in range(K): (v0,w0),(v1,w1)=z(k),z(k+1); quad('cloth',f.p(a,v1,w1),f.p(b,v1,w1),f.p(b,v0,w0),f.p(a,v0,w0),c); quad('cloth',f.p(b,v1,w1-.01),f.p(a,v1,w1-.01),f.p(a,v0,w0-.01),f.p(b,v0,w0-.01),tuple(x*.7 for x in c))
        v1,w1=z(K); m=(a+b)/2; quad('cloth',f.p(a,v1-.16,w1),f.p(m,v1-.26,w1),f.p(b,v1-.16,w1),f.p(b,v1,w1),c); quad('cloth',f.p(a,v1-.16,w1),f.p(b,v1-.16,w1),f.p(b,v1,w1),f.p(a,v1,w1),c)
    for u in(u0+.04,u1-.04): tube('trim',[f.p(u,v-1.1,.02),f.p(u,v-.62,d)],.015,6,IR)
def door(f,u0,u1,v1,t,lit=True,w=-.35):
    f.box('trim',u0,u0+.1,0,v1,w,w+.1,'b',t); f.box('trim',u1-.1,u1,0,v1,w,w+.1,'b',t); f.box('trim',u0+.1,u1-.1,v1-.1,v1,w,w+.1,'b',t); f.box('trim',u0+.1,u1-.1,2.15,2.27,w,w+.1,'b',t); glass(f,u0+.1,2.27,u1-.1,v1-.1,w+.03,lit)
    a,b=u0+.1,u1-.1; f.box('dwood',a,b,0,.95,w,w+.06,'b',(.7,.6,.55),rot=1); f.box('dwood',a,a+.14,.95,2.15,w,w+.06,'b',(.7,.6,.55),rot=1); f.box('dwood',b-.14,b,.95,2.15,w,w+.06,'b',(.7,.6,.55),rot=1); f.box('dwood',a+.14,b-.14,2.0,2.15,w,w+.06,'b',(.7,.6,.55)); glass(f,a+.14,.95,b-.14,2.0,w+.02,lit); f.box('dwood',a+.16,b-.16,.2,.75,w+.06,w+.085,'b',(.8,.7,.6),bev=.02)
    lathe('brass',f.p(b-.08,1.05,w+.06),[(.0,0),(.03,.02),(.035,.05),(0,.075)],8,BR,ax=np.stack([f.u,np.array([0,0,1.]),f.w],1)); f.box('conc',u0-.1,u1+.1,0,.12,w,.3,'b',ST,bev=.02)
def shop(f,m,mt,u0,u1,H,t,sg=None,aw=None,kind=0,lit=True):
    "ground floor shopfront between u0,u1 up to H"
    W=u1-u0; rec=-.4
    if kind==1: # roller shutter
        f.q(m,u0,0,u0+.4,H,0,mt); f.q(m,u1-.4,0,u1,H,0,mt); f.q(m,u0+.4,2.9,u1-.4,H,0,mt); a,b=u0+.4,u1-.4; f.q('shut',a,0,b,2.9,-.2,(.55,.62,.62)); 
        quad(m,f.p(a,0,0),f.p(a,0,-.2),f.p(a,2.9,-.2),f.p(a,2.9,0),mt); quad(m,f.p(b,0,-.2),f.p(b,0,0),f.p(b,2.9,0),f.p(b,2.9,-.2),mt); f.box('trim',a,b,2.75,3.05,-.2,.12,'b',IR,bev=.03)
        for u in(a,b): f.box('trim',u-.05,u+.05,0,2.9,-.2,.03,'b',IR)
    else:
        dw=1.2; right=R.random()<.5; d0=u1-.35-dw if right else u0+.35; a,b=(u0+.35,d0-.12) if right else (d0+dw+.12,u1-.35)
        f.q('dwood' if kind==2 else 'conc',u0,0,u0+.35,H,0,t if kind==2 else ST); f.q('dwood' if kind==2 else 'conc',u1-.35,0,u1,H,0,t if kind==2 else ST)
        pilaster(f,u0+.18,0,3.35,.34,t,.1); pilaster(f,u1-.18,0,3.35,.34,t,.1); f.q(m,u0+.35,3.35,u1-.35,H,0,mt)
        quad('trim',f.p(u0+.35,0,0),f.p(u0+.35,0,rec),f.p(u0+.35,3.35,rec),f.p(u0+.35,3.35,0),t); quad('trim',f.p(u1-.35,0,rec),f.p(u1-.35,0,0),f.p(u1-.35,3.35,0),f.p(u1-.35,3.35,rec),t); quad('trim',f.p(u0+.35,3.35,rec),f.p(u1-.35,3.35,rec),f.p(u1-.35,3.35,0),f.p(u0+.35,3.35,0),t)
        x=d0+dw+.06 if not right else d0-.06; f.box('trim',x-.06,x+.06,0,3.35,rec,-.02,'b',t); door(f,d0,d0+dw,3.25,t,lit)
        f.box('dwood' if kind==2 else 'trim',a,b,0,.6,rec,-.08,'b',t,bev=.03); n=max(1,int((b-a)/.9))
        for i in range(n): f.box('trim',a+(b-a)*i/n+.08,a+(b-a)*(i+1)/n-.08,.12,.48,-.08,-.055,'b',tuple(c*1.25 for c in t),bev=.02)
        glass(f,a,.6,b,3.3,-.12,lit,shop=1); k=max(2,round((b-a)/1.1)); frame(f,'trim',t,a,.6,b,3.3,-.12,k,1,.05,.06); f.box('trim',a,b,2.55,2.6,-.12,-.07,'b',t)
        f.prof('trim',u0-.02,u1+.02,[(3.35,0),(3.35,.12),(3.42,.14),(3.45,.1),(3.95,.13),(4.,.2),(4.08,.24),(4.1,0)],t)
    if sg: 
        asp=kitr.SIGNUV[sg][4]; h=min(.62 if asp>4 else .95,(W-.8)/asp); neonly=kitr.SIGNUV[sg][5][0]>0; sign(f,sg,(u0+u1)/2-h*asp/2,3.42 if h<.65 else 3.3,.2 if h<.65 else .3,h,glow=1. if neonly else .35,e=9 if neonly else 2)
        if not neonly:
            for uu in(u0+W*.25,u0+W*.75): tube('brass',[f.p(uu,4.15,.1),f.p(uu,4.4,.35),f.p(uu,4.35,.6)],.015,6,BR); q=f.p(uu,4.3,.62); lathe('brass',q,[(.1,-.05),(.04,.05),(0,.08)],10,BR); lathe('glow',q,[(0,-.07),(.07,-.05)],8,(1,.7,.4)); LAMP.append((q-[0,0,.15],(1,.68,.36),10,.05))
    if aw: awning(f,u0+.2,u1-.2,3.3,1.3,*aw)
def mansard(f,W,v,D,t=(.5,.52,.56),n=2,lit=.6):
    h=3.; d=1.3
    for i in range(int(W/1.6)+1):
        a,b=W*i/(int(W/1.6)+1),W*(i+1)/(int(W/1.6)+1); quad('slate',f.p(a,v,-.15),f.p(b,v,-.15),f.p(b,v+h,-d),f.p(a,v+h,-d),t)
    f.box('conc',0,W,v+h,v+h+.18,-d-.2,-d+.12,'b',ST); f.q('slate',0,v+h+.1,W,v+h+.6,-d-1,t); quad('slate',f.p(0,v+h+.1,-d),f.p(W,v+h+.1,-d),f.p(W,v+h+.5,-D),f.p(0,v+h+.5,-D),t)
    for s,u in((-1,0),(1,W)): q=[f.p(u,v,-.15),f.p(u,v,-D),f.p(u,v+h,-D),f.p(u,v+h,-d)]; quad('slate',*(q[::-1] if s>0 else q),t); 
    for i in range(n):
        u=W*(i+.5)/n; g=f.sub(u,v+.35,-.2); q=lambda *a:quad('trim',*a,(.22,.26,.27)); w=.6
        glass(g,-w+.12,.1,w-.12,1.5,0,R.random()<lit); frame(g,'trim',(.7,.66,.56),-w+.1,.05,w-.1,1.55,0,2,2)
        for s in(-1,1): g.box('trim',s*w-.1,s*w+.1,0,1.65,-.9,.06,'b',(.26,.3,.31))
        K=6
        for k in range(K):
            a0,a1=math.pi*k/K,math.pi*(k+1)/K; p=lambda a,z,r=w+.14:g.p(-r*math.cos(a),1.65+r*.5*math.sin(a),z); quad('trim',p(a0,.12),p(a1,.12),p(a1,-1.),p(a0,-1.),(.26,.3,.31)); quad('conc',p(a0,.1,w+.02),p(a1,.1,w+.02),g.p(0,1.65,.1),g.p(0,1.65,.1),ST) if 0 else quad('conc',g.p(-(w)*math.cos(a0),1.65,.08),g.p(-(w)*math.cos(a1),1.65,.08),p(a1,.08),p(a0,.08),ST)
        g.box('trim',-w-.12,w+.12,1.6,1.68,-.9,.12,'b',(.3,.34,.35))
def chimney(f,u,v,w,h=1.8,t=(.5,.44,.42)):
    f.box('red',u-.5,u+.5,v,v+h,w-.35,w+.35,'d',t); f.box('conc',u-.6,u+.6,v+h,v+h+.15,w-.45,w+.45,'',ST)
    for k in(-.25,.25): lathe('conc',f.p(u+k,v+h+.15,w),[(.13,0),(.1,.35),(.13,.4),(.13,.5),(.09,.5)],10,(.6,.42,.34))
    SMOKE.append([*map(float,f.p(u,v+h+.8,w))])
def block(f,W,D,fl,style=0,mi=None,ti=None,shops=None,roof='mans',H0=4.6,fh=3.5,sides=True,bal=.3,vs=None):
    "whole building: f origin at left-bottom of front"
    m,mt=BM[mi if mi is not None else R.randrange(len(BM))]; tt=TR[ti if ti is not None else R.randrange(len(TR))]; H=H0+fl*fh
    shops=shops or [dict(kind=0)]; n=len(shops); 
    for i,s in enumerate(shops):
        a,b=W*i/n,W*(i+1)/n; shop(f,m,mt,a+(.0 if i==0 else 0),b,H0,s.get('t',tt),s.get('sg'),s.get('aw'),s.get('kind',0),s.get('lit',True))
    course(f,0,W,H0)
    nb=max(1,round(W/(2.5 if style!=2 else 3.2))); bw=W/nb; arch=style in(1,3)
    for k in range(fl):
        v=H0+k*fh; wh=[2.1,1.9,1.75,1.6][min(k,3)]; ww=min(1.25 if style!=2 else 2.2,bw-.8)
        for i in range(nb):
            bay(f,m,mt,i*bw,(i+1)*bw,v,v+fh,ww,wh,.75 if style!=2 else .9,tt if style!=2 else (.2,.22,.22),'trim',arch and (k==0 or style==3),None,.24,[0,1,2,1][style] if k%2==0 else 2 if style==2 else 0)
            c=(i+.5)*bw
            if R.random()<bal*(1.4 if k==0 else .7) and style!=2: balcony(f,c-1.05,c+1.05,v+.6)
            elif R.random()<.16: ac(f,c+(bw/2-.05 if i<nb-1 else 0),v+.3)
            if R.random()<.12: # washing / planter
                f.box('dwood',c-.6,c+.6,v+.75,v+.95,.12,.36,'b',(.5,.4,.35),bev=.02)
        if k<fl-1 and style in(0,3): course(f,0,W,v+fh)
    if style in(0,1): 
        for u in([.3,W-.3]+([W/2] if W>9 and nb%2==0 else [])): pilaster(f,u,H0+.1,H-.4,.5,ST if style else tuple(c*.95 for c in ST),.1)
    cornice(f,-.1,W+.1,H,1.2); dent(f,0,W,H-.18,1.2)
    if style!=2: pipe(f,[(W-.14,H-.7,.1),(W-.14,.3,.1),(W-.14,.1,.35)],.06,'trim',(.24,.26,.26))
    if R.random()<.75:
        u=R.uniform(.7,1.4) if W>5 else .7; pipe(f,[(u,H0+.2,.14),(u,H-1.5,.14),(min(W-.6,u+R.uniform(1,3)),H-1.5,.14),(min(W-.6,u+R.uniform(1,3)),H+.4,.14)],R.choice([.05,.08,.11]),R.choice(['rust','brass','rust']),R.choice([(.55,.5,.45),(.55,.42,.3),(.6,.62,.58)]))
    if roof=='mans': mansard(f,W,H+.05,D,R.choice([(.5,.52,.56),(.42,.46,.46),(.5,.44,.42)]),max(1,nb//2)); chimney(f,R.uniform(.8,W-.8),H+2.9,-2.,2.)
    else:
        f.box('conc' if style!=2 else 'fbrick',0,W,H,H+1.,-.35,0,'',ST if style!=2 else mt); quad('asph',f.p(0,H+.2,-.35),f.p(W,H+.2,-.35),f.p(W,H+.2,-D),f.p(0,H+.2,-D))
        if roof=='tank':
            c=f.p(W*.5,H+.2,-3); 
            for a in range(4): q=c+np.array([1.1*math.cos(a*math.pi/2+.78),1.1*math.sin(a*math.pi/2+.78),0]); tube('rust',[q,q+[0,0,2.2]],.07,6)
            lathe('rust',c+[0,0,2.2],[(0,0),(1.4,0),(1.4,.1),(1.35,.1),(1.35,1.2),(1.4,1.2),(1.4,1.3),(1.35,1.3),(1.35,2.3),(1.42,2.3),(0,3.1)],20,(.6,.55,.5))
    if sides:
        for u,s in((0,-1),(W,1)):
            g=f.sub(u,0,0,-90 if s<0 else 90)
            if s<0: g.q(m,-D,0,0,H,0,mt,2.2)
            else: g.q(m,0,0,D,H,0,mt,2.2)
    if vs: 
        for id,u,v,h in vs: 
            asp=kitr.SIGNUV[id][4]; w=h*asp; 
            g=f.sub(u,0,.35,90); g=F(*(f.p(u,0,.35)[:2]),f.a-90); 
            sign(g,id,-w if 0 else -w,v,0,h,dbl=True,box=.16,e=22); f.box('trim',u-.02-.16,u+.02,v+.3,v+.36,0,.4,'b',IR); f.box('trim',u-.02-.16,u+.02,v+h-.36,v+h-.3,0,.4,'b',IR)
    return H
# ------------------------------------------------------------------ Lantern Row (x -4.8..4.8, y 0..92)
def west(y): return F(-4.8,y,90)
def east(y,W): return F(4.8,y+W,-90)
A1=((.62,.15,.11),(.86,.80,.68)); A2=((.10,.34,.34),(.86,.80,.68)); A3=((.68,.42,.12),(.30,.18,.10))
W_=[(9,4,1,0,1,[dict(sg='lamp',aw=A1,kind=2)],'mans',[('vbar',8.7,5.0,3.2)]),(7,5,0,2,0,[dict(sg='clock')],'mans',None),('gap',2.6),(11,3,2,1,2,[dict(sg='noodle',aw=A3),dict(kind=1)],'tank',[('vtea',.6,5.2,3.4)]),(8,5,3,4,4,[dict(sg='rainco',aw=A2)],'mans',None),(10,4,0,5,3,[dict(sg='tea',kind=2),dict(sg='open')],'mans',[('vpic',9.6,5.4,6.2)]),('gap',3.),(9,5,1,3,2,[dict(sg='radio')],'flat',None),(9,4,3,7,0,[dict(sg='bath',aw=A2)],'mans',[('vrm',.7,5.4,5.)]),(10,5,0,0,1,[dict(sg='pawn'),dict(kind=1)],'mans',None),(13.4,4,1,4,2,[dict(sg='coin',kind=2),dict(sg='open')],'mans',None)]
E_=[(10,5,3,3,3,[dict(kind=1),dict(sg='pawn',kind=2)],'mans',[('vdr',.6,5.2,4.)]),(8,4,0,4,1,[dict(sg='gill',aw=A2)],'mans',None),(9,5,1,1,2,[dict(sg='glassw')],'mans',None),('gap',2.6),(12,4,2,6,2,[dict(sg='num'),dict(kind=1)],'tank',[('vpic',11.6,5.2,6.4)]),(8,5,0,2,0,[dict(sg='noodle',aw=A1)],'mans',None),(9,4,1,5,1,[dict(sg='hotel',kind=2)],'mans',[('vrm',.6,5.4,5.4)]),('gap',3.2),(10,5,3,0,2,[dict(sg='tea',aw=A3),dict(sg='open')],'mans',None),(9,4,0,7,4,[dict(sg='clock')],'flat',None),(11.2,5,1,3,2,[dict(sg='lamp',aw=A1),dict(kind=1)],'mans',[('vbar',10.8,5.,3.6)])]
GAP=[]
for side,L in(('w',W_),('e',E_)):
    y=0.
    for b in L:
        if b[0]=='gap':
            W=b[1]; f=west(y) if side=='w' else east(y,W); GAP.append((f,W)); y+=W; continue
        W,fl,st,mi,ti,sh,rf,vs=b; f=west(y) if side=='w' else east(y,W); block(f,W,9,fl,st,mi,ti,sh,rf,vs=vs); y+=W
    print(side,'end',y)
for _s in(-1,1):
    _y=-3.
    for _a,_b in(((16,18.6),(47.6,50.6)) if _s<0 else ((27,29.6),(58.6,61.8))): col_box(_s*4.85,_y,_s*14,_a+.05); col_box(_s*11.25,_a,_s*14,_b); _y=_b-.05
    col_box(_s*4.85,_y,_s*14,92)
for f,W in GAP: # dead-end alleys: back wall, stairs, bins, pipes
    g=f.sub(0,0,-6.5); g.q('fbrick',0,0,W,14,0,(.42,.42,.42)); 
    for z in(4,7.5,11): glass(g,W/2-.5,z,W/2+.5,z+1.4,.02,R.random()<.6)
    g.box('trim',W/2-.55,W/2+.55,0,2.2,0,.06,'b',(.3,.14,.1),bev=.02); lantern(g.p(W/2,2.7,.35),.9,(1,.5,.2),30); 
    for k in range(3): pipe(g,[(.3+k*.25,0,.15),(.3+k*.25,5+k,.15),(W-.3,5+k,.15)],.07+.02*k)
    pipe(f,[(.18,.2,-1),(.18,12,-1)],.12); 
    for z in(5.2,8.6): f.box('grate',.1,W-.1,z,z+.08,-3.2,-.5,'b',(.45,.4,.38)); rail(f,.1,W-.1,z+.08,-.52,1.,IR,False)
    ss=f.p(W*.3,0,-1.2); lathe('green',ss,[(.32,0),(.33,.05),(.31,.1),(.34,.8),(.36,.82),(.36,.88),(.1,1.),(0,1.02)],14,(.7,.75,.7)); SMOKE.append([*map(float,f.p(W*.6,.1,-2)),1])
# street furniture
for y in(6,20,34,48,64,80): post(-3.75,y,4.1,e=70); 
for y in(13,27,41,56,72,87): post(3.75,y,4.1,e=70)
hue=[(1,.55,.20),(1,.36,.16),(1,.68,.34),(1,.46,.22)]
for i,y in enumerate(np.arange(4,91,5.2)): # Lantern Row's lantern strings
    z=6.6+(i%3)*.7; a,b=np.array([-4.7,y,z+.5]),np.array([4.7,y+R.uniform(-1.6,1.6),z+R.uniform(0,1)]); cable(a,b,.9,.012,14)
    for k in range(1,6): t=k/6; s=R.uniform(.75,1.25); c=a+(b-a)*t-np.array([0,0,.9*4*t*(1-t)+.46*s]); lantern(c,s,R.choice(hue),9*s,1)
for i in range(26): y=R.uniform(1,90); z=R.uniform(7,15); cable((-4.7,y,z),(4.7,y+R.uniform(-5,5),z+R.uniform(-2,2)),R.uniform(.3,.9),R.choice([.01,.016,.024]))
def bridge(y,z,w=2.2,lit=True):
    f=F(-4.8,y,0); L=9.6
    f.box('trim',0,L,z-.5,z-.38,0,.12,'b',(.2,.25,.25)); f.box('trim',0,L,z-.1,z,0,.12,'b',(.2,.25,.25)); f.box('trim',0,L,z-.5,z-.38,-w,-w+.12,'',(.2,.25,.25)); f.box('trim',0,L,z-.1,z,-w,-w+.12,'',(.2,.25,.25))
    for i in range(12):
        a,b=L*i/12,L*(i+1)/12
        for ww in(.06,-w+.06): tube('trim',[f.p(a,z-.44,ww),f.p(b,z-.05,ww)],.025,6,(.2,.25,.25)); tube('trim',[f.p(b,z-.44,ww),f.p(a,z-.05,ww)],.025,6,(.2,.25,.25))
    f.box('grate',0,L,z,z+.06,-w,.12,'',(.5,.45,.42)); rail(f,0,L,z+.06,.08,1.05,(.18,.23,.23)); rail(f,0,L,z+.06,-w+.04,1.05,(.18,.23,.23))
    K=14
    for ww in(.06,-w+.06): tube('trim',[f.p(L*k/K,z-.5-1.5*(1-math.sin(math.pi*k/K)),ww) for k in range(K+1)],.06,8,(.2,.25,.25)); 
    for ww in(.06,-w+.06):
        for k in range(1,K): tube('trim',[f.p(L*k/K,z-.5-1.5*(1-math.sin(math.pi*k/K)),ww),f.p(L*k/K,z-.45,ww)],.02,6,(.2,.25,.25))
    if lit: lantern(f.p(L*.3,z-1.1,-w/2),1.1,(1,.6,.28),34,1); lantern(f.p(L*.7,z-1.1,-w/2),1.1,(1,.6,.28),34,1)
bridge(31,5.6); bridge(64,9.2,2.6)
# elevated tramway crossing at y~88
def viaduct(y,z):
    f=F(-16,y,0); L=32
    for a in range(16): f.box('trim',a*2,a*2+2,z-1.1,z-.95,0,.35,'',(.17,.2,.2)); f.box('trim',a*2,a*2+2,z-.15,z,0,.35,'',(.17,.2,.2)); f.box('blue',a*2,a*2+2,z-.95,z-.15,.12,.2,'td',(.7,.8,.8)); f.box('trim',a*2+.95,a*2+1.05,z-.95,z-.15,.02,.33,'td',(.17,.2,.2)); f.box('blue',a*2,a*2+2,z-.95,z-.15,-2.7,-2.6,'td',(.7,.8,.8))
    f.box('trim',0,L,z-.2,z,-2.9,0,'',(.2,.2,.2)); rail(f,8,24,z,.3,1.,(.17,.2,.2))
    for x in(-4.3,4.3):
        for yy in(y-.2,y+2.7): lathe('trim',(x,yy,0),[(.42,0),(.42,.5),(.3,.6),(.24,.8),(.2,z-2),(.24,z-1.9),(.24,z-1.8),(.4,z-1.4),(.55,z-1.1)],16,(.17,.2,.2)); col_c(x,yy,.42)
viaduct(87.5,7.4)
sign(F(-16,87.5,0),'hal2',12.4,8.0,.36,1.1,e=26); 
# crates, barrels, stalls
def crate(x,y,s=.7,a=0,z=0,h=None):
    h=h or s*.8; f=F(x,y,a,z); f.box('gwood',-s/2,s/2,0,h,-s/2,s/2,'d',(.85,.72,.55),rot=0)
    for v in(0,h-.09): 
        for g in(f,f.sub(0,0,0,90),f.sub(0,0,0,180),f.sub(0,0,0,270)): g.box('gwood',-s/2-.02,s/2+.02,v,v+.09,s/2,s/2+.025,'b',(.95,.82,.64)); 
    for g in(f,f.sub(0,0,0,90),f.sub(0,0,0,180),f.sub(0,0,0,270)): g.box('gwood',-s/2-.02,-s/2+.07,.09,h-.09,s/2,s/2+.02,'btd',(.95,.82,.64),rot=1); g.box('gwood',s/2-.07,s/2+.02,.09,h-.09,s/2,s/2+.02,'btd',(.95,.82,.64),rot=1)
    if z==0: col_c(x,y,s*.62)
def barrel(x,y,s=1.,t=(.8,.68,.5),z=0):
    lathe('gwood',(x,y,z),[(.27*s,0),(.34*s,.25*s),(.355*s,.45*s),(.34*s,.65*s),(.27*s,.9*s),(.25*s,.9*s),(.25*s,.86*s),(0,.86*s)],18,t)
    for v,r in((.08,.292),(.26,.344),(.62,.346),(.8,.296)): lathe('rust',(x,y,z+v*s),[(r*s,0),((r+.012)*s,.005),((r+.012)*s,.05),(r*s,.055)],18,(.4,.38,.36))
    if z==0: col_c(x,y,.36*s)
def stall(x,y,a,t=A1,goods=0):
    f=F(x,y,a); W=2.6; D=1.3
    for u in(-W/2,W/2):
        for w in(0,-D): f.box('dwood',u-.04,u+.04,0,2.5-(.0 if w else .35),w-.04,w+.04,'bd'.replace('b',''),(.6,.5,.45),rot=1)
    f.box('dwood',-W/2,W/2,.82,.9,-D,.12,'',(.7,.58,.5),bev=.01); f.box('gwood',-W/2,W/2,.1,.82,-.02,.02,'',(.7,.6,.5)); f.box('gwood',-W/2,-W/2+.03,.1,.82,-D,0,'',(.7,.6,.5)); f.box('gwood',W/2-.03,W/2,.1,.82,-D,0,'',(.7,.6,.5))
    n=8
    for i in range(n):
        a0,b0=-W/2-.15+(W+.3)*i/n,-W/2-.15+(W+.3)*(i+1)/n; c=t[i%2]
        for (v0,w0),(v1,w1) in(((2.1,.55),(2.42,-.15)),((2.42,-.15),(2.62,-D-.1))): quad('cloth',f.p(a0,v0,w0),f.p(b0,v0,w0),f.p(b0,v1,w1),f.p(a0,v1,w1),c); quad('cloth',f.p(b0,v0-.01,w0),f.p(a0,v0-.01,w0),f.p(a0,v1-.01,w1),f.p(b0,v1-.01,w1),tuple(x*.6 for x in c))
        quad('cloth',f.p(a0,1.92,.56),f.p(b0,1.92,.56),f.p(b0,2.1,.55),f.p(a0,2.1,.55),c)
    lantern(f.p(-.7,1.85,-.2),.62,(1,.66,.32),16,1); lantern(f.p(.7,1.85,-.2),.62,(1,.66,.32),16,1)
    for i in range(6):
        u=-W/2+.25+i*.42
        for j in range(2):
            w=-.15-j*.42; 
            if goods==0: # bottled stormglass
                k=R.uniform(.8,1.3); q=f.p(u,.9,w); lathe('brass',q,[(.07,0),(.07,.03),(.05,.04)],10,BR); lathe('glow',q,[(.045,.04),(.055,.1),(.05,.2*k),(.02,.24*k)],10,R.choice([(.35,.8,1),(.5,.6,1),(.7,.5,1)])); lathe('brass',q+[0,0,.24*k],[(.025,0),(.025,.04),(0,.05)],8,BR)
            elif goods==1: # fruit trays
                f.box('gwood',u-.18,u+.18,.9,1.0,w-.18,w+.18,'d',(.9,.78,.6)); col=R.choice([(.8,.25,.08),(.75,.5,.1),(.35,.5,.12),(.5,.08,.1)])
                for p in range(9): q=f.p(u-.11+.11*(p%3)+R.uniform(-.01,.01),1.03+R.uniform(0,.02),w-.11+.11*(p//3)); r=.055; lathe('conc',q,[(0,-r*.92),(r*.42,-r*.88),(r*.8,-r*.55),(r,-.05*r),(r*.93,r*.42),(r*.66,r*.76),(r*.3,r*.9),(r*.08,r*.78),(0,r*.74)],14,col); tube('dwood',[q+[0,0,r*.7],q+[.004,.002,r*1.15]],.003,4,(.6,.5,.4),cap=False)
            else:
                q=f.p(u,.9,w); lathe('conc',q,[(.05,0),(.1,.05),(.13,.12),(.12,.12),(.05,.03),(0,.03)],12,R.choice([(.75,.72,.66),(.25,.4,.45),(.7,.3,.2)]))
    if goods==0: LAMP.append((f.p(0,1.25,.2),(.4,.75,1),12,.2))
    c=f.p(0,0,-D/2); w,d=(W/2+.1,D/2+.12) if a%180==0 else (D/2+.12,W/2+.1); col_box(c[0]-w,c[1]-d,c[0]+w,c[1]+d)
stall(-3.3,16.,90,A1,1); stall(3.3,23.,-90,A2,0); stall(-3.3,44.,90,A3,2); stall(3.3,51.5,-90,A1,1); stall(-3.3,70.,90,A2,0); stall(3.3,67.5,-90,A3,1)
for x,y in((-4.1,9.8),(4.1,30.2),(-4.1,38),(4.05,59.5),(-4.1,75.4),(4.1,78)): crate(x,y,.75,R.uniform(-8,8)); crate(x+.02,y+.82*(1 if x<0 else -1),.65,R.uniform(-14,14)); crate(x,y+.35,.5,R.uniform(0,40),.6)
for x,y in((-4.2,2.4),(-4.15,3.2),(4.2,9.4),(4.2,36.5),(4.15,37.3),(-4.2,53.),(-4.15,60.6),(4.2,83.5)): barrel(x,y,R.uniform(.9,1.05))
# kerb pavements: thin raised strip + gutter
for x0,x1 in((-4.85,-3.1),(3.1,4.85)):
    for i in range(46): y=i*2.; f=F(x0,y,0,0); f.box('stone2',0,x1-x0,-.05,.10,-2.,0,'dlfb' if x0<0 else 'drfb',(.62,.63,.64),st=1.)
# ------------------------------------------------------------------ Stormglass Square  x -18..18, y 92..124
def pal(f,W,fl,m,mt,tt,H0=5.2,fh=4.,shops=None,arc=True,title=None):
    "grander public facade with ground arcade"
    nb=round(W/3.6); bw=W/nb
    for i in range(nb):
        a,b=i*bw,(i+1)*bw; bay(f,'stone',(.62,.60,.57),a,b,0,H0,2.0,3.6,.35,tt,'trim',True,True if R.random()<.8 else False,.4,0,ST)
        for k in range(fl): bay(f,m,mt,a,b,H0+k*fh,H0+(k+1)*fh,1.35,2.5,.8,tt,'trim',k==fl-1,None,.28,1 if k==0 else 0)
    for i in range(nb+1): pilaster(f,min(max(i*bw,.35),W-.35),H0+.1,H0+fl*fh-.5,.6,ST,.2); pilaster(f,min(max(i*bw,.4),W-.4),0,H0-.2,.8,ST,.24)
    H=H0+fl*fh; cornice(f,-.1,W+.1,H0+.05,1.1); cornice(f,-.2,W+.2,H,1.9); dent(f,0,W,H-.35,1.6)
    n=int(W/.5)
    for i in range(n+1): u=W*i/n; lathe('conc',f.p(u,H+.25,.2),[(.1,0),(.06,.06),(.12,.25),(.05,.5),(.08,.56),(.08,.62)],8,ST)
    f.box('conc',-.1,W+.1,H+.08,H+.25,.02,.4,'',ST); f.box('conc',-.1,W+.1,H+.87,H+1.02,.02,.4,'',ST); f.q('slate',0,H,W,H+3.5,-1.6,(.45,.48,.5)); quad('slate',f.p(0,H,0),f.p(W,H,0),f.p(W,H,-1.6),f.p(0,H,-1.6))
    return H
pal(F(-4.8,92,180),13.2,3,'plas',(.66,.66,.62),TR[0]); pal(F(18,92,180),13.2,3,'red',(.55,.48,.46),TR[2])
col_box(-18,88,-4.85,92.05); col_box(4.85,88,18,92.05)
pal(F(-18,92,90),32,3,'plas2',(.52,.58,.56),TR[1]); col_box(-22,90,-17.95,126)
sign(F(-18,92,90),'hotel',14,5.6,.5,1.9,e=30)
# north: Calder Exchange with clock tower
f=F(-18,124,0); H=pal(f,36,2,'stone',(.70,.68,.62),TR[0],6.,4.6); sign(f,'exch',18-4.2,6.35,.55,1.2,glow=.6,e=8); col_box(-20,123.95,20,128)
g=F(-4,124.6,0); 
g.box('stone',0,8,H,H+13,-8,0,'d',(.7,.68,.62),st=2.); cornice(g,-.2,8.2,H+7,1.4); cornice(g,-.3,8.3,H+13,2.)
for u in(.5,7.5): pilaster(g,u,H+.2,H+6.6,.9,ST,.25); pilaster(g,u,H+7.4,H+12.4,.9,ST,.25)
ax=np.stack([g.u,np.array([0,0,1.]),g.w],1); c=g.p(4,H+3.9,.1); lathe('brass',c,[(2.75,0),(2.75,.18),(2.6,.26),(2.45,.18),(2.4,.1)],40,BR,ax=ax); lathe('glow',c,[(0,.1),(2.4,.08)][::-1],40,(.75,.62,.42),ax=ax); AREA.append((g.p(4,H+3.9,.4),g.w,4,4,(1,.8,.5),60))
for k in range(12): a=k*math.pi/6; d=ax@np.array([math.sin(a),math.cos(a),0]); tube('trim',[c+d*1.9+g.w*.14,c+d*2.25+g.w*.14],.05 if k%3 else .085,6,(.05,.05,.05))
for a,l,r in((math.radians(306),1.25,.07),(math.radians(72),1.85,.045)): d=ax@np.array([math.sin(a),math.cos(a),0]); tube('trim',[c-d*.3+g.w*.2,c+d*l+g.w*.2],r,6,(.05,.05,.05))
for i in range(3): glass(g,1.2+i*2.1,H+8,2.6+i*2.1,H+11.4,.02,True); frame(g,'trim',IR,1.2+i*2.1,H+8,2.6+i*2.1,H+11.4,.02,2,4)
for (a0,a1) in((0,1),(1,2),(2,3),(3,4)):
    q=[g.p(-.3,H+13,.3),g.p(8.3,H+13,.3),g.p(8.3,H+13,-8.3),g.p(-.3,H+13,-8.3)]; t=[g.p(3,H+22,-3),g.p(5,H+22,-3),g.p(5,H+22,-5),g.p(3,H+22,-5)]; i,j=a0,a1%4; quad('slate',q[i],q[j],t[j],t[i],(.35,.5,.48))
lathe('brass',g.p(4,H+22,-4),[(1.3,0),(1.3,.3),(.5,.6),(.3,2),(.5,2.2),(.1,2.6),(.05,7),(0,7.1)],12,(.5,.6,.5))
# east side of the square: two wings + gate to the quay between y 100..110
pal(F(18,100,-90),8,3,'fbrick',(.52,.5,.5),TR[3]); pal(F(18,124,-90),14,3,'plas',(.55,.62,.62),TR[4]); col_box(17.95,90,28,100.); col_box(17.95,110.,28,126)
f=F(18,110,-90); K=14
for w in(.35,-9.6): # quay arch
    for r,m in((5.1,'conc'),(5.9,'conc')): pass
    for k in range(K):
        a0,a1=math.pi*k/K,math.pi*(k+1)/K; p=lambda a,r,ww:f.p(5-r*math.cos(a),3.2+r*.72*math.sin(a),ww); quad('conc',p(a0,4.9,w),p(a1,4.9,w),p(a1,5.7,w),p(a0,5.7,w),ST) if w>0 else quad('conc',p(a1,4.9,w),p(a0,4.9,w),p(a0,5.7,w),p(a1,5.7,w),ST)
for k in range(K):
    a0,a1=math.pi*k/K,math.pi*(k+1)/K; p=lambda a,r,ww:f.p(5-r*math.cos(a),3.2+r*.72*math.sin(a),ww)
    for j in range(5): w0,w1=.35-2*j,-1.65-2*j; quad('fbrick',p(a1,4.9,w0),p(a0,4.9,w0),p(a0,4.9,w1),p(a1,4.9,w1),(.5,.48,.46))
    x0,x1=5-5.*math.cos(a0),5-5.*math.cos(a1); quad('fbrick',f.p(x0,3.2+3.6*math.sin(a0),0),f.p(x1,3.2+3.6*math.sin(a1),0),f.p(x1,17.2,0),f.p(x0,17.2,0),(.55,.52,.5)); quad('fbrick',f.p(x1,3.2+3.6*math.sin(a1),-9.4),f.p(x0,3.2+3.6*math.sin(a0),-9.4),f.p(x0,17.2,-9.4),f.p(x1,17.2,-9.4),(.55,.52,.5))
for u,s in((0,1),(10,-1)):
    for j in range(5): a,b=f.p(u,0,-2*j),f.p(u,0,-2*j-2); a2,b2=a+[0,0,3.3],b+[0,0,3.3]; quad('stone',*((a,b,b2,a2) if s>0 else (b,a,a2,b2)),(.55,.54,.52))
cornice(f,0,10,17.2,1.9); cornice(f,0,10,8.2,1.); sign(f,'quay',2.0,7.0,.2,.9,glow=.5,e=4); 
for i in range(3): 
    bw=10/3; glass(f,i*bw+1,9.6,i*bw+2.3,12,.03,True); frame(f,'trim',TR[0],i*bw+1,9.6,i*bw+2.3,12,.03,2,3)
lantern(f.p(5,4.9,-2.5),1.6,(1,.6,.28),70,1); lantern(f.p(5,4.9,-7),1.6,(1,.6,.28),70,1)
# centre: the Stormglass column (company monument)
C=(0,108); 
for r,h,z in((4.2,.22,0),(3.6,.22,.22),(3.0,.22,.44)): lathe('stone2',(*C,z),[(r,0),(r,h-.03),(r-.03,h),(r-.62,h)],40,(.7,.7,.7))
lathe('conc',(*C,.66),[(2.4,0),(2.4,.3),(2.2,.4),(2.0,.45),(1.9,1.5),(2.1,1.6),(2.2,1.75),(2.2,1.9),(1.3,2.0)],32,ST); lathe('brass',(*C,2.66),[(1.3,0),(1.35,.1),(1.1,.3),(1.0,.5),(1.05,.6),(.9,.7)],32,BR)
for k in range(8):
    a=k*math.pi/4; d=np.array([math.cos(a),math.sin(a),0]); c=np.array([*C,0]); tube('brass',[c+d*1.15+[0,0,2.9],c+d*1.25+[0,0,5],c+d*1.1+[0,0,8.5],c+d*.55+[0,0,11.6]],.06,8,BR); lathe('brass',c+d*2.05+[0,0,2.56],[(.12,0),(.16,.1),(.08,.25),(.14,.4),(0,.55)],10,BR)
for z,r in((4.4,1.24),(6.4,1.22),(8.6,1.1),(10.4,.8)): tube('brass',[np.array([C[0]+r*math.cos(a),C[1]+r*math.sin(a),z]) for a in np.linspace(0,2*math.pi,29)[:-1]],.045,8,BR,True)
lathe('storm',(*C,3.35),[(.82,0),(.95,1.),(.98,3),(.9,5.2),(.6,7.4),(.3,8.4),(0,8.6)],28,(.45,.8,1)); lathe('brass',(*C,11.6),[(.62,0),(.5,.3),(.15,.6),(.2,.8),(.05,1.),(.03,3.),(0,3.1)],16,BR)
for z in(4.5,7,9.5): LAMP.append((np.array([*C,z]),(.42,.78,1.),420,.9))
col_c(*C,4.0)
for x,y in((-12,98),(12,98),(-12,118),(12,118),(-6.5,100),(6.5,100),(-6.5,116),(6.5,116)): post(x,y,4.6,arms=2,ang=math.atan2(y-108,x)+1.57,e=130)
def bench(x,y,a):
    f=F(x,y,a)
    for u in(-.8,.8): tube('trim',bend([f.p(u,0,.25),f.p(u,.42,.2),f.p(u,.45,-.2),f.p(u,.95,-.34)],.1),.025,6,IR); tube('trim',[f.p(u,.42,-.15),f.p(u,0,-.25)],.025,6,IR)
    for k in range(4): f.box('dwood',-.95,.95,.45,.485,-.2+k*.11,-.11+k*.11,'',(.75,.6,.5))
    for k in range(3): f.box('dwood',-.95,.95,.58+k*.13,.68+k*.13,-.27-k*.03,-.24-k*.03,'',(.75,.6,.5))
    c=f.p(0,0,0); w,d=(1,.35) if a%180==0 else (.35,1); col_box(c[0]-w,c[1]-d,c[0]+w,c[1]+d)
bench(-9,104,90); bench(-9,112,90); bench(9,113.5,-90); bench(-3,118.5,0); bench(3,118.5,0)
def kiosk(x,y):
    for k in range(8):
        a=k*math.pi/4+math.pi/8; r=1.2; b=a+math.pi/4; p=[(x+r*math.cos(t),y+r*math.sin(t)) for t in(a,b)]; ang=math.degrees(math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0])); f=F(*p[0],ang); W=math.hypot(p[1][0]-p[0][0],p[1][1]-p[0][1]); f.box('trim',0,W,0,.9,-.1,0,'b',(.10,.26,.24),bev=.02); f.box('trim',.1,W-.1,.15,.75,0,.02,'b',(.13,.32,.30),bev=.015); glass(f,.05,.9,W-.05,2.2,-.05,k%2==0); frame(f,'trim',(.10,.26,.24),0,.9,W,2.3,-.06,1,1,.06); f.box('trim',0,W,2.3,2.55,-.1,.1,'b',(.10,.26,.24),bev=.03)
        s=['rail','p2','p3'][k%3]; asp=.72
        if k%2: sign(f,s,W/2-.42,.95,.03,1.16,glow=.3,box=0,e=0)
    lathe('trim',(x,y,2.5),[(1.42,0),(1.45,.08),(1.1,.35),(.7,.6),(.55,1.1),(.3,1.3),(.1,1.35),(.06,1.8),(0,1.9)],16,(.12,.3,.28)); col_c(x,y,1.35)
kiosk(-12.5,108); kiosk(11.5,106-3)
stall(-8,94.2,180,A3,1); stall(-13,94.2,180,A1,2); stall(9,94.2,180,A2,0)
# tram (standing on its rails, west to east on the square's south side)
def tram(x,y,L=9.,W=2.3):
    f=F(x-L/2,y-W/2,0); g=F(x+L/2,y+W/2,180); T=(.16,.30,.27); Cc=(.80,.74,.60)
    for q in(f,g):
        q.box('trim',.3,L-.3,.45,1.5,-.2,0,'b',T,bev=.03); q.box('brass',.3,L-.3,1.46,1.52,0,.02,'b',BR); q.box('trim',.3,L-.3,2.65,2.95,-.2,0,'b',Cc,bev=.02); n=8
        for i in range(n): a=.3+(L-.6)*i/n; b=.3+(L-.6)*(i+1)/n; q.box('trim',a,a+.09,1.5,2.65,-.1,0,'b',Cc); glass(q,a+.09,1.52,b,2.65,-.08,True)
        q.box('trim',L-.39,L-.3,1.5,2.65,-.1,0,'b',Cc); sign(q,'hal',L/2-.7,.62,.03,.62,glow=.3,box=0,e=0)
        for u in(1.8,L-1.8): 
            for d in(-.55,.55): lathe('iron',q.p(u+d,.36,-.35),[(0,.12),(.1,.12),(.12,.08),(.3,.08),(.34,.1),(.34,0)],20,(.3,.3,.3),ax=np.stack([q.u,np.array([0,0,1.]),q.w],1))
            q.box('trim',u-1,u+1,.3,.45,-.5,-.1,'',(.1,.1,.1))
    for q,s in((F(x+L/2,y-W/2,90),1),(F(x-L/2,y+W/2,-90),-1)):
        q.box('trim',.0,W,.45,1.5,-.4,.05,'b',T,bev=.12); glass(q,.15,1.55,W-.15,2.6,0,True); frame(q,'trim',Cc,.08,1.5,W-.08,2.65,0,3,1,.08); q.box('trim',0,W,2.65,2.95,-.4,.05,'b',Cc,bev=.08)
        c=q.p(W/2,1.12,.06); ax=np.stack([q.u,np.array([0,0,1.]),q.w],1); lathe('brass',c,[(.17,0),(.17,.06),(.14,.08)],16,BR,ax=ax); lathe('glow',c,[(.14,.06),(0,.075)],16,(1,.85,.6),ax=ax); LAMP.append((q.p(W/2,1.1,.6),(1,.8,.5),60,.1))
    f.box('trim',.1,L-.1,2.95,3.08,-W-.12,.12,'',(.2,.24,.24),bev=.05); f.box('trim',1.2,L-1.2,3.08,3.4,-W+.4,-.4,'d',(.2,.24,.24),bev=.05); tube('trim',[f.p(L/2,3.4,-W/2),f.p(L/2-1.6,5.4,-W/2)],.03,6,IR); f.q('dwood',.4,.6,L-.4,2.9,-W/2,(.3,.25,.2)); col_box(x-L/2-.3,y-W/2-.1,x+L/2+.3,y+W/2+.1); tube('trim',[(-18,y,5.45),(18,y,5.45)],.012,5,(.05,.05,.05))
tram(-10.2,121.4)
for y in(121.4-.72,121.4+.72):
    f=F(-18,y,0); f.box('iron',0,36,-.02,.018,-.04,.04,'db',(.7,.7,.72),st=4)
# ------------------------------------------------------------------ Coldwater Quay x 28..96, walkway y 98.5..108, canal y 82..98.5
def ware(x,W,fl,mi,sg=None):
    f=F(x,109.5,0); m,mt=BM[mi]; H0=5.4; nb=round(W/4.2); bw=W/nb
    for i in range(nb):
        a=i*bw
        if i%2==0: shop(f,m,mt,a,a+bw,H0,TR[2],None,None,1)
        else: bay(f,m,mt,a,a+bw,0,H0,2.4,2.6,1.6,(.14,.2,.2),'trim',True,None,.35,1)
        for k in range(fl): bay(f,m,mt,a,a+bw,H0+k*4,H0+k*4+4,2.2,2.5,.8,(.14,.2,.2),'trim',True,None,.3,1)
    for i in range(nb+1): f.box(m,min(max(i*bw-.3,0),W-.6),min(max(i*bw+.3,.6),W),0,H0+fl*4,0,.16,'bd',mt)
    H=H0+fl*4; cornice(f,0,W,H0,1.); cornice(f,0,W,H,1.4); f.box(m,0,W,H,H+1.1,-.4,0,'',mt); f.box('conc',-.05,W+.05,H+1.1,H+1.25,-.45,.08,'',ST)
    u=W/2; f.box('trim',u-.1,u+.1,H-1.2,H-.9,0,2.2,'b',IR); f.box('trim',u-.08,u+.08,H-2.2,H-2.0,0,.2,'b',IR); tube('trim',[f.p(u,H-2,.1),f.p(u,H-1.2,1.8)],.05,6,IR); cable(f.p(u,H-1.2,2.1),f.p(u,4.6,2.1),0,.015,2); lathe('iron',f.p(u,4.3,2.1),[(.02,.3),(.1,.2),(.1,.1),(.03,0)][::-1],8,(.3,.3,.3))
    if sg: sign(f,sg,u-kitr.SIGNUV[sg][4]*.55,H0+.25+3.1,.25,1.1,glow=.5 if kitr.SIGNUV[sg][5][0]==0 else 1,e=16)
    pipe(f,[(.5,.2,.35),(.5,H-1,.35),(W-.6,H-1,.35)],.14,'rust')
    for k in range(nb): lantern(f.p((k+.5)*bw,4.75,.6),1.,(1,.58,.26),34); tube('brass',[f.p((k+.5)*bw,5.5,.02),f.p((k+.5)*bw,5.62,.4),f.p((k+.5)*bw,5.42,.6)],.02,6,BR)
x=28
for W,fl,mi,sg in((17,2,1,'hal2'),(13,3,0,None),(16,2,6,'num'),(12.5,3,3,'glassw'),(9.5,2,1,None)): ware(x,W,fl,mi,sg); x+=W
col_box(28,109.4,96,113)
# quay deck edge + canal wall, bollards, posts, boats
for i in range(35):
    x=28+i*2; f=F(x,98.5,0); f.q('stone',0,-3.2,2,-.12,0,(.42,.46,.44)); f.box('stone2',0,2,-.12,.16,-.45,.06,'d',(.7,.7,.7),bev=.03)
for x in np.arange(31,96,6.5): lathe('iron',(x,99.3,0),[(.22,0),(.18,.1),(.15,.4),(.24,.5),(.26,.6),(.15,.68),(0,.7)],16,(.35,.36,.38)); col_c(x,99.3,.25)
for x in np.arange(34,96,10): post(x,100.1,4.4,arms=1,ang=math.pi/2 if 0 else -math.pi/2,e=90)
col_box(18,80,98,98.75)
for x,y in((40,107.8),(53,107.7),(66,107.9),(79,107.8),(90,107.7)): crate(x,y,.9,R.uniform(-9,9)); crate(x+1.05,y+.1,.8,R.uniform(-9,9)); crate(x+.4,y,.7,R.uniform(0,50),.72); barrel(x-1,y+.2)
def boat(x,y,L=11,W=3.,t=(.16,.26,.26),z=-1.25):
    n=16; SG[0]+=1
    pr=lambda s:(W/2*max(0,1-abs(2*s-1)**3.2)**.6,.25+.5*(2*s-1)**2)
    for i in range(n):
        for sd in(1,-1):
            a,b=i/n,(i+1)/n; (wa,ha),(wb,hb)=pr(a),pr(b); X=lambda s:x+(s-.5)*L; 
            for lo,hi in(((.55,-.6),(.9,.0)),((.9,.0),(1.,.7))):
                q=[(X(a),y+sd*wa*lo[0],z+lo[1]),(X(b),y+sd*wb*lo[0],z+lo[1]),(X(b),y+sd*wb*hi[0],z+hi[1]+(hb if hi[1]>.5 else 0)),(X(a),y+sd*wa*hi[0],z+hi[1]+(ha if hi[1]>.5 else 0))]; quad('blue' if hi[1]>.5 else 'rust',*(q if sd<0 else q[::-1]),t if hi[1]<.5 else (1.,1.1,1.0))
        quad('gwood',(X(a),y-wa,z+.8),(X(b),y-wb,z+.8),(X(b),y+wb,z+.8),(X(a),y+wa,z+.8),(.7,.6,.5))
    f=F(x-2.6,y-.95,0,z+.8); f.box('dwood',0,3.4,0,1.75,-1.9,0,'d',(.6,.5,.42),bev=.03); f.box('trim',-.2,3.6,1.75,1.88,-2.1,.2,'',(.55,.5,.4),bev=.04)
    for g,W2 in((f,3.4),(F(x+.8,y+.95,180,z+.8),3.4)):
        for k in range(3): glass(g,.35+k*1.,.8,1.05+k*1.,1.4,.02,True); frame(g,'trim',BR,.3+k,.75,1.1+k,1.45,.02,1,1)
    lathe('trim',(x-1.8,y,z+2.6),[(.16,0),(.14,1.2),(.2,1.25),(.2,1.4),(.13,1.4)],12,(.12,.12,.12)); SMOKE.append([x-1.8,y,z+4.2]); lantern((x+L*.4,y,z+1.5),.7,(1,.6,.3),18); crate(x+2.4,y,.7,10,z+.8)
    cable((x+L*.45,y+.6,z+1.2),(x+L*.45+1.2,99.3,.5),.35,.02)
boat(41,96.2); boat(60,96.4,12,3.2,(.3,.14,.12)); boat(82,96.0,10,2.8)
# far bank
x=18
for i,(W,fl) in enumerate(((11,4),(14,5),(9,6),(13,4),(12,5),(11,6),(10,4))):
    f=F(x+W,82,180); m,mt=BM[(i*3+1)%8]; tt=TR[i%5]; nb=round(W/2.8); bw=W/nb
    f.q('stone',0,-3.2,W,.6,.0,(.4,.44,.42))
    for k in range(fl):
        for j in range(nb): bay(f,m,mt,j*bw,(j+1)*bw,.6+k*3.5,.6+(k+1)*3.5,1.2,1.9,.8,tt,'trim',i%2==0,None,.22,[0,1][i%2] if k else 2)
    H=.6+fl*3.5; cornice(f,0,W,H,1.3); mansard(f,W,H,7,n=nb//2); chimney(f,W*.7,H+2.8,-2); x+=W
def fbridge(x): # footbridge silhouettes over the canal
    K=18; pts=[(82+16.5*k/K,.4+2.6*math.sin(math.pi*k/K)) for k in range(K+1)]
    for (y0,z0),(y1,z1) in zip(pts,pts[1:]):
        for xx in(x,x+2.4): tube('trim',[(xx,y0,z0),(xx,y1,z1)],.07,6,(.2,.27,.27)); tube('trim',[(xx,y0,z0+1),(xx,y1,z1+1)],.03,6,(.2,.27,.27)); tube('trim',[(xx,y0,z0),(xx,y0,z0+1)],.02,6,(.2,.27,.27))
        quad('gwood',(x,y0,z0),(x+2.4,y0,z0),(x+2.4,y1,z1),(x,y1,z1),(.6,.55,.5)); quad('gwood',(x+2.4,y0,z0-.05),(x,y0,z0-.05),(x,y1,z1-.05),(x+2.4,y1,z1-.05),(.4,.36,.32))
fbridge(70)
# ------------------------------------------------------------------ Waterworks x 96..148, y 86..126
f=F(96,124,-90); WW=38 # facade facing west, u = 124-y
g0,g1=15,24 # gate u range -> y 109..100
nb=[(0,5),(5,10),(10,15)]; 
for a,b in((0,5),(5,10),(10,15),(24,29),(29,34),(34,38)):
    bay(f,'fbrick',(.55,.52,.5),a,b,0,11,2.8,7,2.4,(.14,.2,.2),'trim',True,True,.5,1); 
for u in(0.4,5,10,14.6,24.4,29,34,37.6): pilaster(f,u,0,11,1.,ST,.35)
K=16
for k in range(K):
    a0,a1=math.pi*k/K,math.pi*(k+1)/K; p=lambda a,r,ww:f.p(19.5-r*math.cos(a),4.2+r*math.sin(a),ww); X=lambda a:19.5-4.5*math.cos(a)
    quad('fbrick',f.p(X(a0),4.2+4.5*math.sin(a0)),f.p(X(a1),4.2+4.5*math.sin(a1)),f.p(X(a1),11),f.p(X(a0),11),(.55,.52,.5)); quad('conc',p(a0,3.9,.25),p(a1,3.9,.25),p(a1,4.6,.25),p(a0,4.6,.25),ST); quad('conc',p(a1,3.9,.25),p(a0,3.9,.25),p(a0,3.9,-1.2),p(a1,3.9,-1.2),ST); quad('conc',p(a0,4.6,.25),p(a1,4.6,.25),p(a1,4.6,0),p(a0,4.6,0),ST)
for u,s in((15.3,-1),(23.7,1)): f.box('conc',u-.35,u+.35,0,4.2,-1.2,.25,'d',ST,bev=.03)
cornice(f,-.3,WW+.3,11.3,2.2); dent(f,0,WW,10.9,1.8); f.box('fbrick',0,WW,11.3,13.2,-.6,0,'d',(.5,.48,.46)); cornice(f,-.3,WW+.3,13.4,1.2)
sign(f,'works',11.5,9.35,.35,1.7,W=16,glow=.55,e=6); sign(f,'hal2',15.6,11.55,.35,1.2,e=30); sign(f,'p4',11.4,1.2,.4,.9,glow=.4,e=0,box=.04)
for u in(14.3,24.7): lantern(f.p(u,3.4,.9),1.6,(1,.56,.24),90)
col_box(95.8,109.,97.2,126); col_box(95.8,84,97.2,100.)
# hall interior
X0,X1,Y0,Y1=97,147,87,123; FL=(.5,.5,.5); IT=(.17,.24,.24)
S=F(X1,Y1,180); N=F(X0,Y0,0) ; # S faces -y? wall at north looking south must face -y: angle 0 has w=-y
nw=F(X0,Y1,0); sw=F(X1,Y0,180); ew=F(X1,Y1,-90); iw=F(X0,Y0,90)
def hallwall(f,W,big=True):
    n=round(W/5.); bw=W/n
    for i in range(n):
        bay(f,'fbrick',(.62,.58,.55),i*bw,(i+1)*bw,0,13,3.,6.8,4.4,(.14,.2,.2),'trim',True,False,.45,1); f.box('trim',i*bw,(i+1)*bw,0,1.5,0,.05,'b',(.12,.24,.22)); f.box('trim',i*bw,(i+1)*bw,1.5,1.6,0,.1,'b',(.3,.3,.28),bev=.02)
        pipe(f,[(i*bw,2.6,.5),((i+1)*bw,2.6,.5)],.16,'rust',(.5,.42,.36)); pipe(f,[(i*bw,3.05,.35),((i+1)*bw,3.05,.35)],.09,'brass',(.6,.42,.26))
    for i in range(n+1):
        u=min(max(i*bw,.3),W-.3); f.box('iron',u-.25,u+.25,0,13,0,.12,'b',IT,st=2); f.box('iron',u-.05,u+.05,0,13,.12,.5,'b',IT,st=2); f.box('iron',u-.25,u+.25,0,13,.5,.6,'b',IT,st=2)
        for z in np.arange(.4,13,.5):
            for s in(-.17,.17): lathe('iron',f.p(u+s,z,.6),[(.03,0),(.02,.02),(0,.025)],6,IT,ax=np.stack([f.u,np.array([0,0,1.]),f.w],1))
hallwall(nw,50); hallwall(sw,50); hallwall(ew,36)
for a,b in((0,4.5),(4.5,9),(9,13),(22,27),(27,31.5),(31.5,36)): bay(iw,'fbrick',(.62,.58,.55),a,b,0,13,2.4,6.8,2.4,(.14,.2,.2),'trim',True,False,.4,1)
iw.q('fbrick',13,8.6,22,13,0,(.62,.58,.55),1.6)
for u in(13,21.6): iw.box('conc',u,u+.4,0,8.6,-.6,.3,'d',ST)
iw.box('conc',13,22,8.3,8.7,-.4,.35,'',ST)
for x in np.arange(X0+2,X1,5.): # roof trusses, glazed roof
    for s in(-1,1):
        yc=(Y0+Y1)/2; a=np.array([x,yc+s*18,13]); b=np.array([x,yc,19.5]); tube('iron',[a,b],.13,6,IT); tube('iron',[np.array([x,yc+s*18,13]),np.array([x,yc,14.2])],.08,6,IT)
        for k in range(1,6): t=k/6; p=a+(b-a)*t; q=np.array([x,yc+s*18*(1-t),13+1.2*t]); tube('iron',[p,q],.05,6,IT,cap=False); t2=(k-1)/6; q2=np.array([x,yc+s*18*(1-t2),13+1.2*t2]); tube('iron',[p,q2],.04,6,IT,cap=False)
for s in(-1,1):
    yc=(Y0+Y1)/2
    for i in range(20):
        for j in range(8):
            a,b=j/8,(j+1)/8; x0,x1=X0+2.5*i,X0+2.5*(i+1); q=[(x0,yc+s*18*(1-a),13.1+6.5*a),(x1,yc+s*18*(1-a),13.1+6.5*a),(x1,yc+s*18*(1-b),13.1+6.5*b),(x0,yc+s*18*(1-b),13.1+6.5*b)]; gl=j in(3,4,5); quad('skylight' if gl else 'corr',*(q[::-1] if s<0 else q)[::1 if 1 else -1],(.3,.42,.46) if gl else (.32,.36,.36)); q2=[(a_,b_,c_+.1) for a_,b_,c_ in q]; quad('corr',*(q2 if s<0 else q2[::-1]),(.4,.42,.42))
def turbine(x,y,a=0,s=1.):
    ax=np.array([[1,0,0],[0,0,-1],[0,1,0]],float).T; ax=np.stack([np.array([0,1.,0]),np.array([0,0,1.]),np.array([1.,0,0])],1)
    F(x-3.4,y-1.9,0).box('conc',0,6.8,0,.7,-3.8,0,'d',(.5,.5,.48),bev=.05); G=(.16,.34,.30)
    lathe('trim',(x-2.6,y,2.3),[(0,0),(1.2,0),(1.5,.15),(1.5,.35),(1.3,.4),(1.3,1.7),(1.5,1.75),(1.5,1.95),(1.3,2.0),(1.3,3.4),(1.5,3.45),(1.5,3.65),(1.25,3.8),(.8,4.4),(.45,4.6),(.45,5.6),(0,5.6)],32,G,ax=ax)
    for zz in(.25,1.85,3.55):
        for k in range(16): t=k*math.pi/8; lathe('brass',(x-2.6+zz-.14 if zz<1 else x-2.6+zz-.13,y+1.4*math.cos(t),2.3+1.4*math.sin(t)),[(.06,-.06),(.06,.32),(0,.33)],6,BR,ax=ax)
    lathe('brass',(x-2.75,y,2.3),[(0,0),(.35,.02),(.5,.15)],20,BR,ax=ax); lathe('storm',(x+.2,y,3.6),[(.0,0),(.32,.0),(.36,.6),(.3,1.1),(0,1.25)],18,(.4,.8,1)); lathe('brass',(x+.2,y,3.5),[(.5,0),(.5,.12),(.36,.16)],18,BR); lathe('brass',(x+.2,y,4.8),[(.34,-.1),(.4,0),(.2,.2),(0,.25)],18,BR); LAMP.append((np.array([x+.2,y,4.2]),(.42,.78,1),70,.3))
    for s_ in(-1,1): tube('rust',bend([(x-1.4,y+s_*1.2,1.8),(x-1.4,y+s_*2.0,1.4),(x-1.4,y+s_*2.0,0)],.3),.2,12,(.5,.44,.4))
    col_box(x-3.5,y-2.1,x+3.6,y+2.1)
for x in(105,116,127,138): turbine(x,91.2); turbine(x,118.8)
for x in(110.5,121.5,132.5):
    for y in(95.5,114.5): lathe('iron',(x,y,0),[(.45,0),(.45,.3),(.28,.4),(.22,1.),(.2,8.5),(.3,8.8),(.5,9.2)],16,IT); col_c(x,y,.45); lantern((x,y-.75 if y>105 else y+.75,4.2),1.3,(1,.6,.28),80); tube('iron',[(x,y,5.2),(x,y-.75 if y>105 else y+.75,5.1)],.03,6,IT)
for y in(95.5,114.5): F(X0,y,0).box('iron',0,50,9.2,9.7,-.15,.15,'',IT,st=2.5); g=F(X0,y-.6,0); g.box('grate',0,50,9.7,9.76,-1.2,0,'',(.4,.38,.36),st=2.5); rail(F(X0,y-.6 if y>105 else y+.6,0),0,50,9.76,0,1.,IT,False)
# the great regulator at the east end
c=np.array([143.5,105,0]); lathe('iron',c,[(3.,0),(3.,.5),(2.4,.7),(2.2,1.4),(2.4,1.6),(2.4,1.9),(1.6,2.2)],36,IT); lathe('storm',c+[0,0,2.2],[(1.3,0),(1.5,1.5),(1.4,4.5),(1.,6.5),(0,7.2)],28,(.45,.75,1)); lathe('brass',c+[0,0,9.2],[(1.2,-1),(1.3,0),(.8,.6),(.5,.7),(.5,4)],24,BR); LAMP.append((c+[-1.8,0,5],(.42,.72,1),520,.8))
for k in range(6): a=k*math.pi/3; d=np.array([math.cos(a),math.sin(a),0]); tube('brass',bend([c+d*2.3+[0,0,1.5],c+d*2.1+[0,0,5],c+d*1.3+[0,0,8.6]],.8),.09,8,BR)
col_c(143.5,105,3.1); sign(ew,'hal',18-2.2,9.2,.7,1.8,glow=.6,e=8)
col_box(96,122.8,150,127); col_box(96,83,150,87.2); col_box(146.8,85,150,125)
# ------------------------------------------------------------------ street end wall (south) : company gate
f=F(4.8+4,-1.2,180); f.box('blue',0,17.6,0,6,-.5,0,'d',(.6,.7,.7),bev=.04)
for i in range(9): f.box('trim',i*2.15,i*2.15+.12,0,6,0,.12,'b',IR)
sign(f,'hal',6.4,2.4,.14,2.1,glow=.7,e=14); sign(f,'p2',3.9,1.2,.05,2.,glow=.4,box=0,e=0); sign(f,'rail',12.2,1.2,.05,2.,glow=.4,box=0,e=0); col_box(-9,-3,9,-1.1)
for i,(s,ids) in enumerate(((west(16.5),'rail'),(west(58),'p3'),(east(33,2),'p2'),(east(70,2),'rail'))): sign(s,ids,-.2,1.5,.14,1.5,glow=.35,box=0,e=0)
# storm of far towers
FAR=[]
rr=random.Random(3); R2=random.Random(9)
for i in range(120):
    a=rr.uniform(0,2*math.pi); d=rr.uniform(95,330); x,y=50+d*1.15*math.cos(a),95+d*math.sin(a); w=rr.uniform(9,24); h=rr.uniform(22,60)+(d*.12)
    if -40<x<175 and 55<y<150: continue
    if -25<x<25 and -60<y<92: continue
    if abs(x-292)<60 and abs(y-128)<60: continue
    FAR.append((x,y,w,h)); 
    for g,W in((F(x-w/2,y-w/2,0),w),(F(x+w/2,y-w/2,90),w),(F(x+w/2,y+w/2,180),w),(F(x-w/2,y+w/2,-90),w)): raw('far',np.array([g.p(0,-3),g.p(W,-3),g.p(W,h),g.p(0,h)]),np.array([[0,0],[W,0],[W,h+3],[0,h+3]]),np.tile(g.w,(4,1)),(rr.random(),rr.random(),1),0); 
    q=F(x-w/2,y-w/2,0); quad('far',q.p(0,h),q.p(w,h),q.p(w,h,-w),q.p(0,h,-w),(0,0,0),uv=np.zeros((4,2)))
    if rr.random()<.5: 
        lathe('far2',(x,y,h),[(w*.3,0),(w*.26,5),(w*.12,8),(.3,9),(.1,20)],8)
# the Halcyon spire: the nail that holds the storm, east of the waterworks
X=(292,128)
lathe('far2',(*X,0),[(26,0),(24,18),(17,22),(16,60),(12.5,64),(11.5,112),(14,116),(14,120),(9,124),(7.5,168),(10,171),(10,174),(5,178),(3.4,214),(.6,250)],24)
for k in range(12):
    a=k*math.pi/6; d=np.array([math.cos(a),math.sin(a),0]); c=np.array([*X,0]); tube('far2',[c+d*34,c+d*27+[0,0,30],c+d*18+[0,0,64],c+d*15+[0,0,114]],1.3,6)
for z,r in((40,16.6),(88,12.6),(118,14.5),(146,8.7),(172.5,10.6),(196,4.7)): tube('glow',[np.array([X[0]+r*math.cos(a),X[1]+r*math.sin(a),z]) for a in np.linspace(0,2*math.pi,33)[:-1]],.42,6,(.45,.95,1.25),True)
for z in range(26,214,7):
    r=np.interp(z,[22,60,64,112,124,168,178,214],[17,16,12.5,11.5,9,7.5,5,3.4])
    for k in range(9): a=k*.7+z*.31; p=np.array([X[0]+(r+.15)*math.cos(a),X[1]+(r+.15)*math.sin(a),z]); t=np.array([-math.sin(a),math.cos(a),0])*.55; quad('glow',p-t-[0,0,.9],p+t-[0,0,.9],p+t+[0,0,.9],p-t+[0,0,.9],R2.choice([(.8,.5,.25),(.25,.6,.7),(.05,.05,.05)]))
# ground : one flat sheet, coarse grid (light sampled by vertex)
def ground(x0,x1,y0,y1,s,m='ground'):
    nx,ny=round((x1-x0)/s),round((y1-y0)/s)
    for i in range(nx):
        for j in range(ny):
            a,b,c,d=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*j/ny,y0+(y1-y0)*(j+1)/ny; quad(m,(a,c,0),(b,c,0),(b,d,0),(a,d,0),uv=np.array([[a,c],[b,c],[b,d],[a,d]]))
ground(-3.1,3.1,-1.2,92,.5); 
for f,W in GAP: p=[f.p(0,0,-6.5),f.p(W,0,0)]; ground(min(p[0][0],p[1][0]),max(p[0][0],p[1][0]),min(p[0][1],p[1][1]),max(p[0][1],p[1][1]),.6)
ground(-18,18,92,124,.6); ground(18,28,100,110,.6); ground(28,97,98.7,109.5,.6); ground(97,147,87,123,.7,'gfloor')
quad('water',(18,82,-1.35),(98,82,-1.35),(98,98.5,-1.35),(18,98.5,-1.35)); 

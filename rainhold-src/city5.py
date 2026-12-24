# The choir school: a causeway in the wind, a nave full of sleepers, a white slope and a frozen lake
import re,json,random; src=open('/home/claude/rain/city.py').read(); s3=open('/home/claude/rain/city3.py').read(); s4=open('/home/claude/rain/city4.py').read()
exec(src[:src.index('# ------------------------------------------------------------------ Lantern Row')],globals())
def grab(n,src=src): return re.search(r'def '+n+r'\([^\n]*\n(?:[ \t]+[^\n]*\n|\n)*',src).group(0)
exec(grab('ground'),globals()); exec(grab('bench'),globals()); exec(grab('vault',s4),globals())
GOLD=(.95,.70,.34); DW=(.62,.50,.44); HH=16.; SN=(1.50,1.62,1.92); ROCK=(.62,.66,.74); PALE=(.86,.86,.90)
exec(grab('column',s3),globals())
PROBE=(-20,-4,190,66,2.0); SKY=(.26,.42,.80,1); SKYS=.42
def inside(x,y): return (abs(x)<9 and -2<y<118) or(98<x<134 and -1<y<91) or(198<x<250 and -1<y<51) or(288<x<312 and 0<y<120)
from math import sin,cos,pi
def nz(x,y,s=0): return .5*sin(x*.9+s)*cos(y*.7+s*2)+.28*sin(x*2.1+y*1.3+s*3)+.16*sin(x*4.7-y*3.9+s)+.09*sin(x*9.1+y*7.7)
def terrain(mat,x0,x1,y0,y1,st,h,col,sg):
    nx=int((x1-x0)/st); ny=int((y1-y0)/st); P_=np.array([[ (x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,h(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny)) for i in range(nx+1)] for j in range(ny+1)],float)
    N_=np.zeros_like(P_); dx=np.gradient(P_[:,:,2],axis=1)/((x1-x0)/nx); dy=np.gradient(P_[:,:,2],axis=0)/((y1-y0)/ny); N_[:,:,0]=-dx;N_[:,:,1]=-dy;N_[:,:,2]=1; N_/=np.linalg.norm(N_,axis=2,keepdims=True)
    for j in range(ny):
        for i in range(nx):
            q=np.array([P_[j,i],P_[j,i+1],P_[j+1,i+1],P_[j+1,i]]); n=np.array([N_[j,i],N_[j,i+1],N_[j+1,i+1],N_[j+1,i]]); sl=n[:,2].min(); sn=np.clip((n[:,2]-.40)/.22+.55*np.array([nz(p[0]*.5,p[1]*.5+p[2]*.6,sg) for p in q]),0,1); m=mat; sn=sn*sn*(3-2*sn); c=np.array([np.array((.30,.33,.40))*(1-v)+np.array(col)*v for v in sn]); s=3.4 if m!='stone2' else 2.6; uv=(q[:,:2] if sl>.45 else np.stack([q[:,0]+q[:,1],q[:,2]],1))/s; raw(m,q,uv,n,c,sg)
def rock(x,y,z,r,s=0):
    n,m=22,11; SG_=1000+len(P.get('stone2',[]))
    def pt(i,j):
        a,b=2*pi*(i%n)/n,pi*max(j,.02)/m*.62; d=1+.30*sin(a*2+s)*sin(b*2+s*2)+.13*sin(a*5+s*3)*sin(b*6+s)+.05*sin(a*11+b*9+s); return np.array([x+r*d*cos(a)*sin(b),y+r*d*sin(a)*sin(b)*.85,z+r*.72*d*cos(b)*(1+.12*sin(a*3+s))])
    g=[[pt(i,j) for i in range(n)] for j in range(m+1)]; 
    def nm(i,j): a=g[j][(i+1)%n]-g[j][i-1]; b=g[min(m,j+1)][i%n]-g[max(0,j-1)][i%n]; q=np.cross(b,a); q=q/(np.linalg.norm(q)+1e-9); return q if j else np.array([0,0,1.])
    nn=[[nm(i%n,j) for i in range(n)] for j in range(m+1)]
    for j in range(m):
        for i in range(n):
            k=(i+1)%n; q=np.array([g[j][i],g[j+1][i],g[j+1][k],g[j][k]]); q[3]+=1e-4; N=np.array([nn[j][i],nn[j+1][i],nn[j+1][k],nn[j][k]]); w=np.clip((N[:,2]-.42)/.25,0,1); up=w.mean()>.5; t=np.array([np.array(SN)*(.80+.20*v) for v in w]) if up else np.array([np.array(ROCK)*(1+.9*v) for v in w]); w=w*w*(3-2*w); t=np.array([np.array((.42,.45,.53))*(1-v)+np.array(SN)*v for v in w]); raw('plas2',q,np.stack([q[:,0]+q[:,1]*.6,q[:,2]+q[:,1]*.3],1)/2.4,N,t,SG_)
def cap(x0,x1,y0,y1,z,h=.16): # snow lying on something
    c=np.array([(x0+x1)/2,(y0+y1)/2,0]); a=[(x0-.03,y0-.03,z),(x1+.03,y0-.03,z),(x1+.03,y1+.03,z),(x0-.03,y1+.03,z)]; k=.72; b=[(c[0]+(p[0]-c[0])*k,c[1]+(p[1]-c[1])*k,z+h) for p in a]; quad('plas2',*b,SN)
    for i in range(4): quad('plas2',a[i],a[(i+1)%4],b[(i+1)%4],b[i],SN)
# ------------------------------------------------------------------ A: the causeway, x -4..4, y 0..112, forty metres of nothing on each side
def ridge(x,y):
    a=abs(x)-4.4; 
    if a<0: return -.35
    return -.35-min(60,a*2.6+a*a*.10)+1.6*nz(x*.35,y*.35)*min(1,a/3)
terrain('plas2',-46,46,-20,128,2.0,ridge,SN,901)
def fr(x,y): v=.5+.9*nz(x*.45,y*.33,5)+.35*nz(x*1.3,y*1.1,2)+(abs(x)-2.2)*.34; return min(1,max(0,v-.42))
for j in range(112):
    for i in range(8):
        x=-4+i*1.; y=j*1.; c=np.array([(x,y),(x+1,y),(x+1,y+1),(x,y+1)]); w=[fr(*q) for q in c]; quad('stone2',*[(q[0],q[1],0) for q in c],np.array([np.array((.72,.77,.86))*(1-v)+np.array(SN)*v for v in w]),uv=c/2.3)
for sd in(-1,1):
    f=F(sd*4.0,0,90) if sd<0 else F(sd*4.0,112,-90)
    for k in range(28):
        if R.random()<.62: u=k*4.; f.box('stone',u,u+3.4,-.9,.42+.1*R.random(),-.32,.12,'',PALE,bev=.05,st=2); 
    dh=lambda y:max(.05,.20+.16*nz(sd*3,y*.45,2)); dw=lambda y:1.15+.6*nz(y*.3,sd,3)
    for j in range(112):
        y=j*1.
        for k in range(6):
            pf=lambda u,y:(sd*(4.25-dw(y)*u),y,dh(y)*(1-u)**1.7+.012); u,v=k/6,(k+1)/6; a=[pf(u,y),pf(u,y+1),pf(v,y+1),pf(v,y)]; a=a if sd>0 else a[::-1]; quad('plas2',*a,SN,sg=903)
SHEL=[]
for k,(x,y) in enumerate([(-2.4,18),(2.3,31),(-2.2,44),(2.4,58),(-2.4,71),(2.2,85)]): # standing stones to hide behind
    f=F(x-.85,y-.45,0); h=2.5+.5*(k%2); f.box('stone',0,1.7,0,h,-.9,0,'d',PALE,bev=.12,st=2); f.box('stone',.12,1.58,h,h+.25,-.8,-.1,'',PALE,bev=.1); cap(x-.75,x+.75,y-.38,y+.38,h+.25,.2); col_box(x-.85,y-.45,x+.85,y+.45); SHEL.append((x,y)); lantern((x+(1.15 if x<0 else -1.15),y-.2,1.75),1.05,(1,.62,.28),60); tube('brass',[(x+(.8 if x<0 else -.8),y-.2,2.45),(x+(1.15 if x<0 else -1.15),y-.2,2.42)],.03,6,BR)
for y in(8,50,98): # broken arches over the road
    for sd in(-1,1): f=F(sd*3.5-.5,y-.5,0); f.box('stone',0,1.,-.4,4.2,-1.,0,'d',PALE,bev=.08,st=2); col_box(sd*3.5-.5,y-.5,sd*3.5+.5,y+.5)
    pt=lambda a,r,dy:np.array([-(r)*cos(a),y+dy,4.2+(r)*sin(a)*.8]); L_=9 if y!=50 else 5
    for i in range(L_):
        a,b=pi*i/9,pi*(i+1)/9
        for r,n_ in((3.0,-1),(3.95,1)): q=[pt(a,r,-.45),pt(a,r,.45),pt(b,r,.45),pt(b,r,-.45)]; q=q if n_>0 else q[::-1]; quad('stone',*q,PALE)
        for dy in(-.45,.45): q=[pt(a,3.0,dy),pt(b,3.0,dy),pt(b,3.95,dy),pt(a,3.95,dy)]; q=q if dy<0 else q[::-1]; quad('stone',*q,PALE)
        quad('plas2',pt(a,3.97,-.5),pt(a,3.97,.5),pt(b,3.99,.5),pt(b,3.99,-.5),SN) if 2<i<7 else 0
for x in(-22,24,-34,36): # far teeth of rock
    for y in range(-10,130,17): rock(x+4*nz(y,x),y+3*nz(x,y),-22+8*nz(y*.2,x*.1),9+4*R.random(),y)
for sd in(-1,1): col_box(sd*4.15-(8 if sd<0 else 0),-6,sd*4.15+(0 if sd<0 else 8),116)
col_box(-6,-6,6,.6)
# the gate of the school
f=F(-14,113,0); f.box('stone2',0,28,-20,17,-6,0,'',(.60,.62,.70),bev=0,st=3)
for u in(1,6,20,25): f.box('stone',u,u+2,-3,18.5,0,1.1,'b',PALE,bev=.1,st=2.4); cap(u-14,u-12,111.9,113,18.5,.4)
f.box('stone',9.6,18.4,0,7.6,0,.5,'b',PALE,bev=.1,st=2); f.box('dwood',11,17,0,6.2,.5,.62,'b',DW,bev=.02,st=2)
for u in(11.2,12.6,14.1,15.6): f.box('iron',u,u+.12,.2,6.0,.62,.68,'b',(.3,.3,.33))
for z in(1.4,3.4,5.3): f.box('iron',11,17,z,z+.14,.62,.69,'b',(.3,.3,.33))
for u in(4.4,23.6): f.q('glow',u-.6,3.2,u+.6,9.5,.02,(1,.66,.30),2); AREA.append((np.array([u-14,112.7,6.4]),np.array([0,-1,0.]),1.4,6,(1,.62,.30),160))
for x in(-2.6,2.6): lantern((x,111.4,3.2),1.6,(1,.62,.30),120)
# ------------------------------------------------------------------ B: the nave, x 100..132, y 0..90
X0,X1,Y0,Y1=100,132,0,90
ground(X0-1,X1+1,Y0-1,Y1+1,1.5,'gfloor')
vault(108.5,123.5,-1,91,12.6,6.4,'plas2',(.66,.66,.74),20,7.5)
for sd,x in((-1,X0),(1,X1)):
    f=F(x,Y0,90) if sd<0 else F(x,Y1,-90); f.q('plas2',0,0,90,12.6,0,(.60,.60,.68),3)
    for k in range(12):
        u=3.75+k*7.5; f.box('conc',u-3.95,u-3.55,0,12.6,0,.5,'b',PALE,bev=.06); c=[(.45,.70,1.5),(1.2,.62,.32),(.42,1.15,.85)][k%3]
        f.q('glow',u-1.0,3.0,u+1.0,8.6,.03,c,2)
        for v_ in np.arange(3.0,8.7,.8): f.box('iron',u-1.0,u+1.0,v_-.03,v_+.03,.02,.07,'b',(.1,.1,.11))
        for w_ in(-1.0,-.33,.33,1.0): f.box('iron',u+w_-.035,u+w_+.035,3.0,8.6,.02,.08,'b',(.1,.1,.11))
        f.box('conc',u-1.25,u+1.25,2.7,3.0,0,.25,'b',PALE,bev=.05); p=f.p(u,5.6,.4); n=f.p(u,5.6,1)-f.p(u,5.6,0); AREA.append((np.array(p),np.array(n),2.,5.4,tuple(min(1,q) for q in c),70))
    quad('plas2',*( [(X0,-1,12.6),(108.5,-1,12.6),(108.5,91,12.6),(X0,91,12.6)] if sd<0 else [(123.5,-1,12.6),(X1,-1,12.6),(X1,91,12.6),(123.5,91,12.6)])[::-1],(.5,.5,.58))
for k in range(12):
    for x in(108.5,123.5): column(x,3.75+k*7.5+3.75,12.6+1.4-.0,.72) if k<11 else 0
for f in(F(X0,Y1,0),F(X1,Y0,180)): f.q('plas2',0,0,32,20,0,(.56,.56,.64),3)
for k in range(9): # pews pushed aside, a clear aisle
    for x in(110.2,117.6): 
        y=12+k*6.4; f=F(x,y,0); f.box('dwood',0,4.4,.42,.50,-.5,0,'',DW,bev=.02,st=2); f.box('dwood',0,4.4,.5,1.05,-.06,0,'',DW,bev=.02,st=2); 
        for u in(.0,2.1,4.3): f.box('dwood',u,u+.10,0,.95,-.5,0,'d',DW)
        col_box(x,y-.0,x+4.4,y+.5)
for x in(112.4,119.6):
    for y in range(6,80,8):
        for q in range(5): c=np.array([x-.0+.16*cos(q*1.25)-.9 if x<116 else x+.9+.16*cos(q*1.25),y+.16*sin(q*1.25),0.]); h=.10+.05*((q*7+y)%5); lathe('plas2',c,[(.035,0),(.035,h),(0,h)],8,(1.5,1.4,1.2)); lathe('glow',c+[0,0,h],[(0,0),(.013,.02),(.006,.05),(0,.07)],8,(1,.68,.32))
        LAMP.append((np.array([x-.9 if x<116 else x+.9,y,.55]),(1,.60,.28),16,.2))
f=F(109,82,0); f.box('conc',0,14,0,.18,-9,0,'d',PALE,bev=.03,st=2); f.box('conc',.6,13.4,.18,.36,-9,-.6,'d',PALE,bev=.03,st=2) # the organ's step
AREA.append((np.array([116,80,17.]),np.array([0,0,-1.]),6,10,(.55,.72,1),420)); LAMP.append((np.array([113.5,81.5,2.4]),(1,.62,.3),90,.2)); LAMP.append((np.array([118.5,81.5,2.4]),(1,.62,.3),90,.2))
f=F(110.4,85.4,0) # the organ: five towers of pipes in a dark wooden case
f.box('dwood',0,11.2,.36,3.0,-2.0,0,'b',DW,bev=.04,st=2); f.box('dwood',-.15,11.35,3.0,3.25,-2.1,.1,'b',DW,bev=.05,st=2); f.box('conc',-.2,11.4,.36,.62,-2.0,.12,'b',PALE,bev=.03)
for k in range(8): f.box('dwood',.35+k*1.36,1.35+k*1.36,.9,2.7,0,.05,'b',(.80,.62,.52),bev=.03,st=1.4)
for u0,u1,h,r in((.2,1.9,6.6,.17),(2.1,3.9,4.6,.12),(4.1,7.1,8.4,.20),(7.3,9.1,4.6,.12),(9.3,11.,6.6,.17)):
    n=int((u1-u0)/(r*2.12)); 
    for i in range(n):
        u=u0+(i+.5)*(u1-u0)/n; q=abs((i+.5)/n-.5)*2; hh=h*(1-.30*q) if h>5 else h*(.72+.28*q); w=-.45+.32*(1-q*q)*(1 if h>5 else .3); c=f.p(u,3.25,w); t=(1.05,.86,.56) if h>5 else (.92,.90,.86)
        lathe('brass',c,[(r*.28,0),(r*.92,.62),(r*.92,hh),(r*.98,hh+.02),(r*.98,hh+.07),(r*.80,hh+.07)],14,t); p=f.p(u,3.25+.80,w+r*.90); g_=F(p[0]-r*.42,p[1]-.0,0); f.box('iron',u-r*.45,u+r*.45,3.97,4.12,w+r*.86,w+r*.97,'b',(.05,.05,.05))
    f.box('dwood',u0-.12,u0+.0,3.25,3.25+h*.98,-1.0,-.1,'b',DW,bev=.03,st=2); f.box('dwood',u1,u1+.12,3.25,3.25+h*.98,-1.0,-.1,'b',DW,bev=.03,st=2); f.box('brass',u0-.16,u1+.16,3.25+h*1.04,3.25+h*1.10,-1.05,.02,'b',GOLD,bev=.03)
f.box('dwood',4.5,6.7,.36,1.35,.0,.95,'b',DW,bev=.03,st=2); f.box('dwood',4.4,6.8,1.35,1.42,-.0,1.0,'b',DW,bev=.02,st=2)
for r_ in range(3): 
    f.box('plas2',4.75,6.45,1.44+r_*.11,1.49+r_*.11,.62-r_*.26,.90-r_*.26,'b',(1.7,1.65,1.5),bev=.01)
    for k in range(20): f.box('iron',4.80+k*.083,4.835+k*.083,1.49+r_*.11,1.515+r_*.11,.60-r_*.26,.76-r_*.26,'b',(.05,.05,.05)) if k%7 not in(2,6) else 0
for u in(4.5,6.7): lantern(f.p(u,1.75,.6),.7,(1,.66,.32),40)
f.box('dwood',4.9,6.3,.80,.87,1.35,1.75,'',DW,bev=.02,st=2)
for u in(4.95,6.17): f.box('dwood',u,u+.08,.36,.80,1.4,1.7,'',DW)
for a in((X0-3,-3,X1+3,.4),(X0-3,Y1-6.6,X1+3,Y1+3),(X0-3,-3,X0+.4,Y1+3),(X1-.4,-3,X1+3,Y1+3)): col_box(*a)
# ------------------------------------------------------------------ C: the lake, x 200..248, y 0..48 (the ice itself is made in the game)
def bank(x,y):
    d=max(200-x,x-248,0-y,y-48); 
    return -1.2 if d<-1.5 else -1.2+min(40,max(0,(d+1.5))*.55+max(0,d-3)**1.55*.24)+1.1*nz(x*.4,y*.4)*min(1,max(0,d+1.5)/3)
terrain('plas2',168,280,-32,80,1.5,bank,SN,905)
quad('water',(196,-4,0),(252,-4,0),(252,52,0),(196,52,0))
for k in range(26):
    a=2*pi*k/26; r=27+3*nz(k,1); x,y=224+r*cos(a)*1.0,24+r*sin(a); rock(x,y,-.2,1.3+1.4*R.random(),k)
for k in range(10):
    a=2*pi*(k+.5)/10; x,y=224+25.6*cos(a),24+25.6*sin(a); lathe('stone',(x,y,-1),[(.4,0),(.34,2.6),(.44,2.7),(.44,2.9),(0,2.9)],14,PALE); lantern((x,y,2.0),1.7,(1,.60,.28) if k%2 else (.45,.75,1.),130)
for a in((190,-12,250,-.2),(190,48.2,258,60),(188,-10,199.8,58),(248.2,-10,260,58)): col_box(*a)
# ------------------------------------------------------------------ D: the white slope, four equal lengths of 30 m, x 288..312
def trough(x,y): x=x-300; y=y%30; a=max(0,abs(x)-8.2); return -.02+.10*nz(x*.7,sin(2*pi*y/30)*2)*min(1,abs(x)/8)+a*.55+a*a*.07+ (1.0*nz(x*.6,cos(2*pi*y/30)*1.5+sin(2*pi*y/30)*2)*min(1,a/3))
terrain('plas2',276,324,0,120,1.5,trough,SN,907)
for p in range(4):
    R.seed(77)
    for k in range(5):
        for sd in(-1,1): y=p*30+3+k*6; x=300+sd*(12.5+3*R.random()); rock(x,y+2*R.random(),trough(x,y)-.3,1.2+1.6*R.random(),k*3+sd)
    for sd in(-1,1):
        x,y=300+sd*10.4,p*30+(8 if sd<0 else 23); lathe('stone',(x,y,0),[(.3,0),(.26,3.),(.36,3.1),(.36,3.3),(0,3.3)],12,PALE); lantern((x,y,3.3),1.5,(1,.60,.28) if sd<0 else (.45,.75,1),150)
json.dump(SHEL,open('/home/claude/rain/w/shel5.json','w'))
for m,l in kitr.P.items():
    for i,a in enumerate(l):
        if np.shape(a[2])!=(3,): continue
        q=np.array(a[0],float); n=np.array(a[2],float); fn=np.cross(q[2]-q[0],q[3]-q[1]); a=list(a)
        if fn@n<0: a[0]=q[::-1]; a[1]=np.array(a[1])[::-1]
        a[2]=np.tile(n,(4,1)); l[i]=tuple(a)
print('verts',sum(len(l) for l in kitr.P.values())*4,{k:len(v) for k,v in kitr.P.items()},'lamps',len(LAMP),'areas',len(AREA))

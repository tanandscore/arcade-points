# every building of the wider valley, built once in full detail and once light for far away
import sys,time; sys.path.insert(0,'/home/claude/dwtown')
import kit
_box=kit.box
def shingles2(M,m,x0,x1,ya,za,yb,zb):
    kit.box=lambda m,M,c,s,axis=0,skip='',j=0,rot=None,col=None,scale=2.:_box(m,M,c,s,axis,('-z' if yb>ya else '+z')+' +x -x '+('+y' if yb>ya else '-y'),j,rot,col,scale)
    _sh(M,m,x0,x1,ya,za,yb,zb); kit.box=_box
_sh=kit.shingles; kit.shingles=shingles2
import places, town, ground, bpy, numpy as np, math, json, gzip, random
from places import *
from mathutils import Vector
MODS=(kit,town,places,sys.modules[__name__]); I=Matrix()
FULL={k:getattr(kit,k) for k in('clap','vert','shingles','window','door','post','brace','rail','brackets','planks','cyl','barrel','crate','sack','brickwall')}
def fl(M,m,x0,x1,z0,z1,ops,lim,horiz):
    zs=sorted({z0,z1,*[min(max(o[2],z0),z1) for o in ops],*[min(max(o[3],z0),z1) for o in ops]}); zs=[z for z in zs if z0<=z<=z1]
    for a,b in zip(zs,zs[1:]):
        if b-a<.02: continue
        for p,q in kit.cuts(x0,x1,[(o[0],o[1]) for o in ops if o[2]<=a+.001 and o[3]>=b-.001]):
            n=max(1,math.ceil((b-a)/1.6)) if horiz else 1
            for i in range(n):
                u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n; g=min(1,.7+(u-z0)*.2) if horiz else .95
                pts=[M@Vector((p,-.012,u)),M@Vector((q,-.012,u)),M@Vector((q,-.012,v)),M@Vector((p,-.012,v))]
                uv=[(u/2,p/2),(u/2,q/2),(v/2,q/2),(v/2,p/2)] if horiz else [(p/2,u/2),(q/2,u/2),(q/2,v/2),(p/2,v/2)]
                if M.to_3x3().determinant()<0: pts=pts[::-1]; uv=uv[::-1]
                kit.quad(m,pts,uv,(g,g,g))
def clapL(M,m,x0,x1,z0,z1,ops=(),lim=None,h=.17,back=''):
    if lim:
        z=z0; zz=[z0]
        while z<z1-.02: z=min(z1,z+.6); zz.append(z)
        for a,b in zip(zz,zz[1:]): p,q=lim((a+b)/2); fl(M,m,p,q,a,b,[(o[0],o[1],max(o[2],a),min(o[3],b)) for o in ops if o[2]<b and o[3]>a],None,True)
    else: fl(M,m,x0,x1,z0,z1,list(ops),None,True)
def vertL(M,m,x0,x1,z0,z1,ops=(),lim=None,w=.22):
    if lim:
        n=max(2,math.ceil((x1-x0)/1.2))
        for i in range(n):
            a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; t=(lim(a+1e-3)+lim(b-1e-3))/2; fl(M,m,a,b,z0,t,[(max(o[0],a),min(o[1],b),o[2],o[3]) for o in ops if o[0]<b-.02 and o[1]>a+.02],None,False)
    else: fl(M,m,x0,x1,z0,z1,list(ops),None,False)
def shinL(M,m,x0,x1,ya,za,yb,zb):
    L=math.hypot(yb-ya,zb-za); n=max(1,round((x1-x0)/2.5))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; p=[M@Vector((a,ya,za+.05)),M@Vector((b,ya,za+.05)),M@Vector((b,yb,zb+.05)),M@Vector((a,yb,zb+.05))]; uv=[(0,a/2),(0,b/2),(L/2,b/2),(L/2,a/2)]
        w=(p[1]-p[0]).cross(p[2]-p[1]); 
        if w.z<0: p=p[::-1]; uv=uv[::-1]
        g=kit.rnd.uniform(.72,.9); kit.quad(m,p,uv,(g,g,g))
def winL(M,o,trim,arch=False,shutter=None,lit=False,curtain=True,back=True):
    x0,x1,z0,z1=o; w=x1-x0; cx=(x0+x1)/2; h=z1-z0
    for x in(x0-.05,x1+.05): _box(trim,M,(x,-.05,z0+h/2),(.13,.07,h),2,'+y -z +z')
    _box(trim,M,(cx,-.07,z1+.1),(w+.34,.12,.2),0,'+y'); _box(trim,M,(cx,-.08,z0-.03),(w+.3,.16,.07),0,'+y'); _box(trim,M,(cx,.03,z0+h/2),(w,.05,.07),0,'+y'); _box(trim,M,(cx,.03,z0+h/2),(.04,.04,h),2,'+y')
    kit.panel('lit' if lit else 'inside',M,x0,x1,.06,z0,z1)
def doorL(M,o,trim,mat,glass=True,double=False):
    x0,x1,z0,z1=o; cx=(x0+x1)/2; _box(mat,M,(cx,.05,(z0+z1)/2),(x1-x0,.05,z1-z0),2,'+y'); _box(trim,M,(cx,-.06,z1+.12),(x1-x0+.34,.12,.24),0,'+y')
    for x in(x0-.05,x1+.05): _box(trim,M,(x,-.05,(z0+z1)/2),(.14,.08,z1-z0),2,'+y')
def cylL(m,M,c,r0,r1,h,n=12,caps=True,col=None,axis='z'):
    if max(r0,r1)<.035: return
    FULL['cyl'](m,M,c,r0,r1,h,5 if max(r0,r1)<.5 else 10,caps and max(r0,r1)>.2,col,axis)
LITE=dict(clap=clapL,vert=vertL,shingles=shinL,window=winL,door=doorL,post=lambda M,m,x,y,z0,z1,w=.14:_box(m,M,(x,y,(z0+z1)/2),(w,w,z1-z0),2,'-z +z'),brace=lambda *a:None,rail=lambda M,m,x0,x1,y,z,h=.95,bal=True:[_box(m,M,((x0+x1)/2,y,z+q),(x1-x0,.06,.07),0) for q in(h,.5,.12)],brackets=lambda *a:None,planks=lambda M,m,x0,x1,y0,y1,z,w=.19,th=.045,along='y',a=.18:_box(m,M,((x0+x1)/2,(y0+y1)/2,z-th/2),(x1-x0,y1-y0,th),1 if along=='y' else 0),cyl=cylL,barrel=lambda M,x,y,z=0,r=.3,h=.88:FULL['cyl']('wood',M,(x,y,z),r*.92,r*.92,h,7),crate=lambda M,x,y,z,s=.6,a=0:_box('wood',M@T_((x,y,z+s/2))@R_(a,4,'Z'),(0,0,0),(s,s,s),0),sack=lambda M,x,y,z,a=0,s=1.:_box('burlap',M@T_((x,y,z))@R_(a,4,'Z'),(0,0,.12),(.62,.36,.24),0),brickwall=lambda M,x0,x1,z0,z1,ops=(),lim=None:fl(M,'brick',x0,x1,z0,z1,list(ops),None,False))
def mode(l):
    for k in FULL:
        f=LITE[k] if l else FULL[k]
        for m in MODS:
            if k in m.__dict__: setattr(m,k,f)
def F(w,d,st,top,paint,trim,sg,kind='flat',porch_='shed',sm='wood',win='std',cl=(),**k):
    def f(): bld(I,0,w,d,st,top,paint,trim,sg,kind,porch_,sm,win,**k); clutter(I,w,cl); lantern(LAMPS[-1])
    return f
def H(w,d,h,paint,trim,rise=1.6,wall='clap',pd_=2.2,roof='woodgrey',ch=1,cl=()):
    def f():
        q=w*.32; ops=[(-.5,.5,.37,2.55),(-q-.45,-q+.45,1.1,2.6),(q-.45,q+.45,1.1,2.6)]; gable(I,w,d,h,paint,trim,ops,[(-q-.4,-q+.4,1.1,2.5),(q-.4,q+.4,1.1,2.5)],rise,roof,wall); door(I,ops[0],trim,'pbrown')
        if pd_: porch(I,w,2.75,trim,pd_)
        else: box('wood',I,(0,-.35,.17),(1.5,.6,.08),0); box('wood',I,(0,-.2,.32),(1.3,.35,.08),0)
        if ch: chimney(I,w*.3,d*.6,h+rise*.9+.7)
        clutter(I,w,cl)
    return f
def chapel():
    w,d,h=6.2,10.5,4.0; L=lambda z:(-w/2,w/2) if z<h else (-(w/2)*(1-(z-h)/2.6),(w/2)*(1-(z-h)/2.6)); o=[(-.65,.65,.2,2.8),(-2.4,-1.6,1.3,3.4),(1.6,2.4,1.3,3.4)]
    clap(I,'pwhite',-w/2,w/2,.1,h+2.55,o,L); door(I,o[0],'pwhite','pbrown',False,True); [window(I,q,'pwhite',curtain=False) for q in o[1:]]; box('wood',I,(0,-.5,.1),(2.4,1.0,.18),0)
    for s in(-1,1):
        X=side(I,s,w,d); so=[(x,x+.8,1.3,3.4) for x in(1.6,4.8,8)]; clap(X,'pwhite',0,d,.1,h,so); [window(X,q,'pwhite',curtain=False) for q in so]; R=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))); shingles(R,'woodgrey',-.35,d+.3,s*(w/2+.35),h-.28,0,h+2.65); box('pwhite',I,(s*w/4,-.15,h+1.3),(math.hypot(w/2,2.6)+.2,.1,.22),0,rot=('Y',s*math.atan2(2.6,w/2)))
    B_=Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))); vert(B_,'pwhite',-w/2,w/2,.1,h,(),lambda x:h+2.6*(1-abs(x)/(w/2)))
    T=T_((0,1.5,0))
    for f in range(4):
        X=T@R_(f*math.pi/2,4,'Z')@T_((0,-.9,0)); clap(X,'pwhite',-.9,.9,5.2,8.6,[(-.4,.4,6.7,8.1)]); panel('inside',X,-.45,.45,.4,6.6,8.2)
        for i in range(8): z0=8.6+i*.36; r0=1.1*(1-i/8); r1=1.1*(1-(i+1)/8); kit.quad('woodgrey',[X@Vector(q) for q in((-r0,.9-r0,z0),(r0,.9-r0,z0),(r1,.9-r1,z0+.36),(-r1,.9-r1,z0+.36))],[(0,i*.12),(r0*.6,i*.12),(r0*.6,i*.12+.12),(0,i*.12+.12)],tint(.25))
    box('wood',T,(0,0,11.9),(.08,.08,1.4),2); box('wood',T,(0,0,12.1),(.7,.08,.08),0)
def barn():
    w,d=11,10.; o=[(-1.8,1.8,0,3.3)]; L=lambda x:4.2+2.9*(1-abs(x)/(w/2)); vert(I,'pred',-w/2,w/2,0,7.1,o,L); Bk=Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))); vert(Bk,'pred',-w/2,w/2,0,7.1,(),L)
    for s in(-1,1):
        X=side(I,s,w,d); q=[(2.6,3.5,1.5,2.5),(6.5,7.4,1.5,2.5)]; vert(X,'pred',0,d,0,4.2,q); [window(X,k,'pwhite',curtain=False) for k in q]; R=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))); shingles(R,'woodgrey',-.5,d+.5,s*(w/2+.45),4.0,0,7.2)
        p=[Vector((s*(w/2+.45),-.5,3.93)),Vector((s*(w/2+.45),d+.5,3.93)),Vector((0,d+.5,7.12)),Vector((0,-.5,7.12))]; kit.quad('wooddark',p if s<0 else p[::-1],[(0,0),(4,0),(4,2),(0,2)],(.5,.5,.5)); box('pwhite',I,(s*2.8,-.1,5.65),(math.hypot(5.6,2.95),.1,.24),0,rot=('Y',s*math.atan2(2.9,w/2)))
        D=T_((s*3.0,-.12,0)); [box('pred',D,((k-2.5)*.36,0,1.65),(.34,.05,3.2),2) for k in range(6)]; [box('pwhite',D,(0,-.05,z),(2.1,.05,.18),0) for z in(.35,1.65,3.)]; box('pwhite',D,(0,-.05,1.0),(2.4,.045,.16),0,rot=('Y',.52))
        box('pwhite',I,(s*(w/2-.05),-.05,2.1),(.2,.12,4.2),2)
    box('pwhite',I,(0,-.1,3.4),(4.0,.12,.22),0); box('inside',I,(0,.2,5.3),(1.2,.1,1.2),0); box('pwhite',I,(0,.0,6.),(1.6,.16,.14),0); panel('inside',I,-1.8,1.8,1.2,0,3.3)
def shed(): gable(I,5,3.4,2.4,'woodgrey','wood',[(-.6,.6,.12,2.1)],[],1.0,'woodgrey','vert',.3,.08); door(I,(-.6,.6,.12,2.1),'wood','wooddark'); barrel(I,-1.6,-.5); crate(I,1.7,-.5,0,.6)
def outh(): 
    vert(I,'woodgrey',-.6,.6,0,2.3,[(-.4,.4,.05,1.95)]); door(I,(-.4,.4,.05,1.95),'wood','wooddark',False)
    for s in(-1,1): vert(side(I,s,1.2,1.2),'woodgrey',0,1.2,0,2.3)
    vert(Matrix(((-1,0,0,0),(0,-1,0,1.2),(0,0,1,0),(0,0,0,1))),'woodgrey',-.6,.6,0,2.0); shingles(I,'woodgrey',-.75,.75,-.25,2.45,1.4,2.05)
def windp():
    for a in range(4):
        X=R_(a*math.pi/2,4,'Z'); d=Vector((1.15,1.15,0)); e=Vector((.16,.16,8.6)); v=e-d; cyl('wood',X@T_(d)@v.to_track_quat('Z','Y').to_matrix().to_4x4(),(0,0,-.2),.075,.06,v.length+.2,8)
        for z in(1.6,3.6,5.6): r=1.15-(1.0*z/8.6); box('wood',X,(0,r,z),(2*r,.05,.09),0); box('wood',X,(0,r,z+.95),(2.5*r,.035,.06),0,rot=('Y',.75))
    V=T_((0,0,8.7))@R_(-.7,4,'Z'); FULL['cyl']('iron',V,(0,-.5,0),.09,.09,.18,8,axis='y')
    for k in range(16): Q=V@T_((0,-.6,0))@R_(k*math.tau/16,4,'Y'); box('iron',Q,(0,0,.78),(.22,.012,.95),2,rot=('Z',.5),col=(1.7,1.7,1.7))
    box('iron',V,(0,.7,0),(.03,1.5,.04),1); box('pred',V,(0,1.6,0),(.03,.8,.6),1)
    clutter(T_((2.6,.3,0)),0,[('t',0,0)])
def well():
    for i in range(14): X=R_(i*math.tau/14,4,'Z'); box('brick',X,(0,.82,.4),(.40,.26,.9),0)
    for s in(-1,1): box('wood',I,(s*1.0,0,1.15),(.12,.12,2.4),2)
    cyl('wood',I,(-1,0,1.75),.08,.08,2.,8,axis='x'); [shingles(I,'woodgrey',-1.3,1.3,s*.85,2.1,0,2.7) for s in(-1,1)]; panel2=[Vector((q*math.cos(a)*.68,q*math.sin(a)*.68,.35)) for q in(1,) for a in[i*math.tau/10 for i in range(10)]]; kit.quad('inside',panel2,[(0,0)]*10)
def hay():
    for k,(x,y,z,a) in enumerate([(-.6,0,0,.05),(.6,.1,0,-.1),(0,.75,0,.02),(-.1,.1,.45,1.5),(.5,.6,.45,.3)]): X=T_((x,y,z))@R_(a,4,'Z'); box('burlap',X,(0,0,.23),(1.05,.5,.45),0,j=.02,col=(1.25,1.15,.75)); [box('rope',X,(q,0,.23),(.03,.52,.47),1) for q in(-.3,.3)]
def wood_(): 
    for r in range(5):
        for k in range(9-r%2): cyl('wood',I,(-1.6+(.0),-.2+0*r,.0),.0,.0,.0) if 0 else FULL['cyl']('wood',T_((-1.5+k*.36+(r%2)*.18,0,.16+r*.27)),(0,-.5,0),.155,.15,1.0,7,True,axis='y')
    for s in(-1,1): box('wood',I,(s*1.8,0,.7),(.1,.1,1.5),2)
def logs():
    k=0
    for r in range(4):
        for i in range(6-r): FULL['cyl']('wood',T_((0,-1.7+i*.66+r*.33,.32+r*.56)),(-3.6,0,0),.32,.27,7.2,9 if 1 else 6,True,kit.tint(.15),axis='x')
    for x in(-2.4,2.4): box('wooddark',I,(x,0,.05),(.2,4.6,.14),1)
def tentp(): tent(I,2.8,3.6,2.1)
def fence_():
    L=4.8
    for q in(0,L/2): FULL['cyl']('wood',T_((-L/2+q,0,-.35)),(0,0,0),.08,.07,1.75,8)
    for q in(0,1):
        for z in(.45,.85,1.25): FULL['cyl']('wood',T_((-L/2+q*L/2-.1,.07*(1 if q else -1),z)),(0,0,0),.045,.04,L/2+.2,6,axis='x')
def palis(X,x0,x1,h=3.4):
    x=x0
    while x<x1-.05: r=kit.rnd.uniform(.13,.17); hh=h+kit.rnd.uniform(-.1,.12); FULL['cyl']('wood',X,(x+r,0,-.3),r,r*.95,hh+.3,7,False); FULL['cyl']('wood',X,(x+r,0,hh),r*.95,.02,.35,7,False); x+=2*r*.98
def wall(): palis(I,-4,4); [box('wood',I,(0,.2,z),(8,.12,.2),0) for z in(1.,2.4)]; planks(I,'woodgrey',-4,4,.25,1.35,2.15); [box('wood',I,(x,1.2,1.05),(.14,.14,2.1),2) for x in(-3.4,0,3.4)]
def tower():
    for f in range(4): X=R_(f*math.pi/2,4,'Z')@T_((0,-2.,0)); palis(X,-2,2,3.0); vert(X,'wood',-2.1,2.1,3.0,5.4,[(-.6,.6,3.9,4.5)]); box('wood',X,(0,-.05,5.45),(4.5,.2,.16),0); shingles(X@T_((0,0,0)),'woodgrey',-2.4,2.4,-.5,5.45,1.0,6.6); shingles(X,'woodgrey',-1.2,1.2,1.0,6.6,2.0,7.4)
def gate():
    for s in(-1,1): box('wood',I,(s*3.6,0,2.4),(.5,.5,5.0),2); palis(T_((0,0,0)),s*4.0 if s>0 else -8,8 if s>0 else -4.0); X=T_((s*3.35,.2,0))@R_(s*1.35 if s>0 else math.pi-1.35,4,'Z'); vert(X,'wood',0 if s>0 else 0,3.2,.15,3.1); [box('wooddark',X,(1.6,-.05,z),(3.2,.06,.22),0) for z in(.7,2.5)]
    box('wood',I,(0,0,4.7),(8.2,.42,.45),0); sign(I,4,0,4.05,3.4,-.12,.6) if 0 else None
def bar_(): # long bunkhouse
    ops=[(-.5,.5,.27,2.5)]+[(x-.45,x+.45,1.1,2.5) for x in(-5.4,-3.4,3.4,5.4)]; gable(I,13,5.4,3.0,'wood','woodgrey',ops,[(x-.45,x+.45,1.1,2.4) for x in(-4,0,4)],1.7,'woodgrey','vert'); door(I,ops[0],'woodgrey','wooddark'); porch(I,13,2.6,'wood',2.2,.28); chimney(I,4,2.7,5.6); clutter(I,13,[('n',-3.4,-.5),('b',2,-.5),('cc',5.5,-.7)])
def adobe(k):
    def f():
        w,d,h=[(7,5,3.1),(9,5.5,3.3),(5.6,5.6,4.6)][k]; O=[(-.55,.55,.02,2.2),(w*.3-.4,w*.3+.4,1.1,2.1)]+([(-w*.3-.4,-w*.3+.4,1.1,2.1)] if k!=2 else [(-.4,.4,3.1,3.9)])
        def aw(X,x0,x1,o): 
            zs=sorted({0,h+.5,*[q[2] for q in o],*[q[3] for q in o]})
            for a,b in zip(zs,zs[1:]):
                for p,q in kit.cuts(x0,x1,[(r[0],r[1]) for r in o if r[2]<=a+.001 and r[3]>=b-.001]):
                    n=max(1,math.ceil((q-p)/.8)); m=max(1,math.ceil((b-a)/.8))
                    for i in range(n):
                        for j in range(m): z0=a+(b-a)*j/m; g=min(1.05,.72+z0*.22); u,v=p+(q-p)*i/n,p+(q-p)*(i+1)/n; kit.quad('adobe',[X@Vector((u,0,z0)),X@Vector((v,0,z0)),X@Vector((v,0,a+(b-a)*(j+1)/m)),X@Vector((u,0,a+(b-a)*(j+1)/m))],[(u/2.5,z0/2.5),(v/2.5,z0/2.5),(v/2.5,(a+(b-a)*(j+1)/m)/2.5),(u/2.5,(a+(b-a)*(j+1)/m)/2.5)],(g,g*.99,g*.97))
            for r in o:
                for x,s in((r[0],1),(r[1],-1)): p=[Vector((x,0,r[2])),Vector((x,.35,r[2])),Vector((x,.35,r[3])),Vector((x,0,r[3]))]; kit.quad('adobe',[X@q for q in(p if s>0 else p[::-1])],[(0,0),(.2,0),(.2,1),(0,1)],(.7,.7,.68))
                box('wood',X,((r[0]+r[1])/2,.1,r[3]+.08),(r[1]-r[0]+.4,.35,.18),0); X2=X@T_((0,.3,0)); (doorL(X2,r,'wood','wooddark') if r[2]<.1 else (box('wood',X2,((r[0]+r[1])/2,0,(r[2]+r[3])/2),(.06,.06,r[3]-r[2]),2),panel('inside',X2,r[0],r[1],.1,r[2],r[3])))
        aw(I,-w/2,w/2,O); aw(Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))),-w/2,w/2,[(1,1.7,1.2,2)])
        for s in(-1,1): aw(side(I,s,w,d),0,d,[(d*.45,d*.45+.7,1.2,2.1)])
        box('adobe',I,(0,.1,h+.52),(w+.1,.42,.16),0,scale=2.5); box('adobe',I,(0,d-.1,h+.52),(w+.1,.42,.16),0,scale=2.5); [box('adobe',I,(s*(w/2-.1),d/2,h+.52),(.42,d,.16),1,scale=2.5) for s in(-1,1)]
        box('adobe',I,(0,d/2,h+.1),(w-.2,d-.2,.1),0,scale=2.5,col=(.8,.78,.74)); n=int(w/.8); [FULL['cyl']('wood',T_((-w/2+.4+i*(w-.8)/(n-1),-.45,h-.1)),(0,0,0),.075,.07,.7,7,axis='y') for i in range(n)]
        if k==1:
            for x in(-4.2,-1.5,1.5,4.2): cyl('wood',I,(x,-2.3,0),.1,.09,2.5,8)
            cyl('wood',I,(-4.5,-2.3,2.55),.1,.1,9,8,axis='x'); [cyl('wood',I,(-4.3+i*.55,-2.7,2.68),.045,.04,2.9,6,axis='y') for i in range(17)]
        clutter(I,w,[('b',-w/2+.5,-3.0),('s',w/2-.8,-3.0)])
    return f
def mission():
    w,d,h=9,17,6.4
    def W(X,x0,x1,z0,z1,o=()):
        zs=sorted({z0,z1,*[q[2] for q in o],*[q[3] for q in o]})
        for a,b in zip(zs,zs[1:]):
            for p,q in kit.cuts(x0,x1,[(r[0],r[1]) for r in o if r[2]<=a+.001 and r[3]>=b-.001]):
                n=max(1,math.ceil((q-p)/1.0)); m=max(1,math.ceil((b-a)/1.0))
                for i in range(n):
                    for j in range(m): u,v=p+(q-p)*i/n,p+(q-p)*(i+1)/n; e,f=a+(b-a)*j/m,a+(b-a)*(j+1)/m; g=min(1.12,.8+e*.12); kit.quad('adobe',[X@Vector((u,0,e)),X@Vector((v,0,e)),X@Vector((v,0,f)),X@Vector((u,0,f))],[(u/2.5,e/2.5),(v/2.5,e/2.5),(v/2.5,f/2.5),(u/2.5,f/2.5)],(g*1.1,g*1.08,g*1.02))
    W(I,-w/2,w/2,0,h+.4,[(-1.1,1.1,0,3.3),(-.6,.6,4.4,5.6)])
    for i in range(12): a,b=math.pi*i/12,math.pi*(i+1)/12; kit.quad('adobe',[Vector((3.2*math.cos(a),0,h+.4+2.4*math.sin(a))),Vector((3.2*math.cos(b),0,h+.4+2.4*math.sin(b))),Vector((0,0,h+.4))],[(0,0),(.4,0),(.2,.4)],(1.2,1.18,1.1))
    box('adobe',I,(0,.3,h+.45),(w+.3,.7,.22),0,scale=2.5,col=(1.2,1.18,1.1)); door(T_((0,.4,0)),(-1.1,1.1,0,3.2),'wood','wooddark',False,True); panel('inside',I,-.6,.6,.4,4.4,5.6)
    for s in(-1,1):
        X=side(I,s,w,d); o=[(x,x+.8,3.2,4.8) for x in(4,8,12)]; W(X,0,d,0,h,o); [panel('inside',X,q[0],q[1],.4,q[2],q[3]) for q in o]; [box('adobe',X,(x,-.35,2.2),(1.0,.9,4.4),2,scale=2.5) for x in(2,6,10,14)]
        T=T_((s*(w/2+1.0),1.3,0)); [W(T@R_(f*math.pi/2,4,'Z')@T_((0,-1.3,0)),-1.3,1.3,0,10.2,[(-.5,.5,7.6,9.3)]) for f in range(4)]; box('adobe',T,(0,0,10.3),(3.0,3.0,.25),0,scale=2.5,col=(1.2,1.18,1.1)); cyl('iron',T,(0,0,8.0),.45,.12,.7,10,col=(1.4,1.1,.6)); box('wood',T,(0,0,8.75),(2.4,.12,.12),0)
        for i in range(6): r0,r1=1.25*math.cos(i*math.pi/12),1.25*math.cos((i+1)*math.pi/12); FULL['cyl']('adobe',T,(0,0,10.4+1.25*math.sin(i*math.pi/12)),r0,max(.02,r1),1.25*(math.sin((i+1)*math.pi/12)-math.sin(i*math.pi/12)),12,False,(1.2,1.18,1.1))
        box('wood',T,(0,0,12.1),(.08,.08,1.0),2); box('wood',T,(0,0,12.25),(.5,.08,.08),0)
    W(Matrix(((-1,0,0,0),(0,-1,0,d),(0,0,1,0),(0,0,0,1))),-w/2,w/2,0,h); box('adobe',I,(0,d/2,h-.2),(w,d,.15),1,scale=2.5,col=(.85,.83,.78)); box('wood',T_((0,-.3,0)),(0,0,.05),(4,1.2,.2),0)
def headframe():
    H_=I
    for s in(-1,1):
        for q in(-1,1): d=Vector((s*2.2,q*1.6,0)); v=Vector((s*.7,q*.6,10.5))-d; cyl('wood',T_(d)@v.to_track_quat('Z','Y').to_matrix().to_4x4(),(0,0,-.3),.17,.14,v.length+.3,9)
        for z in(2.5,5,7.5): w=2.2-1.5*z/10.5; box('wood',H_,(s*w,0,z),(.12,2*(1.6-z/10.5),.16),1)
    for q in(-1,1):
        for z in(2.5,5,7.5): w=2.2-1.5*z/10.5; box('wood',H_,(0,q*(1.6-z/10.5),z),(2*w,.12,.16),0); box('wood',H_,(0,q*(1.6-z/10.5),z+1.2),(2.9*w,.07,.12),0,rot=('Y',.9))
    planks(H_,'woodgrey',-1.4,1.4,-1.2,1.2,10.5); kit.wheel(H_,(0,0,11.4),.95,axis='x',sp=8); X=T_((4.6,.5,0)); shed_=0
    gable(T_((5.5,-2,0)),5,5,3.,'woodgrey','wood',[(-.6,.6,.12,2.2)],[],1.2,'woodgrey','vert',.3,.08); crate(I,-3.2,-1,0,.8); barrel(I,-3.3,.4)
def watert():
    for a in range(8):
        t=a*math.pi/4; cyl('wood',I,(2.1*math.cos(t),2.1*math.sin(t),0),.12,.11,5.6,8); X=R_(t+math.pi/8,4,'Z'); box('wood',X,(1.95,0,2.6),(.05,3.0,.12),1,rot=('X',.95*(1 if a%2 else -1)))
    planks(I,'wood',-2.6,2.6,-2.6,2.6,5.7); n=34
    for i in range(n): X=R_(i*2*math.pi/n,4,'Z'); box('wood',X,(2.3,0,7.2),(.06,2*2.3*math.tan(math.pi/n)-.01,2.9),2)
    for z in(6.,6.8,7.6,8.4): FULL['cyl']('iron',I,(0,0,z),2.35,2.35,.06,24,False,(.8,.6,.5))
    FULL['cyl']('woodgrey',I,(0,0,8.65),2.6,.1,1.3,20,False)
def station():
    ops=[(-.55,.55,.62,2.9),(-6,-4.9,1.4,2.9),(-3.6,-2.5,1.4,2.9),(2.5,3.6,1.4,2.9),(4.9,6,1.4,2.9)]; M=T_((0,0,.0)); gable(M,14,6,3.7,'pochre','pbrown',ops,ops,1.9,'woodgrey','clap',.6,.5); door(M,ops[0],'pbrown','pgreen')
    planks(I,'woodgrey',-15,15,-4.2,0,.55,.22,.07); box('wooddark',I,(0,-4.16,.25),(30,.1,.5),0); [box('wooddark',I,(s*11,3,.27),(8,.1,.5),0) for s in()]
    for x in(-12,-8,-4,4,8,12): post(I,'pbrown',x,-3.6,.55,3.3); brace(I,'pbrown',x,-3.6,3.3,1); brace(I,'pbrown',x,-3.6,3.3,-1)
    box('pbrown',I,(0,-3.6,3.4),(25,.14,.2),0); shingles(I,'woodgrey',-12.6,12.6,-4.4,3.45,0,4.15); p=[(-12.5,-4.35,3.44),(12.5,-4.35,3.44),(12.5,0,4.1),(-12.5,0,4.1)]; kit.quad('wood',[Vector(q) for q in p[::-1]],[(0,0),(0,1),(1.2,1),(1.2,0)],(.8,.8,.8))
    clutter(T_((0,0,.17)),0,[('n',-3.2,-.5),('n',3.2,-.5),('cc',9,-1.2),('b',10.2,-.8),('s',-9,-1.),('cc',-10.4,-1.4)]); [box('wood',I,(s*15.4,-2,.26),(.6,1.6,.1),1) for s in(-1,1)]; lantern(Vector((-4,-3.6,2.9))); lantern(Vector((4,-3.6,2.9)))
def sawmill():
    for x in(-6,-2,2,6):
        for y in(0,6): cyl('wood',I,(x,y,0),.17,.15,3.6,9)
        box('wood',I,(x,3,3.6),(.2,6.6,.25),1)
    [box('wood',I,(0,y,3.6),(13,.22,.25),0) for y in(0,6)]; [shingles(I,'woodgrey',-6.8,6.8,3+s*3.8,3.6,3,5.4) for s in(-1,1)]
    box('wood',I,(0,3,.75),(11,.9,.18),0); [box('wood',I,(x,3,.35),(.2,.8,.7),2) for x in(-4.5,-1.5,1.5,4.5)]; FULL['cyl']('iron',T_((.4,3.0,1.05)),(0,-.02,0),.62,.62,.04,24,True,(2.2,2.2,2.3),axis='y'); FULL['cyl']('wood',T_((-3.6,3.0,1.12)),(0,0,0),.27,.25,3.6,10,axis='x'); [box('wood',I,(3.4,-1.6+k*.02,.12+k*.09),(3.4,1.1,.07),0) for k in range(9)]
def pier(): planks(I,'woodgrey',-1.2,1.2,-22,4,.5,.22,.07,'x'); [cyl('wood',I,(s*1.15,-21+i*3.6,-3.5),.13,.12,4.4,8) for s in(-1,1) for i in range(7)]; [box('wood',I,(s*1.1,-9,.38),(.16,26,.2),1) for s in(-1,1)]; crate(I,.6,-19,.5,.5); barrel(I,-.7,-18,.5)
def bridge2():
    L=40; planks(I,'woodgrey',-L/2,L/2,-2.6,2.6,.62,.24,.08,along='y')
    for s in(-1,1):
        box('wood',I,(0,s*2.3,.42),(L,.24,.3),0); box('wood',I,(0,s*2.5,1.62),(L,.1,.12),0); box('wood',I,(0,s*2.5,1.15),(L,.06,.12),0); [box('wood',I,(-L/2+i*L/14,s*2.5,1.15),(.13,.13,1.05),2) for i in range(15)]
        p=[Vector((s*L/2,-2.5,.62)),Vector((s*L/2,2.5,.62)),Vector((s*(L/2+6),2.5,.02)),Vector((s*(L/2+6),-2.5,.02))]; kit.quad('woodgrey',p if s<0 else p[::-1],[(0,0),(2,0),(2,2.4),(0,2.4)])
    for i in range(8):
        x=-L/2+2.5+i*5; [cyl('wood',T_((x,s*2.0,-3.6))@R_(-s*.10,4,'X'),(0,0,0),.17,.15,4.0,9) for s in(-1,1)]; box('wood',I,(x,0,.2),(.28,5.0,.26),1)
WHON=[0]
def wh(y,z,r,x=.78,n=10):
    if not WHON[0]: return
    for s in(-1,1):
        X=T_((s*x,y,z)); m=22
        for i in range(m): Y=X@R_((i+.5)*math.tau/m,4,'X'); box('iron',Y,(0,0,r-.05),(.12,2*r*math.tan(math.pi/m)+.01,.1),1,col=(1.6,1.6,1.7))
        for i in range(n): box('pred',X@R_(i*math.tau/n,4,'X'),(0,0,r/2),(.06,.06,r-.08),2)
        FULL['cyl']('iron',X,(-.1,0,0),.11,.11,.2,10,True,axis='x')
def loco():
    C=FULL['cyl']; k=(.75,.78,.85); C('iron',I,(0,-3.7,1.95),.66,.66,5.2,26,True,k,'y'); C('iron',I,(0,-3.75,1.95),.70,.70,.9,26,True,(.6,.6,.6),'y'); [C('brass',I,(0,y,1.95),.675,.675,.05,26,False,None,'y') for y in(-2.7,-1.5,-.3,.9)]
    C('iron',I,(0,-3.35,2.5),.17,.17,.7,14,False,k); C('iron',I,(0,-3.35,3.2),.17,.46,.45,18,False,k); C('iron',I,(0,-3.35,3.65),.46,.30,.28,18,True,k)
    for y,r in((-2.1,.27),(-.6,.33)): C('brass',I,(0,y,2.45),r,r,.42,18,False); C('brass',I,(0,y,2.87),r,.05,.2,18,False)
    C('brass',I,(0,-1.35,2.65),.13,.17,.2,12); box('pred',I,(0,-3.85,2.75),(.42,.4,.5),2); C('lit',I,(0,-4.09,2.75),.17,.17,.05,16,True,(3,3,3),'y'); C('brass',I,(0,-4.07,2.75),.2,.2,.04,16,False,None,'y')
    box('iron',I,(0,-.4,1.05),(1.1,8.0,.22),1,col=k); box('pred',I,(0,-4.35,1.0),(2.2,.22,.32),0); [box('pred',I,(s*.95,-.8,1.62),(.55,4.6,.06),1) for s in(-1,1)]; [box('brass',I,(s*1.21,-.8,1.62),(.03,4.6,.09),1) for s in(-1,1)]
    for i in range(11): t=(i-5)/5; v=Vector((t*.35,-1.15,-.72)); u=Vector((t*1.05,-4.45,.95)); C('pred',T_(u)@v.to_track_quat('Z','Y').to_matrix().to_4x4(),(0,0,0),.035,.035,v.length,6)
    box('pred',I,(0,-4.5,.25),(2.0,.12,.12),0); wh(.1,.82,.82,n=14); wh(1.95,.82,.82,n=14); wh(-3.3,.42,.42); wh(-2.2,.42,.42)
    for s in(-1,1): C('iron',I,(s*.98,-3.4,.78),.24,.24,.95,14,True,k,'y'); box('iron',I,(s*1.0,-.3,.62),(.05,4.4,.10),1,col=(2,2,2.1))
    for s in(-1,1): vert(side(T_((0,1.45,0)),s,2.5,2.2),'pred',0,2.2,1.25,3.75,[(.4,1.8,2.35,3.45)]); box('brass',I,(s*1.27,2.55,1.8),(.02,1.7,.05),1)
    vert(T_((0,1.45,0)),'pred',-1.25,1.25,1.25,3.75,[(-1.0,-.55,2.5,3.4),(.55,1.0,2.5,3.4)]); planks(I,'wood',-1.25,1.25,1.4,3.9,1.28); box('wooddark',I,(0,2.6,3.85),(2.9,3.0,.1),1); box('wooddark',I,(0,2.6,3.95),(1.9,3.0,.12),1)
def car_(L,y0=0): 
    planks(I,'wood',-1.3,1.3,-L/2,L/2,1.2,.22,.1,'x'); [box('wooddark',I,(s*1.15,0,1.02),(.2,L,.24),1) for s in(-1,1)]
    for y in(-L/2+1.5,L/2-1.5): [wh(y+q,.42,.42) for q in(-.55,.55)]; [box('iron',I,(s*.95,y,.45),(.08,1.7,.16),1) for s in(-1,1)]
    for s in(-1,1): box('iron',I,(0,s*(L/2+.25),.95),(.16,.6,.16),1); box('wooddark',I,(0,s*L/2,1.0),(2.6,.14,.3),0)
def tender():
    car_(4.6); [box('pred',I,(s*1.22,.1,1.85),(.1,4.3,1.25),1) for s in(-1,1)]; [box('pred',I,(0,.1+q*2.1,1.85),(2.4,.1,1.25),0) for q in(-1,1)]; [box('brass',I,(s*1.28,.1,2.45),(.03,4.3,.06),1) for s in(-1,1)]
    for r in range(4):
        for k in range(6-r): FULL['cyl']('wood',T_((-.8+k*.32+r*.16,-1.6,1.6+r*.27)),(0,0,0),.16,.15,2.6,7,True,axis='y')
def flatc(): car_(9.6); [crate(I,x,y,1.2,s,a) for x,y,s,a in((-.7,-3.4,.9,.1),(.5,-3.3,.8,-.2),(.6,.2,1.0,.1),(-.6,3.2,.9,.3),(.55,3.4,.75,0))]; [barrel(I,x,y,1.2) for x,y in((-.8,.1),(-.75,.8),(.7,-2.3))]; [sack(I,-.6+.2*i,-1.4+.3*i,1.2,i) for i in range(3)]
def boxc():
    car_(9.6); d=9.4; o=[(3.6,5.8,1.3,3.5)]
    for s in(-1,1): X=side(T_((0,-4.7,0)),s,2.6,d); vert(X,'pbrown',0,d,1.2,3.75,o if s>0 else ()); [box('wood',X,(q,-.05,2.45),(.12,.06,2.5),2) for q in(.05,3.5,5.9,9.35)]; box('wood',X,(4.7,-.05,3.62),(d,.06,.16),0); s>0 and panel('inside',X,3.6,5.8,.35,1.3,3.5); X2=X; s>0 and [vert(X@T_((-2.3,-.09,0)),'pred',3.6,5.8,1.3,3.5)]
    for q in(0,1): vert(T_((0,-4.7,0)) if q==0 else Matrix(((-1,0,0,0),(0,-1,0,4.7),(0,0,1,0),(0,0,0,1))),'pbrown',-1.3,1.3,1.2,4.1,(),lambda x:3.75+.4*(1-abs(x)/1.3))
    [_box('wooddark',I,(s*.72,0,3.98),(1.5,9.9,.06),1,rot=('Y',s*.28)) for s in(-1,1)]; planks(I,'woodgrey',-.3,.3,-4.9,4.9,4.27)
def paxc():
    car_(11.); w=[(x,x+.8,2.05,3.25) for x in(1.3,2.7,4.1,5.5,6.9)]
    for s in(-1,1): X=side(T_((0,-4.1,0)),s,2.6,8.2); vert(X,'pgreen',0,8.2,1.2,3.75,w,w=.12); [window(X,q,'pochre') for q in w]; box('pochre',X,(4.1,-.04,1.9),(8.2,.05,.08),0); box('pochre',X,(4.1,-.04,3.6),(8.2,.05,.2),0)
    for q in(0,1): X=T_((0,-4.1,0)) if q==0 else Matrix(((-1,0,0,0),(0,-1,0,4.1),(0,0,1,0),(0,0,0,1))); vert(X,'pgreen',-1.3,1.3,1.2,3.75,[(-.4,.4,1.25,3.3)]); door(X,(-.4,.4,1.25,3.3),'pochre','pbrown'); [post(X,'pochre',s*1.2,-1.2,1.2,3.75,.08) for s in(-1,1)]; rail(X,'wood',-1.2,-.45,-1.2,1.2,.9); rail(X,'wood',.45,1.2,-1.2,1.2,.9)
    box('wooddark',I,(0,0,3.85),(3.0,11.2,.14),1); box('wooddark',I,(0,0,4.1),(1.5,10.4,.4),1)
def wheelb():
    WHON[0]=1; wh(0,0,.82,n=14); WHON[0]=0
def wheels_():
    WHON[0]=1; wh(0,0,.42); FULL['cyl']('iron',I,(-.8,0,0),.05,.05,1.6,8,True,axis='x'); WHON[0]=0
PR=dict(wheelb=wheelb,wheels=wheels_,loco=loco,tender=tender,flatc=flatc,boxc=boxc,paxc=paxc,
 f1=F(9,11,2,9.4,'pblue','pwhite',7,'flat','balcony','wood',dbl=True,lit=True,cl=[('b',-3.6,-.5),('n',2.4,-.5)]),f2=F(8,10,1,6.4,'pochre','pbrown',1,'step','shed','woodgrey','shop',cl=[('cc',2.8,-.6),('b',-3.1,-.5)]),f3=F(8.4,11,2,9.1,'x','pwhite',2,'flat','none','brick',brick=True),
 f4=F(7.4,9,1,6.1,'pgreen','pwhite',8,'curve','shed','wood',cl=[('n',-2,-.5),('h',0,-3.6)]),f5=F(8.8,10,1,6.5,'woodgrey','wood',3,'flat','shed','woodgrey','shop',cl=[('b',3.6,-.5),('b',3,-.55),('t',0,-3.6)]),f6=F(7.6,10,2,8.9,'pred','pwhite',4,'step','shed','wood',lit=True),
 f7=F(9.2,11,2,9.6,'pwhite','pgreen',0,'curve','balcony','wood',dbl=True,lit=True,shutter='pgreen',cl=[('b',3.7,-.5),('h',-1,-3.6)]),f8=F(7.8,9,1,6.2,'pbrown','pochre',10,'flat','shed','wood',cl=[('s',2.4,-.6)]),f9=F(8.2,10,1,6.6,'pwhite','pblue',5,'flat','shed','woodgrey','shop',cl=[('cc',-3,-.6)]),
 f10=F(7.4,9,1,6.0,'wood','pbrown',6,'step','shed','woodgrey',lit=True),f11=F(9.6,12,2,9.8,'pgreen','pochre',11,'flat','balcony','woodgrey',dbl=True,cl=[('n',-3,-.5)]),f12=F(8,10,2,9.0,'pochre','pwhite',9,'curve','shed','wood',shutter='pbrown',cl=[('h',0,-3.6)]),
 h1=H(9,7,3.4,'pwhite','pgreen',1.9,cl=[('n',2.2,-.5)]),h2=H(8,6.5,3.2,'pblue','pwhite',1.7),h3=H(10,7.4,3.5,'pochre','pwhite',2.0,cl=[('b',-3.9,-.5)]),h4=H(7,6,3.1,'woodgrey','wood',1.6,'vert'),h5=H(8.5,6.5,3.3,'pgreen','pwhite',1.8,cl=[('b',3.2,-.5),('s',-3,-.6)]),c1=H(6.5,5,2.8,'wood','wooddark',1.5,'vert',0),c2=H(7.5,5.4,2.9,'woodgrey','wood',1.6,'vert',1.9,cl=[('b',2.8,-.5)]),
 chapel=chapel,barn=barn,shed=shed,outh=outh,windp=windp,well=well,hay=hay,wood=wood_,logs=logs,tentp=tentp,fence=fence_,wall=wall,tower=tower,gate=gate,bar=bar_,ad1=adobe(0),ad2=adobe(1),ad3=adobe(2),mission=mission,headframe=headframe,watert=watert,station=station,sawmill=sawmill,pier=pier,bridge2=bridge2,wagon=lambda:wagon(I))
if __name__=='__main__':
    S=int(sys.argv[1]) if len(sys.argv)>1 else 24; only=sys.argv[2].split(',') if len(sys.argv)>2 else None
    import solid,cv2,layout,os
    # ---- drop buildings that would stand on a road, a pole, a tree or each other
    rds=np.concatenate([np.array([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(P,P[1:]) for t in np.arange(0,1,2/max(2,math.hypot(b[0]-a[0],b[1]-a[1])))]) for k,P in layout.RD.items() if not k.startswith('farm')])
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=S; sc.cycles.max_bounces=4; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=3
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; g=nt.nodes.new('ShaderNodeTexGradient'); bg=nt.nodes['Background']; bg.inputs[0].default_value=(.55,.68,.95,1); bg.inputs[1].default_value=.92
    out=bytearray(); man={'p':{},'b':[]}
    def put(a):
        while len(out)%4: out.append(0)
        o=len(out); out.extend(a.tobytes()); return [o,int(a.size)]
    wm=None; box2={}
    for nm,f in PR.items():
        if only and nm not in only: continue
        man['p'][nm]={}
        for lod in(0,1):
            t0=time.time(); kit.rnd.seed(hash(nm)%1000 if 0 else sum(map(ord,nm))*7); kit.B.clear(); LAMPS.clear() if 0 else None; mode(lod); f(); mode(0)
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
            for m in list(bpy.data.materials): bpy.data.materials.remove(m)
            kit.B.pop('x',None); obs=kit.flush('q'); 
            if lod==0:
                parts=[]
                for o in obs:
                    if o.name.split('_',1)[1] in('lit',) or (o.name.endswith('inside') and nm=='well'): continue
                    me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); me.calc_loop_triangles(); tr=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tr); parts.append((co.reshape(-1,3).astype(float),tr.reshape(-1,3)))
                ix,iy,lo,hi,fl_=solid.raster(parts,.1); man['p'][nm]['s']=[put(a) for a in(ix,(-iy-1).astype(np.int16),lo,hi,fl_)]; V=np.concatenate([p[0] for p in parts]); box2[nm]=(V.min(0),V.max(0)); man['p'][nm]['bb']=[*map(float,V.min(0)),*map(float,V.max(0))]
            # ground that throws warm light back up
            gm=bpy.data.materials.new('gr'); gm.use_nodes=True; em=gm.node_tree.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.80,.56,1); em.inputs[1].default_value=.55; gm.node_tree.links.new(em.outputs[0],gm.node_tree.nodes['Material Output'].inputs[0]); me=bpy.data.meshes.new('gr'); me.from_pydata([(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,60,-.02)],[],[(0,1,2,3)]); me.materials.append(gm); go=bpy.data.objects.new('gr',me); sc.collection.objects.link(go)
            wm=bpy.data.materials.new('white'); wm.use_nodes=True; wm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
            L=[]; tris=0
            for o in obs:
                me=o.data; n=len(me.vertices); s=o.name.split('_',1)[1]; co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); ir=np.tile(np.array([[.3,.3,.3]],np.float32),(n,1))
                if s not in('glass','lit','inside'):
                    P=np.empty_like(co); Fc=[]
                    for p in me.polygons: q=list(p.vertices); c=co[q]; ce=c.mean(0); P[q]=ce+(c-ce)*(.52 if lod==0 else .8)+np.array(p.normal)*.012; Fc.append(q)
                    pm=bpy.data.meshes.new('pp'); pm.from_pydata(P.tolist(),[],Fc); pm.materials.append(wm); x=bpy.data.objects.new('pp',pm); sc.collection.objects.link(x)
                    for a in('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(x,'visible_'+a,False)
                    at=pm.color_attributes.new('b','FLOAT_COLOR','POINT'); pm.color_attributes.active_color=at; bpy.ops.object.select_all(action='DESELECT'); x.select_set(True); bpy.context.view_layer.objects.active=x; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); r=np.empty(n*4,np.float32); pm.color_attributes['b'].data.foreach_get('color',r); ir=r.reshape(-1,4)[:,:3].copy(); bpy.data.objects.remove(x)
                    if n%4==0 and len(me.polygons)*4==n: q=ir.reshape(-1,4,3); ir=np.maximum(q,q.max(1,keepdims=True)*.55).reshape(-1,3)
                no=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); me.calc_loop_triangles(); tri=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tri); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); U=np.zeros((n,2),np.float32); U[vi]=uv.reshape(-1,2); c=np.empty(len(me.loops)*4,np.float32); me.color_attributes['Col'].data.foreach_get('color',c); C=np.ones((n,3),np.float32); C[vi]=c.reshape(-1,4)[:,:3]
                yup=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1); P=yup(co); lo_=P.min(0); ex=np.maximum(P.max(0)-lo_,1e-3); u0=U.min(0); ue=np.maximum(U.max(0)-u0,1e-4); e={'m':s,'n':n,'lo':lo_.tolist(),'ex':ex.tolist(),'uv':[*u0.tolist(),*ue.tolist()]}
                q=np.zeros((n,4),np.uint16); q[:,:3]=np.round((P-lo_)/ex*65535); e['p']=put(q); q=np.zeros((n,4),np.int8); q[:,:3]=np.round(yup(no)*127); e['nm']=put(q); e['u']=put(np.round((U-u0)/ue*65535).astype(np.uint16)); q=np.zeros((n,4),np.uint8); q[:,:3]=np.round(np.clip(C/1.6,0,1)*255); q[:,3]=255; e['c']=put(q); q=np.zeros((n,4),np.uint8); q[:,:3]=np.round(np.sqrt(np.clip(ir/2,0,1))*255); e['i']=put(q); e['x']=put(tri.astype(np.uint16) if n<65536 else tri.astype(np.uint32)); e['w']=2 if n<65536 else 4; L.append(e); tris+=len(tri)//3
            man['p'][nm][str(lod)]=L; print(nm,lod,tris,'tris',round(time.time()-t0,1),'s',flush=True)
    mode(0)
    # ---- placement
    R=[]; keep=[]; C0=[c for c in COL if abs(c[0])<130 and -50<c[1]<120]
    B_=list(layout.B)+[['bridge2',308.,775.,-.09],['bridge2',256.5,-852.5,.21]]
    small={'fence','wall','gate','tower','hay','wood','well','wagon','pier','bridge2','logs','tentp','outh','windp'}; dropped=[]
    for b in B_:
        p,x,y,a=b
        if p not in box2: continue
        lo,hi=box2[p]; c,s=math.cos(a),math.sin(a); loc=lambda q:((q[:,0]-x)*c+(q[:,1]-y)*s,-(q[:,0]-x)*s+(q[:,1]-y)*c); ok=True
        if p not in small:
            for q,mg in((rds,2.6),(np.array([(k[0],k[1]) for k in C0]),.3)):
                if len(q): u,v=loc(q); ok&=not np.any((u>lo[0]-mg)&(u<hi[0]+mg)&(v>lo[1]-mg*.2)&(v<hi[1]+mg))
            cs=np.array([(x+u*c-v*s,y+u*s+v*c) for u in np.linspace(lo[0],hi[0],5) for v in np.linspace(max(lo[1],-2.4),hi[1],6)])
            for b2 in keep:
                if b2[0] in small or math.hypot(b2[1]-x,b2[2]-y)>30: continue
                l2,h2=box2[b2[0]]; c2,s2=math.cos(b2[3]),math.sin(b2[3]); u=(cs[:,0]-b2[1])*c2+(cs[:,1]-b2[2])*s2; v=-(cs[:,0]-b2[1])*s2+(cs[:,1]-b2[2])*c2; ok&=not np.any((u>l2[0])&(u<h2[0])&(v>max(l2[1],-2.4))&(v<h2[1]))
        if ok: keep.append(b)
        else: dropped.append(b)
    for p,x,y,a in keep:
        lo,hi=box2[p]; c,s=math.cos(a),math.sin(a)
        if p=='bridge2': z=.25
        elif p=='pier': z=-.45
        else:
            q=np.array([(x+u*c-v*s,y+u*s+v*c) for u in(lo[0]*.8,0,hi[0]*.8) for v in(max(lo[1],-1.5),hi[1]*.5,hi[1]*.9)]); h=ground.hgt(q[:,0],q[:,1]); z=float(np.median(h))-.02 if h.max()-h.min()<.5 else float(h.min()*.6+h.max()*.4)
            if p=='fence': z=float(ground.hgt(np.float64(x),np.float64(y)))
        man['b'].append([p,round(x,2),round(z,3),round(-y,2),round(a,4)])
    from collections import Counter
    print('kept',len(keep),'dropped',Counter(b[0] for b in dropped)); 
    if not only: 
        open('gl/protos.bin.gz','wb').write(gzip.compress(bytes(out),7)); json.dump(man,open('gl/protos.json','w')); print('SIZE',len(out)>>20,os.path.getsize('gl/protos.bin.gz')/1e6)

import bpy, numpy as np, math, random
from mathutils import Matrix, Vector
T='/home/claude/dwtown/tex/'
rnd=random.Random(11)
STR=[(1,47),(52,94),(99,138),(143,181),(186,222),(227,263),(269,307),(313,352),(357,395)]
STR=[(a/400,b/400) for a,b in STR]
class MB:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[]
B={}
def mb(m): return B.setdefault(m,MB())
def quad(m,p,uv,col=(1,1,1)):
    b=mb(m); i=len(b.v); b.v+= [tuple(x) for x in p]; b.f.append(tuple(range(i,i+len(p)))); b.uv+=uv; b.c+=[(*col,1)]*len(p)
def tint(a=.12,w=.04):
    k=1+rnd.uniform(-a,a); d=rnd.uniform(-w,w); return (min(1.4,k*(1+d)),k,k*(1-d))
WOOD={'wood','woodgrey','wooddark','pwhite','pred','pgreen','pochre','pblue','pbrown'}
FACE=[(0,1,-1),(0,1,1),(0,2,-1),(0,2,1),(1,2,-1),(1,2,1)]
SEG=0
def box(m,M,c,s,axis=0,skip='',j=0.0,rot=None,col=None,scale=2.0,_off=None,_st=None):
    """box centre c size s in frame M; axis=grain axis; skip like '-z +y'"""
    col=col or tint()
    if SEG and not rot and s[axis]>SEG*1.5 and _off is None:
        n=round(s[axis]/SEG); L=s[axis]/n; o=rnd.random(); st=STR[rnd.randrange(9)]; e='xyz'[axis]
        for i in range(n):
            c2=list(c); c2[axis]+=-s[axis]/2+(i+.5)*L; s2=list(s); s2[axis]=L
            box(m,M,c2,s2,axis,skip+('' if i==n-1 else ' +'+e)+('' if i==0 else ' -'+e),0,None,col,scale,o+i*L/scale,st)
        return
    hx,hy,hz=s[0]/2,s[1]/2,s[2]/2
    off=rnd.random() if _off is None else _off; C={}
    R=Matrix.Rotation(rot[1],3,rot[0]) if rot else None
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1):
                p=Vector((x*hx+rnd.uniform(-j,j),y*hy+rnd.uniform(-j,j),z*hz+rnd.uniform(-j,j)))
                if R: p=R@p
                C[(x,y,z)]=M@(p+Vector(c))
    F={'+x':[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],'-x':[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],
       '+y':[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],'-y':[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],
       '+z':[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],'-z':[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)]}
    det=M.to_3x3().determinant()
    for k,ks in F.items():
        if k in skip: continue
        n='xyz'.index(k[1]); ax=[a for a in(0,1,2) if a!=n]
        g=axis if axis in ax else max(ax,key=lambda a:s[a]); o=[a for a in ax if a!=g][0]
        uv=[]
        if m in WOOD:
            wide=s[o]; ns=1
            st=_st or STR[rnd.randrange(9)]
            if wide>0.42: # several planks
                u0=0.0; u1=wide/scale
            else:
                w=min(1,wide/0.2*0.98); a=st[0]+rnd.random()*(1-w)*(st[1]-st[0]); u0=a; u1=a+w*(st[1]-st[0])
            for q in ks: uv.append((u0+(q[o]+1)/2*(u1-u0), off+(q[g]+1)/2*s[g]/scale))
        else:
            for q in ks: uv.append(((q[ax[0]]+1)/2*s[ax[0]]/scale,(q[ax[1]]+1)/2*s[ax[1]]/scale))
        pts=[C[q] for q in ks]
        if det<0: pts=pts[::-1]; uv=uv[::-1]
        quad(m,pts,uv,col)
def cyl(m,M,c,r0,r1,h,n=12,caps=True,col=None,axis='z'):
    col=col or tint(); Rm={'z':Matrix(),'x':Matrix.Rotation(math.pi/2,4,'Y'),'y':Matrix.Rotation(-math.pi/2,4,'X')}[axis]
    X=M@Matrix.Translation(c)@Rm; off=rnd.random()
    a=[X@Vector((r0*math.cos(t*2*math.pi/n),r0*math.sin(t*2*math.pi/n),0)) for t in range(n)]
    b=[X@Vector((r1*math.cos(t*2*math.pi/n),r1*math.sin(t*2*math.pi/n),h)) for t in range(n)]
    for i in range(n):
        k=(i+1)%n; u0,u1=[STR[i%9][0],STR[i%9][1]] if m in WOOD and r0>.2 else (STR[2][0]+(STR[2][1]-STR[2][0])*i/n,STR[2][0]+(STR[2][1]-STR[2][0])*(i+1)/n)
        quad(m,[a[i],a[k],b[k],b[i]],[(u0,off),(u1,off),(u1,off+h/2),(u0,off+h/2)],col)
    if caps: quad(m,b,[(.02+.08*math.cos(t),.5+.05*math.sin(t)) for t in range(n)],col)
def cuts(x0,x1,ops):
    seg=[(x0,x1)]
    for a,b in ops:
        ns=[]
        for p,q in seg:
            if b<=p or a>=q: ns.append((p,q)); continue
            if a>p: ns.append((p,a))
            if b<q: ns.append((b,q))
        seg=ns
    return [s for s in seg if s[1]-s[0]>.03]
def clap(M,m,x0,x1,z0,z1,ops=(),lim=None,h=.17,back='wooddark'):
    """clapboards, wall in xz plane facing -y"""
    z=z0
    while z<z1-.02:
        hh=min(h,z1-z); a,b=lim(z+hh*.5) if lim else (x0,x1)
        for p,q in cuts(a,b,[(o[0],o[1]) for o in ops if o[2]<z+hh*.6 and o[3]>z+hh*.4]):
            x=p
            while x<q-.01:
                L=min(q-x,rnd.uniform(2.2,4.4)); L=q-x if q-x-L<.5 else L
                t=tint(.10,.03); g=min(1,.62+(z-z0)*.28); d=(t[0]*(g*.92+.08),t[1]*g,t[2]*g*(.9+.1*g))
                box(m,M,(x+L/2,-.012,z+hh/2+.01),(L-.006,.026,hh+.03),0,'+y -z' if False else '+y',.003,('X',-.09+rnd.uniform(-.02,.02)),d); x+=L
        z+=h
def vert(M,m,x0,x1,z0,z1,ops=(),lim=None,w=.22):
    x=x0
    while x<x1-.02:
        ww=min(w*rnd.uniform(.85,1.15),x1-x); top=lim(x+ww/2) if lim else z1
        for p,q in cuts(z0,top,[(o[2],o[3]) for o in ops if o[0]<x+ww*.6 and o[1]>x+ww*.4]):
            box(m,M,(x+ww/2,-.012,(p+q)/2),(ww-.008,.026,q-p),2,'+y',.003,col=tint(.14,.04))
            if q-p>.05: # dark boards behind, so no daylight shows between the planks
                k_=[M@Vector(z_) for z_ in((x-.01,.006,p),(x+ww+.01,.006,p),(x+ww+.01,.006,q),(x-.01,.006,q))]; quad('wooddark',k_ if M.to_3x3().determinant()>0 else k_[::-1],[(0,p/2),(.05,p/2),(.05,q/2),(0,q/2)],(.55,.55,.55)); quad('wooddark',k_[::-1] if M.to_3x3().determinant()>0 else k_,[(0,q/2),(.05,q/2),(.05,p/2),(0,p/2)],(.7,.7,.7))
        x+=ww
def panel(m,M,x0,x1,y,z0,z1,sc=2.,col=(1,1,1),flip=False):
    if m=='brick' and (x1-x0>.61 or z1-z0>.61):
        a=max(1,math.ceil((x1-x0)/.6)); b=max(1,math.ceil((z1-z0)/.6))
        for i in range(a):
            for k in range(b): g=min(1,.6+(z0+(k+.5)*(z1-z0)/b)*.2); panel(m,M,x0+(x1-x0)*i/a,x0+(x1-x0)*(i+1)/a,y,z0+(z1-z0)*k/b,z0+(z1-z0)*(k+1)/b,sc,(g,g*.98,g*.95),flip)
        return
    p=[M@Vector((x0,y,z0)),M@Vector((x1,y,z0)),M@Vector((x1,y,z1)),M@Vector((x0,y,z1))]; uv=[(x0/sc,z0/sc),(x1/sc,z0/sc),(x1/sc,z1/sc),(x0/sc,z1/sc)]
    if flip: p=p[::-1]; uv=uv[::-1]
    quad(m,p,uv,col)
def brickwall(M,x0,x1,z0,z1,ops=(),lim=None):
    zs=sorted({z0,z1,*[o[2] for o in ops],*[o[3] for o in ops]}); zs=[z for z in zs if z0<=z<=z1]
    for a,b in zip(zs,zs[1:]):
        for p,q in cuts(x0,x1,[(o[0],o[1]) for o in ops if o[2]<=a+.001 and o[3]>=b-.001]): panel('brick',M,p,q,0,a,b)
    for o in ops: # reveals
        for (x,s) in((o[0],1),(o[1],-1)):
            p=[Vector((x,0,o[2])),Vector((x,.2,o[2])),Vector((x,.2,o[3])),Vector((x,0,o[3]))]; p=p if s>0 else p[::-1]; u=[(q.y/2,q.z/2) for q in p]; quad('brick',[M@q for q in p],u)
def window(M,o,trim,arch=False,shutter=None,lit=False,curtain=True,back=True):
    x0,x1,z0,z1=o; w=x1-x0;h=z1-z0;cx=(x0+x1)/2
    t=.13
    box(trim,M,(x0-t/2+.02,-.05,z0+h/2),(t,.07,h+.04),2,'+y'); box(trim,M,(x1+t/2-.02,-.05,z0+h/2),(t,.07,h+.04),2,'+y')
    box(trim,M,(cx,-.055,z1+.09),(w+.3,.085,.18),0,'+y'); box(trim,M,(cx,-.10,z1+.205),(w+.44,.2,.05),0); box(trim,M,(cx,-.08,z1+.165),(w+.36,.14,.035),0)
    box(trim,M,(cx,-.09,z0-.03),(w+.36,.2,.06),0); 
    for s in(-1,1): box(trim,M,(cx+s*(w/2+.02),-.06,z0-.13),(.08,.1,.14),2)
    f=.055
    for zz,yy in((z0,.05),(z0+h/2,.02)):
        hh=h/2
        for xx in(x0+f/2,x1-f/2): box(trim,M,(xx,yy,zz+hh/2),(f,.04,hh),2)
        for q in(zz+f/2,zz+hh-f/2): box(trim,M,(cx,yy,q),(w,.045,f),0)
        box(trim,M,(cx,yy,zz+hh/2),(.028,.03,hh),2)
        if h>1.7: box(trim,M,(cx,yy,zz+hh/2),(w,.03,.028),0)
        panel('glass',M,x0,x1,yy+.004,zz,zz+hh)
    for x,s in((x0,1),(x1,-1)): box(trim,M,(x-s*.01,.1,z0+h/2),(.03,.2,h),2)
    if curtain:
        n=9; g=rnd.uniform(.22,.42)
        for s in(-1,1):
            pts=[]
            for i in range(n+1):
                u=i/n; xx=(x0 if s<0 else x1)-s*u*w*g; pts.append((xx,.17+.025*math.sin(i*2.3)))
            for a,b in zip(pts,pts[1:]):
                p=[Vector((a[0],a[1],z0+.02)),Vector((b[0],b[1],z0+.02)),Vector((b[0],b[1],z1)),Vector((a[0],a[1],z1))]; p=p if s<0 else p[::-1]
                quad('cloth',[M@q for q in p],[(0,0),(1,0),(1,1),(0,1)],(.8,.72,.58))
    if back: panel('lit' if lit else 'inside',M,x0-.02,x1+.02,.75 if lit else .45,z0-.02,z1+.02)
    if shutter:
        for s in(-1,1):
            sw=w/2; xx=cx+s*(w/2+t+sw/2-.03); 
            for e in(-1,1): box(shutter,M,(xx+e*(sw/2-.03),-.055,z0+h/2),(.06,.035,h),2)
            for q in(z0+.04,z0+h/2,z1-.04): box(shutter,M,(xx,-.055,q),(sw-.1,.034,.08),0)
            k=z0+.1
            while k<z1-.08: box(shutter,M,(xx,-.05,k),(sw-.1,.012,.05),0,'+y',rot=('X',.6)); k+=.055
def door(M,o,trim,mat,glass=True,double=False):
    x0,x1,z0,z1=o; w=x1-x0;h=z1-z0;cx=(x0+x1)/2
    for s,x in((-1,x0),(1,x1)): box(trim,M,(x+s*.06,-.05,z0+h/2),(.15,.08,h),2,'+y')
    box(trim,M,(cx,-.06,z1+.1),(w+.34,.1,.2),0); box(trim,M,(cx,-.1,z1+.22),(w+.5,.2,.05),0)
    n=2 if double else 1; lw=w/n; top=z1-.38 if h>2.4 else z1
    if top<z1: box(trim,M,(cx,.04,top+.03),(w,.08,.06),0); panel('glass',M,x0,x1,.05,top+.06,z1)
    for i in range(n):
        a=x0+i*lw; c=a+lw/2
        box(mat,M,(c,.07,(z0+top)/2),(lw-.02,.035,top-z0-.02),2)
        for e in(-1,1): box(mat,M,(c+e*(lw/2-.075),.04,(z0+top)/2),(.11,.03,top-z0-.02),2)
        for q in(z0+.12,z0+(top-z0)*.42,top-.08): box(mat,M,(c,.04,q),(lw-.24,.03,.14),0)
        if glass: panel('glass',M,c-lw/2+.13,c+lw/2-.13,.048,z0+(top-z0)*.42+.07,top-.15)
        cyl('brass',M,(c+(lw/2-.08)*(1 if i==0 else -1),.0,z0+1.0),.03,.03,.03,8,axis='y')
    panel('inside',M,x0,x1,.3,z0,z1)
POSTS=[]
def post(M,m,x,y,z0,z1,w=.14):
    q=M@Vector((x,y,z0)); POSTS.append((q.x,q.y,q.z,w))
    box(m,M,(x,y,(z0+z1)/2),(w,w,z1-z0),2); box(m,M,(x,y,z0+.14),(w+.07,w+.07,.28),2); box(m,M,(x,y,z0+.3),(w+.11,w+.11,.05),0)
    box(m,M,(x,y,z1-.36),(w+.07,w+.07,.05),0); box(m,M,(x,y,z1-.05),(w+.1,w+.1,.1),0)
def brace(M,m,x,y,z1,d):
    n=6; r=.5; pr=None
    for i in range(n+1):
        a=i/n*math.pi/2; p=(x+d*(.07+r*(1-math.cos(a))),z1-.03-r*(1-math.sin(a)))
        if pr: L=math.hypot(p[0]-pr[0],p[1]-pr[1]); an=math.atan2(p[1]-pr[1],p[0]-pr[0]); box(m,M,((p[0]+pr[0])/2,y,(p[1]+pr[1])/2),(L+.02,.05,.07),0,rot=('Y',-an))
        pr=p
def rail(M,m,x0,x1,y,z,h=.95,bal=True):
    L=x1-x0; box(m,M,((x0+x1)/2,y,z+h),(L,.09,.06),0); box(m,M,((x0+x1)/2,y,z+.12),(L,.05,.05),0)
    if bal:
        n=max(2,int(L/.13))
        for i in range(1,n):
            x=x0+L*i/n; box(m,M,(x,y,z+h/2+.06),(.035,.035,h-.14),2); box(m,M,(x,y,z+h*.55),(.055,.055,.14),2)
def planks(M,m,x0,x1,y0,y1,z,w=.19,th=.045,along='y',a=.18):
    if along=='y':
        x=x0
        while x<x1-.02:
            ww=min(w*rnd.uniform(.9,1.1),x1-x); box(m,M,(x+ww/2,(y0+y1)/2+rnd.uniform(-.02,.02),z-th/2+rnd.uniform(-.006,.006)),(ww-.012,y1-y0,th),1,j=.003,col=tint(a,.05)); x+=ww
    else:
        y=y0
        while y<y1-.02:
            ww=min(w,y1-y); box(m,M,((x0+x1)/2,y+ww/2,z-th/2+rnd.uniform(-.006,.006)),(x1-x0,ww-.012,th),0,j=.003,col=tint(a,.05)); y+=ww
def shingles(M,m,x0,x1,ya,za,yb,zb):
    L=math.hypot(yb-ya,zb-za); an=math.atan2(zb-za,yb-ya); n=int(L/.24); d=Vector((0,math.cos(an),math.sin(an))); nn=Vector((0,-math.sin(an),math.cos(an)))
    if nn.z<0: nn=-nn
    for i in range(n+1):
        x=x0-rnd.random()*.15
        while x<x1:
            w=rnd.uniform(.11,.24); a=max(x,x0);b=min(x+w,x1); x+=w
            if b-a<.02 or rnd.random()<.012: continue
            p=Vector((0,ya,za))+d*(i*.24+.13+rnd.uniform(-.015,.015))+nn*.03
            box(m,M,((a+b)/2,p.y,p.z),(b-a-.008,.34,.016),1,'-z',.002,('X',an-(.05 if yb>ya else -.05)+rnd.uniform(-.015,.015)),tint(.3,.05))
def sign(M,idx,cx,z,w,y,h=None,frame='wooddark'):
    h=h or w/4; u0=(idx%2)/2; v1=1-(idx//2)/6; v0=v1-1/6
    p=[(cx-w/2,y,z-h/2),(cx+w/2,y,z-h/2),(cx+w/2,y,z+h/2),(cx-w/2,y,z+h/2)]
    quad('signs',[M@Vector(q) for q in p],[(u0,v0),(u0+.5,v0),(u0+.5,v1),(u0,v1)])
    box(frame,M,(cx,y+.03,z),(w,.055,h),0,'-y')
    for s in(-1,1): box(frame,M,(cx,y-.01,z+s*h/2),(w+.1,.1,.07),0); box(frame,M,(cx+s*w/2,y-.01,z),(.07,.1,h+.06),2)
def brackets(M,m,x0,x1,y,z,n,s=.3):
    for i in range(n):
        x=x0+(x1-x0)*i/(n-1); box(m,M,(x,y-s*.45,z-.05),(.09,s*.9,.1),1); box(m,M,(x,y-s*.28,z-.16),(.08,s*.55,.13),1); box(m,M,(x,y-s*.14,z-.29),(.07,s*.28,.15),2)
def barrel(M,x,y,z=0,r=.3,h=.88):
    c=tint(.2); X=M@Matrix.Translation((x,y,z))@Matrix.Rotation(rnd.random()*6,4,'Z')
    pr=[(0,.82),(.18,.94),(.5,1),(.82,.94),(1,.82)]
    for (a,p),(b,q) in zip(pr,pr[1:]): cyl('wood',X,(0,0,a*h),r*p,r*q,(b-a)*h,18,False,c)
    cyl('wood',X,(0,0,h*.96),r*.8,r*.8,.001,18,True,c)
    for a in(.05,.24,.76,.95): k=.84+.16*math.sin(math.pi*a)**.7; cyl('iron',X,(0,0,a*h-.025),r*k+.006,r*k+.006,.05,18,False,(.9,.75,.62))
def crate(M,x,y,z,s=.6,a=0):
    X=M@Matrix.Translation((x,y,z+s/2))@Matrix.Rotation(a,4,'Z'); c=tint(.2)
    n=4
    for i in range(n):
        q=-s/2+(i+.5)*s/n
        for f in range(4): box('wood',X@Matrix.Rotation(f*math.pi/2,4,'Z'),(0,-s/2,q),(s,.02,s/n-.01),0,col=c)
        box('wood',X,(0,q,s/2),(s,s/n-.01,.02),0,col=c)
    for f in range(4):
        for e in(-1,1): box('wood',X@Matrix.Rotation(f*math.pi/2,4,'Z'),(e*(s/2-.04),-s/2-.02,0),(.08,.02,s),2)
def sack(M,x,y,z,a=0,s=1.):
    X=M@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'); n,k=14,8; P=[]
    for i in range(k+1):
        t=i/k*math.pi
        for q in range(n):
            u=q/n*2*math.pi; e=lambda v:math.copysign(abs(v)**.6,v)
            P.append(X@Vector((.36*s*e(math.sin(t))*e(math.cos(u))+rnd.uniform(-.008,.008),.21*s*e(math.sin(t))*e(math.sin(u)),.13*s+.13*s*e(-math.cos(t))*(1-.15*math.cos(3*u)))))
    b=mb('burlap'); o=len(b.v); b.v+=[tuple(p) for p in P]; b.c+=[(1,1,1,1)]*len(P); b.uv+=[((i%n)/n*2,(i//n)/k) for i in range(len(P))]
    for i in range(k):
        for q in range(n): b.f.append((o+i*n+q,o+i*n+(q+1)%n,o+(i+1)*n+(q+1)%n,o+(i+1)*n+q))
def wheel(M,c,r,axis='x',sp=12):
    X=M@Matrix.Translation(c)
    if axis=='y': X=X@Matrix.Rotation(math.pi/2,4,'Z')
    n=28
    for i in range(n):
        a=(i+.5)*2*math.pi/n; Y=X@Matrix.Rotation(a,4,'X'); L=2*r*math.tan(math.pi/n)
        box('wood',Y,(0,0,r-.05),(.06,L+.01,.09),1); box('iron',Y,(0,0,r+.0),(.065,L+.01,.014),1)
    for i in range(sp): box('wood',X@Matrix.Rotation(i*2*math.pi/sp,4,'X'),(0,0,r/2),(.04,.045,r-.08),2)
    cyl('wood',X,(-.13,0,0),.1,.1,.26,12,True,axis='x')
def make_mats():
    M={}
    def tex(nt,f,cs='sRGB'):
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(T+f,check_existing=True); n.image.colorspace_settings.name=cs; return n
    for m in B:
        mt=bpy.data.materials.new(m); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']; M[m]=mt; L=nt.links
        import os
        if os.path.exists(T+m+'_d.jpg'):
            t=tex(nt,m+'_d.jpg'); vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
            L.new(t.outputs[0],mx.inputs[6]); L.new(vc.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
            if os.path.exists(T+m+'_n.jpg'):
                n=tex(nt,m+'_n.jpg','Non-Color'); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=1.0; L.new(n.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal'])
                r=tex(nt,m+'_r.jpg','Non-Color'); L.new(r.outputs[0],b.inputs['Roughness'])
        else:
            c,r,me={'glass':((.03,.035,.035),.12,0),'inside':((.012,.009,.007),1,0),'lit':((.35,.2,.09),1,0),'cloth':((.55,.47,.36),.95,0),'iron':((.09,.065,.05),.65,.6),'brass':((.5,.34,.12),.35,1),'burlap':((.36,.26,.15),.95,0),'plaster':((.62,.54,.42),.95,0),'leaf':((.16,.17,.085),.9,0),'grass':((.42,.33,.15),.95,0),'rope':((.4,.3,.17),.95,0),'adobe':((.55,.43,.31),.95,0),'x':((.5,.4,.3),.9,0),'bottle':((.16,.13,.08),.15,0),'mirror':((.30,.29,.26),.08,.9)}[m]
            b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
            if m=='glass': b.inputs['Alpha'].default_value=.45; b.inputs['Specular IOR Level'].default_value=.8
            if m=='lit': b.inputs['Emission Color'].default_value=(1,.55,.2,1); b.inputs['Emission Strength'].default_value=.5
    return M
def flush(name):
    M=make_mats(); obs=[]
    for m,b in B.items():
        me=bpy.data.meshes.new(name+'_'+m); me.from_pydata(b.v,[],b.f)
        uv=me.uv_layers.new(name='UVMap'); idx=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',idx); uv.data.foreach_set('uv',np.array(b.uv,np.float32)[idx].ravel())
        ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.array(b.c,np.float32)[idx].ravel())
        me.materials.append(M[m]); o=bpy.data.objects.new(name+'_'+m,me); bpy.context.collection.objects.link(o); obs.append(o)
        if m in('burlap','cliff'): me.shade_smooth()
    return obs

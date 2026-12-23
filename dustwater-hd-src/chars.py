import bpy, sys, math, numpy as np, cv2, os, glob
from mathutils import Vector, Matrix
CH={ # name:(folder, hat rgb, clothes mode, belt, kerchief)
'hero':('Male_Adult_07',(.10,.065,.04),'warm',1,(.20,.035,.028)),'beard':('Male_Adult_05',(.24,.17,.10),'warm',1,None),'old':('Male_Adult_03',(.05,.045,.04),'grey',0,None),
'farmer':('Male_Adult_14',(.36,.28,.17),'tan',0,(.05,.075,.13)),'banker':('Business_Male_04',(.03,.028,.028),'grey',0,None),'hand':('Wood_Male_01',(.17,.12,.08),'tan',1,(.25,.17,.08)),
'boss':('Gardener_Male_01',(.025,.02,.018),'grey',1,None),'out1':('Male_Adult_12',(.13,.09,.055),'tan',1,None),'out2':('Male_Adult_02',(.06,.05,.045),'warm',1,None),'out3':('Male_Adult_11',(.20,.15,.10),'grey',1,None),
'daniel':('Male_Adult_06',(.19,.125,.07),'tan',1,(.10,.075,.045)),'crowe':('Business_Male_03',(.02,.018,.017),'grey',0,None),'amos':('Business_Male_07',(.27,.21,.13),'tan',1,(.12,.03,.022)),'miner':('Male_Adult_08',(.09,.07,.05),'tan',1,(.07,.06,.05)),
'lady':('Female_Adult_15',None,'plum',0,None),'widow':('Business_Female_02',None,'warm',0,None)}
def rt(p):
    from PIL import Image
    a=np.array(Image.open(p)); return np.dstack([a[...,2],a[...,1],a[...,0]]+([a[...,3]] if a.shape[2]==4 else [])).copy()
def tga(d,k):
    f=[x for x in glob.glob(f'rb/{d}/*{k}*.tga')]; return rt(f[0]) if f else None
def recol(im,mode,head):
    b=im[...,:3]; h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(np.float32)
    if not head:
        H,S,V=h[...,0],h[...,1],h[...,2]; blue=(H>85)&(H<140)&(S>18); red=((H<6)|(H>165))&(S>120)
        skin=(H>3)&(H<17)&(S>55)&(S<150)&(V>125)
        H[blue]={'warm':14,'tan':17,'grey':16,'plum':168}[mode]; S[blue]*=.62; V[blue]*=.82
        k=np.where(skin,1,.62); S*=k; V[:]=np.where(skin,V*.92,np.minimum(V,205)*.86)
        S[~skin]+=14; H[(~skin)&(S<30)]=16
    else: h[...,1]*=.95; h[...,2]*=.93
    return cv2.cvtColor(np.clip(h,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
def mesh(name,V,F,U,mat,arm,wf,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); uv=me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv=U[l.vertex_index] if U else (0,0)
    me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if smooth: me.shade_smooth()
    for i,v in enumerate(V):
        for g,w in wf(v): (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([i],w,'REPLACE')
    return o
def mt(name,c,r=.9,m=0):
    x=bpy.data.materials.new(name); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; return x
def felt(c,name):
    n=512; r=np.random.default_rng(2); a=cv2.GaussianBlur(r.random((n,n)).astype(np.float32),(0,0),1.2); b=cv2.GaussianBlur(r.random((n,n)).astype(np.float32),(0,0),28); a=(a-a.mean())/a.std(); b=(b-b.mean())/b.std()
    k=np.clip(1+.07*a+.16*b,.4,1.7)[...,None]; v=np.linspace(0,1,n)[:,None,None]; d=np.array([.30,.22,.14])[None,None]
    col=np.array(c)*k; dust=np.clip(.12+.1*b,0,.4)[...,None]*1.; col=col*(1-dust)+d*dust
    s=np.clip(col,0,1)**(1/2.2)*255; f=f'gl/char/_{name}.png'; cv2.imwrite(f,s[...,::-1].astype(np.uint8)); return f
def cloth(c,name):
    n=512; r=np.random.default_rng(5); a=r.random((n,n)).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),sigmaX=.6,sigmaY=2.2)+cv2.GaussianBlur(r.random((n,n)).astype(np.float32),(0,0),sigmaX=2.2,sigmaY=.6); a=(a-a.mean())/a.std(); v=np.linspace(0,1,n)[:,None,None]
    fold=np.sin(np.linspace(0,1,n)*math.tau*7+2*np.sin(np.linspace(0,1,n)*math.tau*2))[None,:,None]; col=np.array(c)[None,None]*(1+.10*a[...,None])*(1+.13*fold*v); d=np.array([.20,.145,.09])[None,None]; k=np.clip((v-.62)/.38,0,1)**2*.42*(1+.25*a[...,None]); col=col*(1-k)+d*k
    f=f'gl/char/_{name}.png'; cv2.imwrite(f,(np.clip(col,0,1)**(1/2.2)*255)[::-1,:,::-1].astype(np.uint8)); return f
def texmat(name,f,nf=None,alpha=False,r=.85):
    x=mt(name,(1,1,1),r); nt=x.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(f)); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs[1],b.inputs['Alpha'])
    if nf: q=nt.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(os.path.abspath(nf)); q.image.colorspace_settings.name='Non-Color'; m=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs[0],m.inputs[1]); nt.links.new(m.outputs[0],b.inputs['Normal'])
    return x
def hat(P,c,arm,name):
    hd=P[P[:,2]>P[:,2].max()-.115]; zt=P[:,2].max(); lo=hd[hd[:,2]<zt-.075]; cx=(lo[:,0].min()+lo[:,0].max())/2; cy=(lo[:,1].min()+lo[:,1].max())/2; rx=(lo[:,0].max()-lo[:,0].min())/2+.008; ry=(lo[:,1].max()-lo[:,1].min())/2+.010
    n=48; V=[];F=[];U=[]; zb=zt-.085; hc=.125+.0
    prof=[(1.02,-.006,'c'),(1.0,.02,'c'),(.97,.05,'c'),(.93,.085,'c'),(.86,.112,'c'),(.72,.127,'c'),(.45,.124,'c'),(.15,.118,'c'),(0.001,.117,'c')]
    br=[(1.01,.0),(1.12,.0),(1.35,.001),(1.62,.005),(1.85,.011),(1.86,.005),(1.6,-.003),(1.3,-.006),(1.02,-.008)]
    def ring(rs,z,brim):
        for i in range(n):
            a=2*math.pi*i/n; ca,sa=math.cos(a),math.sin(a); k=rs; zz=z
            if brim: # curled sides, dipped front
                e=max(0,rs-1.1)/.76; zz+=e**1.6*(.052*abs(ca)**2.2-.022*abs(sa)**3); xx=rx*(1+(rs-1)*(1-.16*abs(ca)*e))*ca; yy=ry*rs*(1+.05*e)*sa
            else:
                xx=rx*rs*ca; yy=ry*rs*sa
                if z>.06: # centre crease & front pinch
                    t=(z-.06)/.067; xx*=1-.20*t*max(0,-sa)**2; 
                    zz-=t*.034*math.exp(-(xx/.028)**2)*(1 if rs<.9 else .5); zz+=t*.012*(-sa)*rs
            V.append((cx+xx,cy+yy,zb+zz)); U.append((i/n*2,z*4+rs*.8))
    for r,z,_ in prof: ring(r,z,False)
    for r,z in br: ring(r,z,True)
    def st(a,m,fl=False):
        for j in range(m-1):
            for i in range(n):
                q=(a+j*n+i,a+j*n+(i+1)%n,a+(j+1)*n+(i+1)%n,a+(j+1)*n+i); F.append(q if not fl else q[::-1])
    st(0,len(prof)); st(len(prof)*n,len(br),True)
    o=mesh('hat',V,F,U,texmat('hat',felt(c,name),r=.95),arm,lambda v:[('Bip01 Head',1.)])
    V=[];F=[]
    for z in(.004,.030):
        for i in range(n): a=2*math.pi*i/n; V.append((cx+rx*1.018*math.cos(a),cy+ry*1.018*math.sin(a),zb+z))
    F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return [o,mesh('band',V,F,None,mt('leather',(.035,.02,.012),.6),arm,lambda v:[('Bip01 Head',1.)])]
def belt(P,arm):
    out=[]; z0=.955; s=P[(abs(P[:,2]-z0)<.03)&(abs(P[:,0])<.24)]; rx=abs(s[:,0]).max()+.012; y0,y1=s[:,1].min()-.012,s[:,1].max()+.012; cy=(y0+y1)/2; ry=(y1-y0)/2; n=44; L=mt('belt',(.075,.038,.018),.55); M=mt('metal',(.55,.42,.22),.3,1); G=mt('steel',(.12,.12,.13),.35,.9); K=mt('grip',(.10,.045,.02),.5)
    W=lambda v:[('Bip01 Pelvis',1.)]; pt=lambda a,z,k=1:(rx*k*math.copysign(abs(math.cos(a))**.85,math.cos(a)),cy+ry*k*math.copysign(abs(math.sin(a))**.85,math.sin(a)),z-.03*max(0,-math.cos(a)))
    V=[pt(2*math.pi*i/n,z,k) for z,k in((z0-.028,1),(z0-.028,1.03),(z0+.028,1.03),(z0+.028,1)) for i in range(n)]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]; out.append(mesh('belt',V,F,None,L,arm,W))
    def cy_(p,q,r0,r1,m,w=W,k=8,nm='c'):
        p,q=Vector(p),Vector(q); d=(q-p).normalized(); a=d.orthogonal().normalized(); b=d.cross(a); V=[]
        for c,r in((p,r0),(q,r1)): V+=[c+(a*math.cos(t*2*math.pi/k)+b*math.sin(t*2*math.pi/k))*r for t in range(k)]
        F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))]; return mesh(nm,V,F,None,m,arm,w)
    for i in range(26):
        a=math.pi*(.08+.84*i/25); p=Vector(pt(a,z0,1.055)); out.append(cy_(p-Vector((0,0,.021)),p+Vector((0,0,.024)),.0052,.0048,M))
    f=Vector(pt(-math.pi/2,z0,1.05)); V=[f+Vector((x,-.004,z)) for x,z in((-.03,-.03),(.03,-.03),(.03,.03),(-.03,.03))]; out.append(mesh('b',V,[(0,1,2,3)],None,M,arm,W,False))
    T=lambda v:[('Bip01 R Thigh',.75),('Bip01 Pelvis',.25)]; h=Vector((-rx-.022,cy-.01,.93)); q=h+Vector((-.03,.035,-.27))
    out.append(cy_(h,q,.045,.026,L,T,12)); g=h+Vector((0,-.004,.0)); out.append(cy_(g-Vector((0,0,.03)),g+Vector((.0,-.01,.05)),.019,.021,G,T,10)); out.append(cy_(g+Vector((0,-.01,.045)),g+Vector((0,-.075,.115)),.017,.023,K,T,10)); out.append(cy_(g+Vector((0,.0,.05)),g+Vector((0,.012,.08)),.006,.004,G,T,6))
    return out
def weave(c,name):
    n=512; r=np.random.default_rng(7); y,x=np.mgrid[0:n,0:n]; g=lambda s:cv2.resize(r.random((max(2,n//s),)*2).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)
    v=.80+.10*np.sin(x*1.57)*np.sin(y*1.57)+.14*(g(2)-.5)+.34*(g(70)-.5)+.16*(g(16)-.5)
    im=np.stack([np.clip(k*1.25,0,1)**(1/2.2)*np.clip(v,0,1.4)**(1/2.2)*255 for k in c[::-1]],2)
    d=np.zeros((n,n),np.uint8)
    for i in range(8):
        for j in range(8):
            p=(int((i+.5*(j%2)+.25)*64),int((j+.5)*64)); cv2.circle(d,p,8,255,2,cv2.LINE_AA); cv2.circle(d,p,3,255,-1,cv2.LINE_AA)
    k=(cv2.GaussianBlur(d,(0,0),.9)/255.*.42*np.clip(.5+g(30),0,1))[...,None]; im=im*(1-k)+np.array((150,176,190))*k; f=f'gl/char/_{name}.jpg'; cv2.imwrite(f,np.clip(im,0,255).astype(np.uint8),[1,88]); return f
def drape(name,Q,c,arm,A,top,bot,off,W,R=22,n=60,cy=0,fold=.004):
    ang=np.arctan2(Q[:,0],-(Q[:,1]-cy)); rad=np.hypot(Q[:,0],Q[:,1]-cy); rr=np.zeros((R,n+1)); zz=np.zeros((R,n+1)); aa=np.linspace(-A,A,n+1)
    for i,a in enumerate(aa):
        t0,b0=top(a),bot(a)
        for j in range(R):
            z=t0+(b0-t0)*j/(R-1); zz[j,i]=z; da=np.abs((ang-a+np.pi)%(2*np.pi)-np.pi); k=(da<.24)&(np.abs(Q[:,2]-z)<.022); rr[j,i]=rad[k].max() if k.any() else np.nan
    for _ in range(60):
        b=np.isnan(rr)
        if not b.any(): break
        p=np.pad(rr,1,constant_values=np.nan); st=np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]); import warnings; warnings.simplefilter('ignore'); m=np.nanmean(st,0); rr[b]=m[b]
    sm=cv2.GaussianBlur(rr.astype(np.float32),(0,0),2.0,borderType=cv2.BORDER_REPLICATE); rr=np.maximum(rr*.35+sm*.65,sm); V=[];U=[]
    # cloth hangs: never tucks back in under what it passed over
    for j in range(1,R): rr[j]=np.maximum(rr[j],rr[j-1]-.0035)
    for j in range(R):
        t=j/(R-1)
        for i,a in enumerate(aa): r=rr[j,i]+off(a,t)+fold*(.25+t)*(math.sin(a*7+1.3*math.sin(a*2.3)+t*2.2)+.5*math.sin(a*15-t*3)); V.append((math.sin(a)*r,cy-math.cos(a)*r,zz[j,i]+.0015*math.sin(a*9))); U.append((a*r*7,zz[j,i]*7))
    F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(R-1) for i in range(n)]
    m=texmat(name,weave(c,name+'%d'%int(c[0]*1000+c[2]*7000)),r=.93); m.use_backface_culling=False; return [mesh(name,V,F,U,m,arm,W)]
def kerchief(P,c,arm):
    hz=P[:,2].max(); q=P[(abs(P[:,2]-(hz-.29))<.03)&(abs(P[:,0])<.09)]; cy=(q[:,1].min()+q[:,1].max())/2; Q=P[(abs(P[:,0])<.17)&(P[:,2]>hz-.56)&(P[:,2]<hz-.2)]
    def W(v): t=min(1,max(0,(hz-.27-v[2])/.10)); return [('Bip01 Neck',.75*(1-t)),('Bip01 Spine2',.25+.75*t)]
    top=lambda a:hz-.262-.020*math.cos(a)
    f=lambda a:max(0,1-abs(a)/1.15)
    return drape('kerchief',Q,c,arm,3.05,top,lambda a:top(a)-.052-.135*f(a)**1.15,lambda a,t:.013+.010*math.sin(min(1,t*3)*math.pi*.5),W,cy=cy,n=84,R=20,fold=.0045)
def mask(P,arm,ms,c):
    hz=P[:,2].max(); q=P[P[:,2]>hz-.22]; cy=(q[:,1].min()+q[:,1].max())/2; o=ms[0]; Q=[]
    for m_ in ms:
        W_=m_.matrix_world; hs={i for p in m_.data.polygons if 'head' in m_.material_slots[p.material_index].name for i in p.vertices}; Q+=[tuple(W_@m_.data.vertices[i].co) for i in hs]
    Q=np.array(Q); Q=Q[(Q[:,2]<hz-.09)&(Q[:,2]>hz-.34)]
    top=lambda a:hz-.120-.040*min(1,abs(a)/1.5)
    return drape('mask',Q,c,arm,1.95,top,lambda a:hz-.235-.075*max(0,1-abs(a)/1.0)**1.2,lambda a,t:.006+.012*t,lambda v:[('Bip01 Head',1.)],cy=cy,n=64,R=24,fold=.003)
def skirt(P,c,arm):
    n=72; V=[];U=[]; s=P[(abs(P[:,2]-.99)<.03)&(abs(P[:,0])<.22)]; rx=abs(s[:,0]).max()+.008; cy=(s[:,1].min()+s[:,1].max())/2; ry=(s[:,1].max()-s[:,1].min())/2+.01; R=16
    for j in range(R):
        t=j/(R-1); z=1.0-.945*t; k=1+.42*min(1,t*4)**.8*.75+.75*t**1.3
        for i in range(n): a=2*math.pi*i/n; w=1+(.045*t+.01)*math.sin(a*13+1.5*math.sin(a*3)); back=1+.25*t*max(0,math.sin(a)); V.append((rx*k*w*math.cos(a),cy+ry*(k*1.12)*w*back*math.sin(a),z)); U.append((i/n*4,t*2))
    F=[(j*n+(i+1)%n,j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n) for j in range(R-1) for i in range(n)]
    F=[q[::-1] for q in F]
    def W(v):
        t=(1.0-v[2])/.945; s=min(1,max(0,.5+v[0]/.22)); th=min(.72,t*1.6)*1; ca=max(0,t-.5)*.7; return [('Bip01 Pelvis',1-th),('Bip01 L Thigh',(th-ca*th)*s),('Bip01 R Thigh',(th-ca*th)*(1-s)),('Bip01 L Calf',ca*th*s),('Bip01 R Calf',ca*th*(1-s))]
    m=mt("skirt",tuple(x*.5 for x in c),.95); return [mesh('skirt',V,F,U,m,arm,W)]
def badge(P,arm):
    s=P[(abs(P[:,0]-.085)<.02)&(abs(P[:,2]-1.33)<.03)]; y=s[:,1].min()-.012; V=[(.085,y-.004,1.33)]; 
    for i in range(12): r=.034 if i%2==0 else .016; V.append((.085+r*math.sin(i*math.pi/6),y+.002,1.33+r*math.cos(i*math.pi/6)))
    return [mesh('badge',V,[(0,1+(i+1)%12,1+i) for i in range(12)]+[(0,1+i,1+(i+1)%12) for i in range(12)],None,mt('metal2',(.75,.62,.32),.28,1),arm,lambda v:[('Bip01 Spine2',1.)],False)]
def coat(P,c,arm):
    n=54; V=[];U=[]; s=P[(abs(P[:,2]-1.0)<.03)&(abs(P[:,0])<.22)]; rx=abs(s[:,0]).max()+.016; cy=(s[:,1].min()+s[:,1].max())/2; ry=(s[:,1].max()-s[:,1].min())/2+.018; R=13; g=.50
    for j in range(R):
        t=j/(R-1); z=1.02-.56*t; k=1+.30*t+.05*math.sin(t*3)
        for i in range(n+1): a=-math.pi/2+g+(math.tau-2*g)*i/n; w=1+.035*t*math.sin(a*9+1.2*math.sin(a*2)); V.append((rx*k*w*math.cos(a),cy+ry*k*w*(1+.25*t*max(0,math.sin(a)))*math.sin(a),z)); U.append((i/n,1-t))
    F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(R-1) for i in range(n)]
    def W(v):
        t=(1.02-v[2])/.56; s=min(1,max(0,.5+v[0]/.20)); th=min(.80,t*1.25); return [('Bip01 Pelvis',1-th),('Bip01 L Thigh',th*s),('Bip01 R Thigh',th*(1-s))]
    m=texmat('coat',cloth(c,'coat%d'%int(c[0]*1000)),r=.95); m.use_backface_culling=False; return [mesh('coat',V,F,U,m,arm,W)]
def do(name):
    d,hc,mode,bl,kc=CH[name]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'rb/{d}/{d}.fbx',use_anim=False)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']
    for k in('body','head'):
        c=tga(d,k+'_color'); n=tga(d,k+'_normal'); z=1024
        cv2.imwrite(f'gl/char/_{name}_{k}.jpg',cv2.resize(recol(c,mode,k=='head'),(z,z),interpolation=cv2.INTER_AREA),[1,90]); cv2.imwrite(f'gl/char/_{name}_{k}n.jpg',cv2.resize(n[...,:3],(z,z),interpolation=cv2.INTER_AREA),[1,90])
    op=tga(d,'opacity_color'); 
    if op is not None: cv2.imwrite(f'gl/char/_{name}_op.png',cv2.resize(op,(1024,1024),interpolation=cv2.INTER_AREA))
    P=[]
    for o in ms:
        for i,s in enumerate(o.material_slots):
            k='head' if 'head' in s.material.name else 'opacity' if 'opacity' in s.material.name else 'body'
            s.material=texmat(name+k,f'gl/char/_{name}_{k}.jpg',f'gl/char/_{name}_{k}n.jpg',r=.62 if k=='head' else .88) if k!='opacity' else texmat(name+k,f'gl/char/_{name}_op.png',alpha=True)
        P+= [tuple(o.matrix_world@v.co) for v in o.data.vertices]
    P=np.array(P); ex=[]
    if name in('lady','widow'): ex+=skirt(P,(.16,.07,.075) if name=='lady' else (.09,.085,.10),arm)
    if name in('out1','out2','out3','boss'): ex+=mask(P,arm,ms,{'out1':(.16,.02,.018),'out2':(.03,.045,.085),'out3':(.06,.055,.05),'boss':(.012,.011,.011)}[name])
    if name=='beard': ex+=badge(P,arm)
    if name in('hero','boss','crowe'): ex+=coat(P,{'hero':(.021,.020,.021),'boss':(.045,.032,.022),'crowe':(.034,.034,.037)}[name],arm)
    if hc: ex+=hat(P,hc,arm,name)
    if bl: ex+=belt(P,arm)
    if kc: ex+=kerchief(P,kc,arm)
    W=arm.matrix_world.copy()
    for o in ex:
        o.parent=arm; o.matrix_parent_inverse=W.inverted(); m=o.modifiers.new('a','ARMATURE'); m.object=arm
    return arm
if __name__=='__main__':
    for n in(sys.argv[1:] or CH):
        arm=do(n); O=[o for o in bpy.data.objects if o.type=='MESH']
        for o in O:
            o.matrix_world=o.matrix_world.copy(); bpy.context.view_layer.update(); w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix()
            if w.to_3x3().determinant()<0: o.data.flip_normals()
        by={}  # one material per look, so each person is one body and a handful of surfaces
        for o in O:
            for sl in o.material_slots:
                m=sl.material; b=m.node_tree.nodes['Principled BSDF']; im=[x.image.name for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image]; k=(tuple(sorted(im)),tuple(round(q,2) for q in b.inputs['Base Color'].default_value),round(b.inputs['Metallic'].default_value,1)); sl.material=by.setdefault(k,m)
        for o in O:
            for u in [u for u in o.data.uv_layers if not u.active_render][::-1]: o.data.uv_layers.remove(u)
            o.data.uv_layers[0].name='UVMap'
        bpy.ops.object.select_all(action='DESELECT'); main=max(O,key=lambda o:len(o.data.vertices))
        for o in O: o.select_set(True)
        bpy.context.view_layer.objects.active=main; bpy.ops.object.join(); main=bpy.context.view_layer.objects.active; bpy.ops.object.material_slot_remove_unused()
        for m in [m for m in main.modifiers if m.type=='ARMATURE'][1:]: main.modifiers.remove(m)
        if not any(m.type=='ARMATURE' for m in main.modifiers): m=main.modifiers.new('a','ARMATURE'); m.object=arm
        me=main.data; pl=[i for i,sl in enumerate(main.material_slots) if not any(x.type=='TEX_IMAGE' for x in sl.material.node_tree.nodes)]
        if len(pl)>1: # small plain parts share one colour chart
            ch=np.zeros((8,128,3),np.uint8)
            for j,i in enumerate(pl): c=main.material_slots[i].material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value; ch[:,j*8:j*8+8]=[int(min(1,c[q])**(1/2.2)*255) for q in(2,1,0)]
            f=f'gl/char/_{n}_gear.png'; cv2.imwrite(f,ch); g=texmat(n+'gear',f,r=.5); g.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.25; main.data.materials.append(g); gi=len(main.material_slots)-1; uv=me.uv_layers.active
            for p in me.polygons:
                if p.material_index in pl:
                    j=pl.index(p.material_index); p.material_index=gi
                    for l in p.loop_indices: uv.data[l].uv=((j*8+4)/128,.5)
            bpy.ops.object.material_slot_remove_unused()
        W=arm.matrix_world.copy(); main.parent=arm; main.matrix_parent_inverse=W.inverted(); print('MATS',n,len(main.material_slots),[s.material.name for s in main.material_slots])
        bpy.ops.export_scene.gltf(filepath=f'gl/char/{n}.glb',export_format='GLB',export_animations=False,export_image_format='WEBP',export_image_quality=82,export_skins=True,export_yup=True); print('OK',n,os.path.getsize(f'gl/char/{n}.glb')//1024)

import bpy, sys, math, numpy as np, cv2, os, glob
from mathutils import Vector, Matrix
CH={ # name:(folder, hat rgb, clothes mode, belt, kerchief)
'hero':('Male_Adult_07',(.10,.065,.04),'warm',1,(.20,.035,.028)),'beard':('Male_Adult_05',(.24,.17,.10),'warm',1,None),'old':('Male_Adult_03',(.05,.045,.04),'grey',0,None),
'farmer':('Male_Adult_14',(.36,.28,.17),'tan',0,(.05,.075,.13)),'banker':('Business_Male_04',(.03,.028,.028),'grey',0,None),'hand':('Wood_Male_01',(.17,.12,.08),'tan',1,(.25,.17,.08)),
'boss':('Gardener_Male_01',(.025,.02,.018),'grey',1,None),'out1':('Male_Adult_12',(.13,.09,.055),'tan',1,None),'out2':('Male_Adult_02',(.06,.05,.045),'warm',1,None),'out3':('Male_Adult_11',(.20,.15,.10),'grey',1,None),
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
def kerchief(P,c,arm):
    r=P[(abs(P[:,2]-1.475)<.02)&(abs(P[:,0])<.10)]; cy=(r[:,1].min()+r[:,1].max())/2; rx=max(.062,abs(r[:,0]).max()+.008); ry=(r[:,1].max()-r[:,1].min())/2+.012; n=60; V=[];U=[]
    pr=[(.95,.045,0),(1.06,.035,.0),(1.12,.012,.2),(1.18,-.012,.6),(1.16,-.03,1.)]
    for j,(k,z,d) in enumerate(pr):
        for i in range(n):
            a=2*math.pi*i/n; f=max(0,-math.sin(a))**6; w=(1-.34*max(0,math.sin(a)+.25)/1.25)+.05*math.sin(a*9+j)*(j>0)+.03*math.sin(a*17+j*2); V.append((rx*k*w*math.cos(a),cy+ry*k*w*math.sin(a)-.018*f*d,1.475+z-.10*f*d+.006*math.sin(a*7+j))); U.append((i/n*3,j*.15))
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]; F=[q[::-1] for q in F]
    m=mt('kerchief',c,.95); m.use_backface_culling=False; return [mesh('kerchief',V,F,U,m,arm,lambda v:[('Bip01 Neck',.55),('Bip01 Spine2',.45)])]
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
def mask(P,arm,ms,c):
    o=ms[0]; me=o.data; me.calc_loop_triangles(); hz=P[:,2].max(); W=o.matrix_world; idx={}; V=[];F=[]
    hg={g.index for g in o.vertex_groups if g.name.startswith('Bip01') and any(k in g.name for k in('Head','Jaw','Lip','lip','Mouth','Caninus','Cheek','Nose','Masseter'))}
    vis=[W@v.co for v in me.vertices]; N=[(W.to_3x3()@v.normal).normalized() for v in me.vertices]; cy=np.mean([v.y for v in vis if v.z>hz-.2])
    top=hz-.128; bot=hz-.262
    for p in me.polygons:
        if 'head' not in o.material_slots[p.material_index].name: continue
        c_=sum((vis[i] for i in p.vertices),Vector())/len(p.vertices); n=sum((N[i] for i in p.vertices),Vector())
        lim=top-.05*max(0,(c_.y-cy+.03)/.1)
        if bot<c_.z<lim and n.dot(Vector((c_.x,c_.y-cy,0)))>0 and c_.y<cy+.05:
            f=[]
            for i in p.vertices:
                if i not in idx: idx[i]=len(V); d=(N[i]+Vector((vis[i].x*4,(vis[i].y-cy)*3,-.15))).normalized(); V.append(vis[i]+d*(.013+.012*max(0,(top-vis[i].z)/.13)))
                f.append(idx[i])
            F.append(tuple(f))
    return [mesh('mask',V,F,None,mt('mask',c,.95),arm,lambda v:[('Bip01 Head',1.)])] if F else []
def badge(P,arm):
    s=P[(abs(P[:,0]-.085)<.02)&(abs(P[:,2]-1.33)<.03)]; y=s[:,1].min()-.012; V=[(.085,y-.004,1.33)]; 
    for i in range(12): r=.034 if i%2==0 else .016; V.append((.085+r*math.sin(i*math.pi/6),y+.002,1.33+r*math.cos(i*math.pi/6)))
    return [mesh('badge',V,[(0,1+(i+1)%12,1+i) for i in range(12)]+[(0,1+i,1+(i+1)%12) for i in range(12)],None,mt('metal2',(.75,.62,.32),.28,1),arm,lambda v:[('Bip01 Spine2',1.)],False)]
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
    if hc: ex+=hat(P,hc,arm,name)
    if bl: ex+=belt(P,arm)
    if kc: ex+=kerchief(P,kc,arm)
    W=arm.matrix_world.copy()
    for o in ex:
        o.parent=arm; o.matrix_parent_inverse=W.inverted(); m=o.modifiers.new('a','ARMATURE'); m.object=arm
    return arm
if __name__=='__main__':
    for n in(sys.argv[1:] or CH):
        do(n); bpy.ops.export_scene.gltf(filepath=f'gl/char/{n}.glb',export_format='GLB',export_animations=False,export_image_format='WEBP',export_image_quality=82,export_skins=True,export_yup=True); print('OK',n,os.path.getsize(f'gl/char/{n}.glb')//1024)

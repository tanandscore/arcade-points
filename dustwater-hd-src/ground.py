import bpy, numpy as np, math
T='/home/claude/dwtown/tex/'
def sn(x,y,seed=0):
    r=np.random.default_rng(seed); o=0
    for k in range(6): a=r.uniform(0,6.28); f=r.uniform(.6,1.5); o=o+np.sin((x*math.cos(a)+y*math.sin(a))*f+r.uniform(0,6.28))
    return o/6
def vn(x,y,seed):
    r=np.random.default_rng(seed); G=r.random((257,257)); G[256]=G[0]; G[:,256]=G[:,0]
    i=np.floor(x).astype(int); j=np.floor(y).astype(int); u=x-i; v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); i%=256; j%=256
    return (G[j,i]*(1-u)+G[j,i+1]*u)*(1-v)+(G[j+1,i]*(1-u)+G[j+1,i+1]*u)*v
def fbm(x,y,s,o=5,rid=False):
    t=0;a=.5;w=0
    for k in range(o):
        n=vn(x,y,s+k); n=1-abs(2*n-1) if rid else n; t=t+a*n; w+=a; a*=.5; x,y=x*1.9+y*.55+7.3,y*1.9-x*.55+3.1
    return t/w
def pd(x,y,P):
    m=np.full(np.shape(x),1e9)
    for (a,b),(c,d) in zip(P,P[1:]):
        dx,dy=c-a,d-b; t=np.clip(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy),0,1); m=np.minimum(m,np.hypot(x-a-dx*t,y-b-dy*t))
    return m
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
RIVER=[(262,600),(215,380),(172,235),(192,95),(188,20),(182,-60),(214,-220),(190,-420),(235,-620)]
RD={'ranch':[(0,-14),(34,-28),(92,-12),(150,18),(168,20),(208,20),(238,62),(276,112),(308,142)],'mine':[(0,60),(-9,90),(-60,124),(-128,168),(-200,226),(-280,286),(-334,318)],'crowe':[(0,-14),(-40,-58),(-140,-112),(-250,-150),(-306,-166)],'loop':[(-250,-150),(-190,-222),(-90,-268),(30,-292),(122,-236),(136,-130),(92,-56),(34,-34)],'gully':[(342,196),(360,262),(338,326),(306,372)]}
BUTTES=[(-20,335,82,84),(-436,392,66,66),(-440,200,58,72),(130,-408,72,74),(425,-280,80,92),(445,245,54,80),(-450,-330,78,82),(-215,372,20,52),(12,-176,17,40),(420,60,34,46),(110,250,15,30),(-300,60,24,38)]
FLAT=[(-95.,150.,16,34,2.2),(332,154,50,98,1.4),(-352,326,34,62,2.6),(-338,-170,40,84,3.0),(300,390,20,44,1.2),(-130,420,15,40,2.0),(-430,60,15,38,1.6),(330,-260,15,40,1.8),(-262,272,6,18,2.0)]
def mesa(x,y):
    r=np.hypot(x,y-30); w=ss(450,590,r); rg=fbm(x/210,y/210,40,6,True); hill=(rg**1.6*96+fbm(x/45,y/45,60,5,True)*18)*w
    m=fbm(x/260+3,y/260+9,50,4)+.10*fbm(x/38,y/38,55,4); e=np.clip((m-.52)/.055,0,1); e=e*e*(3-2*e); far=ss(560,660,r)
    out=hill*(1-.6*e*far)+e*(70+30*vn(x/300,y/300,70))*far
    nz=fbm(x/46,y/46,55,5)-.5; fl=fbm(x/13,y/13,75,4,True); top=0
    for k,(bx,by,R,h) in enumerate(BUTTES):
        d=np.hypot(x-bx,(y-by)*(1.12 if k%2 else .9))+nz*R*.75+fl*R*.10; wl=ss(R+R*.10+3,R-1,d); lo=ss(R*.72,R*.62,d+nz*8); tal=np.clip((R*1.85-d)/(R*.85),0,1)**2.0*h*.34
        top=np.maximum(top,np.maximum(tal,tal*.4+wl*h*(.70+.05*vn(x/20,y/20,71+k))+lo*h*.24))
    return out+top
CAMP=(-95.,150.)
def hgt_old(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); b=hgt0(x,y)
    for a,c,r0,r1,h in FLAT: k=1-ss(r0,r1,np.hypot(x-a,y-c)); b=b*(1-k)+k*(h+.05*sn(x*1.3,y*1.3,21)+.02*sn(x*5,y*5,22))
    dr=pd(x,y,RIVER)+2.2*sn(x/23,y/23,31); k=ss(46,16,dr); b=b*(1-k)+k*(.25+.10*sn(x*.6,y*.6,33)); return b-2.0*ss(12.5,4.5,dr)
def hgt0(x,y):
    d=np.maximum(np.abs(x)-24,0)+np.maximum(np.abs(y-30)-62,0); s=np.clip(d/60,0,1); s2=ss(20,170,d)
    rl=(vn(x/95+4,y/95+9,81)-.42)*17+(vn(x/41,y/41,82)-.5)*5
    q=np.minimum.reduce([pd(x,y,P) for P in RD.values()]); rk=ss(3,16,q); det=s*(2.0*sn(x/18,y/18,1)+1.3*sn(x/7,y/7,2))*(.25+.75*rk)
    base=det+rl*s2+mesa(x,y)
    st=np.clip(1-np.abs(x)/7,0,1)*(np.abs(y-20)<60)
    rut=0
    for c,ph in((-1.9,.3),(-.45,1.1),(.9,2.),(2.35,4.)):
        cc=c+.28*np.sin(y*.16+ph)+.1*np.sin(y*.5+ph*3); rut=rut-.075*np.exp(-((x-cc)/.11)**2)+.03*np.exp(-((np.abs(x-cc)-.2)/.09)**2)
    fine=.028*sn(x*2.2,y*2.2,5)+.014*sn(x*6.1,y*6.1,6)+.008*sn(x*13,y*13,7)
    return base+(rut*(.6+.4*sn(x*.7,y*.35,9))+fine)*np.clip(st*3,0,1)+fine*.5
def grid(xs,ys,name,mat):
    X,Y=np.meshgrid(xs,ys); Z=hgt(X,Y); n,m=X.shape
    v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',(v[f.ravel()][:,:2]).astype(np.float32).ravel())
    me.materials.append(mat); me.shade_smooth(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def gmat():
    m=bpy.data.materials.new('ground'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links; N=nt.nodes.new
    uv=N('ShaderNodeUVMap'); 
    def tx(f,s,cs):
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/s,1/s,1); L.new(uv.outputs[0],mp.inputs[0]); t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+f); t.image.colorspace_settings.name=cs; L.new(mp.outputs[0],t.inputs[0]); return t
    def mix(f,a,c,bt='MIX'):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=bt; 
        if hasattr(f,'node'): L.new(f,x.inputs[0])
        else: x.inputs[0].default_value=f
        for s,k in((a,6),(c,7)):
            if hasattr(s,'node'): L.new(s,x.inputs[k])
            else: x.inputs[k].default_value=s
        return x.outputs[2]
    no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.33; no.inputs['Detail'].default_value=9; L.new(uv.outputs[0],no.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.58; L.new(no.outputs[0],r.inputs[0])
    d=mix(r.outputs[0],mix(1,tx('dirt_d.jpg',3.1,'sRGB').outputs[0],(.62,.60,.58,1),'MULTIPLY'),mix(1,tx('mud_d.jpg',2.3,'sRGB').outputs[0],(1.35,1.2,1.12,1),'MULTIPLY'))
    g=N('ShaderNodeNewGeometry'); sep=N('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],sep.inputs[0]); rr=N('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.72; rr.color_ramp.elements[1].position=.9; L.new(sep.outputs[2],rr.inputs[0])
    d=mix(rr.outputs[0],tx('cliff_d.jpg',22,'sRGB').outputs[0],d); L.new(d,b.inputs['Base Color'])
    nn=mix(r.outputs[0],tx('dirt_n.jpg',3.1,'Non-Color').outputs[0],tx('mud_n.jpg',2.3,'Non-Color').outputs[0]); nm=N('ShaderNodeNormalMap'); nm.inputs[0].default_value=1.2; L.new(nn,nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.95
    return m
def build():
    m=gmat(); a=grid(np.arange(-7.4,7.41,.05),np.arange(-14,58.01,.05),'gstreet',m)
    s=np.sinh(np.linspace(-4.6,4.6,420))/np.sinh(4.6); far=grid(s*900,30+s*900,'gfar',m)
    # punch: lower far mesh under street
    v=np.empty(len(far.data.vertices)*3,np.float32); far.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); k=(np.abs(v[:,0])<7.3)&(v[:,1]>-13.8)&(v[:,1]<57.8); v[k,2]-=.5; far.data.vertices.foreach_set('co',v.ravel()); far.data.update()
    # grass & sage & stones
    r=np.random.default_rng(3); V=[];F=[];C=[]
    def tuft(x,y,z,h,n,col):
        for _ in range(n):
            a=r.uniform(0,6.28); l=h*r.uniform(.6,1.2); w=.006+.004*r.random(); b=r.uniform(.05,.5)*l; px,py=x+r.normal(0,.07),y+r.normal(0,.07); dx,dy=math.cos(a),math.sin(a); i=len(V); k=r.uniform(.7,1.3)
            V.extend([(px-dy*w,py+dx*w,z-.02),(px+dy*w,py-dx*w,z-.02),(px+dx*b*.4+dy*w*.8,py+dy*b*.4-dx*w*.8,z+l*.6),(px+dx*b*.4-dy*w*.8,py+dy*b*.4+dx*w*.8,z+l*.6),(px+dx*b,py+dy*b,z+l)]); F.extend([(i,i+1,i+2,i+3),(i+3,i+2,i+4)]); C.extend([(col[0]*k,col[1]*k,col[2]*k,1)]*5)
    pts=[]
    for _ in range(9000):
        x=r.uniform(-60,60); y=r.uniform(-14,120)
        if abs(x)<19.5 and y<56: 
            if abs(x)<9.8 or r.random()<.5: continue
        if abs(x)<4.6 and y<70: continue
        pts.append((x,y))
    for _ in range(260): s=r.choice((-1,1)); pts.append((s*r.uniform(4.45,4.75),r.uniform(-8,52)))
    for x,y in pts: 
        z=float(hgt(np.float64(x),np.float64(y))); g=r.random(); near=y<60
        if g<.86: tuft(x,y,z,r.uniform(.14,.42),22 if near else 12,(1,.86,.55))
        else: tuft(x,y,z,r.uniform(.4,.75),70 if near else 40,(.55,.62,.44))
    me=bpy.data.meshes.new('grass'); me.from_pydata(V,[],F); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.array(C,np.float32).ravel())
    gm=bpy.data.materials.new('grassm'); gm.use_nodes=True; nt=gm.node_tree; b=nt.nodes['Principled BSDF']; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(.40,.31,.15,1); nt.links.new(vc.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; b.inputs['Transmission Weight'].default_value=0
    me.materials.append(gm); o=bpy.data.objects.new('grass',me); bpy.context.collection.objects.link(o)
    import bmesh
    bm=bmesh.new()
    for _ in range(900):
        x=r.uniform(-5,5) if r.random()<.6 else r.uniform(-40,40); y=r.uniform(-12,60); s=r.uniform(.012,.045) if abs(x)<5 else r.uniform(.04,.3); z=float(hgt(np.float64(x),np.float64(y)))
        if 4.4<abs(x)<20 and y<56: continue
        g=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=s); q=r.uniform(.5,1,3)
        for w in g['verts']: n=1+.25*math.sin(w.co.x/s*2.1+x*9)*math.cos(w.co.y/s*1.7+y); w.co=(w.co.x*q[0]*n+x,w.co.y*q[1]*n+y,w.co.z*q[2]*.7*n+z)
    me=bpy.data.meshes.new('stones'); bm.to_mesh(me); st=bpy.data.materials.new('stone'); st.use_nodes=True; st.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.26,.2,.145,1); st.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95; me.materials.append(st); bpy.context.collection.objects.link(bpy.data.objects.new('stones',me))

import layout as _L
RIVER=_L.RIVER; RD=dict(RD); RD.update({k:_L.RD[k] for k in('ranch','mine','crowe','gully')})
_T=None
def _terr():
    global _T
    if _T is None: _T=np.load('/home/claude/dwtown/gl/terr.npy').astype(float)
    return _T
XR,YR=30.,(-36.,96.)
def hgt(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); T_=_terr(); n=T_.shape[0]; i=np.clip((x/3400+.5)*n-.5,0,n-1.001); j=np.clip((y/3400+.5)*n-.5,0,n-1.001); a=i.astype(int); b=j.astype(int); i=i-a; j=j-b
    z=(T_[b,a]*(1-i)+T_[b,a+1]*i)*(1-j)+(T_[b+1,a]*(1-i)+T_[b+1,a+1]*i)*j
    e=np.minimum(XR-np.abs(x),np.minimum(y-YR[0],YR[1]-y)); k=ss(0,5,e)
    st=np.clip(1-np.abs(x)/7,0,1)*(np.abs(y-20)<60); rut=0
    for c,ph in((-1.9,.3),(-.45,1.1),(.9,2.),(2.35,4.)):
        cc=c+.28*np.sin(y*.16+ph)+.1*np.sin(y*.5+ph*3); rut=rut-.075*np.exp(-((x-cc)/.11)**2)+.03*np.exp(-((np.abs(x-cc)-.2)/.09)**2)
    fine=.028*sn(x*2.2,y*2.2,5)+.014*sn(x*6.1,y*6.1,6)+.008*sn(x*13,y*13,7)
    return z+k*((rut*(.6+.4*sn(x*.7,y*.35,9))+fine)*np.clip(st*3,0,1)+fine*.5)

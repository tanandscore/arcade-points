import sys,time,json,gzip,math; sys.path.insert(0,'/home/claude/rain')
import importlib,kitr,numpy as np,bpy
MOD=sys.argv[2] if len(sys.argv)>2 else 'city'; DAY=len(sys.argv)>3 and sys.argv[3]=='day'; OUT=sys.argv[4] if len(sys.argv)>4 else 'bake'
city=importlib.import_module(MOD)
from mathutils import Vector,Matrix
S=int(sys.argv[1]) if len(sys.argv)>1 else 48
T0=time.time()
SKIP={'glow','sign','glass','storm','water','skylight','far','far2','melt','scar','tent'}
ALB=dict(plain=(.05,.06,.065),gslab=(.10,.14,.145),fulg=(.42,.42,.38),red=(.36,.17,.12),fbrick=(.32,.22,.17),plas=(.42,.39,.34),plas2=(.58,.54,.47),iron=(.16,.14,.12),blue=(.06,.11,.16),rust=(.42,.3,.18),green=(.12,.17,.10),corr=(.5,.55,.55),shut=(.3,.32,.35),dwood=(.2,.08,.05),gwood=(.17,.17,.17),slate=(.36,.34,.31),stone=(.4,.36,.28),stone2=(.35,.35,.35),grate=(.35,.17,.08),asph=(.1,.1,.1),cloth=(.45,.46,.4),trim=(.6,.6,.6),brass=(.5,.36,.18),conc=(.5,.48,.45),ground=(.13,.13,.14),gfloor=(.16,.15,.14))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=S; c.max_bounces=5; c.diffuse_bounces=4; c.use_denoising=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=0
wm=bpy.data.materials.new('white'); wm.use_nodes=True; wm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
def mesh(nm,V,mat,col=None):
    n=len(V)//4; me=bpy.data.meshes.new(nm); me.vertices.add(n*4); me.loops.add(n*4); me.polygons.add(n); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32)); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32)); me.update()
    if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(n*4)].astype(np.float32).ravel())
    me.materials.append(mat); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); return o
D={}
for m,l in kitr.P.items():
    q=np.array([a[0] for a in l]).reshape(-1,3); uv=np.array([a[1] for a in l]).reshape(-1,2); n=np.array([a[2] for a in l]).reshape(-1,3); t=np.array([np.tile(a[3],(4,1)) if np.ndim(a[3])==1 else a[3] for a in l]).reshape(-1,3); sg=np.repeat([a[4] for a in l],4); a=np.repeat([a[5] for a in l],4)
    D[m]=[q,uv,n,t,sg,a,None]
OB=[]
for m,(q,uv,n,t,sg,a,_) in D.items():
    if m in SKIP and m not in('far',): continue
    al=np.array(ALB.get(m,(.1,.12,.13))); mt=bpy.data.materials.new(m); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.0; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; nt.links.new(at.outputs['Color'],b.inputs['Base Color'])
    o=mesh(m,q,mt,np.clip((t if m!='far' else np.ones_like(t))*al,0,.9)); 
    if m=='far': continue
    Q=q.reshape(-1,4,3); ce=Q.mean(1,keepdims=True); fn=np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; sz=np.sqrt(np.linalg.norm(np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1]),axis=1)/2)
    k=np.where(sz>.25,.80,.45)[:,None,None]; V=ce+(Q-ce)*k+(fn*np.minimum(.012,sz*.1+.002)[:,None])[:,None]
    p=mesh(m+'_p',V.reshape(-1,3),wm)
    for x in('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(p,'visible_'+x,False)
    OB.append((m,p))
# light probes
def free(x,y,r=.25):
    for k in kitr.COL:
        if k[0]=='b' and k[1]-r<x<k[3]+r and k[2]-r<y<k[4]+r: return False
        if k[0]=='c' and math.hypot(x-k[1],y-k[2])<k[3]+r*.5: return False
    return True
PX,PY,NX,NY,ST=getattr(city,'PROBE',(-20,-4,85,65,2.0))
PV=[];PI=[]
for j in range(NY):
    for i in range(NX):
        x,y=PX+i*ST,PY+j*ST
        if not(city.inside(x,y) if hasattr(city,'inside') else ((abs(x)<5 and y<93) or(abs(x)<19 and 91<y<125) or(17<x<98 and 98<y<111) or(96<x<148 and 86<y<124))): continue
        if not free(x,y): continue
        for z in(1.0,): PI.append((i,j)); 
        for a in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            n=np.array(a,float); u=np.array([0,0,1.]) if abs(n[2])<.5 else np.array([1.,0,0]); v=np.cross(n,u); cc=np.array([x,y,1.05])+n*.12
            for s,t in((-1,-1),(1,-1),(1,1),(-1,1)): PV.append(cc+.1*(s*u+t*v)*(1))
PV=np.array(PV).reshape(-1,4,3); fn=np.cross(PV[:,2]-PV[:,0],PV[:,3]-PV[:,1]); want=np.tile(np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1.]]),(len(PI),1)); fl=(fn*want).sum(1)<0; PV[fl]=PV[fl][:,::-1]
p=mesh('probe_p',PV.reshape(-1,3),wm)
for x in('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(p,'visible_'+x,False)
OB.append(('probe',p)); print('probes',len(PI))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.55,.75,1.05,1) if DAY else getattr(city,'SKY',(.20,.46,.52,1)); bg.inputs[1].default_value=.55 if DAY else getattr(city,'SKYS',.085)
L=bpy.data.lights.new('sun','SUN'); L.angle=.5; L.color=(.45,.78,.9); L.energy=.10; so=bpy.data.objects.new('sun',L); sc.collection.objects.link(so); so.rotation_euler=Vector((.30,.84,.46) if DAY else (.7,.25,.66)).to_track_quat('Z','Y').to_euler()
if DAY: L.angle=.02; L.color=(1,.80,.58); L.energy=0.; kitr.LAMP.clear(); kitr.AREA.clear()
for p_,col,e,r in kitr.LAMP:
    q=bpy.data.lights.new('l','POINT'); q.color=[min(x,1) for x in col]; q.energy=e*1.6; q.shadow_soft_size=max(r,.08); x=bpy.data.objects.new('l',q); x.location=p_; sc.collection.objects.link(x)
for p_,n,W,H,col,e in kitr.AREA:
    if max(col)<=0: continue
    q=bpy.data.lights.new('a','AREA'); q.shape='RECTANGLE'; q.size=max(W,.1); q.size_y=max(H,.1); q.color=[min(x,1) for x in col]; q.energy=e*2.2; x=bpy.data.objects.new('a',q)
    z=Vector(n); up=Vector((0,0,1)); xx=up.cross(z).normalized(); yy=z.cross(xx); M=Matrix((xx,yy,z)).transposed().to_4x4(); M.translation=Vector(p_)+Vector(n)*.08; x.matrix_world=M; sc.collection.objects.link(x); x.rotation_euler=M.to_euler(); x.location=M.translation
    x.rotation_euler=(Matrix((xx,-yy,-z)).transposed()).to_euler() # area lights shine along -Z
bpy.context.view_layer.update(); print('setup',time.time()-T0,flush=True)
sc.render.bake.use_pass_color=False
R={}
for ps in ((0,1) if DAY else (0,)):
  if ps: bg.inputs[1].default_value=0.; L.energy=7.5
  for m,p in OB:
      t=time.time(); me=p.data; a=me.color_attributes.get('b') or me.color_attributes.new('b','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a; bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active=p
      bpy.ops.object.bake(type='DIFFUSE',pass_filter={'INDIRECT'} if ps else {'DIRECT','INDIRECT'},target='VERTEX_COLORS'); r=np.empty(len(me.vertices)*4,np.float32); me.color_attributes['b'].data.foreach_get('color',r); R[m]=r.reshape(-1,4)[:,:3]+(R[m] if ps else 0); print('B',m,len(me.vertices),round(time.time()-t,1),R[m].mean(0).round(3),np.percentile(R[m],[5,50,95,99.5]).round(3),flush=True)
np.savez('/home/claude/rain/w/'+OUT+'.npz',PI=np.array(PI),**{'R_'+k:v for k,v in R.items()}); print('total',time.time()-T0)

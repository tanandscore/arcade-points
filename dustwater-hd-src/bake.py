import sys,time; sys.path.insert(0,'/home/claude/dwtown')
import kit
_box=kit.box
def shingles2(M,m,x0,x1,ya,za,yb,zb):
    kit.box=lambda m,M,c,s,axis=0,skip='',j=0,rot=None,col=None,scale=2.:_box(m,M,c,s,axis,('-z' if yb>ya else '+z')+' +x -x '+('+y' if yb>ya else '-y'),j,rot,col,scale)
    _sh(M,m,x0,x1,ya,za,yb,zb); kit.box=_box
_sh=kit.shingles; kit.shingles=shingles2
import town, places, ground, bpy, numpy as np, math, json, gzip
from mathutils import Vector
S=int(sys.argv[1]) if len(sys.argv)>1 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); obs=kit.flush('town'); obs+=places.build(); m=ground.gmat()
ys=np.arange(-14,58.01,.12); xs=np.arange(-7.4,7.41,.1); g1=ground.grid(xs,ys,'gstreet',m)
GX=np.linspace(-30,30,201); GY=np.linspace(-36,96,401); g2=ground.grid(GX,GY,'gfar',m)
v=np.empty(len(g2.data.vertices)*3,np.float32); g2.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); k=(abs(v[:,0])<6.7)&(v[:,1]>-13.0)&(v[:,1]<57.0); v[k,2]-=.45; g2.data.vertices.foreach_set('co',v.ravel()); g2.data.update()
q=np.concatenate([np.arange(-560,-128,8),np.arange(-128,128,4),np.arange(128,561,8)]).astype(float); g3=ground.grid(q,q+30,'gocc',m); v=np.empty(len(g3.data.vertices)*3,np.float32); g3.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); v[:,2]-=np.where((abs(v[:,0])<36)&(v[:,1]>-42)&(v[:,1]<102),1.,.12); g3.data.vertices.foreach_set('co',v.ravel()); g3.data.update()
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=S; sc.cycles.max_bounces=5; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=3
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; sk=nt.nodes.new('ShaderNodeTexSky'); T=[e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items]; sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in T else T[0]; sk.sun_disc=False
EL,AZ=math.radians(27),math.radians(232); sk.sun_elevation=EL; sk.sun_rotation=AZ
nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]); bg=nt.nodes['Background']
L=bpy.data.lights.new('sun','SUN'); L.angle=.012; L.color=(1,.80,.57); so=bpy.data.objects.new('sun',L); sc.collection.objects.link(so); d=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
lamps=[]
for p in town.LAMPS:
    q=bpy.data.lights.new('l','POINT'); q.color=(1,.55,.24); q.energy=26; q.shadow_soft_size=.1; x=bpy.data.objects.new('l',q); x.location=(p[0],p[1],p[2]-.06); sc.collection.objects.link(x); lamps.append(x)
for p,e in town.INT:
    q=bpy.data.lights.new('l','POINT'); q.color=(1,.60,.29); q.energy=e; q.shadow_soft_size=.12; x=bpy.data.objects.new('l',q); x.location=p; sc.collection.objects.link(x); lamps.append(x)
wm=bpy.data.materials.new('white'); wm.use_nodes=True; wm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
def proxy(o):
    me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); V=np.empty_like(co); F=[]
    for p in me.polygons:
        ix=list(p.vertices); c=co[ix]; ce=c.mean(0); V[ix]=ce+(c-ce)*.52+np.array(p.normal)*.012; F.append(ix)
    q=bpy.data.meshes.new(o.name+'_p'); q.from_pydata(V.tolist(),[],F); q.materials.append(wm); x=bpy.data.objects.new(o.name+'_p',q); sc.collection.objects.link(x)
    for a in('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(x,'visible_'+a,False)
    return x
SKIP={'leaf','glass','lit','inside','burlap','cliff'}; sfx=lambda o:o.name.split('_',1)[-1]
tg=[(o,proxy(o)) for o in obs if sfx(o) not in SKIP]+[(g1,g1),(g2,g2)]+[(o,o) for o in obs if sfx(o)=='burlap']
def bake(o,nm,types):
    a=o.data.attributes.get(nm) or o.data.color_attributes.new(nm,'FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=o.data.color_attributes[nm]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='DIFFUSE',pass_filter=types,target='VERTEX_COLORS'); r=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes[nm].data.foreach_get('color',r); return r.reshape(-1,4)[:,:3].copy()
R={o.name:0 for o,_ in tg}
def passes(sky,sun,lam,ty,key):
    bg.inputs[1].default_value=sky; L.energy=sun
    for x in lamps: x.hide_render=not lam
    for o,p in tg:
        t=time.time(); r=bake(p,'b',ty)
        if key=='irr': R[o.name]=R[o.name]+r
        else: V[o.name]=r
        print('B',key,o.name,round(time.time()-t,1),r.mean(0),flush=True)
V={}
passes(.22,0,True,{'DIRECT','INDIRECT'},'irr'); passes(0,5.2,False,{'INDIRECT'},'irr'); sc.cycles.samples=16; passes(0,5.2,False,{'DIRECT'},'vis')
# ---- pack
out=bytearray(); man={'seats':[list(map(float,q)) for q in town.SEATS],'col':[[round(a,2),round(-b,2),round(c,2)] for a,b,c in town.COL],'grid':[201,401,-30,-36,60,132],'rocks':[[round(float(q),2) for q in r] for r in town.ROCKS],'trees':[[round(float(q),2) for q in r] for r in town.TREES],'plat':[[round(float(a),2),round(-float(d),2),round(float(c),2),round(-float(b),2),round(float(h),2)] for a,b,c,d,h in places.PLAT],'box':[[round(float(a),2),round(-float(d),2),round(float(c),2),round(-float(b),2),k] for a,b,c,d,k in places.BOX],'fires':[[round(a,2),round(-b,2)] for a,b in places.FIRES],'sun':list(d),'parts':[],'lamps':[list(p) for p in town.LAMPS]}
def put(a):
    while len(out)%4: out.append(0)
    o=len(out); out.extend(a.tobytes()); return [o,a.size]
for o in [o for o in obs if sfx(o) not in('cliff','leaf')]+[g1,g2]:
    me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    no=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
    me.calc_loop_triangles(); tri=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tri)
    vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); U=np.zeros((n,2),np.float32); U[vi]=uv.reshape(-1,2)
    C=np.ones((n,3),np.float32)
    if 'Col' in me.color_attributes: c=np.empty(len(me.loops)*4,np.float32); me.color_attributes['Col'].data.foreach_get('color',c); C[vi]=c.reshape(-1,4)[:,:3]
    ir=R.get(o.name); ir=ir if ir is not None and not isinstance(ir,int) else np.tile(np.array([[.22,.22,.24]],np.float32),(n,1))
    if o.name not in('gstreet','gfar') and len(ir)==n and n%4==0 and len(me.polygons)*4==n:
        q=ir.reshape(-1,4,3); mx=q.max(1,keepdims=True); ir=np.maximum(q,mx*.55).reshape(-1,3)
    if sfx(o)=='brick': f=np.median(ir,0); bad=ir.sum(1)<f.sum()*.35; ir[bad]=f*.55
    vs=V.get(o.name)
    if vs is not None: nl=np.clip(no@np.array(d),.02,1); vis=np.clip(vs.max(1)/(5.2/math.pi*nl),0,1); vis=np.where(no@np.array(d)<=.03,0,vis)
    else: vis=np.ones(n)
    if not isinstance(ir,np.ndarray): ir=np.ones((n,3))*.2
    yup=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)
    P=yup(co); lo=P.min(0); ex=np.maximum(P.max(0)-lo,1e-3); u0=U.min(0); ue=np.maximum(U.max(0)-u0,1e-4)
    big=o.name=='gfar'
    e={'name':o.name.replace('town_',''),'n':n,'lo':lo.tolist(),'ex':ex.tolist(),'uv':[*u0.tolist(),*ue.tolist()],'big':bool(big)}
    if big: e['p']=put(P.astype(np.float32))
    else: q=np.zeros((n,4),np.uint16); q[:,:3]=np.round((P-lo)/ex*65535); e['p']=put(q)
    q=np.zeros((n,4),np.int8); q[:,:3]=np.round(yup(no)*127); e['nm']=put(q)
    e['u']=put(U.astype(np.float32) if big or o.name=='gstreet' else np.round((U-u0)/ue*65535).astype(np.uint16)); e['uf']=bool(big or o.name=='gstreet')
    q=np.zeros((n,4),np.uint8); q[:,:3]=np.round(np.clip(C/1.6,0,1)*255); q[:,3]=np.round(vis*255); e['c']=put(q)
    q=np.zeros((n,4),np.uint8); q[:,:3]=np.round(np.sqrt(np.clip(ir/2,0,1))*255); e['i']=put(q)
    e['x']=put(tri.astype(np.uint32)); man['parts'].append(e); print('P',e['name'],n,len(tri)//3,ir.mean(0),vis.mean())
import solid
SP=[]
for o in obs:
    if sfx(o) in('leaf','cliff','inside','lit'): continue
    me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); me.calc_loop_triangles(); tri=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tri); SP.append((co.reshape(-1,3).astype(float),tri.reshape(-1,3)))
ix,iy,lo,hi,fl=solid.raster(SP,.125,ground.hgt); iz=(-iy-1).astype(np.int16); od=np.lexsort((ix,iz,ix//128,iz//128)); man['solid']=[put(a[od]) for a in(ix,iz,lo,hi,fl)]; print('SOLID',len(ix))
open('gl/town.bin.gz','wb').write(gzip.compress(bytes(out),7)); json.dump(man,open('gl/town.json','w')); import os; print('SIZE',len(out)>>20,os.path.getsize('gl/town.bin.gz')>>20)
np.save('lamps.npy',np.array(town.LAMPS))

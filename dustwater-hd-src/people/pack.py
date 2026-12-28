import bpy,math,numpy as np,os
from mathutils import Vector,Matrix
def load(f): 
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o.type=='MESH']
def world(o): m=o.matrix_world.copy(); o.parent=None; o.matrix_world=Matrix(); o.data=o.data.copy(); o.data.transform(m)
def P(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def take(objs,name,H,barkkey,maxbark):
    for o in objs: world(o)
    b=[o for o in objs if barkkey in o.data.materials[0].name.lower()]; l=[o for o in objs if o not in b]; out=[]
    for k,g in(('b',b),('l',l)):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active=g[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=o.data.name=name+k; out.append(o)
    if name[0]=='o':
        o=out[1]; q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); pp=P(o); pc=P(out[0]); cz=pc[pc[:,2]<pc[:,2].min()+.1].mean(0); c0=Vector((float(cz[0]),float(cz[1]),0)); q.data.transform(Matrix.Translation(c0)@Matrix.Rotation(1.15,4,'Z')@Matrix.Scale(.93,4)@Matrix.Translation(-c0)); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); q.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
    A=np.concatenate([P(o) for o in out]); z0=P(out[0])[:,2].min(); h=A[:,2].max()-z0; pb=P(out[0]); q=pb[pb[:,2]<z0+h*.06]; c=(q.min(0)+q.max(0))/2; s=H/h
    for o in out: o.data.transform(Matrix.Scale(s,4)@Matrix.Translation(Vector((-c[0],-c[1],-z0))))
    n=len(out[0].data.polygons)
    if n>maxbark: m=out[0].modifiers.new('d','DECIMATE'); m.ratio=maxbark/n; bpy.context.view_layer.objects.active=out[0]; bpy.ops.object.modifier_apply(modifier='d')
    pl=P(out[1]); R=np.hypot(pl[:,0],pl[:,1]); print(name,'bark',len(out[0].data.polygons),'leaf',len(out[1].data.polygons),'width',round(2*np.percentile(R,99)/H,2)); return out
def shoot(objs,name,H,wf):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=40; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    if not sc.world: w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.15
    for o in bpy.data.objects: o.hide_render=o not in objs
    for o in objs:
        for m in o.data.materials:
            for x in m.node_tree.nodes:
                if x.type=='BSDF_PRINCIPLED': x.inputs['Specular IOR Level'].default_value=0; [m.node_tree.links.remove(l) for l in list(x.inputs['Roughness'].links)+list(x.inputs['Metallic'].links)]; x.inputs['Roughness'].default_value=1; x.inputs['Metallic'].default_value=0
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.sensor_fit='HORIZONTAL'; c.ortho_scale=H*wf; co=bpy.data.objects.new('c',c); co.location=(0,-60,H*.5); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=1024; sc.render.resolution_y=int(1024/wf); sc.render.filepath=f'/tmp/imp_{name}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co)
def save(objs,f):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_image_format='WEBP',export_image_quality=84,export_materials='EXPORT',export_vertex_color='NONE')
def small(n):
    for i in bpy.data.images:
        if i.size[0]>n: i.scale(n,int(n*i.size[1]/i.size[0]))
O=load('firs.glb'); sel=[]
for k,nm in(('Christmas tree_LOD2','f0'),('Christmas tree_2_LOD2','f1')): sel+=take([o for o in O if o.name.startswith(k)],nm,10,'bark',900)
small(1024); save(sel,'firs_g.glb'); shoot(sel[:2],'0',10,1.0); shoot(sel[2:],'1',10,1.0)
O=load('oaks.glb'); T=sorted([o for o in O if 'leaf' not in o.name],key=lambda o:-(max((o.matrix_world@Vector(c)).z for c in o.bound_box))); print([(o.name,len(o.data.polygons)) for o in T]); base={}
for t in T: V=np.array([t.matrix_world@v.co for v in t.data.vertices]); base[t.name]=V
G={t.name:[t] for t in T}
from scipy.spatial import cKDTree
KT={n:cKDTree(v) for n,v in base.items()}
for o in O:
    if o in T: continue
    V=np.array([o.matrix_world@v.co for v in o.data.vertices]); r={n:k.query(V)[0].min() for n,k in KT.items()}; G[min(r,key=r.get)].append(o)
sel=[]
for i,t in enumerate(T[:2]): sel+=take(G[t.name],'o%d'%i,7,'bark',2600)
small(1024); save(sel,'oaks_g.glb'); shoot(sel[:2],'2',7,1.0); shoot(sel[2:],'3',7,1.0)
O=load('grass6.glb'); 
for o in O: world(o)
A=P(O[0]); s=1/(A[:,2].max()-A[:,2].min()); 
for o in O: o.data.transform(Matrix.Scale(s,4)@Matrix.Translation(Vector((0,0,-A[:,2].min()))))
# a tuft: only the blades that start near the middle
import bmesh
def tuft(cx,cy,r,nm):
    o=O[0].copy(); o.data=O[0].data.copy(); bpy.context.scene.collection.objects.link(o); b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); seen=set(); kill=[]
    for v in b.verts:
        if v.index in seen: continue
        st=[v]; isl=[]; seen.add(v.index)
        while st:
            q=st.pop(); isl.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
        lo=min(isl,key=lambda q:q.co.z).co
        if math.hypot(lo.x-cx,lo.y-cy)>r: kill+=isl
    bmesh.ops.delete(b,geom=kill,context='VERTS'); b.to_mesh(o.data); b.free(); o.data.transform(Matrix.Translation(Vector((-cx,-cy,0)))); print(nm,len(o.data.polygons)); shoot([o],nm,1.35,1.0); return o
tuft(.1,.1,.30,'g5'); tuft(-.5,.3,.24,'g6')

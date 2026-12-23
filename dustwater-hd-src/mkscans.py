import bpy,sys,math,numpy as np,os
from scans import load
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
J=[ # name, source, object key, solid tris, leaf tris, leaf material key
('bA','namaqualand_boulder_02','',1000,0,''),('bB','namaqualand_boulder_03','',1100,0,''),('bC','namaqualand_boulder_04','',1100,0,''),('bD','namaqualand_boulder_05','',800,0,''),('bE','namaqualand_boulder_06','',1500,0,''),('cA','namaqualand_cliff_01','',2300,0,''),('cB','namaqualand_cliff_02','',5200,0,''),('fA','rock_face_01','',2200,0,''),
('sA','searsia_lucida','lucida_a',1500,7000,'leaves|twigs'),('sC','searsia_lucida','lucida_d',700,3600,'leaves|twigs'),('oA','othonna_cerarioides','_b_',9e9,0,''),('oA','othonna_cerarioides','_c',1500,3000,'leaves'),('oE','othonna_cerarioides','_e',600,1300,'leaves'),('rA','wild_rooibos_bush','bush_a',300,3600,'leaves|twigs'),('rC','wild_rooibos_bush','bush_c',200,1800,'leaves|twigs'),('uA','shrub_02','_a',0,3600,'shrub'),('uC','shrub_02','_d',0,3000,'shrub'),
('qA','quiver_tree_01','',2400,5200,'leaf'),('log','dead_tree_trunk','',900,0,''),('dq','dead_quiver_trunk','',900,0,''),('br','dry_branches_medium_01','_a',900,0,''),
('barrel','wine_barrel_01','',2200,0,''),('crate','wooden_crate_02','',1500,0,''),('bucket','wooden_bucket_01','',1000,0,''),('lamp','Lantern_01','',2600,0,''),('wlamp','wooden_lantern_01','',2000,0,''),('hatchet','hatchet','',900,0,''),('chest','treasure_chest','',2800,0,''),('stove','barrel_stove','',2200,0,''),('stool','folding_wooden_stool','',1500,0,''),('rocker','Rockingchair_01','',2600,0,'')]
rng=np.random.default_rng(5); out=[]
def islands(me,faces):
    par=np.arange(len(me.vertices))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for p in faces:
        v=me.polygons[p].vertices; r=f(v[0])
        for q in v[1:]: par[f(q)]=r
    d={}
    for p in faces: d.setdefault(f(me.polygons[p].vertices[0]),[]).append(p)
    return list(d.values())
for nm,src,key,ns,nl,lk in J:
    if ns>1e8 or (lk and nm!='zz') or nm in('cB',): continue
    obs=load(src); K=[o for o in obs if key in o.name]
    for o in obs:
        if o not in K: bpy.data.objects.remove(o)
    parts=[]
    for o in K:
        o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix()
        if lk:
            import re
            lm={i for i,m in enumerate(o.data.materials) if re.search(lk,m.name)}; me=o.data; fs=[p.index for p in me.polygons if p.material_index in lm]; tr=lambda L:sum(len(me.polygons[p].vertices)-2 for p in L)
            I=islands(me,fs); tot=tr(fs); fr=min(1,nl/tot); order=rng.permutation(len(I)); keep=[];n=0
            for k in order:
                t=tr(I[k]); 
                if n+t>nl*1.05: continue
                keep.append(k); n+=t
            sc=min(2.4,(tot/max(n,1))**.5*.92); ks={p for k in keep for p in I[k]}; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
            for k in keep:
                vs=sorted({v for p in I[k] for v in me.polygons[p].vertices}); c=co[vs]; z=c[np.argmin(np.hypot(c[:,0]-0,c[:,1]-0))]; co[vs]=z+(c-z)*sc
            me.vertices.foreach_set('co',co.ravel()); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[p] for p in fs if p not in ks],context='FACES'); bm.to_mesh(me); bm.free()
            # solid part separately
            if len(lm)<len(me.materials) and ns:
                import bmesh
                o2=o.copy(); o2.data=me.copy(); bpy.context.collection.objects.link(o2)
                for ob,inv in((o,True),(o2,False)):
                    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.material_index in lm)!=inv],context='FACES'); bm.to_mesh(ob.data); bm.free()
                parts+=[(o,0),(o2,ns)]
            else: parts.append((o,0))
        else: parts.append((o,ns))
    tt=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o,k in parts if k)
    for o,k in parts:
        if k and tt>k: m=o.modifiers.new('d','DECIMATE'); m.ratio=max(.004,k/tt)
    dg=bpy.context.evaluated_depsgraph_get()
    for o,k in parts:
        if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    bpy.ops.object.select_all(action='DESELECT')
    for o,_ in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0][0]
    if len(parts)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=nm; o.data.name=nm; co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); lo,hi=co.min(0),co.max(0); base=co[co[:,2]<lo[2]+.12*(hi[2]-lo[2])]; c=base[:,:2].mean(0) if nm[0] in 'soruq' and nm not in('stove','stool','rocker') else (lo+hi)[:2]/2
    o.data.transform(Matrix.Translation((-c[0],-c[1],-lo[2]))); out.append(o); print(nm,sum(len(p.vertices)-2 for p in o.data.polygons),(hi-lo).round(2),flush=True)
for im in bpy.data.images:
    if im.size[0]==0: continue
    n=im.name.lower(); s=1024 if('diff' in n or 'col' in n or 'nor' in n) else 512
    if any(k in n for k in('barrel','crate','bucket','lantern','hatchet','stool','rocking','stove','chest','branches','twig','trunk')): s//=2
    if im.size[0]>s: im.scale(s,s)
bpy.ops.export_scene.gltf(filepath='gl/h/scan.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=80,export_yup=True,export_animations=False); print('SIZE',os.path.getsize('gl/h/scan.glb')/1e6,len(bpy.data.images))

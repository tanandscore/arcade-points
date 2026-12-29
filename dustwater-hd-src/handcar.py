# railway handcar (DmitryO, CC BY): split into iron, wood, wheels and the pumping beam, thinned for the game
import bpy,bmesh,sys,numpy as np
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/mnt/user-data/uploads/Downloads/Tap&Score Games/dustwater-scans/handcar.glb')
bm=bmesh.new()
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    m=o.data;m.transform(o.matrix_world);bm.from_mesh(m)
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-3);bm.verts.ensure_lookup_table()
S=.0254;lab={};C=[]
for v in bm.verts:
    if v in lab:continue
    st=[v];lab[v]=len(C);c=[]
    while st:
        a=st.pop();c.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in lab:lab[b]=len(C);st.append(b)
    C.append(c)
P=[np.array([v.co[:] for v in c]) for c in C]
allv=np.concatenate(P);print('all',allv.min(0),allv.max(0),len(C))
if 'list' in sys.argv:
    for i in sorted(range(len(C)),key=lambda i:-P[i][:,2].max())[:70]:print(i,len(C[i]),P[i].min(0).round(1),P[i].max(0).round(1))
    sys.exit()
def kind(i):
    a,b=P[i].min(0),P[i].max(0);n=len(C[i]);c=(a+b)/2
    if a[2]>22.5 and b[2]>24.3 and (b[0]-a[0]>10 or abs(c[0])>10 or i in(117,109)):return 'lever'
    if n>5000 and b[2]<0:return 'wheel'
    if n<=8:return 'deck' if (b-a).max()>9 else 'body'
    return 'body'
K={i:kind(i) for i in range(len(C))}
for k in('lever','wheel','deck'):print(k,[(i,len(C[i]),P[i].min(0).round(),P[i].max(0).round()) for i in K if K[i]==k][:12])
cen=[0,7.19,0]
def part(name,ids,tris,mat,org=(0,0,0)):
    ids=set(ids);b=bm.copy();b.verts.ensure_lookup_table();bm.verts.ensure_lookup_table()
    bm.verts.index_update();L=[lab[v] for v in bm.verts]
    bmesh.ops.delete(b,geom=[v for v in b.verts if L[v.index] not in ids],context='VERTS')
    for v in b.verts:v.co=(v.co.__class__((v.co.x-cen[0]-org[0],v.co.y-cen[1]-org[1],v.co.z+24.75-org[2])))*S
    bmesh.ops.triangulate(b,faces=b.faces)
    m=bpy.data.meshes.new(name);b.to_mesh(m);b.free();o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);m.transform(Matrix.Rotation(-np.pi/2,4,'Z'))
    n=len(m.polygons)
    if n>tris:
        d=o.modifiers.new('d','DECIMATE');d.ratio=tris/n
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    if n>tris:bpy.ops.object.modifier_apply(modifier='d')
    m.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    bpy.ops.object.shade_smooth_by_angle(angle=.7)
    uv=m.uv_layers.new(name='u')
    for p in m.polygons:
        a=max(range(3),key=lambda i:abs(p.normal[i]))
        for l in p.loop_indices:
            c=m.vertices[m.loops[l].vertex_index].co;uv.data[l].uv=((c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y))
    print(name,n,'->',len(m.polygons));return o
W=[i for i in K if K[i]=='wheel'];pv=[0,7.19-7.19,25.9+24.75]
part('lever',[i for i in K if K[i]=='lever'],1600,'iron',(0,0,pv[2]))
bod=[i for i in K if K[i]=='body']
wood=[i for i in bod if len(C[i])<=80 and (P[i].max(0)-P[i].min(0)).max()>14]
part('iron',[i for i in bod if i not in wood],4200,'iron')
part('wood',wood+[i for i in K if K[i]=='deck'],2600,'wood')
# one axle with its two wheels, centred on itself
w=[i for i in W];cx=sorted({round(float((P[i].min(0)+P[i].max(0))[0]/2)) for i in w});print('axles',cx)
part('wheel',[i for i in w if (P[i].min(0)+P[i].max(0))[0]/2<0],2600,'iron',((P[w[0]].min(0)+P[w[0]].max(0))[0]/2 if (P[w[0]].min(0)+P[w[0]].max(0))[0]<0 else cx[0],0,(P[w[0]].min(0)+P[w[0]].max(0))[2]/2+24.75))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath='/home/claude/dwtown/web/public/c/handcar.glb',export_format='GLB',export_yup=True)

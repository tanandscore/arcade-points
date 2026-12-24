import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1])
for o in bpy.data.objects:
    if o.type=='MESH': print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials],'vg',len(o.vertex_groups),[round(v,2) for v in (o.matrix_world@o.data.vertices[0].co)])
    elif o.type=='ARMATURE': print('ARM',o.name,len(o.data.bones),[b.name for b in o.data.bones][:140])
for m in bpy.data.materials: print(m.name,m.blend_method if hasattr(m,'blend_method') else '',[ (n.image.name,tuple(n.image.size)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
print([a.name for a in bpy.data.actions])
import mathutils
co=[o.matrix_world@mathutils.Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box]; lo=[min(c[i] for c in co) for i in range(3)]; hi=[max(c[i] for c in co) for i in range(3)]; print('BB',lo,hi)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.resolution_x=int(sys.argv[3]) if len(sys.argv)>3 else 900; sc.render.resolution_y=900
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3; lo_=bpy.data.objects.new('s',l); lo_.rotation_euler=(.9,.2,.6); sc.collection.objects.link(lo_)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; H=hi[2]-lo[2]; c.ortho_scale=max(H,hi[0]-lo[0])*1.08; co_=bpy.data.objects.new('c',c); sc.collection.objects.link(co_); sc.camera=co_
a=float(sys.argv[4]) if len(sys.argv)>4 else .35
import math
ctr=mathutils.Vector([(lo[i]+hi[i])/2 for i in range(3)]); d=mathutils.Vector((math.sin(a),-math.cos(a),.05)); co_.location=ctr+d*H*4; co_.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.clip_end=H*20
sc.render.filepath=sys.argv[2]; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)

# render any glb upright with its skeleton evaluated: rend.py in out [angle] [zoomtop]
import bpy,sys,math,mathutils
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); a=float(sys.argv[3]) if len(sys.argv)>3 else .4
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
dg=bpy.context.evaluated_depsgraph_get(); P=[]
import numpy as np
for o in bpy.data.objects:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; P.append(v); print('EV',o.name,len(m.polygons),v.min(0).round(2),v.max(0).round(2),[x.name for x in o.data.materials])
V=np.concatenate(P); lo,hi=np.percentile(V,.2,0),np.percentile(V,99.8,0)
if len(sys.argv)>4: lo[2]=hi[2]-(hi[2]-lo[2])*float(sys.argv[4])
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=700; sc.render.resolution_y=900
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.65,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3; L=bpy.data.objects.new('s',l); L.rotation_euler=(.9,.2,.6); sc.collection.objects.link(L)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(hi[2]-lo[2],(hi[0]-lo[0])*1.28)*1.05; C=bpy.data.objects.new('c',c); sc.collection.objects.link(C); sc.camera=C; d=mathutils.Vector((math.sin(a),-math.cos(a),.06)); S=float(np.max(hi-lo)); C.location=mathutils.Vector(((lo+hi)/2).tolist())+d*S*4; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.clip_end=S*20; c.clip_start=S*.01
sc.render.filepath=sys.argv[2]; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)

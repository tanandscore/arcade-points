import bpy,math
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='src/durn.glb'); M=[o for o in bpy.context.scene.objects if o.type=='MESH']
import numpy as np
o=M[0]; bpy.context.view_layer.update(); V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); print('bb',V.min(0),V.max(0))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.render.resolution_x=700; sc.render.resolution_y=1000
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.6
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.0; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
for n,p,r in(('f',(0,-5,0),(math.pi/2,0,0)),('s',(-5,0,0),(math.pi/2,0,-math.pi/2)),('b',(0,5,0),(math.pi/2,0,math.pi))): co.location=p; co.rotation_euler=r; sc.render.filepath=f'/tmp/dv_{n}.png'; bpy.ops.render.render(write_still=True)

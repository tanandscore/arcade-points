import bpy,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for i,n in enumerate(['hero','beard','old','farmer','banker','hand','lady','widow']):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'gl/char/{n}.glb')
    for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.location.x+=i*1.05
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.65,1)
L=bpy.data.lights.new('s','SUN'); L.energy=4; L.color=(1,.85,.66); o=bpy.data.objects.new('s',L); o.rotation_euler=(.9,0,-.7); sc.collection.objects.link(o)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=8.6; co=bpy.data.objects.new('c',c); co.location=(3.67,-9,1.05); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=1900; sc.render.resolution_y=480; sc.render.filepath='/tmp/ch.png'; sc.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)

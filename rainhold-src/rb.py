import bpy,sys,math,mathutils
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=700; sc.render.resolution_y=900
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.65,1)
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
l=bpy.data.lights.new('s','SUN'); l.energy=3; L=bpy.data.objects.new('s',l); L.rotation_euler=(.9,.2,.6); sc.collection.objects.link(L)
a=float(sys.argv[3]); z,s=float(sys.argv[4]),float(sys.argv[5]); c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=s; C=bpy.data.objects.new('c',c); sc.collection.objects.link(C); sc.camera=C; d=mathutils.Vector((math.sin(a),-math.cos(a),.06)); C.location=mathutils.Vector((0,0,z))+d*6; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=sys.argv[2]; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)

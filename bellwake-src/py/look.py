import bpy,sys,math,mathutils
f=sys.argv[1]; out=sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f)
H=float(sys.argv[3]) if len(sys.argv)>3 else 1.8
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=True; sc.render.resolution_x=520; sc.render.resolution_y=760; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.5; L=bpy.data.objects.new('s',l); L.rotation_euler=(.9,.1,.5); sc.collection.objects.link(L)
c=bpy.data.cameras.new('c'); C=bpy.data.objects.new('c',c); sc.collection.objects.link(C); sc.camera=C; c.type='ORTHO'
from PIL import Image
im=[]
for k,(a,z,s) in enumerate([(0,.5,1.12),(math.pi*.8,.5,1.12),(1.2,.5,1.12),(.35,.92,.30)]):
    c.ortho_scale=s*H; d=mathutils.Vector((math.sin(a),-math.cos(a),.05)); C.location=mathutils.Vector((0,0,z*H))+d*8; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/l{k}.png'; bpy.ops.render.render(write_still=True); im.append(Image.open(f'/tmp/l{k}.png').convert('RGB'))
W=Image.new('RGB',(sum(i.width for i in im),760)); x=0
for i in im: W.paste(i,(x,0)); x+=i.width
W.save(out,quality=88)

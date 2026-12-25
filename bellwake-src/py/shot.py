import bpy,sys,math,mathutils
f,out=sys.argv[1:3]; views=[tuple(map(float,v.split(','))) for v in sys.argv[3:]]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
P=[o.matrix_world@mathutils.Vector(c) for o in sc.objects if o.type=='MESH' for c in o.bound_box]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]; c=mathutils.Vector([(a+b)/2 for a,b in zip(lo,hi)]); R=max(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])
print('box',[round(x,2) for x in lo],[round(x,2) for x in hi])
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.render.resolution_x=760; sc.render.resolution_y=560; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3; L=bpy.data.objects.new('s',l); L.rotation_euler=(.8,.2,.6); sc.collection.objects.link(L)
cm=bpy.data.cameras.new('c'); C=bpy.data.objects.new('c',cm); sc.collection.objects.link(C); sc.camera=C; cm.type='ORTHO'; cm.clip_end=1000
from PIL import Image
im=[]
for k,(az,el,s) in enumerate(views):
    a,e=math.radians(az),math.radians(el); d=mathutils.Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); cm.ortho_scale=R*s; C.location=c+d*R*3; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/q{k}.png'; bpy.ops.render.render(write_still=True); im.append(Image.open(f'/tmp/q{k}.png').convert('RGB'))
W=Image.new('RGB',(760*len(im),560)); [W.paste(i,(760*k,0)) for k,i in enumerate(im)]; W.save(out,quality=88)

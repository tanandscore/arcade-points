# quick look at a scan in true metres: py pic.py src.glb out.jpg scale az,el,zoom ...
import sys; sys.path.insert(0,'/home/claude/bell/py')
import bpy,math,mathutils
f,out,s=sys.argv[1],sys.argv[2],float(sys.argv[3]); views=[tuple(map(float,v.split(','))) for v in sys.argv[4:]]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
import numpy as np
ms=[o for o in sc.objects if o.type=='MESH']; P=np.array([o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box]); r=bpy.data.objects.new('r',None); sc.collection.objects.link(r)
for o in ms: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mathutils.Matrix.Scale(s,4)@mw
lo,hi=P.min(0)*s,P.max(0)*s; c=mathutils.Vector((lo+hi)/2); R=max(hi-lo); print('box',lo.round(2),hi.round(2))
sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=True; sc.render.resolution_x=700; sc.render.resolution_y=520; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1.1,1)
l=bpy.data.lights.new('s','SUN'); l.energy=2.5; L=bpy.data.objects.new('s',l); L.rotation_euler=(.6,.2,.6); sc.collection.objects.link(L)
cm=bpy.data.cameras.new('c'); C=bpy.data.objects.new('c',cm); sc.collection.objects.link(C); sc.camera=C; cm.type='ORTHO'; cm.clip_end=R*10
from PIL import Image
im=[]
for k,(az,el,z) in enumerate(views):
    a,e=math.radians(az),math.radians(el); d=mathutils.Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); cm.ortho_scale=R*z*1.1; C.location=c+d*R*3; C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/tmp/pq.png'; bpy.ops.render.render(write_still=True); im.append(Image.open('/tmp/pq.png').convert('RGB'))
W=Image.new('RGB',(700*len(im),520)); [W.paste(i,(700*k,0)) for k,i in enumerate(im)]; W.save(out,quality=88)

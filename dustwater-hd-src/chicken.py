import bpy,numpy as np,cv2,os
from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath='rb/chicken/Bird_Chicken_White_01.fbx',use_anim=False)
a=np.array(Image.open('rb/chicken/chicken_white_color.tga'))[...,:3]; cv2.imwrite('gl/h/_ch.jpg',cv2.resize(a[...,::-1],(512,512),interpolation=cv2.INTER_AREA))
for o in list(bpy.data.objects):
    if o.type=='EMPTY': bpy.data.objects.remove(o)
for m in bpy.data.materials:
    m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath('gl/h/_ch.jpg')); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95; b.inputs['Metallic'].default_value=0
    for l in list(b.inputs['Alpha'].links)+list(b.inputs['Normal'].links): nt.links.remove(l)
bpy.ops.export_scene.gltf(filepath='gl/h/chicken.glb',export_format='GLB',export_image_format='WEBP',export_animations=False); print(os.path.getsize('gl/h/chicken.glb')>>10)

import bpy,numpy as np,os,cv2
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='horse_src.glb')
KEEP=['Gallop','Graze_Loop','Harness_Walk','Idle_HeadTail','Trot','Rear']
for o in list(bpy.data.objects):
    if o.type=='MESH' and not len(o.data.materials): bpy.data.objects.remove(o); continue
    if o.type=='MESH':
        m=o.modifiers.new('d','DECIMATE'); m.ratio=.34 if len(o.data.polygons)>40000 else .30
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_move_to_index(modifier='d',index=0); bpy.ops.object.modifier_apply(modifier='d'); print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions],o.data.materials[0].name)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('acts',[a.name for a in bpy.data.actions]); 
if arm.animation_data:
    for t in list(arm.animation_data.nla_tracks):
        if not any(k in t.name for k in KEEP): arm.animation_data.nla_tracks.remove(t)
os.makedirs('gl/h',exist_ok=True)
for im in bpy.data.images:
    if im.size[0]>1024: im.scale(1024,1024)
def col(im,fn):
    a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4); print(im.name,a[...,:3].mean((0,1))); return a
for m in bpy.data.materials:
    b=m.node_tree.nodes.get('Principled BSDF'); l=b.inputs['Base Color'].links
    print(m.name,[ (n.image.name,tuple(n.image.size)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE'], b.inputs['Metallic'].default_value,b.inputs['Roughness'].default_value)
    if 'Saddle' not in m.name:
        n=l[0].from_node
        while n.type!='TEX_IMAGE': n=[i.links[0].from_node for i in n.inputs if i.links][-1]
        a=col(n.image,0); cv2.imwrite('gl/h/base.png',(np.clip(a[::-1,:,2::-1],0,1)*255).astype(np.uint8))
bpy.ops.export_scene.gltf(filepath='gl/h/horse.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_animation_mode='NLA_TRACKS' if arm.animation_data and arm.animation_data.nla_tracks else 'ACTIONS',export_optimize_animation_size=True)
print('SZ',os.path.getsize('gl/h/horse.glb')>>10); print('bounds',[tuple(round(v,2) for v in (arm.matrix_world@arm.pose.bones[k].head)) for k in('Head','Pelvis','Saddle','Stirrup_L','ForeHoof_L')])

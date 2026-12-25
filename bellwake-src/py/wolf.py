import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/claude/bell/src/wolf.glb')
keep=('01_Idle','02_Walk','04_Gallop','07_Lie','08_Howl','09_Snarl','10_Bite')
for a in list(bpy.data.actions):
    if not a.name.startswith(keep): bpy.data.actions.remove(a)
for o in [o for o in bpy.data.objects if o.type=='ARMATURE']:
    if o.animation_data:
        for t in list(o.animation_data.nla_tracks):
            if not any(s.action for s in t.strips): o.animation_data.nla_tracks.remove(t)
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    n=len(o.data.polygons); mt=o.data.materials[0].name if o.data.materials else ''; r=min(1,{'Wolf_Fur':16000,'Wolf_Skin':12000,'Wolf_Head':9000,'Wolf_Mouth':2500,'Wolf_Eye':900}.get(mt,3000)/max(1,n)); print(o.name,mt,n,round(r,2),o.parent and o.parent.name)
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o); continue
    if r<1:
        bpy.context.view_layer.objects.active=o; m=o.modifiers.new('d','DECIMATE'); m.ratio=r; bpy.ops.object.modifier_move_to_index(modifier='d',index=0); bpy.ops.object.modifier_apply(modifier='d')
for i in bpy.data.images:
    if i.size[0]>1024: i.scale(1024,int(1024*i.size[1]/i.size[0]))
for m in bpy.data.materials: print(m.name,m.blend_method if hasattr(m,'blend_method') else '')
bpy.ops.export_scene.gltf(filepath='/home/claude/bell/web/public/c/wolf.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_animations=True,export_animation_mode='ACTIONS',export_optimize_animation_size=True,export_def_bones=False,export_frame_step=2,export_tangents=False)
print(os.path.getsize('/home/claude/bell/web/public/c/wolf.glb')/1e6)

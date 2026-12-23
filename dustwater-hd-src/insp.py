import bpy,sys
for f in ['rb/Male_Adult_07/Male_Adult_07.fbx','an/m_walk_neutral.fbx']:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    for o in bpy.data.objects: print(o.type,o.name,o.parent and o.parent.name,[round(x,2) for x in o.dimensions],[round(x,3) for x in o.scale],[round(x,2) for x in o.rotation_euler], [m.name for m in o.data.materials] if o.type=='MESH' else '')
    for a in bpy.data.actions: print('ACT',a.name,a.frame_range[:],bpy.context.scene.render.fps)
    A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; print(len(A.data.bones),[b.name for b in A.data.bones][:75])
    for n in ('Bip01 Head','Bip01 Pelvis','Bip01 Neck','Bip01 R Thigh'):
        b=A.pose.bones.get(n); print(n, b and [round(x,3) for x in (A.matrix_world@b.head)], b and [round(x,3) for x in (A.matrix_world@b.tail)])

import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=sys.argv[1])
for o in bpy.data.objects:
    if o.type=='MESH': 
        dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); v=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; print(o.name,len(o.data.polygons),v.min(0).round(2),v.max(0).round(2),[m.name if m else None for m in o.data.materials],'vg',len(o.vertex_groups),o.parent and o.parent.name)
    elif o.type=='ARMATURE': print('ARM',o.name,[round(x,3) for x in o.scale],len(o.data.bones),[b.name for b in o.data.bones])
print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions]); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])

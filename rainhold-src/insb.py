import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type=='MESH': 
        e=o.evaluated_get(dg).to_mesh(); v=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; print(o.name,len(o.data.polygons),v.min(0).round(2),v.max(0).round(2),[m.name if m else None for m in o.data.materials],'vg',[g.name for g in o.vertex_groups][:8],[m.type for m in o.modifiers])
    elif o.type=='ARMATURE': print('ARM',o.name,[round(x,3) for x in o.scale],len(o.data.bones),[b.name for b in o.data.bones])
    elif o.type!='EMPTY': print(o.type,o.name)

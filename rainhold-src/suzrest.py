import bpy,numpy as np,pickle
bpy.ops.wm.open_mainfile(filepath='w/suz.blend'); arm=bpy.data.objects['root']; A=np.array(arm.matrix_world)
B={b.name:(A@np.array(b.matrix_local),A@np.array(arm.pose.bones[b.name].matrix)) for b in arm.data.bones}
out=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name in('Cube','Rope','Rope ST','Staff Open'): continue
    me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world); n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3]
    T=len(me.loop_triangles); lo=np.empty(T*3,np.int32); me.loop_triangles.foreach_get('loops',lo); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); nr=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3)@np.linalg.inv(M[:3,:3]); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9
    mi=np.empty(T,np.int32); me.loop_triangles.foreach_get('material_index',mi); W=None
    if any(m.type=='ARMATURE' for m in o.modifiers) and len(o.vertex_groups):
        W=np.zeros((n,len(o.vertex_groups)),np.float32)
        for v in me.vertices:
            for g in v.groups: W[v.index,g.group]=g.weight
    out.append(dict(name=o.name,V=co,N=nr,uv=uv,lv=lv,I=lo.reshape(-1,3),mi=mi,mats=[m.name for m in me.materials],W=W,gn=[g.name for g in o.vertex_groups])); print(o.name,n,T,W is not None)
pickle.dump((out,B),open('w/suz.pkl','wb'))

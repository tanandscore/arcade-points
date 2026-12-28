import bpy,glob,os,sys
for n in sys.argv[1:]:
    d='rb/'+n if os.path.isdir('rb/'+n) else 'rb2/'+n; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{d}/{n}.fbx',use_anim=False)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; O=[o for o in bpy.data.objects if o.type=='MESH']
    from mathutils import Matrix
    for o in O:
        w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix()
        if w.to_3x3().determinant()<0: o.data.flip_normals()
        for s in o.material_slots:
            k=s.material.name.lower(); q='glasses' if 'glass' in k else 'opacity' if 'opac' in k else 'head' if 'head' in k else 'body'; m=bpy.data.materials.new('T_'+q); m.use_nodes=True; s.material=m
        for m in [m for m in o.modifiers]: 
            if m.type!='ARMATURE': o.modifiers.remove(m)
        W=arm.matrix_world.copy(); o.parent=arm; o.matrix_parent_inverse=W.inverted()
        while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    bpy.ops.export_scene.gltf(filepath=f'w/heads/{n}.glb',export_format='GLB',export_animations=False,export_skins=True,export_yup=True,export_image_format='NONE'); print('H',n,os.path.getsize(f'w/heads/{n}.glb')//1024)

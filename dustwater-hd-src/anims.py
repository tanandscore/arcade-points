import bpy,sys; sys.argv=['x']; exec(open('chars.py').read().split("if __name__")[0])
def bake(sets,who,out):
    arm=do(who); 
    for o in [o for o in bpy.data.objects if o.type=='MESH']: bpy.data.objects.remove(o)
    arm.animation_data_clear(); tr=[]
    for a in sets:
        old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'an/{a}.fbx'); new=[o for o in bpy.data.objects if o not in old]; A=[o for o in new if o.type=='ARMATURE'][0]
        f0,f1=[int(x) for x in A.animation_data.action.frame_range]; f1=min(f1,f0+540); act=bpy.data.actions.new(a.split('_',1)[1] if 0 else a)
        arm.animation_data_create(); arm.animation_data.action=act; arm.rotation_mode='QUATERNION'
        bs=[b for b in arm.pose.bones if b.name in A.pose.bones and not any(k in b.name for k in('Eye','Mouth','Lip','lip','Jaw','Tongue','Masseter','Caninus','Cheek','eyebrow','Nose'))]
        for b in bs: b.rotation_mode='QUATERNION'
        st=2 if f1-f0>75 else 1; pq={}
        for f in range(f0,f1+1,st):
            bpy.context.scene.frame_set(f); L,R,S=A.matrix_world.decompose(); arm.location=L; arm.rotation_quaternion=R
            arm.keyframe_insert('location',frame=f-f0); arm.keyframe_insert('rotation_quaternion',frame=f-f0)
            for b in bs:
                s=A.pose.bones[b.name]; rs=s.bone; rp=rs.parent
                # local pose relative to parent, expressed against target rest
                pm=(s.parent.matrix.inverted()@s.matrix) if s.parent else s.matrix
                tb=b.bone; rest=(tb.parent.matrix_local.inverted()@tb.matrix_local) if tb.parent else tb.matrix_local
                q=(rest.inverted()@pm).to_quaternion()
                if b.name in pq and q.dot(pq[b.name])<0: q.negate()
                pq[b.name]=q; b.rotation_quaternion=q; b.keyframe_insert('rotation_quaternion',frame=f-f0)
        t=arm.animation_data.nla_tracks.new(); t.name=a; t.strips.new(a,0,act); arm.animation_data.action=None
        for o in new: bpy.data.objects.remove(o)
        print('baked',a,f1-f0)
    for o in list(bpy.data.objects):
        if o!=arm: bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animation_mode='NLA_TRACKS',export_skins=True,export_force_sampling=False,export_optimize_animation_size=True)
bake(['m_idle_breathe_01','m_idle_neutral_01','m_idle_neutral_03','m_idle_look_around_01','m_idle_scratch_head_01','m_idle_drunk_01','m_gestic_talk_relaxed_01','m_gestic_talk_neutral_01','m_gestic_talk_neutral_02','m_gestic_talk_cool','m_gestic_listen_neutral_01','m_gestic_laugh_loud','m_sit_chair_idle_neutral_01','m_sit_table_idle_neutral_01','m_sit_table_idle_relaxed_01','m_sit_table_gestic_thoughtful','m_crouch_idle','m_drink_idle','m_drink_drinking','m_wave_01','m_work_table','m_work_mid','m_walk_neutral','m_walk_cool_01','m_walk_stroll_01','m_walk_fast_01','m_walk_drunk','m_run_slow_01','m_run_neutral','m_run_fast_01'],'hero','gl/char/anim_m.glb')
bake(['f_walk_neutral','f_idle_breathe_01','f_idle_neutral_01','f_gestic_talk_neutral_01','f_gestic_talk_relaxed_01','f_gestic_listen_neutral_01'],'lady','gl/char/anim_f.glb')

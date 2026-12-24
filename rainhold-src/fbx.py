# reads a folder of Mixamo files into world-space joint motion : pickle {name: dict(n,W,P,dt)}, rest from T pose
import bpy,sys,glob,os,pickle,numpy as np
d,out=sys.argv[1],sys.argv[2]; R={}
for f in sorted(glob.glob(d+'/*.fbx')):
    k=os.path.basename(f)[:-4]
    bpy.ops.wm.read_factory_settings(use_empty=True); 
    try: bpy.ops.import_scene.fbx(filepath=f,automatic_bone_orientation=False)
    except Exception as e: print(k,e); continue
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; sc=bpy.context.scene; act=a.animation_data.action if a.animation_data else None
    nm=[b.name.split(':')[-1] for b in a.data.bones]; M=np.array(a.matrix_world); rest=np.array([M@np.array(b.matrix_local) for b in a.data.bones])
    s,e=(int(act.frame_range[0]),int(act.frame_range[1])) if act else (1,1); W=[]
    for i in range(s,e+1): sc.frame_set(i); M=np.array(a.matrix_world); W.append([M@np.array(a.pose.bones[b.name].matrix) for b in a.data.bones])
    # blender z up -> game y up
    C=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]); W=C@np.array(W); rest=C@rest
    R[k]=dict(n=nm,W=W,rest=rest,fps=sc.render.fps/sc.render.fps_base); print(k,W.shape,R[k]['fps'],'hip',W[0][0][:3,3].round(2),'->',W[-1][0][:3,3].round(2),flush=True)
pickle.dump(R,open(out,'wb'))

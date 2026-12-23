import bpy,numpy as np,os,sys
from mathutils import Matrix,Vector
def go(src,out,L,step):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    ms=[o for o in bpy.data.objects if o.type=='MESH']; P=np.array([o.matrix_world@v.co for o in ms for v in o.data.vertices]); lo,hi=P.min(0),P.max(0); ax=int(np.argmax(hi-lo)); print(out,(hi-lo).round(3),'axis',ax)
    for e in(0,1):
        q=P[(P[:,ax]<lo[ax]+.2*(hi-lo)[ax])] if e==0 else P[(P[:,ax]>hi[ax]-.2*(hi-lo)[ax])]; print(e,q.min(0).round(3),q.max(0).round(3))
    if step==0: return
    A=Matrix(step); s=L/(hi-lo)[ax]
    for o in ms: o.data.transform(A@Matrix.Scale(s,4)@o.matrix_world); o.parent=None; o.matrix_world=Matrix()
    for o in list(bpy.data.objects):
        if o.type!='MESH': bpy.data.objects.remove(o)
    P=np.array([v.co for o in ms for v in o.data.vertices]); lo,hi=P.min(0),P.max(0); g=P[P[:,0]<lo[0]+.10]; c=Vector((g[:,0].mean(),(lo[1]+hi[1])/2,(g[:,2].min()+g[:,2].max())/2))
    for o in ms: o.data.transform(Matrix.Translation(-c)); m=o.modifiers.new('d','DECIMATE'); m.ratio=.35
    for im in bpy.data.images:
        if im.size[0]>512: im.scale(512,512)
    bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_image_format='WEBP',export_apply=True); print(os.path.getsize(out)>>10)
M='/mnt/user-data/outputs/dw_unity/Assets/Resources/Dustwater/models/'
if len(sys.argv)<2: go(M+'colt.glb','colt',1,0); go(M+'henry.glb','henry',1,0)
else:
    go(M+'colt.glb','gl/h/colt.glb',.33,((0,1,0,0),(-1,0,0,0),(0,0,1,0),(0,0,0,1)))

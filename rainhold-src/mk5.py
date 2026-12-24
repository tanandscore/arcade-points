# tram, walking gun, drone and hound -> small game files
import bpy,sys,math,numpy as np,re,logging; from mathutils import Vector,Matrix
def load(k): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'src/{k}.glb'); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o.type=='MESH']
def bake_xf(M,mat):
    for o in M:
        w=mat@o.matrix_world; me=o.data.copy(); me.transform(w); 
        if w.determinant()<0: me.flip_normals()
        o.data=me; o.parent=None; o.matrix_world=Matrix.Identity(4)
def join(M,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in M: o.select_set(True)
    bpy.context.view_layer.objects.active=M[0]
    if len(M)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; return o
def shrink(n):
    for i in bpy.data.images:
        if i.size[0]>n: i.scale(n,int(n*i.size[1]/i.size[0]))
def out(k,O,skin=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in O: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'web/public/c/{k}.glb',use_selection=True,export_format='GLB',export_image_format='WEBP',export_image_quality=86,export_animations=False,export_skins=skin,export_yup=True,export_all_influences=False)
def bb(O):
    P=np.array([v.co for o in O for v in o.data.vertices]); return P.min(0).round(3),P.max(0).round(3),sum(len(o.data.polygons) for o in O)
W=sys.argv[1:]
if 'tram' in W:
    M=load('tram'); keep=[]
    for o in M:
        P=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); 
        if P[:,1].max()-P[:,1].min()>4: continue
        o['z']=float(P[:,2].min()); keep.append((o,P))
    lo=np.min([p.min(0) for _,p in keep],0); hi=np.max([p.max(0) for _,p in keep],0); print('tram',lo,hi)
    s=3.6; DK=.895; M=[o for o,_ in keep]; bake_xf(M,Matrix.Scale(s,4)@Matrix.Translation((-.0095,0,-DK))); g={}
    import bmesh
    for o in M: g.setdefault(o.data.materials[0].name,[]).append(o)
    O=[join(l,'tram_'+str(i)) for i,l in enumerate(g.values())]
    for o in O:
        bm=bmesh.new(); bm.from_mesh(o.data); kill=[f for f in bm.faces if f.calc_center_median().z>.42 or (max(v.co.z for v in f.verts)>-.005 and abs(f.calc_center_median().x)<1.52)]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
        m=o.modifiers.new('d','DECIMATE'); m.ratio=.30; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        mt=o.data.materials[0]
    for i in bpy.data.images:
        if i.size[0]!=2048: continue
        px=np.empty(2048*2048*4,np.float32); i.pixels.foreach_get(px); q=px.reshape(-1,4); r=(q[:,0]>.62)&(q[:,1]<.55)&(q[:,1]>.22)&(q[:,2]>.22)&(q[:,2]<.6)
        if 800<r.sum()<60000: 
            from scipy.ndimage import binary_dilation; k=binary_dilation(r.reshape(2048,2048),iterations=5).ravel(); q[k,:3]=(.13,.14,.14); i.pixels.foreach_set(px); i.update(); i.pack(); print('wiped',i.name,int(r.sum()))
    print(bb(O)); shrink(1024); out('tram',O)
if 't200' in W:
    M=load('t200'); A=bpy.data.objects['Object_4']; B=[b.name for b in A.data.bones]; P0=Vector((-237,-32,0)); 
    X=Matrix.Rotation(-math.atan2(92,77),4,'Z')@Matrix.Translation(-P0); s=5.4/681; X=Matrix.Scale(s,4)@X
    K=[]
    for o in M:
        md=[m for m in o.modifiers if m.type=='ARMATURE']
        if md and md[0].object==A or o.parent==A: K.append(o)
    H=[o for o in M if o not in K and re.match('Hydraulic',o.name) and o.data.materials[0].name=='Hydraulic']; print([o.name for o in K],len(H))
    for o in H:
        P=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); c=P.mean(0); d=(c[:2]-np.array([-237,-32]))@np.array([77,92]); sd='L' if d>0 else 'R'; z=c[2]; nm={'L':('Leg_L_026','Knee_L_027','Feet_L_028'),'R':('Leg_R_031','Knee_R_032','Feet_R_033')}[sd][0 if z>190 else 1 if z>70 else 2]; o['bn']=nm
    aw=A.matrix_world.copy()
    # clean new skeleton with only the bones that matter
    keep=['Pelvis_01','Torso_2_02','Gun_L_06','GunBarrel_L_07','Gun_R_010','GunBarrel_R_011','Leg_L_026','Knee_L_027','Feet_L_028','Toe_L_029','Leg_R_031','Knee_R_032','Feet_R_033','Toe_R_034']; pos={b:X@(aw@A.data.bones[b].head_local) for b in B}
    def up(b):
        while b and b not in keep: b=A.data.bones[b].parent.name if A.data.bones[b].parent else 'Pelvis_01'
        return b
    par={'Torso_2_02':'Pelvis_01','Gun_L_06':'Torso_2_02','GunBarrel_L_07':'Gun_L_06','Gun_R_010':'Torso_2_02','GunBarrel_R_011':'Gun_R_010','Leg_L_026':'Pelvis_01','Knee_L_027':'Leg_L_026','Feet_L_028':'Knee_L_027','Toe_L_029':'Feet_L_028','Leg_R_031':'Pelvis_01','Knee_R_032':'Leg_R_031','Feet_R_033':'Knee_R_032','Toe_R_034':'Feet_R_033'}
    sh=lambda b:re.sub(r'(_2)?_0\d+$|_\d+$','',b)
    vw={}
    for o in K+H:
        L=np.zeros((len(o.data.vertices),),object)
        if o in H: L[:]=o['bn']
        else:
            gn=[g.name for g in o.vertex_groups]
            for v in o.data.vertices: L[v.index]=up(gn[max(v.groups,key=lambda q:q.weight).group]) if v.groups else 'Pelvis_01'
        vw[o.name]=L
    mods=[(o,m) for o in K for m in o.modifiers]
    for o,m in mods: o.modifiers.remove(m)
    for o in K: o['sk']=1
    # skinned meshes sit in armature space
    for o in K+H: 
        w=(aw if o in K else o.matrix_world); me=o.data.copy(); me.transform(X@w); o.data=me; o.parent=None; o.matrix_world=Matrix.Identity(4); o.vertex_groups.clear()
        for b in keep:
            ix=[int(i) for i in np.where(vw[o.name]==b)[0]]
            if ix: o.vertex_groups.new(name=sh(b)).add(ix,1,'REPLACE')
    ad=bpy.data.armatures.new('rig'); ao=bpy.data.objects.new('rig',ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for b in keep: e=ad.edit_bones.new(sh(b)); e.head=pos[b]; e.tail=pos[b]+Vector((0,0,.3)); e.parent=ad.edit_bones[sh(par[b])] if b in par else None; print(sh(b),[round(q,2) for q in pos[b]])
    bpy.ops.object.mode_set(mode='OBJECT'); g={}
    for o in K+H: g.setdefault(o.data.materials[0].name,[]).append(o)
    O=[join(l,'m'+str(i)) for i,l in enumerate(g.values())]; print(bb(O),list(g))
    for o in O: o.parent=ao; m=o.modifiers.new('a','ARMATURE'); m.object=ao
    shrink(1024); out('t200',[ao]+O,True)
if 'drone' in W:
    M=load('drone'); s=1.7/9; bake_xf(M,Matrix.Rotation(0,4,'Z')@Matrix.Scale(s,4)); Pn=[o for o in M if 'Propeller' in o.name]; print(len(Pn)); R=[o for o in M if o not in Pn]; D=[]
    for o in Pn:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); D+=list(bpy.context.selected_objects)
    cl={}
    for o in D: c=np.mean([v.co for v in o.data.vertices],0); cl.setdefault((c[0]>0,c[1]>0),[]).append(o)
    O=[]
    for i,l in enumerate(cl.values()):
        o=join(l,f'prop{i}'); P=np.array([v.co for v in o.data.vertices]); c=(P.min(0)+P.max(0))/2; r=P[P[:,2]>np.percentile(P[:,2],50)]; o.data.transform(Matrix.Translation(-Vector(c))); o.location=c; O.append(o); print('prop',c.round(2))
    g={}
    for o in R: g.setdefault(o.data.materials[0].name,[]).append(o)
    O+=[join(l,'body'+str(i)) for i,l in enumerate(g.values())]; print(bb(O),list(g)); out('drone',O)
if 'hound' in W:
    M=load('hound'); o=M[0]; s=1.75; bake_xf([o],Matrix.Scale(s,4)); b=.15
    J={'body':((0,-.36,.17),(0,.36,.22),.17,None)}
    for sd,q in(('L',1),('R',-1)):
        x=q*b; J['fu'+sd]=((x,.2126,.136),(x,.172,-.071),.075,'body'); J['fl'+sd]=((x,.172,-.071),(x,.31,-.28),.05,'fu'+sd); J['ff'+sd]=((x,.32,-.297),(x,.40,-.36),.04,'fl'+sd)
        J['hu'+sd]=((x,-.305,.142),(x,-.324,-.098),.075,'body'); J['hl'+sd]=((x,-.324,-.098),(x,-.447,-.158),.05,'hu'+sd); J['hm'+sd]=((x,-.447,-.158),(x,-.414,-.31),.045,'hl'+sd); J['hf'+sd]=((x,-.414,-.33),(x,-.34,-.37),.04,'hm'+sd)
    V=np.array([v.co for v in o.data.vertices])/s; D=[]
    for k,(a,c,r,_) in J.items():
        a,c=np.array(a),np.array(c); u=np.clip(((V-a)@(c-a))/((c-a)@(c-a)),0,1); d=np.linalg.norm((V-a-u[:,None]*(c-a))*([1,1,1] if k!='body' else [.8,.55,1.0]),axis=1)-r; 
        if k[-1] in 'LR' and k!='body': d+=np.where(np.sign(V[:,0])!=(1 if k[-1]=='L' else -1),.5,0)+np.where(np.abs(V[:,0])<.085,.12,0)
        D.append(d)
    D=np.array(D).T; w=np.exp(-(D-D.min(1,keepdims=True))/.010); w[w<.04]=0; w/=w.sum(1,keepdims=True); o.vertex_groups.clear()
    ad=bpy.data.armatures.new('rig'); ao=bpy.data.objects.new('rig',ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for k,(a,c,r,p) in J.items(): e=ad.edit_bones.new(k); h=Vector((0,0,.2) if k=='body' else a)*s; e.head=h; e.tail=h+Vector((0,0,.12)); e.parent=ad.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for i,k in enumerate(J):
        g=o.vertex_groups.new(name=k)
        for j in np.where(w[:,i]>0)[0]: g.add([int(j)],float(w[j,i]),'REPLACE')
    o.parent=ao; m=o.modifiers.new('a','ARMATURE'); m.object=ao; shrink(1024); print(bb([o]),{k:int((w.argmax(1)==i).sum()) for i,k in enumerate(J)}); out('hound',[ao,o],True)

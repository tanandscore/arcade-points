# chapter five: the choir wardens and the Precentor. Statues without bones: measured, skinned with heat, then put on the shared skeleton
import sys,bpy,math; from chr import *; from mathutils import Vector; from scipy.spatial import cKDTree
D="/mnt/user-data/uploads/Downloads/Tap&Score Games/Models/"
def skin(f,tris,J,cut,only=None,sm=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); M=[o for o in bpy.context.scene.objects if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in M: o.select_set(True)
    bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); k=[q for q in bm.faces if cut(q.calc_center_median())!=(only=='cut')]; bmesh.ops.delete(bm,geom=k,context='FACES'); 
    bm.to_mesh(o.data); bm.free(); n=len(o.data.polygons); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/n); bpy.ops.object.modifier_apply(modifier='d'); print('faces',n,'->',len(o.data.polygons))
    for p in o.data.polygons: p.use_smooth=True
    if only=='cut': return o
    ad=bpy.data.armatures.new('a'); ao=bpy.data.objects.new('a',ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    PA=dict(spine_01='pelvis',spine_02='spine_01',spine_03='spine_02',neck_01='spine_03',Head='neck_01')
    for s in 'lr': PA.update({f'clavicle_{s}':'spine_03',f'upperarm_{s}':f'clavicle_{s}',f'lowerarm_{s}':f'upperarm_{s}',f'hand_{s}':f'lowerarm_{s}',f'thigh_{s}':'pelvis',f'calf_{s}':f'thigh_{s}',f'foot_{s}':f'calf_{s}',f'ball_{s}':f'foot_{s}'})
    T=dict(pelvis='spine_01',spine_01='spine_02',spine_02='spine_03',spine_03='neck_01',neck_01='Head')
    for s in 'lr': T.update({f'clavicle_{s}':f'upperarm_{s}',f'upperarm_{s}':f'lowerarm_{s}',f'lowerarm_{s}':f'hand_{s}',f'hand_{s}':f'middle_01_{s}',f'thigh_{s}':f'calf_{s}',f'calf_{s}':f'foot_{s}',f'foot_{s}':f'ball_{s}'})
    for b in ['pelvis','spine_01','spine_02','spine_03','neck_01','Head']+[f'{k}_{s}' for s in 'lr' for k in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball')]:
        e=ad.edit_bones.new(b); h=Vector(J[b]); e.head=h; e.tail=Vector(J[T[b]]) if b in T else h+(Vector((0,0,J['top']-J['Head'][2])) if b=='Head' else Vector((0,-.05*J['top']*2,0))); 
        if b in PA: e.parent=ad.edit_bones[PA[b]]
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    nm=[g.name for g in o.vertex_groups]; V=np.array([v.co[:] for v in o.data.vertices]); W=np.zeros((len(V),len(JN)),np.float32)
    for v in o.data.vertices:
        for g in v.groups: W[v.index,JN.index(nm[g.group])]+=g.weight
    bad=W.sum(1)<.02; print('unweighted',bad.sum(),'of',len(V))
    if bad.any() and not bad.all(): t=cKDTree(V[~bad]); _,i=t.query(V[bad]); W[bad]=W[~bad][i]
    if bad.all(): raise SystemExit('heat failed')
    if sm: W=sm(V,W)
    W/=W.sum(1,keepdims=True); return o,V,W
def mesh_(o,V,W,gm):
    me=o.data; me.calc_loop_triangles(); uvl=me.uv_layers.active.data; key={}; I=[]; ov=[]; uv=[]; nn=[]
    for t in me.loop_triangles:
        for l in t.loops:
            vi=me.loops[l].vertex_index; u=uvl[l].uv; k=(vi,round(u[0],5),round(u[1],5))
            if k not in key: key[k]=len(ov); ov.append(vi); uv.append((u[0],1-u[1])); nn.append(me.vertices[vi].normal[:])
            I.append(key[k])
    ov=np.array(ov); Y=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1); return dict(name='b',V=Y(V[ov]),N=Y(np.array(nn)),uv=np.array(uv),I=np.array(I).reshape(-1,3),W=None if W is None else W[ov],mat='Body',gm=gm)
def mir(J):
    for k in list(J):
        if k.endswith('_r'): x,y,z=J[k]; J.setdefault(k[:-2]+'_l',(-x,y,z))
    return J
def fingers(J,ax,sp):
    a=np.array(ax,float)
    for s in 'lr':
        m=np.array(J['middle_01_'+s]); h=np.array(J['hand_'+s]); d=(m-h)/np.linalg.norm(m-h)
        for f,k in(('index',1),('middle',.33),('ring',-.33),('pinky',-1)):
            b=m+a*sp*k; J[f+'_01_'+s]=tuple(b); J[f+'_02_'+s]=tuple(b+d*sp*1.3); J[f+'_03_'+s]=tuple(b+d*sp*2.2)
        b=h+a*sp*1.2+d*sp*.6; J['thumb_01_'+s]=tuple(b); J['thumb_02_'+s]=tuple(b+d*sp+a*sp*.5); J['thumb_03_'+s]=tuple(b+d*sp*1.8+a*sp*.7)
    return J
def fists(V,W,J,r): # a closed hand is one solid piece
    C={s:(np.array(J['hand_'+s])*.35+np.array(J['middle_01_'+s])*.65) for s in 'lr'}; d={s:np.linalg.norm(V-C[s],axis=1) for s in 'lr'}
    for s,o in(('l','r'),('r','l')):
        h,l=JN.index('hand_'+s),JN.index('lowerarm_'+s); k=(d[s]<=d[o]); t=np.clip((r*1.35-d[s])/(r*.5),0,1)*k*((W[:,h]+W[:,l]+W[:,JN.index('hand_'+o)]+W[:,JN.index('lowerarm_'+o)])>.25); W*=(1-t)[:,None]; W[:,h]+=t
    return W
YU=lambda J:{k:np.array([v[0],v[2],-v[1]]) for k,v in J.items() if k!='top'}
who=sys.argv[1:]
if 'monk' in who:
    f=D+'kingslayer_assassin_-_dark_fantasy.glb'; J=mir(dict(pelvis=(0,.0,.525),spine_01=(0,.0,.575),spine_02=(0,.0,.635),spine_03=(0,.004,.705),neck_01=(0,.012,.80),Head=(0,.0,.838),clavicle_r=(-.022,.006,.785),upperarm_r=(-.088,.012,.742),lowerarm_r=(-.146,.012,.605),hand_r=(-.178,-.012,.495),middle_01_r=(-.184,-.022,.45),thigh_r=(-.050,.004,.50),calf_r=(-.090,-.012,.285),foot_r=(-.106,.016,.062),ball_r=(-.118,-.052,.014),top=.98))
    cut=lambda c:(c.x<-.131 and c.z<.436 and c.z>.12) or (c.x<-.150 and c.z<.436)
    def sm(V,W): # the sword arm must not drag the coat along
        a=[JN.index(k) for k in('hand_l','hand_r','lowerarm_l','lowerarm_r')]; near=(abs(V[:,0])<.105)&(V[:,2]<.60); W[np.ix_(near,a)]=0; e=W.sum(1)<1e-3; W[e,JN.index('pelvis')]=1; return fists(V,W,J,.050)
    fingers(J,(0,-1,0),.018)
    o,V,W=skin(f,26000,J,cut,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); t=tex(g,m['gm'],1536,1024); t['mask']=False; t['f']=[1.35,1.32,1.34,1]; build('monk',[m],YU(J),{'Body':t},1.88)
if 'prec' in who:
    f=D+'haldreon__the_halo_of_the_forsworn.glb'; J=dict(pelvis=(0,.02,.10),spine_01=(0,.02,.19),spine_02=(0,.02,.30),spine_03=(0,.03,.42),neck_01=(0,.03,.585),Head=(0,.0,.66),clavicle_r=(-.04,.05,.55),upperarm_r=(-.185,.05,.455),lowerarm_r=(-.245,-.02,.27),hand_r=(-.105,-.215,.355),middle_01_r=(-.03,-.255,.40),thigh_r=(-.095,.02,.06),calf_r=(-.205,-.02,-.36),foot_r=(-.225,.05,-.80),ball_r=(-.262,-.10,-.925),top=.90); mir(J); J['hand_l']=(.125,-.20,.295); J['middle_01_l']=(.055,-.25,.315); J['lowerarm_l']=(.245,-.02,.27)
    cut=lambda c:(c.y<-.17 and ((c.z<.262 and abs(c.x)<.135 and c.y<-.205) or (c.z>.455 and abs(c.x)<.04)))
    def sm(V,W):
        for s,q in(('l',1),('r',-1)):
            a=[JN.index(k+'_'+s) for k in('hand','lowerarm')]; wrong=(V[:,0]*q<-.085); W[np.ix_(wrong,a)]=0
        body=(V[:,2]<.17); W[np.ix_(body,[JN.index(k+s) for s in('_l','_r') for k in('hand','lowerarm','upperarm')])]=0
        halo=(V[:,2]>.60)&(V[:,1]>.02)&(np.hypot(V[:,0],V[:,2]-.755)>.10); W[halo]=0; W[halo,JN.index('Head')]=1
        e=W.sum(1)<1e-3; W[e,JN.index('pelvis')]=1; return fists(V,W,J,.085)
    fingers(J,(0,0,1),.034)
    o,V,W=skin(f,34000,J,cut,sm=sm); g=G(f); m=mesh_(o,V,W,g.j['materials'][0]); t=tex(g,m['gm'],2048,1024); t['mask']=False; build('prec',[m],YU(J),{'Body':t},1.98)
    # his sword, on its own, standing on its grip
    o=skin(f,5000,J,cut,only='cut'); V=np.array([v.co[:] for v in o.data.vertices]); print('sword',V.min(0),V.max(0)); 
    import bmesh
    from mathutils import Matrix
    o.data.transform(Matrix.Translation((0,.249,-.33))); o.data.transform(Matrix.Rotation(math.pi,4,'X')) if 0 else o.data.transform(Matrix.Diagonal((1,-1,-1,1)))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    for i in bpy.data.images:
        if i.size[0]>512: i.scale(512,512)
    bpy.ops.export_scene.gltf(filepath='web/public/c/psword.glb',use_selection=True,export_format='GLB',export_image_format='JPEG',export_jpeg_quality=80)
if 'statue' in who or 'angel' in who:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='src/angel.glb'); M=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for i in bpy.data.images:
        if i.size[0]>1024: i.scale(1024,1024)
    bpy.ops.export_scene.gltf(filepath='web/public/c/angel.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=82); print('angel',len(M))

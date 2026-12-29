# opossum: free scanned-look model (AidanYT55Twt, CC BY), given bones and movements here
import bpy,math,sys
from mathutils import Vector as V, Quaternion as Q, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/mnt/user-data/uploads/Downloads/Tap&Score Games/dustwater-scans/possum.glb')
sc=bpy.context.scene; M=[o for o in bpy.data.objects if o.type=='MESH']
for o in M:
    w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT')
for o in M:o.select_set(True)
bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join(); ob=bpy.context.object
S=.82
for v in ob.data.vertices: v.co=v.co*S
B={'root':((0,.06,.17),(0,.06,.23),None),
'hips':((0,.165,.19),(0,.06,.20),'root'),'sp':((0,.06,.20),(0,-.06,.20),'hips'),'chest':((0,-.06,.20),(0,-.16,.205),'sp'),'neck':((0,-.16,.205),(0,-.215,.205),'chest'),'head':((0,-.215,.205),(0,-.342,.172),'neck'),
't1':((0,.235,.17),(0,.34,.165),'hips'),'t2':((0,.34,.165),(0,.44,.162),'t1'),'t3':((0,.44,.162),(0,.54,.16),'t2'),'t4':((0,.54,.16),(0,.646,.155),'t3')}
for s,n in((1,'L'),(-1,'R')):
    B['fu'+n]=((s*.055,-.115,.17),(s*.066,-.082,.088),'chest');B['fl'+n]=((s*.066,-.082,.088),(s*.066,-.14,.02),'fu'+n);B['ff'+n]=((s*.066,-.14,.02),(s*.066,-.19,.004),'fl'+n)
    B['hu'+n]=((s*.055,.165,.165),(s*.068,.098,.085),'hips');B['hl'+n]=((s*.068,.098,.085),(s*.066,.14,.02),'hu'+n);B['hf'+n]=((s*.066,.14,.02),(s*.066,.07,.004),'hl'+n)
A=bpy.data.armatures.new('a');ar=bpy.data.objects.new('possum',A);sc.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(h,t,p) in B.items():
    b=A.edit_bones.new(k);b.head=V(h)*S;b.tail=V(t)*S;b.parent=A.edit_bones[p] if p else None;b.use_deform=k!='root'
bpy.ops.object.mode_set(mode='OBJECT')
# weights by distance to each bone, with left and right kept apart and legs kept off the belly
def seg(p,a,b):
    d=b-a;t=max(0,min(1,(p-a).dot(d)/d.dot(d)));return (p-a-d*t).length
G={k:ob.vertex_groups.new(name=k) for k in B if k!='root'}
R={'hips':.75,'sp':.75,'chest':.72,'neck':.8,'head':.72}
for v in ob.data.vertices:
    p=v.co/S;W={}
    for k,(h,t,_) in B.items():
        if k=='root':continue
        if k[-1] in 'LR' and k[:2] in('fu','fl','ff','hu','hl','hf'):
            if (p.x>0)!=(k[-1]=='L'):continue
            if p.z>.15 and k[:2] in('fl','hl','ff','hf'):continue
            if abs(p.x)<.02:continue
        d=seg(p,V(h),V(t))*R.get(k,1.0)
        if k[0]=='t' and p.y<.235:d+=.05
        if k in('hips','sp','chest') and p.z<.10 and abs(p.x)>.035:d+=.08
        if k=='head' and p.y>-.2:d+=(p.y+.2)*1.5
        if k[:2] in('fu','fl','hu','hl') and abs(p.x)<.045 and p.z>.05:d+=.03
        W[k]=1/(d+.004)**4
    s=sorted(W.items(),key=lambda q:-q[1])[:4];n=sum(q[1] for q in s)
    for k,w in s:
        if w/n>.01:G[k].add([v.index],w/n,'REPLACE')
ob.parent=ar;m=ob.modifiers.new('a','ARMATURE');m.object=ar
P=ar.pose.bones
for b in P:b.rotation_mode='QUATERNION'
def rot(k,ax,deg): # turn about a world axis, measured in the resting pose
    r=A.bones[k].matrix_local.to_3x3();q=(r.inverted()@Matrix.Rotation(math.radians(deg),3,ax)@r).to_quaternion();return q
def pose(f,D,loc=(0,0,0),rootq=None):
    for b in P:
        q=Q()
        for ax,d in D.get(b.name,[]):q=rot(b.name,ax,d)@q
        if b.name=='root':
            r=A.bones['root'].matrix_local.to_3x3();b.location=r.inverted()@(V(loc)*S);b.keyframe_insert('location',frame=f)
        b.rotation_quaternion=q;b.keyframe_insert('rotation_quaternion',frame=f)
ar.animation_data_create();sn=math.sin;T2=math.tau
def act(n):
    a=bpy.data.actions.new(n);ar.animation_data.action=a;a.use_fake_user=True;return a
sc.render.fps=30
act('Idle')
for f in range(0,121,6):
    u=f/120*T2;pose(f,{'sp':[('X',1.2*sn(u*2))],'neck':[('X',6+5*sn(u)),('Z',9*sn(u+1))],'head':[('X',5*sn(u*3)),('Z',7*sn(u+1))],'t1':[('Z',6*sn(u)),('X',-9)],'t2':[('Z',9*sn(u-.6)),('X',4)],'t3':[('Z',11*sn(u-1.2)),('X',6)],'t4':[('Z',12*sn(u-1.8)),('X',6)]},(0,0,.002*sn(u*2)))
def gait(n,N,A1,A2,ph,bob,sway):
    act(n)
    for f in range(0,N+1):
        u=f/N*T2;D={}
        for k,o in ph.items():
            x=u+o*T2;s=sn(x);lift=max(0,math.cos(x)) # moving forward while the foot is up
            fr=k[0]=='f'
            if fr:D['fu'+k[1]]=[('X',-A1*s)];D['fl'+k[1]]=[('X',-(A2*lift)+4*s)];D['ff'+k[1]]=[('X',(A1*s)*.9+A2*lift*1.6)]
            else:D['hu'+k[1]]=[('X',-A1*s-A2*.55*lift)];D['hl'+k[1]]=[('X',A2*1.15*lift)];D['hf'+k[1]]=[('X',A1*s*.9+A2*.2*lift)]
        D['hips']=[('Z',sway*sn(u)),('Y',sway*.5*sn(u))];D['sp']=[('Z',-sway*sn(u))];D['chest']=[('Z',-sway*sn(u)),('X',bob*300*sn(2*u))];D['neck']=[('Z',sway*sn(u)),('X',5)];D['head']=[('X',-3+2*sn(2*u))]
        for i in range(1,5):D['t%d'%i]=[('Z',(4+i*2)*sn(u-i*.6)),('X',[0,-10,3,6,7][i])]
        pose(f,D,(0,0,bob*sn(2*u+.6)))
gait('Walk',30,26,30,{'fL':0,'hR':.25,'fR':.5,'hL':.75},.004,6)
gait('Run',14,40,46,{'fL':0,'hR':.08,'fR':.5,'hL':.58},.012,7)
act('Death') # she keels over on her side, curls up and lies with her mouth open
for f,e in((0,0),(5,.12),(12,.75),(17,1.04),(22,1),(40,1)):
    D={'root':[('Y',88*e)],'neck':[('X',16*e)],'head':[('X',10*e)],'sp':[('X',10*e)],'chest':[('X',12*e)],'hips':[('X',-10*e)]}
    for n in 'LR':
        k=1 if n=='L' else .75;D['fu'+n]=[('X',30*e*k)];D['fl'+n]=[('X',-52*e*k)];D['ff'+n]=[('X',46*e)];D['hu'+n]=[('X',-28*e*k)];D['hl'+n]=[('X',40*e*k)];D['hf'+n]=[('X',30*e)]
    for i in range(1,5):D['t%d'%i]=[('X',-14*e),('Z',0)]
    pose(f,D,(0,0,-.095*e))
for a in bpy.data.actions:print(a.name,a.frame_range[:])
for im in bpy.data.images:
    if im.size[0]>1024:im.scale(1024,1024)
if 'pic' in sys.argv:
    s=sc;s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='TEXTURE';s.render.resolution_x=460;s.render.resolution_y=300
    c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.ortho_scale=1.0;d=V((1,-.45,.3)).normalized();co.location=V((0,.1,.1))+d*3;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    i=0
    for n,fs in(('Idle',(0,40)),('Walk',(0,7,15,22)),('Run',(0,4,7,11)),('Death',(5,12,22,40))):
        a=bpy.data.actions[n];ar.animation_data.action=a
        if a.slots:ar.animation_data.action_slot=a.slots[0]
        for f in fs:
            s.frame_set(f);s.render.filepath='/tmp/pp_%02d.png'%i;i+=1;bpy.ops.render.render(write_still=True)
else:
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);ar.select_set(True)
    bpy.ops.export_scene.gltf(filepath='/home/claude/dwtown/w/possum.glb',export_format='GLB',use_selection=True,export_animation_mode='ACTIONS',export_image_format='WEBP',export_image_quality=82,export_yup=True)

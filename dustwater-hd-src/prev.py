# quick look at designs with their real materials
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
import bakeh,homes,bpy,math,os,numpy as np
from mathutils import Vector
SLOT=dict(P='pwhite',T='pgreen',D='pbrown',R='woodgrey',S='signs_pr'); T='/home/claude/dwtown/tex/'
def mats(o,m,k=0):
    m2=SLOT.get(m,m); mt=bpy.data.materials.new(m); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']; f=T+m2+'_d.jpg'
    if os.path.exists(f):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(t.outputs[0],mx.inputs[6]); nt.links.new(vc.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9
    else: b.inputs['Base Color'].default_value={'glass':(.03,.035,.035,1),'iron':(.06,.05,.045,1),'tinw':(.5,.5,.5,1),'brass':(.5,.34,.12,1),'lit':(1,.5,.2,1),'cloth':(.4,.3,.25,1),'burlap':(.36,.26,.15,1),'bottle':(.16,.13,.08,1),'adobe':(.55,.43,.31,1)}.get(m,(.02,.02,.02,1))
    if m=='glass': b.inputs['Alpha'].default_value=.35
    o.data.materials.clear(); o.data.materials.append(mt)
mode,names,out=sys.argv[1],sys.argv[2].split(','),sys.argv[3]; sc=bakeh.scene(14); sc.render.threads=2; sc.cycles.use_denoising=True
import cv2; ims=[]
for nm in names:
    bakeh.clear(); bakeh.build(nm,0); L=bakeh.objs(homes.SH,'S')+bakeh.objs(homes.IN,'I')
    for o in L: mats(o,o.name.split('.')[0].split('_',1)[1])
    me=bpy.data.meshes.new('g'); me.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); g=bpy.data.objects.new('g',me); sc.collection.objects.link(g); gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.3,.22,.15,1); me.materials.append(gm)
    s=bpy.data.lights.new('s','SUN'); s.energy=4; s.color=(1,.85,.65); so=bpy.data.objects.new('s',s); so.rotation_euler=(math.radians(52),0,math.radians(-38)); sc.collection.objects.link(so); sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.4
    V=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in L]); hi=V.max(0); c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
    if mode=='out': vs=[((-11,-15,4.2),(0,3,2.2),34),((14,21,6),(0,3,2.),34)]
    else:
        r=homes.ROOM[0]; f=r[4]; vs=[((r[6]*.6,r[2]+.25,f+1.75),(0,r[3],f+.9),17),((r[0]+.3,r[3]-.3,f+2.2),(r[1],r[2]+.5,f+.6),17)]
        for p,e in homes.GLOW: l=bpy.data.lights.new('l','POINT'); l.energy=e*.62; l.color=(1,.6,.3); l.shadow_soft_size=.12; x=bpy.data.objects.new('l',l); x.location=p-Vector((0,0,.12)); sc.collection.objects.link(x)
    for p,t,le in vs:
        co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.lens=le; sc.render.resolution_x,sc.render.resolution_y=420,300; sc.render.filepath='/tmp/_p.png'; sc.view_settings.exposure=-.4 if mode=='out' else .9; bpy.ops.render.render(write_still=True); im=cv2.imread('/tmp/_p.png'); cv2.putText(im,nm,(8,20),0,.6,(255,255,255),2); ims.append(im)
n=4; ims+= [np.zeros_like(ims[0])]*(-len(ims)%n); cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))

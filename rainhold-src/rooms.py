# eight real rooms, lit and rendered once, then shown behind every window with depth
import sys,math,random; sys.path.insert(0,'/home/claude/rain')
import kitr; from kitr import *
import bpy,numpy as np,glob
from mathutils import Vector,Matrix
W,H,D=3.2,3.0,3.4 # x across, z up, y into the room (window plane y=0)
rn=random.Random(5)
def box(m,x0,x1,z0,z1,y0,y1,t=(1,1,1),bev=.0,rot=0): F(0,0,0).box(m,x0,x1,z0,z1,-y1,-y0,'',t,st=9,bev=bev,rot=rot)
def bottle(x,y,z,s,c,m='glassy'): lathe(m,(x,y,z),[(0,0),(.035*s,.0),(.038*s,.02),(.038*s,.14*s),(.014*s,.19*s),(.013*s,.25*s),(.017*s,.255*s),(0,.26*s)],14,c)
def jar(x,y,z,s,c): lathe('conc',(x,y,z),[(0,0),(.05*s,0),(.065*s,.05*s),(.06*s,.13*s),(.04*s,.15*s),(.045*s,.17*s),(0,.18*s)],14,c)
def book(x,y,z,n,L=.9):
    u=x
    while u<x+L: w=rn.uniform(.02,.05); h=rn.uniform(.17,.26); c=rn.choice([(.35,.12,.10),(.12,.2,.25),(.3,.25,.12),(.14,.22,.14),(.4,.34,.25)]); box('cloth',u,u+w,z,z+h,y,y+.16,c); u+=w+.002
def shelf(x0,x1,z,y0=3.05,d=.32,t=(.8,.6,.5)): box('dwood',x0,x1,z,z+.035,y0,y0+d,t)
def lamp(x,y,z,e=26,c=(1,.72,.42),r=.17): lathe('shade',(x,y,z),[(.05,.14),(r,0),(r*.98,-.005)],20,(.16,.34,.28)); lathe('bulb',(x,y,z+.03),[(0,-.05),(.035,-.02),(.04,.02),(.02,.06)],12,c); tube('trim',[(x,y,z+.14),(x,y,H)],.008,6,(.05,.05,.05)); LAMP.append(((x,y,z-.05),c,e,.05))
def shell(fl,wt,wm='plas',ceil=(.75,.72,.65),wains=None):
    q=lambda m,*a,t=(1,1,1):quad(m,*a,t)
    n=4
    for i in range(1): q(fl,(0,0,0),(W,0,0),(W,D,0),(0,D,0)); q(wm,(0,0,H),(0,D,H),(W,D,H),(W,0,H),t=ceil); q(wm,(0,D,0),(W,D,0),(W,D,H),(0,D,H),t=wt); q(wm,(0,0,0),(0,D,0),(0,D,H),(0,0,H),t=wt); q(wm,(W,D,0),(W,0,0),(W,0,H),(W,D,H),t=wt)
    if wains:
        box('dwood',0,W,0,.95,D-.04,D,wains); box('dwood',0,.04,0,.95,0,D,wains); box('dwood',W-.04,W,0,.95,0,D,wains); box('dwood',0,W,.95,1.0,D-.07,D,wains)
    box('dwood',0,W,H-.12,H,D-.08,D,(.5,.4,.35))
def chair(x,y,a):
    f=F(x,y,a)
    for u in(-.18,.18):
        for w in(-.18,.18): tube('dwood',[f.p(u,0,w),f.p(u*.95,.45,w*.95)],.018,6,(.7,.5,.4))
    f.box('dwood',-.21,.21,.44,.475,-.21,.21,'',(.7,.5,.4)); 
    for u in(-.18,-.06,.06,.18): tube('dwood',[f.p(u,.47,-.19),f.p(u,.95,-.24)],.013,6,(.7,.5,.4))
    f.box('dwood',-.21,.21,.92,1.0,-.26,-.22,'',(.7,.5,.4))
def table(x,y,r=.38): lathe('dwood',(x,y,0),[(.2,0),(.2,.03),(.04,.06),(.035,.70),(r,.72),(r,.75),(0,.75)],26,(.8,.6,.5))
def r_tea():
    shell('plank',(.62,.50,.34),wains=(.5,.36,.3)); 
    for z in(1.25,1.65,2.05): shelf(.2,3.0,z)
    for z in(1.29,1.69,2.09):
        x=.3
        while x<2.9: jar(x,3.2,z,rn.uniform(.8,1.3),rn.choice([(.5,.16,.12),(.16,.34,.32),(.62,.5,.3),(.7,.66,.58),(.2,.2,.3)])); x+=rn.uniform(.13,.2)
    box('dwood',.5,2.9,0,1.0,2.2,2.65,(.55,.4,.32),.02); box('conc',.45,2.95,1.0,1.05,2.15,2.7,(.6,.58,.54),.01); table(.8,1.0);chair(.45,1.1,120);chair(1.2,.75,-60); jar(.8,1.0,.75,1.,(.75,.72,.66)); lathe('conc',(.98,.92,.75),[(.03,0),(.045,.05),(.04,.05),(0,.01)],12,(.8,.78,.72)); lamp(1.0,1.2,2.0);lamp(2.2,2.3,2.05); lathe('brass',(2.4,2.4,1.05),[(.1,0),(.13,.06),(.14,.2),(.1,.3),(.04,.34),(.05,.4),(0,.42)],20,(1,.8,.5))
def r_bar():
    shell('floor',(.30,.13,.11),wains=(.4,.26,.2)); box('mirror',.5,2.7,1.25,2.5,D-.06,D-.05,(1,1,1))
    for z in(1.3,1.72,2.14): shelf(.3,2.9,z,3.02,.24)
    for z in(1.335,1.755,2.175):
        x=.36
        while x<2.85: bottle(x,3.12,z,rn.uniform(.95,1.25),rn.choice([(.5,.22,.05),(.1,.3,.1),(.6,.45,.15),(.35,.05,.05),(.2,.35,.4)])); x+=rn.uniform(.08,.12)
    box('dwood',.2,3.0,0,1.08,1.9,2.3,(.6,.4,.3),.03); box('dwood',.12,3.08,1.08,1.13,1.8,2.38,(.35,.22,.16),.015); tube('brass',[(.2,1.78,.2),(3.0,1.78,.2)],.022,8,(1,.8,.45))
    for x in(.6,1.25,1.9,2.55): lathe('dwood',(x,1.45,0),[(.17,0),(.17,.03),(.03,.06),(.03,.68),(.17,.7),(.18,.75),(.0,.77)],18,(.5,.2,.16))
    for x in(.9,1.7,2.5): lamp(x,2.0,2.05,15,(1,.55,.25),.12)
    for x in(.8,1.5,2.2): lathe('glassy',(x,2.05,1.13),[(.03,0),(.035,.12),(.033,.12),(.028,.01),(0,.01)],12,(.9,.7,.4))
def r_clock():
    shell('plank',(.40,.44,.38),wains=(.42,.3,.24))
    for i in range(9):
        x,z,r=[(.5,2.3,.2),(1.05,2.35,.15),(1.6,2.2,.27),(2.25,2.38,.16),(2.75,2.2,.2),(.6,1.75,.14),(1.1,1.75,.18),(2.2,1.75,.15),(2.7,1.7,.17)][i]; A=np.stack([np.array([1,0,0.]),np.array([0,0,1.]),np.array([0,-1.,0])],1); lathe('brass',(x,D-.02,z),[(r,0),(r,.05),(r*.92,.07),(r*.88,.05)],28,(1,.8,.5),ax=A); lathe('conc',(x,D-.02,z),[(r*.88,.045),(0,.046)],28,(.9,.86,.74),ax=A)
        for a,l in((rn.uniform(0,6),.5),(rn.uniform(0,6),.75)): d=np.array([math.sin(a),0,math.cos(a)])*r*l; tube('trim',[(x,D-.075,z),(x+d[0],D-.075,z+d[2])],.006,5,(.03,.03,.03))
    box('dwood',.3,.75,0,2.1,2.75,3.1,(.5,.3,.22),.03); lathe('brass',(.52,2.72,1.75),[(.16,0),(.0,.01)],24,(1,.85,.6),ax=np.stack([np.array([1,0,0.]),np.array([0,0,1.]),np.array([0,-1.,0])],1)); box('dwood',1.0,3.0,0,.85,1.7,2.4,(.6,.42,.34),.02); box('dwood',.95,3.05,.85,.9,1.65,2.45,(.4,.27,.2),.01)
    for i in range(16): x,y=rn.uniform(1.1,2.9),rn.uniform(1.75,2.35); r=rn.uniform(.02,.06); lathe('brass',(x,y,.9),[(r,0),(r,.012),(r*.3,.014),(r*.3,.05),(0,.05)],14,(1,.8,.5))
    lamp(2.0,1.9,1.85,30); lamp(.8,1.0,2.3,14); chair(2.0,1.2,180)
def r_radio():
    shell('floor',(.20,.32,.30),wains=(.3,.24,.2))
    for z in(.95,1.55,2.15): shelf(.15,3.05,z,2.95,.42)
    for z in(.99,1.59,2.19):
        x=.22
        while x<2.75:
            w=rn.uniform(.32,.52);h=rn.uniform(.26,.42); box('dwood',x,x+w,z,z+h,3.0,3.28,rn.choice([(.7,.45,.34),(.45,.28,.2),(.9,.7,.5)]),.03); box('cloth',x+.03,x+w*.55,z+.05,z+h-.05,2.99,3.0,(.8,.7,.5)); box('dial',x+w*.62,x+w-.03,z+h*.5,z+h-.06,2.985,3.0,(1,.6,.25)); 
            for k in(0,1): lathe('brass',(x+w*(.68+.18*k),2.99,z+.09),[(.022,0),(.02,.03),(0,.03)],10,(1,.8,.5),ax=np.stack([np.array([1,0,0.]),np.array([0,0,1.]),np.array([0,-1.,0])],1))
            x+=w+.05
    box('dwood',.6,2.6,0,.9,1.6,2.1,(.45,.32,.26),.02); lathe('brass',(1.0,1.85,.9),[(.12,0),(.03,.03),(.02,.2),(.06,.3),(.16,.46),(.28,.56),(.27,.56),(.1,.42)],22,(1,.8,.5)); lamp(1.6,1.5,2.1,24,(.75,1,.8)); lamp(2.6,2.6,2.6,16)
def r_coat():
    shell('plank',(.55,.56,.52),wains=(.36,.3,.28)); tube('brass',[(.3,2.6,1.9),(2.9,2.6,1.9)],.02,8,(1,.8,.5))
    x=.42
    while x<2.85: c=rn.choice([(.12,.14,.18),(.3,.2,.12),(.15,.22,.2),(.4,.32,.2),(.2,.08,.08)]); lathe('cloth',(x,2.6,.75),[(.04,0),(.11,.02),(.10,.5),(.09,.85),(.05,1.02),(.02,1.08)],10,c); x+=rn.uniform(.13,.2)
    for x,c in((.8,(.5,.34,.16)),(2.3,(.12,.2,.26))):
        lathe('dwood',(x,.75,0),[(.16,0),(.16,.03),(.025,.05),(.025,.9)],14,(.4,.3,.25)); lathe('cloth',(x,.75,.55),[(.24,0),(.2,.35),(.15,.62),(.19,.85),(.17,1.0),(.06,1.08),(.05,1.12),(0,1.12)],20,c)
    shelf(.2,3.0,2.25,3.0,.36)
    for x in np.arange(.4,2.9,.32): lathe('cloth',(x,3.18,2.285),[(.15,0),(.15,.012),(.09,.02),(.085,.11),(.05,.13),(0,.13)],18,rn.choice([(.1,.1,.12),(.35,.25,.15),(.2,.24,.24)]))
    lamp(1.0,1.4,2.3,26);lamp(2.3,1.4,2.3,26)
def r_home(k):
    shell('plank',[(.52,.34,.24),(.28,.38,.36),(.5,.46,.30)][k],wains=[None,(.5,.44,.38),None][k]); box('cloth',.4,2.8,0,.012,.7,2.4,[(.5,.14,.12),(.16,.26,.34),(.3,.3,.16)][k])
    box('cloth',.6,2.3,.12,.45,2.5,3.2,[(.2,.3,.28),(.45,.2,.14),(.28,.2,.3)][k],.05); box('cloth',.6,2.3,.45,.95,2.95,3.25,[(.2,.3,.28),(.45,.2,.14),(.28,.2,.3)][k],.06); box('cloth',.5,.72,.12,.65,2.5,3.2,[(.18,.27,.25),(.4,.18,.12),(.25,.18,.27)][k],.05); box('cloth',2.2,2.42,.12,.65,2.5,3.2,[(.18,.27,.25),(.4,.18,.12),(.25,.18,.27)][k],.05)
    box('dwood',2.62,3.1,0,2.0,2.7,3.1,(.55,.4,.32),.02); [book(2.65,2.72,z,8,.36) for z in(.3,.75,1.2,1.62)]; table(1.5,1.4,.34); jar(1.45,1.4,.75,1.,(.7,.65,.55)); chair(.9,1.3,80)
    box('brass',1.0,1.75,1.5,2.05,D-.04,D-.01,(.9,.7,.4),.01); box('cloth',1.05,1.7,1.55,2.0,D-.045,D-.04,(.35,.45,.4)); 
    lathe('dwood',(.35,2.9,0),[(.14,0),(.14,.03),(.02,.05),(.018,1.4)],14,(.4,.3,.2)); lathe('shade2',(.35,2.9,1.38),[(.2,0),(.12,.26)],20,(1,.72,.42)); LAMP.append(((.35,2.9,1.5),(1,.68,.36),20,.08)); lamp(1.7,1.4,2.25,[12,20,9][k])
import bpy
R_=[r_tea,r_bar,r_clock,r_radio,r_coat,lambda:r_home(0),lambda:r_home(1),lambda:r_home(2)]
TX=dict(plank='floor',floor='floor',dwood='dwood',plas='plas',cloth='cloth',conc='plas2',trim=None,brass='rust')
S=int(sys.argv[1]) if len(sys.argv)>1 else 96
for ri,fn in enumerate(R_):
    kitr.P.clear(); LAMP.clear(); fn(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=S; c.max_bounces=6; c.use_denoising=True; c.sample_clamp_indirect=3
    for m,l in kitr.P.items():
        q=np.array([a[0] for a in l]).reshape(-1,3); uv=np.array([a[1] for a in l]).reshape(-1,2); t=np.array([np.tile(a[3],(4,1)) for a in l],float).reshape(-1,3); N=np.array([a[2] for a in l]).reshape(-1,3); sm=np.array([a[4]>0 for a in l]); n=len(q)//4
        me=bpy.data.meshes.new(m); me.vertices.add(n*4); me.loops.add(n*4); me.polygons.add(n); me.vertices.foreach_set('co',q.astype(np.float32).ravel()); me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32)); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',sm); me.update(); u=me.uv_layers.new(name='u'); u.data.foreach_set('uv',uv.astype(np.float32).ravel()); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[t,np.ones(n*4)].astype(np.float32).ravel()); me.normals_split_custom_set(N.tolist())
        mt=bpy.data.materials.new(m); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; b.inputs['Roughness'].default_value=dict(brass=.28,dwood=.38,glassy=.05,mirror=.04,floor=.3,plank=.35,conc=.4).get(m,.75); b.inputs['Metallic'].default_value=dict(brass=1,mirror=1).get(m,0)
        if m in('bulb','dial','shade2'): b.inputs['Emission Color'].default_value=(*t[0],1); b.inputs['Emission Strength'].default_value=dict(bulb=22,dial=3,shade2=5)[m]; nt.links.new(at.outputs['Color'],b.inputs['Base Color'])
        elif TX.get(m) and m!='brass': im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'/home/claude/rain/web/public/t/{TX[m]}_d.webp',check_existing=True); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(im.outputs[0],mx.inputs[6]); nt.links.new(at.outputs['Color'],mx.inputs[7]); hs=nt.nodes.new('ShaderNodeBrightContrast'); hs.inputs[1].default_value=.12; nt.links.new(mx.outputs[2],hs.inputs[0]); nt.links.new(hs.outputs[0],b.inputs['Base Color'])
        else: nt.links.new(at.outputs['Color'],b.inputs['Base Color'])
        if m=='glassy': b.inputs['Transmission Weight'].default_value=.55
        me.materials.append(mt); o=bpy.data.objects.new(m,me); sc.collection.objects.link(o)
    for p,col,e,r in LAMP: L=bpy.data.lights.new('l','POINT'); L.color=[min(1,x) for x in col]; L.energy=e*1.5; L.shadow_soft_size=r; o=bpy.data.objects.new('l',L); o.location=p; sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.09,.11,1); w.node_tree.nodes['Background'].inputs[1].default_value=.25
    # camera in front of the window: the whole pane exactly fills the picture
    dd=2.2; cm=bpy.data.cameras.new('c'); cm.sensor_width=36; cm.lens=36*dd/W; cm.clip_start=.05; C=bpy.data.objects.new('c',cm); C.location=(W/2,-dd,H/2); C.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(C); sc.camera=C
    sc.render.resolution_x=640; sc.render.resolution_y=600; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=.2; sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'/home/claude/rain/w/room{ri}.png'; bpy.ops.render.render(write_still=True); print('ROOM',ri,flush=True)
import cv2
A=np.zeros((1200,2560,3),np.uint8)
for i in range(8): A[(i//4)*600:(i//4)*600+600,(i%4)*640:(i%4)*640+640]=cv2.imread(f'/home/claude/rain/w/room{i}.png')
cv2.imwrite('/home/claude/rain/web/public/t/rooms.jpg',cv2.resize(A,(2048,1024),interpolation=cv2.INTER_AREA),[1,90])

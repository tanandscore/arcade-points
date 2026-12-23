import sys; sys.path.insert(0,'/home/claude/dwtown')
import bpy, math, numpy as np, ground
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/dwtown/town.blend'); ground.build()
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
a=sys.argv; cams={'street':((-1.0,-10.5,1.75),(.35,30,3.2),30),'saloon':((-3.4,.6,1.7),(5.5,8.2,3.6),24),'bank':((3.2,8.5,1.7),(-6,17.5,3.6),24),'wide':((-26,-22,14),(4,30,1),30),'porch':((5.9,-1.5,1.95),(4.9,20,2.1),26)}
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; s=nt.nodes.new('ShaderNodeTexSky')
types=[e.identifier for e in s.bl_rna.properties['sky_type'].enum_items]; s.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else types[0]; s.sun_disc=False
EL,AZ=math.radians(24),math.radians(float(a[5]) if len(a)>5 else 215) # azimuth from +y clockwise
s.sun_elevation=EL; s.sun_rotation=AZ
for k,v in(('air_density',1.),('aerosol_density',2.2),('dust_density',2.2)):
    if hasattr(s,k): setattr(s,k,v)
nt.links.new(s.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.22
L=bpy.data.lights.new('sun','SUN'); L.energy=5.2; L.angle=.012; L.color=(1,.80,.57); o=bpy.data.objects.new('sun',L); sc.collection.objects.link(o)
d=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
for i,p in enumerate(np.load('/home/claude/dwtown/lamps.npy')):
    q=bpy.data.lights.new('l','POINT'); q.energy=6; q.color=(1,.6,.28); q.shadow_soft_size=.05; x=bpy.data.objects.new('l',q); x.location=(p[0],p[1],p[2]+.35 if 0 else p[2]-.06); sc.collection.objects.link(x)
nm=a[1]; loc,tg,ln=cams[nm]; c=bpy.data.cameras.new('c'); c.lens=ln; co=bpy.data.objects.new('c',c); co.location=loc; co.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(co); sc.camera=co; c.clip_end=3000
sc.render.resolution_x,sc.render.resolution_y=int(a[2]),int(int(a[2])*9/16); sc.cycles.samples=int(a[3]); sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=6; sc.cycles.sample_clamp_indirect=4
vl=bpy.context.view_layer; vl.use_pass_mist=True; w.mist_settings.start=12; w.mist_settings.depth=900; w.mist_settings.falloff='LINEAR'
# haze through compositor-free path: save mist as second file via material override not needed: use shader-free depth from mist pass
sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'
sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
sc.render.filepath=f'/tmp/r_{nm}.exr'
bpy.ops.render.render(write_still=True)

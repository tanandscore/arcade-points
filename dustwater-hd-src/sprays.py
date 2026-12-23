import bpy,math,numpy as np,cv2
from scans import load
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=768; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
L=bpy.data.lights.new('s','SUN'); L.energy=1.6; L.angle=.6; so=bpy.data.objects.new('s',L); sc.collection.objects.link(so); so.rotation_euler=(.6,.3,0)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shoot(n,src,key,az,crop):
    obs=load(src); K=[o for o in obs if key in o.name]
    for o in obs:
        if o not in K: bpy.data.objects.remove(o)
    P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in K]); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; H=hi-lo
    for o in K:
        for m in o.data.materials:
            nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; k=b.inputs['Base Color'].links; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
            for l in list(b.inputs['Roughness'].links)+list(b.inputs['Metallic'].links): nt.links.remove(l)
            if k: # black surround in the photo becomes see-through
                for l in list(b.inputs['Alpha'].links): nt.links.remove(l)
                s=nt.nodes.new('ShaderNodeRGBToBW'); g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.006; nt.links.new(k[0].from_socket,s.inputs[0]); nt.links.new(s.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Alpha'])
    zc=lo[2]+H[2]*crop[0]; S=max(H[0],H[1],H[2])*crop[1]; cam.ortho_scale=S; co.location=(c[0]+math.sin(az)*6,c[1]-math.cos(az)*6,zc); co.rotation_euler=(math.pi/2,0,az); sc.render.filepath=f'/tmp/sp_{n}.png'; bpy.ops.render.render(write_still=True)
    for o in K: bpy.data.objects.remove(o)
J=[('0','searsia_lucida','lucida_a',.3,(.66,.62)),('1','searsia_lucida','lucida_c',1.4,(.55,.95)),('2','wild_rooibos_bush','bush_a',0,(.5,1.0)),('3','shrub_02','_c',.5,(.5,.95)),('4','othonna_cerarioides','_a',0,(.62,.62)),('5','grass_medium_02','_e',0,(.5,1.05)),('6','grass_medium_01','tall_a',0,(.5,1.05)),('7','wild_rooibos_bush','bush_b',1,(.5,1.02))]
for a in J: shoot(*a)
at=np.zeros((1024,2048,4),np.uint8)
for i in range(8):
    m=cv2.imread(f'/tmp/sp_{i}.png',-1).astype(np.float32); a=m[...,3:]/255; 
    bl=cv2.GaussianBlur(m[...,:3]*a,(0,0),14)/np.maximum(cv2.GaussianBlur(a[...,0],(0,0),14)[...,None],1e-3); rgb=m[...,:3]*a+bl*(1-a); o=cv2.resize(np.dstack([rgb,np.clip(a*1.35,0,1)*255]),(512,512),interpolation=cv2.INTER_AREA); 
    o[:3,:,3]=o[-3:,:,3]=0; o[:,:3,3]=o[:,-3:,3]=0; y,x=(i//4)*512,(i%4)*512; at[y:y+512,x:x+512]=np.clip(o,0,255)
cv2.imwrite('web/public/t/leaf.webp',at,[cv2.IMWRITE_WEBP_QUALITY,88]); k=at[...,3:]/255.; cv2.imwrite('/tmp/a.jpg',(at[...,:3]*k+np.array((120,150,180))*(1-k)).astype(np.uint8))

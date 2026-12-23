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

import sys
J=[('n0','fir_sapling','_a',.3,(.5,1.02)),('n1','fir_sapling','_c',1.4,(.5,1.02)),('n2','pine_sapling_small','_a',.4,(.5,1.02)),('n3','tree_small_02','',.4,(.80,.42)),('n4','fern_02','_b',0,(.5,1.02)),('n5','flower_ursinia','_a_',0,(.5,1.02)),('n6','tree_small_02','',2.1,(.72,.40)),('n7','flower_gazania','_f_',0,(.5,1.05))]
for a in J: shoot(*a)
sc.render.resolution_y=1024; sc.render.resolution_x=1024
for a in [('t0','fir_sapling_medium','_a_',.2,(.5,1.01)),('t1','fir_sapling_medium','_b_',1.0,(.5,1.01)),('t2','tree_small_02','',.3,(.5,1.01)),('t3','tree_small_02','',1.9,(.5,1.01))]: shoot(*a)
def fill(p,w,h):
    m=cv2.imread(p,-1).astype(np.float32); a=m[...,3:]/255
    bl=cv2.GaussianBlur(m[...,:3]*a,(0,0),14)/np.maximum(cv2.GaussianBlur(a[...,0],(0,0),14)[...,None],1e-3); rgb=m[...,:3]*a+bl*(1-a); o=cv2.resize(np.dstack([rgb,np.clip(a*1.35,0,1)*255]),(w,h),interpolation=cv2.INTER_AREA); o[:3,:,3]=o[-3:,:,3]=0; o[:,:3,3]=o[:,-3:,3]=0; return np.clip(o,0,255)
at=np.zeros((1024,2048,4),np.uint8)
for i in range(8): y,x=(i//4)*512,(i%4)*512; at[y:y+512,x:x+512]=fill(f'/tmp/sp_n{i}.png',512,512)
cv2.imwrite('web/public/t/leaf2.webp',at,[cv2.IMWRITE_WEBP_QUALITY,86]); tr=np.zeros((512,2048,4),np.uint8)
for i in range(4): tr[:,i*512:i*512+512]=fill(f'/tmp/sp_t{i}.png',512,512)
cv2.imwrite('web/public/t/trees.webp',tr,[cv2.IMWRITE_WEBP_QUALITY,86])
v=np.concatenate([at,tr]); k=v[...,3:]/255.; cv2.imwrite('/tmp/a.jpg',(v[...,:3]*k+np.array((120,150,180))*(1-k)).astype(np.uint8))

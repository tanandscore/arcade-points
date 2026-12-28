import sys,time,json,gzip,math,os; sys.path.insert(0,'/home/claude/dwtown')
import homes,protos,kit,town,places,solid,bpy,numpy as np
from mathutils import Vector
from homes import SH,IN,PN,SPOT,ROOM,GLOW
protos.MODS=protos.MODS+(homes,)
SKIPB={'glass','lit','inside','winp'}
def build(nm,lod):
    kit.rnd.seed(sum(map(ord,nm))*7); SH.clear();IN.clear();PN.clear();SPOT.clear();ROOM.clear();GLOW.clear();town.LAMPS.clear()
    protos.mode(lod); homes.LOD=lod; homes.KD[nm](); protos.mode(0); homes.LOD=0
def objs(d,lv):
    out=[]
    for m,b in d.items():
        if not b.f: continue
        me=bpy.data.meshes.new(lv+'_'+m); me.from_pydata(b.v,[],b.f); uv=me.uv_layers.new(name='UVMap'); idx=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',idx); uv.data.foreach_set('uv',np.array(b.uv,np.float32)[idx].ravel())
        ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.array(b.c,np.float32)[idx].ravel()); o=bpy.data.objects.new(lv+'_'+m,me); bpy.context.collection.objects.link(o); out.append(o)
        if m=='burlap': me.shade_smooth()
    return out
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in(bpy.data.meshes,bpy.data.materials,bpy.data.lights): 
        for m in list(c): c.remove(m)
def arr(me):
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); me.calc_loop_triangles(); tr=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tr); return co.reshape(-1,3),tr
def scene(S):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=S; sc.cycles.max_bounces=5; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=3; sc.render.threads_mode='FIXED'; sc.render.threads=1
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.55,.68,.95,1); bg.inputs[1].default_value=.92; return sc
def main():
    S=int(sys.argv[1]); only=sys.argv[2].split(','); tag=sys.argv[3]; sc=scene(S); out=bytearray(); man={}
    def put(a):
        while len(out)%4: out.append(0)
        o=len(out); out.extend(a.tobytes()); return [o,int(a.size)]
    for nm in only:
        man[nm]={}
        for lod in((0,) if nm[0]=='t' and nm[1:].isdigit() else (0,1)):
            t0=time.time(); clear(); build(nm,lod); interior_only=nm[0]=='t' and nm[1:].isdigit()
            groups=[(objs(SH,'S'),str(lod))]+([(objs(IN,'I'),'2'),(objs(PN,'P'),'3')] if lod==0 else [])
            allo=[o for g,_ in groups for o in g]; s_=lambda o:o.name.split('.')[0].split('_',1)[1]
            if lod==0:
                parts=[]
                for o in allo:
                    if s_(o) in('lit','winp','inside','rug'): continue
                    if interior_only and o.name[0]=='S': continue
                    v,t=arr(o.data); parts.append((v.astype(float),t.reshape(-1,3)))
                ix,iy,lo,hi,fl_=solid.raster(parts,.1); man[nm]['s']=[put(a) for a in(ix,(-iy-1).astype(np.int16),lo,hi,fl_)]; V=np.concatenate([p[0] for p in parts]); man[nm]['bb']=[*map(float,V.min(0)),*map(float,V.max(0))]
                man[nm]['sp']=[[k,round(x,2),round(z,2),round(-y,2),round(a,3)] for k,x,y,z,a in SPOT]; man[nm]['rm']=[[round(float(q),2) for q in r] for r in ROOM]; man[nm]['lp']=[[round(p.x,2),round(p.z,2),round(-p.y,2),e] for p,e in GLOW if e>=40]
            gm=bpy.data.materials.new('gr'); gm.use_nodes=True; em=gm.node_tree.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.80,.56,1); em.inputs[1].default_value=.55; gm.node_tree.links.new(em.outputs[0],gm.node_tree.nodes['Material Output'].inputs[0]); me=bpy.data.meshes.new('gr'); me.from_pydata([(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,60,-.02)],[],[(0,1,2,3)]); me.materials.append(gm); go=bpy.data.objects.new('gr',me); sc.collection.objects.link(go)
            wm=bpy.data.materials.new('white'); wm.use_nodes=True; wm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
            for o in allo:
                o.data.materials.clear(); o.data.materials.append(wm)
                if s_(o) in SKIPB: o.hide_render=True
            for p,e in GLOW:
                L=bpy.data.lights.new('l','POINT'); L.color=(1,.60,.29); L.energy=e*.85; L.shadow_soft_size=.12; x=bpy.data.objects.new('l',L); x.location=p-Vector((0,0,.12)); sc.collection.objects.link(x)
            tot={}
            for g,lv in groups:
                if interior_only and lv in('0','1'): continue
                Ls=[]
                for o in g:
                    me=o.data; n=len(me.vertices); s=s_(o); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); ir=np.tile(np.array([[.3,.3,.3]],np.float32),(n,1))
                    if s not in SKIPB:
                        P=np.empty_like(co); Fc=[]
                        for p in me.polygons: q=list(p.vertices); c=co[q]; ce=c.mean(0); P[q]=ce+(c-ce)*(.52 if lod==0 else .8)+np.array(p.normal)*.012; Fc.append(q)
                        pm=bpy.data.meshes.new('pp'); pm.from_pydata(P.tolist(),[],Fc); pm.materials.append(wm); x=bpy.data.objects.new('pp',pm); sc.collection.objects.link(x)
                        for a in('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(x,'visible_'+a,False)
                        at=pm.color_attributes.new('b','FLOAT_COLOR','POINT'); pm.color_attributes.active_color=at; bpy.ops.object.select_all(action='DESELECT'); x.select_set(True); bpy.context.view_layer.objects.active=x; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); r=np.empty(n*4,np.float32); pm.color_attributes['b'].data.foreach_get('color',r); ir=r.reshape(-1,4)[:,:3].copy(); bpy.data.objects.remove(x)
                        if n%4==0 and len(me.polygons)*4==n: q=ir.reshape(-1,4,3); ir=np.maximum(q,q.max(1,keepdims=True)*.6).reshape(-1,3)
                    no=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); _,tri=arr(me); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); U=np.zeros((n,2),np.float32); U[vi]=uv.reshape(-1,2); c=np.empty(len(me.loops)*4,np.float32); me.color_attributes['Col'].data.foreach_get('color',c); C=np.ones((n,3),np.float32); C[vi]=c.reshape(-1,4)[:,:3]
                    yup=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1); P=yup(co); lo_=P.min(0); ex=np.maximum(P.max(0)-lo_,1e-3); u0=U.min(0); ue=np.maximum(U.max(0)-u0,1e-4); e={'m':s,'n':n,'lo':[round(float(v),4) for v in lo_],'ex':[round(float(v),4) for v in ex],'uv':[round(float(v),4) for v in(*u0,*ue)]}; lo_=np.array(e['lo']); ex=np.array(e['ex']); u0=np.array(e['uv'][:2]); ue=np.array(e['uv'][2:])
                    q=np.zeros((n,4),np.uint16); q[:,:3]=np.clip(np.round((P-lo_)/ex*65535),0,65535); e['p']=put(q); q=np.zeros((n,4),np.int8); q[:,:3]=np.round(yup(no)*127); e['nm']=put(q); e['u']=put(np.clip(np.round((U-u0)/ue*65535),0,65535).astype(np.uint16)); q=np.zeros((n,4),np.uint8); q[:,:3]=np.round(np.clip(C/1.6,0,1)*255); q[:,3]=255; e['c']=put(q); q=np.zeros((n,4),np.uint8); q[:,:3]=np.round(np.sqrt(np.clip(ir/2,0,1))*255); q[:,3]=0 if lv=='2' else 255; e['i']=put(q)
                    e['x']=put(tri.astype(np.uint16) if n<65536 else tri.astype(np.uint32)); e['w']=2 if n<65536 else 4; Ls.append(e); tot[lv]=tot.get(lv,0)+len(tri)//3
                man[nm][lv]=Ls
            print(nm,lod,tot,round(time.time()-t0,1),'s',flush=True)
        open(f'gl/hm_{tag}.bin','wb').write(bytes(out)); json.dump(man,open(f'gl/hm_{tag}.json','w'))
if sys.argv[0].endswith("bakeh.py"): main()

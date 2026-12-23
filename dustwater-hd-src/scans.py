# photo-scanned models: lighten them for the browser and lay them out for a look
import bpy,sys,os,math,numpy as np
P='/home/claude/ph/'
TG=dict(namaqualand_boulder_02=2600,namaqualand_boulder_03=2200,namaqualand_boulder_04=2200,namaqualand_boulder_05=2200,namaqualand_boulder_06=2600,namaqualand_cliff_01=5000,namaqualand_cliff_02=6000,namaqualand_rocks_01=3500,namaqualand_stones_01=2500,rock_face_01=4000,rock_face_02=4000,dry_branches_medium_01=2500,dead_tree_trunk=2500,dead_quiver_trunk=2500,shrub_01=5000,shrub_02=4000,shrub_03=4000,shrub_04=4000,shrub_sorrel_01=3319,searsia_lucida=9000,wild_rooibos_bush=5000,othonna_cerarioides=7000,quiver_tree_01=8000,quiver_tree_02=8000,grass_medium_01=3000,grass_medium_02=3000,wine_barrel_01=1500,wooden_crate_02=1200,wooden_bucket_01=1600,Lantern_01=3000,wooden_lantern_01=2000,lantern_chandelier_01=3000,hatchet=1200,treasure_chest=4000,barrel_stove=3000,wine_bottles_01=3000,folding_wooden_stool=1800,Rockingchair_01=3000)
def load(n):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=P+n+'/m.gltf'); return [o for o in bpy.data.objects if o not in old and o.type=='MESH']
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in TG:
        for o in load(n):
            o.data.calc_loop_triangles(); d=o.dimensions; print(n,o.name,len(o.data.loop_triangles),tuple(round(x,2) for x in d),[m.name+':'+m.blend_method for m in o.data.materials if m])

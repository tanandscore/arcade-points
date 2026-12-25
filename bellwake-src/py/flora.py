import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *
P='/home/claude/bell/ph/'; O='/home/claude/bell/web/public/w/'
def lib(out,L,size):
    it=[];M={}
    for a,tri,sz in L:
        g=F(f'{P}{a}/{a}.gltf'); M.update(mats_of(g,sz,a+'|')); by={}
        for m in parts(g,a+'|'): by.setdefault(m['name'],[]).append(m)
        big=sorted(by.items(),key=lambda t:-sum(len(m['I']) for m in t[1]))[:tri[1] if isinstance(tri,tuple) else 9]; t=tri[0] if isinstance(tri,tuple) else tri
        for k,(n,ms) in enumerate(big):
            al=np.concatenate([m['V'] for m in ms]); c=np.array([(al[:,0].min()+al[:,0].max())/2,al[:,1].min(),(al[:,2].min()+al[:,2].max())/2]); tt=sum(len(m['I']) for m in ms); r=[]
            for m in ms: m['V']=m['V']-c; q=thin(m,max(60,t*len(m['I'])/tt),.12); r.append(q)
            s=al.max(0)-al.min(0); it.append((f'{a}.{k}',r,dict(s=[round(float(x),3) for x in s]))); print(a,k,n,s.round(2),[len(m['I']) for m in ms],'->',[len(m['I']) for m in r])
    write(O+out,it,M)
lib('flora.glb',[('celandine_01',(260,4),512),('nettle_plant',(900,6),512),('weed_plant_02',(420,5),512),('periwinkle_plant',(900,6),512),('dandelion_01',(420,3),512),('shrub_04',(2600,1),512),('shrub_sorrel_01',(300,5),512)],512)
lib('rocks.glb',[('rock_moss_set_01',(1500,6),1024),('rock_moss_set_02',(900,7),1024),('boulder_01',(1600,1),1024),('root_cluster_01',(5000,1),1024),('root_cluster_02',(1200,4),512),('pine_roots',(1600,2),512),('tree_stump_01',(2600,1),1024),('tree_stump_02',(2600,1),1024),('dead_tree_trunk_02',(4200,1),1024)],1024)
lib('props.glb',[('Barrel_01',(2600,1),1024),('Barrel_02',(2600,1),1024),('gothic_statue',(5000,1),1024),('brass_candleholders',(3000,3),512),('kite_shield',(3000,3),1024),('ornate_war_hammer',(5000,1),1024),('ornate_medieval_mace',(5000,1),1024),('antique_estoc',(5000,1),1024)],1024)

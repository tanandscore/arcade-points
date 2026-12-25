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

lib('props.glb',[('wine_barrel_01',(4200,1),1024),('wooden_barrels_01',(3600,4),1024),('rusted_spade_01',(3000,1),1024),('wooden_lantern_01',(3200,1),512),('treasure_chest',(4200,1),1024),('gothic_statue',(5000,1),1024),('brass_candleholders',(3000,3),512),('ornate_war_hammer',(5000,1),1024),('antique_estoc',(5000,1),1024),('stone_fire_pit',(6000,1),1024),('wooden_crate_01',(2600,1),1024),('wicker_basket_01',(4500,1),512),('wooden_bucket_02',(3000,1),512),('WoodenChair_01',(3000,1),512),('wooden_stool_01',(2200,1),512),('large_iron_gate',(6000,1),1024),('WoodenTable_02',(3000,1),1024),('wooden_axe',(3000,1),1024),('ornate_medieval_dagger',(3500,1),1024)],1024)

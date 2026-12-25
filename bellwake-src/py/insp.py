import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *
for n in sys.argv[1:]:
    g=G(f'/home/claude/bell/src/{n}.glb'); L=list(g.meshes()); V=np.concatenate([m['V'] for m in L]); print('==',n,'tris',sum(len(m['I']) for m in L),'box',V.min(0).round(2),V.max(0).round(2),'skins',len(g.j.get('skins',[])),'anims',[ (a.get('name') or '')[:22] for a in g.j.get('animations',[])][:8]); print('  mats',[(m['name'],len([1 for x in L if x['mat']==i])) for i,m in enumerate(g.j['materials'])][:14])
    if g.j.get('skins'): print('  bones',len(g.j['skins'][0]['joints']),[g.j['nodes'][k].get('name') for k in g.j['skins'][0]['joints']][:60])

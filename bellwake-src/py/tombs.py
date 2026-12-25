import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *
U='/mnt/user-data/uploads/Downloads/'; it=[];M={}
for k,f,H in(('tombA','tomb_of_elizabeth_norris.glb',0),('tombB','chest_tomb_of_edward_burford_c._1800.glb',0)):
    if not os.path.exists(U+f): print('missing',f); continue
    g=G(U+f); mm=mats_of(g,1024,k+'|'); [o.update(r=1.,m=0,rm=None,ds=True,mask=False) for o in mm.values()]; M.update(mm); ms=list(parts(g,k+'|')); al=np.concatenate([m['V'] for m in ms]); lo,hi=al.min(0),al.max(0); print(k,lo.round(2),hi.round(2)); c=[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]; r=[]; tt=sum(len(m['I']) for m in ms)
    for m in ms: m['V']=m['V']-c; r.append(thin(m,14000*len(m['I'])/tt,.01))
    it.append((k,r,dict(s=(hi-lo).round(2).tolist())))
write('/home/claude/bell/web/public/w/tombs.glb',it,M)

# light files made smaller: brightness in steps of two, colour as three small ratios, each kept together
import gzip,json,sys,numpy as np
for f in sys.argv[1:]:
    j=json.load(open(f+'.json'))
    if j.get('v')==2: continue
    b=np.frombuffer(gzip.open(f+'.bin').read(),np.uint8); n=j['vb']; a=b[:n*3].reshape(-1,3).astype(int); l=np.maximum(a.max(1),1); p=[np.round(l/2)]+[np.round(a[:,c]/l*24) for c in range(3)]; o=np.concatenate([x.astype(np.uint8) for x in p]+[b[n*3:]]).tobytes(); z=gzip.compress(o,9); open(f+'.bin','wb').write(z); j['v']=2; json.dump(j,open(f+'.json','w')); print(f,len(z))

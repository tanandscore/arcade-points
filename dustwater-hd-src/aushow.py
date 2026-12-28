import json,sys,base64,subprocess,collections
r=json.load(open(f'/tmp/au_{sys.argv[1]}.json')); F=r['F']; g=collections.defaultdict(list)
for k,v in F.items(): a,b=k.split('|'); g[a.split('-o')[0] if 0 else a].append((v['n'],b,v['max'],v['at'],max(v['cl'],key=v['cl'].get)))
for a in sorted(g,key=lambda a:-sum(x[0] for x in g[a])):
    L=sorted(g[a],reverse=True); print(a,sum(x[0] for x in L),'|',' ; '.join(f"{b} {n}x max{m} @{at} {c}" for n,b,m,at,c in L[:4]))
o=[]
for i,(l,u) in enumerate(r['P'][:60]):
    f=f'/tmp/ap_{i}.jpg'; open(f,'wb').write(base64.b64decode(u.split(',')[1])); o+=['-label',l[:44],f]
subprocess.run(['montage','-pointsize','11']+o+['-tile','10x','-geometry','190x178+1+1',f'/tmp/ap_{sys.argv[1]}.jpg'])

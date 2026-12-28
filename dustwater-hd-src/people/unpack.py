import sys,json
f=open(sys.argv[1],'rb'); h=json.loads(f.read(4096).decode().strip())
for n,s in h: open('src/'+n+'.glb','wb').write(f.read(s)); print(n,s)

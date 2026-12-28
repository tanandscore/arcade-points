import glob,hashlib,json,os,shutil
fs=[f for f in sorted(glob.glob('public/**/*',recursive=True)) if f.endswith(('.glb','.bin','.json','.webp','.woff2','.mp3')) and '/k/' not in f]
d={f[7:]:hashlib.md5(open(f,'rb').read()).hexdigest()[:8] for f in fs}
shutil.rmtree('public/k',ignore_errors=True); os.makedirs('public/k'); P={}; Z=2_000_000
for f in fs:
    b=open(f,'rb').read()
    if f.endswith(('.glb','.bin')) and len(b)>2_600_000:
        n=-(-len(b)//Z); P[f[7:]]=n
        for i in range(n): open(f'public/k/{d[f[7:]]}.{i}.bin','wb').write(b[i*Z:(i+1)*Z])
s=open('public/index.html').read(); open('public/index.html','w').write(s.replace('@H@',json.dumps(d,separators=(',',':'))).replace('@P@',json.dumps(P,separators=(',',':'))))

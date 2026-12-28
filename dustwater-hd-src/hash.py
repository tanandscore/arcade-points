import glob,hashlib,json
d={f[7:]:hashlib.md5(open(f,'rb').read()).hexdigest()[:8] for f in sorted(glob.glob('public/**/*',recursive=True)) if f.endswith(('.glb','.bin','.json','.webp','.woff2'))}
s=open('public/index.html').read(); open('public/index.html','w').write(s.replace('@H@',json.dumps(d,separators=(',',':'))))

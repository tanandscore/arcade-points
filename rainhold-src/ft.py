import subprocess,json,sys,time,os,urllib.request
def gh(q):
    for _ in range(3):
        r=subprocess.run(['gh','api','-X','GET','search/code','-f','q='+q,'-f','per_page=30'],capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout)['items']
        time.sleep(20)
    return []
def dl(repo,path,out):
    for br in('main','master'):
        try:
            b=urllib.request.urlopen(f'https://raw.githubusercontent.com/{repo}/{br}/'+urllib.request.quote(path),timeout=60).read()
            if len(b)>20000: open(out,'wb').write(b); return len(b)
        except Exception as e: pass
    return 0
for n in sys.argv[1:]:
    got={}
    for it in gh(f'{n}_diff filename:.import'):
        p=it['path'][:-7]; repo=it['repository']['full_name']; base=os.path.basename(p)
        if not base.startswith(n+'_diff') or base.endswith('.exr'): continue
        if '4k' in base or '8k' in base: continue
        d=os.path.dirname(p); ok={}
        for tag,alts in(('d',['diff']),('n',['nor_gl']),('r',['rough','arm'])):
            for a in alts:
                for ext in dict.fromkeys([base[-4:],'.jpg','.png']):
                    f=base.replace('_diff','_'+a)[:-4]+ext; o=f'tex_src/{n}_{tag}'+('A' if a=='arm' else '')+ext
                    if dl(repo,(d+'/' if d else '')+f,o): ok[tag]=o; break
                if tag in ok: break
        if 'd' in ok and 'n' in ok: got=ok; break
    print(n,got,flush=True); time.sleep(6)

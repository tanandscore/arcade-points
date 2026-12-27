# the whole game in one page that opens with a double click
import base64,os,re
D='/home/claude/val/web/dist/'; h=open(D+'index.html').read(); E=[]
for r,_,fs in os.walk(D):
    for f in sorted(fs):
        p=os.path.relpath(os.path.join(r,f),D)
        if p in('index.html','main.js') or p.startswith('f/'): continue
        E.append(f'<script>EMB["{p}"]="{base64.b64encode(open(D+p,"rb").read()).decode()}"</script>')
h=re.sub(r'url\(["\']?(f/[^"\')]+)["\']?\)',lambda m:'url(data:font/woff2;base64,'+base64.b64encode(open(D+m[1],'rb').read()).decode()+')',h)
js=open(D+'main.js').read().replace('</script','<\\/script'); t=re.search(r'<script[^>]*src="main\.js[^"]*"[^>]*></script>',h)[0]
h=h.replace(t,'<script>window.EMB={};window.VAL_ALL=1</script>'+''.join(E)+'<script type="module">'+js+'</script>'); open('/tmp/Shadow of Valoria.html','w').write(h); print(len(h)/1e6,'MB',len(E),'files')

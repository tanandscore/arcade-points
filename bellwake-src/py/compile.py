# turns the written script into what the game reads, and the list of lines to be spoken
import re,json,glob,sys; sys.path.insert(0,'/home/claude/bell/py')
import story as ST1
T={k:dict(v) for k,v in ST1.T.items()}; ids=set(T)
for f in sorted(glob.glob('/home/claude/bell/story/c*.txt'),key=lambda f:int(re.search(r'c(\d+)_',f)[1])):
    cur=None
    for n,l in enumerate(open(f)):
        l=l.rstrip()
        if not l: continue
        if l.startswith('=== '): cur=T.setdefault(l[4:],dict(say=[])); cur.setdefault('say',[]); continue
        if l.startswith('!do '): cur['do']=l[4:].split(','); continue
        if l.startswith('!goal'): continue
        if l.startswith('<- '): cur['back']=l[3:]; continue
        if l.startswith('-> '): cur['to']=l[3:]; continue
        if l.startswith('? '):
            p=[x.strip() for x in l[2:].split('|')]; c=dict(t=p[0].replace('can not','cannot'))
            if len(p)>1 and p[1]: c['need']=p[1]
            if len(p)>2 and p[2]: assert p[2].startswith('do:'),(f,n,l); c['do']=p[2][3:].split(',')
            if len(p)>3 and p[3]: c['to']=p[3]
            else: print('no target',f,n+1,l)
            cur.setdefault('ch',[]).append(c); continue
        w,t=l.split(': ',1); cur['say'].append([w,t.replace('can not','cannot')])
bad=0
for k,d in T.items():
    for x in [d.get('to'),d.get('back')]+[c.get('to') for c in d.get('ch',[])]:
        if x and x not in T: print('MISSING',k,'->',x); bad=1
BK=dict(ST1.BK); BK.update({'Wren':['Got him!','That is a goose dinner.','Sorry! Not sorry.','Hold still, please.'],'Nettle':BK['Nettle']+['Lie down, love.'],'Isolde':BK['Isolde']+['Cleanly done.'],'Sorrel':BK['Sorrel']+['Too hot for you?'],'Brannoc':BK['Brannoc']+['Mind your head.']})
sys.path.insert(0,'/tmp')
import subprocess
ph=json.loads(subprocess.run(['node','--input-type=module','-e',"import fs from 'fs';fs.copyFileSync('/home/claude/bell/web/src/data.js','/tmp/d.mjs');const D=await import('/tmp/d.mjs');const o=[];for(const k in D.FIGHT)for(const p of D.FIGHT[k].ph||[])if(p.say&&/[a-z]/i.test(p.say))o.push([D.FIGHT[k].foes[0][1],p.say]);console.log(JSON.stringify(o))"],capture_output=True,text=True).stdout or '[]')
L=[]; W=0
for d in T.values():
    for w,t in d['say']:
        if [w,t] not in L and t.strip('.'): L.append([w,t]); W+=len(t.split())
for w,l in BK.items(): L+=[[w,t] for t in l]
L+=[p for p in ph if p not in L]
json.dump(dict(t=T,b=BK),open('/home/claude/bell/web/public/story.json','w'),ensure_ascii=False,separators=(',',':')); json.dump(L,open('/home/claude/bell/vo/lines.json','w'),ensure_ascii=False)
from collections import Counter; print(len(T),'scenes',len(L),'lines',W,'words','bad' if bad else 'all linked'); print(Counter(w for w,_ in L))

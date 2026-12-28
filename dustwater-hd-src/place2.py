# puts the new designs on the old plots, never the same house twice in a row, and packs everything for the game
import sys,json,gzip,math,random; sys.path.insert(0,'/home/claude/dwtown')
import numpy as np, layout, ground, os
G='gl/'; 
if not os.path.exists(G+'old_protos.json'): os.system('cp gl/protos.json gl/old_protos.json; cp gl/protos.bin.gz gl/old_protos.bin.gz')
O=json.load(open(G+'old_protos.json')); OB=gzip.open(G+'old_protos.bin.gz').read(); N={};NB={}
for t in('a','b','c','d','e','f','g','h','j'):
    m=json.load(open(G+f'hm_{t}.json')); b=open(G+f'hm_{t}.bin','rb').read()
    for k in m: N[k]=m[k]; NB[k]=b
REP={*('h%d'%i for i in range(1,6)),'c1','c2',*('f%d'%i for i in range(1,13)),'bar','ad1','ad2','ad3','chapel','barn'}
out=bytearray(); P={}
def put(src,ref,sz):
    n=ref[1]*sz
    while len(out)%4: out.append(0)
    o=len(out); out.extend(src[ref[0]:ref[0]+n]); return [o,ref[1]]
def copy(k,p,src):
    q={'bb':[round(v,2) for v in p['bb']]}; q['s']=[put(src,p['s'][i],[2,2,1,1,1][i]) for i in range(5)]
    for l in('0','1','2','3'):
        if l in p: q[l]=[{**e,'p':put(src,e['p'],2),'nm':put(src,e['nm'],1),'u':put(src,e['u'],2),'c':put(src,e['c'],1),'i':put(src,e['i'],1),'x':put(src,e['x'],e['w'])} for e in p[l]]
    for x in('sp','rm','lp'):
        if x in p: q[x]=p[x]
    P[k]=q
for k in O['p']:
    if k not in REP: copy(k,O['p'][k],OB)
for k in N: copy(k,N[k],NB[k])
TC={'dw':(0,20,150),'pr':(900,165,140),'sr':(-900,-15,130),'cp':(-60,-885,90),'st':(420,-810,95),'tc':(70,862,90)}
def zone(x,y):
    for k,(a,b,r) in TC.items():
        if math.hypot(x-a,y-b)<r: return k
    return 'fm'
HO=dict(dw=['n01','n02','n20','n08','n10','n18','n13','n09','n22','n06','n17','n12'],pr=['n03','n07','n19','n12','n17','n21','n18','n02','n13','n01','n15'],sr=['n04','n11','n06','n14','n05','n16','n15','n09'],st=['a01','a02','a03','a04','a05','a06'],cp=['n06','n16','n04'],tc=['n04','n05','n14','n16'],fm=['n12','n05','n20','n21','n09','n06','n08','n17'])
SO=dict(dw=['s22','s21','s15','s16','s20','s07','s19','s23','s13','s17','s05','s14'],pr=['s01','s06','s09','s10','s08','s21','s20','s15','s16','s14','s17','s07','s13','s23','s02','s19','s18','s05'],sr=['s03','s11','s22','s12','s18','s19','s23','s16','s05','s21','s07','s13'],st=['s04','s24'],cp=['s05'],tc=['s03'],fm=[])
# paint: [board, tint] choices; trims; roofs
C=lambda *a:list(a); W=('pwhite',(1,1,1))
PA=dict(dw=[W,('pochre',(1,1,1)),('pblue',(1,1,1)),('pgreen',(1,1,1)),('pwhite',(1.02,.93,.74)),('woodgrey',(1,1,1)),('pred',(1.05,.95,.9)),('pwhite',(.80,.90,.80)),('pbrown',(1.2,1.1,1.0)),('wood',(1,1,1))],
 pr=[W,('pwhite',(.78,.88,.95)),('pred',(1.15,1,.95)),('pwhite',(1.0,.90,.66)),('pblue',(1.12,1.1,1.05)),('pgreen',(1.15,1.12,1.0)),('pwhite',(.96,.80,.72)),('pochre',(1.15,1.1,.95)),('pwhite',(.78,.88,.72)),('pbrown',(1.35,1.2,1.1))],
 sr=[('woodgrey',(1,1,1)),('wood',(.8,.78,.76)),('woodgrey',(.78,.76,.74)),('wood',(1,1,1)),('pred',(.8,.75,.72)),('woodgrey',(1.15,1.05,.95)),('pwhite',(.72,.72,.70))],st=[('pwhite',(1.1,1.0,.88)),('pwhite',(1.12,.94,.76)),('pwhite',(1.0,.86,.76))],cp=[('woodgrey',(1,1,1)),W],tc=[('wood',(1,1,1)),('woodgrey',(.9,.88,.85))],fm=[W,('pred',(1,1,1)),('pochre',(1,1,1)),('pwhite',(.85,.92,.95)),('woodgrey',(1,1,1)),('pgreen',(1,1,1)),('pblue',(1,1,1))])
TR=[('pwhite',(1,1,1)),('pgreen',(1,1,1)),('pbrown',(1,1,1)),('pred',(1,1,1)),('pblue',(1,1,1)),('pochre',(1,1,1))]; TRR=[('wood',(.85,.82,.8)),('woodgrey',(1,1,1)),('pbrown',(1,1,1)),('wooddark',(1.3,1.25,1.2))]; TRS=[('wood',(1,1,1)),('pblue',(1.1,1.15,1.2)),('pgreen',(1.1,1.1,1)),('pbrown',(1.2,1.1,1)),('pblue',(.8,1.0,1.1))]
RF=[('woodgrey',(1,1,1)),('wooddark',(1.5,1.4,1.35)),('wood',(.75,.72,.70)),('woodgrey',(.72,.70,.68)),('woodgrey',(1.12,1.0,.86))]
rd=np.concatenate([np.array([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(Q,Q[1:]) for t in np.arange(0,1,2/max(2,math.hypot(b[0]-a[0],b[1]-a[1])))]) for k,Q in layout.RD.items() if not k.startswith('farm')])
MAIN=[(1,7,9.6,12),(1,17.2,7.4,10),(1,27.4,8.6,11),(1,37.5,7.2,9),(1,47.4,8.4,10),(-1,6.2,8.4,11),(-1,16.8,8,10),(-1,26.4,7,9),(-1,36.4,8.6,10),(-1,47.2,9.4,12),(-1,-4.4,7.6,10),(1,-4.4,7.6,10)]
occ=[] # cx,cy,ang,(x0,y0,x1,y1)
for s,y,w,d in MAIN: occ.append((0,0,0,(7.2-2.6,y-w/2,7.2+d+.4,y+w/2) if s>0 else (-7.2-d-.4,y-w/2,-7.2+2.6,y+w/2)))
occ.append((0,0,0,(-4.4,69,4.4,84.4)))
def corners(o,m=0.):
    x,y,a,(x0,y0,x1,y1)=o; c,s=math.cos(a),math.sin(a); return [(x+u*c-v*s,y+u*s+v*c) for u in np.linspace(x0-m,x1+m,6) for v in np.linspace(y0-m,y1+m,6)]
def inside(o,p,m=0.):
    x,y,a,(x0,y0,x1,y1)=o; c,s=math.cos(a),math.sin(a); u=(p[0]-x)*c+(p[1]-y)*s; v=-(p[0]-x)*s+(p[1]-y)*c; return x0-m<u<x1+m and y0-m<v<y1+m
def hit(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])<60 and (any(inside(b,p) for p in corners(a)) or any(inside(a,p) for p in corners(b))) if not(a[0]==0==b[0]) else any(inside(b,p) for p in corners(a))
bb=lambda k:(lambda q:(q[0],q[1],q[3],q[4]))(P[k]['bb'])
old=[]; new=[]; SMALL={'fence','wall','gate','hay','wood','well','wagon','pier','bridge2','logs','tentp','outh','windp','tower'}
for b in O['b']:
    k,x,h,z,a=b; y=-z
    if k in REP: old.append((k,x,y,a,h))
    else:
        new.append([k,x,h,z,a]); q=P[k]['bb']
        if k not in('fence','pier','bridge2'): occ.append((x,y,a,(q[0],max(q[1],-2.6),q[3],q[4])))
rnd=random.Random(5); used={}; near=[]; res=[]; seq={}
def ok(k,x,y,a,skip):
    o=(x,y,a,bb(k)); 
    if any(inside(o,p,1.6) for p in rd if abs(p[0]-x)<25 and abs(p[1]-y)<25): return False
    if any(hit(o,q) for q in occ): return False
    return not any(hit(o,(q[1],q[2],q[3],(q[5][0],max(q[5][1],-2.6),q[5][2],q[5][3]))) for q in rest if q is not skip and math.hypot(q[1]-x,q[2]-y)<34)
OLDB={k:(lambda q:(q[0],q[1],q[3],q[4]))(O['p'][k]['bb']) for k in REP}
rest=[(*o,OLDB[o[0]]) for o in old]; drop=[]; rep=0
for it in list(rest):
    k0,x,y,a,h,_=it; z=zone(x,y); u=used.setdefault(z,{}); 
    if k0=='chapel': L=['chap' if z!='sr' else 'chap2']
    elif k0=='barn': L=['barn%d'%(1+(i%3)) for i in range(len(used.get('bn',{})),len(used.get('bn',{}))+3)]; used.setdefault('bn',{})[len(used.get('bn',{}))]=1
    elif k0=='bar': L=['bunk2','bunk'] if z=='tc' else ['bunk']
    elif k0[0]=='f': L=SO[z]
    else: L=HO[z]
    # a second go: a home on a shop plot is fine, but not the other way round
    L2=sorted(L,key=lambda k:(u.get(k,0)+sum(3 for q in near if q[0]==k and math.hypot(q[1]-x,q[2]-y)<45),L.index(k)*.001)); 
    if k0[0]=='f' and k0!='fence': 
        c=[k for k in L2 if u.get(k,0)<(2 if len(L)>12 else 1 if z=='dw' else 2) ]; L2=c+sorted(HO[z],key=lambda k:u.get(k,0)+sum(3 for q in near if q[0]==k and math.hypot(q[1]-x,q[2]-y)<45))
    if z=='st' and used.get('st',{}).get('s04',0)==0: L2=['s04']+L2
    elif z=='st' and used['st'].get('s24',0)==0: L2=['s24']+L2
    if z=='tc' and k0!='bar' and used['tc'].get('s03',0)==0: L2=['s03']+L2
    if z=='cp' and k0=='c2': L2=['s05']+L2
    got=None
    for k in L2:
        for back in(0,.8,-.6,1.6):
            x2,y2=x-math.sin(a)*back,y+math.cos(a)*back
            if ok(k,x2,y2,a,it): got=(k,x2,y2); break
        if got: break
    rest.remove(it)
    if not got: drop.append((k0,round(x),round(y),z)); continue
    k,x,y=got; u[k]=u.get(k,0)+1; near.append((k,x,y)); occ.append((x,y,a,(bb(k)[0],max(bb(k)[1],-2.6),bb(k)[2],bb(k)[3])))
    pal=PA[z]; i=seq[z]=seq.get(z,rnd.randrange(9))+1; p=pal[(i*3)%len(pal)] if len(pal)%3 else pal[i%len(pal)]; tr={'sr':TRR,'tc':TRR,'cp':TRR,'st':TRS}.get(z,TR)
    if k[:4]=='barn': p=[('pred',(1,1,1)),('woodgrey',(1,1,1)),('pred',(.75,.7,.68)),('wood',(.9,.88,.85)),('pbrown',(1.1,1,1)),('pwhite',(.9,.9,.88))][len(used['bn'])%6]
    if k[:4]=='chap': p=W
    t=rnd.choice([q for q in tr if q[0]!=p[0]]); d=rnd.choice([q for q in(TR if z not in('sr','tc','cp') else TRR) if q[0]!='pwhite']); r=rnd.choice(RF)
    g=np.array([(x+u_*math.cos(a)-v*math.sin(a),y+u_*math.sin(a)+v*math.cos(a)) for u_ in(bb(k)[0]*.8,0,bb(k)[2]*.8) for v in(max(bb(k)[1],-1.5),bb(k)[3]*.5,bb(k)[3]*.9)]); hh=ground.hgt(g[:,0],g[:,1]); zz=float(np.median(hh))-.02 if hh.max()-hh.min()<.5 else float(hh.min()*.35+hh.max()*.65)
    new.append([k,round(x,2),round(zz,3),round(-y,2),round(a,4),{'P':p,'T':t,'D':d,'R':r,'S':{'dw':'dw','pr':'pr','sr':'sr','st':'st'}.get(z,'cp')}])
# rooms of the first town
for i,(s,y,w,d) in enumerate(MAIN[1:]):
    T={0:1,1:2,2:3,3:4,4:5,5:6,6:7,7:8,8:9,9:10,10:11}[i]; new.append(['t%02d'%T,7.2*s,0,-y,round((-math.pi/2 if s>0 else math.pi/2),4)])
new.append(['t12',0,0,-70,0]); gz=float(ground.hgt(np.float64(334),np.float64(148))); new.append(['t13',334,round(gz,3),-148,round(-math.pi/2,4)])
# plots where a house goes up while the story goes on
C10,C15=54,130
import re as _re
PL=0; rest=[]
for z,(cx,cy) in(('pr',(900,165)),('dw',(0,30)),('sr',(-900,-15))):
    best=None
    for r in range(46,120,3):
        for t in range(0,360,9):
            x,y=cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t)); a=math.atan2(cy-y,cx-x)+math.pi/2
            if zone(x,y)!=z: continue
            g=np.array([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u in(-5,0,5) for v in(-2,3,8)]); hh=ground.hgt(g[:,0],g[:,1])
            if hh.max()-hh.min()>.9 or any(math.hypot(x+math.cos(a+math.pi/2)*3-TX,y+math.sin(a+math.pi/2)*3-TY)<9 for TX,TY in [(q[1],-q[3]) for q in new if q[0][:2] not in('fe','wa')]): continue
            if ok('fr2',x,y,a,None): best=(x,y,a,hh); break
        if best: break
    if not best: print('no plot',z); continue
    x,y,a,hh=best; zz=float(np.median(hh))-.02; sk={'P':PA[z][1],'T':W if z!='sr' else TRR[0],'D':('pred',(1,1,1)),'R':RF[0],'S':'pr'}
    for k,lo,hi in(('fr1',-1,C10),('fr2',C10,C15),('n01',C15,9999)): new.append([k,round(x,2),round(zz,3),round(-y,2),round(a,4),sk,[lo,hi]])
    occ.append((x,y,a,(-7,-3,7,8))); print('plot',z,round(x),round(-y))
from collections import Counter
print('dropped',drop); print({z:Counter(u).most_common(40) for z,u in used.items() if z!='bn'}); 
ref={b[0] for b in new}; print('unused',set(P)-ref)
json.dump({'p':P,'b':new},open(G+'protos.json','w'),separators=(',',':')); open(G+'protos.bin.gz','wb').write(gzip.compress(bytes(out),8)); print('SIZE',len(out)/1e6,os.path.getsize(G+'protos.bin.gz')/1e6,'json',os.path.getsize(G+'protos.json')/1e6)

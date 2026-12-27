from PIL import ImageChops
def warm(tone=(224,200,165),sat=.55):
    def f(o):
        d=o.get('d')
        if d is None or o.get('done'): return
        a=np.asarray(d.convert('RGB')).astype(np.float32); l=a.mean(2,keepdims=True); a=l+(a-l)*sat; a=a/a.reshape(-1,3).mean(0)*np.array(tone)*.78; o['d']=Image.fromarray(a.clip(0,255).astype(np.uint8)); o['done']=1; o['m']=0; o['rm']=None; o['r']=.82
    return f
def both(*F): return lambda o:[f(o) for f in F]
piece('marc','mq_arch',None,.00088,0,5200,1024,err=.03,fix=both(warm(),small(1024))); piece('mpil','mq_pil',None,.00072,0,4600,1024,err=.03,fix=both(warm(),small(1024))); piece('mwal','mq_wall',None,.001,0,None,1024,fix=both(warm(),small(1024)))
for m in I_['marc'][1].values(): m['n']=m['n'].resize((768,768)) if m.get('n') else None
def wood(o): o.update(d=None,n=None,rm=None,f=[.13,.062,.028,1],r=.42,m=.1)
def gilt(o): o.update(d=None,n=None,rm=None,f=[.62,.40,.15,1],r=.36,m=.9)
def front(nm):   # nobody sees the back of a screen
    for m in I_[nm][0]:
        k=m['N'][m['I']][:,:,2].mean(1)>-.6; q,iv=np.unique(m['I'][k],return_inverse=True); m.update(V=m['V'][q],N=m['N'][q],uv=m['uv'][q],I=iv.reshape(-1,3))
    print(nm,'front',sum(len(m['I']) for m in I_[nm][0]))
piece('lat5','pan5',None,.001,0,None,fix=gilt); front('lat5'); piece('lat8','pan8',None,.001,0,11000,err=.04,fix=wood); front('lat8')
piece('tdome','dom',None,.302,0,None,1024,fix=lambda o:o.update(m=0,r=.45,ds=True)); piece('otab','ottable',None,.0028,0,None,512)
for i in range(4): piece(f'cus{i}','pillows',[i*3,i*3+1],.0072,0,None,512,fix=small(512)); piece(f'rug{i}','pillows',[i*3+2],.0085,0,None,1024,fix=lambda o:(o.update(d=o['d'].resize((768,768),3) if o.get('d') else None,rm=None,m=0,r=.95),o.update(n=o['n'].resize((512,512),3)) if o.get('n') else 0))
save('web/public/k5.glb',['corn','wdoor','marc','mpil','mwal'],78); save('web/public/k6.glb',['lat5','lat8','tdome','otab']+[f'cus{i}' for i in range(4)]+[f'rug{i}' for i in range(4)],76)
for k in('corn','wdoor','marc','mpil','mwal','lat5','lat8','tdome','otab','cus0','cus1','rug0','rug1','rug2','rug3'): write('/tmp/q_'+k+'.glb',[(k,I_[k][0],None)],I_[k][1])

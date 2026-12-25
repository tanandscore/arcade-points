# front and side views with a ruler, for placing joints by eye. y from 0 (feet) to 1 (crown)
import sys; sys.path.insert(0,'/home/claude/bell/py')
from glbw import *
from PIL import ImageDraw
def views(V,C,N,S=900):
    lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; X=(V-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])/H; o=[]
    for ax,dp,sg in((0,2,1),(2,0,-1)):
        W=int(S*.85); im=np.full((S,W,3),200,np.uint8); u=(X[:,ax]*sg*S*.95+W/2).astype(int); v=(S*.985-X[:,1]*S*.95).astype(int); k=np.argsort(X[:,dp]*(1 if ax==0 else 1)); k=k[(u[k]>0)&(u[k]<W-1)&(v[k]>0)&(v[k]<S-1)]; c=(C*(.45+.55*np.clip(N[:,dp][:,None]*.7+N[:,1][:,None]*.5+.2,0,1))*1.6).clip(0,255).astype(np.uint8)
        for a in(0,1):
            for b in(0,1): im[v[k]+a,u[k]+b]=c[k]
        i=Image.fromarray(im); d=ImageDraw.Draw(i)
        for t in range(0,21):
            y=S*.985-t*.05*S*.95; d.line((0,y,W,y),fill=(255,60,60) if t%2==0 else (255,170,170)); 
            if t%2==0: d.text((2,y-11),f'{t*.05:.1f}',fill=(180,0,0))
        for t in range(-8,9):
            x=W/2+t*.05*S*.95; d.line((x,0,x,S),fill=(60,60,255) if t%2==0 else (170,170,255)); 
            if t%2==0: d.text((x+2,2),f'{t*.05*sg:.1f}',fill=(0,0,180))
        o.append(i)
    W=Image.new('RGB',(o[0].width*2,S)); W.paste(o[0],(0,0)); W.paste(o[1],(o[0].width,0)); return W
SKIP=('Tools','weapon','Luggage','Accessoires')
def load(n):
    g=G(f'/home/claude/bell/src/{n}.glb'); L=list(g.meshes()); T={}; Vs=[];Cs=[];Ns=[]
    for m in L:
        mt=g.j['materials'][m['mat']]; t=mt.get('pbrMetallicRoughness',{}).get('baseColorTexture'); 
        if m['N'] is None: m['N']=normals(m['V'],m['I'])
        if t:
            if m['mat'] not in T: T[m['mat']]=np.asarray(g.img(t['index']).convert('RGB').resize((1024,1024)))
            uv=m['uv']%1; c=T[m['mat']][(uv[:,1]*1023).astype(int),(uv[:,0]*1023).astype(int)]
        else: c=np.full((len(m['V']),3),150)
        if m['V'].shape[0]==0 or mt['name'] in SKIP: continue
        Vs.append(m['V']);Cs.append(c);Ns.append(m['N'])
    return g,np.concatenate(Vs),np.concatenate(Cs).astype(float),np.concatenate(Ns)
if __name__=='__main__':
    for n in sys.argv[1:]: g,V,C,N=load(n); views(V,C,N).save(f'/tmp/g_{n}.jpg',quality=85); print(n,V.min(0),V.max(0))

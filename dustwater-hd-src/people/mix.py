# python3 mix.py <name>.. : a real clothed body + a real face + a real hat = one person of the valley
import sys; _me=sys.argv[1:]; sys.argv=['x']; exec(open('/home/claude/dwtown/w/west.py').read().split("if __name__=='__main__':")[0])
import glob
def rd(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; T={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32,5120:np.int8,5122:np.int16}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or n*T().itemsize; x=np.frombuffer(b,np.uint8,count=st*(a['count']-1)+n*T().itemsize,offset=o); x=np.lib.stride_tricks.as_strided(x,(a['count'],n*T().itemsize),(st,1)).copy().view(T); return x.astype(np.float32)/{5121:255,5123:65535,5120:127}.get(a['componentType'],1) if a.get('normalized') else x
class Head:
    def __init__(s,n):
        global BJ,SK,ND,NAME,PAR,R0,T0,ID,LX
        f=open(W_+f'heads/{n}.glb','rb').read(); k=struct.unpack('<I',f[12:16])[0]; j=json.loads(f[20:20+k]); b=f[20+k+8:]
        BJ=j; SK=j['skins'][0]['joints']; ND=j['nodes']; NAME=[x.get('name','') for x in ND]; PAR={c:i for i,x in enumerate(ND) for c in x.get('children',[])}; PAR={c:p for c,p in PAR.items() if NAME[p].startswith('Bip01')}; R0={};T0={}
        for i in SK: world(i)
        ID={q:NAME.index('Bip01'+(' '+q if q else '')) for q in ID}; LX=np.sign(T0[ID['L UpperArm']][0]); s.p=[]
        for nd in ND:
            if 'mesh' not in nd: continue
            sk=j['skins'][nd.get('skin',0)]['joints']
            for p in j['meshes'][nd['mesh']]['primitives']:
                a=p['attributes']; ji=rd(j,b,a['JOINTS_0']).astype(int); w=rd(j,b,a['WEIGHTS_0']); w=w/(w.sum(1,keepdims=True)+1e-9); V=rd(j,b,a['POSITION']); W=np.zeros((len(V),len(SK)),np.float32); mp=np.array([SK.index(x) for x in sk]); 
                for q in range(4): W[np.arange(len(V)),mp[ji[:,q]]]+=w[:,q]
                s.p.append(dict(k=j['materials'][p['material']]['name'][2:].split('.')[0],V=V,N=rd(j,b,a['NORMAL']),uv=rd(j,b,a['TEXCOORD_0']),I=rd(j,b,p['indices']).reshape(-1,3).astype(int),W=W))
        d=glob.glob(f'/home/claude/dwtown/rb*/{n}')[0]; t=lambda k:([x for x in glob.glob(d+f'/*{k}.tga') if 'glass' not in x] or [None])[0]; s.tex=dict(head=t('head_color'),headn=t('head_normal'),op=t('opacity_color'))
        q=np.concatenate([m['V'] for m in s.p if m['k']=='head']); s.top=q[:,1].max(); z=q[(q[:,1]<s.top-.055)&(q[:,1]>s.top-.10)]; s.c=np.array([(z[:,0].min()+z[:,0].max())/2,(z[:,2].min()+z[:,2].max())/2]); s.w=np.ptp(z[:,0]); s.d=np.ptp(z[:,2])
HATS={ # source, where the brim sits, the hat's inner middle and width, all in shares of the height
 'cowboy':dict(src='cowboy',yb=.922,c=(0,.012),w=.098,sel=lambda x,y,z,r:(y>.930)|((r>.056)&(y>.893))),
 'rugged':dict(src='rugged',yb=.935,c=(0,.012),w=.088,sel=lambda x,y,z,r:(y>.938)|((r>.052)&(y>.915))),
 'dusty':dict(src='dusty',yb=.930,c=(-.035,.012),w=.086,sel=lambda x,y,z,r:(y>.940)|((r>.056)&(y>.905))),
 'outlaw':dict(src='outlaw',yb=.930,c=(.004,.010),w=.090,sel=lambda x,y,z,r:(y>.938)|((r>.056)&(y>.895))),
 'western':dict(src='western',yb=.922,c=(0,.0),w=.100,sel=lambda x,y,z,r:(y>.932)|((r>.056)&(y>.885))),
}
BODY={ # where the scan's own head is cut away: from yc up inside rc of the neck, and everything above yt
 'cowboy':dict(e='hero',cut=(.836,.050,.888),nc=(0,.01)),'rugged':dict(e='out1',cut=(.850,.048,.905),nc=(0,.012)),'dusty':dict(e='old',cut=(.822,.046,.880),nc=(-.036,.012)),'western':dict(e='farmer',cut=(.812,.044,.872),nc=(0,.004)),'coat':dict(e='coat',cut=(.838,.040,.872),nc=(0,.01)),'dress':dict(e='dress',cut=(.835,.05,.850),nc=(0,0)),'outlaw':dict(e='boss',cut=(.848,.044,.893),nc=(.008,.0)),
}
GC={}
def grab(src):
    if src not in GC: GC[src]=G(W_+f'src/{src}.glb')
    return GC[src]
def norm(src):
    g=grab(src); L=list(g.meshes()); V=np.concatenate([m['V'] for m in L]); lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; return g,L,np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]),H
def tint(im,f,sz):
    a=np.asarray(im.convert('RGB').resize((sz,sz),Image.LANCZOS)).astype(np.float32)/255; return Image.fromarray((f(a).clip(0,1)*255).astype(np.uint8)) if f else im.convert('RGB').resize((sz,sz),Image.LANCZOS)
def mix(name,c):
    hd=Head(c['head']); B=BODY[c['body']]; e=dict(PEOPLE[B['e']]); yc,rc,yt=B['cut']; nx,nz=B['nc']; old=e.get('cut')
    e['cut']=lambda x,y,z:((y>yc)&(np.hypot(x-nx,z-nz)<rc))|(y>yt)|(old(x,y,z) if old else False)
    e['col']=c.get('col'); e['mcol']=c.get('mcol',{}); e['mfun']=c.get('mfun',{}); e['tri']=c.get('tri',17000); e['tx']=c.get('tx',1024 if not c.get('hi') else 2048); e.pop('hat',None); e['H']=c.get('H',e.get('H') if c['body']=='dress' else None); e['wide']=c.get('wide',1); e['add']=(hd,c); e['bakeas']=B['e']
    return rig(name,e)
def extra(c,hd,Xh,S):
    "the face, the hair and the hat, already in this person's own place"
    out=[]; hj=T0[ID['Head']]; off=Xh-hj; k=c.get('hs',1.0); mv=lambda V:(V-hj)*k+Xh; hat=HATS.get(c.get('hat')); brim=hd.top-.098+c.get('hy',0)
    im=lambda f:Image.open(f)
    for m in hd.p:
        if m['k'] not in('head','opacity'): continue
        I=m['I']
        if hat and m['k']=='opacity': I=I[(m['V'][I][:,:,1]<brim+.012).any(1)]
        if m['k']=='opacity' and hd.tex['op'] is None: continue
        if len(I)==0: continue
        q,iv=np.unique(I,return_inverse=True); mat='face' if m['k']=='head' else 'hair'; out.append((dict(V=mv(m['V'][q]),N=m['N'][q],uv=m['uv'][q],I=iv.reshape(-1,3),mat=mat),m['W'][q]))
    M={'face':dict(d=tint(im(hd.tex['head']),c.get('skin'),1024),n=im(hd.tex['headn']).convert('RGB').resize((1024,1024),Image.LANCZOS),r=.62,mask=False)}
    if hd.tex['op']: 
        o=im(hd.tex['op']).convert('RGBA').resize((1024,1024),Image.LANCZOS); 
        if c.get('hair'): a=np.asarray(o).astype(np.float32)/255; a=a.copy(); a[...,:3]=c['hair'](a[...,:3]).clip(0,1); o=Image.fromarray((a*255).astype(np.uint8))
        M['hair']=dict(d=o,n=None,r=.75,mask=True)
    if hat:
        g,L,o0,H=norm(hat['src']); cx,cz=hat['c']; s=(hd.w+.012)*k/hat['w']; Vs=[]
        for m in L:
            v=(m['V']-o0)/H; r=np.hypot(v[:,0]-cx,(v[:,2]-cz)*.88); kk=hat['sel'](*v.T,r); I=m['I'][kk[m['I']].all(1)]
            if len(I)<30: continue
            q,iv=np.unique(I,return_inverse=True); n=(m['N'] if m['N'] is not None else normals(m['V'],m['I']))[q]; Vs.append(dict(V=v[q],N=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9),uv=m['uv'][q],I=iv.reshape(-1,3),mat=m['mat']))
        u={}
        for m in Vs: u.setdefault(m['mat'],[]).append(m)
        for mi,l in u.items():
            f=0;A=[]
            for m in l: A.append(m['I']+f); f+=len(m['V'])
            m=dict(V=np.concatenate([q['V'] for q in l]),N=np.concatenate([q['N'] for q in l]),uv=np.concatenate([q['uv'] for q in l]),I=np.concatenate(A)); m=thin(m,1700,.05) if len(m['I'])>1700 else m; v=m['V']-[cx,hat['yb'],cz]; m['V']=v*[s,s*1.02,s*max(1,(hd.d+.014)*k/(hd.w+.012)/k*.80)]+[Xh[0]+(hd.c[0]-hj[0])*k,Xh[1]+(brim-hj[1])*k,Xh[2]+(hd.c[1]-hj[2])*k]
            t=tex(g,g.j['materials'][mi],1024); m['mat']='hat%d'%mi; W=np.zeros((len(m['V']),len(SK)),np.float32); W[:,SK.index(ID['Head'])]=1; M[m['mat']]=dict(d=tint(t['d'],c.get('hatc'),512),n=None,r=.9,mask=False); out.append((m,W))
    return out,M
exec(open(W_+'cast.py').read())
for n in (_me or CAST): print('##',n); mix(n,CAST[n])

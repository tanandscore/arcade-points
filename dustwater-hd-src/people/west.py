# python3 west.py <name> : puts a real standing figure on the game's own skeleton (Bip01), so every movement clip keeps working
import sys; WHO=sys.argv[1:]; sys.argv=['x']
MINE=WHO
_s=open('/home/claude/bell/py/auto.py').read().split('for name in WHO:')[0]; exec(_s)
import json,struct,io,math
from scipy.spatial import cKDTree
W_='/home/claude/dwtown/w/'
_f=open('/home/claude/dwtown/w/base.glb','rb').read(); _n=struct.unpack('<I',_f[12:16])[0]; BJ=json.loads(_f[20:20+_n])
SK=BJ['skins'][0]['joints']; ND=BJ['nodes']; NAME=[x['name'] for x in ND]; PAR={c:i for i,x in enumerate(ND) for c in x.get('children',[])}
def qm(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
R0={};T0={}
def world(i):
    if i in R0: return
    q=qm(ND[i].get('rotation',[0,0,0,1])); t=np.array(ND[i].get('translation',[0,0,0]),float)
    if i in PAR: p=PAR[i]; world(p); R0[i]=R0[p]@q; T0[i]=T0[p]+R0[p]@t*.01
    else: R0[i]=q; T0[i]=t
for i in SK: world(i)
ID={n:NAME.index('Bip01'+(' '+n if n else '')) for n in ['','Pelvis','Spine','Spine1','Spine2','Neck','Head']+[f'{s} {b}' for s in 'LR' for b in('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0','Finger0','Finger01','Finger02','Finger1','Finger11','Finger12','Finger2','Finger21','Finger22','Finger3','Finger31','Finger32','Finger4','Finger41','Finger42')]}
MAPN=dict(pelvis='Pelvis',spine_01='Spine',spine_02='Spine1',spine_03='Spine2',neck_01='Neck',Head='Head'); MS=dict(clavicle='Clavicle',upperarm='UpperArm',lowerarm='Forearm',hand='Hand',thigh='Thigh',calf='Calf',foot='Foot',ball='Toe0')
# the figure faces +z, its left is +x; which side is L in the base skeleton?
LX=np.sign(T0[ID['L UpperArm']][0])
def rmin(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def fit(P):
    """P: joints in metres -> posed world rotation and place for every bone"""
    D={};X={}; Q={}
    def nm(n,s): return f'{s} {n}'
    top=ID['']; X[top]=np.array([P['pelvis'][0],P['pelvis'][1],P['pelvis'][2]]); D[top]=np.eye(3)
    def bone(i,pos,frm=None,to=None):
        d=D[PAR[i]]
        if to is not None: d=rmin(d@(frm-T0[i]),to-pos)@d
        D[i]=d; X[i]=np.array(pos,float)
    J=lambda k:T0[ID[k]]
    bone(ID['Pelvis'],P['pelvis']); bone(ID['Spine'],P['spine_01'],J('Spine2'),P['spine_03']); bone(ID['Spine1'],P['spine_02'],J('Spine2'),P['spine_03']); bone(ID['Spine2'],P['spine_03'],J('Neck'),P['neck_01']); bone(ID['Neck'],P['neck_01'],J('Head'),P['Head']); D[ID['Neck']]=np.eye(3); bone(ID['Head'],P['Head']); D[ID['Head']]=np.eye(3)
    for s,e in(('L','_l' if LX>0 else '_r'),('R','_r' if LX>0 else '_l')):
        for a,b,c in(('clavicle','Clavicle','upperarm'),('upperarm','UpperArm','lowerarm'),('lowerarm','Forearm','hand'),('thigh','Thigh','calf'),('calf','Calf','foot'),('foot','Foot','ball')):
            nx=MS[c]; bone(ID[nm(b,s)],P[a+e],J(nm(nx,s)),P[c+e])
        bone(ID[nm('Toe0',s)],P['ball'+e])
        h=ID[nm('Hand',s)]; f=P['fing'+e]; bone(h,P['hand'+e],J(nm('Finger2',s)),f['2'][0])
        # turn the palm so that the knuckles line up
        a=D[h]@(J(nm('Finger1',s))-J(nm('Finger4',s))); b=f['1'][0]-f['4'][0]; ax=f['2'][0]-P['hand'+e]; ax/=np.linalg.norm(ax); a=a-ax*(a@ax); b=b-ax*(b@ax); an=math.atan2(np.cross(a,b)@ax,a@b); an=max(-1.6,min(1.6,an)); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); D[h]=(np.eye(3)+math.sin(an)*K+(1-math.cos(an))*K@K)@D[h]
        for k in '01234':
            for j,q in enumerate(('','1','2')):
                i=ID[nm('Finger'+k+q,s)]; to=f[k][j+1] if j<2 else f[k][2]+(f[k][2]-f[k][1]); fr=J(nm('Finger'+k+('1','2')[j],s)) if j<2 else T0[i]+(T0[i]-T0[PAR[i]]); bone(i,f[k][j],fr,to)
    hs=P['face'] # face bones move with the head, scaled to this face
    for i in SK:
        if i in D: continue
        p=PAR[i]; bone(i,X[p]+(hs['o'] if p==ID['Head'] else 0)+D[p]@((T0[i]-T0[p])*(hs['s'] if p==ID['Head'] else 1)))
    return D,X
def fingers2(V,W,P,sd,mirror=None):
    "finger joints read from the hand itself; V the points that belong to this hand"
    h=P['hand_'+sd]; e=P['lowerarm_'+sd]; d=(h-e)/np.linalg.norm(h-e); far=V[(V-h)@d>.02]
    if len(far)<30: far=V
    t=(V-h)@d; L=np.percentile(t,99.5); d2=V[t>L*.45].mean(0)-h; d=d2/np.linalg.norm(d2); t=(V-h)@d; L=np.percentile(t,99.7)
    q=V[(t>L*.25)&(t<L*.75)]; c=q-q.mean(0); c=c-np.outer(c@d,d); u=np.linalg.svd(c,full_matrices=False)[2][0]; u=u-d*(u@d); u/=np.linalg.norm(u); fw=np.array([0,0,1.])
    if u@fw<0: u=-u    # toward the thumb: forward for hanging or spread arms
    s=(V-h)@u; k=t>L*.55; lo,hi=np.percentile(s[k],[3,97]); w=(hi-lo)/4; f={}; mid=h+d*0
    n=np.cross(d,u)
    for i,kk in enumerate('1234'):
        so=hi-w*(i+.5); m=(np.abs(s-so)<w*.6)&(t>L*.4); hh=((V[m]-h)@n) if m.any() else np.zeros(1); tm=np.percentile(t[m],98) if m.sum()>5 else L*.95
        def at(tt):
            z=m&(np.abs(t-tt)<L*.10); o=np.median((V[z]-h)@n) if z.sum()>3 else np.median(hh); return h+d*tt+u*so+n*o
        b=L*.50; f[kk]=[at(b),at(b+(tm-b)*.46),at(b+(tm-b)*.74)]
    m=(s>hi+.002)&(t<L*.62)&(t>L*.08); th=V[m] if m.sum()>12 else V[(t>L*.1)&(t<L*.5)]; ts=np.argsort((th-h)@(u*.8+d*.6)); tip=th[ts[-max(3,len(ts)//25):]].mean(0); b=h+d*L*.13+u*(hi*.55); f['0']=[b,b+(tip-b)*.48,b+(tip-b)*.76]; return f,d,u,L,hi,w
def rig(name,c):
    g=G(W_+f'src/{c.get("src",name)}.glb'); L=[m for m in g.meshes() if not (c.get('skip') and re.search(c['skip'],m['name']+' '+g.j['materials'][m['mat']].get('name','')))]
    A=np.array(c['turn']) if 'turn' in c else np.eye(3); by={}
    for m in L:
        v=m['V']@A.T; n=(m['N'] if m['N'] is not None else normals(m['V'],m['I']))@A.T; by.setdefault(m['mat'],[]).append((v,n,m['uv'],m['I']))
    V=np.concatenate([q[0] for l in by.values() for q in l]); lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; o0=np.array([(lo[0]+hi[0])/2+c.get('dx',0)*H,lo[1],(lo[2]+hi[2])/2+c.get('dz',0)*H]); PJ={k:np.array(v,float) for k,v in c['P'].items()}; PJ['spine_02']=(PJ['spine_01']+PJ['spine_03'])/2
    tot=sum(len(q[3]) for l in by.values() for q in l); tri=c.get('tri',26000); ms=[];M={}
    for mi,l in by.items():
        off=0;v=[];n=[];u=[];I=[]
        for q in l: v.append((q[0]-o0)/H);n.append(q[1]);u.append(q[2]);I.append(q[3]+off);off+=len(q[0])
        v,n,u,I=map(np.concatenate,(v,n,u,I)); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        if c.get('cut'): k=c['cut'](*v.T); I=I[k[I].sum(1)<2]
        mn=g.j['materials'][mi].get('name','')
        if mn in c.get('mcut',{}): k=c['mcut'][mn](*v.T); I=I[k[I].sum(1)<2]
        if len(I)<4: continue
        key=np.c_[np.round(v*2e4),np.round(u*8192)].astype(np.int64); _,f,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); m=dict(V=v[f],N=n[f],uv=u[f],I=iv[I]); I=m['I']; m['I']=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; gm=g.j['materials'][mi]; nm=gm.get('name','m')+str(mi); full=m
        want=max(600,int(tri*len(m['I'])/tot)); low=thin(m,want,.03) if len(m['I'])>want else m; low=thin(m,want,.12) if len(low['I'])>want*1.25 else low; low=low if len(low['I'])<want*1.5 else thin(low,want,.5); print('  ',nm,len(m['I']),'->',len(low['I']))
        t=tex(g,gm,c.get('tx',2048)); nf=W_+f"cache/{c.get('bakeas')}_{mi}_{c.get('tx',2048)}_{tri}.jpg"
        if c.get('bakeas') and os.path.exists(nf): t['n']=Image.open(nf)
        elif len(m['I'])>want*2.2 and c.get('bake',1): t['n']=bake(full if len(full['I'])<750000 else thin(dict(full),700000,.0004),low,c.get('tx',2048),old=g.img(gm['normalTexture']['index']) if 'normalTexture' in gm else None)
        mc=c.get('mcol',{}).get(mn)
        if t.get('d') is None: t['d']=Image.fromarray(np.full((64,64,3),(np.array(mc if mc is not None else (.8,.8,.8))*255).astype(np.uint8),np.uint8))
        elif mc is not None: t['d']=Image.fromarray((np.asarray(t['d'].convert('RGB')).astype(np.float32)*np.array(mc,np.float32)).clip(0,255).astype(np.uint8))
        if mn in c.get('mfun',{}): t['d']=Image.fromarray((c['mfun'][mn](np.asarray(t['d'].convert('RGB')).astype(np.float32)/255).clip(0,1)*255).astype(np.uint8))
        if c.get('col'): a_=np.asarray(t['d'].convert('RGB')).astype(np.float32)/255; t['d']=Image.fromarray((c['col'](a_).clip(0,1)*255).astype(np.uint8))
        if c.get('bakeas') and t.get('n') is not None and not os.path.exists(nf): os.makedirs(W_+'cache',exist_ok=True); t['n'].convert('RGB').save(nf,quality=92)
        t['ds']=True; t['mask']=gm.get('alphaMode') in('MASK','BLEND') and c.get('alpha',0); t['f']=[1,1,1,1]; t['m']=0; t['rm']=None; t['r']=c.get('r',.82); t['x']=None; low['mat']=nm; low['orig']=gm.get('name',''); ms.append(low); M[nm]=t
    X=np.concatenate([m['V'] for m in ms]); off=0; I=[]
    for m in ms: I.append(m['I']+off); off+=len(m['V'])
    I=np.concatenate(I); fake={k:v.copy() for k,v in PJ.items()}; fingers(fake); Y,W0=heat(X,I,fake); D_,q=cKDTree(Y).query(X,6); w=1/(D_+.002)**2; w/=w.sum(1,keepdims=True); W=(W0[q]*w[...,None]).sum(1); JI=lambda n:JN.index(n); x,y,z=X.T
    if 'fix' in c: c['fix'](W,X,JI,PJ)
    if 'fixm' in c: c['fixm'](W,X,JI,PJ,np.concatenate([np.full(len(m['V']),m['orig']) for m in ms]))
    W/=W.sum(1,keepdims=True)+1e-9; mo_=c['face']['mouth']; ch_=c['face'].get('chin',mo_[1]-.026); k=np.clip((y-(ch_-.012))/.012,0,1)*np.clip((z-(PJ['neck_01'][2]+.012))/.014,0,1)*(np.abs(x-mo_[0])<.055); W*=(1-k)[:,None]; W[:,JI('Head')]+=k
    if c.get('hat'): k=y>c['hat']; W[k]=0; W[k,JI('Head')]=1
    W/=W.sum(1,keepdims=True)+1e-9
    if 'rigid' in c: # holsters and the like: one stiff piece
        for fn,b in c['rigid']: k=fn(x,y,z); W[k]=0; W[k,JI(b)]=1; print('   stiff',b,int(k.sum()))
    hipy=T0[ID['L Thigh']][1]; S=hipy/((PJ['thigh_l'][1]+PJ['thigh_r'][1])/2) if c.get('H') is None else c['H']; print('   height',round(S,3),'m')
    if c.get('wide',1)!=1:
        wd=np.array([c['wide'],1,c['wide']]); X=X*wd; PJ={k:v*wd for k,v in PJ.items()}
        for m in ms: m['N']=m['N']/wd
    # fingers
    P=PJ; B=len(SK); WB=np.zeros((len(X),B),np.float32); bi=lambda n:SK.index(ID[n]); sL='_l' if LX>0 else '_r'
    for k,v in MAPN.items(): WB[:,bi(v)]+=W[:,JI(k)]
    for s in 'LR':
        e=('l' if (s=='L')==(LX>0) else 'r')
        for k,v in MS.items():
            if k!='hand': WB[:,bi(f'{s} {v}')]+=W[:,JI(k+'_'+e)]
        wh=W[:,JI('hand_'+e)]; hm=wh>.5; f,d,u,Ln,hi_,w_=fingers2(X[hm],None,P,e); P['fing_'+e]=f; h=P['hand_'+e]; t=(X-h)@d; sd=(X-h)@u
        # which finger, which joint: soft along the finger, firm across
        F=np.zeros((len(X),5,3)); 
        for k in '01234':
            a=np.array(f[k]); tip=a[2]+(a[2]-a[1]); seg=[(a[0],a[1]),(a[1],a[2]),(a[2],tip)]; ds=[]
            for p0,p1 in seg: v=p1-p0; r=np.clip(((X-p0)@v)/(v@v+1e-12),0,1); ds.append(np.linalg.norm(X-p0-r[:,None]*v,axis=1))
            F[:,int(k)]=np.stack(ds,1)
        near=F.min(2); fi=near.argmin(1)
        for k in range(5):
            a=np.array(f[str(k)]); ax=a[2]-a[0]; ln=np.linalg.norm(ax); ax/=ln; r=(X-a[0])@ax; l1=(a[1]-a[0])@ax; l2=ln; b0=np.clip(r/(ln*.35)+.5,0,1) if k else np.clip(r/(ln*.5)+.35,0,1); b1=np.clip((r-l1)/(ln*.3)+.5,0,1); b2=np.clip((r-l2)/(ln*.3)+.5,0,1); mk=(fi==k)*wh
            if k==0: mk=mk*np.clip((sd-hi_*.35)/(hi_*.3+1e-6),0,1)
            for j,vv in enumerate((b0*(1-b1),b0*b1*(1-b2),b0*b1*b2)): WB[:,bi(f'{s} Finger{k}'+('','1','2')[j])]+=mk*vv
        fs=sum(WB[:,bi(f'{s} Finger{k}{q}')] for k in range(5) for q in('','1','2')); WB[:,bi(f'{s} Hand')]+=wh-fs
    Pm={k:(v*S if isinstance(v,np.ndarray) else {a:[p*S for p in b] for a,b in v.items()}) for k,v in P.items()}
    # jaw: the lower face follows the chin
    fc=c['face']; add=c.get('add'); mo=np.array(fc['mouth'])*S; hd=Pm['Head']; b0=T0[ID['Head']]; jaw=np.array(T0[NAME.index('Bip01 MJaw')])-b0; bl=np.array(T0[NAME.index('Bip01 MBottomLip')])-b0; sc=fc.get('s',1.0); Pm['face']=dict(o=mo-hd-bl*sc,s=sc)
    if add: Pm['face']=dict(o=0,s=add[1].get('hs',1.0))
    yy=(X[:,1]*S-mo[1])/(.05*sc); xx=np.abs(X[:,0]*S-mo[0])/(.052*sc); zz=(X[:,2]*S-(mo[2]-.085*sc))/(.05*sc); jw=np.clip(-yy*3.4+.1,0,1)*np.clip((3.2+yy)/1.1,0,1)*np.clip(1.7-xx,0,1)*np.clip(zz,0,1)*fc.get('k',1); hw=WB[:,bi('Head')]*jw*.9*(0 if add else 1); WB[:,SK.index(NAME.index('Bip01 MJaw'))]+=hw; WB[:,bi('Head')]-=hw; print('   jaw points',int((hw>.3).sum()))
    D,XB=fit(Pm); X=X*S
    if add:
        E_,M2=extra(add[1],add[0],XB[ID['Head']],S); M.update(M2)
        for m,w in E_: ms.append(m); X=np.concatenate([X,m['V']]); WB=np.concatenate([WB,w])
    out(name,ms,M,X,WB,D,XB,c); return P
def out(name,ms,M,X,WB,D,XB,c):
    buf=bytearray(); bv=[];ac=[];imgs=[];tx=[];mj=[];pr=[]
    def view(b):
        while len(buf)%4: buf.append(0)
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b))); buf.extend(b); return len(bv)-1
    def acc(a,ct,ty,**k):
        a=np.ascontiguousarray(a); d=dict(bufferView=view(a.tobytes()),componentType=ct,count=len(a),type=ty,**k)
        if ty=='VEC3' and k.get('mm') is None and 'normalized' not in k: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        ac.append(d); return len(ac)-1
    def im(i,q): b=io.BytesIO(); i.convert('RGB').save(b,'WEBP',quality=q,method=5) if q<100 else i.save(b,'WEBP',quality=86); imgs.append(dict(bufferView=view(b.getvalue()),mimeType='image/webp')); tx.append(dict(extensions=dict(EXT_texture_webp=dict(source=len(imgs)-1)))); return dict(index=len(tx)-1)
    nodes=json.loads(json.dumps(ND)); 
    ks=[M[m['mat']] for m in ms]
    for i,m in enumerate(ms):
        o=M[m['mat']]; p=dict(baseColorFactor=[1,1,1,1],roughnessFactor=o['r'],metallicFactor=0); p['baseColorTexture']=im(o['d'],100 if o['mask'] else 84); a=dict(name=name+{'face':'head','hair':'opacity'}.get(m['mat'],'w'+str(i)),pbrMetallicRoughness=p,doubleSided=True)
        if o.get('n') is not None: a['normalTexture']=im(o['n'],80)
        mj.append(a)
    off=0
    for i,m in enumerate(ms):
        n=len(m['V']); v=X[off:off+n]; w=WB[off:off+n]; off+=n; k=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,k,1); ww/=ww.sum(1,keepdims=True)+1e-9; wi=np.round(ww*255).astype(int); wi[:,0]+=255-wi.sum(1); N=m['N']/(np.linalg.norm(m['N'],axis=1,keepdims=True)+1e-9)
        ix=m['I'].astype(np.uint16 if n<65536 else np.uint32).ravel()
        at=dict(POSITION=acc(v.astype(np.float32),5126,'VEC3'),NORMAL=acc(np.c_[np.round(N*127),np.zeros(n)].astype(np.int8),5120,'VEC3',normalized=True),TEXCOORD_0=acc(m['uv'].astype(np.float32),5126,'VEC2'),JOINTS_0=acc(k.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=acc(wi.astype(np.uint8),5121,'VEC4',normalized=True)); bv[ac[at['NORMAL']]['bufferView']]['byteStride']=4
        pr.append(dict(attributes=at,indices=acc(ix,5123 if n<65536 else 5125,'SCALAR'),material=i))
    IB=[]
    for i in SK:
        A=np.eye(4); A[:3,:3]=D[i]@R0[i]*.01; A[:3,3]=XB[i]; IB.append(np.linalg.inv(A).T)
        if i in PAR: p=PAR[i]; nodes[i]['translation']=((D[p]@R0[p]).T@(XB[i]-XB[p])*100).tolist()
        nodes[i].pop('mesh',None)
    top=ID['']; nodes[top]['translation']=[0,float(XB[top][1]),0]
    for x in nodes:
        if 'mesh' in x: x['mesh']=0; x['skin']=0
    j=dict(asset=dict(version='2.0',generator='west'),scene=0,scenes=BJ['scenes'],nodes=nodes,meshes=[dict(name='body',primitives=pr)],skins=[dict(joints=SK,inverseBindMatrices=acc(np.array(IB,np.float32).reshape(-1,16),5126,'MAT4'))],materials=mj,textures=tx,images=imgs,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'])
    while len(buf)%4: buf.append(0)
    j['buffers'][0]['byteLength']=len(buf); s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); f=c.get('dir','/home/claude/dwtown/gl/char/')+name+'.glb'; open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(buf))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(buf),0x004E4942)+bytes(buf)); print('OK',name,os.path.getsize(f)//1024,'KB')
exec(open(W_+'people.py').read())
if __name__=='__main__':
    for n in MINE: print('##',n); rig(n,PEOPLE[n])

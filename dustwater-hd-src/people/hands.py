# python3 hands.py [names] : gives every person clean, properly jointed hands (Rocketbox, MIT) in place of the torn ones a body scan leaves behind
import sys; _a=sys.argv[1:]; sys.argv=['x']; exec(open('/home/claude/dwtown/w/mix.py').read().split("exec(open(W_+'cast.py')")[0])
SRC='/home/claude/dwtown/gl/char/'; HB=[f'Finger{k}{q}' for k in range(5) for q in('','1','2')]
class Donor:
    def __init__(s,n):
        h=Head(n); s.R=dict(R0); s.T=dict(T0); s.ID=dict(ID); s.nd=ND; s.SK=list(SK); d=glob.glob(f'/home/claude/dwtown/rb*/{n}')[0]; f=lambda k:[x for x in glob.glob(d+f'/*{k}.tga')]; s.tex=Image.open(f('body_color')[0]).convert('RGB'); q=f('body_normal'); s.nrm=Image.open(q[0]).convert('RGB') if q else None; s.side={}
        for sd in 'LR':
            hi=ID[f'{sd} Hand']; fa=ID[f'{sd} Forearm']; ids=[hi]+[ID[f'{sd} {b}'] for b in HB]; col=[SK.index(i) for i in ids]; o=T0[hi]; ax=o-T0[fa]; ax/=np.linalg.norm(ax); P=[]
            for m in h.p:
                if m['k']!='body': continue
                w=m['W'][:,col].sum(1); t=(m['V']-o)@ax; wf=m['W'][:,SK.index(fa)]+w; keep=((w>.5)|((wf>.5)&(t>-.045)))&(np.linalg.norm(m['V']-o,axis=1)<.26); I=m['I'][keep[m['I']].all(1)]
                if len(I)==0: continue
                q_,iv=np.unique(I,return_inverse=True); W=m['W'][q_][:,col].copy(); W[:,0]+=1-W.sum(1); P.append(dict(V=m['V'][q_],N=m['N'][q_],uv=m['uv'][q_],I=iv.reshape(-1,3),W=W,t=t[q_]))
            m=max(P,key=lambda m:len(m['I'])); s.side[sd]=dict(m,o=o,ax=ax,ids=ids)
def lum_skin(a): r=a[:,0]/(a[:,1]+1); return (r>1.10)&(r<1.75)&(a[:,1]>a[:,2]*.98)&(a[:,0]>45)&(a[:,0]<252)
def tone_of(c,a=62,b=92):
    c=c[lum_skin(c)]; l=c@[.3,.59,.11]; q=np.percentile(l,[a,b]); return np.median(c[(l>=q[0])&(l<=q[1])],0)
def look(im,uv):
    a=np.asarray(im.convert('RGB')); H_,W_i=a.shape[:2]; return a[np.clip(((uv[:,1]%1)*H_).astype(int),0,H_-1),np.clip(((uv[:,0]%1)*W_i).astype(int),0,W_i-1)].astype(float)
if __name__=='__main__' and _a==['list']:
    for n in ['Male_Adult_02','Male_Adult_03','Male_Adult_05','Male_Adult_06','Male_Adult_07','Male_Adult_08','Male_Adult_11','Male_Adult_12','Male_Adult_14','Business_Male_04','Gardener_Male_01','Wood_Male_01','Business_Female_02','Business_Female_03','Female_Adult_15']:
        try:
            d=Donor(n); m=d.side['R']; c=look(d.tex,m['uv']); print(n,d.tex.size,len(m['I']),'skin %.2f'%lum_skin(c).mean(),'wrist skin %.2f'%lum_skin(c[m['t']<0]).mean(),c.mean(0).round(),'len %.3f'%((m['V']-m['o'])@m['ax']).max())
        except Exception as e: print(n,'ERR',repr(e)[:80])
exec(open(W_+'cast.py').read())
OUT_='/home/claude/dwtown/gl/char_h/'; DN={}
GLOVE={'out1','out4','quinn'}
def donor(n):
    if n not in DN: DN[n]=Donor(n)
    return DN[n]
def mirror(j,pr,nn,js,IB,D,name,good='R',bad='L'):
    "a scan made with one hand in a pocket: the good arm is mirrored onto the other side"
    B=['UpperArm','Forearm','Hand']+HB; gi=[js.index(nn.index(f'Bip01 {good} {q}')) for q in B]; bi=[js.index(nn.index(f'Bip01 {bad} {q}')) for q in B]; X=np.diag([-1.,1,1,1])
    fr=lambda n:(lambda i:np.block([[D.R[i]*.01,D.T[i][:,None]],[np.zeros((1,3)),np.ones((1,1))]]))(D.ID[n]); xc=(np.linalg.inv(IB[js.index(nn.index('Bip01 L Clavicle'))])[0,3]+np.linalg.inv(IB[js.index(nn.index('Bip01 R Clavicle'))])[0,3])/2; X[0,3]=2*xc; X0=np.diag([-1.,1,1,1]); A={js.index(nn.index(f'Bip01 {bad} Clavicle')):np.linalg.inv(IB[js.index(nn.index(f'Bip01 {bad} Clavicle'))])}; P_={}
    for q,g,b in zip(B,gi,bi):
        L=np.linalg.inv(fr(f'{bad} {q}'))@X0@fr(f'{good} {q}'); L[:3,3]=0; A[b]=X@np.linalg.inv(IB[g])@np.linalg.inv(L)
    par={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])}
    for q,b in zip(B,bi): j['nodes'][js[b]]['translation']=(np.linalg.inv(A[js.index(par[js[b]])])@A[b])[:3,3].tolist(); IB[b]=np.linalg.inv(A[b])
    n0=n1=0
    for p in list(pr):
        wb=p['_W'][:,bi].sum(1); wg=p['_W'][:,gi].sum(1); I=p['_I']; q=(wb[I]>.5).all(1); p['_k']&=~q; n0+=int(q.sum()); T=I[(wg[I]>.42).all(1)]
        # what is left on that side no longer listens to the arm
        z=wb>0; sp=js.index(nn.index(f'Bip01 {bad} Clavicle')); 
        if len(T)==0: continue
        u,iv=np.unique(T,return_inverse=True); V=(X@np.c_[p['_V'][u],np.ones(len(u))].T).T[:,:3]; N=p['_N'][u]*[-1,1,1]; W=p['_W'][u].copy(); W[:,bi]=W[:,gi]; W[:,gi]=0; cg,cbd=js.index(nn.index(f'Bip01 {good} Clavicle')),js.index(nn.index(f'Bip01 {bad} Clavicle')); W[:,cbd]=W[:,cg]; W[:,cg]=0; W/=W.sum(1,keepdims=True); pr.append(dict(material=p['material'],new=1,attributes={},_V=V,_N=N,_u=p['_u'][u],_W=W,_I=iv.reshape(-1,3)[:,::-1],_k=np.ones(len(T),bool))); n1+=len(T)
    print('   arm mirrored: out',n0,'in',n1)
def give(name):
    f=open(SRC+name+'.glb','rb').read(); k=struct.unpack('<I',f[12:16])[0]; j=json.loads(f[20:20+k]); b=bytearray(f[28+k:]); bb=bytes(b); nn=[x.get('name','') for x in j['nodes']]; sk=j['skins'][0]; js=sk['joints']; IB=rd(j,bb,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float).copy()
    cb=CAST.get(name,{}).get('body') or {'hero':'cowboy','boss':'outlaw','out1':'rugged','old':'dusty','lady':'lady'}.get(name,''); fem=cb in('dress','lady') or name=='quinn'; gl=name in GLOVE; D=donor('Gardener_Male_01' if gl else 'Male_Adult_08'); size=.89 if fem else 1.0; bare=cb in('western','dusty','outlaw')
    def acc(a,ct,ty,**kw):
        while len(b)%4: b.append(0)
        a=np.ascontiguousarray(a); d=dict(bufferView=len(j['bufferViews']),componentType=ct,count=len(a),type=ty,**{q:v for q,v in kw.items() if q!='st'}); j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes,**({'byteStride':kw['st']} if 'st' in kw else {}))); b.extend(a.tobytes()); j['accessors'].append(d); return len(j['accessors'])-1
    pr=j['meshes'][0]['primitives']; ims={}
    def img(p):
        t=j['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorTexture')
        if t is None: return None
        i=j['textures'][t['index']]['extensions']['EXT_texture_webp']['source']
        if i not in ims: v=j['bufferViews'][j['images'][i]['bufferView']]; ims[i]=Image.open(io.BytesIO(bb[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGB')
        return ims[i]
    parts=[]; cut=0; tone=[]
    for p in pr:
        a=p['attributes']; p['_V']=rd(j,bb,a['POSITION']).astype(float); J=rd(j,bb,a['JOINTS_0']).astype(int); w=rd(j,bb,a['WEIGHTS_0']); p['_u']=rd(j,bb,a['TEXCOORD_0']); p['_N']=rd(j,bb,a['NORMAL']).astype(float)[:,:3]; W=np.zeros((len(J),len(js))); 
        for q in range(4): W[np.arange(len(J)),J[:,q]]+=w[:,q]
        p['_W']=W; p['_I']=rd(j,bb,p['indices']).astype(int).reshape(-1,3); p['_k']=np.ones(len(p['_I']),bool)
    if cb=='dusty' or name=='amos': mirror(j,pr,nn,js,IB,D,name)
    for sd in 'LR':
        s=D.side[sd]; hi=nn.index(f'Bip01 {sd} Hand'); ci=[js.index(nn.index(f'Bip01 {sd} {q}')) for q in['Hand']+HB]; fa=js.index(nn.index(f'Bip01 {sd} Forearm')); An=np.linalg.inv(IB[ci[0]]); Afa=np.linalg.inv(IB[fa]); h=An[:3,3].copy(); fd=h-Afa[:3,3]; fd/=np.linalg.norm(fd); cs=[]
        for p in pr:
            V=p['_V']; wa=p['_W'][:,ci].sum(1)+p['_W'][:,fa]; tf=(V-h)@fd; o_=(V-h)-np.outer(tf,fd); cs.append(o_[(wa>.6)&(tf>-.030)&(tf<-.004)&(np.linalg.norm(o_,axis=1)<.075)])
        cs=np.concatenate(cs)
        if len(cs)>8: # put the wrist joint in the middle of the real wrist
            c_=(np.percentile(cs,3,0)+np.percentile(cs,97,0))/2; n_=np.linalg.norm(c_); c_*=min(1,.035/(n_+1e-9)); An[:3,3]+=c_; IB[ci[0]]=np.linalg.inv(An); j['nodes'][hi]['translation']=(np.linalg.inv(Afa)@An)[:3,3].tolist(); print('  ',sd,'wrist moved %.3f'%n_)
        Ar=np.eye(4); Ar[:3,:3]=D.R[s['ids'][0]]*.01; Ar[:3,3]=s['o']; M=An@np.linalg.inv(Ar); R_=M[:3,:3]; h=An[:3,3]; ax=R_@s['ax']; ax/=np.linalg.norm(ax)
        rs=[]; cs=[]; fd=h-np.linalg.inv(IB[fa])[:3,3]; fd/=np.linalg.norm(fd)
        for p in pr:
            V=p['_V']; t=(V-h)@ax; wh=p['_W'][:,ci].sum(1); wa=wh+p['_W'][:,fa]; rad=np.linalg.norm((V-h)-np.outer(t,ax),axis=1); tf=(V-h)@fd; off_=(V-h)-np.outer(tf,fd); near=(wa>.6)&(tf>-.028)&(tf<-.002)&(np.linalg.norm(off_,axis=1)<.075); cs.append(off_[near])
            z=(wa>.6)&(t>(-.10 if bare else .0))&(t<.10); im_=img(p)
            if z.any() and im_ is not None: c=look(im_,p['_u'][z]); tone+=c[lum_skin(c)].tolist()
            c0=.002 if bare else -.012 if cb=='dress' else .016; gone=(((wh>.35) if cb!='dress' else (wa>.6))&(t>c0)&(np.linalg.norm(V-h,axis=1)<.30))|((wh>.75)&(t>c0-.01)); I=p['_I']; q=gone[I].all(1) if cb in('coat','dusty','lady') else gone[I].any(1); cut+=int((q&p['_k']).sum()); p['_k']&=~q
        cs=np.concatenate(cs); ctr=(cs.min(0)+cs.max(0))/2 if len(cs)>8 else np.zeros(3); r_s=np.median(np.linalg.norm(cs-ctr,axis=1)) if len(cs)>8 else .03; v=s['V']; t=s['t']; lat=(v-s['o'])-np.outer(t,s['ax']); rd0=np.median(np.linalg.norm(lat[(t<0)],axis=1)); g=np.clip(r_s*(1.03 if bare else .97)/rd0,.75,1.5 if bare else 1.12); f_=np.clip((.035-t)/.05,0,1); f_=f_*f_*(3-2*f_); lat=lat*(1+(g/size-1)*f_)[:,None]; lw=(R_@(lat*size).T).T; tt=t*size; b_=np.clip((.02-t)/.03,0,1)[:,None]; b_=b_*b_*(3-2*b_); nv=h+tt[:,None]*(ax*(1-b_)+fd*b_)+lw+ctr*f_[:,None]
        nN=(R_@s['N'].T).T; Wj=np.zeros((len(v),len(js))); Wj[:,ci]=s['W']; wf=np.clip((.004-t)/.03,0,1); Wj*=(1-wf)[:,None]; Wj[:,fa]+=wf; kp=t>(-.045 if fem and not gl else -.03 if bare else -.045); T3=s['I'][kp[s['I']].all(1)]; parts.append((nv,nN,s['uv'],T3,Wj)); print('  ',sd,'wrist %.3f donor %.3f x%.2f'%(r_s,rd0,g))
        # finger joints take the donor's own lengths
        for q,ii in zip(['Hand']+HB,s['ids']):
            if q=='Hand': continue
            n_=nn.index(f'Bip01 {sd} {q}'); Af=np.eye(4); Af[:3,:3]=D.R[ii]*.01; Af[:3,3]=D.T[ii]; rel=np.linalg.inv(Ar)@Af; rel[:3,3]*=size; IB[js.index(n_)]=np.linalg.inv(An@rel); j['nodes'][n_]['translation']=[float(x)*size for x in D.nd[ii].get('translation',[0,0,0])]
    # one colour of skin for face, arms and hands
    uv=np.concatenate([q[2] for q in parts])%1; lo=np.maximum(uv.min(0)-.006,0); hi_=np.minimum(uv.max(0)+.006,1); T_=D.tex; X0=[int(lo[0]*T_.width),int(lo[1]*T_.height),int(hi_[0]*T_.width),int(hi_[1]*T_.height)]; cr=np.asarray(T_.crop(X0).resize((512,512),Image.LANCZOS)).astype(float); base=np.median(look(D.tex,uv[np.concatenate([q[2][:,0]*0+1 for q in parts])>0]),0)
    if not gl:
        tone=np.array(tone) if len(tone) else np.zeros((0,3)); src='arm'
        if len(tone)<40 or cb in('dress','coat','lady'):
            for p in pr:
                if 'head' in j['materials'][p['material']]['name']: c=look(img(p),p['_u']); tone=c[lum_skin(c)]; src='face'
        tg=tone_of(tone,*((35,75) if cb=='western' else (66,94))) if len(tone) else base; gn=np.clip(tg/base,.3,1.6); cr=cr*gn; print('   skin from',src,tg.round(),gn.round(2))
    else: l=(cr*[.3,.59,.11]).sum(2,keepdims=True); cr=l*np.array([.62,.44,.30])*1.0
    def im(pil,q=86): o=io.BytesIO(); pil.save(o,'WEBP',quality=q,method=5); x=o.getvalue(); 
    def tx(pil):
        o=io.BytesIO(); pil.save(o,'WEBP',quality=86,method=5); x=o.getvalue()
        while len(b)%4: b.append(0)
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(x))); b.extend(x); j['images'].append(dict(bufferView=len(j['bufferViews'])-1,mimeType='image/webp')); j['textures'].append(dict(extensions=dict(EXT_texture_webp=dict(source=len(j['images'])-1)))); return dict(index=len(j['textures'])-1)
    mt=dict(name=name+('glove' if gl else 'skinhand'),pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],roughnessFactor=.62 if not gl else .85,metallicFactor=0,baseColorTexture=tx(Image.fromarray(cr.clip(0,255).astype(np.uint8)))),doubleSided=True)
    if D.nrm is not None: mt['normalTexture']=tx(D.nrm.crop([int(a*D.nrm.width/T_.width) for a in X0]).resize((512,512),Image.LANCZOS))
    j['materials'].append(mt); off=0; II=[]
    for q in parts: II.append(q[3]+off); off+=len(q[0])
    V=np.concatenate([q[0] for q in parts]).astype(np.float32); N=np.concatenate([q[1] for q in parts]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; W=np.concatenate([q[4] for q in parts]); o=np.argsort(-W,1)[:,:4]; ww=np.take_along_axis(W,o,1); ww/=ww.sum(1,keepdims=True); wi=np.round(ww*255).astype(int); wi[:,0]+=255-wi.sum(1); U=((uv-lo)/(hi_-lo)).astype(np.float32); X=np.concatenate(II)
    def pack(p,V,N,u,W,I):
        o=np.argsort(-W,1)[:,:4]; ww=np.take_along_axis(W,o,1); ww/=ww.sum(1,keepdims=True); wi=np.round(ww*255).astype(int); wi[:,0]+=255-wi.sum(1); V=V.astype(np.float32); N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9); p['attributes']=dict(POSITION=acc(V,5126,'VEC3',min=V.min(0).tolist(),max=V.max(0).tolist()),NORMAL=acc(np.c_[np.round(N*127),np.zeros(len(N))].astype(np.int8),5120,'VEC3',normalized=True,st=4),TEXCOORD_0=acc(u.astype(np.float32),5126,'VEC2'),JOINTS_0=acc(o.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=acc(wi.astype(np.uint8),5121,'VEC4',normalized=True)); p['indices']=acc(I.astype(np.uint16).ravel(),5123,'SCALAR')
    for p in pr:
        if p.pop('new',0): pack(p,p['_V'],p['_N'],p['_u'],p['_W'],p['_I'][p['_k']]); p['_k'][:]=True
        if not p['_k'].all():
            n=len(p['_V']); p['indices']=acc(p['_I'][p['_k']].ravel().astype(np.uint16 if n<65536 else np.uint32),5123 if n<65536 else 5125,'SCALAR')
        for q in('_V','_N','_u','_W','_I','_k'): p.pop(q)
    pr.append(dict(attributes=dict(POSITION=acc(V,5126,'VEC3',min=V.min(0).tolist(),max=V.max(0).tolist()),NORMAL=acc(np.c_[np.round(N*127),np.zeros(len(N))].astype(np.int8),5120,'VEC3',normalized=True,st=4),TEXCOORD_0=acc(U,5126,'VEC2'),JOINTS_0=acc(o.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=acc(wi.astype(np.uint8),5121,'VEC4',normalized=True)),indices=acc(X.astype(np.uint16).ravel(),5123,'SCALAR'),material=len(j['materials'])-1))
    sk['inverseBindMatrices']=acc(IB.transpose(0,2,1).reshape(-1,16).astype(np.float32),5126,'MAT4')
    while len(b)%4: b.append(0)
    j['buffers'][0]['byteLength']=len(b); s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(OUT_+name+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(b))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(b),0x004E4942)+bytes(b)); print('OK',name,'removed',cut,'triangles, size',len(b)//1024)
if __name__=='__main__' and _a!=['list']:
    import shutil
    for p in sorted(glob.glob(SRC+'*.glb')):
        n=os.path.basename(p)[:-4]
        if _a and n not in _a: continue
        if n.startswith('anim') or n=='lady': shutil.copy(p,OUT_); continue
        print('##',n); give(n)

# the scanned coat and trousers were tied to the forearm that hung beside them; let each go its own way
import sys;sys.path.insert(0,'/home/claude/dwtown');from fixhead import *;from fixhead2 import putidx;from fixhead3 import img
def seg(P,a,b):
    d=b-a;t=np.clip(((P-a)@d)/max(1e-9,d@d),0,1);return np.linalg.norm(P-a-t[:,None]*d,axis=1)
def run(n):
    j,B=load(D+n+'.glb');sk=j['skins'][0];N=[j['nodes'][i]['name'] for i in sk['joints']];ib=acc(j,B,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);H={x:np.linalg.inv(ib[i])[:3,3] for i,x in enumerate(N)};g=lambda k:H['Bip01 '+k]
    grp=np.array([1 if any(q in x for q in('L UpperArm','L Forearm','L Hand','L Finger')) else 2 if any(q in x for q in('R UpperArm','R Forearm','R Hand','R Finger')) else 0 for x in N]);low=np.array([('Forearm' in x or 'Hand' in x or 'Finger' in x) for x in N]);out=[]
    A=[(g(s+' UpperArm'),g(s+' Forearm'),g(s+' Hand'),g(s+' Finger2') if 'Bip01 '+s+' Finger2' in H else g(s+' Hand')) for s in 'LR']
    for m in j['meshes']:
        for p in m['primitives']:
            nm=j['materials'][p['material']]['name']
            if nm.endswith(('head','skinhand','opacity')):continue
            e=p.get('extras',{}).get('lod');sets=[(p['attributes'],p['indices'])]+([(e,e['i'])] if e else [])
            for a,ix in sets:
                P=acc(j,B,a['POSITION']);ja=j['accessors'][a['JOINTS_0']];wa=j['accessors'][a['WEIGHTS_0']];J=acc(j,B,a['JOINTS_0']).astype(int);W=acc(j,B,a['WEIGHTS_0']).copy();I=acc(j,B,ix).ravel().astype(int).reshape(-1,3)
                arm=(W*(grp[J]>0)).sum(1);lo=(W*low[J]).sum(1);dA=np.full(len(P),9.);side=np.zeros(len(P),int)
                for s,(u,f,h,t) in enumerate(A):
                    q=np.minimum(seg(P,f,h)/.058,seg(P,h,t)/.055);u_=seg(P,u,f)/.075;q=np.minimum(q,u_);side=np.where(q<dA,s+1,side);dA=np.minimum(dA,q)
                sp=seg(P,g('Pelvis'),g('Spine2'));tr=sp/.165;hp=np.minimum(seg(P,g('L Thigh'),g('L Calf')),seg(P,g('R Thigh'),g('R Calf')))/.105;dB=np.minimum(tr,hp)
                elbow=max(A[0][1][1],A[1][1][1]);z=(P[:,1]<elbow+.06);isA=dA<dB;U=acc(j,B,a['TEXCOORD_0']);_,im=img(j,B,p['material']);X=np.asarray(im.resize((512,512)))/255.;c=X[np.clip((U[:,1]%1*512).astype(int),0,511),np.clip((U[:,0]%1*512).astype(int),0,511)];skn=(c[:,0]>c[:,2]*1.32)&(c[:,0]>c[:,1]*1.14)&(c[:,0]>.34)&(dA<1.55)&(P[:,1]<elbow+.02);isA=isA|skn
                # only touch points below the elbow that listen to both
                both=z&(arm>.02)&(arm<.98);toA=(both|z&(arm<=.02)&skn&(dA<2.2))&isA;toB=both&~isA|z&(arm>=.98)&(dA>dB*1.35)&(dA>1.5)&~skn
                W2=W.copy();ga=grp[J]
                W2[toA]=np.where(ga[toA]>0,W[toA],0);W2[toB]=np.where(ga[toB]==0,W[toB],0);s=W2.sum(1);bad=s<1e-4
                f_=bad&skn
                if f_.any():
                    for q in np.where(f_)[0]:J[q]=0;J[q,0]=N.index('Bip01 '+('L' if side[q]==1 else 'R')+' Forearm');W2[q]=[1,0,0,0]
                    bad=bad&~f_
                if bad.any(): # nothing sensible left: follow the hips
                    J[bad]=0;J[bad,0]=N.index('Bip01 Pelvis');W2[bad]=0;W2[bad,0]=1
                W2/=W2.sum(1,keepdims=True);A2=(W2*(grp[J]>0)).sum(1);l2=(W2*low[J]).sum(1)
                q=(l2[I].max(1)>.5)&(A2[I].min(1)<.05)&z[I].all(1);keep=~q;out.append((nm,int(toA.sum()),int(toB.sum()),'cut',int(q.sum()),len(I)))
                def put(ai,arr,ty,ct,norm=False):
                    x=j['accessors'][ai];
                    while len(B)%4:B.append(0)
                    j['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':arr.nbytes,'target':34962});B.extend(arr.tobytes());x['bufferView']=len(j['bufferViews'])-1;x['byteOffset']=0;x['componentType']=ct;x.pop('min',None);x.pop('max',None);x.pop('normalized',None);x.update({'normalized':True} if norm else {})
                put(a['JOINTS_0'],J.astype(np.uint16),'VEC4',5123);w8=np.round(W2*65535).astype(np.uint16);put(a['WEIGHTS_0'],w8,'VEC4',5123,True);putidx(j,B,ix,I[keep])
    save(D+n+'.glb',j,B);print(n,out)
if __name__=='__main__':
    for n in sys.argv[1:]:run(n)

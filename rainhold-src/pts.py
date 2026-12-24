import numpy as np,cv2
from gl import G
g=G('src/cyborg.glb'); j=g.j; ms=[]
for i,x in enumerate(j['nodes']):
    if 'mesh' not in x: continue
    for p in j['meshes'][x['mesh']]['primitives']:
        if p.get('mode',4)!=4: continue
        A=p['attributes']; V=g.acc(A['POSITION']).astype(float); W=g.W[i]; V=V@W[:3,:3].T+W[:3,3]; ms.append((j['meshes'][x['mesh']]['name'],j['materials'][p['material']]['name'],V,g.acc(p['indices']).reshape(-1,3)))
def draw(sel,ax,lo,hi,size=700):
    im=np.zeros((size,size,3),np.uint8); s=size/max(hi[0]-lo[0],hi[1]-lo[1]); pal=[(255,120,80),(80,255,120),(90,120,255),(255,255,80),(255,80,255),(80,255,255),(200,200,200)]
    for k,(n,m,V,I) in enumerate(sel):
        q=np.stack([(V[:,ax[0]]-lo[0])*s,(hi[1]-V[:,ax[1]])*s],1); d=V[:,ax[2]]; o=np.argsort(d[I].mean(1)); 
        for t in I[o]: cv2.polylines(im,[np.round(q[t]).astype(int)],True,pal[k%7],1)
    for i in range(0,60):
        for a in(0,1):
            v=np.ceil(lo[a]/.02)*.02+i*.02
            if v>hi[a]: continue
            p=int((v-lo[a])*s) if a==0 else int((hi[1]-v)*s)
            if a==0: cv2.line(im,(p,0),(p,6 if round(v*50)%5 else 14),(255,255,255),1); 
            else: cv2.line(im,(0,p),(6 if round(v*50)%5 else 14,p),(255,255,255),1)
            if round(v*50)%5==0 or hi[a]-lo[a]<.5: cv2.putText(im,f'{v:.2f}',(p-14,28) if a==0 else (16,p+4),0,.36,(255,255,255),1)
    return im
L=[m for m in ms if m[1]=='Body']; Rr=[m for m in ms if m[1] in('Cyber_Hand',)]
for m in ms: print(m[0],m[1],len(m[3]),m[2].min(0).round(3),m[2].max(0).round(3))
a=draw(L,(0,1,2),(.29,.88),(.53,1.12)); b=draw(L,(2,1,0),(-.04,.88),(.28,1.2)); c=draw(Rr,(0,1,2),(-.53,.88),(-.29,1.12)); d=draw(Rr,(2,1,0),(-.04,.88),(.28,1.2))
cv2.imwrite('/tmp/h.jpg',np.vstack([np.hstack([a,b]),np.hstack([c,d])]))
arm=[m for m in ms if m[1] in('Aver','Cyber_Arm')]; cv2.imwrite('/tmp/arm.jpg',np.hstack([draw(arm,(0,1,2),(-.55,.85),(.55,1.95),900),draw([m for m in ms if m[1] in('Shirt_and_pants','Shoes')],(0,1,2),(-.4,0),(.4,.8),900)]))

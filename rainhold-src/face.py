import sys; sys.path.insert(0,'/home/claude/rain')
import struct,json,numpy as np,cv2
def load(k):
    b=open(f'web/public/c/{k}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; out={}
    def acc(i,dt,c): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(B,dt,a['count']*(1 if a['type']=='SCALAR' else c),v['byteOffset']).reshape(-1,c)
    for p in j['meshes'][0]['primitives']: A=p['attributes']; out[j['materials'][p['material']]['name']]=(acc(A['POSITION'],np.float32,3),acc(p['indices'],np.uint32,3))
    return out
if __name__=='__main__':
    ims=[]
    for k,h,e in(('tam','Head','Eyes'),('ilse','Head','Eye'),('bram','Std_Skin_Head','Std_Eye_L')):
        m=load(k); V,I=m[h]; Ev=m[e][0]; print(k,'head',V.min(0).round(3),V.max(0).round(3),'eyes',Ev.min(0).round(3),Ev.max(0).round(3))
        im=np.zeros((700,1200,3),np.uint8); top=V[:,1].max(); s=700/.30
        for ox,ax in((300,0),(900,2)):
            q=np.stack([V[:,ax]*s+ox-(0 if ax==0 else .0),(top-V[:,1])*s],1); d=V[:,2] if ax==0 else V[:,0]; o=np.argsort(d[I].mean(1))
            for t in I[o]:
                if ax==0 and V[t,2].mean()<.0: continue
                cv2.polylines(im,[np.round(q[t]).astype(int)],True,(180,220,120),1)
            q=np.stack([Ev[:,ax]*s+ox,(top-Ev[:,1])*s],1).round().astype(int); [cv2.circle(im,tuple(map(int,a)),1,(80,80,255),-1) for a in q]
        for y in np.arange(np.floor(top*50)/50,top-.3,-.02): p=int((top-y)*s); cv2.putText(im,f'{y:.2f}',(2,p+4),0,.4,(255,255,255),1); cv2.line(im,(40,p),(1200,p),(60,60,60),1)
        for z in np.arange(-.1,.2,.02): cv2.putText(im,f'{z:.2f}',(int(900+z*s)-14,692),0,.35,(255,255,255),1); cv2.putText(im,f'{z:.2f}',(int(300+z*s)-14,692),0,.35,(255,255,255),1)
        ims.append(im)
    cv2.imwrite('/tmp/face.jpg',np.vstack(ims))

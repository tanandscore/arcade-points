import cv2,numpy as np,glob,sys
n,cols=sys.argv[1],int(sys.argv[2]); F=sorted(glob.glob(f'/tmp/f_{n}_*.jpg')); w=int(sys.argv[3]) if len(sys.argv)>3 else 300; I=[cv2.imread(f) for f in F]; I=[cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=3) for i in I]
while len(I)%cols: I.append(I[0]*0)
cv2.imwrite(f'/tmp/M_{n}.jpg',np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]))

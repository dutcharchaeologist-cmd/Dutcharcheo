# legt de echte Castello-kaart (1660) op de ware plek: 4096 px over -480..748 m oost en noord
import numpy as np,cv2
from scipy.interpolate import RBFInterpolator
k=3000/2284
P=np.array([(1735,478,168.8,401.3),(1735,1350,486,155.9),(1735,1003,354.6,248.4),(1735,718,255.5,330.3),(1485,725,212,237.3),(1183,840,181.6,89.8),(1015,1017,179.4,-13.6),(945,1088,177.6,-77.2),(690,985,59.2,-115.7),(820,832,43.2,-11),(985,640,31.5,98.7),(1468,500,100.7,291.5),(545,770,-61.8,-110.1),(770,890,49.4,-61.6),(1365,1200,334,70.3),(1360,1245,358.7,42.8),(760,645,-2,-6)],float)
F=RBFInterpolator(P[:,:2]*k,P[:,2:],kernel='thin_plate_spline',smoothing=60000.,degree=1)
X,Y=np.meshgrid(np.linspace(-100,3100,56),np.linspace(-100,2234,44));px=np.c_[X.ravel(),Y.ravel()];w=F(px)
G=RBFInterpolator(w,px,kernel='thin_plate_spline',degree=1,neighbors=60)
m=160;e,n=np.meshgrid(np.linspace(-480,748,m),np.linspace(748,-480,m));q=G(np.c_[e.ravel(),n.ravel()]).reshape(m,m,2)*2
print('controle terugrekenen (m):',np.abs(F(G(P[:,2:]))-P[:,2:]).max().round(2))
N=4096;c=cv2.resize(q.astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);im=cv2.imread('/tmp/claude-0/s/482401277063/scratchpad/ny/echt/bron/castello_a.jpg');H,W=im.shape[:2]
r=cv2.remap(im,c[...,0],c[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
b=np.minimum.reduce([c[...,0]-150,W-150-c[...,0],c[...,1]-150,H-150-c[...,1]]);s=(b>-105).astype(np.uint8);a=np.ones_like(b)[...,None];sh=cv2.distanceTransform(1-s,cv2.DIST_L2,5);sh=np.exp(-sh/22.)*(1-s);cv2.imwrite('/tmp/claude-0/s/482401277063/scratchpad/ny/film/tex/plan_a.png',cv2.resize(np.dstack([sh*255,s*0,cv2.GaussianBlur(s.astype(np.float32),(0,0),1.)*255]).astype(np.uint8),(2048,2048),interpolation=cv2.INTER_AREA));pap=np.array([140,178,206],np.float32);med=np.percentile(im[900:3300:20,900:5000:20].reshape(-1,3),88,axis=0);print('papier',med);r=r*a+med*(1-a)
cv2.imwrite('/tmp/claude-0/s/482401277063/scratchpad/ny/film/tex/plan.jpg',np.clip(r,0,255).astype(np.uint8),[1,91]);cv2.imwrite('/tmp/claude-0/s/482401277063/scratchpad/ny/film/plan_klein.jpg',cv2.resize(np.clip(r,0,255).astype(np.uint8),(900,900),interpolation=cv2.INTER_AREA),[1,85])

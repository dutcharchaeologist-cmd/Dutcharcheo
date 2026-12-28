# kaartraster.py UIT r0 r1 f0 f1 [stap] [punten-json] : de zeekaart rechtop zoals de camera hem ziet (r naar rechts, f omhoog) met raster, om routes op zee te controleren
import cv2,numpy as np,sys,json
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');u,r0,r1,f0,f1=sys.argv[1],*map(float,sys.argv[2:6]);st=float(sys.argv[6]) if len(sys.argv)>6 else 2;P=json.loads(sys.argv[7]) if len(sys.argv)>7 else []
i=cv2.imread(D+'tex/kaart_kleur.jpg');i=i if i is not None else cv2.imread(D+'tex/kaart.jpg');H,W=i.shape[:2];s=min(1500/(r1-r0),1500/(f1-f0))
def px(r,f):X=r*.4566+f*.8897;Z=r*.8897-f*.4566;return (X/.10475+428)/1800*W,(Z/.10475+268)/1800*W
h,w=int((f1-f0)*s),int((r1-r0)*s);jj,ii=np.mgrid[0:h,0:w].astype(np.float32);r=r0+ii/s;f=f1-jj/s;x,y=px(r,f);k=cv2.remap(i,x.astype(np.float32),y.astype(np.float32),cv2.INTER_AREA,borderValue=(40,40,40))
q=lambda r,f:(int((r-r0)*s),int((f1-f)*s))
for a in np.arange(np.ceil(r0/st)*st,r1,st):cv2.line(k,q(a,f0),q(a,f1),(0,0,200),1);cv2.putText(k,'%g'%a,(q(a,f1)[0]+2,14),0,.5,(0,0,255),1,cv2.LINE_AA)
for b in np.arange(np.ceil(f0/st)*st,f1,st):cv2.line(k,q(r0,b),q(r1,b),(200,80,0),1);cv2.putText(k,'%g'%b,(2,q(r0,b)[1]-3),0,.5,(255,0,0),1,cv2.LINE_AA)
kl=[(0,0,255),(255,0,255),(0,140,255),(255,60,0),(0,120,0),(120,0,120),(0,0,0)]
for n,L in enumerate(P):
    p=[q(*z[:2]) for z in L]
    for a,b in zip(p,p[1:]):cv2.line(k,a,b,kl[n%7],2,cv2.LINE_AA)
    for a in p:cv2.circle(k,a,5,kl[n%7],-1)
cv2.imwrite(u,k,[1,90]);print(k.shape)

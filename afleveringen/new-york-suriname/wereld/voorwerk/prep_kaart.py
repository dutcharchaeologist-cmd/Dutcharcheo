import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import numpy as np,cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
U=WERK+'ny/film/tex/';im=np.array(Image.open(WERK+'ny/kaart/chart2.jpg').convert('RGB'))
k=8192/im.shape[1];im=cv2.resize(im,(8192,int(round(im.shape[0]*k))),interpolation=cv2.INTER_AREA);H,W=im.shape[:2]
# papier los van de zwarte achtergrond
s=cv2.resize(im,(2048,int(H/4)),interpolation=cv2.INTER_AREA);g=s.max(2);d=(g<62).astype(np.uint8);d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));f=np.pad(d,1,constant_values=1);n,l,st,_=cv2.connectedComponentsWithStats(f);bg=(l==l[0,0])[1:-1,1:-1].astype(np.uint8);bg=cv2.dilate(bg,np.ones((5,5),np.uint8));a=cv2.GaussianBlur((1-bg)*255,(0,0),1.2);cv2.imwrite(U+'kaart_a.png',a)
# lichter en warmer papier, inkt blijft; oneffen kleur blijft zichtbaar
f=im.astype(np.float32)/255;f=np.clip((f-.03)/.90,0,1);l=f.mean(2,keepdims=True);f=l+(f-l)*1.22;f*=np.array([1.03,.985,.90],np.float32);cv2.imwrite(U+'kaart.jpg',np.clip(f*255,0,255).astype(np.uint8)[...,::-1],[1,90])
# reliëf: vouwen en golven van perkament
r=np.random.default_rng(4);h=np.zeros((512,640),np.float32)
for c,w in((160,1.),(70,.45),(26,.18),(9,.05)):q=r.random((512//c+3,640//c+3)).astype(np.float32);h+=w*cv2.resize(q,(640,512),interpolation=cv2.INTER_CUBIC)
h=(h-h.min())/(h.max()-h.min());cv2.imwrite(U+'kaart_h.png',(h*255).astype(np.uint8));print(W,H,a.shape,round(float((a>128).mean()),3))

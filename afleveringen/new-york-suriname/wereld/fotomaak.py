# maakt van een beeld van de kaart twee 'momentopnamen' met een witte rand en een datum
import cv2,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');i=cv2.imread(D+'foto_/00024.jpg');h,w=i.shape[:2]
c=i[30:h-40,int(w*.045):int(w*.955)];c=cv2.resize(c,(1760,int(c.shape[0]*1760/c.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32);g=c.mean(2,keepdims=True);c=g+(c-g)*.86;c=np.clip(c*1.06+4,0,255).astype(np.uint8)
for n,t in(('p_foto1667','May 1667'),('p_foto1672','early 1672')):
    H,W=c.shape[:2];m,o=70,210;im=Image.new('RGB',(W+2*m,H+m+o),(238,232,218));a=np.asarray(im).astype(np.float32)+np.random.default_rng(5).normal(0,2.2,(H+m+o,W+2*m,1));im=Image.fromarray(np.clip(a,0,255).astype(np.uint8));im.paste(Image.fromarray(c[...,::-1]),(m,m));d=ImageDraw.Draw(im);F=ImageFont.truetype(D+'fell-i.ttf',150);d.text(((W+2*m-d.textlength(t,font=F))/2,H+m+20),t,font=F,fill=(74,34,24));q=np.asarray(im)[...,::-1]
    cv2.imwrite(D+'tex/%s.jpg'%n,q,[1,93]);A=np.full(q.shape[:2],255,np.uint8);A[:3]=A[-3:]=0;A[:,:3]=A[:,-3:]=0;cv2.imwrite(D+'tex/%s_a.png'%n,cv2.resize(A,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA));json.dump(dict(w=q.shape[1],h=q.shape[0]),open(D+'tex/%s.json'%n,'w'));print(n,q.shape)

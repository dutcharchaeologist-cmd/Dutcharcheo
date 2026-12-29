# maskers per letter: w (waw + streepje), a (alif), t (ta), r (ra + rondje)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
lab=np.load('woord_lab.npy');H,W=lab.shape;S=16;Q=(2440,1744)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);x=xx/S+Q[0];y=yy/S+Q[1]
z=np.zeros((H,W),int);z[(lab==9)|(lab==6)]=1;z[lab==3]=2;tr=lab==5
# grens tussen ta en ra: schuine lijn door (2477,1793) en (2490,1803)
s=(x-2477.5)*(1803-1793)-(y-1793)*(2490-2477.5);z[tr&(s>=0)]=3;z[tr&(s<0)]=4;z[lab==7]=4;z[(lab==4)|(lab==8)|(lab==10)]=5;z[(lab==1)|(lab==2)]=6
d,ind=nd.distance_transform_edt(z==0,return_indices=True);v=z[ind[0],ind[1]]
m=lambda k:(nd.gaussian_filter((v==k).astype(np.float32),6)*255).astype(np.uint8)
kl=lambda a:np.asarray(Image.fromarray(a).resize((W//2,H//2),Image.BILINEAR))
Image.fromarray(np.stack([kl(m(1)),kl(m(2)),kl(m(3))],2)).save('tex/id1.png');Image.fromarray(np.stack([kl(m(4)),kl(m(5)),kl(m(6))],2)).save('tex/id2.png')
b=np.asarray(Image.open('tex/woord.png')).astype(np.float32)/255;C=np.array([[0,0,0],[200,60,40],[40,140,60],[40,80,200],[200,140,20],[120,120,120],[200,200,200]],np.float32);im=255*(1-b[...,None])+C[v]*b[...,None];Image.fromarray(im.astype(np.uint8)).resize((W//2,H//2)).save('letters_kijk.png')
for k in (1,2,3,4): ys,xs=np.where(z==k);print('wa'[0] if k==1 else 'atr'[k-2],'midden x %.1f y %.1f'%(xs.mean()/S+Q[0],ys.mean()/S+Q[1]))
# bolling: het water ligt als een druppel in de letter
ink=(b>.5)&np.isin(v,(1,2,3,4));di=nd.distance_transform_edt(ink)/S;bol=nd.gaussian_filter((1-np.exp(-di/1.7)).astype(np.float32),7);Image.fromarray((np.clip(bol,0,1)*255).astype(np.uint8)).save('tex/bol.png')

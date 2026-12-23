# Maakt van de zeilfoto een vrijstaand schip (png met transparantie). python3 vrijstaand.py <foto> <uit.png>
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;a=np.asarray(im,np.float64)/255
y,x=np.mgrid[0:H,0:W];u=x/W*2-1;v=y/H*2-1;hor=.885;sky=y<H*hor
P=np.stack([np.ones_like(u),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3],-1)
m=sky&((x<W*.14)|(x>W*.86)|(y<H*.045))
st=max(1,W//500);D=np.zeros((H,W))
for it in range(4): # lucht als vloeiend verloop, steeds op de pixels die nog lucht lijken
    s=m[::st,::st];C=np.linalg.lstsq(P[::st,::st][s],a[::st,::st][s],rcond=None)[0];B=P@C;D=np.sqrt((((a-B))**2).sum(-1));m=sky&(D<.035)
lo,hi=.045,.12;al=np.clip((D-lo)/(hi-lo),0,1);al=al*al*(3-2*al);al[~sky]=0
# romp: gaten dichten, losse spikkels weg
big=nd.binary_closing(al>.6,iterations=max(2,W//640));big=nd.binary_fill_holes(big&(y>H*.46));big=nd.binary_opening(big,iterations=max(1,W//640));al=np.maximum(al,nd.gaussian_filter(big.astype(float),W/2560*1.2)*(big))
lab,n=nd.label(al>.25);sz=nd.sum(np.ones_like(lab),lab,range(1,n+1));k=np.zeros(n+1,bool);k[1:]=sz>(W/2560)**2*160;al*=k[lab]
# waterlijn: onder de horizon hoort de romp er nog bij
h0=int(H*hor);hull=(y>=h0)&(y<H*.948)&(x>W*.205)&(x<W*.60)&(((a.mean(-1)>.52)|(a[...,0]-a[...,2]>.07)))
hull=nd.binary_opening(nd.binary_closing(hull,iterations=max(2,W//400)),iterations=max(1,W//640));al=np.maximum(al,nd.gaussian_filter(hull.astype(float),W/2560*1.5))
B=np.clip(B,0,1);f=np.clip((a-B*(1-al[...,None]))/np.maximum(al[...,None],.12),0,1) # luchtkleur uit de randen halen
Image.fromarray((np.dstack([f,al])*255).round().astype(np.uint8),'RGBA').save(sys.argv[2]);print(W,H,'schip %.1f%%'%(al.mean()*100))

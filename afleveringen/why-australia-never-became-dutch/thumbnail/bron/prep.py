import numpy as np;from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
m=np.load('../map3d/map.npz');f,t=m['f'],m['top'];lab,n=nd.label(f>.3);s=nd.sum(f,lab,range(1,n+1));k=1+int(np.argmax(s));ys,xs=np.where(lab==k);print(n,xs.min(),xs.max(),ys.min(),ys.max(),t.max())
x0,x1,y0,y1=xs.min()-40,xs.max()+40,ys.min()-40,min(f.shape[0],ys.max()+170);W=x1-x0;H=y1-y0
keep=np.zeros_like(f);keep[y0:y1,x0:x1]=1
# alleen Australie: grote delen + Tasmanie, niet Java
for i in range(1,n+1):
    yy=nd.center_of_mass(lab==i)[0] if s[i-1]>4 else 0
    if s[i-1]<=4 or yy<ys.min()-5: keep[lab==i]=0
g=(f*keep)[y0:y1,x0:x1];h=(t*keep)[y0:y1,x0:x1]
z=lambda a,o=1:nd.zoom(a,1.6,order=o)
g=np.clip(z(g),0,1);h=np.clip(z(h),0,None);h=(h/np.percentile(h[g>.5],99.7)).clip(0,1.15)/1.15
Image.fromarray(np.dstack([(h*255).astype('u1'),(g*255).astype('u1'),g.astype('u1')*0])).save('tex/aus.png');print(g.shape)

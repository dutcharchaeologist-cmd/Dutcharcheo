# de letters van het woord "water" (bladzijde 4, regel 17 van het boek) scherp overtrekken, per letter apart
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage as nd
B=Image.open('../verbeter/werk/boek/incunabula/B_FsHpiZwXsAEFlIg.jpg').convert('L')
def inkt(box,S,s1,lo=.30,br=.17):
    c=B.crop(box);g=np.asarray(c.resize((c.width*S,c.height*S),Image.BICUBIC)).astype(np.float32)/255;st=max(1,S//2)
    bg=nd.gaussian_filter(nd.maximum_filter(g[::st*2,::st*2],int(13)),9);bg=np.asarray(Image.fromarray(bg).resize((g.shape[1],g.shape[0]),Image.BILINEAR));d=np.clip((bg-g)/bg,0,1);d=nd.gaussian_filter(d,s1);r=np.random.default_rng(3)
    vz=nd.gaussian_filter(r.standard_normal(d.shape).astype(np.float32),S*.16);vz/=np.abs(vz).max();vz2=nd.gaussian_filter(r.standard_normal(d.shape).astype(np.float32),S*.5);vz2/=np.abs(vz2).max();d=d+vz*.035+vz2*.03
    a=np.clip((d-lo)/br,0,1);return a*a*(3-2*a)
# hele stuk bladzijde
P=(1500,1400,2640,2100);a=inkt(P,4,2.2);Image.fromarray((a*255).astype(np.uint8)).save('tex/blad.png');print('blad',a.shape)
# het woord zelf, 16 keer zo fijn
Q=(2440,1744,2570,1826);b=inkt(Q,16,7.0,.33,.10);print('woord',b.shape);lab,n=nd.label(b>.4);M=np.zeros(b.shape,int);S=16
for i in range(1,n+1):
    ys,xs=np.where(lab==i)
    if len(ys)<500: continue
    x=xs.mean()/S+Q[0];y=ys.mean()/S+Q[1];print(i,'x %.0f-%.0f y %.0f-%.0f'%(xs.min()/S+Q[0],xs.max()/S+Q[0],ys.min()/S+Q[1],ys.max()/S+Q[1]),len(ys))
Image.fromarray((255-b*255).astype(np.uint8)).resize((b.shape[1]//2,b.shape[0]//2)).save('woord_kijk.png')
np.save('woord_lab.npy',lab.astype(np.int16));Image.fromarray((b*255).astype(np.uint8)).save('tex/woord.png')

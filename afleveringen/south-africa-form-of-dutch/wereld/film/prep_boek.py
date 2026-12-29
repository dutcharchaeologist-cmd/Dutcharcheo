# bladzijde 4 en 5 van het boek uit 1877: alleen de inkt overgetrokken, op eigen papier
from PIL import Image,ImageFilter
import numpy as np
from scipy import ndimage as nd
B=Image.open('/tmp/claude-0/s/482401277063/scratchpad/kaap/verbeter/werk/boek/incunabula/B_FsHpiZwXsAEFlIg.jpg').convert('L')
def inkt(box,S,s1,vak,num,lo=.30,br=.17):
    c=B.crop(box);g=np.asarray(c.resize((c.width*S,c.height*S),Image.BICUBIC)).astype(np.float32)/255
    bg=nd.gaussian_filter(nd.maximum_filter(g[::6,::6],15),7);bg=np.asarray(Image.fromarray(bg).resize((g.shape[1],g.shape[0]),Image.BILINEAR));d=np.clip((bg-g)/bg,0,1);d=nd.gaussian_filter(d,s1);a=np.clip((d-lo)/br,0,1);a=a*a*(3-2*a)
    M=np.zeros(a.shape,np.float32)
    for x0,y0,x1,y1 in (vak,num):M[int((y0-box[1])*S):int((y1-box[1])*S),int((x0-box[0])*S):int((x1-box[0])*S)]=1
    return a*M
P4=(1430,20,2810,2280);P5=(20,20,1430,2280)
a=inkt(P4,2,1.0,(1535,205,2590,2040),(2060,170,2150,250));Image.fromarray((a*255).astype(np.uint8)).save('film/tex/p4.png');print('p4',a.shape,a.mean())
b=inkt(P5,2,1.0,(255,205,1330,2035),(830,170,910,225));Image.fromarray((b*255).astype(np.uint8)).save('film/tex/p5.png');print('p5',b.shape,b.mean())
k=np.concatenate([b,a],1);Image.fromarray((255-k*255).astype(np.uint8)).resize((k.shape[1]//4,k.shape[0]//4)).save('film/boek_kijk.png')

# stap2.py van tot UIT : zelfde zoektocht uit blok.npy, plus vellen met (f-1,f) paren
import sys,numpy as np
from PIL import Image,ImageDraw
from flits import pad,STUK
A,B,U=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];F=np.load('blok.npy').astype(np.float32);D=np.abs(F[1:]-F[:-1]).max(-1);L=[]
for i in range(max(6,A),min(len(F)-8,B)):
    d=D[i];o=np.concatenate([D[i-6:i],D[i+1:i+7]]);mx=np.sort(o,0)[-2];k=(d>3.2)&(d>3.0*mx+1.2)
    if k.sum()>=1:
        b=np.unravel_index(np.argmax(np.where(k,d,0)),d.shape);y,x=b;om=D[i-3:i+4,max(0,y-1):y+2,max(0,x-1):x+2].copy();om[3]=0
        if d[b]>1.6*om.max():L.append((i+1,y,x,d[b],om.max(),int(k.sum())))
print(len(L),' '.join('%d(%.0f/%.0f)'%(l[0],l[3],l[4]) for l in L))
for s in range(0,len(L),24):
    P=L[s:s+24];W=Image.new('RGB',(1920,180*((len(P)+2)//3)));g=ImageDraw.Draw(W)
    for j,(f,y,x,a,b,c) in enumerate(P):
        for q in (0,1):
            X=(j%3)*640+q*320;Y=(j//3)*180;W.paste(Image.open(pad(f-1+q)).convert('RGB').resize((318,179),Image.LANCZOS),(X,Y));g.text((X+4,Y+3),str(f-1+q),fill=(255,230,80));g.rectangle((X+x*20,Y+y*20,X+x*20+20,Y+y*20+20),outline=(255,60,60))
    W.save('%s%d.jpg'%(U,s//24),quality=90)

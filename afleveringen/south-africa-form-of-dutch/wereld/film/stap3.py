# stap3.py UIT van tot [van tot ...] : sprongen en losse beelden in vernieuwde stukken, rechtstreeks uit de beelden, plus een vel met paren
import sys,numpy as np
from PIL import Image,ImageDraw
from multiprocessing import Pool
from flits import lees,pad
U=sys.argv[1];R=[(int(a),int(b)) for a,b in zip(sys.argv[2::2],sys.argv[3::2])];L=[]
if __name__=='__main__':
    for A,B in R:
        a,b=max(0,A-10),min(18984,B+10)
        with Pool(2) as P:F=np.stack(P.map(lees,range(a,b),chunksize=20))
        D=np.abs(F[1:]-F[:-1]).max(-1);E=np.abs(F[1:-1]-(F[:-2]+F[2:])/2).max(-1)
        for i in range(6,len(D)-6):
            d=D[i];o=np.concatenate([D[i-6:i],D[i+1:i+7]]);mx=np.sort(o,0)[-2];k=(d>3.2)&(d>3.0*mx+1.2)
            if k.sum():
                y,x=np.unravel_index(np.argmax(np.where(k,d,0)),d.shape);om=D[i-3:i+4,max(0,y-1):y+2,max(0,x-1):x+2].copy();om[3]=0
                if d[y,x]>1.6*om.max():L.append((a+i+1,y,x,d[y,x],om.max(),'sprong'))
        for i in range(6,len(E)-6):
            e=E[i];o=np.concatenate([E[i-5:i-1],E[i+2:i+6]]);m=np.median(o,0);s=np.abs(F[i]-F[i+2]).max(-1);k=(e>4)&(e>5*m+2)&(s<.35*e)
            if k.sum():
                y,x=np.unravel_index(np.argmax(np.where(k,e,0)),e.shape);L.append((a+i+1,y,x,e[y,x],m[y,x],'los'))
        print(A,B,'klaar')
    L.sort();print(len(L),' '.join('%d%s(%.0f/%.0f)'%(l[0],'*' if l[5]=='los' else '',l[3],l[4]) for l in L))
    for s in range(0,len(L),20):
        P_=L[s:s+20];W=Image.new('RGB',(1920,180*((len(P_)+1)//2)));g=ImageDraw.Draw(W)
        for j,(f,y,x,p,q,so) in enumerate(P_):
            for n,o in enumerate((-1,0,1)):
                X=(j%2)*960+n*320;Y=(j//2)*180;W.paste(Image.open(pad(min(18983,f+o))).convert('RGB').resize((318,179),Image.LANCZOS),(X,Y));g.text((X+4,Y+3),str(f+o),fill=(255,230,80));g.rectangle((X+x*20,Y+y*20,X+x*20+20,Y+y*20+20),outline=(255,60,60))
        W.save('%s%d.jpg'%(U,s//20),quality=90)

# grens.py UIT : zoekt grenzen tussen beelden die op heel verschillende momenten zijn gerekend en meet of daar plaatselijk iets verspringt
import numpy as np,os,sys
from PIL import Image,ImageDraw
from multiprocessing import Pool
from flits import pad,STUK
T=[q for q in STUK if q[0][0]=='e'];M={}
for m,a,b,_ in T:
    for f in range(a,b):M[f]=os.path.getmtime(pad(f))
G=[f for f in range(1553,18983) if f-1 in M and f in M and pad(f).split('/')[-2]==pad(f-1).split('/')[-2] and abs(M[f]-M[f-1])>900]
def L(f):
    im=Image.open(pad(f));im.draft('RGB',(480,270));a=np.asarray(im.convert('RGB').resize((480,270),Image.BILINEAR)).astype(np.float32);return a.reshape(27,10,48,10,3).mean((1,3))
def doe(f):
    F=[L(f+k) for k in (-3,-2,-1,0,1,2)];D=[np.abs(F[i+1]-F[i]).max(-1) for i in range(5)];o=np.maximum.reduce([D[0],D[1],D[3],D[4]])
    # buurvakken meetellen: een rand die beweegt raakt steeds een ander vak
    p=np.pad(o,1,mode='edge');o2=np.maximum.reduce([p[1+i:28+i,1+j:49+j] for i in (-1,0,1) for j in (-1,0,1)]);r=(D[2]-o2);y,x=np.unravel_index(r.argmax(),r.shape);return f,float(D[2][y,x]),float(o2[y,x]),int(y),int(x),int((r>2.5).sum())
if __name__=='__main__':
    with Pool(4) as P:R=P.map(doe,G,chunksize=4)
    R.sort(key=lambda r:-(r[1]-r[2]));print(len(G),'grenzen');R=[r for r in R if r[1]-r[2]>2.0]
    for f,a,b,y,x,n in R[:60]:print(f,'%d:%05.2f'%(f//24//60,f/24%60),'sprong %.1f omgeving %.1f vak %d:%d vakken %d'%(a,b,y,x,n))
    K=[r for r in R[:48]];W=Image.new('RGB',(1920,180*((len(K)+2)//3)));g=ImageDraw.Draw(W)
    for j,(f,a,b,y,x,n) in enumerate(K):
        cx,cy=x*40+20,y*40+20;x0=min(max(0,cx-320),1280);y0=min(max(0,cy-180),720)
        for k in (0,1):
            X=(j%3)*640+k*320;Y=(j//3)*180;W.paste(Image.open(pad(f-1+k)).convert('RGB').crop((x0,y0,x0+640,y0+360)).resize((318,179),Image.LANCZOS),(X,Y));g.text((X+4,Y+3),str(f-1+k),fill=(255,230,80));g.rectangle((X+(cx-20-x0)//2,Y+(cy-20-y0)//2,X+(cx+20-x0)//2,Y+(cy+20-y0)//2),outline=(255,60,60))
    W.save(sys.argv[1],quality=90)

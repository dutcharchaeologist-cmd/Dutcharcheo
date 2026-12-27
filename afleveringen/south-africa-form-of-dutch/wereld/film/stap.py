# stap.py van tot : zoekt plaatselijke sprongen: een vak verandert in 1 beeld veel meer dan in de beelden ervoor en erna
import sys,numpy as np
from multiprocessing import Pool
sys.argv=[sys.argv[0]]+sys.argv[1:]
from flits import lees,STUK
A,B=int(sys.argv[1]),int(sys.argv[2])
if __name__=='__main__':
    with Pool(4) as P:F=np.stack(P.map(lees,range(A,B),chunksize=60))
    np.save('blok.npy',F.astype(np.float16));n=len(F);D=np.abs(F[1:]-F[:-1]).max(-1)   # n-1,9,16
    for i in range(6,n-8):
        d=D[i];o=np.concatenate([D[i-6:i],D[i+1:i+7]]);mx=np.sort(o,0)[-2];k=(d>3.2)&(d>3.0*mx+1.2)
        # ook het gemiddelde van de buren in de ruimte: een bewegend randje raakt steeds een ander vak
        if k.sum()>=1:
            b=np.unravel_index(np.argmax(np.where(k,d,0)),d.shape);y,x=b;om=D[max(0,i-3):i+4,max(0,y-1):y+2,max(0,x-1):x+2].copy();om[min(3,i)]=0
            if d[b]>1.6*om.max():
                f=A+i+1;q=[q for q in STUK if q[1]<=f<q[2]][-1];print('SPRONG %s %d %d:%05.2f sterkte %.1f omgeving %.1f vakken %d vak %d:%d'%(q[0],f,f/24//60,f/24%60,d[b],om.max(),k.sum(),y,x))
    print('klaar')

# flits.py van tot : zoekt losse afwijkende beelden (een beeld dat plaatselijk anders is dan zijn buren) in de losse filmbeelden
import sys,numpy as np
from PIL import Image
from multiprocessing import Pool
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';exec(open(D+'stukken5.py').read())
def pad(f):
    q=[q for q in STUK if q[1]<=f<q[2]][-1];return '%s%s/%05d.jpg'%(D,q[0],f-(q[3] if len(q)>3 else q[1]))
def lees(f):
    im=Image.open(pad(f));im.draft('RGB',(240,135));a=np.asarray(im.convert('RGB').resize((240,135),Image.BILINEAR)).astype(np.float32);return a.reshape(9,15,16,15,3).mean((1,3))
if __name__=='__main__':
    A,B=int(sys.argv[1]),int(sys.argv[2])
    with Pool(int(sys.argv[3]) if len(sys.argv)>3 else 2) as P:F=np.stack(P.map(lees,range(A,B),chunksize=60))
    n=len(F);E=np.zeros(n);E[1:-1]=np.abs(F[1:-1]-(F[:-2]+F[2:])/2).max((1,2,3));V=np.zeros(n);V[1:]=np.abs(F[1:]-F[:-1]).max((1,2,3))
    start={};
    try:
        for l in open(D+'rijder.log'):
            w=l.split()
            if len(w)>4 and w[2] not in('klaar','opnieuw') and w[3].isdigit():start.setdefault((w[2],int(w[3])),1)
    except Exception as e:print(e)
    for i in range(3,n-3):
        o=np.concatenate([E[max(1,i-6):i-1],E[i+2:min(n-1,i+7)]]);m=np.median(o)
        if E[i]>.9 and E[i]>3.2*m+.25 and E[i]>=E[i-1]*1.5 and E[i]>=E[i+1]*1.5:
            f=A+i;q=[q for q in STUK if q[1]<=f<q[2]][-1];b=np.unravel_index(np.argmax(np.abs(F[i]-(F[i-1]+F[i+1])/2).max(-1)),(9,16));print('LOS %s %d %d:%05.2f sterkte %.1f (omgeving %.2f) vak %s%s'%(q[0],f,f/24//60,f/24%60,E[i],m,b,' <- eerste beeld van een reeks' if (q[0],f) in start else ''))
        ov=np.concatenate([V[max(1,i-6):i],V[i+1:min(n,i+7)]])
        if V[i]>5 and V[i]>4*np.median(ov)+1 and V[i]>2.2*np.max(ov):print('STAP %d %d:%05.2f sterkte %.1f (omgeving hoogstens %.1f)'%(A+i,(A+i)/24//60,(A+i)/24%60,V[i],np.max(ov)))
    print('klaar',A,B)

# flits2.py van tot : fijnere controle: welk deel van het beeld is een beeld lang anders dan ervoor en erna
import sys,numpy as np
from PIL import Image
from multiprocessing import Pool
from flits import pad
A,B=int(sys.argv[1]),int(sys.argv[2])
def L(f):
    im=Image.open(pad(f));im.draft('RGB',(240,135));return np.asarray(im.convert('RGB').resize((240,135),Image.BILINEAR)).astype(np.int16)
if __name__=='__main__':
    with Pool(3) as P:F=np.stack(P.map(L,range(A,B),chunksize=20))
    R=[]
    for i in range(1,len(F)-1):
        a,b,c=F[i-1],F[i],F[i+1];q=np.minimum(np.abs(b-a).max(-1),np.abs(b-c).max(-1));s=np.abs(a-c).max(-1);R.append((q>7)&(s<.45*q))
    n=np.array([r.sum() for r in R]);m=np.median(n)
    print(A,B,'midden',m,[(A+1+i,int(v)) for i,v in enumerate(n) if v>max(25,4*m)][:60])

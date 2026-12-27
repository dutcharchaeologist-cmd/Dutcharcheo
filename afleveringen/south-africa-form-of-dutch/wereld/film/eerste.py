# eerste.py : bekijkt van elk beeld dat ooit het eerste van een rekenronde was of het uit de pas loopt met zijn buren
import numpy as np,re
from PIL import Image
from multiprocessing import Pool
from flits import pad,STUK
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';B=set()
for l in open(D+'rijder.log'):
    w=l.split()
    if len(w)>4 and w[2] in {q[0] for q in STUK} and w[3].isdigit():B.add(int(w[3]))
T=[q for q in STUK if q[0][0]=='e'];B=sorted(f for f in B if any(q[1]+2<=f<q[2]-3 for q in T))
def L(f):
    im=Image.open(pad(f));im.draft('L',(480,270));return np.asarray(im.convert('L').resize((480,270),Image.BILINEAR)).astype(np.float32)
def doe(f):
    a,b,c,d,e=[L(f+k) for k in (-2,-1,0,1,2)];m=lambda x,y:float(np.abs(x-y).mean());v=[m(a,b),m(b,c),m(c,d),m(d,e)];o=(v[0]+v[3])/2+.6
    # los: het beeld wijkt af terwijl de buren bij elkaar passen
    return f,(min(v[1],v[2])-m(b,d)*.5)/o,v,m(b,d)
if __name__=='__main__':
    with Pool(3) as P:R=P.map(doe,B,chunksize=8)
    R.sort(key=lambda r:-r[1]);print(len(B),'eerste beelden nagekeken')
    for f,s,v,x in R[:36]:print(f,'%d:%05.2f'%(f//24//60,f/24%60),'maat %.2f'%s,'verschillen',' '.join('%.1f'%q for q in v),'buren %.1f'%x)

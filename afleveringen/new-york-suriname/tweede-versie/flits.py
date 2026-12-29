# flits.py MAP VAN TOT : ontbrekende of dubbele beelden, sprongen en flitsen (klein formaat, snel)
import cv2,numpy as np,sys,os
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);cv2.setNumThreads(1)
def k(n):
    p=D+M+'/%05d.jpg'%n
    if not os.path.exists(p):return None
    i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4);return None if i is None else cv2.resize(i,(320,180),interpolation=cv2.INTER_AREA).astype(np.float32)
with ThreadPoolExecutor(4) as e:F=list(e.map(k,range(A,B)))
mist=[A+i for i,f in enumerate(F) if f is None];print('mist:',len(mist),mist[:6],mist[-3:])
d=[np.abs(F[i]-F[i-1]).mean() if F[i] is not None and F[i-1] is not None else np.nan for i in range(1,len(F))];h=[f.mean() if f is not None else np.nan for f in F];d=np.array(d);h=np.array(h)
print('dubbel:',[A+i+1 for i in range(len(d)) if d[i]<.25][:20])
sn=[A+i+1 for i in range(1,len(d)-1) if d[i]>3.2*max(d[i-1],d[i+1],1.2)];print('sneden:',[(n,round(n/24,2)) for n in sn])
fl=[]
for i in range(2,len(F)-2):
    if any(F[j] is None for j in range(i-2,i+3)):continue
    a=np.abs(F[i]-F[i-1]).mean();b=np.abs(F[i]-F[i+1]).mean();c=np.abs(F[i+1]-F[i-1]).mean()
    if a>1.9*max(c,.8) and b>1.9*max(c,.8):fl.append((A+i,round(float(a),1),round(float(c),1)))
print('flits (1 beeld):',fl[:12]);lh=np.abs(np.diff(h));print('lichtsprong buiten sneden:',[(A+i+1,round(float(lh[i]),1)) for i in range(len(lh)) if lh[i]>5 and A+i+1 not in sn][:12])

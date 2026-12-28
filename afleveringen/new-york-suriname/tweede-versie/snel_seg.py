# snel_seg.py [scènes...] : per klaar shot: camerasnelheid (beeldbreedtes per seconde), stilstand, flitsen en lichtsprongen, gemeten op de definitieve stukjes film
import cv2,json,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M=set(map(int,sys.argv[1:])) or set(range(1,13));cv2.setNumThreads(1)
S=[r for r in json.load(open(D+'hdbron/shotlijst.json')) if r['m'] in M]
def sh(r):
    a,b=round(r['t0']*24),round(r['t1']*24);p=D+'seg/%05d_p%d_%s.mp4'%(a,r['m'],r['id'])
    if not os.path.exists(p):return None
    c=cv2.VideoCapture(p);F=[]
    while True:
        ok,i=c.read()
        if not ok:break
        F.append(cv2.resize(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(320,180),interpolation=cv2.INTER_AREA))
    c.release();d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);R=[];n=len(F)
    for i in range(4,n,4):f=d.calc(F[i-4],F[i],None);m=np.hypot(f[...,0],f[...,1]);R.append((float(np.percentile(m,60))/320*6,a+i))
    fl=[]
    G=[f.astype(np.float32) for f in F]
    for i in range(1,n-1):
        x=np.abs(G[i]-G[i-1]).mean();y=np.abs(G[i]-G[i+1]).mean();z=np.abs(G[i+1]-G[i-1]).mean()
        if x>1.9*max(z,.8) and y>1.9*max(z,.8):fl.append(a+i)
    h=[g.mean() for g in G];ls=[a+i for i in range(1,n) if abs(h[i]-h[i-1])>6]
    return (max(R) if R else (0,a)),float(np.median([q[0] for q in R])) if R else 0,min(q[0] for q in R) if R else 0,r['m'],r['id'],n==b-a,fl,ls
with ThreadPoolExecutor(2) as e:Q=[q for q in e.map(sh,S) if q]
print(len(Q),'shots gemeten; aantal beelden klopt overal:',all(q[5] for q in Q))
print('snelste:',[('%d%s'%(q[3],q[4]),'%.2f'%q[0][0],'%d:%05.2f'%(q[0][1]//1440,q[0][1]/24%60)) for q in sorted(Q,reverse=True,key=lambda q:q[0][0])[:16]])
print('rustigste midden:',[('%d%s'%(q[3],q[4]),round(q[1],3)) for q in sorted(Q,key=lambda q:q[1])[:12]])
print('flitsen:',[('%d%s'%(q[3],q[4]),q[6][:4]) for q in Q if q[6]]);print('lichtsprongen:',[('%d%s'%(q[3],q[4]),q[7][:4]) for q in Q if q[7]])

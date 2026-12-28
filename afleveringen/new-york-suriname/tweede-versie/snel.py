# snel.py [van tot] : hoe snel beweegt het beeld per shot (in beeldbreedtes per seconde), uit de proefbeelden van 6 per seconde
import cv2,json,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');A,B=(float(sys.argv[1]),float(sys.argv[2])) if len(sys.argv)>2 else (0,790);cv2.setNumThreads(1)
S=[r for r in json.load(open(D+'shotlijst.json')) if r['t1']>A and r['t0']<B]
def sh(r):
    a,b=round(r['t0']*24),round(r['t1']*24);N=[n for n in range(a,b) if n%4==0 and os.path.exists(D+'vp/%05d.jpg'%n)];F=[cv2.resize(cv2.imread(D+'vp/%05d.jpg'%n,0),(320,180),interpolation=cv2.INTER_AREA) for n in N];d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);R=[]
    for i in range(1,len(F)):
        f=d.calc(F[i-1],F[i],None);m=np.hypot(f[...,0],f[...,1]);dt=(N[i]-N[i-1])/24;R.append((float(np.percentile(m,60))/320/dt,N[i]))
    if not R:return None
    p=max(R);return p[0],r['m'],r['id'],p[1]/24,float(np.median([x[0] for x in R])),min(x[0] for x in R)
with ThreadPoolExecutor(3) as e:Q=[q for q in e.map(sh,S) if q]
Q.sort(reverse=True);print('snelste (breedtes per seconde): piek, shot, tijd, midden')
for q in Q[:22]:print('%.2f p%d %-3s %d:%05.2f midden %.2f'%(q[0],q[1],q[2],q[3]//60,q[3]%60,q[4]))
print('stilst (laagste midden):',[('p%d %s'%(q[1],q[2]),round(q[4],3)) for q in sorted(Q,key=lambda q:q[4])[:14]])

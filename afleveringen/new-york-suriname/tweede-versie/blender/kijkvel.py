# kijkvel.py UIT.jpg minuten bestand... : zet recente beelden met hun naam op een vel; meldt wat ontbreekt of te oud is
import cv2,numpy as np,os,sys,time
U,m=sys.argv[1],float(sys.argv[2]);R=[]
for p in sys.argv[3:]:
    n=os.path.basename(p).replace('_k.jpg','').replace('t_','')
    if not os.path.exists(p) or time.time()-os.path.getmtime(p)>m*60:print(n,'ontbreekt of oud');continue
    i=cv2.resize(cv2.imread(p),(960,540),interpolation=cv2.INTER_AREA);cv2.putText(i,n,(8,28),0,.9,(0,255,255),2);R.append(i)
if R:
    if len(R)%2:R.append(np.zeros_like(R[0]))
    cv2.imwrite(U,np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,93])
print('op het vel:',len(R),U if R else '')

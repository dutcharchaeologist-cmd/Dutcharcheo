# drie.py MAP UIT f1,f2,... : laat elk verdacht beeld zien met zijn buren
import sys,cv2,numpy as np
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,U,L=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')];R=[]
for f in L:
    r=[]
    for q in (f-2,f-1,f,f+1,f+2):
        i=cv2.imread(D+M+'/%05d.jpg'%q,cv2.IMREAD_REDUCED_COLOR_4);i=np.zeros((270,480,3),np.uint8) if i is None else cv2.resize(i,(480,270));cv2.putText(i,str(q),(6,22),0,.7,(0,0,0),4);cv2.putText(i,str(q),(6,22),0,.7,(60,230,255) if q!=f else (80,80,255),2);r.append(i)
    R.append(np.hstack(r))
cv2.imwrite(D+U,np.vstack(R),[1,85])

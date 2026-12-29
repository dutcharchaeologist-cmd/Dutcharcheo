# clipvel3.py UIT.jpg clip... : per clip drie beelden (begin, midden, eind) op een rij
import cv2,numpy as np,sys,os
R=[]
for p in sys.argv[2:]:
    c=cv2.VideoCapture(p);fps=c.get(5);n=int(c.get(7));r=[]
    for u in(.0,.5,1.):
        k=min(n-1,round(u*(n-1)));c.set(1,k);ok,i=c.read();i=cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA);cv2.putText(i,'%s %.1f s'%(os.path.basename(p)[:-4],k/fps),(6,22),0,.6,(0,255,255),2);r.append(i)
    R.append(np.hstack(r));print(os.path.basename(p),'%dx%d'%(c.get(3),c.get(4)),n,'beelden')
cv2.imwrite(sys.argv[1],np.vstack(R),[1,91])

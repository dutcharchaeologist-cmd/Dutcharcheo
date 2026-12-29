# clipvel5.py UIT.jpg clip : vijf beelden van een clip groot genoeg om fouten te zien (2 kolommen)
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[2]);n=int(c.get(7));fps=c.get(5);R=[]
for u in(0,.2,.4,.6,.8,1.):
    k=min(n-1,round(u*(n-1)));c.set(1,k);ok,i=c.read();i=cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA);cv2.putText(i,'%.1f s'%(k/fps),(8,26),0,.8,(0,255,255),2);R.append(i)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[a:a+2]) for a in(0,2,4)]),[1,90])

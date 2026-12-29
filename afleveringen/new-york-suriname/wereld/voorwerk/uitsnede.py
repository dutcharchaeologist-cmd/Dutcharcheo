# uitsnede met raster (maat: 2048 breed) om kustpunten af te lezen
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import cv2,sys,numpy as np
im=cv2.imread(WERK+'ny/film/tex/kaart.jpg');k=4
for q in sys.argv[1:]:
    n,x0,y0,x1,y1,z=q.split(',');x0,y0,x1,y1=map(int,(x0,y0,x1,y1));z=float(z);c=im[y0*k:y1*k,x0*k:x1*k];c=cv2.resize(c,None,fx=z/k,fy=z/k,interpolation=cv2.INTER_AREA)
    for x in range((x0//50+1)*50,x1,50):cv2.line(c,(int((x-x0)*z),0),(int((x-x0)*z),c.shape[0]),(255,60,0),1);cv2.putText(c,str(x),(int((x-x0)*z)+2,12),0,.45,(0,0,255),1,cv2.LINE_AA)
    for y in range((y0//50+1)*50,y1,50):cv2.line(c,(0,int((y-y0)*z)),(c.shape[1],int((y-y0)*z)),(255,60,0),1);cv2.putText(c,str(y),(2,int((y-y0)*z)-3),0,.45,(0,0,255),1,cv2.LINE_AA)
    cv2.imwrite(n+'.jpg',c,[1,88]);print(n,c.shape)

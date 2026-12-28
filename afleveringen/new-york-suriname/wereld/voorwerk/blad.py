# blad.py MAP [kolommen] : overzichtsvel van een map met echte beelden
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,os,cv2,numpy as np
cv2.setNumThreads(1);D=WERK+'ny/echt/'+sys.argv[1]+'/';k=int(sys.argv[2]) if len(sys.argv)>2 else 6;V=[]
for f in sorted(os.listdir(D)):
    if not f.lower().endswith(('.jpg','.png','.jpeg')):continue
    im=cv2.imread(D+f,cv2.IMREAD_REDUCED_COLOR_8 if os.path.getsize(D+f)>1500000 else cv2.IMREAD_REDUCED_COLOR_2)
    if im is None:continue
    T=np.full((250,370,3),28,np.uint8);s=min(366/im.shape[1],226/im.shape[0]);im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);T[2:2+im.shape[0],2:2+im.shape[1]]=im;cv2.putText(T,f[:46],(4,244),0,.42,(90,230,255),1,cv2.LINE_AA);V.append(T)
while len(V)%k:V.append(np.zeros((250,370,3),np.uint8))
cv2.imwrite(D[:-1]+'_vel.jpg',np.vstack([np.hstack(V[i:i+k]) for i in range(0,len(V),k)]),[1,85]);print(len(V))

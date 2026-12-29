# stillvel.py UIT.jpg KOLOMMEN MAP beeld[,beeld...] : legt losse proefbeelden op een vel, met beeldnummer en tijd
import sys,cv2,numpy as np
U,K,M=sys.argv[1],int(sys.argv[2]),sys.argv[3];R=[]
for f in map(int,sys.argv[4].split(',')):
    i=cv2.imread('%s/%05d.jpg'%(M,f))
    if i is None:i=np.zeros((360,640,3),np.uint8)
    i=cv2.resize(i,(480,270),interpolation=cv2.INTER_AREA);q='%d %d:%05.2f'%(f,f//24//60,f/24%60);cv2.rectangle(i,(0,0),(120,17),(0,0,0),-1);cv2.putText(i,q,(4,13),0,.42,(110,235,255),1,cv2.LINE_AA);R.append(i)
while len(R)%K:R.append(np.zeros_like(R[0]))
cv2.imwrite(U,np.vstack([np.hstack(R[j:j+K]) for j in range(0,len(R),K)]),[1,90])

# strook.py MAP VAN TOT STAP KOLOMMEN BREEDTE UIT : contactvel met tijden
import sys,cv2,numpy as np
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,a,b,s,k,w,o=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7];F=[f for f in range(a,b,s)];h=w*9//16;r=-(-len(F)//k);S=np.zeros((r*h,k*w,3),np.uint8)
for i,f in enumerate(F):
    im=cv2.imread(D+'%s/%05d.jpg'%(M,f))
    if im is None:continue
    im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);t='%.1f'%(f/24);cv2.putText(im,t,(6,20),0,.55,(0,0,0),4,cv2.LINE_AA);cv2.putText(im,t,(6,20),0,.55,(90,230,255),1,cv2.LINE_AA);y,x=i//k*h,i%k*w;S[y:y+h,x:x+w]=im
cv2.imwrite(D+o,S,[1,88]);print(S.shape)

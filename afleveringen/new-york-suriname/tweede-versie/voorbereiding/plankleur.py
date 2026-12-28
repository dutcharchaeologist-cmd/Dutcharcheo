# twee exemplaren van dezelfde prent (Adams en Stokes, 1916): de kleuren van het ingekleurde exemplaar, de scherpe lijnen van het lijnexemplaar
import cv2,numpy as np
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../echt/lang/');a=cv2.imread('(sessiebestand)');b=cv2.imread(D+'plan_lijn.jpg');print(a.shape,b.shape)
k=.42;bs=cv2.resize(b,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);C=cv2.createCLAHE(3,(8,8));S=cv2.SIFT_create(9000,contrastThreshold=.02);g=lambda i:C.apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY))
(ka,da),(kb,db)=S.detectAndCompute(g(a),None),S.detectAndCompute(g(bs),None);M=[m for m,n in cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=50)).knnMatch(da,db,k=2) if m.distance<.75*n.distance]
A=np.float32([ka[m.queryIdx].pt for m in M]);B=np.float32([kb[m.trainIdx].pt for m in M]);H,ok=cv2.findHomography(A,B,cv2.RANSAC,6);print(len(M),int(ok.sum()))
h,w=bs.shape[:2];aw=cv2.warpPerspective(a,H,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
f=cv2.calcOpticalFlowFarneback(cv2.GaussianBlur(g(bs),(0,0),1.5),cv2.GaussianBlur(g(aw),(0,0),1.5),None,.5,5,61,4,7,1.5,0);f=cv2.GaussianBlur(f,(0,0),14);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);aw=cv2.remap(aw,xx+f[...,0],yy+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
W=4600;Hh=int(b.shape[0]*W/b.shape[1]);bL=cv2.cvtColor(cv2.resize(b,(W,Hh),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2LAB).astype(np.float32);A_=cv2.cvtColor(cv2.resize(aw,(W,Hh),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2LAB).astype(np.float32)
s=2.6;L=cv2.GaussianBlur(A_[...,0],(0,0),s)+(bL[...,0]-cv2.GaussianBlur(bL[...,0],(0,0),s))*1.0;ab=cv2.GaussianBlur(A_[...,1:],(0,0),1.6);R=np.dstack([np.clip(L,0,255),ab]).clip(0,255).astype(np.uint8);R=cv2.cvtColor(R,cv2.COLOR_LAB2BGR)
c=cv2.warpPerspective(np.full(a.shape[:2],255,np.uint8),H,(w,h));y,x=np.where(c>0);z=W/w;x0,x1,y0,y1=[int(q*z) for q in(np.percentile(x,.5),np.percentile(x,99.5),np.percentile(y,.5),np.percentile(y,99.5))];R=R[y0:y1,x0:x1];cv2.imwrite(D+'c1.jpg',R,[1,93]);print(R.shape)
u=cv2.resize(R,(1500,int(R.shape[0]*1500/R.shape[1])),interpolation=cv2.INTER_AREA);hh,ww=R.shape[:2];q=R[int(hh*.24):int(hh*.24)+620,int(ww*.08):int(ww*.08)+1500];cv2.imwrite(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'kijk.jpg'),np.vstack([u,q]),[1,88])

# prep_stereo.py : echte stereokaarten van Underwood & Underwood (1900, Rijksmuseum) -> foto met echte diepte, gemeten uit het verschil tussen linker- en rechterbeeld
#   python prep_stereo.py naam x0L y0 x0R b h uit    (punten in de volle scan) -> tex/st_uit.jpg , tex/st_uitd.png (diepte, 16 bits in twee kanalen)
import sys,numpy as np,cv2,os
D=os.path.dirname(os.path.abspath(__file__))+'/';B=D+'../bronbeeld/paarl/'
n,xl,y0,xr,b,h,uit=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
I=cv2.imread(B+n);L=I[y0:y0+h,xl:xl+b];R=I[y0:y0+h,xr:xr+b]
s=1100/b;L=cv2.resize(L,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);R=cv2.resize(R,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
g=lambda x:cv2.createCLAHE(3,(8,8)).apply(cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.1));l,r=g(L),g(R)
# hoogte en draaiing gelijk maken met herkenningspunten
o=cv2.SIFT_create(4000);k1,d1=o.detectAndCompute(l,None);k2,d2=o.detectAndCompute(r,None);m=[a for a,c in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.72*c.distance]
p1=np.float32([k1[q.queryIdx].pt for q in m]);p2=np.float32([k2[q.trainIdx].pt for q in m]);dy=p1[:,1]-p2[:,1];ok=np.abs(dy-np.median(dy))<9;p1,p2=p1[ok],p2[ok]
A=np.c_[p2,np.ones(len(p2))];w=np.ones(len(p2))
for _ in range(20):c=np.linalg.lstsq(A*w[:,None],p1[:,1]*w,rcond=None)[0];e=np.abs(A@c-p1[:,1]);w=1/np.maximum(e,.6)
M=np.array([[1,0,0],[c[0],c[1],c[2]]],np.float32);r=cv2.warpAffine(r,M,(r.shape[1],r.shape[0]));dx=p1[:,0]-p2[:,0];lo,hi=np.percentile(dx,[1.5,98.5]);print(len(p1),'punten, verschil',lo.round(1),hi.round(1),'hoogtefout',np.median(e).round(2))
mn=int(lo-8);nd=int(np.ceil((hi-lo+18)/16)*16);bs=5;S=cv2.StereoSGBM_create(mn,nd,bs,8*bs*bs,34*bs*bs,1,31,6,120,2,cv2.STEREO_SGBM_MODE_HH);T=cv2.ximgproc.createRightMatcher(S);a=S.compute(l,r);z=T.compute(r,l);f=cv2.ximgproc.createDisparityWLSFilter(S);f.setLambda(9000);f.setSigmaColor(1.3);d=f.filter(a,l,disparity_map_right=z).astype(np.float32)/16
d=np.clip(d,lo-2,hi+3).astype(np.float32);d=cv2.medianBlur(d,5);d[:,:max(4,mn+nd)]=d[:,max(4,mn+nd)][:,None] if mn+nd>4 else d[:,:4]
d=cv2.ximgproc.guidedFilter(l,d,14,60);d=(d-d.min())/(d.max()-d.min());d=cv2.GaussianBlur(d,(0,0),2.0)
# lucht boven de horizon helemaal naar achteren, randkolommen zonder meting bijvullen, en het vlak onder de ronde bovenhoeken eraf
H_,W_=d.shape;yl=float(sys.argv[9]) if len(sys.argv)>9 else 0;yy=np.clip((np.arange(H_)/H_-yl+.012)/.024,0,1)[:,None];d=(d*yy if yl else d).astype(np.float32)
xv=int((float(sys.argv[8]) if len(sys.argv)>8 else .92)*W_);d[:,xv:]=d[:,xv-6:xv].mean(1)[:,None]
c=[int(.02*W_),int(.985*W_),int(.125*H_),int(.985*H_)];L=L[c[2]:c[3],c[0]:c[1]];d=d[c[2]:c[3],c[0]:c[1]];lo_=np.percentile(d,1);d=np.clip((d-lo_)/(d.max()-lo_),0,1).astype(np.float32);print('maat',L.shape)
q=(d*65535).astype(np.uint16);cv2.imwrite(D+f'tex/st_{uit}d.png',np.dstack([np.zeros_like(q,np.uint8),(q&255).astype(np.uint8),(q>>8).astype(np.uint8)]));cv2.imwrite(D+f'tex/st_{uit}.jpg',L,[1,93]);cv2.imwrite(D+f'kijk_{uit}.jpg',np.hstack([L,cv2.cvtColor((d*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)]))

# voorwerp.py NAAM : knipt een echt museumstuk los uit de foto en meet het relief, zodat het als voorwerp op de kaart kan staan
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,cv2,numpy as np,json,os
cv2.setNumThreads(2);sys.path.insert(0,WERK+'ny/echt');from diep import diepte
E=WERK+'ny/echt/';F=WERK+'ny/film/'
def _c(k):
    import glob
    d=json.load(open(E+k+'.json'))
    for q in sorted(glob.glob(E+'conf/'+k+'_*.json')):d.update(json.load(open(q)))
    return d
n=sys.argv[1];P=_c('voorwerp')[n];im=cv2.imread(E+P['bron']);H0,W0=im.shape[:2];x0,y0,x1,y1=P.get('uit',[0,0,1,1]);im=im[int(y0*H0):int(y1*H0),int(x0*W0):int(x1*W0)]
s=min(1.,2600/max(im.shape[:2]));im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);H,W=im.shape[:2];k=900/max(H,W);kl=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);h,w=kl.shape[:2]
# 1. grof: wat hoort bij de achtergrond (egaal, loopt door tot de rand)
L=cv2.cvtColor(kl,cv2.COLOR_BGR2LAB).astype(np.float32);rnd_=np.zeros((h,w),bool);b=max(6,w//60);rnd_[:b]=rnd_[:, :b]=rnd_[:, -b:]=True
yy,xx=np.mgrid[0:h,0:w]/np.float32(max(h,w));A=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1);sel=rnd_.copy()
for _ in range(4):
    c,_,_,_=np.linalg.lstsq(A[sel],L[sel],rcond=None);d=np.linalg.norm((L-A@c)*[.6,1.6,1.6],axis=2);sel=(rnd_|(d<P.get('tol',14)))&(d<P.get('tol',14))
m0=(d>P.get('tol',14)*1.2).astype(np.uint8);m0=cv2.morphologyEx(m0,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
# 2. precies: GrabCut
g=np.full((h,w),cv2.GC_PR_BGD,np.uint8);g[m0>0]=cv2.GC_PR_FGD;g[cv2.erode(m0,np.ones((9,9),np.uint8))>0]=cv2.GC_FGD;g[(cv2.dilate(m0,np.ones((25,25),np.uint8))==0)]=cv2.GC_BGD;g[:3]=g[:, :3]=g[:, -3:]=cv2.GC_BGD
for q in P.get('weg',[]):cv2.fillPoly(g,[np.int32(np.array(q)*[w,h])],cv2.GC_BGD)
for q in P.get('erbij',[]):cv2.fillPoly(g,[np.int32(np.array(q)*[w,h])],cv2.GC_FGD)
cv2.grabCut(kl,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);m=((g==1)|(g==3)).astype(np.uint8);nl,lab,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lab,[i for i in range(1,nl) if st[i,4]>P.get('min',400)]).astype(np.uint8);nl,lab,st,_=cv2.connectedComponentsWithStats(1-m);m[np.isin(lab,[i for i in range(1,nl) if st[i,4]<P.get('gat',700)])]=1
if P.get('door'):m[(d<P.get('tol',14)*1.05)]=0
if 'poly' in P:
    z=np.zeros((h,w),np.uint8);cv2.fillPoly(z,[np.int32(np.array(P['poly'])*[w,h])],1);g=np.where(cv2.dilate(z,np.ones((21,21),np.uint8))>0,cv2.GC_PR_BGD,cv2.GC_BGD).astype(np.uint8);g[z>0]=cv2.GC_PR_FGD;g[cv2.erode(z,np.ones((25,25),np.uint8))>0]=cv2.GC_FGD;cv2.grabCut(kl,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);m=((g==1)|(g==3)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
# 3. zachte rand op vol formaat
M=cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR);Y=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;r=max(4,W//400);bx=lambda q:cv2.boxFilter(q,-1,(2*r+1,2*r+1));mi,mp=bx(Y),bx(M);a=(bx(Y*M)-mi*mp)/(bx(Y*Y)-mi*mi+4e-4);al=np.clip((bx(a)*Y+bx(mp-a*mi)-.28)/.5,0,1)
bi=cv2.erode((al>.98).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32);f=im.astype(np.float32);num=np.zeros_like(f);den=np.zeros_like(al)
for sg,v in ((3,1.),(9,.01)):num+=v*cv2.GaussianBlur(f*bi[...,None],(0,0),sg);den+=v*cv2.GaussianBlur(bi,(0,0),sg)
rand=(den>1e-4)[...,None]&(bi==0)[...,None];C=np.where(rand,num/np.maximum(den,1e-6)[...,None],f)
# 4. relief
d=diepte(kl if min(h,w)>380 else cv2.resize(kl,None,fx=1.4,fy=1.4),518);d=cv2.resize(d,(w,h));lo,hi=np.percentile(d[m>0],2),np.percentile(d[m>0],98);d=np.clip((d-lo)/(hi-lo),0,1);mf=(cv2.erode(m,np.ones((5,5),np.uint8))>0).astype(np.float32);nu=np.zeros((h,w),np.float32);de=nu.copy()
for sg,v in ((3,1.),(12,.02),(50,2e-4)):nu+=v*cv2.GaussianBlur(d.astype(np.float32)*mf,(0,0),sg);de+=v*cv2.GaussianBlur(mf,(0,0),sg)
dv=np.where(mf>0,d,nu/np.maximum(de,1e-9));dv=cv2.GaussianBlur(dv.astype(np.float32),(0,0),1.4);gx=200;gy=int(round(gx*H/W));cv2.resize(dv,(gx+1,gy+1),interpolation=cv2.INTER_AREA).astype(np.float32).tofile(F+'bin_/v_%s.bin'%n)
ys,xs=np.where(al>.5);cv2.imwrite(F+'tex/v_%s.jpg'%n,np.clip(C,0,255).astype(np.uint8),[1,93]);cv2.imwrite(F+'tex/v_%s_a.png'%n,(al*255).astype(np.uint8));json.dump(dict(w=W,h=H,gx=gx,gy=gy,onder=float(ys.max()/H),boven=float(ys.min()/H),links=float(xs.min()/W),rechts=float(xs.max()/W)),open(F+'tex/v_%s.json'%n,'w'))
v=(C*al[...,None]+np.array([70,110,150])*(1-al[...,None])).astype(np.uint8);v=cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA);cv2.imwrite(E+'dt/v_%s.jpg'%n,np.hstack([kl,v,cv2.applyColorMap((dv*m*255).astype(np.uint8),cv2.COLORMAP_INFERNO)]),[1,88]);print(n,W,H)

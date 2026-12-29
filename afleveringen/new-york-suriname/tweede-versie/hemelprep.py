# hemelprep.py : de lucht van het schilderij van Van de Velde zonder schepen, als hemel boven de haven
import cv2,numpy as np
T=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../film/tex/');im=cv2.imread(T+'r_la1.jpg');H,W=im.shape[:2];m=cv2.imread(T+'r_la1_m.png',cv2.IMREAD_UNCHANGED);print(im.shape,m.shape)
w=2048;h=int(H*w/W);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(w,h));o=m[...,1] if m.ndim==3 else m;ship=(o>20).astype(np.uint8)
g=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);L=g[...,0]
# overgebleven touwwerk, vlaggen en verre scheepjes: alles wat plots donkerder of feller is dan de lucht eromheen
bh=cv2.morphologyEx(L,cv2.MORPH_CLOSE,np.ones((41,41)))-L;md=cv2.GaussianBlur(g,(0,0),22);kl=np.abs(g[...,1:]-md[...,1:]).max(2);yy=np.arange(h)[:,None]/h
rest=((bh>17)|((kl>9)&(yy>.12))).astype(np.uint8);rest[(yy<.10)[:,0]]=0;rest=cv2.morphologyEx(rest,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
weg=np.maximum(cv2.dilate(ship,np.ones((25,25),np.uint8)),cv2.dilate(rest,np.ones((15,15),np.uint8)));weg[(yy>.735)[:,0]]=1;goed=1-weg.astype(np.float32);I=im.astype(np.float32)
def vul(S,G):
    a=np.zeros(I.shape,np.float32);b=np.zeros(goed.shape,np.float32)
    for s,f in zip(S,G):
        k=max(1,int(s/3));q=(w//k,h//k);x=cv2.GaussianBlur(cv2.resize(I*goed[...,None],q,interpolation=cv2.INTER_AREA),(0,0),s/k);y=cv2.GaussianBlur(cv2.resize(goed,q,interpolation=cv2.INTER_AREA),(0,0),s/k);a+=f*cv2.resize(x,(w,h));b+=f*cv2.resize(y,(w,h))
    return a/np.maximum(b,1e-9)[...,None]
F=vul((6,20,60,170),(1,.02,4e-4,8e-6));A=cv2.GaussianBlur(goed,(0,0),5)[...,None];A=np.where(goed[...,None]>0,A,0);R=I*A+F*(1-A)
# in de gevulde stukken een zachte wolkkorrel uit de lucht zelf
rng=np.random.default_rng(3);n=sum(cv2.resize(rng.normal(size=(max(2,h//s),max(2,w//s))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a for s,a in((160,3.),(70,2.),(28,1.1),(9,.7)));R+=(n[...,None]*(1-A))*.9
R=np.clip(R[:int(h*.79)],0,255);cv2.imwrite(T+'hemel_la1.jpg',R,[1,94]);cv2.imwrite('kijk.jpg',cv2.resize(R,None,fx=.6,fy=.6));print(R.shape)

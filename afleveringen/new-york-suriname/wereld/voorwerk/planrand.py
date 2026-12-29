# planrand.py : de zuidhoek van het Castello-plan viel net buiten de uitsnede en eindigde in een rechte snede. hier krijgt die kant een natuurlijke, versleten papierrand
import cv2,numpy as np,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex','')
a=cv2.imread(D+'plan_a.png');p=cv2.imread(D+'plan.jpg');H=a.shape[0];rg=np.random.default_rng(3)
def ruis(n,s):
    k=rg.normal(0,1,n//s+4);return np.interp(np.arange(n),np.arange(len(k))*s,k)
x=np.arange(H);rand=H-(15+3.2*ruis(H,46)+1.7*ruis(H,15)+.8*ruis(H,5)+.4*ruis(H,2)).clip(5,30)
y=np.arange(H)[:,None];B,G,R=[a[...,c].astype(np.float32) for c in(0,1,2)];af=rand[None,:]-y;R=R*np.clip(af+.5,0,1);G=G*np.clip((af-9)/26,0,1)
nieuw=(R>127).astype(np.uint8);bu=cv2.distanceTransform(1-nieuw,cv2.DIST_L2,5);sch=240*np.exp(-bu/9)*(1-nieuw);B=np.where(y>H-140,np.maximum(B*(af<0),sch),B);B[nieuw>0]=0
cv2.imwrite(D+'plan_a.png',np.stack([B,G,R],2).clip(0,255).astype(np.uint8))
K=p.shape[0]/H;yy=np.arange(p.shape[0])[:,None]/K;xx=np.arange(p.shape[1])/K;af2=np.interp(xx,x,rand)[None,:]-yy;w=np.exp(-np.clip(af2,0,None)/2.2)*(af2>-3)*.75;pf=p.astype(np.float32);wit=np.array([196,214,228],np.float32);n=cv2.GaussianBlur(rg.normal(0,1,p.shape[:2]).astype(np.float32),(0,0),2)*8
q=pf*(1-w[...,None])+(wit+n[...,None])*w[...,None];cv2.imwrite(D+'plan.jpg',np.where(np.broadcast_to(yy>H-60,p.shape[:2])[...,None],q,pf).clip(0,255).astype(np.uint8),[1,94])

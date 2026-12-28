# tint.py : lichte handkleuring over een ongekleurde gravure (zoals prentkleurders deden); de lijnen blijven zoals ze zijn. label in de film: color added
import cv2,numpy as np
O=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../langston/orig/');U=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../echt/lang/')
def gids(I,p,r,e):
    b=lambda a:cv2.boxFilter(a,-1,(2*r+1,2*r+1),borderType=cv2.BORDER_REFLECT);mI,mp=b(I),b(p);a=(b(I*p)-mI*mp)/(b(I*I)-mI*mI+e);q=mp-a*mI;return b(a)*I+b(q)
def kleur(bron,uit,box,zones,basis=(1.0,.985,.945),licht=(0,1),vlak=0,papier=(1,1,1)):
    """zones: (punten of functie(x,y), RGB 0..1, sterkte, soort) ; soort 'i' = alleen waar inkt staat, 'z' = zacht, '' = netjes tot de lijnen"""
    i=cv2.imread(O+bron);h,w=i.shape[:2];i=i[int(box[1]*h):int(box[3]*h),int(box[0]*w):int(box[2]*w)];h,w=i.shape[:2];g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32)
    if vlak:
        q=cv2.resize(g,(w//8,h//8),interpolation=cv2.INTER_AREA);n=max(9,int(w/8*.05))|1;q=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(np.clip(q,0,255).astype(np.uint8),5),np.ones((n//3|1,n//3|1),np.uint8)).astype(np.float32),(0,0),n);g=g/np.maximum(cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR),30)*255
    p=np.percentile(g[::9,::9],97);L=np.clip((g/p-licht[0])/(licht[1]-licht[0]),0,1.02)
    k=max(1,int(round(w/1500)));hs,ws=h//k,w//k;Ls=cv2.resize(L,(ws,hs),interpolation=cv2.INTER_AREA);gd=cv2.GaussianBlur(Ls,(0,0),1.3);D=cv2.GaussianBlur(1-Ls,(0,0),ws*.0022);K=np.ones((hs,ws,3),np.float32)*np.array(basis,np.float32)
    yy,xx=np.mgrid[0:hs,0:ws].astype(np.float32);xx/=ws;yy/=hs;r=np.random.default_rng(4);n=cv2.GaussianBlur(cv2.resize(r.random((9,14)).astype(np.float32),(ws,hs),interpolation=cv2.INTER_CUBIC),(0,0),ws*.02)
    for z,c,s,sr in zones:
        if callable(z):m=np.clip(z(xx,yy),0,1).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),ws*.002)
        else:
            m=np.zeros((hs,ws),np.float32);cv2.fillPoly(m,[np.int32(np.array(z)*[ws,hs])],1.)
            m=cv2.GaussianBlur(m,(0,0),ws*.02) if sr=='z' else np.clip(gids(gd,cv2.GaussianBlur(m,(0,0),1.2),max(3,int(ws*.0045)),2e-3),0,1)
        if sr=='i':t=np.clip((D-.07)/.13,0,1);m=m*t*t*(3-2*t)
        m=np.clip(m*s*(.93+.12*n),0,1)[...,None];K=K*(1-m)+np.array(c,np.float32)*m
    K=cv2.resize(K,(w,h),interpolation=cv2.INTER_LINEAR);u=np.clip(L[...,None]*K*np.array(papier,np.float32)*255,0,255)[...,::-1].astype(np.uint8);cv2.imwrite(U+uit,u,[1,94]);print(uit,w,h);return u

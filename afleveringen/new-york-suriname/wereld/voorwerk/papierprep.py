# papierprep.py NAAM.. : maakt van een echte prent of brief een los vel papier (kleuren blijven zoals de scan)
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,cv2,numpy as np,json
cv2.setNumThreads(2);E=WERK+'ny/echt/';F=WERK+'ny/film/'
def _c(k):
    import glob
    d=json.load(open(E+k+'.json'))
    for q in sorted(glob.glob(E+'conf/'+k+'_*.json')):d.update(json.load(open(q)))
    return d
C=_c('papier')
for n in sys.argv[1:]:
    P=C[n];im=cv2.imread(E+P['bron']);H0,W0=im.shape[:2];x0,y0,x1,y1=P.get('uit',[0,0,1,1]);im=im[int(y0*H0):int(y1*H0),int(x0*W0):int(x1*W0)]
    if P.get('draai'):im=np.rot90(im,P['draai']).copy()
    s=min(1.,P.get('mx',4096)/max(im.shape[:2]));im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else im;H,W=im.shape[:2];w=1400 if W>=H else int(1400*W/H);h=int(round(H*w/W));kl=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    if P.get('los'):
        L=cv2.cvtColor(kl,cv2.COLOR_BGR2LAB).astype(np.float32);b=max(5,w//110);r=np.zeros((h,w),bool);r[:b]=r[-b:]=r[:, :b]=r[:, -b:]=True;bg=np.median(L[r],0) if 'bg' not in P else np.array(P['bg'],np.float32);d=np.linalg.norm((L-bg)*[1,1.4,1.4],axis=2);m=(cv2.GaussianBlur(d,(0,0),2)>P['los']).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((P.get('open',21),)*2,np.uint8));nl,lab,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lab,[i for i in range(1,nl) if st[i,4]>h*w*.02]).astype(np.uint8);q=np.pad(m,1);ff=q.copy();cv2.floodFill(ff,None,(0,0),2);m=(ff[1:-1,1:-1]!=2).astype(np.uint8)
    else:
        m=np.ones((h,w),np.uint8);rg=np.random.default_rng(len(n));g=lambda L_:np.interp(np.arange(L_),np.linspace(0,L_,60),rg.uniform(0,1,60))*3+np.interp(np.arange(L_),np.linspace(0,L_,260),rg.uniform(0,1,260))*1.6
        for i,v in enumerate(g(w)):m[:int(v)+1,i]=0
        for i,v in enumerate(g(w)):m[h-int(v)-1:,i]=0
        for i,v in enumerate(g(h)):m[i,:int(v)+1]=0
        for i,v in enumerate(g(h)):m[i,w-int(v)-1:]=0
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),.9);ys,xs=np.where(m>0);bx=[xs.min()/w,ys.min()/h,(xs.max()+1)/w,(ys.max()+1)/h];X0,Y0,X1,Y1=[int(round(v)) for v in (bx[0]*W,bx[1]*H,bx[2]*W,bx[3]*H)];im=im[Y0:Y1,X0:X1];a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];H,W=im.shape[:2]
    if P.get('licht'):im=np.clip(255*(im.astype(np.float32)/255)**P['licht'],0,255).astype(np.uint8)
    cv2.imwrite(F+'tex/%s.jpg'%n,im,[1,92]);cv2.imwrite(F+'tex/%s_a.png'%n,(a*255).astype(np.uint8));json.dump(dict(w=W,h=H),open(F+'tex/%s.json'%n,'w'));q=cv2.resize(im,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA);v=(q*a[...,None]+np.array([60,90,40])*(1-a[...,None])).astype(np.uint8);k=420/v.shape[0];cv2.imwrite(E+'dt/p_%s.jpg'%n,cv2.resize(v,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),[1,88]);print(n,W,H)

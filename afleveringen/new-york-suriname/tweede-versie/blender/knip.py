# knip.py : afbeeldingen klaarmaken voor Blender: gevels losknippen met hun omtrek, bomen en planten los, stroken bosrand, tuin en zand naadloos
import cv2,numpy as np,json
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/hf/');U={}
def snij(m,n):
    """beste snijlijnen tussen n figuren naast elkaar: waar het minste te zien is"""
    w=m.shape[1];k=m.sum(0).astype(float)+1e-6;xs=np.nonzero(m.sum(0)>0)[0];a,b=xs[0],xs[-1];R=[a]
    for j in range(1,n):
        c=a+(b-a)*j/n;r=(b-a)/n*.42;q=np.arange(int(c-r),int(c+r));z=k[q]+.0006*k.max()*np.abs(q-c)/r;R.append(int(q[z.argmin()]))
    return R+[b+1]
def gevels(n):
    i=cv2.imread(D+n+'.png')[...,:3];h,w=i.shape[:2];g=cv2.GaussianBlur(i,(0,0),1.5).astype(int);S=g.max(2)-g.min(2);V=g.min(2);bg=((V>176)&(S<16)).astype(np.uint8);m=np.zeros((h+2,w+2),np.uint8);q=bg*255
    for x in range(0,w,40):
        for y in(0,h-1,h//2):
            if q[y,x]==255:cv2.floodFill(q,m,(x,y),128)
    for y in range(0,h,40):
        for x in(0,w-1,w//4,w//2,3*w//4):
            if q[y,x]==255:cv2.floodFill(q,m,(x,y),128)
    f=(q!=128).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((9,9),np.uint8));f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    for y0,y1 in((0,h//2),(h//2,h)):
        for x in snij(f[y0:y1],4)[1:-1]:f[y0:y1,x-3:x+4]=0
    f[h//2-3:h//2+3]=0;f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((15,15),np.uint8));C,_=cv2.findContours(f,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);C=[c for c in C if cv2.contourArea(c)>.02*w*h];C.sort(key=lambda c:(cv2.boundingRect(c)[1]>h*.4,cv2.boundingRect(c)[0]));R=[]
    for k,c in enumerate(C):
        x,y,b,o=cv2.boundingRect(c);p=cv2.approxPolyDP(c,o*.006,True)[:,0].astype(float);cut=i[y:y+o,x:x+b];cv2.imwrite(D+'%s_%d.jpg'%(n,k),cut,[1,94]);P=[((q[0]-x)/b,1-(q[1]-y)/o) for q in p];R.append(dict(naam='%s_%d.jpg'%(n,k),b=b,h=o,punten=P))
    return R
U['gevels']=gevels('gevels');U['houten']=gevels('houten')
def planten(n,k):
    i=cv2.imread(D+n+'.png',-1);h,w=i.shape[:2];M=(i[...,3]>40).astype(np.uint8);r=M.sum(1);q=np.arange(int(h*.40),int(h*.60));mid=int(q[r[q].argmin()]);R=[];j=0
    for y0,y1 in((0,mid),(mid,h)):
        X=snij(M[y0:y1],k)
        for x0,x1 in zip(X,X[1:]):
            m=M[y0:y1,x0:x1];ys=np.nonzero(m.sum(1)>2)[0];xs=np.nonzero(m.sum(0)>2)[0];c=i[y0+ys[0]:y0+ys[-1]+1,x0+xs[0]:x0+xs[-1]+1].copy();o,b=c.shape[:2]
            al=c[...,3:]/255.;bl=cv2.GaussianBlur(c[...,:3]*al,(0,0),6);ba=cv2.GaussianBlur(al.astype(np.float32),(0,0),6)[...,None];c[...,:3]=np.clip(np.where(al>.6,c[...,:3],bl/np.maximum(ba,1e-3)),0,255);f=min(1.,1300/max(b,o));c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);cv2.imwrite(D+'%s_%d.png'%(n,j),c);R.append(dict(naam='%s_%d.png'%(n,j),b=int(b),h=int(o)));j+=1
    return R
U['bomen']=planten('bomen',3);U['palmen']=planten('palmen',4)
for n in('bosrand','mangrove','riet'):
    i=cv2.imread(D+n+'.png',-1);al=i[...,3:]/255.;bl=cv2.GaussianBlur(i[...,:3]*al,(0,0),6);ba=cv2.GaussianBlur(al.astype(np.float32),(0,0),6)[...,None];i[...,:3]=np.clip(np.where(al>.6,i[...,:3],bl/np.maximum(ba,1e-3)),0,255)
    # links en rechts in elkaar laten overlopen, zodat de strook door kan lopen
    b=360;w=i.shape[1];k=np.linspace(0,1,b)[None,:,None]**.5;k=(k>np.random.default_rng(3).random((i.shape[0]//12+1,b//12+1)).repeat(12,0).repeat(12,1)[:i.shape[0],:b,None]*.5+.25*1).astype(np.float32);k=cv2.GaussianBlur(k,(0,0),3)[...,None];o=i[:,:w-b].copy().astype(np.float32);o[:,:b]=i[:,:b]*k+i[:,w-b:]*(1-k);cv2.imwrite(D+n+'_strook.png',cv2.resize(o.astype(np.uint8),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA));U[n]=dict(b=w-b,h=i.shape[0])
def naadloos(i,b):
    h,w=i.shape[:2];k=np.linspace(0,1,b,dtype=np.float32)[None,:,None];k=k*k*(3-2*k);i=i.astype(np.float32);o=i[:,:w-b].copy();o[:,:b]=i[:,:b]*k+i[:,w-b:]*(1-k);k=k.transpose(1,0,2);p=o[:h-b].copy();p[:b]=o[:b]*k+o[h-b:]*(1-k);return p.astype(np.uint8)
t=cv2.imread(D+'boven_tuin.png')[...,:3];h,w=t.shape[:2];t=t[int(.115*h):int(.985*h),int(.285*w):int(.715*w)];cv2.imwrite(D+'tuin_bed.jpg',cv2.resize(naadloos(t,160),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,93]);b=cv2.imread(D+'boven_bos.png')[...,:3];cv2.imwrite(D+'bos_boven.jpg',cv2.resize(naadloos(b,500),(2048,2048),interpolation=cv2.INTER_AREA),[1,93])
json.dump(U,open(D+'knip.json','w'));print({k:len(v) if isinstance(v,list) else v for k,v in U.items()},[len(g['punten']) for g in U['gevels']+U['houten']],[(g['b'],g['h']) for g in U['gevels']+U['houten']],[(g['b'],g['h']) for g in U['bomen']+U['palmen']])

# vlag1c.py [proef.jpg] : openingsclip 1C. de Engelse vlag op Fort James opnieuw getekend (blauw veld, wit schuin kruis, rood kruis) en het vlaggetje van het schip achter de huizen
# van Nederlands naar Engels (rood met wit hoekje), want de stad is op dat moment nog Engels. alles per beeld gevolgd en even onscherp als de rest
import cv2,numpy as np,sys,subprocess
F='hfclip/1C.mp4';U='hfclip/1C_schoon.mp4';proef=len(sys.argv)>1;c=cv2.VideoCapture(F);n=int(c.get(7));W,H=int(c.get(3)),int(c.get(4));fps=c.get(5);B=[c.read()[1] for _ in range(n)];rg=np.random.default_rng(3)
KK=np.array([0,20,38,60,75,106.])
# grof: vlag op het fort (links,boven,rechts,onder) en rode baan van het scheepsvlaggetje (links,boven,rechts,onder), op zes beelden met het oog opgemeten
A=np.array([(560,149,606,215),(588,165,634,228),(651,204,699,272),(769,263,814,327),(846,302,890,372),(904,331,945,395)],float)
S=np.array([(1819,328,1849,336),(1841,346,1871,353),(1905,389,1935,395),(2042,450,2076,458),(2136,490,2173,498),(2201,521,2243,530)],float)
def baan(T):
    # vloeiend door de zes punten (Catmull-Rom)
    R=np.zeros((n,T.shape[1]))
    for k in range(n):
        i=min(len(KK)-2,max(0,np.searchsorted(KK,k,'right')-1));t=(k-KK[i])/(KK[i+1]-KK[i]);p0,p1,p2,p3=T[max(0,i-1)],T[i],T[i+1],T[min(len(T)-1,i+2)];d1=(p2-p0)/(KK[i+1]-KK[max(0,i-1)])*(KK[i+1]-KK[i]);d2=(p3-p1)/(KK[min(len(KK)-1,i+2)]-KK[i])*(KK[i+1]-KK[i]);R[k]=(2*t**3-3*t**2+1)*p1+(t**3-2*t**2+t)*d1+(-2*t**3+3*t**2)*p2+(t**3-t**2)*d2
    return R
def glad(X,ok):
    R=np.zeros_like(X);k_=np.arange(n)
    for k in range(n):
        g=(np.abs(k_-k)<=5)&ok;kk=k_[g]-k
        for q in range(X.shape[1]):
            v=X[g,q];w=np.ones(len(v))
            for _ in range(3):Z=np.linalg.lstsq(np.stack([np.ones(len(kk)),kk],1)*w[:,None],v*w,rcond=None)[0];w=1/(1+((Z[0]+Z[1]*kk-v)/.8)**2)
            R[k,q]=Z[0]
    return R
PA,PS=baan(A),baan(S);XA,XS=PA.copy(),PS.copy();oa,os_=np.zeros(n,bool),np.zeros(n,bool)
for k in range(n):
    i=B[k].astype(np.int16);x0,y0,x1,y1=[int(v) for v in PA[k]];t=i[y0-14:y1+15,x0-14:x1+10];m=((t.min(2)>158)|((t[...,2]-t[...,1]>45)&(t[...,2]>140))).astype(np.uint8);q,_,st,_c=cv2.connectedComponentsWithStats(m)
    if q>1:
        e=1+int(np.argmax(st[1:,4]))
        if st[e,4]>500:XA[k]=(st[e,0]+x0-14,st[e,1]+y0-14,st[e,0]+st[e,2]+x0-14,st[e,1]+st[e,3]+y0-14);oa[k]=np.abs(XA[k]-PA[k]).max()<9
    x0,y0,x1,y1=[int(v) for v in PS[k]];t=i[y0-12:y1+13,x0-14:x1+15];m=((t[...,2]-t[...,1]>62)&(t[...,2]>120)&(t[...,1]<105)).astype(np.uint8);q,_,st,_c=cv2.connectedComponentsWithStats(m);best=None
    for e in range(1,q):
        if st[e,4]<60 or st[e,2]<18:continue
        b=np.array((st[e,0]+x0-14,st[e,1]+y0-12,st[e,0]+st[e,2]+x0-14,st[e,1]+st[e,3]+y0-12),float);d=np.abs(b-PS[k]).max()
        if best is None or d<best[0]:best=(d,b)
    if best and best[0]<9:XS[k]=best[1];os_[k]=True
print('gevolgd: vlag op %d, scheepsvlag op %d van %d beelden'%(oa.sum(),os_.sum(),n))
def vul(X,P,ok):
    # beelden waar niets gevonden is: afwijking van de grove baan overnemen van de buren
    d=np.stack([np.interp(np.arange(n),np.where(ok)[0],(X-P)[ok,q]) for q in range(4)],1);return P+d
GA=glad(vul(XA,PA,oa),np.ones(n,bool));GS=glad(vul(XS,PS,os_),np.ones(n,bool));sig=np.interp(np.arange(n),KK,[2.5,2.1,1.7,1.35,1.1,.85]);SC=4
BL,WI,RO=np.array([118,62,40],np.float32),np.array([206,216,220],np.float32),np.array([52,44,178],np.float32)
def union(u,v,breed):
    # u 0..1 vanaf de stok, v 0..1 van boven; maten in vlaghoogtes, breedte van het doek is 1,5 maal de hoogte
    x=(u-.5)*1.5;y=v-.5;o=np.empty(u.shape+(3,),np.float32);o[:]=BL;L=np.hypot(1.5,1);d1=np.abs(x*1-y*1.5)/L;d2=np.abs(x*1+y*1.5)/L;o[(d1<.066)|(d2<.066)]=WI;o[(np.abs(x)<.165)|(np.abs(y)<.165)]=WI;o[(np.abs(x)<.10)|(np.abs(y)<.10)]=RO;return o
def ensign(u,v,_):
    o=np.empty(u.shape+(3,),np.float32);o[:]=RO*.95;kt=(u<.40)&(v<.5);o[kt]=WI;o[kt&((np.abs(u-.20)<.045)|(np.abs(v-.25)<.055))]=RO;return o
def teken(j,k,hoek,maker,s,golf):
    """hoek: (rechtsboven, rechtsonder, linksonder, linksboven); stok rechts"""
    P=np.array(hoek,float);x0,y0=np.floor(P.min(0)-12).astype(int);x1,y1=np.ceil(P.max(0)+12).astype(int);w,h=(x1-x0),(y1-y0);yy,xx=np.mgrid[0:h*SC,0:w*SC].astype(np.float32);xx=(xx+.5)/SC+x0;yy=(yy+.5)/SC+y0
    M=cv2.getPerspectiveTransform(P.astype(np.float32),np.array([(0,0),(0,1),(1,1),(1,0)],np.float32));q=np.stack([xx,yy,np.ones_like(xx)],-1)@M.T;u,v=q[...,0]/q[...,2],q[...,1]/q[...,2]
    fa=2*np.pi*(u*1.15-k/fps*1.05);v2=v+golf*np.sin(fa)*np.clip(u*2.2,0,1);kl=maker(np.clip(u,0,.9999),np.clip(v2,0,.9999),0)*(1+.13*np.cos(fa)*np.clip(u*2.2,0,1))[...,None];a=((u>0)&(u<1)&(v2>0)&(v2<1)).astype(np.float32)
    kl=cv2.GaussianBlur(kl*a[...,None],(0,0),s*SC);a=cv2.GaussianBlur(a,(0,0),s*SC);kl=cv2.resize(kl,(w,h),interpolation=cv2.INTER_AREA);a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)[...,None];t=j[y0:y1,x0:x1].astype(np.float32);t=t*(1-a)+kl+rg.normal(0,1.6,(h,w,1)).astype(np.float32)*a;j[y0:y1,x0:x1]=np.clip(t,0,255).astype(np.uint8)
def schoon(k):
    j=B[k].copy();s=sig[k];xl,yt,xr,yb=GA[k];mg=2+2.2*s
    # oude vlag weg: lucht van links en van rechts naast de stok, rij voor rij
    x0,x1,y0,y1=int(xl-mg),int(xr+1.5),int(yt-mg),int(yb+mg);t=j[y0:y1,x0-9:x1+16].astype(np.float32);L=cv2.blur(np.median(t[:,:7],1)[:,None],(1,7));R=cv2.blur(np.median(t[:,-7:],1)[:,None],(1,7));l=np.linspace(0,1,x1-x0)[None,:,None];v=L*(1-l)+R*l+rg.normal(0,1.5,(y1-y0,x1-x0,1));m=np.zeros(t.shape[:2],np.float32);m[3:-3,9:9+x1-x0-3]=1;m=cv2.GaussianBlur(m,(0,0),1.3)[:,9:9+x1-x0,None];g=j[y0:y1,x0:x1].astype(np.float32);j[y0:y1,x0:x1]=np.clip(g*(1-m)+v*m,0,255).astype(np.uint8)
    d1=np.interp(k,KK,[8,7,8,11,14,12]);d2=np.interp(k,KK,[10,9,12,10,16,10]);e=.6;teken(j,k,((xr+e,yt-e),(xr+e,yb-d2+e),(xl-e,yb+e),(xl-e,yt+d1-e)),union,s,.035)
    a,b,c_,d=GS[k];hh=np.interp(k,KK,[27.5,27.2,27.4,28,30,32]);teken(j,k+9,((c_+1.2,b-1.2),(c_+.4,b+hh+1.2),(a-3.0,b+hh+2.2),(a-1.2,b-.2)),ensign,s*.9,.03);return j
if proef:
    R=[]
    for k in(0,14,25,34,42,52,64,75):
        i=schoon(k);r=[]
        for q in((GA[k][0]+GA[k][2])/2,(GA[k][1]+GA[k][3])/2),((GS[k][0]+GS[k][2])/2,GS[k][1]+12):x,y=int(q[0]),int(q[1]);r.append(cv2.resize(i[y-50:y+50,x-70:x+70],(560,400),interpolation=cv2.INTER_CUBIC))
        R.append(np.hstack(r))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[a:a+2]) for a in(0,2,4,6)]),[1,88]);sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','12','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',U],stdin=subprocess.PIPE)
for k in range(n):p.stdin.write(schoon(k).tobytes())
p.stdin.close();p.wait();print('klaar',n,U)

# vlag7j2.py [proef.jpg] : 7J2, het Engelse vlaggetje op de boeg van het rechterschip met een zichtbaar stokje, zodat het niet los in de lucht hangt
import cv2,numpy as np,sys,subprocess
F='hfclip/7J2.mp4';U='hfclip/7J2_schoon.mp4';proef=len(sys.argv)>1;c=cv2.VideoCapture(F);n=int(c.get(7));W,H=int(c.get(3)),int(c.get(4));fps=c.get(5);B=[c.read()[1] for _ in range(n)];rg=np.random.default_rng(6)
KK=[0,38,76];A=np.array([(1196,826,1213,848,871),(1159.5,850,1175.5,874,900),(1136.4,859,1154,884,917)],float)   # links, boven, rechts, onder, voet van het stokje
P=np.stack([np.polyval(np.polyfit(KK,A[:,q],2),np.arange(n)) for q in range(5)],1);X=[]
for k in range(n):
    x0,y0,x1,y1,_=P[k];a,b=int(x0-9),int(y0-9);t=B[k][b:int(y1+10),a:int(x1+10)].astype(np.int16);m=(t.min(2)>150).astype(np.uint8)
    if m.sum()<40:continue
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));q,_l,st,_c=cv2.connectedComponentsWithStats(m);e=1+int(np.argmax(st[1:,4]));v=np.array((st[e,0]+a,st[e,1]+b,st[e,0]+st[e,2]+a,st[e,1]+st[e,3]+b),float)
    if np.abs(v-P[k,:4]).max()<7:X.append((k,*(v-P[k,:4])))
X=np.array(X);print('gevolgd op',len(X),'van',n)
for q in range(4):
    d=np.interp(np.arange(n),X[:,0],X[:,q+1]);g=np.ones(11)/11;P[:,q]+=np.convolve(np.pad(d,5,'edge'),g,'valid')
P[:,4]+=np.convolve(np.pad(np.interp(np.arange(n),X[:,0],X[:,4]),5,'edge'),np.ones(11)/11,'valid');SC=6;BL,WI,RO=np.array([112,60,40],np.float32),np.array([200,212,218],np.float32),np.array([52,46,176],np.float32)
def schoon(k):
    j=B[k].copy();xl,yt,xr,yb,yv=P[k];s=.75;x0,y0,x1,y1=int(xl-12),int(yt-12),int(xr+14),int(yv+10);w,h=x1-x0,y1-y0;yy,xx=np.mgrid[0:h*SC,0:w*SC].astype(np.float32);xx=(xx+.5)/SC+x0;yy=(yy+.5)/SC+y0
    u=(xr-xx)/(xr-xl+1.);v=(yy-(yt-.6)-1.6*np.clip(u,0,1))/(yb-yt-.4);v2=v+.03*np.sin(2*np.pi*(u*1.1-k/fps*1.2))*np.clip(u*2,0,1);X_=(u-.5)*1.5;Y=v2-.5;L=np.hypot(1.5,1);o=np.empty(u.shape+(3,),np.float32);o[:]=BL
    o[(np.abs(X_-Y*1.5)/L<.075)|(np.abs(X_+Y*1.5)/L<.075)]=WI;o[(np.abs(X_)<.175)|(np.abs(Y)<.175)]=WI;o[(np.abs(X_)<.10)|(np.abs(Y)<.10)]=RO;a=((u>0)&(u<1)&(v2>0)&(v2<1)).astype(np.float32)
    # stokje: van net boven de vlag tot op de boegspriet
    st=((np.abs(xx-(xr+.9))<1.15)&(yy>yt-3)&(yy<yv+2)).astype(np.float32);sk=np.array([58,72,88],np.float32)
    kl=o*a[...,None];kl=kl*(1-st[...,None])+sk*st[...,None];a=np.maximum(a,st);kl=cv2.resize(cv2.GaussianBlur(kl,(0,0),s*SC),(w,h),interpolation=cv2.INTER_AREA);a=cv2.resize(cv2.GaussianBlur(a,(0,0),s*SC),(w,h),interpolation=cv2.INTER_AREA)[...,None]
    t=j[y0:y1,x0:x1].astype(np.float32)
    # oude vlag weg: rivier van links ernaast
    z0,z1,w0,w1=int(yt-3)-y0,int(yb+4)-y0,int(xl-3)-x0,int(xr+3)-x0;t[z0:z1,w0:w1]=cv2.blur(np.median(t[z0:z1,w0-6:w0-1],1)[:,None],(1,7))+rg.normal(0,1.5,(z1-z0,w1-w0,1))
    j[y0:y1,x0:x1]=np.clip(t*(1-a)+kl,0,255).astype(np.uint8);return j
if proef:
    R=[]
    for k in(0,15,30,45,60,76):
        x,y=int(P[k][2]),int(P[k][3]);R.append(cv2.resize(schoon(k)[y-60:y+60,x-90:x+90],(720,480),interpolation=cv2.INTER_CUBIC))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),[1,90]);sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','12','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',U],stdin=subprocess.PIPE)
for k in range(n):p.stdin.write(schoon(k).tobytes())
p.stdin.close();p.wait();print('klaar',n,U)

# vlagweg.py [proef.jpg] : haalt in het bewegende proefshot 4M de vlaggetjes van het voorste schip weg die daar niet horen (toppen van voor- en achtermast)
# en maakt het voorzeil heel waar een vlaggetje doorheen stak. alles wordt per beeld gevolgd, de baan is een vloeiende kromme
import cv2,numpy as np,sys,subprocess
F='hfclip/4M.mp4';U='hfclip/4M_schoon.mp4';proef=len(sys.argv)>1
O={'achter':[(1134,846,34,24),(896,848,38,24),(632,838,42,28)],'voor':[(1284,800,34,24),(1110,800,36,26),(914,792,44,30)],'kruis':[(1282,880,18,16),(1108,882,20,20),(912,882,24,20)]}
c=cv2.VideoCapture(F);n=int(c.get(7));W,H=int(c.get(3)),int(c.get(4));fps=c.get(5);rg=np.random.default_rng(4);B=[c.read()[1] for _ in range(n)]
def rood(i):
    b,g,r=[i[...,q].astype(np.int16) for q in range(3)];return ((r>118)&(r-g>62)&(r-b>48)).astype(np.uint8)
kwad=lambda a,b,d,k:(lambda t:a*(1-t)*(1-2*t)+b*4*t*(1-t)+d*t*(2*t-1))(k/(n-1));P={}
for o,(a,b,d) in O.items():
    X=[]
    for k in range(n):
        x,y,w,h=[kwad(a[q],b[q],d[q],k) for q in range(4)];X0,Y0=int(x-14),int(y-14);t=rood(B[k][Y0:Y0+int(h)+28,X0:X0+int(w)+28]);q,_l,st,_c=cv2.connectedComponentsWithStats(cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)));best=None
        for e in range(1,q):
            if st[e,4]<30:continue
            s=abs(st[e,0]+X0-x)+abs(st[e,1]+Y0-y)+.5*abs(st[e,2]-w)+.5*abs(st[e,3]-h)
            if best is None or s<best[0]:best=(s,st[e,0]+X0,st[e,1]+Y0,st[e,2],st[e,3])
        if best and best[0]<16:X.append((k,)+best[1:])
    X=np.array(X,float);R=np.zeros((n,4));r=np.zeros(1)
    for q in range(4):
        for k in range(n):
            g=np.abs(X[:,0]-k)<=6;kk,v=X[g,0]-k,X[g,q+1];w=np.ones(len(v))
            for _ in range(3):
                A=np.stack([np.ones_like(kk),kk],1)*w[:,None];z=np.linalg.lstsq(A,v*w,rcond=None)[0];r=np.abs(z[0]+z[1]*kk-v);w=1/(1+(r/.8)**2)
            R[k,q]=z[0]
    P[o]=R;print(o,'gevonden op',len(X),'van',n,'beelden, afwijking %.2f px'%np.median(r))
# het stuk zeil: linkerhelft van het voorzeil op beeld 62, gespiegeld om de mast en scheef gezet langs de ra. maat 4x
K=62;ax,ay,aw,_=P['kruis'][K];i=B[K].astype(np.float32);xm=ax-1.5;g=4;bw,bh=44,40;yy,xx=np.mgrid[0:bh*g,0:bw*g].astype(np.float32)/g
u=xx;bron_x=xm-3.2-np.where(u>23.5,np.maximum(47-u,2),u);bron_y=ay-8.0+yy-.155*u+0.;T=cv2.remap(i,bron_x.astype(np.float32),bron_y.astype(np.float32),cv2.INTER_CUBIC)
# T(u,v): u = afstand tot de mast, v = hoogte onder de ra (0 = ra); de ra zakt naar rechts 0,17 per pixel
def zeil(j,k):
    x,y,w,h=P['kruis'][k];s=w/aw;m0=x-1.5*s;X0,Y0,X1,Y1=int(m0-8),int(y-26*s),int(m0+56*s),int(y+44*s);t=j[Y0:Y1,X0:X1].astype(np.float32);yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);u=(xx-m0)/s-1.1;ra=y+(-4.6+.17*u)*s;v=(yy-ra)/s
    z=cv2.remap(T,((u+0)*g).astype(np.float32),((v+4.5)*g).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # boven de ra: zee van iets hoger; onder de ra: zeil
    hoog=cv2.remap(j.astype(np.float32),xx,(yy-11*s).astype(np.float32),cv2.INTER_LINEAR);sm=lambda e:np.clip(e,0,1)
    a=sm(u+.6)*sm((35.5-u)*.35)*sm(v+.8)*sm((32.5-v)*.25);b=sm((u-12)*.5)*sm((41-u)*.5)*sm(-v-.8)*sm((v+9)*.6)
    t=t*(1-b[...,None])+hoog*b[...,None];t=t*(1-a[...,None])+z*a[...,None];lijn=np.exp(-(v/.75)**2)*sm(u+.6)*sm((40-u)*.5)*.75;t=t*(1-lijn[...,None])+np.array([38,52,74],np.float32)*lijn[...,None];t+=rg.normal(0,1.4,t.shape[:2])[...,None]*np.maximum(a,b)[...,None]
    j[Y0:Y1,X0:X1]=np.clip(t,0,255).astype(np.uint8)
def schoon(k):
    j=B[k].copy()
    for o in('achter','voor'):
        x,y,w,h=P[o][k];x0,y0,x1,y1=int(x-6),int(y-6),int(x+w+6),int(y+h+6);X0,Y0,X1,Y1=x0-26,y0-26,x1+26,y1+26;t=j[Y0:Y1,X0:X1].copy();m=np.zeros(t.shape[:2],np.uint8);m[y0-Y0:y1-Y0,x0-X0:x1-X0]=255
        tf=t.astype(np.float32);v=tf.copy();xa,xb,ya,yb=x0-X0,x1-X0,y0-Y0,y1-Y0;lin=np.linspace(0,1,xb-xa)[:,None]
        zk=(tf[...,2]>tf[...,0]+4)&(tf[...,2]-tf[...,1]<42)&(tf[...,2]>88);zeilrij=cv2.blur(zk[ya:yb,xb-1:xb+10].mean(1).astype(np.float32)[:,None],(1,7))[:,0]>.03
        L=cv2.blur(np.median(tf[ya:yb,xa-8:xa-1],1)[:,None],(1,5)).reshape(-1,3);Rr=cv2.blur(np.median(tf[ya:yb,xb+1:xb+8],1)[:,None],(1,5)).reshape(-1,3);Rr[zeilrij]=L[zeilrij]
        v[ya:yb,xa:xb]=L[:,None]*(1-lin)[None]+Rr[:,None]*lin[None];v+=rg.normal(0,1.5,v.shape[:2])[...,None]
        if o=='achter' and zeilrij.any():
            for e in np.where(zeilrij)[0]:
                q=xb-1
                while q>xa and zk[ya+e,q]:q-=1
                m[ya+e,q+1:]=0
        z=cv2.GaussianBlur(m,(0,0),1.1).astype(np.float32)[...,None]/255;j[Y0:Y1,X0:X1]=np.clip(tf*(1-z)+v*z,0,255).astype(np.uint8)
    zeil(j,k);return j
if proef:
    R=[]
    for k in(0,12,24,36,50):
        i=schoon(k);r=[]
        for o in('achter','kruis'):
            x,y=int(P[o][k][0]+16),int(P[o][k][1]+(12 if o=='achter' else 6));d=(75,45) if o=='achter' else(75,45);r.append(cv2.resize(i[y-d[1]:y+d[1],x-d[0]:x+d[0]],(600,360),interpolation=cv2.INTER_CUBIC))
        x,y=int(P['kruis'][k][0]+16),int(P['kruis'][k][1]+6);r.append(cv2.resize(B[k][y-45:y+45,x-75:x+75],(600,360),interpolation=cv2.INTER_CUBIC));R.append(np.hstack(r))
    cv2.imwrite(sys.argv[1],np.vstack(R),[1,91]);sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','12','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',U],stdin=subprocess.PIPE)
for k in range(n):p.stdin.write(schoon(k).tobytes())
p.stdin.close();p.wait();print('klaar',n,U)

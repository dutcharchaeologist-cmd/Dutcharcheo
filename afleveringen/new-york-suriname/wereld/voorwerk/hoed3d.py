# hoed3d.py : maakt van de museumfoto van de hoed (Rijksmuseum) een echt rond voorwerp met twee lagen: de bol (omwentelingslichaam) en de rand (een plat vlak).
# de foto zelf verandert niet. alleen het stuk rand dat op de foto achter de bol schuilgaat krijgt vilt in de kleur van de rand ernaast
import cv2,numpy as np,json,os,sys
D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
P=cv2.imread(D+'tex/v_hoed.jpg').astype(np.float32);A=cv2.imread(D+'tex/v_hoed_a.png',0);h,w=A.shape;K=h/w
# de slagschaduw van de fotostudio en restjes lichte achtergrond horen niet bij de hoed: van buiten naar binnen weg
_y,_x=np.mgrid[0:h,0:w].astype(np.float32);gr=cv2.GaussianBlur(P,(0,0),2.2).mean(2);cx_,cy_=.51*w,.70*h;Q=np.arange(-.10,2.95,.0011);rr=np.full(len(Q),np.nan)
for i,q in enumerate(Q):
    dx_,dy_=np.cos(q),np.sin(q)*.62;R_=np.arange(int(.30*w),int(.56*w));xs=(cx_+dx_*R_).astype(int);ys=(cy_+dy_*R_).astype(int);ok=(xs>=0)&(xs<w)&(ys>=0)&(ys<h);xs,ys=xs[ok],ys[ok];bin_=np.flatnonzero(A[ys,xs]>127)
    if len(bin_)<40:continue
    e_=bin_[-1];g_=gr[ys,xs];k_=e_
    while k_>e_-110 and (g_[k_]<62 or g_[k_]>125):k_-=1
    if e_-k_<106 and g_[max(0,k_-14):k_].mean()>66:rr[i]=R_[k_]                      # hier eindigt de bruine voering
from scipy.ndimage import median_filter
ok=~np.isnan(rr);rr=np.interp(Q,Q[ok],rr[ok]);rr=median_filter(rr,241,mode='nearest');rr=cv2.GaussianBlur(rr.astype(np.float32)[:,None],(1,181),40)[:,0]
hk=np.arctan2((_y-cy_)/.62,_x-cx_);hk=np.where(hk<-np.pi/2,hk+2*np.pi,hk);rd=np.hypot(_x-cx_,(_y-cy_)/.62);grens=np.interp(hk,Q,rr)+3;zacht=np.clip(grens-rd,0,1)*255
kwast=((_x>.192*w)&(_x<.236*w)&(_y>.85*h)&(_y<.955*h))|((_x>.586*w)&(_x<.6245*w)&(_y>.85*h));kwast&=(P.max(2)-P.min(2)>15)|(gr<95)
print('hoeken met voering',int(ok.sum()),'van',len(Q));A=np.where((hk>=Q[0])&(hk<=Q[-1])&(~kwast),np.minimum(A,zacht),A).astype(np.uint8)
A[int(.952*h):,int(.6215*w):int(.70*w)]=0                                              # restje lichte achtergrond naast de kwast
l_,m_,s_,_=cv2.connectedComponentsWithStats((A>60).astype(np.uint8));A=np.where(m_==1+np.argmax(s_[1:,4]),A,0).astype(np.uint8)
J=json.load(open(D+'tex/v_hoed.json'));gx,gy=200,134;v0=(J['onder']+J['boven'])/2
# ellips van de buitenrand -> hoek waaronder de foto is genomen
m=(A>127).astype(np.uint8);c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(c,key=len)[:,0,:].astype(np.float32);u,v=c[:,0]/w,c[:,1]/h
E=cv2.fitEllipse(c[((v>.49)&(u<.285))|((v>.50)&(u>.77)&(u<.85))|((v>.8)&(u>.12)&(u<.20))]);ex,ey=E[0][0]/w,E[0][1]/h;ra=max(E[1])/2/w;rb=min(E[1])/2/w;el=float(np.arcsin(rb/ra))
print('foto genomen onder %.1f graden, straal rand %.3f'%(np.degrees(el),ra))
# omtrek van de bol per rij: boven de rand uit de uitsnede, daaronder recht door naar het koord
cu,cv_,cr=.5235,.612,.2300;rij=np.arange(h);L=np.full(h,np.nan);R=np.full(h,np.nan)
for i in range(int(.052*h),int(.492*h)):
    x=np.flatnonzero(A[i]>127)
    if len(x)>20:L[i],R[i]=x[0]/w,x[-1]/w
g=~np.isnan(L);i0=np.flatnonzero(g)[0];i1=np.flatnonzero(g)[-1]
def lijn(q,eind):
    q=np.interp(rij,np.append(rij[g],cv_*h),np.append(q[g],eind));return cv2.GaussianBlur(q.astype(np.float32)[:,None],(1,0) if 0 else (1,31),6)[:,0]
L2,R2=lijn(L,cu-cr+.004),lijn(R,cu+cr-.004);L2[:i0+40]=np.where(np.isnan(L[:i0+40]),L2[:i0+40],L[:i0+40]);R2[:i0+40]=np.where(np.isnan(R[:i0+40]),R2[:i0+40],R[:i0+40])
W=(R2-L2)/2;M=(R2+L2)/2
se,ce=np.sin(el),np.cos(el);yy=lambda v:(v0-v)*K                                   # hoogte in de foto, in hoedbreedtes
yc=yy(cv_);T=(yy(.150)-yc)/ce                                                        # hoogte van de bol langs de as
t_r=(yy(rij/h)-yc)/ce;o=np.argsort(t_r);t_s,W_s,M_s=t_r[o],W[o],M[o]
def straal(t):
    r=np.interp(t,t_s,W_s);k=np.clip((t-T*.80)/(T*.205),0,1);return r*(1-k**3.2)**(1/2.2)
U,V=np.meshgrid(np.arange(gx+1)/gx,np.arange(gy+1)/gy);X=U-.5;Y=yy(V)
rand=-(Y-yy(ey))/np.tan(el)                                                          # diepte van het vlak van de rand (0 = midden van de hoed)
zc=-(yc-yy(ey))/np.tan(el);dx=U-np.interp(V.ravel()*h,rij,M).reshape(V.shape)
# van voor naar achter langs elke kijklijn: het eerste punt binnen de bol
bol=np.full_like(X,np.nan);dy=Y-yc
for q in np.linspace(.42,-.42,1700):
    t=dy*ce+q*se;ax=q*ce-dy*se;in_=(t>=0)&(t<=T*1.004)&(dx*dx+ax*ax<straal(np.clip(t,0,T*1.004))**2);bol=np.where(np.isnan(bol)&in_,zc+q,bol)
raak=(~np.isnan(bol)).astype(np.float32);bol=np.nan_to_num(bol)
for _ in range(90):                                                                  # buiten de omtrek: doorlopen met de diepte van de rand van de bol
    a_=cv2.blur(bol*raak,(3,3));b_=cv2.blur(raak,(3,3));nw=(raak==0)&(b_>0);bol=np.where(nw,a_/np.maximum(b_,1e-6),bol);raak=np.maximum(raak,nw)
glad=cv2.GaussianBlur(bol,(0,0),2.0);bol=np.where(V<.70,glad,bol);bol=cv2.GaussianBlur(bol,(0,0),1.0);bol=np.where(V>.60,np.maximum(bol,rand),bol)
lo=min(rand[(V>.45)&(V<.98)].min(),bol.min());hi=max(rand[V<.98].max(),bol[V<.75].max())
for n,z in(('bol',bol),('rand',rand)):((z-lo)/(hi-lo)).astype(np.float32).tofile(D+'bin_/v_hoed_%s.bin'%n)
# maskers: bol met koord, en de rand met het verborgen stuk erbij
yp,xp=np.mgrid[0:h,0:w].astype(np.float32);uu,vv=xp/w,yp/h
voet=((uu-cu)/cr)**2+(((vv-cv_)*K)/(cr*se+.004))**2<1;B=((vv<cv_)&(uu>L2[:,None])&(uu<R2[:,None]))|voet;B=(B&(A>40)).astype(np.uint8)
koord=np.where(yp>(cv_+.02)*h,cv2.erode(B,np.ones((25,25),np.uint8)),cv2.dilate(B,np.ones((15,15),np.uint8))).astype(np.uint8);ab=np.minimum(cv2.GaussianBlur(B*255,(0,0),1.6),A);cv2.imwrite(D+'tex/v_hoed_bol_a.png',ab)
th=np.arange(0,2*np.pi,.002);a_=np.radians(E[2]-90 if E[1][0]<E[1][1] else E[2]);px=ex*w+ra*w*np.cos(th)*np.cos(a_)-rb*w*np.sin(th)*np.sin(a_);py=ey*h+ra*w*np.cos(th)*np.sin(a_)+rb*w*np.sin(th)*np.cos(a_)
s=np.sin(th+0)*np.cos(a_)<0;o=np.argsort(px[s]);boog=np.interp(np.arange(w),px[s][o],py[s][o])
kant=lambda u_:np.flatnonzero(A[:,int(u_*w)]>127)[0];x1,x2=.283,.772;d1,d2=kant(x1)-boog[int(x1*w)],kant(x2)-boog[int(x2*w)];boog=boog+np.interp(np.arange(w)/w,[x1,x2],[d1,d2]);print('aansluiting links en rechts (beeldpunten)',round(d1,1),round(d2,1))
verb=(yp>boog[None,:])&(yp<.76*h)&(uu>x1)&(uu<x2)&((koord>0)|(yp<.6*h));ar=np.where(koord>0,0,A);ar=np.where((uu>x1)&(uu<x2)&(vv<.6),0,ar);ar=np.maximum(ar,verb*255).astype(np.uint8)
cv2.imwrite(D+'tex/v_hoed_rand_a.png',np.where((A<60)&(~verb),0,cv2.GaussianBlur(ar,(0,0),1.1)))
# vilt voor het verborgen stuk: kleur vloeiend van de rand links naar de rand rechts, met de korrel van het echte vilt
q=.25;s_=lambda z,i=cv2.INTER_AREA:cv2.resize(z,None,fx=q,fy=q,interpolation=i);geld=((A>250)&(koord==0)&(~((uu>x1-.004)&(uu<x2+.004)&(vv<.6)))&(vv<.74)).astype(np.float32);p=s_(P);g_=(s_(geld)>.99).astype(np.float32);v_=np.zeros_like(p);n=np.zeros(g_.shape,np.float32)
for sg in(6,14,30,60,110):
    a=cv2.GaussianBlur(p*g_[...,None],(0,0),sg);b=cv2.GaussianBlur(g_,(0,0),sg);k=np.clip(b/.05,0,1)*(1-n);v_+=np.where(b[...,None]>1e-4,a/np.maximum(b,1e-4)[...,None],0)*k[...,None];n+=k
v_=cv2.GaussianBlur(v_/np.maximum(n,1e-3)[...,None],(0,0),5);vul=cv2.resize(v_,(w,h),interpolation=cv2.INTER_CUBIC);st=P[int(.66*h):int(.76*h),int(.12*w):int(.24*w)];st=st-cv2.GaussianBlur(st,(0,0),14);st=np.vstack([st,st[::-1]]);st=np.hstack([st,st[:,::-1]]);st=np.tile(st,(h//st.shape[0]+1,w//st.shape[1]+1,1))[:h,:w]
kk=cv2.GaussianBlur((verb|(koord>0)).astype(np.float32),(0,0),4);kk=np.where((A>250)&(~verb)&(koord==0),0,kk)[...,None];uit=P*(1-kk)+(vul+st)*kk;uit=np.where(((A<250)&(~verb))[...,None]&(vv<.6)[...,None]&((uu>.2)&(uu<.84))[...,None],vul,uit)
cv2.imwrite(D+'tex/v_hoed_rand.jpg',uit.clip(0,255).astype(np.uint8),[1,94])
J.update(gx=gx,gy=gy,lagen=[['bol','v_hoed.jpg'],['rand','v_hoed_rand.jpg']],leun=round(el,4),E=1000,dikte=round(float(hi-lo),4),midden=[round(ex-.5,4),round(yy(ey),4),round(-lo/(hi-lo),5)]);json.dump(J,open(D+'tex/v_hoed.json','w'));print(J)
cv2.imwrite(D+'kijk_c.jpg',np.vstack([cv2.resize(np.where(cv2.imread(D+'tex/v_hoed_rand_a.png',0)[...,None]>127,uit,(60,140,60)).astype(np.uint8),(1500,1005)),cv2.resize(np.where(ab[...,None]>127,P,(60,140,60)).astype(np.uint8),(1500,1005))]),[1,90])

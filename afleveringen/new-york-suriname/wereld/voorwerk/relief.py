# relief.py NAAM : maakt van een echt schilderij drie lagen met echte diepte (lucht, land/water, losse voorwerpen) voor de film
# de kleuren van het schilderij blijven zoals ze zijn; alleen achter losse voorwerpen wordt de achtergrond aangevuld
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,cv2,numpy as np,json,os
cv2.setNumThreads(2);sys.path.insert(0,WERK+'ny/echt');from diep import diepte
E=WERK+'ny/echt/';F=WERK+'ny/film/'
def _c(k):
    import glob
    d=json.load(open(E+k+'.json'))
    for q in sorted(glob.glob(E+'conf/'+k+'_*.json')):d.update(json.load(open(q)))
    return d
P=_c('relief')[sys.argv[1]];n=sys.argv[1]
im=cv2.imread(E+P['bron']);x0,y0,x1,y1=P.get('uit',[0,0,im.shape[1],im.shape[0]]);im=im[y0:y1,x0:x1];H0,W0=im.shape[:2]
if P.get('vouw'): # een vouw in het papier: alleen de helderheid gladstrijken
    a,b=P['vouw'];g=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);L=g[...,0];m=cv2.GaussianBlur(L,(0,0),3);z=cv2.blur(m,(max(3,int((b-a)*1.6)|1),1));w=np.zeros(W0,np.float32);w[a:b]=1;w=cv2.GaussianBlur(w[None],(0,0),(b-a)*.12)[0];L+=np.clip(z-m,-60,60)*w[None]*.8;im=cv2.cvtColor(np.clip(g,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
W=min(4096,W0);H=int(round(H0*W/W0));im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA) if W!=W0 else im
c=E+'dt/'+n+'_d.npy'
if not os.path.exists(c):
    q=int(.11*min(H,W));z_=cv2.copyMakeBorder(im,q,q,q,q,cv2.BORDER_REFLECT_101);u_=diepte(z_,P.get('k',700));fy,fx=u_.shape[0]/z_.shape[0],u_.shape[1]/z_.shape[1];np.save(c,u_[int(q*fy):int((q+H)*fy),int(q*fx):int((q+W)*fx)])
d=np.load(c);w=1280;h=int(round(H*w/W));kl=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);d=cv2.resize(d,(w,h),interpolation=cv2.INTER_LINEAR);lo,hi=np.percentile(d,1),np.percentile(d,99.7);d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32)
def snel(x,sg): # grote vervaging op een kleiner beeld: zelfde uitkomst, veel minder werk
    if sg<5:return cv2.GaussianBlur(x,(0,0),sg)
    f=max(2,int(sg/3));H_,W_=x.shape[:2];q=cv2.resize(x,(max(8,W_//f),max(8,H_//f)),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(q,(0,0),sg/f),(W_,H_),interpolation=cv2.INTER_LINEAR)
def gf(I,p,r,e): # geleid filter: masker volgt de randen van het schilderij
    b=lambda x:cv2.boxFilter(x,-1,(2*r+1,2*r+1));mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);return b(a)*I+b(mp-a*mi)
Y=cv2.cvtColor(kl,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);yn=yy/h
# lucht: ver weg en boven de kim
k0=P['kim'];lucht=((d<P.get('ld',.035))&(yn<k0)).astype(np.uint8);nl,lab,st,_=cv2.connectedComponentsWithStats(lucht);top=np.unique(lab[2]);lucht=np.isin(lab,[t for t in top if t>0]).astype(np.uint8);lucht=cv2.morphologyEx(lucht,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
if 'lucht_y' in P:lucht[yn<P['lucht_y']]=1
if 'land_y' in P:lucht[yn>P['land_y']]=0
ln=1-lucht;nl,lab,st,_=cv2.connectedComponentsWithStats(ln.astype(np.uint8));lucht=(~np.isin(lab,[q for q in np.unique(lab[-1]) if q>0])).astype(np.uint8)
# losse voorwerpen: duidelijk dichterbij dan wat er vlak naast ligt
K=P.get('voorwerp',90);kn=cv2.getStructuringElement(cv2.MORPH_RECT,(K,3));ach=cv2.GaussianBlur(cv2.morphologyEx(d,cv2.MORPH_OPEN,kn),(0,0),3);vw=(((d-ach)>P.get('drempel',.035))&(d>.05)).astype(np.uint8)
if 'alleen' in P:
    z=np.zeros_like(vw)
    for q in P['alleen']:cv2.fillPoly(z,[np.int32(np.array(q)*[w,h])],1)
    vw&=z
for q in P.get('extra',[]):cv2.fillPoly(vw,[np.int32(np.array(q)*[w,h])],1)
for q in P.get('weg',[]):cv2.fillPoly(vw,[np.int32(np.array(q)*[w,h])],0)
vw=cv2.morphologyEx(vw,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));nl,lab,st,_=cv2.connectedComponentsWithStats(vw);vw=np.isin(lab,[i for i in range(1,nl) if st[i,4]>P.get('min',60)]).astype(np.uint8)
SO=P.get('soort')
if SO=='portret': # de persoon los van de achtergrond, op diepte
    lucht[:]=0;vw=(cv2.GaussianBlur(d,(0,0),1.5)>P.get('ld',.42)).astype(np.uint8);vw=cv2.morphologyEx(vw,cv2.MORPH_OPEN,np.ones((7,7),np.uint8));nl,lab,st,_=cv2.connectedComponentsWithStats(vw);vw=np.isin(lab,[i for i in range(1,nl) if st[i,4]>h*w*.02]).astype(np.uint8);nl,lab,st,_=cv2.connectedComponentsWithStats(1-vw);vw[np.isin(lab,[i for i in range(1,nl) if st[i,4]<h*w*.004])]=1
elif SO=='zee': # schepen los van het water: alles wat boven het watervlak uitsteekt
    ry=np.arange(h)/h;bs=np.percentile(d,P.get('pc',22),axis=1);ok=ry>k0+.03;co=np.polyfit(ry[ok],bs[ok],2);vlak_=np.where(ry>k0,np.polyval(co,ry),0)[:,None];vlak_=np.maximum(vlak_,0);lu=((d<P.get('ld',.09))&(yn<k0)).astype(np.uint8);lu=cv2.morphologyEx(lu,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));nl,lab,st,_=cv2.connectedComponentsWithStats(1-lu);lucht=((yn<k0)&~np.isin(lab,[i for i in range(1,nl) if st[i,4]>h*w*.0006 and st[i,1]+st[i,3]>h*(k0-.05)])).astype(np.uint8);vw=(((yn<k0)&(lucht==0))|((yn>=k0)&(d>vlak_+P.get('drempel',.05)))).astype(np.uint8);vw=cv2.morphologyEx(vw,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));nl,lab,st,_=cv2.connectedComponentsWithStats(vw);vw=np.isin(lab,[i for i in range(1,nl) if st[i,4]>P.get('min',90)]).astype(np.uint8);d=np.where((yn>=k0)&(vw==0),vlak_,d).astype(np.float32);P['voet']=k0
elif SO=='doek':lucht[:]=0;vw[:]=0;d=cv2.GaussianBlur(d,(0,0),3)
elif 'alleen' not in P and 'extra' not in P:vw[:]=0
land=1-lucht;land[vw>0]=1 if SO=='portret' else np.where(yn[vw>0]<P.get('voet',k0),0,1)
# randen precies uitsnijden op vol formaat: elke rand is een mengsel van de kleur links en rechts ervan
s=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def piramide(I,m,S,G):
    som=np.zeros(I.shape,np.float32);g=np.zeros(m.shape,np.float32)
    for sg,f in zip(S,G):som+=f*snel(I*m[...,None],sg);g+=f*snel(m,sg)
    return som/np.maximum(g,1e-14)[...,None]
Wm=min(2400,W);Hm=int(round(H*Wm/W));I=cv2.resize(im,(Wm,Hm),interpolation=cv2.INTER_AREA).astype(np.float32);z=Wm/w
def snij(m,band):
    M=cv2.resize(m.astype(np.float32),(Wm,Hm),interpolation=cv2.INTER_LINEAR);M=(M>.5).astype(np.uint8);k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*band+1,2*band+1));bi,bu=cv2.erode(M,k),1-cv2.dilate(M,k);zone=(bi==0)&(bu==0)
    Fk=piramide(I,bi.astype(np.float32),(4,12,40),(1.,.01,1e-4));Bk=piramide(I,bu.astype(np.float32),(4,12,40),(1.,.01,1e-4));d_=Fk-Bk;n2=(d_**2).sum(2);al=((I-Bk)*d_).sum(2)/np.maximum(n2,1.);al=np.clip((al-.12)/.76,0,1);zeker=s(n2,120.,700.);zacht=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.6);al=al*zeker+zacht*(1-zeker);return np.where(zone,al,M).astype(np.float32),Fk,zone
aLg,FL,zL=snij(land,P.get('band_l',9));aOg,FO,zO=snij(vw,P.get('band_o',6));aLg=cv2.GaussianBlur(aLg,(0,0),.6);aOg=cv2.GaussianBlur(aOg,(0,0),.6)
if SO=='doek':aLg[:]=1
aL=cv2.resize(aLg,(w,h),interpolation=cv2.INTER_AREA);aO=cv2.resize(aOg,(w,h),interpolation=cv2.INTER_AREA)
# randkleuren van de laag zelf gebruiken, zodat er geen lichte zoom om een boot of boom ligt
def rand_schoon(C,al,F_,zo):
    q=np.clip(1-al,0,1)[...,None]*zo[...,None];return C*(1-q)+F_*q
CL=rand_schoon(I,aLg,FL,zL&(aLg>.02));CO=rand_schoon(I,aOg,FO,zO&(aOg>.02))
# aanvullen achter de voorwerpen (alleen uit land en water ernaast) en achter de skyline (alleen uit lucht)
dik=cv2.dilate((aO>.02).astype(np.uint8),np.ones((P.get('rand',13),)*2,np.uint8));K_=kl.astype(np.float32);ml=((aL>.9)&(dik==0)).astype(np.float32);vf=piramide(K_,ml,(4,10,26,80,260),(1.,.03,8e-4,1e-5,1e-8));rg=np.random.default_rng(1);kor=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=5,sigmaY=.8);kor/=kor.std();vol=np.where(dik[...,None]>0,vf*(1+.022*kor[...,None]),K_)
vs=cv2.dilate(((aL>.02)|(aO>.02)).astype(np.uint8),np.ones((9,9),np.uint8));lv=np.where(vs[...,None]>0,piramide(K_,(vs==0).astype(np.float32),(4,10,26,80,260),(1.,.03,8e-4,1e-5,1e-8)),K_);vol=np.clip(vol,0,255).astype(np.uint8);lv=np.clip(lv,0,255).astype(np.uint8)
# diepte per laag, glad en zonder sprongen binnen de laag
mL=((aL>.6)&(aO<.05)).astype(np.float32)
def vul(z,m):
    a=np.zeros_like(z);b=np.zeros_like(z)
    for sg,f in ((2,1.),(6,.03),(18,.001),(50,3e-5),(140,1e-6)):a+=f*snel(z*m,sg);b+=f*snel(m,sg)
    return a/np.maximum(b,1e-14)
dL=vul(d,mL);dO=vul(np.maximum(d,ach+P.get('naar_voor',.02)),(aO>.75).astype(np.float32))
if 'vlak' in P: # wateroppervlak als echt plat vlak: diepte loopt recht af vanaf de waterlijn
    a,b,va,vb=P['vlak'];t=np.clip((yn-a)/(b-a),0,1);pl=va+(vb-va)*t;m=s(yn,a-.01,a+.03);dL=dL*(1-m)+pl*m
gx,gy=P.get('net',[480,300]);R=lambda z:cv2.resize(cv2.GaussianBlur(z,(0,0),w/gx*.5),(gx+1,gy+1),interpolation=cv2.INTER_LINEAR)
np.concatenate([R(dL).ravel(),R(dO).ravel()]).astype(np.float32).tofile(F+'bin_/r_%s.bin'%n)
wat=np.zeros((h,w),np.float32)
for q in P.get('water',[]):cv2.fillPoly(wat,[np.int32(np.array(q)*[w,h])],1.)
if SO=='zee':wat=((yn>k0+.01)&(land>0)&(vw==0)).astype(np.float32)
wat=cv2.GaussianBlur(wat,(0,0),4)*(1-np.clip(cv2.GaussianBlur(aO,(0,0),2)*1.6,0,1));wap=np.zeros((h,w),np.float32)
for q in P.get('wapper',[]):cv2.fillPoly(wap,[np.int32(np.array(q)*[w,h])],1.)
wap=cv2.GaussianBlur(wap,(0,0),6)
cv2.imwrite(F+'tex/r_%s.jpg'%n,im,[1,93]);g2=lambda q:cv2.resize(q,(Wm,Hm),interpolation=cv2.INTER_LINEAR);cv2.imwrite(F+'tex/r_%s_m.png'%n,np.clip(np.dstack([g2(wat)*255,aOg*255,aLg*255]),0,255).astype(np.uint8));cv2.imwrite(F+'tex/r_%s_o.jpg'%n,np.clip(CO,0,255).astype(np.uint8),[1,93]);cv2.imwrite(F+'tex/r_%s_c.jpg'%n,np.clip(CL,0,255).astype(np.uint8),[1,93]);cv2.imwrite(F+'tex/r_%s_w.png'%n,(wap*255).astype(np.uint8));cv2.imwrite(F+'tex/r_%s_l.jpg'%n,vol,[1,92]);cv2.imwrite(F+'tex/r_%s_s.jpg'%n,lv,[1,92])
json.dump(dict(w=W,h=H,gx=gx,gy=gy,kim=k0),open(F+'tex/r_%s.json'%n,'w'))
v=lambda z:cv2.applyColorMap((np.clip(z,0,1)*255).astype(np.uint8),cv2.COLORMAP_INFERNO)
B=np.vstack([np.hstack([kl,v(d),v(dL)]),np.hstack([vol,lv,v(dO)]),np.hstack([v(aL),v(aO),v(wat)])]);cv2.imwrite(E+'dt/%s_lagen.jpg'%n,cv2.resize(B,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,86]);print(n,W,H,'klaar')

# van de nagetekende kaart (1916) naar een grond voor de maquette: tuinen, straten, velden, plus de plek van elke boom en rots
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import numpy as np,cv2,json
from scipy import ndimage as nd
P=WERK+'ny/echt/plan1916/';F=WERK+'ny/film/tex/'
T=cv2.imread(P+'tuin_ruw.jpg');N=T.shape[0];s=N/1228.;D=json.load(open(F+'stad1660.json'));px=lambda e,n:((e+480)*s,(748-n)*s);W=lambda x,y:(x/s-480,748-y/s)
z=np.load(P+'kaart.npz');mx,my=[cv2.resize(z[k].astype(np.float32),(N,N),interpolation=cv2.INTER_LINEAR) for k in('mx','my')];dek=((mx>62)&(mx<2184)&(my>66)&(my<1596)).astype(np.uint8);dek_=cv2.GaussianBlur(cv2.erode(dek,np.ones((25,25),np.uint8)).astype(np.float32),(0,0),9)
pol=lambda L,m=None:cv2.fillPoly(np.zeros((N,N),np.uint8) if m is None else m,[np.array([px(*q) for q in p],np.int32) for p in L],255)
blok=pol([b['p'] for b in D['blokken']]);blokw=cv2.dilate(blok,np.ones((13,13),np.uint8));fort=cv2.dilate(pol([D['fort']]),np.ones((9,9),np.uint8))
hs=cv2.cvtColor(T,cv2.COLOR_BGR2HSV);b,g,r=[T[...,i].astype(np.int16) for i in range(3)]
# water van de prent (blauwgrijs) voor rotsen; huizen: eigen voetafdruk plus getekende daken
hv=np.zeros((N,N),np.uint8)
for h in D['huizen']:
    e,n,a,w,d=h[:5];c,q=np.cos(a),np.sin(a);R=[(x*c+y*q,-x*q+y*c) for x,y in((-w/2-1,-d/2-1),(w/2+1,-d/2-1),(w/2+1,d/2+1.4),(-w/2-1,d/2+1.4))];cv2.fillPoly(hv,[np.array([px(e+x,n+y) for x,y in R],np.int32)],255)
rood=(((r-g)>34)&(hs[...,1]>70)&(hs[...,2]>60)&(hs[...,2]<235)).astype(np.uint8);rood=cv2.morphologyEx(rood,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));wit=((hs[...,2]>205)&(hs[...,1]<52)).astype(np.uint8);wit=cv2.morphologyEx(wit,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));bl=((b-r)>2).astype(np.uint8);bl=cv2.morphologyEx(bl,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
hw=((cv2.dilate(rood,np.ones((17,17),np.uint8))&wit)|rood|bl)&(blokw>0);hw=cv2.dilate(hw.astype(np.uint8),np.ones((9,9),np.uint8));huis=((hv>0)|(hw>0))
# de getekende gevels boven de huizen langs Broadway staan net buiten het blok
# de gracht en de zee van de prent vullen met straat en oever: het water maak ik zelf
blw=(cv2.GaussianBlur((b-r).astype(np.float32),(0,0),3)>-9)&(blokw==0)&(fort==0)
# het land op de prent, met de hand langs de getekende oever gelegd (in beeldpunten van de prent)
LA=[(2190,60),(1720,60),(1500,118),(1300,170),(1000,255),(700,335),(600,370),(520,412),(430,478),(350,528),(318,580),(290,680),(262,790),(235,880),(200,980),(180,1060),(190,1110),(235,1165),(290,1182),(318,1160),(357,1200),(435,1108),(530,1152),(700,1245),(752,1205),(745,1250),(800,1290),(900,1335),(1000,1375),(1100,1395),(1200,1410),(1270,1425),(1400,1490),(1500,1535),(1600,1550),(1700,1552),(1720,1540),(2190,1530)]
lm=cv2.fillPoly(np.zeros((1652,2248),np.uint8),[np.array(LA,np.int32)],255);lw=cv2.remap(lm,mx,my,cv2.INTER_LINEAR,borderValue=0);zeem=cv2.erode(lw,np.ones((9,9),np.uint8))<128
grm=np.zeros((N,N),np.uint8)
for L_,br in((D['gracht'],20),(D['bever'],11)):cv2.polylines(grm,[np.array([px(*q) for q in L_],np.int32)],False,255,int(br*s))
grm=(grm>0)&(cv2.dilate(blok,np.ones((5,5),np.uint8))==0)&~zeem&((blw)|(cv2.GaussianBlur(hs[...,2],(0,0),3)<196))
rand=cv2.dilate(blok,np.ones((45,45),np.uint8))&~cv2.dilate(blok,np.ones((3,3),np.uint8));gv=(cv2.dilate(rood,np.ones((21,21),np.uint8))>0)&(rand>0)&((hs[...,2]<150)|(rood>0)|(wit>0));gv=cv2.dilate(gv.astype(np.uint8),np.ones((9,9),np.uint8))>0
k=.5;im=cv2.resize(T,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);
# binnen het blok vullen met tuin, buiten het blok met straat
m1=cv2.resize((huis&(blokw>0)).astype(np.uint8),None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST);m2=cv2.resize((gv|grm|(huis&(blokw==0))).astype(np.uint8),None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST);binnen=cv2.resize(blok,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)>0
def vul(im,mask,goed,sg=(6,14,34,90,240)):
    f=im.astype(np.float32);o=np.zeros_like(f);w=np.zeros(f.shape[:2],np.float32);g=(goed&(mask==0)).astype(np.float32)
    for q in sg:
        a=cv2.GaussianBlur(g,(0,0),q);b_=cv2.GaussianBlur(f*g[...,None],(0,0),q)/np.maximum(a,1e-4)[...,None];n=(w<.5)&(a>(.05 if q<80 else .002));o[n]=b_[n];w[n]=1
    return o
hoog=im.astype(np.float32)-cv2.GaussianBlur(im,(0,0),6).astype(np.float32);v1=vul(im,m1,binnen&(cv2.resize(hs[...,1],None,fx=k,fy=k)>35));sch=np.roll(hoog,(64,-86),(0,1));v2=vul(im,m2,~binnen&(cv2.resize(hs[...,2],None,fx=k,fy=k)>185))
R=im.astype(np.float32);a1=cv2.GaussianBlur(m1.astype(np.float32),(0,0),1.6)[...,None];a2=cv2.GaussianBlur(m2.astype(np.float32),(0,0),1.6)[...,None];R=R*(1-a1)+(v1+sch*.8)*a1;R=R*(1-a2)+(v2+np.random.default_rng(3).normal(0,4,v2.shape).astype(np.float32))*a2
R=cv2.resize(np.clip(R,0,255),(N,N),interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur(((huis|gv|grm)).astype(np.float32),(0,0),2.5)[...,None];U=T.astype(np.float32)*(1-A)+R*A
fl=((mx>322)&(mx<404)&(my>512)&(my<592)).astype(np.uint8);fl=cv2.dilate(fl,np.ones((13,13),np.uint8));ys,xs=np.nonzero(fl);a_,b_,c_,d_=ys.min()-90,ys.max()+90,xs.min()-90,xs.max()+90;st_=np.clip(U[a_:b_,c_:d_],0,255).astype(np.uint8);st2=cv2.inpaint(st_,fl[a_:b_,c_:d_],9,cv2.INPAINT_TELEA).astype(np.float32);U[a_:b_,c_:d_]=np.where(fl[a_:b_,c_:d_,None]>0,st2+np.random.default_rng(5).normal(0,9,st2.shape[:2]+(1,)),U[a_:b_,c_:d_])
# land voorbij de getekende kust: dichtstbijzijnde oeverkleur
Q_=4;zl=cv2.resize((zeem|(dek==0)).astype(np.uint8),(N//Q_,N//Q_),interpolation=cv2.INTER_NEAREST);ix=nd.distance_transform_edt(zl,return_distances=False,return_indices=True);u2=cv2.resize(U,(N//Q_,N//Q_),interpolation=cv2.INTER_AREA);O_=u2[ix[0],ix[1]];O_=cv2.GaussianBlur(O_,(0,0),14);O_=O_*.55+np.array([92,150,170],np.float32)*.45;O_=O_+cv2.GaussianBlur(np.random.default_rng(8).normal(0,60,O_.shape[:2]).astype(np.float32),(0,0),1.3)[...,None]*1.2;O_=cv2.resize(O_,(N,N),interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur((zeem|(dek==0)).astype(np.float32),(0,0),3)[...,None];U=U*(1-A)+O_*A
U=np.where((A>.02)&(U.mean(2,keepdims=True)<95),np.array([92,150,170],np.float32)*.9,U)
# van waterverf op papier naar grond: papier eruit delen, dieper en voller van kleur
f=np.clip(U/np.array([205,226,236],np.float32),0,1.05);l=f.mean(2,keepdims=True);f=np.clip(l+(f-l)*1.38,0.01,1.1);gr=np.clip((f[...,1:2]-f[...,2:3]*.86)*4,0,1);f=f**1.45*(1-gr*.10);f*=np.array([.80,.93,.95],np.float32);cv2.imwrite(F+'tuin.jpg',np.clip(f*255,0,255).astype(np.uint8),[1,92])
# ---- bomen: donkere ronde vlekken in de tuinen
G=cv2.GaussianBlur(255-cv2.cvtColor(T,cv2.COLOR_BGR2GRAY),(0,0),1.2).astype(np.float32);tuin=(cv2.erode(blok,np.ones((7,7),np.uint8))>0)&(cv2.dilate(huis.astype(np.uint8),np.ones((7,7),np.uint8))==0)
buiten=(dek>0)&(~zeem)&(blokw==0)&(fort==0)&(hs[...,1]>45)&(cv2.blur((hs[...,1]>50).astype(np.float32),(41,41))>.55)
S=[2.6,3.6,5.0,6.8];L=np.stack([-q*q*nd.gaussian_laplace(G,q) for q in S]);best=L.max(0);wk=L.argmax(0);mxf=nd.maximum_filter(best,size=9)==best;B=[]
for gebied,dr in((tuin,22),(buiten,46)):
    ys,xs=np.nonzero(mxf&gebied&(best>dr));o=np.argsort(-best[ys,xs]);bezet=np.zeros((N,N),bool)
    for i in o:
        y,x=ys[i],xs[i];q=S[wk[y,x]];ra=int(q*1.5)
        if bezet[y,x]:continue
        kl=T[max(0,y-3):y+4,max(0,x-3):x+4].reshape(-1,3).mean(0)
        if kl.mean()>(122 if gebied is tuin else 105):continue
        if gebied is buiten and (cv2.countNonZero((U[max(0,y-12):y+13,max(0,x-12):x+13].mean(2)>178).astype(np.uint8))>150):continue
        bezet[max(0,y-ra):y+ra+1,max(0,x-ra):x+ra+1]=1;e,n=W(x,y);B.append([round(float(e),2),round(float(n),2),round(float(q*1.42/s),2),int(gebied is tuin)])
# ---- rotsen en ondiepten in het water voor de punt
zee=(dek>0)&zeem;ys,xs=np.nonzero(mxf&zee&(best>40));RO=[]
for y,x in zip(ys,xs):
    e,n=W(x,y);X_,Y_=mx[y,x],my[y,x]
    # alleen de rotsen aan de zuidwestkant; de getekende schepen overslaan
    if X_<470 and not(130<X_<300 and 1150<Y_<1390 and X_<250 and Y_>1170) and not(330<X_<470 and Y_>1200) and not(150<X_<370 and 350<Y_<500):RO.append([round(float(e),1),round(float(n),1),round(float(S[wk[y,x]]*1.5/s),2)])
json.dump({'bomen':B,'rotsen':RO},open(F+'tuin.json','w'));cv2.imwrite(F+'tuin_a.png',(np.clip(dek_,0,1)*255).astype(np.uint8)[::4,::4])
print('bomen',len(B),'waarvan in tuinen',sum(q[3] for q in B),'rotsen',len(RO),'stralen',np.percentile([q[2] for q in B],[5,50,95]))
v=cv2.imread(F+'tuin.jpg')
for e,n,ra,i in B:x,y=px(e,n);cv2.circle(v,(int(x),int(y)),max(2,int(ra*s)),(0,0,255) if i else (255,0,255),1,cv2.LINE_AA)
for e,n,ra in RO:x,y=px(e,n);cv2.circle(v,(int(x),int(y)),int(ra*s),(255,255,0),2)
x0,y0=map(int,px(-140,520));x1,y1=map(int,px(540,-260));cv2.imwrite(P+'bomen.jpg',cv2.resize(v[y0:y1,x0:x1],None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA),[1,88]);a,b_=map(int,px(150,330));cv2.imwrite(P+'detail.jpg',cv2.imread(F+'tuin.jpg')[b_:b_+1000,a:a+1300],[1,90])

# Suriname: rivier, oever, open plekken, suikerrietvelden en bos rond het fort, in meters (schaalmodel, illustratief)
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import numpy as np,cv2,json
U=WERK+'ny/film/';n=700;st=6.;x0=y0=-2100
R=np.array([(1500,-2600),(1010,-1750),(690,-1120),(520,-560),(470,-60),(520,420),(740,940),(1060,1480),(1500,2300)],float)
from scipy.interpolate import CubicSpline
t=np.arange(len(R));q=np.linspace(0,len(R)-1,400);C=np.stack([CubicSpline(t,R[:,0])(q),CubicSpline(t,R[:,1])(q)],1);X,Y=np.meshgrid(x0+np.arange(n)*st,y0+(n-1-np.arange(n))*st)
P=lambda p:np.round(((np.asarray(p)-[x0,y0])/st*[1,-1]+[0,n-1])*16).astype(np.int32)
m=np.zeros((n,n),np.uint8);cv2.polylines(m,[P(C)],False,255,int(660/st),cv2.LINE_8,4)
rg=np.random.default_rng(2)
def ruis(c,z):
    r=np.random.default_rng(z);return cv2.resize(r.random((n//c+3,n//c+3)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)
w=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),5)+(ruis(26,1)-.5)*.42+(ruis(9,2)-.5)*.16;w=(w>.5).astype(np.uint8)
# een paar kreken
for a,b in(((150,-1000),(-900,-1250)),((900,700),(1700,420)),((130,760),(-500,1100))):
    k=np.linspace(0,1,30)[:,None];L=np.array(a)*(1-k)+np.array(b)*k+np.stack([np.zeros(30),60*np.sin(np.linspace(0,9,30))],1);cv2.polylines(w,[P(L)],False,1,5,cv2.LINE_8,4)
d=(cv2.distanceTransform(1-w,cv2.DIST_L2,5)-cv2.distanceTransform(w,cv2.DIST_L2,5))*st
h=np.where(d>0,1.2*np.clip(d/12,0,1)+1.2*np.clip(d/120,0,1)+1.6*ruis(30,3),np.maximum(-5,d*.08-.4)).astype(np.float32)
open_=np.zeros((n,n),np.float32);O=lambda p,v=1.:cv2.fillPoly(open_,[P(p)],v,cv2.LINE_8,4)
cv2.circle(open_,tuple((P([(-10,-10)])[0]//16).tolist()),int(165/st),1.,-1);O([(-60,40),(120,60),(150,420),(20,440),(-90,300)]);O([(-440,-175),(150,-150),(190,-560),(90,-655),(-330,-650),(-450,-560)])
velden=[]
for i in range(5):
    for j in range(4):
        a=-430+i*112;b=-205-j*108
        if i==3 and j in(1,2) or i==4 and j in(0,3) or i==0 and j==3:continue
        velden.append([a,b-98,a+102,b])
open_=cv2.GaussianBlur(open_,(0,0),2.2)
np.concatenate([h.ravel(),d.astype(np.float32).ravel(),open_.ravel()]).astype(np.float32).tofile(U+'bin_/sur.bin')
B=[]
for _ in range(90000):
    p=rg.uniform(-1650,1650,2);i=int((p[0]-x0)/st);j=int((n-1)-(p[1]-y0)/st);r=np.hypot(*p)
    if r>1600 or d[j,i]<20 or open_[j,i]>.28 or (-70<p[0]<150 and -190<p[1]<450):continue
    B.append((p[0],p[1],rg.uniform(5.5,11) if rg.random()<.8 else rg.uniform(11,15)))
    if len(B)>=15000:break
np.array(B,np.float32).tofile(U+'bin_/sur_b.bin');json.dump({'x0':x0,'y0':y0,'st':st,'n':n,'velden':velden},open(U+'tex/sur.json','w'));print('bomen',len(B),'velden',len(velden))

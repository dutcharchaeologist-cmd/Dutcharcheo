# legt de echte kustlijn (Natural Earth, publiek domein) op de zeekaart van 1659, met ijkpunten
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import json,numpy as np,cv2,sys
from scipy.interpolate import RBFInterpolator
D=WERK+'ny/echt/zee/';P=json.load(open(D+'ijk.json'))
m=lambda la:np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
A=np.array([[lo,m(la),1] for la,lo,_,_ in P.values()]);B=np.array([[x,y] for _,_,x,y in P.values()],float)
M,_,_,_=np.linalg.lstsq(A,B,rcond=None);r=B-A@M
if len(sys.argv)>1:
    for n,q in zip(P,r):print('%-14s %6.0f %6.0f'%(n,*q))
R=RBFInterpolator(A[:,:2]/20.,r,kernel='thin_plate_spline',smoothing=.02,degree=1)
def F(lo,la):
    q=np.c_[lo,m(np.clip(la,-60,75)),np.ones(len(lo))];return q@M+R(q[:,:2]/20.)
def ringen():
    for f in json.load(open(D+'land50.geojson'))['features']:
        g=f['geometry'];G=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for poly in G:
            for k,rg in enumerate(poly):
                a=np.array(rg,float)[:, :2]
                if a[:,0].max()<-105 or a[:,0].min()>32 or a[:,1].max()<-22 or a[:,1].min()>66:continue
                yield k,a
def kaartland(W,H,s):
    L=np.zeros((H,W),np.uint8);lijn=[]
    for k,a in ringen():
        a=np.c_[np.clip(a[:,0],-125,50),np.clip(a[:,1],-40,72)];n=max(1,1);d=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))];t=np.unique(np.r_[d,np.arange(0,d[-1],1.)]);b=np.c_[np.interp(t,d,a[:,0]),np.interp(t,d,a[:,1])];p=F(b[:,0],b[:,1])*s;lijn.append(p);cv2.fillPoly(L,[np.round(p).astype(np.int32)],0 if k else 255)
    return L,lijn
if __name__=='__main__':
    im=cv2.imread(WERK+'ny/film/tex/kaart.jpg');s=.25;im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);H,W=im.shape[:2];L,l=kaartland(W,H,s*8192/8560)
    v=im.copy();sea=L==0;v[sea]=(v[sea]*np.array([1.,.86,.66])).astype(np.uint8)
    for p in l:cv2.polylines(v,[np.round(p).astype(np.int32)],True,(0,0,255),1,cv2.LINE_AA)
    cv2.imwrite(D+'over.jpg',v,[1,88]);print(v.shape)

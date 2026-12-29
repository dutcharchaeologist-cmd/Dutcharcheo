# rimpel.py : tekent rimpels, wallen, grijs haar en vlekjes op de huidkaart van een ouder mens, op de goede plek via de 3D-vorm van het gezicht
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from mh import BF,BFT,BG,BT
def kaart(V,n=2048):
    """per punt van de huidkaart de plek op het lichaam (n x n x 3) en de richting naar voren"""
    m=BG=='body';fv,ft=BF[m],BFT[m];A=np.concatenate([fv[:,[0,1,2]],fv[:,[0,2,3]]]);B=np.concatenate([ft[:,[0,1,2]],ft[:,[0,2,3]]]);P=np.full((n,n,3),np.nan,np.float32);Nz=np.zeros((n,n),np.float32)
    uv=BT.copy();uv=np.stack([uv[:,0]*n,(1-uv[:,1])*n],1);hoog=V[:,1].max();k=(V[A][:,:,1].min(1)>hoog-3.2);A,B=A[k],B[k]
    for a,b in zip(A,B):
        q=uv[b];x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+2
        if x1-x0>400 or y1-y0>400:continue
        X,Y=np.meshgrid(np.arange(max(0,x0),min(n,x1)),np.arange(max(0,y0),min(n,y1)));d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9:continue
        l0=((q[1,1]-q[2,1])*(X+.5-q[2,0])+(q[2,0]-q[1,0])*(Y+.5-q[2,1]))/d;l1=((q[2,1]-q[0,1])*(X+.5-q[2,0])+(q[0,0]-q[2,0])*(Y+.5-q[2,1]))/d;l2=1-l0-l1;w=(l0>-.06)&(l1>-.06)&(l2>-.06)
        if not w.any():continue
        p=V[a];N=np.cross(p[1]-p[0],p[2]-p[0]);N/=np.linalg.norm(N)+1e-9;yy,xx=Y[w],X[w];P[yy,xx]=l0[w][:,None]*p[0]+l1[w][:,None]*p[1]+l2[w][:,None]*p[2];Nz[yy,xx]=N[2]
    return P,Nz
def rimpels(V,oogL,oogR,pad,grijs=.42,kracht=1.):
    im=np.asarray(Image.open(pad).convert('RGB')).astype(np.float32)/255;n=im.shape[0];P,Nz=kaart(V,n);c=(oogL+oogR)/2;E=abs(oogL[0]-oogR[0]);x=(P[...,0]-c[0])/E;y=(P[...,1]-c[1])/E;z=(P[...,2]-c[2])/E;ok=~np.isnan(x)&(z>-1.15);x=np.where(ok,x,99);y=np.where(ok,y,99)
    l0_=(im*np.array([.3,.59,.11])).sum(-1);hoofdhuid=ok&(l0_<.15)&(z<.30)&((y>.30)|((np.abs(x)>1.02)&(y>-.75)))
    L=[]                                                                   # (punten, breedte, diepte)
    S=np.linspace(-1,1,25)
    for i,(h,b,d) in enumerate(((.60,.70,.55),(.77,.84,.80),(.95,.88,.85),(1.13,.78,.60),(1.30,.6,.4))):L.append((np.stack([S*b,h+.05*np.cos(S*2.6)+.018*np.sin(S*9+i*2)],1),.024,d))
    for s in(-1,1):
        L.append((np.array([[s*.10,.16],[s*.13,.30],[s*.11,.47]]),.022,.70))
        for a,l in((38,.34),(17,.40),(-3,.42),(-24,.40),(-44,.32)):
            r=np.radians(a);L.append((np.array([[s*(.84+.02),.02],[s*(.84+np.cos(r)*l*.55),.02+np.sin(r)*l*.5],[s*(.84+np.cos(r)*l),.02+np.sin(r)*l*1.05-.04]]),.018,.62))
        u=np.linspace(0,1,15);L.append((np.stack([s*(.20+.62*u),-.13-.20*np.sin(np.pi*u)**.8],1),.028,.75));L.append((np.stack([s*(.24+.56*u),-.24-.22*np.sin(np.pi*u)**.8],1),.024,.55));L.append((np.stack([s*(.30+.42*u),-.38-.17*np.sin(np.pi*u)],1),.020,.35));L.append((np.stack([s*(.24+.58*u),.17+.12*np.sin(np.pi*u)],1),.020,.55))
        L.append((np.array([[s*.27,-.60],[s*.39,-.76],[s*.50,-.95],[s*.555,-1.16],[s*.55,-1.30]]),.034,.85));L.append((np.array([[s*.41,-1.14],[s*.45,-1.30],[s*.47,-1.52]]),.028,.80));L.append((np.array([[s*.72,-.62],[s*.70,-.92],[s*.66,-1.22]]),.024,.40));L.append((np.array([[s*.88,-.50],[s*.86,-.85],[s*.78,-1.20]]),.022,.32))
    for i in range(9):q=-.32+i*.08;L.append((np.array([[q,-.955-.02*(i%2)],[q*1.03,-1.055]]),.011,.42))
    L.append((np.stack([S*.24,-1.475+.05*S*S],1),.026,.55))
    for h,d in((-2.05,.55),(-2.28,.60),(-2.55,.45),(-2.85,.35)):L.append((np.stack([S*.95,h+.10*S*S],1),.026,d))
    D_=np.zeros((n,n),np.float32);H=np.zeros_like(D_);G=np.stack([x,y],-1).reshape(-1,2);idx=np.where((np.abs(G[:,0])<1.7)&(G[:,1]>-3.2)&(G[:,1]<1.7)&(Nz.reshape(-1)>-.35))[0]
    for p,b,d in L:
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,t[-1],80);q=np.stack([np.interp(u,t,p[:,0]),np.interp(u,t,p[:,1])],1);T=cKDTree(q);dd,j=T.query(G[idx],distance_upper_bound=b*5);w=np.isfinite(dd);i_=idx[w];e=np.sin(np.pi*np.clip(j[w]/79,.02,.98))**.45;D_.reshape(-1)[i_]=np.maximum(D_.reshape(-1)[i_],d*e*np.exp(-(dd[w]/b)**2))
        dy=G[i_,1]-q[j[w],1];H.reshape(-1)[i_]=np.maximum(H.reshape(-1)[i_],d*e*np.exp(-((dd[w]-b*2.1)/(b*1.1))**2)*(dy<0))
    rg=np.random.default_rng(5);vl=nd.gaussian_filter(rg.standard_normal((n,n)).astype(np.float32),5);vl/=vl.std();fijn=nd.gaussian_filter(rg.standard_normal((n,n)).astype(np.float32),1.1);fijn/=fijn.std();gz=(np.abs(x)<1.5)&(y>-3.)&(y<1.6)
    hol=np.zeros_like(D_)
    for s in(-1,1):hol+=np.exp(-(((x-s*.70)/.20)**2+((y+.92)/.34)**2))*.30+np.exp(-(((x-s*.50)/.30)**2+((y+.02)/.17)**2))*.20
    k=1-kracht*(.52*D_+hol)+kracht*.20*H;k=np.where(gz,k*(1+.035*vl*(np.abs(vl)>1.1))*(1+.030*fijn),1);im=im*np.clip(k,.30,1.35)[...,None]
    w=nd.gaussian_filter(hoofdhuid.astype(np.float32),2)[...,None]*np.clip(.55+.35*fijn,0,1)[...,None];im=im*(1-w)+w*np.array([.52,.50,.47])*grijs/.42
    Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(pad,quality=93)

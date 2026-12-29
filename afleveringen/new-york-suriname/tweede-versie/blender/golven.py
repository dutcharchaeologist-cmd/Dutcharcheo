# golven.py : zee uit echte golfberekening (spectrum met vaste zaadjes), alleen daar uitgerekend waar de camera kijkt; tijd t in seconden loopt vloeiend door
import numpy as np
from math import *
def _band(L,N,wind,richting,lmin,lmax,zaad):
    k1=2*pi*np.fft.fftfreq(N,L/N);kx,ky=np.meshgrid(k1,k1,indexing='ij');k=np.hypot(kx,ky);k[0,0]=1e-9;r=np.random.default_rng(zaad)
    Lw=wind*wind/9.81;c=(kx*cos(richting)+ky*sin(richting))/k;P=np.exp(-1/(k*Lw)**2)/k**4*(.12+.88*np.clip(c,0,1)**2.2+.05*np.clip(-c,0,1)**2);lam=2*pi/k
    s=lambda x,a,b:np.clip((x-a)/(b-a),0,1);P*=s(lam,lmin*.8,lmin*1.15)*(1-s(lam,lmax*.9,lmax*1.25));P[0,0]=0
    h0=(r.standard_normal((N,N))+1j*r.standard_normal((N,N)))*np.sqrt(P/2);return dict(L=L,N=N,kx=kx,ky=ky,k=k,h0=h0,w=np.sqrt(9.81*k*(1+(k*.017)**2)))
class Zee:
    """hs = golfhoogte in meters; elke band is een eigen tegel, gedraaid ten opzichte van de andere zodat er geen herhaling opvalt"""
    def __init__(s,hs=.5,wind=8.,richting=0.,chop=1.,zaad=1,N=384):
        s.B=[_band(311.,N,wind,richting,26.,300.,zaad),_band(83.,N,wind,richting-.35,7.,26.,zaad+1),_band(23.7,N,wind,richting+.25,1.9,7.,zaad+2),_band(6.3,N,wind,richting-.15,.45,1.9,zaad+3)];s.draai=[0.,.35,-.25,.15];s.draai=[0.,0.,0.,0.];s.chop=chop
        som=0
        for b in s.B:h=np.fft.ifft2(b['h0']+np.conj(np.roll(b['h0'][::-1,::-1],1,(0,1)))).real*b['N']**2;b['va']=h.var();som+=b['va']
        # alles schalen naar de gewenste golfhoogte (hs = 4 x spreiding); korte golven iets aangezet, zoals op een rede met wind
        f=hs/4/sqrt(som)
        for b,e in zip(s.B,(1.,1.25,1.8,2.2)):b['h0']=b['h0']*f*e
    def velden(s,t):
        U=[]
        for b in s.B:
            H=b['h0']*np.exp(1j*b['w']*t);H=H+np.conj(np.roll(H[::-1,::-1],1,(0,1)));n=b['N']**2;q=lambda F:np.fft.ifft2(F).real.astype(np.float32)*n;h=q(H);dx=q(-1j*b['kx']/b['k']*H);dy=q(-1j*b['ky']/b['k']*H);jx=q(b['kx']**2/b['k']*H);jy=q(b['ky']**2/b['k']*H);jm=q(b['kx']*b['ky']/b['k']*H);c=s.chop;U.append((h,dx,dy,(1-c*jx)*(1-c*jy)-(c*jm)**2))
        return U
    @staticmethod
    def pak(a,x,y,L):
        N=a.shape[0];u=(x/L*N)%N;v=(y/L*N)%N;i=u.astype(np.int32)%N;j=v.astype(np.int32)%N;f=(u-np.floor(u)).astype(np.float32);g=(v-np.floor(v)).astype(np.float32);f=f*f*(3-2*f);g=g*g*(3-2*g);i1=(i+1)%N;j1=(j+1)%N;return (a[i,j]*(1-f)+a[i1,j]*f)*(1-g)+(a[i,j1]*(1-f)+a[i1,j1]*f)*g
    def op(s,x,y,t,maas=None,dempen=None):
        """verplaatsing op de plekken x,y; maas = afstand tussen meetpunten (korte golven die er niet in passen vallen weg)"""
        z=np.zeros_like(x,np.float32);dx=z.copy();dy=z.copy();J=np.ones_like(z)
        for b,(h,a,c,j) in zip(s.B,s.velden(t)):
            w=1.
            if maas is not None:lm={311.:26.,83.:7.,23.7:1.9,6.3:.45}[b['L']];w=np.clip((lm*2.2-2*maas)/(lm*1.4),0,1).astype(np.float32)
            if dempen is not None:w=w*dempen
            z+=w*s.pak(h,x,y,b['L']);dx+=w*s.chop*s.pak(a,x,y,b['L']);dy+=w*s.chop*s.pak(c,x,y,b['L']);J=np.minimum(J,1+(s.pak(j,x,y,b['L'])-1)*w)
        return z,dx,dy,J
def netvlak(cam,kijk,rechts,op,tanx,tany,z0=0.,nx=1100,ny=640,rand=1.25,ver=26000.):
    """net van punten op het water, even dicht als de beeldpunten: van vlak voor de camera tot aan de einder"""
    cam=np.array(cam,float);kijk,rechts,op=[np.array(v,float) for v in(kijk,rechts,op)];u=np.linspace(-1,1,nx)*rand
    # rijen: hoek onder de einder, van onderaan het beeld tot bijna nul
    h=cam[2]-z0;pl=np.array([kijk[0],kijk[1],0.]);pl/=np.linalg.norm(pl);re=np.cross(pl,[0,0,1.]);helling=asin(np.clip(-kijk[2],-1,1));onder=min(helling+atan(tany*rand)+.02,1.45);dmin=h/tan(onder);boven=atan(h/ver);a=np.linspace(0,1,ny);hoek=onder*(1-a)+boven*a
    # onder in beeld dicht, bij de einder dichter: gelijk in beeldhoek
    d=h/np.tan(np.maximum(hoek,boven));D,Uu=np.meshgrid(d,u,indexing='ij');b=np.sqrt(D**2+h**2)*tanx*1.02+2.;X=cam[0]+pl[0]*D+re[0]*Uu*b;Y=cam[1]+pl[1]*D+re[1]*Uu*b;dd=np.gradient(d)[:,None];mz=np.maximum(np.abs(dd),b*2*rand/nx*1.);return X.astype(np.float64),Y.astype(np.float64),np.broadcast_to(mz,X.shape).astype(np.float32)
if __name__=='__main__':
    import time;t=time.time();Z=Zee(.6);x,y=np.meshgrid(np.linspace(0,300,800),np.linspace(0,300,800),indexing='ij');z,dx,dy,J=Z.op(x,y,1.);z2=Z.op(x,y,1.04)[0];print('hoogte',4*z.std(),z.min(),z.max(),'verschil per beeld',np.abs(z2-z).max(),'schuim',(J<.45).mean(),time.time()-t)

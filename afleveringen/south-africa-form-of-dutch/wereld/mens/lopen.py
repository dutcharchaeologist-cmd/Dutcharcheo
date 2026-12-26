# lopen.py : een echte stap. voeten staan stil op de grond, het lichaam gaat eroverheen, armen en romp draaien tegengesteld mee
#   maten in poppenmaat (volwassene .935 hoog), S = lengte van een hele pas (twee stappen), fase 0 = rechterhak raakt de grond
import numpy as np,math
from scipy.interpolate import PchipInterpolator as Pch
from houding import *
NF=16;DU=.62;NW=40
_q=np.array([0,.10,.36,.50,.62,.665,.79,.905]);_h=np.array([17,0,0,-19,-50,-54,-18,10.])
_vh=Pch(np.r_[_q-1,_q,_q+1],np.r_[_h,_h,_h]);_te=Pch([-.3,0,.36,.46,.58,.67,.78,.88,1.,1.3],[0,0,0,22,60,68,54,18,0,0])
def voet(q,S,en,hx=-.034,bx=.074,lift=.012,vh=1.):
    """plaats van de enkel (vooruit, omhoog) en hoek van de voet (tenen omhoog = positief) voor de fase van dit been"""
    q=q%1.;x0=S*DU/2+.012;R=lambda h,x,z:(x*math.cos(h)-z*math.sin(h),x*math.sin(h)+z*math.cos(h))
    def staan(q):
        h=math.radians(float(_vh(q))*vh);p=hx if h>0 else bx;a,b=R(h,-p,en);return x0-S*q+p+a,b,h
    if q<=DU:return staan(q)
    u=(q-DU)/(1-DU);xs,zs,_=staan(DU);xe,ze,_=staan(0.);m0=-S*(1-DU)*.25;m1=-S*(1-DU);u2,u3=u*u,u*u*u;x=(2*u3-3*u2+1)*xs+(u3-2*u2+u)*m0+(3*u2-2*u3)*xe+(u3-u2)*m1;s=u2*(3-2*u);return x,zs+(ze-zs)*s+lift*math.sin(math.pi*u),math.radians(float(_vh(q))*vh)
def stap(m,p,S=.54,lean=3.,zak=None,nauw=.60,zwaai=1.):
    """zet het lichaam in fase p van de pas"""
    P=m.P;J=m.J;K=m.K;hy=(J['upperleg01.L'][0][1]-m.y0)/K;hb=J['upperleg01.L'][0][0]/K;rz=J['upperleg01.L'][0][2]/K;en=(J['foot.L'][0][1]-m.y0)/K;L=(np.linalg.norm(J['lowerleg01.L'][0]-J['upperleg01.L'][0])+np.linalg.norm(J['foot.L'][0]-J['lowerleg01.L'][0]))/K*.992
    gi=lambda p:math.radians(5.)*math.cos(2*math.pi*p)
    if zak is None:                                                  # zo diep als nodig is om beide voeten te halen
        A=np.arange(48)/48;hm=np.full(48,9.)
        for i,a in enumerate(A):
            for y,q in((-1,a),(1,a+.5)):
                x,z,_=voet(q,S,en);hx=-y*hb*math.sin(gi(a));dl=math.sqrt(max(1e-4,L*L-(x-hx)**2-(hb*(1-nauw))**2));hm[i]=min(hm[i],z+dl)
        best=None                                                    # hoogste deinende lijn die onder het haalbare blijft
        for b in np.linspace(.004,.0125,18):
            for f0 in np.linspace(.20,.40,21):
                g=b*np.cos(4*np.pi*(A-f0));h0=min((hm-g).min(),hy-.004-b);w=h0+.25*b
                if best is None or w>best[0]:best=(w,h0,b,f0)
        zak=best[1:]
    c=math.cos(2*math.pi*p);P.R['root']=rot((0,1,0),gi(p));P.T=np.array([-.010*K*math.cos(2*math.pi*(p-.31)),(zak[0]+zak[1]*math.cos(4*math.pi*(p-zak[2]))-hy)*K,0.]);m.buig(rug=lean,draai=-9.*c*zwaai,zij=0);P.reken()
    for y,q in((-1,p),(1,p+.5)):
        x,z,h=voet(q,S,en);n='.L' if y>0 else '.R';m.been(y,(x*.5+.4,y*hb*.95,.30),(x+rz*0,y*hb*nauw,z),((math.cos(h),.11*y*math.cos(h),math.sin(h)),));t=float(_te(q%1.))
        for i in range(1,6):P.C[f'toe{i}-1'+n]=[((1,0,0),-t)]
    P.reken();return zak
def armen_loop(m,arm,p,A2,zwaai=.080):
    """armen zwaaien tegen de benen in; wie iets draagt of een staf heeft beweegt alleen licht mee"""
    A=A2.get(arm,A2['neer']);NE=A2['neer'][0]
    for zij,(e,h,d,n,v) in zip((-1,1),A):
        c=-math.cos(2*math.pi*(p if zij<0 else p+.5));e=list(e);h=list(h)
        if (tuple(h)==tuple(NE[1])):e[0]+=.34*zwaai*c-.012;h[0]+=zwaai*c-.004;h[2]+=.32*zwaai*max(0,c)+.06*zwaai*max(0,-c)
        elif arm=='staf' and zij<0:k=math.cos(2*math.pi*(p+.5));h[0]+=.034*k;h[2]+=.010*math.sin(2*math.pi*(p+.5));e[0]+=.014*k
        else:h[0]+=.010*c;h[2]+=.006*math.cos(4*math.pi*(p-.31))
        q0=m.P.reken().punt('upperarm01'+('.L' if zij>0 else '.R'));S=np.array([q0[2]/m.K,q0[0]/m.K,(q0[1]-m.y0)/m.K]);q=lambda o:(S[0]+o[0],S[1]+zij*o[1],S[2]+o[2]);ri=lambda o:None if o is None else (o[0],-zij*o[1],o[2])
        m.arm(zij,q(e),q(h),ri(d),ri(n));m.vingers(zij,v)

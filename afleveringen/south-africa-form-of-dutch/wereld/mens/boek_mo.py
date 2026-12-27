# mo: handen op een open boek op schoot en vlak op de dijen; de hoogte van de pols wordt uitgerekend zodat de hand precies rust
import json,numpy as np,math,mh
from mh import *
from houding import huid
A3='/tmp/claude-0/s/482401277063/scratchpad/kaap/mens/'
def lees(p):
    b=open(p,'rb').read();n=int(np.frombuffer(b[:4],'<i4')[0]);return json.loads(b[4:4+n]),b[4+n:]
def deel(p,namen):
    k,B=lees(p);o=[]
    for d in k['delen']:
        if d['naam'] in namen:
            w=np.frombuffer(B,'u1',d['n']*4,d['gew']).reshape(-1,4);o.append(np.frombuffer(B,'<f4',d['n']*3,d['pos']).reshape(-1,3)[w[:,2:].sum(1)<20])
    return np.concatenate(o)
class Boek:
    """figuurmaat: x vooruit, y omhoog, z rechts. C = midden van de rug van het boek"""
    def __init__(s,C,th,sch,w=.215,d=.150,open_=.16):s.C=np.array(C,float);s.th=th;s.s=sch;s.w=w;s.d=d;s.a=open_/2
    def lok(s,p):
        q=(np.asarray(p)-s.C)/s.s;c,n=math.cos(s.th),math.sin(s.th)       # voor(x) daalt met th
        v=q[:,0]*c-q[:,1]*n;h=q[:,0]*n+q[:,1]*c;X=q[:,2];a=s.a;al=np.abs(X)*math.cos(a)+h*math.sin(a);no=-np.abs(X)*math.sin(a)+h*math.cos(a);return X,v,al,no
    def h(s,al):u=np.clip(al/(s.w/2),0,1);return .006+.018*np.sin(np.minimum(1,u*1.4)*math.pi*.55)*(1-u*.35)
    def boven(s,p,m=.004):X,v,al,no=s.lok(p);k=(np.abs(v)<s.d/2+m)&(al<s.w/2+m);return np.where(k,(no-s.h(al))*s.s,9.)
    def onder(s,p,m=0.):X,v,al,no=s.lok(p);k=(np.abs(v)<s.d*.52+m)&(al<s.w/2+m);return np.where(k,(-.003-no)*s.s,9.)
    def punt(s,X,v,h=0.):
        """plek op de bladzij: X naar rechts, v van de lezer af (boekmaat), h erboven"""
        a=s.a;al=abs(X);n=s.h(np.array([al]))[0]+h/s.s;x=(al*math.cos(a)-n*math.sin(a))*(1 if X>=0 else -1);y=al*math.sin(a)+n*math.cos(a);c,q=math.cos(s.th),math.sin(s.th);return s.C+s.s*np.array([v*c+y*q,-v*q+y*c,x])
def handpunten(m,zij,lang,onderarm=False):
    z='.L' if zij>0 else '.R';B=[i for i,b in enumerate(BONES) if b.endswith(z) and (b.startswith(('finger','metac','wrist')) or (onderarm and b.startswith('lowerarm02')))];W=WM[:,B].sum(1)>.6;ii=np.unique(BF[BG=='body']);ii=ii[W[ii]];o=huid(m.P.M,m.V[ii],WM[ii]);q=lang/m.K;return np.stack([o[:,2]*q,(o[:,1]-m.y0)*q,-o[:,0]*q],1)
def rust(m,zij,lang,vrij,elleb,pols,d,n,vorm,k=1.,doel=.0008,tip=None):
    """pols in figuurmaat (x,y,z); zet de hand neer en schuift tot de laagste plek net rust. tip: (vinger, punt) = deze vingertop moet daar uitkomen"""
    pols=np.array(pols,float);vp=lambda p:(p[0]/lang,-p[2]/lang,p[1]/lang);vd=lambda p:(p[0],-p[2],p[1]);zz='.L' if zij>0 else '.R'
    for i in range(14):
        m.arm(zij,vp(elleb),vp(pols),vd(d),vd(n));m.vingers(zij,vorm,k);m.P.reken();H=handpunten(m,zij,lang);c=vrij(H).min()
        if tip is not None:
            f,T=tip;b=f'finger{f}-3'+zz;R,t=m.P.M[b];o=R@m.J[b][1]+t;q=lang/m.K;o=np.array([o[2]*q,(o[1]-m.y0)*q,-o[0]*q]);e=np.asarray(T)-o;pols+=np.array([e[0],0,e[2]])*.9
        pols[1]+=doel-c if c<8 else 0
    p=m.P.punt('wrist'+zz);q=lang/m.K;p=np.array([p[2]*q,(p[1]-m.y0)*q,-p[0]*q]);print('   hand',zij,'pols doel',pols.round(3),'echt',p.round(3),'vrij',round(float(vrij(handpunten(m,zij,lang)).min()),4),flush=True);return pols

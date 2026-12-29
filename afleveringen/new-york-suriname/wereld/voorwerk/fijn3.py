import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,numpy as np,cv2,time
exec(open(WERK+'nyc/fijn.py').read().split("if __name__=='__main__':")[0])
def proj(p,X):
    Q=(R(*p[3:6])@(X-p[:3]).T).T;x=Q[:,0]/Q[:,2];y=Q[:,1]/Q[:,2];r2=x*x+y*y;s=1+(p[7] if len(p)>7 else 0)*r2;c=p[8:10] if len(p)>9 else (0,0)
    return np.stack([1920+c[0]+p[6]*x*s,1280+c[1]-p[6]*y*s],1)
S0={}
for a,b in Rn:
    if np.linalg.norm(b-a)<12:continue
    k=tuple(sorted([tuple(np.round(a/1.5).astype(int)),tuple(np.round(b/1.5).astype(int))]));S0[k]=(a,b)
Rn=list(S0.values())
AN=np.array([(377,451,245.3,602,808),(356,426,245.3,630,812),(421,371,245.3,822,801),(93,-205,195.2,2026.5,1161),(102,-248,195.2,2166,1158.5),(186,-226,195.2,2141.5,1108.5),(177,-187,195.2,2013.5,1108.5),
 (12,-183,136.6,1901.5,1395),(49,-181,136.6,1922.5,1365),(378,-176,210.4,2066,978),(50,72,132.3,1160,1320),(-397.6,14.6,23.6,638.3,2330)],float)
if __name__=='__main__':
    U=[]
    for st in sys.argv[1:]:
        p=np.concatenate([np.load(N+'data/'+st)[:7],[0.,0,0]]);p[5]=np.radians(.75);sc=np.array([40,40,40,.02,.02,.004,150,.03,40,40])
        for tr,wa in((9,1.),(5,.7),(3,.5),(2,.4)):
            X,T=punten(p,14000);wd=30/np.sqrt(len(X))
            def f(q):
                P=p+q*sc;k=kost(P,X,T,tr);e=(proj(P,AN[:,:3])-AN[:,3:]).ravel()/6
                return np.concatenate([np.sqrt(1-np.exp(-(k/tr)**2)+1e-9)*wd,wa*np.sqrt(2*(np.sqrt(1+e*e)-1)+1e-9)*2.5,[(np.degrees(P[5])-.75)/.12,P[7]/.04,P[8]/50,P[9]/50]])
            r=least_squares(f,np.zeros(10),diff_step=3e-3,max_nfev=22);p=p+r.x*sc
        X,T=punten(p,20000);k=kost(p,X,T,1);e=np.linalg.norm(proj(p,AN[:,:3])-AN[:,3:],axis=1)
        print(st,'binnen 1px(half) %.3f 2px %.3f'%((k<1).mean(),(k<2).mean()),'ankers',np.round(e,1),'pos',np.round(p[:3]),'hoek',np.round(np.degrees(p[3:6]),2),'f',round(p[6]),'k1',round(p[7],3),'c',np.round(p[8:]),round(time.time()-t0,1),flush=True)
        np.save(N+'data/uit_'+st,p)

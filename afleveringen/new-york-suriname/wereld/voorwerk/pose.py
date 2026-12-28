import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import pickle,numpy as np,json
from scipy.optimize import least_squares
d=pickle.load(open(WERK+'nyc/data/man.pkl','rb'));D={b:P for b,P in d['geb']}
def dak(b,mn=100):
    def opp(a):x,y=a[:,0],a[:,1];return abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2
    return sorted([a[0] for a in D[b]['Roof'] if opp(a[0])>mn],key=lambda a:-a[:,2].mean())
w=[a for a in dak(1083346,600)][:3]
for a in w:print('55 Water z %.1f'%a[:,2].mean(),' '.join('(%.0f,%.0f)'%(x,y) for x,y,_ in a[:-1][:20]))
A=np.concatenate([a[0] for a in D[1001018]['Roof']]);sp=A[A[:,2].argmax()];print('40 Wall top',sp)
W=3840;H=2560
def R(yaw,pit,rol):
    cy,sy,cp,sp_,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit),np.cos(rol),np.sin(rol)
    f=np.array([sy*cp,cy*cp,sp_]);r=np.array([cy,-sy,0.]);u=np.cross(r,f);return np.stack([r*cr+u*sr,-r*sr+u*cr,f])
def proj(p,X):
    Q=(R(*p[3:6])@(X-p[:3]).T).T;k1=p[7] if len(p)>7 else 0;x=Q[:,0]/Q[:,2];y=Q[:,1]/Q[:,2];r2=x*x+y*y;s=1+k1*r2
    return np.stack([W/2+p[6]*x*s,H/2-p[6]*y*s],1)
C=[(-36,-69,139.9,1504,1370),(-37,-102,139.9,1605,1376),(24,-103,139.9,1657.5,1327.5),(25,-70,139.9,1555,1322),(12,-183,136.6,1901.5,1395),(49,-181,136.6,1922.5,1365),
(93,-205,195.2,2026.5,1161),(102,-248,195.2,2166,1158.5),(186,-226,195.2,2141.5,1108.5),(177,-187,195.2,2013.5,1108.5),(377,451,245.3,602,808),(356,426,245.3,630,812),(421,371,245.3,822,801),(*sp,863.9,780.5)]
C=np.array(C,float)
def fit(C,p0,k=7):
    f=lambda q:(proj(np.concatenate([q,np.zeros(max(0,8-len(q)))]),C[:,:3])-C[:,3:]).ravel()
    r=least_squares(f,p0[:k],loss='soft_l1',f_scale=4,x_scale=[100,100,100,.1,.1,.1,300,.1][:k],max_nfev=4000);return r.x,f(r.x).reshape(-1,2)
if __name__=='__main__':
    best=None
    for dist in(700,1000,1400):
        for az in(60,75):
            a=np.radians(az);p0=np.array([-dist*np.sin(a),-100-dist*np.cos(a),400,a,-.25,0,3300.]);p,e=fit(C,p0);s=np.sqrt((e**2).sum(1))
            if best is None or np.median(s)<best[0]:best=(np.median(s),p,s)
    print('mediaan fout px',best[0]);print('pos %.0f %.0f %.0f yaw %.2f pitch %.2f roll %.2f f %.0f'%(*best[1][:3],*np.degrees(best[1][3:6]),best[1][6]));print(np.round(best[2],1))
    np.save(WERK+'nyc/data/pose0.npy',best[1])

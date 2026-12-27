# driepuntsgreep: duim, wijsvinger en middelvinger om een schacht. alles in de ruststand van de hand (dm), los van de rest van het lichaam
from mh import *
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
def rv(w):h=np.linalg.norm(w);return np.eye(3) if h<1e-9 else rot(w/h,h)
def as_vlak(V,b):
    q=SK['bones'][b]['rotation_plane'];q=q if isinstance(q,str) else q[0];p=[gewr(V,x) for x in SK['planes'][q]];n=np.cross(p[1]-p[0],p[2]-p[1]);return n/np.linalg.norm(n)
def _afst(p1,q1,p2,q2):
    """kortste afstand tussen twee lijnstukken"""
    d1=q1-p1;d2=q2-p2;r=p1-p2;a=d1@d1;e=d2@d2;f=d2@r;c=d1@r;b=d1@d2;de=a*e-b*b;s=np.clip((b*f-c*e)/de,0,1) if de>1e-9 else 0.;t=(b*s+f)/e
    if t<0:t=0.;s=np.clip(-c/a,0,1)
    elif t>1:t=1.;s=np.clip((b-c)/a,0,1)
    return np.linalg.norm(p1+d1*s-p2-d2*t)
class Hand:
    def __init__(s,V,z,d0,n0):
        J=s.J=joints(V);s.z=z;s.V=V;s.d0=d0;s.n0=n0;s.lat=np.cross(d0,n0);q=J['finger2-1'+z][0]-J['finger5-1'+z][0];s.rad=q-d0*(q@d0)-n0*(q@n0);s.rad/=np.linalg.norm(s.rad)
        s.B=[b for b in BONES if b.endswith(z) and(b.startswith('finger') or b.startswith('metac') or b.startswith('wrist'))];s.W=WM[:,[NRB[b] for b in s.B]];m=(s.W.sum(1)>.6);s.ii=np.unique(BF[BG=='body']);s.ii=s.ii[m[s.ii]];s.VV=V[s.ii];s.WW=s.W[s.ii]/s.W[s.ii].sum(1,keepdims=True)
        f=BF[BG=='body'];f=f[m[f].all(1)];inv=np.full(len(V),-1);inv[s.ii]=np.arange(len(s.ii));f=inv[f];s.F=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);T=s.VV[s.F];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N=np.zeros_like(s.VV);[np.add.at(N,s.F[:,k],n) for k in range(3)];s.N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
        s.sch=np.linalg.norm(J['finger3-3'+z][1]-J['wrist'+z][0])/1.85           # maat van de hand
        s.sp={}
        for k in range(2,6):v=J[f'finger{k}-2'+z][0]-J[f'finger{k}-1'+z][0];v=v-n0*(v@n0);s.sp[k]=-math.degrees(math.atan2(np.cross(d0,v)@n0,d0@v))*.85
        s.fa={k:(lambda a:a if a@-s.lat>0 else -a)(as_vlak(V,f'finger{k}-2'+z)) for k in range(2,6)}
        du=J['finger1-3'+z][1]-J['finger1-3'+z][0];du/=np.linalg.norm(du);a=as_vlak(V,'finger1-3'+z);pal=np.cross(a,du);binnen=(J['finger3-1'+z][0]-J['finger1-3'+z][0]);
        if pal@binnen<0:a=-a
        s.dua=a;s.pad={};s.ra={}
        for k in range(1,6):
            b=f'finger{k}-3'+z;h,t=J[b];u=(t-h)/np.linalg.norm(t-h);w=s.WW[:,s.B.index(b)]>.85;x=s.VV[w]-h;ax=x@u;l=ax.max();p=np.cross(s.dua if k==1 else -s.lat,u);p/=np.linalg.norm(p)
            if k==3:p=p*.45+s.rad*.9;p-=u*(p@u);p/=np.linalg.norm(p)       # middelvinger steunt met de zijkant
            if k==2:p=p*.85+s.rad*.55;p-=u*(p@u);p/=np.linalg.norm(p)
            sc=(s.N[w]@p)-2.2*np.abs(ax/l-(.52 if k!=3 else .55));i=np.where(w)[0][np.argmax(sc)];s.pad[k]=(i,p)
            rr=x-ax[:,None]*u;m_=np.abs(ax/l-.4)<.2;s.ra[k]=np.median(np.linalg.norm(rr[m_]-rr[m_].mean(0),axis=1))
    def stand(s,C):
        M={};J=s.J
        for b in s.B:
            p=OUD[b]
            if p not in M:M[b]=(np.eye(3),np.zeros(3));continue
            Rp,tp=M[p];h=J[b][0];R=Rp
            for a,q in C.get(b,()):R=R@rot(a,math.radians(q))
            M[b]=(R,Rp@h+tp-R@h)
        return M
    def huid(s,M,V=None,N=None):
        o=np.zeros_like(s.VV);n=np.zeros_like(o)
        for i,b in enumerate(s.B):R,t=M[b];w=s.WW[:,i:i+1];o+=w*(s.VV@R.T+t);n+=w*(s.N@R.T)
        return o,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
    def C(s,x):
        z=s.z;C={};k=x[14]
        for f,sp,q in((2,x[1],(x[0],x[2],x[3])),(3,x[5],(x[4],x[6],x[7])),(4,x[15],(x[4]+5+k,x[6]+16+k,x[7]+12)),(5,x[16],(x[4]+8+k*1.3,x[6]+20+k,x[7]+12))):
            C[f'finger{f}-1'+z]=[(s.n0,s.sp[f]+sp),(s.fa[f],q[0])];C[f'finger{f}-2'+z]=[(s.fa[f],q[1])];C[f'finger{f}-3'+z]=[(s.fa[f],q[2])]
        w=x[8:11];h=np.linalg.norm(w)+1e-9;C['finger1-1'+z]=[(w/h,h)];C['finger1-2'+z]=[(s.dua,x[11]),(np.cross(s.dua,s.n0),x[13])];C['finger1-3'+z]=[(s.dua,x[12])];return C
    def greep(s,r,toon=False):
        """r: straal van de schacht in dm. geeft de botdraaiingen en de schacht (steunpunt G, richting u omhoog) in de ruststand van de hand"""
        z=s.z;q=s.sch;J=s.J;nom=np.array([24,0,32,12, 30,0,42,18, 0,0,0, 10,15, 0, 12,0,0],F)
        def pen(x):G=x[17:20]*q;u=x[20:23];return G,u/np.linalg.norm(u)
        W0=J['wrist'+z][0]
        def pun(M,b,e=0):R,t=M[b];return R@J[b][e]+t
        cap=[[(f'finger{k}-{j}'+z,j) for j in(1,2,3)] for k in range(1,6)]
        def res(x):
            C=s.C(x);M=s.stand(C);P,N=s.huid(M);G,u=pen(x);R=[]
            e=[];cs=[]
            for k,doel_s in((2,.0),(1,.07),(3,-.13)):
                i=s.pad[k][0];p=P[i];v=p-G;a=v@u;h=v-u*a;d=np.linalg.norm(h);n=N[i];R+=[s.w1*(d-r)/q,(a/q-doel_s)*9];w=(-h/(d+1e-9));R+=[1.1*(1-n@w)];cs.append(w)
            # schacht rust naast de knokkel van de wijsvinger
            a_=pun(M,'finger2-1'+z);b_=pun(M,'finger2-2'+z);K_=a_+(b_-a_)*.22;v=K_-G;a=v@u;h=v-u*a;d=np.linalg.norm(h);e_=d/q-(s.ra[2]*1.05+r)/q;R+=[12*min(0,e_)+7*max(0,e_-.05),2.*min(0,(-(h@s.rad)/(d+1e-9))-.75),2.*min(0,a/q-.5)]
            # niets door de schacht heen
            v=P-G;a=v@u;d=np.linalg.norm(v-a[:,None]*u,axis=1);k=(a>-.6*q)&(d<r+.01);in_=np.where(k,np.maximum(0,r-d),0);R+=[45*math.sqrt((in_**2).sum())/q,45*in_.max()/q]
            # vingers niet door elkaar
            seg={k:[(pun(M,f'finger{k}-{j}'+z),pun(M,f'finger{k}-{j}'+z,1)) for j in(1,2,3)] for k in range(1,6)}
            for a,b,ruim in((1,2,.96),(1,3,.96),(2,3,.90),(3,4,.90),(4,5,.90)):
                for i1,(p1,q1) in enumerate(seg[a]):
                    for j1,(p2,q2) in enumerate(seg[b]):
                        if a>1 and i1==0 and j1==0:continue
                        d=_afst(p1,q1,p2,q2);R.append(14*min(0,d/q-ruim*(s.ra[a]+s.ra[b])/q))
            # ringvinger en pink liggen opgekruld tegen de middelvinger aan
            for a in(3,4):
                for j in(1,2):p1=seg[a][j][1];p2=seg[a+1][j][1];R.append(4*max(0,np.linalg.norm(p1-p2)/q-1.15*(s.ra[a]+s.ra[a+1])/q)/.1*.35)
            # schacht leunt achterover in de holte tussen duim en wijsvinger
            R+=[s.w2*(u@s.d0+.42),.6*s.w2*(u@s.rad-.36)]
            # natuurlijke standen
            h1=np.linalg.norm(x[8:11]);y=x-np.r_[nom,x[17:]];R+=list(y[:8]/np.array([22,14,22,16,22,12,24,18])*.35);R+=list(x[8:11]/38*.35);R+=[y[11]/25*.35,y[12]/22*.35,x[13]/14*.35,y[14]/12*.35,x[15]/14*.35,x[16]/18*.35]
            for v,lo,hi in((h1,0,55),):R.append(.12*(min(0,v-lo)+max(0,v-hi)))
            R.append(.5*(np.linalg.norm(x[20:23])-1));return np.array(R)
        s.w2=6.;best=None;K=(J['finger2-1'+z][0]-W0)
        for st in(0,1,2):
            x=nom.copy();ax=(-.6*s.d0+[.75,.55,.95][st]*s.n0+.12*s.rad);x[8:11]=[(0,0,0),tuple(s.dua*15),tuple(-s.d0*25)][st];M=s.stand(s.C(x));G=pun(M,'finger2-3'+z,1)-s.n0*.10*q+s.rad*.08*q;x=np.r_[x,G/q,ax/np.linalg.norm(ax)];lo_=np.r_[5,-16,10,-8, 8,-13,15,0, -50,-50,-50, -10,-8, -15, -8,-12,-14, np.full(3,-9),-1.5,-1.5,-1.5];hi_=np.r_[55,16,72,35, 60,13,82,42, 50,50,50, 55,60, 15, 32,12,14, np.full(3,9),1.5,1.5,1.5];x=np.clip(x,lo_+1e-3,hi_-1e-3);sch_=np.r_[np.full(17,10.),np.full(3,.1),np.full(3,.2)]
            for s.w1,nn in((12,30),(30,25),(70,30)):L=least_squares(res,x,x_scale=sch_,max_nfev=nn,bounds=(lo_,hi_));x=L.x
            if toon:print('start',st,'fout',round(L.cost,4),np.round(L.x,2))
            if best is None or L.cost<best.cost:best=L
        x=best.x;s.x=x;G,u=pen(x);s.res=res;return s.C(x),G,u,best.cost

def leg(H,C,G,u,punt=.42):
    """draagvlak: het vlak door de punt van de pen waarop de zijkant van de hand rust. geeft punt en normaal in de ruststand van de hand"""
    from scipy.spatial import ConvexHull
    q=H.sch;P,_=H.huid(H.stand(C));tip=G-u*punt*q;w=H.J['wrist'+H.z][0];ring=np.array([w-H.d0*.12*q+(H.n0*math.cos(a)*.24+H.rad*math.sin(a)*.27)*q for a in np.linspace(0,2*np.pi,24)]);X=np.vstack([tip[None],P,ring]);h=ConvexHull(X);best=None
    for f,e in zip(h.simplices,h.equations):
        if 0 in f:
            n=-e[:3];s=n@(H.n0*.82+H.rad*.57)
            if best is None or s>best[0]:best=(s,n)
    return tip,best[1],best[0]
def draaiing(H,n,d,op):
    """draaiing die normaal n op 'op' legt en de vingerrichting, plat gezien, op d"""
    def as3(n,d):n=n/np.linalg.norm(n);a=d-n*(d@n);a/=np.linalg.norm(a);return np.stack([a,n,np.cross(a,n)],1)
    return as3(np.array(op,F),np.array(d,F))@as3(n,H.d0).T

# houding van een lichaam: benen, rug, hoofd, armen en vingers.  maten in poppenmaat (volwassene = .935 hoog), x vooruit, y links, z omhoog
import numpy as np,math
import mh
from mh import *
HG=.935
def eig(V):
    b=V[np.unique(BF[BG=='body'])];return b[:,1].min(),b[:,1].max()-b[:,1].min()
class Mens:
    def __init__(s,V):
        s.V=V;s.y0,s.H=eig(V);s.K=s.H/HG;s.P=Pose(V);s.P.C={};s.J=s.P.J
        P=s.P
        def reken(P=P):
            P.M={}
            for b in BONES:
                p=OUD[b];h=P.J[b][0]
                if p is None:R=P.R.get(b,np.eye(3));P.M[b]=(R,h+P.T-R@h);continue
                Rp,tp=P.M[p];hn=Rp@h+tp
                if b in P.R:R=P.R[b]
                else:
                    R=Rp
                    if b in P.C:
                        for a,q in P.C[b]:R=R@rot(a,math.radians(q))
                P.M[b]=(R,hn-R@h)
            return P
        P.reken=reken
    def w(s,p):x,y,z=p;return np.array([y*s.K,s.y0+z*s.K,x*s.K])          # poppenmaat -> dm
    def r(s,d):x,y,z=d;v=np.array([y,z,x],F);return v/np.linalg.norm(v)
    def buig(s,rug=0,zij=0,draai=0,nek=0):
        for b,k in(('spine05',.10),('spine04',.20),('spine03',.25),('spine02',.25),('spine01',.20)):s.P.C[b]=[((1,0,0),rug*k),((0,0,1),zij*k),((0,1,0),draai*k)]
        for b in('neck01','neck02','neck03'):s.P.C[b]=[((1,0,0),nek/3)]
    def hoofd(s,yaw=0,pitch=0,rol=0):
        s.P.reken();Rn=s.P.M['spine01'][0]
        R=rot((0,1,0),math.radians(yaw))@rot((1,0,0),math.radians(pitch))@rot((0,0,1),math.radians(-rol))
        # nek verdeelt de draaiing
        Q=R@Rn.T
        for i,b in enumerate(('neck01','neck02','neck03')):s.P.R[b]=machtR(Q,(i+1)*.22)@Rn
        s.P.R['head']=R
    def been(s,zij,knie,enkel,voet=None,draai=0):
        """knie: hint, enkel: doel, voet: richting van de voet; alles in poppenmaat"""
        n='.L' if zij>0 else '.R';P=s.P.reken();J=s.J;a=P.punt('upperleg01'+n);k0,e0=J['lowerleg01'+n][0],J['foot'+n][0];h0=J['upperleg01'+n][0];l1=np.linalg.norm(k0-h0);l2=np.linalg.norm(e0-k0);k,e=ik(a,l1,l2,s.w(enkel),s.w(knie))
        def fr(u0,v0,u,v):                                        # draaiing die richting u0 op u legt en knievlak v0 op v
            R=van_naar(u0,u);p=R@v0;p-=u/np.linalg.norm(u)*(p@u)/np.linalg.norm(u);q=v-u*(v@u)/(u@u);p/=np.linalg.norm(p)+1e-9;q/=np.linalg.norm(q)+1e-9;h=math.atan2(np.cross(p,q)@(u/np.linalg.norm(u)),p@q);return rot(u,h)@R
        kn0=np.array([0,0,1.]);m=(a+e)/2;vk=k-m
        if np.linalg.norm(vk)<.12*l1:vk=s.w(knie)-m
        Rd=fr(k0-h0,kn0,k-a,vk);Rs=fr(e0-k0,kn0,e-k,vk)
        for b in('upperleg01','upperleg02'):P.R[b+n]=Rd
        for b in('lowerleg01','lowerleg02'):P.R[b+n]=Rs
        if voet is not None:
            t0=J['foot'+n][1]-J['foot'+n][0];t0=t0*np.array([1,0,1.])  # vlakke voet naar voren
            P.R['foot'+n]=fr(np.array([t0[0],0,t0[2]]),np.array([0,1.,0]),s.r(voet[0]),s.r(voet[1]) if len(voet)>1 else np.array([0,1.,0]))
        P.reken()
    def arm(s,zij,elleb,hand,d=None,n=None,sch=0):
        """elleb: hint, hand: plaats van de pols, d: richting van de vingers, n: kant waar de handrug heen wijst"""
        z='.L' if zij>0 else '.R'
        if sch:s.P.C['clavicle'+z]=[((0,0,1),sch*zij)]
        P=s.P.reken();J=s.J;a=P.punt('upperarm01'+z);a0,e0,p0=J['upperarm01'+z][0],J['lowerarm01'+z][0],J['wrist'+z][0];l1=np.linalg.norm(e0-a0);l2=np.linalg.norm(p0-e0);e,p=ik(a,l1,l2,s.w(hand),s.w(elleb))
        # frame van de onderarm in rust: buigas
        ax0=np.cross(e0-a0,p0-e0);ax0/=np.linalg.norm(ax0)+1e-9;ax=np.cross(e-a,p-e)
        if np.linalg.norm(ax)<.02*l1*l2:ax=np.cross(e-a,np.array([0,0,1.]))*(1)
        ax/=np.linalg.norm(ax)+1e-9
        def fr(u0,v0,u,v):
            A=np.stack([u0/np.linalg.norm(u0),v0,np.cross(u0/np.linalg.norm(u0),v0)],1);B=np.stack([u/np.linalg.norm(u),v,np.cross(u/np.linalg.norm(u),v)],1);return B@np.linalg.inv(A)
        Ro=fr(e0-a0,ax0,e-a,ax);Rf=fr(p0-e0,ax0,p-e,ax)
        P.R['upperarm01'+z]=Ro;P.R['upperarm02'+z]=Ro;P.R['lowerarm01'+z]=Rf;P.R['lowerarm02'+z]=Rf
        # hand
        d0=J['finger3-1'+z][0]-p0;d0/=np.linalg.norm(d0);q0=J['finger2-1'+z][0]-J['finger5-1'+z][0];n0=np.cross(q0,d0)*zij;n0/=np.linalg.norm(n0)      # handrug in rust
        s.hd0=getattr(s,'hd0',{});s.hd0[z]=(d0,n0)
        du=(p-e)/np.linalg.norm(p-e) if d is None else s.r(d)
        if n is None:Rh=van_naar(Rf@d0,du)@Rf
        else:
            nn=s.r(n);nn=nn-du*(nn@du);nn/=np.linalg.norm(nn);n0_=n0-d0*(n0@d0);n0_/=np.linalg.norm(n0_);Rh=np.stack([du,nn,np.cross(du,nn)],1)@np.stack([d0,n0_,np.cross(d0,n0_)],1).T
        # draaiing van de onderarm: verdeel de slag over het tweede stuk
        u=(p-e)/np.linalg.norm(p-e);Q=Rh@Rf.T;tw=twist(Q,u);P.R['lowerarm02'+z]=rot(u,tw*.55)@Rf;P.R['lowerarm01'+z]=rot(u,tw*.12)@Rf;P.R['wrist'+z]=Rh;P.reken();return p
    def vingers(s,zij,soort='open',k=1.):
        z='.L' if zij>0 else '.R';J=s.J;d0,n0=s.hd0[z];lat=np.cross(d0,n0)           # buigen om deze as: vingers naar de handpalm
        T=dict(open=(8,12,8,12,2),los=(24,38,22,16,10),vuist=(62,78,50,34,30),wijs=(70,82,50,30,26),schrijf=(38,52,28,26,20),plat=(2,4,3,6,0),over=(18,24,14,20,8),boek=(24,34,20,28,10))[soort]
        dicht=dict(open=.45,los=.40,vuist=.15,wijs=.3,schrijf=.3,plat=.22,over=.12,boek=.35)[soort]
        def spreid(f):
            v=J[f'finger{f}-2'+z][0]-J[f'finger{f}-1'+z][0];v=v-n0*(v@n0);return -math.degrees(math.atan2(np.cross(d0,v)@n0,d0@v))*(1-dicht)
        for f in range(2,6):
            q=T[0]*k*(1+.07*(f-2)),T[1]*k*(1+.05*(f-2)),T[2]*k
            if soort=='wijs' and f==2:q=(4,8,5)
            if soort=='schrijf' and f==2:q=(26,38,16)
            for i,g in enumerate(q):s.P.C[f'finger{f}-{i+1}'+z]=[(lat,-g if zij*0+1 else g)]+([(n0,spreid(f))] if i==0 else [])
        # duim naar binnen
        du=J['finger1-3'+z][0]-J['finger1-1'+z][0];du/=np.linalg.norm(du);a1=np.cross(du,n0);a1/=np.linalg.norm(a1)
        s.P.C['finger1-1'+z]=[(d0,-T[3]*.8*zij),(a1,T[4]*.3)];s.P.C['finger1-2'+z]=[(np.cross(du,np.cross(d0,n0)*0+n0),-T[4]*.6)];s.P.C['finger1-3'+z]=[(np.cross(du,n0),-T[4]*.8)];s.P.reken()
def twist(Q,u):
    c=(np.trace(Q)-1)/2;q=np.array([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]]);w=math.sqrt(max(1e-12,1+np.trace(Q)))/2;v=q/(4*w);return 2*math.atan2(v@u,w)
def logR(R):
    c=np.clip((np.trace(R)-1)/2,-1,1);h=math.acos(c)
    if h<1e-6:return np.array([0,1.,0]),0.
    if h>math.pi-1e-3:
        w,v=np.linalg.eigh((R+R.T)/2);return v[:,2],h
    a=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(h));return a,h
def machtR(R,k):a,h=logR(R);return rot(a,h*k)
def tussen(P,k):
    """tussenstand k (0 = rust, 1 = houding): zelfde skelet, alle botten draaien geleidelijk mee"""
    M={}
    for b in BONES:
        p=OUD[b];h=P.J[b][0];R=machtR(P.M[b][0],k)
        if p is None:M[b]=(R,h+(P.M[b][0]@h+P.M[b][1]-h)*k-R@h)
        else:Rp,tp=M[p];hn=Rp@h+tp;M[b]=(R,hn-R@h)
    return M
def huid(M,V,W):
    o=np.zeros_like(V)
    for i,b in enumerate(BONES):
        w=W[:,i];m=w>1e-5
        if m.any():R,t=M[b];o[m]+=w[m,None]*(V[m]@R.T+t)
    return o
# ---------- kant-en-klare houdingen voor de benen
def benen(m,pose,var=0.):
    P=m.P;J=m.J;K=m.K;hy=(J['upperleg01.L'][0][1]-m.y0)/K;hb=J['upperleg01.L'][0][0]/K;th=np.linalg.norm(J['lowerleg01.L'][0]-J['upperleg01.L'][0])/K;sh=np.linalg.norm(J['foot.L'][0]-J['lowerleg01.L'][0])/K;en=(J['foot.L'][0][1]-m.y0)/K
    rz=J['upperleg01.L'][0][2]/K
    def heup(x,z):P.T=np.array([0,(z-hy)*K,(x-rz)*K])
    if pose=='sta':
        heup(0,hy-.006);m.been(1,(.3,hb+.02,.25),(.012+.02*var,hb+.010,en),((1,.16,0),));m.been(-1,(.3,-hb-.03,.25),(-.012+.05*max(0,var),-hb-.022,en),((1,-.24,0),))
    elif pose=='loop':
        heup(.006,hy-.018);m.been(-1,(.4,-hb,.25),(.105,-hb+.006,en+.006),((1,-.06,.10),));m.been(1,(.3,hb,.2),(-.118,hb-.004,en+.034),((1,.05,-.42),))
    elif pose=='buig':heup(-.012,hy-.010);m.been(1,(.3,hb,.25),(.012,hb+.006,en),((1,.10,0),));m.been(-1,(.3,-hb,.25),(.0,-hb-.010,en),((1,-.12,0),))
    elif pose=='zit':z=.335;heup(-.03,z);k=math.sqrt(max(0,th*th-(z-sh-en)**2)) if th>abs(z-sh-en) else th;m.been(1,(.5,hb+.03,.5),(-.03+k-.005,hb+.018,en),((1,.12,0),));m.been(-1,(.5,-hb-.03,.5),(-.03+k+.012,-hb-.018,en),((1,-.12,0),))
    elif pose=='kniel':
        z=en+.098;heup(-.060,z);zk=.047;k=math.sqrt(th*th-(z-zk)**2)
        for y in(1,-1):m.been(y,(.6,y*(hb+.045),.12),(-.060+k-sh*.985,y*(hb-.004),.040),((-1,-y*.10,.02),(.02,0,-1)))
    elif pose=='kleermaker':
        z=.088;heup(-.045,z);a=math.radians(47+6*var)
        m.been(1,(.24,.42,.10),(-.045+.150,-.040,.052),((.22,-1,.02),(.45,.15,1)));m.been(-1,(.22,-.42,.10),(-.045+.175,.030,.036),((.18,1,.02),(.45,-.15,1)))
    P.reken()

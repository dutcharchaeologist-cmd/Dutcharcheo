# Houtgesneden, beschilderde figuren uit afstandsfuncties.  x = vooruit, y = links, z = omhoog, volwassene ongeveer 1 hoog.
import numpy as np,json,math
from skimage import measure
import fast_simplification as fsi
F=np.float32;A=lambda *v:np.array(v,F);nl=np.linalg.norm
def cap(P,a,b,ra,rb=None):
    a,b=A(*a),A(*b);rb=ra if rb is None else rb;ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab+1e-9),0,1);return nl(P-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
def ell(P,c,r):
    q=P-A(*c);r=A(*r);k0=nl(q/r,axis=1);k1=nl(q/(r*r),axis=1);return k0*(k0-1)/np.maximum(k1,1e-6)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def U(k,*d):
    r=d[0]
    for q in d[1:]:r=smin(r,q,k)
    return r
def draai(yaw=0,pitch=0,rol=0):   # kolommen: vooruit, links, omhoog
    y,p,r=map(math.radians,(yaw,pitch,rol));cy,sy,cp,sp,cr,sr=math.cos(y),math.sin(y),math.cos(p),math.sin(p),math.cos(r),math.sin(r)
    Rz=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]]);Ry=np.array([[cp,0,sp],[0,1,0],[-sp,0,cp]]);Rx=np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]]);return (Rz@Ry@Rx).astype(F)
class Fig:
    def __init__(s):s.d=[];s.g='lijf';s.piv={'lijf':(0,0,0)}
    def groep(s,naam,piv=None):
        s.g=naam
        if piv is not None:s.piv[naam]=tuple(float(q) for q in piv)
        return s
    def deel(s,naam,kleur,f,lo,hi,h=.0062,n=3000,ruw=.6,pat=None,slijt=1.):s.d.append(dict(naam=naam,kleur=kleur,f=f,lo=A(*lo),hi=A(*hi),h=h,n=n,ruw=ruw,pat=pat,slijt=slijt,g=s.g))
    def alles(s,P):
        r=np.full(len(P),1e3,F)
        for d in s.d:
            m=np.all((P>d['lo']-.03)&(P<d['hi']+.03),axis=1)
            if m.any():r[m]=np.minimum(r[m],d['f'](P[m]))
        return r
    def bouw(s,schaal=1.):
        V=[];N=[];C=[];X=[];K2=[];PT=[];G_=[];tot=0;STOF=('mouw','gewaad','hemd','boven','broek','rok','jas','vest','voorpand','sjaal','gordel','kraag','doek','tulband','kapje');s.d.sort(key=lambda d:list(s.piv).index(d['g']));rng=np.random.default_rng(3)
        for d in s.d:
            hh_=d['h'] if d['naam'] in('hoofd','lippen','mond','oogwit','iris','pupil','glim','ooglid','wenkbrauw') else d['h']/FIJN**.35;d=dict(d,h=hh_);g=[np.arange(d['lo'][k],d['hi'][k]+d['h'],d['h'],dtype=F) for k in range(3)];sh=tuple(len(q) for q in g);G=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3)
            v=np.concatenate([d['f'](G[i:i+400000]) for i in range(0,len(G),400000)]).reshape(sh)
            if v.min()>0 or v.max()<0:print('LEEG',d['naam']);continue
            v=np.pad(v,1,constant_values=.05);p,t,_,_=measure.marching_cubes(v,0.);p=(p-1)*d['h']+d['lo'];p=p.astype(F);t=t[:,::-1].astype(np.int32)
            nn_=d['n'] if d['naam'] in('hoofd','lippen','mond','oogwit','iris','pupil','glim','ooglid','wenkbrauw') else int(d['n']*FIJN)
            if len(t)>nn_:p,t=fsi.simplify(p,t,target_count=nn_,agg=5)
            p=p.astype(F);a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]];fn=np.cross(b-a,c-a);l=nl(fn,axis=1);ok=l>1e-12;t=t[ok];fn=fn[ok];l=l[ok]
            # richting controleren met de afstandsfunctie
            m=(p[t[:,0]]+p[t[:,1]]+p[t[:,2]])/3;fu=fn/l[:,None];test=d['f'](m+fu*.004)-d['f'](m-fu*.004)
            if np.median(test)<0:t=t[:,::-1];fn=-fn;fu=-fu
            vn=np.zeros_like(p);[np.add.at(vn,t[:,k],fn) for k in range(3)];vn/=np.maximum(nl(vn,axis=1),1e-9)[:,None]
            # bolling: hoe scherper de rand, hoe meer de verf is gesleten; ao uit de hele figuur
            e=.010;kr=np.clip(sum(d['f'](p+vn*0+q*e)+d['f'](p-q*e) for q in np.eye(3,dtype=F))/(e*2.2),-1,1);ao=np.ones(len(p),F)
            for hh,w in((.012,.55),(.035,.55),(.08,.45)):ao*=1-w*np.clip(1-s.alles(p+vn*hh)/hh,0,1)
            fl=t.reshape(-1);nn=vn[fl]*.52+np.repeat(fu,3,0)*.48;nn/=nl(nn,axis=1)[:,None]
            V.append((p[fl]-A(*s.piv[d['g']]))*schaal);G_.append((d['g'],len(fl)));N.append(nn);C.append(np.tile(A(*d['kleur']),(len(fl),1)));pt=d['pat'];K2.append(np.tile(A(*(pt[2] if pt else (0,0,0))),(len(fl),1)));q=(0,0,0,0) if not pt else ((pt[1][0],pt[1][2],-pt[1][1],pt[0]) if pt[0]<3 else (pt[1][0],pt[1][1],-pt[1][2],pt[0]));q=tuple(np.array(q[:3])/(schaal if q[3] in(1,2) else 1))+(q[3],);PT.append(np.tile(A(*q),(len(fl),1)));X.append(np.stack([ao[fl],np.clip(kr[fl],0,1)*d['slijt']*(.10 if d['naam'] in('kraag','schort') else .62 if d['naam'] in STOF else 1.),np.full(len(fl),d['ruw'],F)],1));tot+=len(t)
        s.V,s.N,s.C,s.X,s.K2,s.PT=(np.concatenate(q).astype(F) for q in (V,N,C,X,K2,PT));s.G=[];o=0
        for naam,k in G_:
            if s.G and s.G[-1]['naam']==naam:s.G[-1]['n']+=k
            else:q=A(*s.piv[naam])*schaal;s.G.append(dict(naam=naam,start=o,n=k,piv=[float(q[0]),float(q[2]),float(-q[1])]))
            o+=k
        return tot
    def schrijf(s,pad):
        n=len(s.V);b=s.V[:,[0,2,1]]*A(1,1,-1);m=s.N[:,[0,2,1]]*A(1,1,-1)   # naar y-omhoog
        kop=json.dumps(dict(n=n,groepen=s.G)).encode();kop+=b' '*((-len(kop)-4)%4)
        with open(pad,'wb') as f:
            f.write(np.array([len(kop)],np.int32).tobytes());f.write(kop);f.write(b.astype('<f4').tobytes());f.write(s.PT.astype('<f4').tobytes())
            f.write((m*127).astype(np.int8).tobytes());f.write((np.clip(s.C,0,1)**(1/2.2)*255).astype(np.uint8).tobytes());f.write((np.clip(s.X,0,1)*255).astype(np.uint8).tobytes());f.write((np.clip(s.K2,0,1)**(1/2.2)*255).astype(np.uint8).tobytes())
HUID={'a':(.42,.235,.135),'b':(.31,.165,.09),'c':(.53,.32,.20),'d':(.20,.105,.060),'e':(.68,.46,.33)}
FIJN=1.
def hoofd(fig,H,yaw=0,pitch=0,rol=0,huid='a',dek=None,dekkl=(.8,.76,.66),haar=(.03,.022,.018),haars='kort',baard=None,baardkl=(.05,.045,.04),s=1.,nek=None,dicht=False,schaal=1.,lid=.0128,kz=0.,blik=(0.,0.),lach=.5,vrouw=False,oog=(.055,.026,.012)):
    # lid: hoogte van het bovenste ooglid (hoog = open), kz: blik omlaag, blik: (links, omhoog) in graden
    open_=not dicht and lid>.0112;half=not dicht and not open_
    R=draai(yaw,pitch,rol);H=A(*H);k=s;L=lambda f:(lambda P:f(((P-H)@R)/k)*k);lo,hi=H-.15*k,H+.15*k;hk=HUID[huid];df=.0028*k/FIJN**.45;kin=.92 if vrouw else 1.
    OC=lambda y:A(.0560,y*.0262,.0085)
    def schedel(q):
        d=U(.034,ell(q,(-.008,0,.014),(.078,.066,.082)),ell(q,(.018,0,-.042),(.049*kin,.044*kin,.047)));d=smin(d,ell(q,(.052*kin,0,-.074),(.018,.019*kin,.014)),.020)
        for y in(-1,1):
            d=smin(d,ell(q,(.045,y*.034,-.018),(.022,.020,.021)),.020)                                             # wang
            d=smin(d,cap(q,(.0590,y*.036,.0285),(.0685,y*.010,.0265),.0082,.0076),.014)                              # wenkbrauwboog
            d=smax(d,-ell(q,(.0790,y*.0268,.0080),(.0205,.0162,.0108)),.0085)                                        # oogkas
            d=smin(d,smax(ell(q,(-.004,y*.067,-.002),(.017,.0078,.024)),-ell(q,(.002,y*.0760,.000),(.0095,.0050,.0150)),.003),.006)
        d=smin(d,U(.008,cap(q,(.0660,0,.0200),(.0800,0,-.0085),.0052,.0070),ell(q,(.0812,0,-.0120),(.0085,.0082,.0078))),.0095)
        for y in(-1,1):d=smin(d,ell(q,(.0745,y*.0092,-.0148),(.0082,.0060,.0062)),.0055);d=smax(d,-ell(q,(.0795,y*.0050,-.0205),(.0042,.0026,.0028)),.0016)
        d=smin(d,ell(q,(.0625,0,-.0385),(.0125,.0238,.0112)),.012)                                                    # mondheuvel
        return smax(d,-ell(q,(.0765,0,-.0262),(.0030,.0022,.0050)),.003)
    fig.deel('hoofd',hk,L(schedel),lo,hi,df,int(5600*FIJN**1.2),.50,None,.30)
    ho=.0024*lach;lip=tuple(np.array(hk)*(.98,.62,.57)+(.030,.006,.006));lx=.0762
    def huidx(y,z):                                             # waar ligt de huid op deze plek
        x=np.linspace(.050,.100,400);w=schedel(np.stack([x,np.full(400,y),np.full(400,z)],1).astype(F));i=np.where(w<0)[0];return float(x[i[-1]]) if len(i) else .07
    zh=-.0386+ho*1.5;M=lambda y,z,d:(huidx(y,z)+d,y,z)
    B3=[(M(y*.0205,zh+.0004,-.0003),M(y*.0066,-.0352,.0012)) for y in(-1,1)];B4=(M(-.0060,-.0357,.0012),M(.0060,-.0357,.0012));O3=[(M(y*.0192,zh-.0008,-.0004),M(y*.0078,-.0427,.0010)) for y in(-1,1)];O4=(M(-.0075,-.0430,.0010),M(.0075,-.0430,.0010))
    M3=[(M(y*.0216,zh+.0002,.0004),M(y*.0070,-.0391,.0022)) for y in(-1,1)];M4=(M(-.0070,-.0391,.0022),M(.0070,-.0391,.0022))
    def bov(q):return U(.0030,*[cap(q,p0,p1,.0013,.0026) for p0,p1 in B3],cap(q,*B4,.0023))
    def ond(q):return U(.0040,*[cap(q,p0,p1,.0012,.0030) for p0,p1 in O3],cap(q,*O4,.0031))
    mx=int(1100*FIJN)
    fig.deel('lippen',lip,L(bov),H-.10*k,H+.10*k,.0013*k,mx,.42,None,.05);fig.deel('lippen',tuple(np.array(lip)*1.06),L(ond),H-.10*k,H+.10*k,.0013*k,mx,.36,None,.05)
    fig.deel('mond',(.020,.008,.006),L(lambda q:U(.0018,*[cap(q,p0,p1,.0006,.0010) for p0,p1 in M3],cap(q,*M4,.0010))),H-.10*k,H+.10*k,.0009*k,600,.6,None,0.)
    by,bp=blik if open_ else (0.,-22.);cy,sy_,cp,sp=math.cos(math.radians(by)),math.sin(math.radians(by)),math.cos(math.radians(bp)),math.sin(math.radians(bp));gd=A(cy*cp,sy_*cp,sp);g1=A(-sy_,cy,0.);g2=np.cross(gd,g1)
    for y in(-1,1):
        o=OC(y);c=H+R@(o*k)
        if not dicht:
            GL=lambda q,o=o:np.stack([(q-o)@gd,(q-o)@g1,(q-o)@g2],1)
            fig.deel('oogwit',(.70,.655,.575),L(lambda q,o=o:nl(q-o,axis=1)-.0128),c-.018*k,c+.018*k,.0013*k,int(700*FIJN),.22,None,0.)
            fig.deel('iris',oog,L(lambda q,GL=GL:ell(GL(q),(.0104,0,0),(.0032,.0068,.0068))),c-.018*k,c+.018*k,.0009*k,int(420*FIJN),.12,None,0.)
            fig.deel('pupil',(.006,.005,.005),L(lambda q,GL=GL:ell(GL(q),(.0113,0,0),(.0026,.0033,.0033))),c-.018*k,c+.018*k,.0007*k,int(260*FIJN),.08,None,0.)
            fig.deel('glim',(.95,.95,.95),L(lambda q,GL=GL:ell(GL(q),(.0128,.0021,.0023),(.0014,.0012,.0012))),c-.018*k,c+.018*k,.0004*k,120,.3,None,0.)
        bo=.0030 if open_ else (-.0022 if half else -.0040);lk=tuple(np.array(hk)*(.93,.88,.84))
        fig.deel('ooglid',lk,L(lambda q,o=o,bo=bo:smax(nl((q-o)*A(1,.94,1),axis=1)-.0140,-((q-o)[:,2]-bo-.10*((q-o)[:,0]-.012)+7.*((q-o)[:,1])**2*(1 if open_ else -1)),.0009)),c-.020*k,c+.020*k,.0012*k,int(620*FIJN),.5,None,.05)
        fig.deel('ooglid',tuple(np.array(hk)*(.96,.92,.90)),L(lambda q,o=o:smax(nl((q-o)*A(1,.94,1),axis=1)-.0138,(q-o)[:,2]+(.0050 if open_ else .0062)-6.*((q-o)[:,1])**2,.0009)),c-.020*k,c+.020*k,.0012*k,int(520*FIJN),.5,None,.05)
        if not vrouw or True:
            wk=haar if max(haar)<.45 else (.34,.31,.27);dw=.0016 if vrouw else .0021
            fig.deel('wenkbrauw',wk,L(lambda q,y=y:U(.003,cap(q,(.0738,y*.0130,.0322),(.0706,y*.0270,.0352),dw*.9,dw),cap(q,(.0706,y*.0270,.0352),(.0590,y*.0420,.0290),dw,dw*.5))),c-.03*k,c+.045*k,.0011*k,int(420*FIJN),.7,None,.0)
    if haars and dek not in('tulband',):
        gol=(lambda q:.0042*np.sin(q[:,0]*175)*np.sin(q[:,1]*175)*np.sin(q[:,2]*175+1)+.0018*np.sin(q[:,0]*390+1)*np.sin(q[:,1]*390)*np.sin(q[:,2]*390)) if haars=='krul' else (lambda q:.0018*np.sin(np.arctan2(q[:,1],q[:,0]+.02)*42+q[:,2]*60))
        dik=.0065 if haars=='kort' else .010 if haars=='krul' else .013;kapt=(lambda q:q[:,2]-.040) if dek in('doek','hoed','punthoed','kapje','kufi','hoog','pet','fez','kappie') else (lambda q:np.full(len(q),-1.,F));fig.deel('haar',haar,L(lambda q:np.maximum(smax(ell(q,(-.010,0,.016),(.079+dik,.067+dik,.083+dik))+gol(q),q@A(.80,0,-.60)-(.030 if haars!='lang' else .040)+(.012 if haars=='lok' else .010 if haars=='krul' else 0),.010),kapt(q))),lo,hi,.0030*k,2600,.75,None,.15)
        if haars=='lok':
            lk=lambda q:U(.012,cap(q,(-.045,0,-.01),(-.052,0,-.088),.048,.038),*[cap(q,(-.012,y*.068,.018),(-.010,y*.074,-.082),.021,.017) for y in(-1,1)])+.0030*np.sin(q[:,2]*120+np.sin(np.arctan2(q[:,1],q[:,0]+.02)*7)*2.2)+gol(q)*.6
            fig.deel('haarnek',haar,L(lk),lo,hi,.0030*k,2600,.75,None,.15)
        if haars=='lang':fig.deel('haarnek',haar,L(lambda q:cap(q,(-.045,0,-.02),(-.055,0,-.085),.046,.036)+gol(q)),lo,hi,.0032*k,1200,.75,None,.15)
    if baard and baard!='snor':
        gr=lambda q:.0022*np.sin(q[:,1]*330+q[:,2]*60);ln={'kort':.030,'half':.062,'lang':.105}[baard]
        fig.deel('baard',baardkl,L(lambda q:smax(U(.012,ell(q,(.040,0,-.050-ln*.35),(.043,.049,.030+ln*.62)),cap(q,(.022,-.054,-.012),(.030,-.043,-.055),.013),cap(q,(.022,.054,-.012),(.030,.043,-.055),.013),cap(q,(.074,-.020,-.0325),(.080,0,-.0270),.0062),cap(q,(.074,.020,-.0325),(.080,0,-.0270),.0062))+gr(q),-ell(q,(.086,0,-.0425),(.020,.0185,.0095)),.005)),H-.22*k,H+.13*k,.0030*k,2600,.8,None,.2)
    if baard=='snor':
        fig.deel('baard',baardkl,L(lambda q:U(.003,*[cap(q,(.0755,y*.0035,-.0290),(.0700,y*.0240,-.0345),.0046,.0022) for y in(-1,1)])+.0008*np.sin(q[:,1]*520)),H-.10*k,H+.10*k,.0016*k,700,.8,None,.1)
    if dek=='tulband':
        def tul(q):
            r=ell(q,(-.008,0,.070),(.072,.066,.050))
            for i in range(6):
                a=math.radians((-1)**i*(13+i*2));c,sn=math.cos(a),math.sin(a);y=q[:,1]*c-(q[:,2]-.044-.0088*i)*sn;z=q[:,1]*sn+(q[:,2]-.044-.0088*i)*c;x=q[:,0]+.008;ro=np.sqrt((x/1.10)**2+y*y);r=smin(r,np.sqrt((ro-(.0755-.0035*i))**2+(z*.92)**2)-(.0205-.0008*i)+.0014*np.sin(np.arctan2(y,x)*3+z*420),.0045)
            return smin(r,cap(q,(-.082,.012,.030),(-.095,.030,-.055),.013,.010),.008)
        fig.deel('tulband',dekkl,L(tul),lo-.03,hi+.05,.0032*k,5200,.82)
    if dek=='doek':
        fig.deel('doek',dekkl,L(lambda q:U(.008,smax(ell(q,(-.010,0,.028),(.090,.078,.080))+.0022*np.sin(q[:,2]*210+q[:,0]*70+np.sin(q[:,1]*50)*1.2),q@A(.62,0,-.785)-.012,.006),cap(q,(-.090,.006,.006),(-.108,.020,-.030),.013,.007),cap(q,(-.090,-.006,.006),(-.104,-.024,-.034),.012,.006))),lo,hi,.0032*k,3600,.82)
    if dek=='punthoed':
        def ph(q):
            ro=np.sqrt(q[:,0]**2+q[:,1]**2);z=q[:,2]-.052;pr=.118*np.exp(-ro/.052)+.012*(1-ro/.20);return np.maximum(np.abs(z-pr)*.62-.0038,ro-.195)+.0010*np.sin(ro*620)+.0006*np.sin(np.arctan2(q[:,1],q[:,0])*46)
        fig.deel('punthoed',dekkl,L(ph),H-(.23*k,.23*k,.06*k),H+(.23*k,.23*k,.24*k),.0036*k,5200,.8)
    if dek=='hoed':
        def hd(q):
            ro=np.sqrt(q[:,0]**2+q[:,1]**2);z=q[:,2]-.050;rand=np.maximum(np.abs(z+.010*np.cos(np.arctan2(q[:,1],q[:,0])*2)*(ro/.14)**2)-.0045,ro-.140);bol=smax(ro-(.086-.22*np.clip(z,0,.10)),np.abs(z-.034)-.034-.010*np.clip(ro/.06,0,1),.016);return smin(rand,bol,.010)
        fig.deel('hoed',dekkl,L(hd),H-(.17*k,.17*k,.03*k),H+(.17*k,.17*k,.18*k),.0036*k,3600,.8)
    if dek=='hoog':                                                  # hoge hoed, negentiende eeuw
        def hh2(q):
            ro=np.sqrt(q[:,0]**2+q[:,1]**2);z=q[:,2]-.050;rand=np.maximum(np.abs(z+.012*np.cos(np.arctan2(q[:,1],q[:,0])*2)*(ro/.12)**2)-.0038,ro-.117);bol=smax(ro-(.083-.06*np.clip(z,0,.07)+.09*np.clip(z-.07,0,.1)),np.abs(z-.066)-.066,.008);return smin(rand,bol,.006)
        fig.deel('hoed',dekkl,L(hh2),H-(.15*k,.15*k,.03*k),H+(.15*k,.15*k,.23*k),.0036*k,3600,.45)
    if dek=='pet':                                                   # platte pet
        def pt_(q):
            ro=np.sqrt((q[:,0]+.006)**2+q[:,1]**2);z=q[:,2]-.052;bol=smax(ro-(.085+.22*np.clip(z,0,.030)-.5*np.clip(z-.034,0,.05)),np.abs(z-.022)-.024,.010);kl_=np.maximum(np.abs(z+.006+.10*(q[:,0]-.06))-.0036,np.sqrt((q[:,0]-.055)**2+q[:,1]**2)-.062);return smin(bol,np.maximum(kl_,.045-q[:,0]),.005)
        fig.deel('hoed',dekkl,L(pt_),H-(.15*k,.15*k,.03*k),H+(.17*k,.15*k,.15*k),.0034*k,3000,.7)
    if dek=='fez':
        fig.deel('kufi',dekkl,L(lambda q:smax(np.sqrt((q[:,0]+.008)**2+q[:,1]**2)-(.0835-.16*(q[:,2]-.045)),np.abs(q[:,2]-.090)-.047,.006)),lo,hi+.04,.0030*k,3600,.8)
        fig.deel('kwast',(.02,.02,.022),L(lambda q:U(.004,cap(q,(-.008,0,.138),(-.070,.0,.137),.0032),cap(q,(-.070,0,.137),(-.088,0,.070),.0036,.0075))),lo,hi+.04,.0030*k,700,.8)
    if dek=='kappie':                                                # witte kap met brede luifel
        def kp(q):
            b=smax(ell(q,(-.014,0,.020),(.096,.084,.094)),q@A(.62,0,-.785)-.030,.006);ro=np.sqrt((q[:,1]*1.0)**2+((q[:,2]-.012)*.95)**2);lf=smax(np.abs(ro-(.090+.20*np.clip(q[:,0]-.02,0,.09)))-.0042,smax(np.abs(q[:,0]-.060)-.045,-.045-q[:,2],.004),.003);return smin(b,lf,.008)+.0012*np.sin(q[:,0]*260)
        fig.deel('doek',dekkl,L(kp),lo-.02,hi+.04,.0032*k,4200,.85)
    if dek=='kapje':
        fig.deel('kapje',dekkl,L(lambda q:smax(ell(q,(-.016,0,.022),(.092,.082,.088))+.0016*np.sin(np.arctan2(q[:,2],-q[:,0]+.02)*30),q@A(.94,0,-.34)-.018,.006)),lo,hi,.0032*k,3000,.85)
    if dek=='kufi':
        fig.deel('kufi',dekkl,L(lambda q:smax(smax(ell(q,(-.008,0,.036),(.0905,.0790,.0880)),.046-.12*q[:,0]-q[:,2],.004),q[:,2]-.112-.02*np.sqrt(np.maximum(0,1-(q[:,0]**2+q[:,1]**2)/.006)),.010)+.0007*np.sin(np.arctan2(q[:,1],q[:,0]+.008)*44)*np.sin(q[:,2]*330)),lo,hi,.0028*k,4200,.85)
    if nek is not None:fig.deel('nek',hk,lambda P:cap(P,tuple(H+R@A(-.012*k,0,-.050*k)),nek,.036*k,.044*k),np.minimum(H,A(*nek))-.07,np.maximum(H,A(*nek))+.07,.0055,500,.55)
def hand(fig,h,d,huid='a',up=(0,0,1),soort='open',s=1.):
    h=A(*h);d=A(*d);d/=nl(d);u=A(*up);u=u-d*(u@d);u/=max(nl(u),1e-6);z=np.cross(u,d);R=np.stack([d,z,u],1);k=s;L=lambda f:(lambda P:f(((P-h)@R)/k)*k)
    def f(q):
        r=ell(q,(.012,0,0),(.026,.0205,.0115))
        for i,(y,l) in enumerate(((-.0148,.030),(-.005,.037),(.005,.035),(.0145,.027))):
            if soort=='vuist' or (soort=='wijs' and i<3):r=smin(r,U(.004,cap(q,(.026,y,.002),(.040,y,-.004),.0062),cap(q,(.040,y,-.004),(.030,y,-.017),.0058)),.0045)
            else:r=smin(r,cap(q,(.026,y*.95,.001),(.028+l,y*1.12,-.005),.0062,.0045),.0045)
        return smin(r,cap(q,(.004,.018,.001),(.030,.030 if soort!='vuist' else .012,-.008),.0072,.0055),.006)
    fig.deel('hand',HUID[huid],L(f),h-.085*k,h+.085*k,.0026*k,1500,.52)

def rok(P,c0,c1,z0,z1,r0,r1,macht=1.,n=11,amp=.014,plat=(1.,1.),fase=0.,golf=1.3):   # klokvorm met plooien
    z=P[:,2];t=np.clip((z-z0)/(z1-z0),0,1);cx=c0[0]+(c1[0]-c0[0])*t;cy=c0[1]+(c1[1]-c0[1])*t;x=(P[:,0]-cx)/plat[0];y=(P[:,1]-cy)/plat[1];ro=np.sqrt(x*x+y*y);th=np.arctan2(y,x);r=r1+(r0-r1)*(1-t)**macht+amp*(1-t)**.7*np.cos(n*th+fase+golf*np.sin(2*th+fase)+t*1.5);hel=1/np.sqrt(1+((r0-r1)/(z1-z0))**2);return smax(smax((ro-r)*hel*.86,z-z1,.02),z0-z,.012)
def strepen(k2,richt,aantal):r=A(*richt);r=r/nl(r)*aantal;return (1,tuple(r),k2)      # aantal strepen per lengte-eenheid
def ruit(k2,aantal):return (2,(aantal,aantal*.35,aantal),k2)
def rondom(k2,n,cx=0.,cy=0.):return (3,(n,cx,cy),k2)                                      # strepen van boven naar beneden rond het lijf
def plooi(P,a=.0022,k=90):return a*(np.sin(P[:,2]*k+np.sin(P[:,0]*31+P[:,1]*23)*1.7)*np.cos(P[:,1]*38+P[:,2]*22)+1.25*np.sin(np.arctan2(P[:,1],P[:,0]+.02)*13+np.sin(P[:,2]*24)*1.6))
def mouw(P,s,e,h,r=(.050,.044,.040)):
    m=smin(cap(P,s,e,r[0],r[1]),cap(P,e,h,r[1],r[2]),.018);ba=A(*h)-A(*s);t=np.clip(((P-A(*s))@ba)/(ba@ba),0,1);w=np.exp(-((nl(P-A(*e),axis=1))/.055)**2);return m+.0024*np.sin(((P-A(*s))@(ba/nl(ba)))*150+np.sin(P[:,1]*60)*1.5)*(.25+w)+.0012*np.sin(P@A(140,60,-90))

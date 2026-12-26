# dier.py : langhoornvee en vetstaartschapen. vorm uit afstandsvelden (in meters, x vooruit, y omhoog, z opzij), loopgang met voeten die stilstaan -> .mens met lus
import sys,os,json,math,time,numpy as np
from skimage import measure
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
F=np.float32;NF=16;M2E=1/1.83                                          # meter -> poppenmaat (mens van 1.72 m = .94)
class Veld:
    """halve ruimte z>=0; alles wordt gespiegeld"""
    def __init__(s,lo,hi,h):s.h=h;s.lo=np.array(lo,float);s.g=[np.arange(lo[i],hi[i]+h/2,h).astype(F) for i in range(3)];s.D=np.full([len(q) for q in s.g],.2,F)
    def _vak(s,lo,hi):return tuple(slice(max(0,int((lo[i]-s.lo[i])/s.h)),max(0,int((hi[i]-s.lo[i])/s.h)+2)) for i in range(3))
    def op(s,f,lo,hi,k,af=False):
        m=k+.05;v=s._vak(np.array(lo)-m,np.array(hi)+m);X,Y,Z=[s.g[i][v[i]] for i in range(3)]
        if min(len(X),len(Y),len(Z))==0:return
        d=f(X[:,None,None],Y[None,:,None],Z[None,None,:]);D=s.D[v]
        if af:d=-d;h=np.clip(.5-.5*(D-d)/k,0,1);s.D[v]=D+(d-D)*h+k*h*(1-h)
        else:h=np.clip(.5+.5*(D-d)/k,0,1);s.D[v]=D+(d-D)*h-k*h*(1-h)
    def E(s,c,r,k=.03,h=0.,af=False,R=None):
        """bolvorm met drie stralen, gedraaid over h graden in het zijvlak (of met een eigen draaimatrix)"""
        c=np.array(c,float);r=np.array(r if np.ndim(r) else [r]*3,float)
        if R is None:a=math.radians(h);R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
        e=np.sqrt(((R*r[None])**2).sum(1))
        def f(X,Y,Z):
            p=(X-c[0],Y-c[1],Z-c[2]);q=[R[0,i]*p[0]+R[1,i]*p[1]+R[2,i]*p[2] for i in range(3)];k0=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)))+1e-6;k1=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-6;return (k0*(k0-1)/k1).astype(F)
        s.op(f,c-e,c+e,k,af)
    def C(s,a,b,ra,rb,k=.03,zs=1.,af=False):
        """kegel met ronde einden; zs<1 drukt hem plat"""
        a=np.array(a,float);b=np.array(b,float);u=b-a;u2=u.copy();u2[2]/=zs;L=(u2@u2)+1e-9;m=max(ra,rb)
        def f(X,Y,Z):
            p=[X-a[0],Y-a[1],(Z-a[2])/zs];t=np.clip((p[0]*u2[0]+p[1]*u2[1]+p[2]*u2[2])/L,0,1);return ((np.sqrt((p[0]-t*u2[0])**2+(p[1]-t*u2[1])**2+(p[2]-t*u2[2])**2)-(ra+(rb-ra)*t))*(.5+.5*zs)).astype(F)
        s.op(f,np.minimum(a,b)-m,np.maximum(a,b)+m,k,af)
    def keten(s,P,r,k=.03,zs=1.):[s.C(P[i],P[i+1],r[i],r[i+1],k,zs) for i in range(len(P)-1)]
    def vlak(s,y=0.):s.D=np.maximum(s.D,(y-s.g[1])[None,:,None])
    def net(s):
        D=np.concatenate([s.D[:,:,1:][:,:,::-1],s.D],2);o=np.array([s.lo[0],s.lo[1],-s.g[2][-1]]);D=np.pad(D,1,constant_values=.2);v,t,_,_=measure.marching_cubes(D,0.);s.vol=D;s.o=o-s.h;return v*s.h+s.o,t.copy()
    def meet(s,p):return map_coordinates(s.vol,((p-s.o)/s.h).T,order=1,mode='nearest')
    def normaal(s,p,e=None):
        e=e or s.h*1.2;g=np.stack([s.meet(p+np.eye(3)[i]*e)-s.meet(p-np.eye(3)[i]*e) for i in range(3)],1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    def ao(s,p,n):
        a=np.zeros(len(p));w=0
        for d in(.02,.045,.09,.17):a+=np.clip(s.meet(p+n*d)/d,0,1);w+=1
        return np.clip(.25+.80*a/w,0,1)*np.clip(.72+.28*(n[:,1]*.5+.5)+.0*p[:,1],0,1)
class Kop:
    """assenstelsel van de kop: a = van kruin naar snuit, b = naar boven uit het voorhoofd"""
    def __init__(s,top,hoek):s.t=np.array(top,float);h=math.radians(hoek);s.h=hoek;s.u=np.array([math.cos(h),math.sin(h),0]);s.v=np.array([-math.sin(h),math.cos(h),0])
    def __call__(s,a,b,z=0.):return s.t+s.u*a+s.v*b+np.array([0,0,z])
# ---------- het rund
STAART=[(-.900,1.215,0),(-.950,1.120,0),(-.968,.95,0),(-.965,.78,0),(-.958,.62,0)]
RJ=dict(schoft=(.44,1.27,.10),schouder=(.700,.920,.155),elleboog=(.565,.765,.160),knie=(.603,.430,.149),kogel=(.600,.160,.146),teen=(.668,0.,.146),
 heup=(-.600,1.020,.130),kniev=(-.440,.790,.155),hak=(-.775,.525,.138),kogela=(-.742,.160,.146),teena=(-.674,0.,.146),hals=(.70,1.10,0),kop=(1.17,1.40,0),st0=(-.905,1.215,0),st1=(-.960,.90,0),st2=(-.955,.60,0))
def rund_vorm(h=.010,koe=True,bult=1.,kopstand=(1.185,1.455,-47),kwab=1.,buik=1.,hoorn=True):
    v=Veld((-1.08,-.02,0.),(1.66,1.60,.40),h);E,C=v.E,v.C
    # romp
    E((.12,.985,0),(.62,.335,.245),.06);E((-.08,.900,0),(.56,.300*buik,.278*buik),.10);E((.56,.880,0),(.23,.270,.165),.09);C((.46,1.215,0),(-.44,1.225,0),.088,.088,.07);E((-.20,1.185,0),(.30,.070,.175),.07)
    E((-.62,1.085,0),(.30,.185,.185),.08);E((-.425,1.190,.150),(.095,.050,.052),.12,h=-10);E((-.880,1.095,.082),.038,.055);C((-.48,1.268,0),(-.905,1.205,0),.044,.034,.055);E((-.345,1.040,.313),(.130,.120,.055),.100,af=True)
    for i in range(6):x=-.16+.088*i;C((x+.02,1.12,.186),(x-.030,.90,.242),.006,.002,.055)                                     # ribben, heel licht
    C((.62,1.292,0),(.28,1.282,0),.052,.044,.06);
    if bult:E((.63,1.318,0),(.185,.105*bult,.070),.07)
    # schouder en bovenarm
    E((.560,1.055,.140),(.125,.270,.068),.11,h=-34);E((.695,.925,.135),(.080,.095,.058),.09);E((.545,.870,.165),(.150,.120,.060),.08,h=30);C((.45,1.235,.085),(.59,1.03,.158),.022,.016,.06)
    # hals en kwab
    C((.60,1.100,0),(1.115,1.345,0),.225,.128,.08,zs=.60);C((.70,1.245,0),(1.13,1.430,0),.080,.075,.08,zs=.85)
    C((1.075,1.190,0),(.925,.960,0),.058,.085*kwab,.055,zs=.20);C((.925,.960,0),(.780,.700,0),.085*kwab,.070*kwab,.055,zs=.22);C((.780,.700,0),(.600,.630,0),.070*kwab,.050,.07,zs=.35)
    # voorbeen
    J=RJ;C((.580,.810,.156),(.602,.460,.150),.080,.041,.075);E((.592,.690,.176),(.062,.125,.040),.035);E((.560,.735,.150),(.055,.075,.045),.04);E((.607,.428,.149),(.046,.058,.044),.022);C((.605,.395,.148),(.603,.185,.146),.0285,.0265,.018);C((.572,.390,.148),(.576,.185,.146),.0135,.0130,.014);E((.600,.160,.146),(.039,.036,.037),.018)
    # achterbeen
    E((-.625,.930,.135),(.215,.255,.105),.07,h=-14);C((-.760,.990,.118),(-.655,.720,.140),.110,.072,.06);E((-.440,.830,.150),(.080,.110,.050),.09);C((-.455,.790,.150),(-.735,.550,.141),.088,.041,.075);C((-.690,.790,.135),(-.828,.590,.138),.026,.0165,.030);C((-.600,.760,.140),(-.795,.560,.138),.075,.030,.035,zs=.30);E((-.768,.518,.138),(.048,.066,.038),.025);E((-.826,.566,.138),.0215,.022);C((-.762,.470,.139),(-.746,.190,.146),.0335,.0280,.020);C((-.798,.480,.139),(-.776,.190,.146),.0145,.0135,.015);E((-.742,.160,.146),(.038,.036,.037),.018)
    # koten en gespleten hoeven
    for x in(0.,-1.342):
        C((.606+x,.150,.146),(.632+x,.085,.146),.0305,.0350,.016)
        for z in(-1,1):E((.560+x,.142,.146+z*.018),(.014,.018,.011),.010);C((.628+x,.072,.146+z*.0205),(.652+x,.034,.146+z*.0235),.0285,.0310,.012);C((.612+x,.012,.146+z*.0225),(.660+x,.008,.146+z*.0235),.0290,.0275,.016)
        E((.690+x,.020,.146),(.060,.055,.0040),.006,af=True)
    if koe:E((-.500,.690,0),(.135,.085,.095),.06);[E((-.500+dx,.605,.045),(.012,.026,.012),.012) for dx in(-.05,.05)]
    else:C((-.08,.590,0),(-.22,.625,0),.022,.030,.05)
    # kop
    q=Kop(kopstand[:2]+(0,),kopstand[2]);H=q.h;E(q(.100,-.088),(.140,.086,.108),.045,H);C(q(.13,-.080),q(.420,-.076),.092,.068,.045,zs=1.03);C(q(.08,-.200,.045),q(.350,-.150,.026),.046,.032,.040);E(q(.125,-.158,.066),(.092,.082,.036),.040,H);C(q(.03,-.115),q(-.07,-.150),.090,.098,.09,zs=.8)
    E(q(.440,-.078),(.056,.064,.086),.032,H);E(q(.425,-.130),(.050,.024,.050),.020,H);E(q(.465,-.052),(.034,.028,.074),.02,H)
    E(q(.150,-.030,.086),(.050,.020,.022),.022,H);E(q(.176,-.058,.098),(.030,.024,.012),.012,H);E(q(.176,-.056,.106),(.0235,.0170,.016),.007,H,af=True)   # oogkas
    E(q(.4950,-.050,.045),(.012,.018,.0120),.008,H-25,af=True);E(q(.484,-.066,.058),(.017,.007,.006),.006,H-40,af=True);C(q(.488,-.112,.004),q(.355,-.124,.054),.0038,.0034,.007,af=True)
    E(q(.002,-.030,.076),(.038,.038,.032),.03,H)
    # oor: naar opzij, iets naar achter en omlaag, hol aan de voorkant
    l=np.array([-.22,-.20,.955]);l/=np.linalg.norm(l);n=np.array([.86,.42,.29]);n-=l*(n@l);n/=np.linalg.norm(n);Ro=np.stack([np.cross(n,l),n,l],1);o=q(.040,-.085,.092)
    E(o+l*.090,(.046,.013,.098),.018,R=Ro);C(o,o+l*.04,.024,.026,.02);E(o+l*.098+n*.012,(.034,.010,.080),.008,R=Ro,af=True)
    v.keten(STAART,[.034,.026,.019,.015,.012],.008);C((-.958,.62,0),(-.955,.50,0),.016,.040,.02);C((-.955,.50,0),(-.955,.36,0),.040,.006,.02)
    v.vlak(0.);return v,q
def buis(P,r,n=16,ring=0.):
    """hoorn: buis langs een kromme"""
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];cs=CubicSpline(d,P);m=44;s=np.linspace(0,d[-1],m);c=cs(s);T=cs(s,1);T/=np.linalg.norm(T,axis=1,keepdims=True);x=np.cross(T,[0,0,1.]);bad=np.linalg.norm(x,axis=1)<.1;x[bad]=np.cross(T[bad],[1.,0,0]);x/=np.linalg.norm(x,axis=1,keepdims=True)
    for i in range(1,m):x[i]=x[i-1]-T[i]*(x[i-1]@T[i]);x[i]/=np.linalg.norm(x[i])
    y=np.cross(T,x);rr=np.interp(s/d[-1],np.linspace(0,1,len(r)),r)*(1+ring*np.sin(s*260)*np.clip(1-s/d[-1]*2.2,0,1));a=np.linspace(0,2*np.pi,n,endpoint=False);V=(c[:,None]+x[:,None]*(np.cos(a)[None,:,None]*rr[:,None,None])+y[:,None]*(np.sin(a)[None,:,None]*rr[:,None,None])).reshape(-1,3);N=(x[:,None]*np.cos(a)[None,:,None]+y[:,None]*np.sin(a)[None,:,None]).reshape(-1,3);ix=lambda i,j:i*n+j%n;t=np.array([q for i in range(m-1) for j in range(n) for q in([ix(i,j),ix(i,j+1),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i+1,j)])]);fn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])
    if (fn*N[t[:,0]]).sum()<0:t=t[:,::-1]
    return V,t,N,np.stack([np.tile(a*.02,m),np.repeat(s/d[-1],n)],1)
def bol(c,r,n=18,m=12):
    th=np.linspace(0,2*np.pi,n,endpoint=False);ph=np.linspace(0,np.pi,m);N=np.stack([np.sin(ph)[None]*np.sin(th)[:,None],np.tile(np.cos(ph),(n,1)),np.sin(ph)[None]*np.cos(th)[:,None]],2).reshape(-1,3);ix=lambda i,j:(i%n)*m+j;t=np.array([q for i in range(n) for j in range(m-1) for q in([ix(i,j),ix(i,j+1),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i+1,j)])]);V=N*np.array(r)+np.array(c);fn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])
    if (fn*N[t].mean(1)).sum()<0:t=t[:,::-1]
    return V,t,N,np.zeros((len(V),2))
def dunner(v,t,doel):
    """minder driehoeken met behoud van vorm"""
    import bpy
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    me=bpy.data.meshes.new('m');me.from_pydata(v.tolist(),[],t.tolist());me.update();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);q=o.modifiers.new('d','DECIMATE');q.ratio=min(1,doel/len(t));q.use_collapse_triangulate=True;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.empty(len(e.vertices)*3,F);e.vertices.foreach_get('co',V);e.calc_loop_triangles();T=np.empty(len(e.loop_triangles)*3,np.int32);e.loop_triangles.foreach_get('vertices',T);return V.reshape(-1,3).astype(float),T.reshape(-1,3)

# ---------- geraamte en gang
def pl(*v):return np.array(v,float)
def draai(h):c,s=math.cos(h),math.sin(h);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def hoekv(u):return math.atan2(u[1],u[0])
_dq=np.array([0,.07,.50,.64,.71,.86,.95]);_dh=np.array([7,0,0,-40,-70,-30,4.]);DU=.64
_dvh=Pch(np.r_[_dq-1,_dq,_dq+1],np.r_[_dh]*3 if False else np.r_[_dh,_dh,_dh])
_kn=Pch([-.36,-.20,-.10,0,.58,.64,.79,.90,1.,1.2],[0,62,30,0,0,8,62,30,0,0]);_hk=Pch([-.36,-.22,-.10,0,.20,.50,.64,.78,.90,1.,1.2],[-6,40,16,2,6,-3,-6,40,16,2,6])
def kogelbaan(q,S,rust,teen,voor,lift):
    """plaats van de kogel (enkel) voor de fase van een poot; rust en teen zijn de rustplaatsen"""
    q=q%1.;r=rust-teen
    def staan(q):h=math.radians(float(_dvh(q)));return teen+pl(voor+S*DU/2-S*q,0,0)+draai(h)@r,h
    if q<=DU:return staan(q)
    u=(q-DU)/(1-DU);a,_=staan(DU);b,_=staan(0.);m0=-S*(1-DU)*.2;m1=-S*(1-DU);u2,u3=u*u,u*u*u;x=(2*u3-3*u2+1)*a[0]+(u3-2*u2+u)*m0+(3*u2-2*u3)*b[0]+(u3-u2)*m1;s=u2*(3-2*u);return pl(x,a[1]+(b[1]-a[1])*s+lift*math.sin(math.pi*u)**1.2,a[2]),math.radians(float(_dvh(q)))
def poot(top,J,doel,buig,kant):
    """top -> gewricht 1 -> gewricht 2 -> kogel; buig: extra buiging (rad) in gewricht 2; kant: +1 gewricht 1 wijst naar voren, -1 naar achter"""
    t0,g1,g2,k0=J;a=np.linalg.norm((g1-t0)[:2]);v1=(g2-g1)[:2];v2=(k0-g2)[:2];h1=hoekv(v1);h2=hoekv(v2)+buig;st=np.linalg.norm(v1)*pl(1,0)+np.linalg.norm(v2)*pl(math.cos(h2-h1),math.sin(h2-h1));b=np.linalg.norm(st);f1=hoekv(st)                      # hoek van de staaf ten opzichte van v1
    d=(doel-top)[:2];L=min(np.linalg.norm(d),(a+b)*.9995);L=max(L,abs(a-b)*1.01);hd=hoekv(d);ca=math.acos(np.clip((a*a+L*L-b*b)/(2*a*L),-1,1));ha=hd+kant*ca;e=top[:2]+a*pl(math.cos(ha),math.sin(ha));he=hoekv((top[:2]+L*pl(math.cos(hd),math.sin(hd)))-e);a1=he-f1;g=e+np.linalg.norm(v1)*pl(math.cos(a1),math.sin(a1));a2=a1+(h2-h1);k=g+np.linalg.norm(v2)*pl(math.cos(a2),math.sin(a2))
    return (ha-hoekv((g1-t0)[:2]),pl(*top[:2],0),t0),(a1-h1,pl(*e,0),g1),(a2-hoekv(v2),pl(*g,0),g2),pl(*k,0)
def bot(h,p,r):R=draai(h);r=pl(r[0],r[1],0);return R,p-R@r
BOT=['romp','hals','kop','st1','st2']+[b+z for z in 'LR' for b in('blad','opper','onder','pijp','koot','dij','schenkel','pijpa','koota')]
def gang(J,p,S,schaal=1.,knik=4.,staart=7.,zitdiep=.012):
    """M[bot] = (R,t) in fase p. J = gewrichten in rust"""
    M={};g=lambda n:pl(*J[n]);bob=.010*schaal*math.cos(4*math.pi*(p-.07))-zitdiep*schaal;rol=math.radians(1.3)*math.sin(2*math.pi*(p-.05));st=math.radians(.8)*math.sin(4*math.pi*(p-.2));cx=pl(0,.95*schaal,0);Rx=np.array([[1,0,0],[0,math.cos(rol),-math.sin(rol)],[0,math.sin(rol),math.cos(rol)]]);Rr=Rx@draai(st);tr=cx+pl(0,bob,0)-Rr@cx;M['romp']=(Rr,tr);rp=lambda q:Rr@q+tr
    for z,sg,q0 in(('L',1,0.),('R',-1,.5)):
        sp=lambda n:g(n)*pl(1,1,sg)
        # achterbeen fase q0, voorbeen een kwart pas later
        qa=(p-q0)%1.;qv=(p-q0-.25)%1.
        ka,ha=kogelbaan(qa,S,sp('kogela'),sp('teena'),.045*schaal,.035*schaal);D=poot(rp(sp('heup')),[sp('heup'),sp('kniev'),sp('hak'),sp('kogela')],ka,-math.radians(float(_hk(qa))),1)
        for n,(h,pp,r) in zip(('dij','schenkel','pijpa'),D[:3]):R,t=bot(h,pp,r);M[n+z]=(R,t)
        R,t=bot(ha,D[3],sp('kogela'));M['koota'+z]=(R,t)
        kv,hv=kogelbaan(qv,S,sp('kogel'),sp('teen'),.060*schaal,.040*schaal);zw=(kv[0]-sp('kogel')[0])/(S*DU/2);hb=math.radians(9.)*zw;s0=sp('schoft');R=draai(hb);M['blad'+z]=(Rr@R,rp(s0)-Rr@R@s0);sch=M['blad'+z][0]@sp('schouder')+M['blad'+z][1];D=poot(sch,[sp('schouder'),sp('elleboog'),sp('knie'),sp('kogel')],kv,-math.radians(float(_kn(qv))),-1)
        for n,(h,pp,r) in zip(('opper','onder','pijp'),D[:3]):R,t=bot(h,pp,r);M[n+z]=(R,t)
        R,t=bot(hv,D[3],sp('kogel'));M['koot'+z]=(R,t)
    kn=math.radians(knik)*math.sin(4*math.pi*(p-.12));R=Rr@draai(kn);h0=g('hals');M['hals']=(R,rp(h0)-R@h0);k0=g('kop');R2=Rr@draai(-kn*.35);pk=M['hals'][0]@k0+M['hals'][1];M['kop']=(R2,pk-R2@k0)
    a=math.radians(staart);h=lambda f:a*math.sin(2*math.pi*(p-f));Ry=lambda q:np.array([[1,0,0],[0,math.cos(q),-math.sin(q)],[0,math.sin(q),math.cos(q)]]);s0=g('st0');R=Rr@Ry(h(.0));M['st1']=(R,rp(s0)-R@s0);s1=g('st1');p1=M['st1'][0]@s1+M['st1'][1];R=Rr@Ry(h(.0)+1.3*h(.18))@draai(.05*math.sin(4*math.pi*p));M['st2']=(R,p1-R@s1);return M
def gewichten(v,t,J,dik=1.):
    """hoeveel elk bot aan elk punt trekt: naar afstand, gemeten in botdiktes, daarna gladgestreken"""
    g=lambda n:pl(*J[n]);W=np.zeros((len(v),len(BOT)));ix={b:i for i,b in enumerate(BOT)}
    def seg(b,a,c,r,vz=1.):
        a,c=pl(*a),pl(*c);u=c-a;k=np.clip((v-a)@u/(u@u+1e-9),0,1);d=np.linalg.norm(v-a-k[:,None]*u,axis=1)/(r*dik);W[:,ix[b]]=np.maximum(W[:,ix[b]],vz/(d+.12)**5)
    x0=J['heup'];x1=J['schouder'];ym=(x0[1]+x1[1])/2+.05
    seg('romp',(x0[0]-.10,ym+.10,0),(x1[0]-.12,ym+.04,0),.300);seg('romp',(x0[0]+.15,ym-.06,0),(x1[0]-.22,ym-.08,0),.330);h=g('hals');k=g('kop');seg('hals',h+pl(.04,.03,0),k-pl(.05,.04,0),.170);seg('hals',h+pl(.05,-.25,0),k-pl(.10,.25,0),.110);kk=J.get('snuit',(k[0]+.32,k[1]-.30,0));seg('kop',k+pl(.03,-.02,0),kk,.135);seg('kop',k+pl(-.0,.0,.12),k+pl(-.0,.0,.30),.10);seg('kop',k+pl(-.0,.0,-.12),k+pl(-.0,.0,-.30),.10)
    seg('st1',J['st0'],J['st1'],.050);seg('st2',J['st1'],J['st2'],.050);seg('st2',J['st2'],pl(*J['st2'])-pl(0,.24,0),.060)
    for z,sg in(('L',1),('R',-1)):
        s=lambda n:g(n)*pl(1,1,sg)
        for b,a,c,r in(('blad','schoft','schouder',.105),('opper','schouder','elleboog',.088),('onder','elleboog','knie',.066),('pijp','knie','kogel',.050),('koot','kogel','teen',.055),('dij','heup','kniev',.150),('schenkel','kniev','hak',.078),('pijpa','hak','kogela',.052),('koota','kogela','teena',.055)):seg(b+z,s(a),s(c),r)
    W/=W.sum(1,keepdims=True)
    # links en rechts niet over de middenlijn laten trekken aan de poten
    from scipy.sparse import coo_matrix
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),len(v))).tocsr();dg=np.asarray(A.sum(1)).ravel();dg[dg==0]=1
    n=int(np.clip(26*(len(v)/40000)**.5,6,40))
    for _ in range(n):W=.4*W+.6*(A@W)/dg[:,None]
    return W/W.sum(1,keepdims=True)
def vervorm(M,v,W):
    o=np.zeros_like(v)
    for i,b in enumerate(BOT):
        w=W[:,i];k=w>1e-4
        if k.any():R,t=M[b];o[k]+=w[k,None]*(v[k]@R.T+t)
    return o

# ---------- bouwen en wegschrijven
UIT='/tmp/claude-0/s/482401277063/scratchpad/kaap/mens/afv/'
def ss(x,a,b):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def schrijf(naam,D,S,piv,maat,rustpiv):
    """D: onderdelen met A[F,n,3], N[F,n,3] in meters"""
    B=[];off=0
    def bij(a):
        nonlocal off
        b=a.tobytes();b+=b'\0'*((-len(b))%4);B.append(b);o=off;off+=len(b);return o
    q=M2E*maat;P=[(np.array(x)*q).tolist() for x in piv];nul=[0.,0.,0.];L=dict(F=NF,S=S*q,piv=[dict(hoofd=x,armR=nul,armL=nul) for x in P],hand=[dict(R=nul,L=nul)]*NF,greep=[dict(R=nul,L=nul)]*NF,oog=[nul]*NF,sta=dict(piv=dict(hoofd=(np.array(rustpiv)*q).tolist(),armR=nul,armL=nul),hand=dict(R=nul,L=nul),greep=dict(R=nul,L=nul)));kop=dict(piv=L['piv'][0],hand=L['hand'][0],greep=L['greep'][0],oog=nul,dier=1,lus=L,delen=[])
    for d in D:
        A=d['A']*q;N=d['N'];n=A.shape[1];e=dict(naam=d['naam'],mat=d['mat'],n=n,m=len(d['t'])*3);lo,hi=A.min((0,1)),A.max((0,1));sc=np.maximum((hi-lo)/65000,1e-9);e['lo']=(lo+sc*32500).tolist();e['ls']=sc.tolist();e['lp']=bij(np.round((A-lo)/sc-32500).astype('<i2'));e['ln']=bij((np.clip(N,-1,1)*127).astype('i1'));e['pos']=bij((d['rust']*q).astype('<f4'));e['nor']=bij((np.clip(np.c_[N[0],np.zeros(n)],-1,1)*127).astype('i1'));e['uv']=bij(d['uv'].astype('<f4'));e['idx']=bij(d['t'].astype('<u4'));w=np.zeros((n,4));w[:,1]=np.round(d['wk']*255);w[:,0]=255-w[:,1];e['gew']=bij(w.astype('u1'));e['ex']=bij((np.clip(d['ex'],0,1)*255).astype('u1'));e['sp']=bij((d['stil']*q).astype('<f4'));e['sn']=bij((np.clip(d['stiln'],-1,1)*127).astype('i1'));kop['delen'].append(e)
    j=json.dumps(kop).encode();j+=b' '*((-len(j)-4)%4)
    with open(UIT+naam+'.mens','wb') as h:h.write(np.array([len(j)],'<i4').tobytes());h.write(j);[h.write(b) for b in B]
    print(naam,sum(d['A'].shape[1] for d in D),'punten',sum(len(d['t']) for d in D),'driehoeken',round(os.path.getsize(UIT+naam+'.mens')/1e6,1),'MB',flush=True)
def lusdeel(naam,mat,v,t,N,W,ex,uv,MM,rust=None):
    A=np.stack([vervorm(M,v,W) for M in MM]);n=[]
    for M in MM:
        o=np.zeros_like(N)
        for i,b in enumerate(BOT):o+=W[:,i:i+1]*(N@M[b][0].T)
        n.append(o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-9))
    wk=np.clip(W[:,BOT.index('hals')]*.62+W[:,BOT.index('kop')],0,1);return dict(stil=v,stiln=N,naam=naam,mat=mat,A=A,N=np.stack(n),t=t,uv=uv,ex=ex,wk=wk,rust=v if rust is None else rust)
HOORN={'lier':[(0,0,0),(-.02,-.005,.16),(.02,.05,.33),(.07,.19,.46),(.09,.36,.50)],'wijd':[(0,0,0),(-.05,-.03,.18),(-.07,-.02,.38),(-.02,.07,.58),(.05,.20,.70)],'laag':[(0,0,0),(-.03,-.04,.15),(.04,-.06,.31),(.16,.0,.42),(.25,.12,.44)],'kort':[(0,0,0),(.0,.01,.10),(.05,.05,.19),(.10,.12,.23)]}
def rund(naam,kl,k2,patroon=(0,7.,.5),hoorn='lier',hoornkl=(.50,.42,.30),koe=True,bult=.6,kwab=1.,buik=1.,maat=1.,kop=(1.185,1.455,-47),S=1.24,zaad=1.,snuit=(.045,.032,.028),fijn=22000,kalf=False,hs=1.):
    t0=time.time();v,q=rund_vorm(.0072,koe=koe,bult=bult,kopstand=kop,kwab=kwab,buik=buik);V,T=v.net();J=dict(RJ,snuit=tuple(q(.40,-.08)),kop=tuple(q(-.02,-.09)));MM=[gang(J,i/NF,S,knik=4.) for i in range(NF)]
    vv,tt=dunner(V,T,fijn);N=v.normaal(vv);fn=np.cross(vv[tt[:,1]]-vv[tt[:,0]],vv[tt[:,2]]-vv[tt[:,0]])
    if (fn*N[tt[:,0]]).sum()<0:tt=tt[:,::-1]
    def kenmerk(p,n):
        a=(p-q.t)@q.u;b=(p-q.t)@q.v;z=np.abs(p[:,2]);neus=ss(a,.432,.470)*ss(b,-.135,-.105);lip=ss(a,.40,.45)*ss(b,-.10,-.14)*.7;oc=q(.176,-.058,.092);oog=1-ss(np.linalg.norm(np.c_[p[:,:2],z]-oc,axis=1),.026,.034);o0=q(.040,-.085,.092);l=np.array([-.22,-.20,.955]);l/=np.linalg.norm(l);nn=np.array([.86,.42,.29]);nn-=l*(nn@l);nn/=np.linalg.norm(nn);r=np.c_[p[:,:2],z]-(o0+l*.098);oor=(np.linalg.norm(r,axis=1)<.085)*ss(np.c_[n[:,:2],n[:,2]*np.sign(p[:,2]+1e-9)]@nn,.3,.8)*.55;uier=ss(p[:,1],.665,.63)*(np.abs(p[:,0]+.5)<.16)*(z<.10)*(.85 if koe else 0);hoef=ss(p[:,1],.086,.068);return np.maximum.reduce([neus,lip,oog*.9,oor,uier]),hoef
    huid,hoef=kenmerk(vv,N);W=gewichten(vv,tt,J);mat=dict(soort='vacht',kl=list(kl),kl2=list(k2),snuit=list(snuit),hoef=(.055,.045,.040),pat=int(patroon[0]),p=[float(patroon[1])/1.,float(patroon[2])],zaad=float(zaad),laag=0,been=.60*M2E*maat,maat=maat)
    D=[lusdeel('vacht',mat,vv,tt,N,W,np.stack([v.ao(vv,N),huid,hoef,np.zeros(len(vv))],1),vv[:,:2],MM)]
    # haarrand: vier dunne lagen op een grover model
    v3,t3=dunner(V,T,7000);N3=v.normaal(v3);fn=np.cross(v3[t3[:,1]]-v3[t3[:,0]],v3[t3[:,2]]-v3[t3[:,0]]);t3=t3[:,::-1] if (fn*N3[t3[:,0]]).sum()<0 else t3;h3,f3=kenmerk(v3,N3);kaal=np.maximum(h3,f3);t3=t3[kaal[t3].max(1)<.25];u,i=np.unique(t3,return_inverse=True);v3,N3,t3=v3[u],N3[u],i.reshape(-1,3);W3=gewichten(v3,t3,J);a=(v3-q.t)@q.u;kuif=np.exp(-((a-.02)/.07)**2)*(((v3-q.t)@q.v)>-.06)*(np.abs(v3[:,2])<.09);buikh=ss(v3[:,1],.70,.60)*(np.abs(v3[:,2])<.12)*(v3[:,0]>-.4);staart=ss(v3[:,1],.70,.55)*(v3[:,0]<-.9);L=(.0085+.020*kuif+.010*buikh+.018*staart)*hs;be=ss(v3[:,1],.62,.52)[:,None];st=np.array([-.8,-.6,0])*(1-be)+np.array([0,-1.,0])*be;st=st-N3*(st*N3).sum(1,keepdims=True);A0=v.ao(v3,N3);VV=[];TT=[];EE=[];RR=[];NN=[];WW=[];nl=4
    for j in range(nl):h=(j+1)/nl;VV.append(v3+(N3*h*.75+st*h**1.4*1.1)*L[:,None]);TT.append(t3+j*len(v3));EE.append(np.stack([A0*(.80+.2*h),np.zeros(len(v3)),np.zeros(len(v3)),np.full(len(v3),h)],1));RR.append(v3);NN.append(N3);WW.append(W3)
    D.append(lusdeel('haren',dict(mat,laag=1),np.concatenate(VV),np.concatenate(TT),np.concatenate(NN),np.concatenate(WW),np.concatenate(EE),np.concatenate(RR)[:,:2],MM,np.concatenate(RR)))
    kopw=lambda n:np.eye(len(BOT))[[BOT.index('kop')]*n]
    for z in(1,-1):
        ov,ot,on,ou=bol(q(.176,-.058,.0905*z),.0238,22,14);D.append(lusdeel('oog',dict(soort='glim',kl=[.022,.012,.008]),ov,ot,on,kopw(len(ov)),np.tile([.9,0,0,0],(len(ov),1)),ou,MM))
        if hoorn:b=q(.002,-.028,.070*z);P=[b+np.array(x)*np.array([1,1,z])*hs for x in HOORN[hoorn]];hv,ht,hn,hu=buis(P,[.040,.036,.029,.019,.006] if hoorn!='kort' else [.036,.030,.020,.006],ring=.035);D.append(lusdeel('hoorn',dict(soort='hoorn',kl=list(hoornkl)),hv,ht,hn,kopw(len(hv)),np.tile([1.,0,0,0],(len(hv),1)),hu,MM))
    piv=[M['romp'][0]@np.array(J['hals'])+M['romp'][1] for M in MM];schrijf(naam,D,S,piv,maat,J['hals']);print('  ',round(time.time()-t0,1),'s',flush=True)
ROOD=(.215,.075,.030);BRUIN=(.120,.052,.026);ZWART=(.022,.017,.015);WIT=(.60,.54,.44);VAAL=(.40,.27,.145)
VEE={'rund1':lambda n:rund(n,ROOD,WIT,(1,6.2,.60),'lier',zaad=3.1),'rund2':lambda n:rund(n,ZWART,WIT,(1,7.4,.56),'wijd',zaad=11.7,koe=False,bult=1.,kwab=1.15,maat=1.05),'rund3':lambda n:rund(n,VAAL,WIT,(0,6.,.5),'laag',zaad=21.3,kop=(1.215,1.30,-54)),'rund4':lambda n:rund(n,BRUIN,WIT,(2,6.6,.5),'wijd',zaad=33.9,maat=.98),'rund5':lambda n:rund(n,ROOD,WIT,(0,6.,.5),'wijd',zaad=41.2,koe=False,bult=1.05,kwab=1.1,maat=1.04),
'kalf':lambda n:rund(n,(.27,.115,.050),WIT,(1,6.,.63),None,zaad=52.4,bult=0.,kwab=.45,buik=.86,maat=.60,S=1.30,fijn=16000)}
# ---------- het schaap: hoog op de poten, haar in plaats van wol, hangende oren en een dikke vetstaart
SJ=dict(schoft=(.24,.655,.05),schouder=(.360,.500,.085),elleboog=(.285,.412,.088),knie=(.300,.235,.082),kogel=(.300,.085,.080),teen=(.336,0.,.080),heup=(-.300,.540,.075),kniev=(-.215,.420,.088),hak=(-.385,.285,.078),kogela=(-.368,.085,.080),teena=(-.332,0.,.080),hals=(.330,.590,0),kop=(.560,.850,0),st0=(-.430,.610,0),st1=(-.470,.470,0),st2=(-.458,.330,0))
def schaap_vorm(h=.0045,staart=1.,kopstand=(.578,.905,-40),bol_=1.):
    v=Veld((-.62,-.02,0.),(.88,1.02,.24),h);E,C=v.E,v.C
    E((.06,.530,0),(.315,.165,.130*bol_),.03);E((-.05,.490,0),(.280,.150*bol_,.146*bol_),.05);E((.300,.480,0),(.115,.145,.090),.05);C((.235,.650,0),(-.290,.652,0),.043,.045,.04);E((-.315,.560,0),(.150,.105,.102),.04);E((.290,.545,.072),(.058,.140,.036),.05,h=-30);E((.280,.450,.088),(.070,.065,.032),.04,h=25)
    C((.300,.575,0),(.545,.850,0),.112,.060,.05,zs=.72);C((.330,.500,0),(.500,.760,0),.070,.050,.05,zs=.6)
    C((.288,.432,.086),(.300,.250,.082),.040,.0205,.035);E((.302,.235,.082),(.0230,.029,.0215),.010);C((.300,.215,.0815),(.300,.100,.080),.0150,.0142,.008);E((.300,.085,.080),(.0200,.019,.0195),.008)
    E((-.310,.480,.074),(.110,.125,.054),.05,h=-14);C((-.225,.415,.084),(-.366,.297,.079),.046,.0225,.035);C((-.345,.425,.076),(-.412,.315,.078),.015,.0095,.018);C((-.300,.400,.080),(-.396,.305,.078),.036,.016,.02,zs=.3);E((-.383,.283,.078),(.025,.033,.0195),.012);C((-.379,.262,.079),(-.370,.100,.080),.0165,.0145,.010);E((-.368,.085,.080),(.0200,.019,.0195),.008)
    for x in(0.,-.668):
        C((.303+x,.078,.080),(.315+x,.046,.080),.0165,.0180,.008)
        for z in(-1,1):C((.313+x,.040,.080+z*.0105),(.325+x,.018,.080+z*.012),.0150,.0158,.006);C((.306+x,.006,.080+z*.0115),(.330+x,.004,.080+z*.012),.0148,.0140,.008)
        E((.346+x,.010,.080),(.032,.030,.0022),.003,af=True)
    if staart:C((-.425,.615,0),(-.475,.470,0),.066*staart,.078*staart,.035,zs=1.12);C((-.475,.470,0),(-.462,.340,0),.078*staart,.036*staart,.03,zs=1.12);C((-.462,.340,0),(-.440,.265,0),.026,.010,.02)
    q=Kop(kopstand[:2]+(0,),kopstand[2]);H=q.h;E(q(.045,-.044),(.066,.043,.049),.02,H);C(q(.055,-.036),q(.190,-.046),.045,.031,.02,zs=.86);E(q(.115,-.020),(.060,.020,.026),.02,H);C(q(.035,-.095,.018),q(.170,-.078,.010),.021,.0155,.018);E(q(.055,-.072,.030),(.040,.034,.016),.018,H);C(q(.01,-.055),q(-.035,-.070),.045,.050,.04,zs=.8);E(q(.203,-.047),(.026,.030,.0290),.014,H);E(q(.198,-.072),(.022,.011,.021),.008,H)
    E(q(.076,-.016,.041),(.024,.010,.011),.010,H);E(q(.080,-.030,.049),(.0125,.0092,.0085),.004,H,af=True);E(q(.2230,-.036,.0135),(.006,.0085,.0042),.004,H-25,af=True);C(q(.224,-.062,.002),q(.170,-.068,.024),.0018,.0016,.003,af=True)
    l=np.array([-.10,-.86,.50]);l/=np.linalg.norm(l);n=np.array([.75,.12,.65]);n-=l*(n@l);n/=np.linalg.norm(n);Ro=np.stack([np.cross(n,l),n,l],1);o=q(.012,-.034,.044);E(o+l*.074,(.028,.0068,.080),.010,R=Ro);C(o,o+l*.03,.013,.014,.012);E(o+l*.082-n*.006,(.019,.005,.064),.004,R=Ro,af=True);v.vlak(0.);return v,q
RAM=[(0,0,0),(-.030,.030,.030),(-.065,.010,.060),(-.060,-.045,.085),(-.015,-.065,.105),(.020,-.035,.125)]
def schaap(naam,kl,k2,patroon=(0,7.,.5),ram=False,zaad=1.,maat=1.,snuit=(.13,.075,.065),staart=1.,kop=(.578,.905,-40),S=.66,fijn=13000,hs=1.):
    t0=time.time();v,q=schaap_vorm(.0042,staart=staart,kopstand=kop);V,T=v.net();J=dict(SJ,snuit=tuple(q(.19,-.045)),kop=tuple(q(-.012,-.055)));MM=[gang(J,i/NF,S,schaal=.5,knik=3.,staart=4.) for i in range(NF)];vv,tt=dunner(V,T,fijn);N=v.normaal(vv);fn=np.cross(vv[tt[:,1]]-vv[tt[:,0]],vv[tt[:,2]]-vv[tt[:,0]]);tt=tt[:,::-1] if (fn*N[tt[:,0]]).sum()<0 else tt;um=.515
    def kenmerk(p,n):a=(p-q.t)@q.u;b=(p-q.t)@q.v;z=np.abs(p[:,2]);neus=ss(a,.205,.222)*ss(b,-.074,-.060);oog=1-ss(np.linalg.norm(np.c_[p[:,:2],z]-q(.080,-.030,.044),axis=1),.013,.018);return np.maximum(neus,oog*.9),ss(p[:,1],.045,.036)
    huid,hoef=kenmerk(vv,N);W=gewichten(vv,tt,J,.50);mat=dict(soort='vacht',kl=list(kl),kl2=list(k2),snuit=list(snuit),hoef=(.050,.042,.036),pat=int(patroon[0]),p=[float(patroon[1]),float(patroon[2])],zaad=float(zaad),laag=0,been=.60*M2E*um*maat,maat=um*maat);D=[lusdeel('vacht',mat,vv,tt,N,W,np.stack([v.ao(vv,N),huid,hoef,np.zeros(len(vv))],1),vv[:,:2],MM)]
    v3,t3=dunner(V,T,6000);N3=v.normaal(v3);fn=np.cross(v3[t3[:,1]]-v3[t3[:,0]],v3[t3[:,2]]-v3[t3[:,0]]);t3=t3[:,::-1] if (fn*N3[t3[:,0]]).sum()<0 else t3;h3,f3=kenmerk(v3,N3);t3=t3[np.maximum(h3,f3)[t3].max(1)<.25];u,i=np.unique(t3,return_inverse=True);v3,N3,t3=v3[u],N3[u],i.reshape(-1,3);W3=gewichten(v3,t3,J,.50);kp=ss(((v3-q.t)@q.u),-.02,.06)*(v3[:,1]>.66);lg=ss(v3[:,1],.36,.26);L=(.017*(1-.85*kp)*(1-.75*lg)+.012*np.exp(-((v3[:,0]-.38)/.09)**2)*(v3[:,1]<.60)*(np.abs(v3[:,2])<.07))*hs;be=ss(v3[:,1],.33,.27)[:,None];st=np.array([-.8,-.6,0])*(1-be)+np.array([0,-1.,0])*be;st=st-N3*(st*N3).sum(1,keepdims=True);A0=v.ao(v3,N3);nl=5;H=[(j+1)/nl for j in range(nl)];n3=len(v3)
    D.append(lusdeel('haren',dict(mat,laag=1),np.concatenate([v3+(N3*h*.8+st*h**1.4*1.1)*L[:,None] for h in H]),np.concatenate([t3+j*n3 for j in range(nl)]),np.tile(N3,(nl,1)),np.tile(W3,(nl,1)),np.concatenate([np.stack([A0*(.78+.22*h),np.zeros(n3),np.zeros(n3),np.full(n3,h)],1) for h in H]),np.tile(v3[:,:2],(nl,1)),MM,np.tile(v3,(nl,1))));kopw=lambda n:np.eye(len(BOT))[[BOT.index('kop')]*n]
    for z in(1,-1):
        ov,ot,on,ou=bol(q(.080,-.030,.0425*z),.0122,18,12);D.append(lusdeel('oog',dict(soort='glim',kl=[.050,.030,.014]),ov,ot,on,kopw(len(ov)),np.tile([.9,0,0,0],(len(ov),1)),ou,MM))
        if ram:b=q(.012,-.010,.028*z);hv,ht,hn,hu=buis([b+np.array(x)*np.array([1,1,z]) for x in RAM],[.017,.0165,.014,.010,.006,.003],ring=.07);D.append(lusdeel('hoorn',dict(soort='hoorn',kl=[.36,.29,.20]),hv,ht,hn,kopw(len(hv)),np.tile([1.,0,0,0],(len(hv),1)),hu,MM))
    schrijf(naam,D,S,[M['romp'][0]@np.array(J['hals'])+M['romp'][1] for M in MM],maat,J['hals']);print('  ',round(time.time()-t0,1),'s',flush=True)
CREME=(.52,.44,.33);VOS=(.245,.110,.050)
VEE.update({'rund2':lambda n:rund(n,ZWART,WIT,(2,7.4,.56),'wijd',zaad=11.7,koe=False,bult=1.,kwab=1.15,maat=1.05),
'schaap1':lambda n:schaap(n,CREME,VOS,(1,8.5,.60),zaad=4.4),'schaap2':lambda n:schaap(n,VOS,CREME,(1,8.,.58),zaad=17.9,maat=.97),'schaap3':lambda n:schaap(n,CREME,ZWART,(1,6.8,.60),ram=True,zaad=29.3,maat=1.06),'schaap4':lambda n:schaap(n,(.075,.045,.030),CREME,(0,8.,.5),zaad=7.7,maat=.98)})
if __name__=='__main__':
    for n in sys.argv[1:]:VEE[n](n)

# kledingstukken als vormen rond het lichaam in rust (A-houding), maten in dm
from maak import *
class Kast:
    def __init__(s,g):
        s.g=g;L=s.L=g.L;J=L.J;s.nek=J['neck01'][0];s.y0=g.m.y0;s.H=g.m.H;s.kr=J['upperleg01.L'][0][1];s.knie=J['lowerleg01.L'][0][1];s.enk=J['foot.L'][0][1];s.tai=J['spine03'][0][1]-.02*s.H;s.sch=J['upperarm01.L'][0];s.f=s.H/17.2;s.hm=(J['upperleg01.L'][0]+J['upperleg01.R'][0])/2
        b=L.P;k=np.abs(b[:,1]-s.tai)<.25;k&=L.arm<.3;s.rx=np.abs(b[k,0]).max();s.z0=b[k,2].min();s.z1=b[k,2].max()
    def doos(s,y0,y1,b=6.4):b=max(b*s.f,np.abs(s.L.P[:,0]).max()+.7);return (-b,y0,-3.6*s.f-.6),(b,y1,3.6*s.f+.6)
    def halslijn(s,Q,laag=.10,voor=.42):return (Q[:,1]-(s.nek[1]+laag*s.f))+voor*np.maximum(0,Q[:,2]-s.nek[2])-.10*np.maximum(0,s.nek[2]-Q[:,2]-.3)
    def boven(s,zoom,off=.20,mouw=1.92,mouww=0.,riem=None,riemoff=.10,rok=None,open_=None,laag=.10,voor=.42,arms=.30,los=0.,schuin=0.,schouders=0.,pols=0.):
        """shirt, gewaad of jas. zoom: hoogte van de onderrand, rok: straal aan de onderrand, open_: functie (Q)->breedte van de opening voor"""
        g=s;f_=s.f
        def f(Q):
            d,arm,la,kop=s.L.afst(Q);o=np.full(len(Q),off)
            if los:o=o+los*ss(Q[:,1],s.tai+2.2*f_,s.tai+.3*f_)*(arm<.5)
            if riem is not None:o=o-(o-riemoff)*np.exp(-((Q[:,1]-riem)/(.42*f_))**2)*(arm<.5)
            o=o+(arm>.4)*(mouww*np.clip((la-.35)/1.5,0,1)**1.25+.05)
            if pols:o=o-(o-.075)*ss(la,1.38,1.76)*(arm>.4)*pols                       # mouw loopt smal toe naar de pols
            e=d-o
            if rok is not None:
                yt=(riem if riem is not None else s.tai);k=np.clip((yt-Q[:,1])/(yt-zoom),0,1.15);r0=s.rx+(riemoff if riem is not None else off);r=r0+(rok-r0)*k**.75;zc=(s.z0+s.z1)/2*(1-k)+s.hm[2]*k;pl=1+.045*np.cos(9*np.arctan2(Q[:,0],Q[:,2]-zc))*k;ho=np.hypot(Q[:,0],(Q[:,2]-zc)*(1.28-.22*k));rk=np.maximum((ho-r*pl)*.92,Q[:,1]-(yt+.25*f_));e=np.where(arm>.6,e,smin(e,rk,.35*f_))
            sn=np.maximum.reduce([zoom-Q[:,1]+schuin*np.sin(Q[:,0]*2),(la-mouw)*2.2,s.halslijn(Q,laag,voor)-schouders*f_*ss(np.abs(Q[:,0]),.40*f_,.78*f_)])
            if mouw<.1:sn=np.maximum(sn,(arm-arms)*3.)
            if open_ is not None:
                w=open_(Q);sn=np.maximum(sn,np.where(Q[:,2]>s.nek[2]-.1*0-.2,w-np.abs(Q[:,0]),-1.))
            e=smax(e,np.maximum(zoom-.14-Q[:,1],np.where(la>.8,(la-mouw-.10)*2.2,-1)),.05);return e,sn
        lo,hi=s.doos(zoom-.5,s.nek[1]+1.1*f_);return f,lo,hi
    def broek(s,zoom,wijd=.28,taille=None,off=.14):
        yt=taille if taille is not None else s.tai-.1*s.f;klep=getattr(s,'klep',True) and yt>s.kr
        if klep:                                                     # vlakke voorkant (klepbroek): de stof hangt als een recht pand van heup tot heup
            P=s.L.P[s.L.arm<.3];yy=np.linspace(s.kr-.95*s.f,s.kr+1.0*s.f,14);zv=np.array([P[(np.abs(P[:,1]-y)<.16*s.f)&(np.abs(P[:,0])<1.15*s.f)][:,2].max() for y in yy]);zv=np.maximum(zv,np.interp(yy,yy[[0,-1]],[max(zv[0],zv[-1]-.34*s.f),zv[-1]]))
        def f(Q):
            d,arm,la,kop=s.L.afst(Q);k=np.clip((s.kr-Q[:,1])/(s.kr-s.enk),0,1);o=off+wijd*np.sin(np.pi*np.clip(k*.85+.08,0,1))**.8;x=np.abs(Q[:,0]);e=d-o
            if klep:e=smin(e,np.maximum.reduce([x-1.02*s.f,Q[:,2]-np.interp(Q[:,1],yy,zv)-.15*s.f,Q[:,1]-(s.kr+.85*s.f),s.kr-.74*s.f-Q[:,1],.15*s.f-Q[:,2]]),.30*s.f)
            mid=(.05-x)*(Q[:,1]<s.kr-1.0*s.f);e=np.where(Q[:,1]<s.kr-.9*s.f,smax(e,.07-x,.10),e);sn=np.maximum.reduce([zoom-Q[:,1],Q[:,1]-yt,np.where(arm>.3,1.,-1.)]);return smax(e,np.maximum(zoom-.14-Q[:,1],Q[:,1]-yt-.14),.05),sn
        lo,hi=s.doos(zoom-.5,yt+.7,2.9);return f,lo,hi
    def nekvast(s,riem=None,br=.35,ster=.92,schouder=.55,manchet=0.):
        def w(v):
            a=ss(v[:,1],s.nek[1]-.55*s.f,s.nek[1]-.05*s.f)*(np.abs(v[:,0])<1.25*s.f)*schouder
            if riem is not None:a=np.maximum(a,ster*np.exp(-((v[:,1]-riem)/br)**2)*(np.abs(v[:,0])<2.4*s.f))
            if manchet:_,am,la,_k=s.L.afst(v);a=np.maximum(a,manchet*(am>.5)*ss(la,1.66,1.80))
            return np.where(a>.08,a,0)
        return w
    def vtop(s,riem,b0=.06,b1=.62):return lambda Q:np.where(Q[:,1]>riem,(b0+(b1-b0)*np.clip((Q[:,1]-riem)/(s.nek[1]-riem),0,1.2))*s.f,-1.)
# ---------- losse stukken die gewikkeld worden
def ringband(g,naam,mat,y,h,uit=.10,n=150,m=26,plooi=7,dik=.10,scheef=.10,knoop=None,seed=1,extra=None):
    """band van stof om de taille: volgt de vorm van lichaam en kleding in de houding"""
    P=g.P;K=g.k;rng=np.random.default_rng(seed);R,tt=P.M['spine04'][0],P.M['spine04'][1]
    pts=[g.o[g.bu][(g.L.arm<.3)]]+[d['v'][d['W'][:,2:].sum(1)<.12] for d in g.D if d['mat'].get('soort')=='stof' and d['naam']!='broek'];Q=np.concatenate(pts);q0=(Q-tt)@R      # terug naar rust van dat rugdeel
    c=np.array([0,0,(K.z0+K.z1)/2]);th=np.linspace(0,2*np.pi,n,endpoint=False);sel=np.abs(q0[:,1]-y)<h*.75;q=q0[sel]-c;a=np.arctan2(q[:,0],q[:,2]);ro=np.hypot(q[:,0],q[:,2]);mr=3.2*K.f;ok=ro<mr;a,ro=a[ok],ro[ok];rad=np.zeros(n)
    for i,t in enumerate(th):
        dd=np.abs((a-t+np.pi)%(2*np.pi)-np.pi);z=dd<.10;rad[i]=np.percentile(ro[z],92) if z.sum()>2 else np.nan
    ok=~np.isnan(rad);rad=np.interp(th,th[ok],rad[ok],period=2*np.pi)
    for _ in range(7):rad=(np.roll(rad,1)+rad*2+np.roll(rad,-1))/4
    s_=np.linspace(0,1,m);V=np.zeros((n,m,3));UV=np.zeros((n,m,2))
    for j,u in enumerate(s_):
        yy=(u-.5)*h;b=np.sin(np.pi*u)**.5;p=.6*np.abs(np.sin(np.pi*plooi*u+1.9*np.sin(th+seed)+.8*np.sin(3*th+u*3)))**.7+.4*np.abs(np.sin(np.pi*plooi*1.7*u+2.3*np.sin(2*th+seed*2)))**.6;r=rad+uit*(b-.35)+dik*.55*p*(.5+.5*b)+.03*np.sin(4*th+u*5+seed);yo=y+yy+scheef*np.sin(th+.6+seed)+.03*np.sin(3*th+u*5);V[:,j]=np.stack([np.sin(th)*r,yo,np.cos(th)*r],1)+c*np.array([1,0,1]);UV[:,j]=np.stack([th*1.9,np.full(n,yy*1.6)],1)
    v=V.reshape(-1,3)@R.T+tt;ix=lambda i,j:(i%n)*m+j;T=[]
    for i in range(n):
        for j in range(m-1):T+=[[ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)]]
    T=np.array(T);T=T[:,::-1] if ((normaal(v,T)*(v-(c@R.T+tt))).sum(1).mean()<0) else T;N=normaal(v,T);W=np.zeros((len(v),4));W[:,0]=1;ex=np.stack([np.minimum(np.tile(np.minimum(s_,1-s_)*h,n)*2,3),np.zeros(len(v))],1);d,i=g.L.T.query((v-tt)@R);g.voeg(naam,mat,v,T,UV.reshape(-1,2),W,ex,None,g.da[g.bu][i],N);return rad,R,tt,c
def tulband(g,mat,wind=8,dik=.30,breed=.62,hoog=.10,seed=3,los=0,kapje=None,klein=1.,vol=0):
    """echte gewikkelde tulband: banen stof met plooien, om en om schuin over het hoofd"""
    P=g.P;V=g.V;L=g.L;rng=np.random.default_rng(seed);kp=g.bu[(L.kop>.9)];q=V[kp];top=q[:,1].max();oor=g.L.J['eye.L'][0][1];sel=np.abs(q[:,1]-(oor+.52*g.k.f))<.25*g.k.f;a=np.abs(q[sel,0]).max();z1=q[sel,2].max();z0=q[sel,2].min();b=(z1-z0)/2;c=np.array([0,oor+.50*g.k.f+hoog,(z0+z1)/2]);n,m=190,30;f=g.k.f*klein
    if kapje is not None or True:
        # kapje eronder, sluit de bovenkant af
        nn,mm=60,16;th=np.linspace(0,2*np.pi,nn,endpoint=False);VV=np.zeros((nn,mm,3))
        for j in range(mm):
            h=j/(mm-1)*np.pi/2;VV[:,j]=np.stack([np.sin(th)*(a+.10*f)*np.cos(h)**.8,np.full(nn,np.sin(h)*(top-c[1]+(.24*f*wind/8+.05*f if not vol else .27*f)))*(1+(.035*np.sin(4*th+3*h)+.03*np.sin(9*th-5*h+1))*vol*np.sin(h)*np.cos(h)*2),np.cos(th)*(b+.10*f)*np.cos(h)**.8],1)+c
        ix=lambda i,j:(i%nn)*mm+j;T=np.array([t for i in range(nn) for j in range(mm-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);uv=np.stack([np.repeat(th*1.2,mm),np.tile(np.linspace(0,1.6,mm),nn)],1);g.hoofdding('kapje',kapje or mat,VV.reshape(-1,3),T,uv)
    th=np.linspace(0,2*np.pi,n,endpoint=False);ph=np.linspace(0,2*np.pi,m,endpoint=False)
    for k in range(wind):
        u=k/max(1,wind-1);ka=(-1)**k*math.radians(19-9*u+3*rng.uniform(-1,1));kb=math.radians(-9+13*u+4*rng.uniform(-1,1));hh=c[1]+(top-c[1]+.16*f)*(-.12+.98*u**.86);s1=math.sqrt(max(.06,1-(max(0,hh-c[1])/(top-c[1]+.40*f))**2.4));ra=(a+.10*f)*s1+dik*f*.45;rb=(b+.10*f)*s1+dik*f*.45;br=breed*f*(1-.25*u)*rng.uniform(.9,1.1);dk=dik*f*(1-.15*u);fa=rng.uniform(0,6.28);VV=np.zeros((n,m,3));uv=np.zeros((n,m,2));sp=int(rng.integers(5,8))
        for j,p in enumerate(ph):
            w=br/2*np.cos(p)*(1+.10*np.sin(2*th+fa));buit=np.sin(p);pl=np.abs(np.sin(sp*p*.5+1.3*np.sin(th+fa)+.5*np.sin(3*th+k)))**.6;rr=dk/2*(np.sign(buit)*np.abs(buit)**.75)*(1+.12*np.sin(3*th+fa*2))+(.085*f*(pl-.5)*(.75+.25*np.sin(3*th+fa+p)))*(buit>-.2);x=np.sin(th)*(ra+rr);z=np.cos(th)*(rb+rr);y=w+.05*f*np.sin(3*th+fa)
            y2=y*math.cos(kb)-0;yy=y2+np.sin(th)*ra*math.tan(ka)+(-np.cos(th))*rb*math.tan(kb)*1.;VV[:,j]=np.stack([x,yy+hh,z+c[2]],1);uv[:,j]=np.stack([th*1.55,np.full(n,p/6.283*br*2.2)],1)
        ix=lambda i,j:(i%n)*m+(j%m);T=np.array([t for i in range(n) for j in range(m) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);g.hoofdding('tulband',mat,VV.reshape(-1,3),T,uv.reshape(-1,2))
    if los:
        # losse punt achter het hoofd
        nn,mm=34,14;t=np.linspace(0,1,nn);VV=np.zeros((nn,mm,3))
        for j in range(mm):
            u=j/(mm-1)-.5;w=(.55+.25*t)*f;VV[:,j]=np.stack([.35*f+u*w+.06*f*np.sin(9*t+j),c[1]-.1*f-t*los*f,z0-.18*f-.34*f*np.sin(t*2.2)+.07*f*np.sin(u*16+t*3)],1)
        ix=lambda i,j:i*mm+j;T=np.array([q for i in range(nn-1) for j in range(mm-1) for q in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);g.hoofdding('punt',mat,VV.reshape(-1,3),T,np.stack([np.repeat(t*los*f,mm),np.tile(np.linspace(0,.7*f,mm),nn)],1))
def toering(g,mat,binnen):
    """gevlochten punthoed uit de prent van 1849"""
    L=g.L;q=g.V[g.bu[(L.kop>.9)]];top=q[:,1].max();c=np.array([0,top-.16*g.k.f,q[:,2].mean()+.05]);n,m=150,60;f=g.k.f;th=np.linspace(0,2*np.pi,n,endpoint=False);V=np.zeros((n,m,3));U=np.zeros((n,m,2))
    for j in range(m):
        u=j/(m-1);r=.05+u*2.55;h=1.62*np.exp(-r/.62)+.10*(1-r/2.6)+.012*np.sin(u*165)-.10*max(0,u-.8);rr=r*(1+.012*np.sin(3*th+u*2));V[:,j]=np.stack([np.sin(th)*rr,np.full(n,h)+.05*np.sin(2*th+1)*u,np.cos(th)*rr],1)*f+c;U[:,j]=np.stack([th*r*.9,np.full(n,r)],1)
    ix=lambda i,j:(i%n)*m+j;T=np.array([t for i in range(n) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);g.hoofdding('punthoed',mat,V.reshape(-1,3),T,U.reshape(-1,2))
def doekje(g,mat,seed=1,punt=.9):
    """hoofddoek van een vrouw: strak over het haar, geknoopt in de nek"""
    L=g.L;V=g.V;f=g.k.f;kp=g.bu[(L.kop>.9)];q=V[kp];top=q[:,1].max();oog=L.J['eye.L'][0];z1=q[:,2].max();z0=q[:,2].min();c=np.array([0,oog[1]+.42*f,(z0+z1)/2-.12*f]);n,m=150,64;a=np.abs(q[:,0]).max()+.06*f
    TT=cKDTree(V[g.bu]);th=np.linspace(0,2*np.pi,n,endpoint=False);P=np.zeros((n,m,3));U=np.zeros((n,m,2))
    for j in range(m):
        ph=j/(m-1)*2.15                                             # 0 kruin .. rand
        d=np.stack([np.sin(th)*np.sin(ph),np.full(n,np.cos(ph)),np.cos(th)*np.sin(ph)],1);s=np.full(n,3.2*f)
        for _ in range(14):                                          # van buiten naar het hoofd toe
            p=c+d*s[:,None];dd,i=TT.query(p);k=((p-V[g.bu][i])*L.N[i]).sum(1);s-=np.maximum(0,np.minimum(dd,np.abs(k)+.02)-.115*f)*.9
        s=(np.roll(s,1)+s*2+np.roll(s,-1))/4;P[:,j]=c+d*(s*(1+.010*np.sin(9*th+ph*5)+.012*np.sin(4*th-ph*9+seed)))[:,None];U[:,j]=np.stack([th*1.0,np.full(n,ph*1.1)],1)
    v=P.reshape(-1,3);ix=lambda i,j:(i%n)*m+j;T=np.array([t for i in range(n) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);sn=(oog[1]+.46*f-.0*v[:,1])-v[:,1];voor=ss(v[:,2],c[2]-.05*f,c[2]+.55*f);lijn=(oog[1]-.95*f)*(1-voor)+(oog[1]+.44*f)*voor;sn=lijn-v[:,1];v,T=knip(v,T,sn);U=np.stack([np.arctan2(v[:,0]-c[0],v[:,2]-c[2])*1.0,v[:,1]],1);g.hoofdding('doek',mat,v,T,U)
    # knoop met twee punten
    for s_,l in(((-1,punt),(1,punt*.8)) if punt else ()):
        nn,mm=26,10;t=np.linspace(0,1,nn);W=np.zeros((nn,mm,3))
        for j in range(mm):u=j/(mm-1)-.5;w=(.16+.34*np.sin(np.pi*np.clip(t*.8+.1,0,1)))*f;W[:,j]=np.stack([s_*(.05+.34*t)*f+u*w,oog[1]-.72*f-t*l*f+.03*np.sin(t*9),z0-.06*f-.16*f*np.sin(t*2.4)+.05*f*np.sin(u*12)],1)
        iy=lambda i,j:i*mm+j;Tq=np.array([q for i in range(nn-1) for j in range(mm-1) for q in ([iy(i,j),iy(i+1,j),iy(i+1,j+1)],[iy(i,j),iy(i+1,j+1),iy(i,j+1)])]);g.hoofdding('punt',mat,W.reshape(-1,3),Tq,np.stack([np.repeat(t*l,mm),np.tile(np.linspace(0,.4,mm),nn)],1))
def kufi(g,mat):
    L=g.L;V=g.V;f=g.k.f;q=V[g.bu[(L.kop>.9)]];top=q[:,1].max();oog=L.J['eye.L'][0][1];y0=oog+.60*f;sel=np.abs(q[:,1]-y0)<.2*f;a=np.abs(q[sel,0]).max()+.07*f;z1,z0=q[sel,2].max()+.07*f,q[sel,2].min()-.07*f;b=(z1-z0)/2;c=np.array([0,y0,(z0+z1)/2]);n,m=120,30;th=np.linspace(0,2*np.pi,n,endpoint=False);P=np.zeros((n,m,3));U=np.zeros((n,m,2));Hh=top-y0+.16*f
    for j in range(m):
        u=j/(m-1);r=1. if u<.55 else math.sqrt(max(0,1-((u-.55)/.45)**2.6));h=Hh*min(1,u/.55*.82 if u<.55 else .82+.18*((u-.55)/.45)**.6);P[:,j]=np.stack([np.sin(th)*a*r,np.full(n,h),np.cos(th)*b*r],1)*(1+.004*np.sin(th*40)[:,None]*(j%2))+c;U[:,j]=np.stack([th*.9,np.full(n,u*1.4)],1)
    ix=lambda i,j:(i%n)*m+j;g.hoofdding('kufi',mat,P.reshape(-1,3),np.array([t for i in range(n) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]),U.reshape(-1,2))
def kleed_mh(g,naam,tint=(1,1,1),br=2048,verz=1.,schoon=None):
    """kledingstuk uit de vrije kast, met eigen verfkaart"""
    d=U+'sys/clothes/'+naam;F_=os.listdir(d);dif=[q for q in F_ if 'diffuse' in q and q.endswith('.png')][0];nor=[q for q in F_ if 'normal' in q and q.endswith('.png')];p=TEX+naam+'.jpg'
    if not os.path.exists(p):
        im=Image.open(d+'/'+dif).convert('RGB').resize((br,br),Image.LANCZOS)
        if schoon:schoon(im)
        im.save(p,quality=92)
    if nor and not os.path.exists(TEX+naam+'_n.jpg'):Image.open(d+'/'+nor[0]).convert('RGB').resize((br,br),Image.LANCZOS).save(TEX+naam+'_n.jpg',quality=93)
    c=g.ding(d,dict(soort='kleed',map='mens/'+naam+'.jpg',nor='mens/'+naam+'_n.jpg' if nor else None,kl=list(tint),verz=verz),'kleed',weg={'shoes04':[(.825,1.01,-.01,.272)],'shoes03':[(.22,.54,-.01,.21),(.55,.87,-.01,.21)]}.get(naam),dicht={'shoes04':(2.,[.16,.34]),'shoes03':(2.,[.30,.40])}.get(naam));dv=np.array(c['del_'],int);dv=dv[dv<len(g.V)];dv=dv[g.V[dv][:,1]<g.k.enk+.10*g.k.f] if naam.startswith('shoes') else dv;g.dek[dv]=True
def hoofdding(g,naam,mat,v,T,uv,ex=None):
    R,t=g.P.M['head'];o=v@R.T+t;c=v.mean(0);N0=normaal(v,T)
    if (N0*(v-c)).sum(1).mean()<0:T=T[:,::-1]
    W=np.zeros((len(v),4));W[:,1]=1;g.voeg(naam,mat,o,T,uv,W,np.stack([np.full(len(v),3.),np.zeros(len(v))],1) if ex is None else ex,None,None,normaal(o,T))
Figuur.hoofdding=hoofdding
def doekstrook(g,naam,mat,pad,breed,n=70,m=18,vast=None,**kw):
    """strook stof over de schouder, valt zelf: pad in rust-dm"""
    p=np.array(pad,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];from scipy.interpolate import CubicSpline;cs=CubicSpline(d,p);s_=np.linspace(0,d[-1],n);q=cs(s_);tg=cs(s_,1);tg/=np.linalg.norm(tg,axis=1,keepdims=True);_,i=g.L.T.query(q);nn=g.L.N[i];sd=np.cross(tg,nn);sd/=np.linalg.norm(sd,axis=1,keepdims=True);u=np.linspace(-.5,.5,m);V=(q[:,None]+sd[:,None]*u[None,:,None]*breed+nn[:,None]*(.10*np.abs(u)[None,:,None])).reshape(-1,3);ix=lambda i,j:i*m+j;T=np.array([t for i in range(n-1) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])])
    w,ii,ww=g.gew(V);RK=[huid(tussen(g.P,j/(g.NKK-1)),V,w) for j in range(g.NKK)];va=vast(V,np.repeat(s_/d[-1],m)) if vast else None;r=simuleer((V,T),g.bots,4,g.NKK,30,vast=va,rek=RK,grond=g.m.y0+.02,**kw);N=normaal(r,T);uv=np.stack([np.tile(u*breed,n),np.repeat(s_,m)],1);e=np.minimum(np.minimum(np.repeat(s_,m),d[-1]-np.repeat(s_,m)),np.tile((.5-np.abs(u))*breed,n));g.voeg(naam,mat,r,T,uv,vier(w)*0+np.array([1,0,0,0]),np.stack([np.minimum(e,3),np.zeros(len(V))],1),None,None,N);return r
STOF=lambda kl,kl2=None,pat=0,p=(1,1),ruw=.95,grof=1.,glans=.0,vuil=.3:dict(soort='stof',kl=list(kl),kl2=list(kl2 or kl),pat=pat,p=list(p),ruw=ruw,grof=grof,glans=glans,vuil=vuil)
OOG=lambda k='brown':dict(soort='oog',map='mens/'+oogtex(k))
def oogtex(k):
    p=TEX+f'oog_{k}.jpg'
    if not os.path.exists(p):im=Image.open(U+f'sys/eyes/materials/{k}_eye.png').convert('RGB');im.save(p,quality=93)
    return f'oog_{k}.jpg'
def _plat(g,P):
    """haar boven de hoedrand tegen het hoofd drukken"""
    f=g.k.f;oog=g.L.J['eye.L'][0][1];q=g.V[g.bu[(g.L.kop>.9)]];c=np.array([0,0,(q[:,2].min()+q[:,2].max())/2]);t=ss(P[:,1],oog+.50*f,oog+.78*f);k=1-.13*t;return np.stack([P[:,0]*k,np.minimum(P[:,1],q[:,1].max()+.03*f),(P[:,2]-c[2])*k+c[2]],1)
def gezicht(g,huidmap,krul=None,onderhoed=False,brauw=8,wimper=2,oog='brown',baard=None,snor=None,haar=None,haarkl=(.05,.04,.035),baardkl=None,bump=1.):
    g.lijf(dict(soort='huid',map=huidmap,bump=bump));g.ding(U+'sys/eyes/high-poly',OOG(oog),'oog',alfa=U+'sys/eyes/materials/brown_eye.png')
    g.ding(U+'sys/teeth/teeth_base',dict(soort='oog',map=alfatex(U+'sys/teeth/teeth_base/teeth.png','tanden',512)),'tanden')
    b=f'{brauw:03d}';g.ding(U+f'sys/eyebrows/eyebrow{b}',dict(soort='brauw',map=alfatex(U+f'sys/eyebrows/eyebrow{b}/'+[q for q in os.listdir(U+f'sys/eyebrows/eyebrow{b}') if q.endswith('.png')][0],f'brauw{b}',512),kl=list(haarkl)),'brauw')
    g.ding(U+f'sys/eyelashes/eyelashes{wimper:02d}',dict(soort='brauw',map=alfatex(U+f'sys/eyelashes/eyelashes{wimper:02d}/eyelashes{wimper:02d}.png',f'wimper{wimper:02d}',512),kl=[.02,.016,.014]),'wimper')
    bk=list(baardkl or haarkl);Q=U+'bodyparts06_cc-by/clothes/'
    if baard:
        d=Q+baard;t=[q for q in os.listdir(d) if q.endswith('.png') and 'normal' not in q and '_hn' not in q][0];g.ding(d,dict(soort='haar',map=alfatex(d+'/'+t,baard),kl=bk),'baard')
    if snor:d=Q+snor;t=[q for q in os.listdir(d) if q.endswith('.png') and 'normal' not in q and '_hn' not in q][0];g.ding(d,dict(soort='haar',map=alfatex(d+'/'+t,snor),kl=bk),'snor')
    if krul:g.krul(haarkl,**krul)
    if haar:d=U+'sys/hair/'+haar;t=[q for q in os.listdir(d) if q.endswith('.png') and 'normal' not in q][0];g.ding(d,dict(soort='haar',map=alfatex(d+'/'+t,haar,2048),kl=list(haarkl)),'haar',f=(lambda P:_plat(g,P)) if onderhoed else None)

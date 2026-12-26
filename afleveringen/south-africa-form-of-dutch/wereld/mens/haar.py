# los haar: honderden lokken die van de haarwortel af over het hoofd vallen, met een scheiding. plus muts en sandalen
from kleerkast import *
def _wortels(s,grens=.24,rug=True):
    """driehoeken van de hoofdhuid (op de huidkaart van een kort geknipt hoofd is dat het donkere deel)"""
    im=np.asarray(Image.open(SKN('young_african_male')+'/young_darkskinned_male_diffuse.png').convert('L')).astype(float)/255;hh,ww=im.shape;m=(BG=='body');fv,ft=BF[m],BFT[m];a,b=tri2(fv,ft);uv=BT[b].mean(1);l=im[np.clip(((1-uv[:,1])*hh).astype(int),0,hh-1),np.clip((uv[:,0]*ww).astype(int),0,ww-1)];oog=s.V[np.unique(BF[BG=='helper-l-eye'])][:,1].mean()
    f=s.m.H/17.2;c=s.V[a].mean(1);kp=s.V[s.bu][s.L.kop>.9];cz=(kp[:,2].min()+kp[:,2].max())/2;zv=kp[:,2].max()
    # haargrens: boven het voorhoofd, voor het oor langs omlaag, en onderaan tot in de nek. wenkbrauwen, ogen en baard doen niet mee
    lijn=oog+f*np.interp((c[:,2]-cz)/(zv-cz+1e-6),[-1,-.45,-.10,.12,.40,.66,1.],[-.75,-.70,-.35,.02,.42,.70,.86])
    k=(WM[a].dot(KOPW).min(1)>.8)&(c[:,1]>lijn);return a[k],oog
def lokken(s,kl,lengte=2.7,n=640,dik=.058,golf=.06,scheiding=0.,seed=1,hoed=False,krulf=None):
    rng=np.random.default_rng(seed);f=s.m.H/17.2;A,oog=_wortels(s);V=s.V
    if hoed:A=A[V[A][:,:,1].mean(1)<oog+.66*f]
    # donkere ondergrond op de hoofdhuid, zodat er geen huid tussen de lokken door schijnt
    uq,iv=np.unique(A,return_inverse=True);tk=iv.reshape(-1,3);nk=normaal(V,s.L.t)[uq];vk=V[uq]+nk*.022*f;Wk=WM[uq];ok=huid(s.P.M,vk,Wk);s.voeg('haarkap',dict(soort='lok',kl=[q*.62 for q in kl]),ok,tk,np.stack([V[uq][:,0]*1.0,V[uq][:,1]*1.0],1),vier(Wk),np.stack([np.full(len(uq),3.),np.zeros(len(uq))],1),None,None,normaal(ok,tk))
    def zet(v,T,N,uv):
        R,t_=s.P.M['head'];o=v@R.T+t_;No=N@R.T;F=np.cross(o[T[:,1]]-o[T[:,0]],o[T[:,2]]-o[T[:,0]])
        if (F*No[T[:,0]]).sum(1).mean()<0:T=T[:,::-1]
        W=np.zeros((len(v),4));W[:,1]=1;s.voeg('lokken',dict(soort='lok',kl=list(kl)),o,T,uv,W,np.stack([np.full(len(v),3.),np.zeros(len(v))],1),None,None,No)
    if (s.naam,'lok') in KLAD:return zet(*KLAD[(s.naam,'lok')])
    P=V[A];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);t=rng.choice(len(A),n,p=ar/ar.sum());w=rng.dirichlet((1,1,1),n);R0=(P[t]*w[:,:,None]).sum(1)
    b=s.bu;TT=cKDTree(V[b]);NN=s.L.N;kp=V[b][s.L.kop>.9];cx,cz=0.,(kp[:,2].min()+kp[:,2].max())/2;top=kp[:,1].max();zv=kp[:,2].max();bz=np.abs(kp[np.abs(kp[:,1]-oog)<.3*f][:,0]).max()
    VV=[];TT_=[];UV=[];off=0;N_=[];q_=5;ns=14 if not krulf else 30
    for i in range(n):
        p=R0[i].copy();sd=np.sign(p[0]-scheiding*f) or 1.;L=lengte*f*rng.uniform(.78,1.08);ds=L/ns;h=rng.uniform(.03,.20)*f*(.45 if hoed else 1);pad=[p.copy()];v=np.array([sd*.75,.35,-.25 if p[2]>cz else -.45]) if not hoed else np.array([sd*.5,-.8,-.25]);fa=rng.uniform(0,6.28);gf=golf*f*rng.uniform(.5,1.4);fr=rng.uniform(2.2,3.6) if not krulf else rng.uniform(.85,1.15)*krulf;opb=(lambda u:u) if not krulf else (lambda u:np.clip(u*3.2,0,1))
        for j in range(ns):
            d,ii=TT.query(p);nn=NN[ii];af=(p-V[b][ii])@nn
            doel_=np.array([0,-1.,0]);doel_-=nn*(doel_@nn)*(1 if d<.5*f else 0)
            if p[2]>cz+.10*f and p[1]>oog-.2*f:doel_+=np.array([sd*1.25,.10,-.80])*(1.2 if abs(p[0])<bz*.86 else .35)   # van het gezicht weg strijken
            v=v*.52+doel_/(np.linalg.norm(doel_)+1e-6)*.62;v/=np.linalg.norm(v)+1e-9;p=p+v*ds;d,ii=TT.query(p);nn=NN[ii];af=(p-V[b][ii])@nn;h_=h*min(1,(j+1)/3)+.03*f
            if d<.9*f and af<h_:p+=nn*(h_-af)
            if p[1]<oog+.42*f and p[2]>cz+.25*f and abs(p[0])<bz*1.02:p[0]=sd*(bz*1.02+.02*f)                          # het gezicht blijft vrij
            pad.append(p.copy())
        pad=np.array(pad);u=np.linspace(0,1,len(pad));tg=np.gradient(pad,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;_,ii=TT.query(pad);nn=NN[ii];nn=nn-tg*(nn*tg).sum(1,keepdims=True);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;bn=np.cross(tg,nn);pad=pad+bn*(gf*opb(u)*np.sin(fr*6.28*u+fa))[:,None]+nn*(gf*(.6 if not krulf else .95)*opb(u)*np.cos(fr*6.28*u+fa))[:,None]
        r=dik*f*rng.uniform(.7,1.25)*(.55+.60*np.sin(np.pi*np.clip(u*.86+.10,0,1)))*(1-.55*u**3);an=np.linspace(0,2*np.pi,q_,endpoint=False);X=(pad[:,None]+bn[:,None]*(np.cos(an)[None,:,None]*r[:,None,None]*1.55)+nn[:,None]*(np.sin(an)[None,:,None]*r[:,None,None]*.62)).reshape(-1,3);No=(bn[:,None]*np.cos(an)[None,:,None]*.62+nn[:,None]*np.sin(an)[None,:,None]*1.55).reshape(-1,3);No/=np.linalg.norm(No,axis=1,keepdims=True)
        ix=lambda a,b:a*q_+(b%q_);T=[t_ for a in range(len(pad)-1) for c in range(q_) for t_ in ([ix(a,c),ix(a+1,c),ix(a+1,c+1)],[ix(a,c),ix(a+1,c+1),ix(a,c+1)])]
        VV.append(X);N_.append(No);TT_.append(np.array(T)+off);UV.append(np.stack([np.tile(np.cos(an)*.5+.5,len(pad))+i*3.1,np.repeat(u*L,q_)],1));off+=len(X)
    v=np.concatenate(VV);T=np.concatenate(TT_);N=np.concatenate(N_);uv=np.concatenate(UV);KLAD[(s.naam,'lok')]=(v,T,N,uv);zet(v,T,N,uv)
Figuur.lokken=lokken
def mutsje(g,mat,seed=1):
    """wit linnen mutsje: sluit om het haar en de oren, met een smalle omgeslagen rand"""
    doekje(g,mat,seed,punt=0)
def sandaal(g,kl=(.16,.095,.05)):
    """zool van huid met twee riempjes"""
    f=g.k.f;o=g.V;from scipy.spatial import ConvexHull
    for z,y in(('.L',1),('.R',-1)):
        jj=[NRB[b] for b in BONES if (b.startswith('foot') or b.startswith('toe')) and b.endswith(z)];sel=g.bu[(WM[g.bu][:,jj].sum(1)>.5)];p=o[sel];Rv,tv=g.P.M['foot'+z];zet=lambda v,N:(v@Rv.T+tv,N@Rv.T);ym=p[:,1].min();q=p[p[:,1]<ym+.30*f][:,[0,2]];h=ConvexHull(q);c=q[h.vertices];mid=c.mean(0);c=mid+(c-mid)*1.07;m=len(c);d1,d0=ym+.015*f,ym-.075*f;v=np.concatenate([np.c_[c[:,0],np.full(m,d1),c[:,1]],np.c_[c[:,0],np.full(m,d0),c[:,1]],[[mid[0],d1,mid[1]],[mid[0],d0,mid[1]]]]);T=[]
        for i in range(m):j=(i+1)%m;T+=[[i,j,m+j],[i,m+j,m+i],[2*m,i,j],[2*m+1,m+j,m+i]]
        T=np.array(T);N=normaal(v,T)
        if ((v-v.mean(0))*N).sum(1).mean()<0:T=T[:,::-1];N=-N
        W=np.zeros((len(v),4));W[:,0]=1;ST=STOF(kl,ruw=.9,vuil=.5,grof=2.);o1,n1=zet(v,N);g.voeg('zool',ST,o1,T,v[:,[0,2]],W,None,None,None,n1)
        u,s_,vt=np.linalg.svd(q-q.mean(0),full_matrices=False);as_=vt[0];as_=as_*np.sign(((p[:,[0,2]]-mid)@as_)[p[:,1]<ym+.2*f].max()+((p[:,[0,2]]-mid)@as_)[p[:,1]<ym+.2*f].min()+1e-9);la=(p[:,[0,2]]-mid)@as_;dw=np.array([-as_[1],as_[0]]);lo,hi=la.min(),la.max()
        for k in(.30,.60):
            e=lo+(hi-lo)*k;s2=np.abs(la-e)<.17*f;r=p[s2]
            if len(r)<8:continue
            a=(r[:,[0,2]]-mid)@dw;hh=r[:,1];h2=ConvexHull(np.c_[a,hh]);cc=np.c_[a,hh][h2.vertices];mc=cc.mean(0);cc=mc+(cc-mc)*1.0+(cc-mc)/np.linalg.norm(cc-mc,axis=1,keepdims=True)*.045*f;n_=len(cc);V=[]
            for w_ in(-.085*f,.085*f):V.append(np.c_[mid[0]+as_[0]*(e+w_)+dw[0]*cc[:,0],np.maximum(cc[:,1],ym-.02*f),mid[1]+as_[1]*(e+w_)+dw[1]*cc[:,0]])
            V=np.concatenate(V);T=np.array([t for i in range(n_) for t in([i,(i+1)%n_,n_+(i+1)%n_],[i,n_+(i+1)%n_,n_+i])]);N=normaal(V,T);ctr=V.mean(0)
            if ((V-ctr)*N).sum(1).mean()<0:T=T[:,::-1];N=-N
            W=np.zeros((len(V),4));W[:,0]=1;o1,n1=zet(V,N);g.voeg('riem',ST,o1,T,V[:,[0,1]],W,None,None,None,n1)

def halsdoek(g,mat,seed=1,punten=1.1,hoog=.62):
    """witte halsdoek: strak om de hals gewikkeld, met een knoop en twee korte einden op de borst"""
    f=g.k.f;V=g.V;L=g.L;nk=g.k.nek;y0=nk[1]+.02*f;b=g.bu;n,m=120,20;th=np.linspace(0,2*np.pi,n,endpoint=False);P=np.zeros((n,m,3));U=np.zeros((n,m,2));B=V[b];kern=(np.hypot(B[:,0],B[:,2]-nk[2])<1.05*f)
    for j in range(m):
        u=j/(m-1);y=y0+(u-.42)*hoog*f+.02*f*np.sin(3*th+seed);r=np.zeros(n);c=np.array([0,0,nk[2]+.10*f*(u-.2)])
        for i,t in enumerate(th):
            s=kern&(np.abs(B[:,1]-y[i])<.14*f);q=B[s]-c;a=np.arctan2(q[:,0],q[:,2]);d=np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.22;r[i]=np.percentile(np.hypot(q[d][:,0],q[d][:,2]),70) if d.sum()>1 else np.nan
        ok=~np.isnan(r);r=np.interp(th,th[ok],r[ok],period=2*np.pi) if ok.sum()>3 else np.full(n,.6*f)
        for _ in range(6):r=(np.roll(r,1)+r*2+np.roll(r,-1))/4
        r=np.minimum(r,.92*f)+f*(.10+.05*np.sin(np.pi*u)+.045*np.abs(np.sin(np.pi*4*u+1.3*np.sin(th+seed))));P[:,j]=np.stack([np.sin(th)*r,y,c[2]+np.cos(th)*r],1);U[:,j]=np.stack([th*.6*f,np.full(n,u*hoog*f)],1)
    ix=lambda i,j:(i%n)*m+j;T=np.array([t for i in range(n) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);_leg(g,'halsdoek',mat,P.reshape(-1,3),T,U.reshape(-1,2))
    zv=P[0,m//3,2]+.05*f;ky=y0-.12*f
    for s_ in(-1,1):
        nn,mm=22,9;t=np.linspace(0,1,nn);Q=np.zeros((nn,mm,3))
        for j in range(mm):u=j/(mm-1)-.5;w=(.12+.30*t**.8)*f;z=np.interp(ky-t*punten*f,*_borst(g));Q[:,j]=np.stack([s_*(.03+.13*t)*f+u*w,ky-t*punten*f+.02*f*np.sin(t*8+s_),np.maximum(zv,z+.42*f)*1.-(.10*f)*(1-t)*0+.05*f*np.cos(u*7+t*2)],1)
        iy=lambda i,j:i*mm+j;Tq=np.array([q for i in range(nn-1) for j in range(mm-1) for q in ([iy(i,j),iy(i+1,j),iy(i+1,j+1)],[iy(i,j),iy(i+1,j+1),iy(i,j+1)])]);_leg(g,'halsdoek',mat,Q.reshape(-1,3),Tq,np.stack([np.repeat(t*punten,mm),np.tile(np.linspace(0,.4,mm),nn)],1))
def _borst(g):
    B=g.V[g.bu];y=np.linspace(g.k.tai,g.k.nek[1]+.4,30);z=np.array([B[(np.abs(B[:,1]-q)<.15)&(np.abs(B[:,0])<.4*g.k.f)][:,2].max() if ((np.abs(B[:,1]-q)<.15)&(np.abs(B[:,0])<.4*g.k.f)).any() else 0 for q in y]);return y,z
def _leg(g,naam,mat,v,T,uv):
    """vorm uit de ruststand met het bovenlijf mee in de houding zetten"""
    d,i=g.L.T.query(v,k=6);w=1/(d+.08);w/=w.sum(1,keepdims=True);W=(g.L.W[i]*w[:,:,None]).sum(1);W[:,ARMB]=0;W/=W.sum(1,keepdims=True);o=huid(g.P.M,v,W);N=normaal(o,T);c=o.mean(0)
    if ((o-c)*N).sum(1).mean()<0:T=T[:,::-1];N=-N
    g.voeg(naam,mat,o,T,uv,vier(W),np.stack([np.full(len(v),3.),np.zeros(len(v))],1),None,None,N)
class LijfP:
    """het lichaam in de houding, zonder onderarmen: daar valt een losse mantel overheen"""
    def __init__(s,g,tot=1.02):
        L=g.L;o=g.o[g.bu];N=normaal(g.o,L.t)[g.bu];k=(L.la<tot)|(L.arm<.4);s.P=o[k];s.N=N[k];s.T=cKDTree(s.P);s.kop=L.kop[k];s.arm=L.arm[k];s.W=L.W[k]
    def afst(s,Q):
        d,i=s.T.query(Q,k=5);w=1/(d+1e-3)**2;w/=w.sum(1,keepdims=True);v=((Q[:,None]-s.P[i])*s.N[i]).sum(-1);sg=(v*w).sum(1);d0=d[:,0];return np.where(d0>.35,np.sign(sg)*d0,sg),(s.arm[i]*w).sum(1),(s.kop[i]*w).sum(1)
def mantel_los(g,naam,mat,onder_,straal,open_=(.10,.55),off=.30,hoog=.12,massa=.6,buig=3.,na=26,h=.17,kraag=0.):
    """mantel van huid of stof die van de schouders valt. onder_: hoogte van de zoom (dm), straal: wijdte onderaan (dm), open_: halve opening bij de hals en bij de zoom"""
    lu=getattr(g,'lus',None);kd=KLAD.get((g.naam,naam))
    if lu and kd and lu['fase']>0:                                   # volgende fase van dezelfde pas
        r=rond(kd['f'],lu['fase'],1);N=normaal(r,kd['t']);[g.voeg(naam,mat,r,T1,uv,kd['W'],kd['ex'],None,None,N) for T1,uv in kd['L']];g.bots=g.bots+[g.bots[0]];return r,kd['t']
    f=g.k.f;LP=LijfP(g);R,t0=g.P.M['spine01'];nk=R@g.L.J['neck01'][0]+t0;sh=[g.P.punt('upperarm01'+z) for z in('.L','.R')];ys=(sh[0][1]+sh[1][1])/2;zc=(sh[0][2]+sh[1][2])/2;br=abs(sh[0][0]-sh[1][0])/2;yt=ys+.10*f;r0=br+.42*f
    def F(Q):
        d,arm,kop=LP.afst(Q);k=np.clip((yt-Q[:,1])/(yt-onder_),0,1.1);r=r0+(straal-r0)*k**.8;a=np.arctan2(Q[:,0],Q[:,2]-zc);ko=np.maximum(np.hypot(Q[:,0],(Q[:,2]-zc)*(1.42-.30*k))-r*(1+.035*np.cos(7*a)*k),Q[:,1]-yt);e=smin(d-off*f,ko,.42*f);u=np.clip((nk[1]-Q[:,1])/(nk[1]-onder_),0,1);w=(open_[0]+(open_[1]-open_[0])*u)*f
        sn=np.maximum.reduce([onder_-Q[:,1]+.10*f*np.sin(a*3+1),(Q[:,1]-(nk[1]+(hoog+kraag)*f))-.30*np.maximum(0,nk[2]-Q[:,2])+.42*np.maximum(0,Q[:,2]-nk[2]),np.where(Q[:,2]>zc+.05*f,w-np.abs(Q[:,0]-nk[0]),-1.)]);return smax(e,onder_-.2-Q[:,1],.05),sn
    b=max(straal,r0)+1.0;lo,hi=(-b,onder_-.6,zc-b),(b,nk[1]+1.1*f,zc+b);v,t=kleed(LP,F,lo,hi,h*f**.5);K=g.NKK;B=[([g.o[g.bu]]*K,g.bt,.0045)]+[([fr[-1]]*K,tt,dk) for fr,tt,dk in g.bots[1:]]
    va=np.where(v[:,1]>nk[1]-.42*f,.80,0.)*(np.hypot(v[:,0]-nk[0],v[:,2]-nk[2])<1.15*f)
    sl=hashlib.md5(repr((v.round(2).sum(0).tolist(),len(v),na,massa,buig,[len(q[1]) for q in B],g.o.round(2).sum(0).tolist())).encode()).hexdigest()[:12];p=M0+f'sim/{g.naam}_{naam}_{sl}.npz'
    if lu:
        p=p.replace('.npz','_L.npz');n0=g.NKK-1;Ta=[1,1+na]+[1+na+2*(j+1) for j in range(len(g.KEYS)-g.NKK)];ln=lambda fr:[fr[n0],fr[n0]]+list(fr[n0+1:]);R0,tt0=g.KEYS[n0]['spine01'];vr=(v-tt0)@R0;rk=[vr@M['spine01'][0].T+M['spine01'][1] for M in ln(g.KEYS)]
        if os.path.exists(p):FRk=list(np.load(p)['f'].astype(float))
        else:FRk=simuleer((v,t),[(ln(fr),tt,dk) for fr,tt,dk in g.bots],Ta,len(Ta),0,vast=va,rek=rk,grond=g.m.y0+.02 if g.grond else None,neem=Ta,massa=massa,buig=buig);np.savez(p,f=np.array(FRk,np.float32))
        r=rond(FRk,0,1);KLAD[(g.naam,naam)]=kd=dict(f=FRk,t=t,L=[])
    elif os.path.exists(p):r=np.load(p)['r']
    else:r=simuleer((v,t),B,2,K,na,vast=va,rek=[v]*K,grond=g.m.y0+.02 if g.grond else None,neem=None,massa=massa,buig=buig);np.savez(p,r=r)
    N=normaal(r,t);d,i=LP.T.query(r,k=4);w=1/(d+.08);w/=w.sum(1,keepdims=True);W=(LP.W[i]*w[:,:,None]).sum(1)
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**7+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);rd=cKDTree(v[rp]).query(v)[0];a=np.arctan2(v[:,0],v[:,2]-zc+1e-6)
    nv=np.abs(a[t].max(1)-a[t].min(1))>3.;T1=t[~nv];uv=np.stack([a*1.75,v[:,1]],1);g.voeg(naam,mat,r,T1,uv,vier(W),np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N)
    if nv.any():                                                   # naad achter: dezelfde punten, andere maat voor het patroon
        uv2=uv.copy();m=a<0;uv2[m,0]+=2*np.pi*1.75;g.voeg(naam,mat,r,t[nv],uv2,vier(W),np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N)
    if lu:
        kd['W']=vier(W);kd['ex']=np.stack([np.minimum(rd,3),np.zeros(len(v))],1);kd['L']=[(T1,uv)]+([(t[nv],uv2)] if nv.any() else []);g.bots=g.bots+[([FRk[1]]*g.NKK+list(FRk[2:]),t,.0045)];return r,t
    g.bots=g.bots+[([r]*K,t,.0045)];return r,t
def riemen(g,kl=(.42,.36,.27),n=5,wie=('.L','.R')):
    """ringen van gedraaide huid om de enkels"""
    f=g.k.f
    for z in wie:
        a,b=g.P.punt('foot'+z),g.P.punt('lowerleg01'+z);d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(d,x);B=g.o[g.bu]
        for i in range(n):
            c=a+d*(.28+.115*i)*f;s=np.abs((B-c)@d)<.10*f;q=B[s]-c;q=q[np.linalg.norm(q,axis=1)<1.0*f];rr=np.percentile(np.hypot(q@x,q@y),85)+.035*f if len(q)>4 else .45*f;m,k=40,8;th=np.linspace(0,2*np.pi,m,endpoint=False);ph=np.linspace(0,2*np.pi,k,endpoint=False);V=np.array([c+x*(math.cos(h)*(rr+.055*f*math.cos(p)))+y*(math.sin(h)*(rr+.055*f*math.cos(p)))+d*(.055*f*math.sin(p)) for h in th for p in ph]);T=np.array([t for u in range(m) for w in range(k) for t in([u*k+w,((u+1)%m)*k+w,((u+1)%m)*k+(w+1)%k],[u*k+w,((u+1)%m)*k+(w+1)%k,u*k+(w+1)%k])]);N=normaal(V,T)
            if ((V-c)*N).sum(1).mean()<0:T=T[:,::-1];N=-N
            W=np.zeros((len(V),4));W[:,0]=1;g.voeg('enkelring',STOF(kl,vuil=.5,grof=1.5),V,T,np.stack([np.repeat(th*.5,k),np.tile(ph*.05,m)],1),W,None,None,None,N)
# ---------- hoofddeksels en haardracht uit de bronnen
def _rooster(n,m,rond=True):
    ix=(lambda i,j:(i%n)*m+j) if rond else (lambda i,j:i*m+j);return np.array([t for i in range(n if rond else n-1) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])])
def _kop(g):
    L=g.L;V=g.V;f=g.k.f;q=V[g.bu[(L.kop>.9)]];oog=L.J['eye.L'][0][1];y0=oog+.45*f;s=np.abs(q[:,1]-y0)<.2*f;a=np.abs(q[s,0]).max();z1,z0=q[s,2].max(),q[s,2].min();return f,oog,q[:,1].max(),a,z0,z1
def puntmuts(g,mat,band,hoog=1.0):
    """rechtopstaande puntige muts van huid met een brede band (Khoi-vrouw, tekeningen rond 1700)"""
    f,oog,top,a,z0,z1=_kop(g);c=np.array([0,oog+.42*f,(z0+z1)/2]);b=(z1-z0)/2;n,m=110,30;th=np.linspace(0,2*np.pi,n,endpoint=False);H=top-c[1]+hoog*f;P=np.zeros((n,m,3));U=np.zeros((n,m,2))
    for j in range(m):
        u=j/(m-1);r=(1-u**1.5)**.75;ac=.55*(1-u)*0+.10*np.sin(3*th+u*4)*.12;P[:,j]=np.stack([np.sin(th)*(a+.13*f)*(r+ac),u*H-.38*f*np.clip(-np.cos(th),0,1)*(1-u)+.03*f*np.sin(5*th+u*9),np.cos(th)*(b+.13*f)*(r+ac)-.18*f*u],1)+c;U[:,j]=np.stack([th*.9*f,np.full(n,u*H)],1)
    g.hoofdding('puntmuts',mat,P.reshape(-1,3),_rooster(n,m),U.reshape(-1,2));B=P[:,:7]-c;B=B*np.array([1.05,1,1.05])+c;g.hoofdding('band',band,B.reshape(-1,3),_rooster(n,7),U[:,:7].reshape(-1,2))
def rondmuts(g,mat):
    """ronde muts van lamsvel met een knobbel en randen over de oren (Dapper 1668)"""
    doekje(g,mat,3,punt=0);f,oog,top,a,z0,z1=_kop(g);n,m=30,14;th=np.linspace(0,2*np.pi,n,endpoint=False);ph=np.linspace(0,np.pi,m);P=np.stack([np.sin(ph)[None]*np.sin(th)[:,None],np.tile(np.cos(ph),(n,1)),np.sin(ph)[None]*np.cos(th)[:,None]],2)*.17*f+np.array([0,top+.18*f,(z0+z1)/2-.1*f]);g.hoofdding('knobbel',mat,P.reshape(-1,3),_rooster(n,m),np.tile([0.,0.],(n*m,1)))
def kappie(g,mat):
    """witte kappie met diepe rand en een strook in de nek"""
    doekje(g,mat,2,punt=0);f,oog,top,a,z0,z1=_kop(g);cy=oog+.25*f;h=top-cy;n,m=90,18;ph=np.radians(np.linspace(-128,128,n));P=np.zeros((n,m,3));U=np.zeros((n,m,2));zs=(z0+z1)/2+.15*f
    for j in range(m):
        u=j/(m-1);P[:,j]=np.stack([np.sin(ph)*(a+(.17+.22*u)*f),cy+np.cos(ph)*(h+(.16+.16*u)*f)+.018*f*np.sin(ph*26)*u,zs+u*(z1-zs+.72*f)*(1-.16*(ph/2.23)**2)+0*ph],1);U[:,j]=np.stack([ph*1.0*f,np.full(n,u*1.3*f)],1)
    g.hoofdding('kappierand',mat,P.reshape(-1,3),_rooster(n,m,False),U.reshape(-1,2));n,m=100,14;th=np.radians(np.linspace(95,265,n));P=np.zeros((n,m,3))
    for j in range(m):u=j/(m-1);P[:,j]=np.stack([np.sin(th)*(a+(.10+.42*u)*f)*(1+.05*np.sin(th*34)*u),oog-.35*f-u*1.05*f+0*th,(z0+z1)/2+np.cos(th)*((z1-z0)/2+(.10+.34*u)*f)*(1+.05*np.sin(th*34)*u)],1)
    g.hoofdding('nekstrook',mat,P.reshape(-1,3),_rooster(n,m,False),np.stack([np.repeat(th*1.0,m),np.tile(np.linspace(0,1,m),n)],1))
def opgestoken(g,kl,speld=True):
    """glad naar achteren, met een knot en een grote gouden speld (Angas 1849)"""
    f=g.k.f;A,oog=_wortels(g);uq,iv=np.unique(A,return_inverse=True);tk=iv.reshape(-1,3);nk=normaal(g.V,g.L.t)[uq];d=np.sort(np.concatenate([tk[:,[0,1]],tk[:,[1,2]],tk[:,[2,0]]]),1);q=d[:,0].astype(np.int64)*10**7+d[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);P0=g.V[uq];rd=np.clip(cKDTree(P0[rp]).query(P0)[0]/.5,0,1)**.5;W=WM[uq];v=P0+nk*((.02+.13*rd)*f)[:,None];o=huid(g.P.M,v,W);f_,oog,top,a,z0,z1=_kop(g);g.voeg('haarkap',dict(soort='lok',kl=list(kl)),o,tk,np.stack([P0[:,0]*2.2,P0[:,2]*1.],1),vier(W),np.stack([np.full(len(uq),3.),np.zeros(len(uq))],1),None,None,normaal(o,tk))
    n,m=44,20;th=np.linspace(0,2*np.pi,n,endpoint=False);ph=np.linspace(0,np.pi,m);B=np.stack([np.sin(ph)[None]*np.sin(th)[:,None]*.46,np.tile(np.cos(ph),(n,1))*.40,np.sin(ph)[None]*np.cos(th)[:,None]*.34],2)*f*(1+.05*np.sin(th[:,None]*3+ph[None]*5)[:,:,None])+np.array([0,oog+.55*f,z0-.22*f]);g.hoofdding('knot',dict(soort='lok',kl=list(kl)),B.reshape(-1,3),_rooster(n,m),np.stack([np.repeat(th*1.2,m),np.tile(ph,n)],1))
    if speld:t=np.linspace(0,2*np.pi,10,endpoint=False);x=np.linspace(-.78,.78,8);P=np.stack([np.repeat(x,10)*f,np.tile(np.cos(t),8)*.035*f+oog+.62*f+np.repeat(x,10)*.10*f,np.tile(np.sin(t),8)*.035*f+z0-.26*f],1);T=np.array([q for i in range(7) for j in range(10) for q in([i*10+j,(i+1)*10+j,(i+1)*10+(j+1)%10],[i*10+j,(i+1)*10+(j+1)%10,i*10+(j+1)%10])]);g.hoofdding('speld',STOF((.62,.40,.10),ruw=.3,glans=1.,vuil=0),P,T,P[:,:2])
def krul2(s,kl,lengte=.30,lagen=11,grens=None,grof=1.):
    """kort kroeshaar in laagjes, alleen boven de haargrens (dus nooit bij neus, wenkbrauwen of kin)"""
    A,oog=_wortels(s);u,i=np.unique(A,return_inverse=True);t=i.reshape(-1,3);N=normaal(s.V,s.L.t)[u];P=s.V[u];e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**6+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**6,uu[cn==1]%10**6]));rd=np.clip(cKDTree(P[rp]).query(P)[0]/.24,0,1)**.5;V=[];T=[];ex=[]
    for j in range(lagen):h=(j+.4)/lagen;V.append(P+N*(lengte*h*np.maximum(rd,.12))[:,None]);T.append(t+j*len(P));ex.append(np.stack([np.full(len(P),h*3),np.maximum(rd,.05)],1))
    v=np.concatenate(V);W=np.tile(WM[u],(lagen,1));o=huid(s.P.M,v,W);Nn=huid(s.P.M,v+np.tile(N,(lagen,1))*.1,W)-o;Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);s.voeg('krul',dict(soort='krul',kl=list(kl),grof=grof),o,np.concatenate(T),v[:,:2]*.1,vier(W),np.concatenate(ex),None,None,Nn)

def snor(g,kl):
    """dunne opgekrulde snor, zoals op het portret van rond 1660"""
    f=g.k.f;V=g.V;L=g.L;b=g.bu;mond=V[np.unique(BF[np.isin(BG,['helper-r-eyelashes-1'])])] if False else None;nz=V[b][(np.abs(V[b][:,0])<.12*f)&(L.kop>.9)];oog=L.J['eye.L'][0][1];z_=nz[(nz[:,1]<oog-.25*f)&(nz[:,1]>oog-.75*f)];tip=z_[z_[:,2].argmax()];T=cKDTree(V[b]);y0=tip[1]-.175*f
    for s_ in(-1,1):
        for q in range(26):
            rg=np.random.default_rng(q*7+(s_>0));u0=q/25;x=s_*(.02+.22*u0**.9)*f;n=9;t=np.linspace(0,1,n);lx=(.07+.13*u0)*f*rg.uniform(.8,1.2);px=x+s_*lx*t;py=y0+rg.uniform(-.02,.035)*f-.045*f*np.sin(np.pi*np.clip((np.abs(px)/f-.02)/.34,0,1))+.11*f*np.clip((np.abs(px)/f-.24)/.22,0,1)**2;pz=np.zeros(n)
            for i in range(n):
                k=(np.abs(V[b][:,0]-px[i])<.09*f)&(np.abs(V[b][:,1]-py[i])<.10*f)&(V[b][:,2]>tip[2]-1.3*f);pz[i]=np.percentile(V[b][k][:,2],70) if k.any() else (pz[i-1] if i else tip[2]-.2*f)
            pz=np.convolve(np.r_[pz[0],pz,pz[-1]],[.25,.5,.25],'valid')+(.045+.03*rg.uniform(0,1))*f;P=np.stack([px,py,pz],1);r=.024*f*(1-.7*t)*(1.15-.35*u0);an=np.linspace(0,2*np.pi,5,endpoint=False);X=np.concatenate([P[i]+np.stack([np.zeros(5),np.cos(an)*r[i],np.sin(an)*r[i]],1) for i in range(n)]);Tq=np.array([z for i in range(n-1) for j in range(5) for z in([i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5],[i*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5])]);g.hoofdding('snor',dict(soort='lok',kl=list(kl)),X,Tq,np.stack([np.tile(an*.2,n)+q,np.repeat(t*.4,5)],1))

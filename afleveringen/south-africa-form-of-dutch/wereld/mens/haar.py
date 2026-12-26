# los haar: honderden lokken die van de haarwortel af over het hoofd vallen, met een scheiding. plus muts en sandalen
from kleerkast import *
def _wortels(s,grens=.24,rug=True):
    """driehoeken van de hoofdhuid (op de huidkaart van een kort geknipt hoofd is dat het donkere deel)"""
    im=np.asarray(Image.open(SKN('young_african_male')+'/young_darkskinned_male_diffuse.png').convert('L')).astype(float)/255;hh,ww=im.shape;m=(BG=='body');fv,ft=BF[m],BFT[m];a,b=tri2(fv,ft);uv=BT[b].mean(1);l=im[np.clip(((1-uv[:,1])*hh).astype(int),0,hh-1),np.clip((uv[:,0]*ww).astype(int),0,ww-1)];oog=s.V[np.unique(BF[BG=='helper-l-eye'])][:,1].mean()
    f=s.m.H/17.2;c=s.V[a].mean(1);kp=s.V[s.bu][s.L.kop>.9];cz=(kp[:,2].min()+kp[:,2].max())/2;zv=kp[:,2].max()
    # haargrens: boven het voorhoofd, voor het oor langs omlaag, en onderaan tot in de nek. wenkbrauwen, ogen en baard doen niet mee
    lijn=oog+f*np.interp((c[:,2]-cz)/(zv-cz+1e-6),[-1,-.45,-.10,.12,.40,.66,1.],[-.75,-.70,-.35,.02,.42,.70,.86])+f*(.030*np.sin(c[:,0]*6.1/f+oog)+.022*np.sin(c[:,0]*13.7/f+2.1*oog))
    k=(WM[a].dot(KOPW).min(1)>.8)&(c[:,1]>lijn);return a[k],oog
def _rdaf(v,t,maat):
    """0 aan de rand van een stuk, 1 verder naar binnen"""
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1).astype(np.int64);u,c=np.unique(e[:,0]*10**7+e[:,1],return_counts=True);r=np.unique(np.concatenate([u[c==1]//10**7,u[c==1]%10**7])).astype(int);return np.clip(cKDTree(v[r]).query(v)[0]/maat,0,1) if len(r) else np.ones(len(v))
def lokken(s,kl,lengte=2.7,n=640,dik=.058,golf=.06,scheiding=0.,seed=1,hoed=False,krulf=None,breed=.150):
    VN=[]
    rng=np.random.default_rng(seed);f=s.m.H/17.2;A,oog=_wortels(s);V=s.V
    if hoed:A=A[V[A][:,:,1].mean(1)<oog+.66*f]
    # donkere ondergrond op de hoofdhuid, zodat er geen huid tussen de lokken door schijnt
    uq,iv=np.unique(A,return_inverse=True);tk=iv.reshape(-1,3);nk=normaal(V,s.L.t)[uq];vk=V[uq]+nk*.022*f;Wk=WM[uq];ok=huid(s.P.M,vk,Wk);rdk=_rdaf(vk,tk,.22*f);s.voeg('haarkap',dict(soort='kap',kl=[q*.60 for q in kl]),ok,tk,np.stack([V[uq][:,0]*1.0,V[uq][:,1]*1.0],1),vier(Wk),np.stack([np.full(len(uq),3.),rdk],1),None,None,normaal(ok,tk))
    def zet(v,T,N,uv):
        R,t_=s.P.M['head'];o=v@R.T+t_;No=N@R.T;F=np.cross(o[T[:,1]]-o[T[:,0]],o[T[:,2]]-o[T[:,0]])
        if (F*No[T[:,0]]).sum(1).mean()<0:T=T[:,::-1]
        W=np.zeros((len(v),4));W[:,1]=1;s.voeg('lokken',dict(soort='hk',kl=list(kl)),o,T,uv,W,np.stack([np.full(len(v),3.),VT_[0] if len(VT_[0])==len(v) else np.zeros(len(v))],1),None,None,No)
    VT_=[KLAD.get((s.naam,'lokv'),np.zeros(0))]
    if (s.naam,'lok') in KLAD:return zet(*KLAD[(s.naam,'lok')])
    P=V[A];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*(1+1.6*np.exp(-rdk[tk].mean(1)*3.));t=rng.choice(len(A),n,p=ar/ar.sum());w=rng.dirichlet((1,1,1),n);R0=(P[t]*w[:,:,None]).sum(1)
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
        w_=breed*f*rng.uniform(.70,1.30)*(.62+.38*np.sin(np.pi*np.clip(u*.8+.12,0,1)))*(1-.42*u**2.2);X=np.stack([pad-bn*w_[:,None]*.5,pad+nn*(w_*.20)[:,None],pad+bn*w_[:,None]*.5],1).reshape(-1,3);No=np.stack([nn-bn*.55,nn,nn+bn*.55],1).reshape(-1,3);No/=np.linalg.norm(No,axis=1,keepdims=True)
        T=[t_ for a in range(len(pad)-1) for c in range(2) for t_ in ([a*3+c,(a+1)*3+c,(a+1)*3+c+1],[a*3+c,(a+1)*3+c+1,a*3+c+1])]
        VV.append(X);N_.append(No);TT_.append(np.array(T)+off);UV.append(np.stack([i+np.tile([0,.49,.98],len(pad)),np.repeat(u*L,3)],1));VN.append(np.repeat(u,3));off+=len(X)
    v=np.concatenate(VV);T=np.concatenate(TT_);N=np.concatenate(N_);uv=np.concatenate(UV);KLAD[(s.naam,'lok')]=(v,T,N,uv);KLAD[(s.naam,'lokv')]=VT_[0]=np.concatenate(VN);zet(v,T,N,uv)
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
        iy=lambda i,j:i*mm+j;Tq=np.array([q for i in range(nn-1) for j in range(mm-1) for q in ([iy(i,j),iy(i+1,j),iy(i+1,j+1)],[iy(i,j),iy(i+1,j+1),iy(i,j+1)])]);_leg(g,'halsdoek',mat,Q.reshape(-1,3),Tq,np.stack([np.repeat(t*punten,mm),np.tile(np.linspace(0,.4,mm),nn)],1),voor=True)
def _borst(g):
    B=g.V[g.bu];y=np.linspace(g.k.tai,g.k.nek[1]+.4,30);z=np.array([B[(np.abs(B[:,1]-q)<.15)&(np.abs(B[:,0])<.4*g.k.f)][:,2].max() if ((np.abs(B[:,1]-q)<.15)&(np.abs(B[:,0])<.4*g.k.f)).any() else 0 for q in y]);return y,z
def _leg(g,naam,mat,v,T,uv,voor=False):
    """vorm uit de ruststand met het bovenlijf mee in de houding zetten"""
    d,i=g.L.T.query(v,k=6);w=1/(d+.08);w/=w.sum(1,keepdims=True);W=(g.L.W[i]*w[:,:,None]).sum(1);W[:,ARMB]=0;W/=W.sum(1,keepdims=True);o=huid(g.P.M,v,W);N=normaal(o,T);c=o.mean(0)
    if (N[:,2].mean()<0 if voor else ((o-c)*N).sum(1).mean()<0):T=T[:,::-1];N=-N
    g.voeg(naam,mat,o,T,uv,vier(W),np.stack([np.full(len(v),3.),np.zeros(len(v))],1),None,None,N)
class LijfP:
    """het lichaam in de houding, zonder onderarmen: daar valt een losse mantel overheen"""
    def __init__(s,g,tot=1.02):
        L=g.L;o=g.o[g.bu];N=normaal(g.o,L.t)[g.bu];k=(L.la<tot)|(L.arm<.4);s.P=o[k];s.N=N[k];s.T=cKDTree(s.P);s.kop=L.kop[k];s.arm=L.arm[k];s.W=L.W[k]
    def afst(s,Q):
        d,i=s.T.query(Q,k=5);w=1/(d+1e-3)**2;w/=w.sum(1,keepdims=True);v=((Q[:,None]-s.P[i])*s.N[i]).sum(-1);sg=(v*w).sum(1);d0=d[:,0];return np.where(d0>.35,np.sign(sg)*d0,sg),(s.arm[i]*w).sum(1),(s.kop[i]*w).sum(1)
def mantel_los(g,naam,mat,onder_,straal,open_=(.10,.55),off=.30,hoog=.12,massa=.6,buig=3.,na=26,h=.17,kraag=0.,hoek=0.,armvrij=False):
    """mantel van huid of stof die van de schouders valt. onder_: hoogte van de zoom (dm), straal: wijdte onderaan (dm), open_: halve opening bij de hals en bij de zoom"""
    lu=getattr(g,'lus',None);kd=KLAD.get((g.naam,naam))
    if lu and kd and lu['fase']>0:                                   # volgende fase van dezelfde pas
        r=Gl.glad(rond(kd['f'],lu['fase'],1,len(lu.get('E',[]))),kd['W_'],14,2);r=Gl.buiten(r,cKDTree(g.o[g.bu]),g.o[g.bu],normaal(g.o,g.L.t)[g.bu],.05,kd['W_']);N=normaal(r,kd['t']);[g.voeg(naam,mat,r,T1,uv,kd['W'],kd['ex'],None,None,N) for T1,uv in kd['L']];g.bots=g.bots+[g.bots[0]];return r,kd['t']
    f=g.k.f;LP=LijfP(g);R,t0=g.P.M['spine01'];nk=R@g.L.J['neck01'][0]+t0;sh=[g.P.punt('upperarm01'+z) for z in('.L','.R')];ys=(sh[0][1]+sh[1][1])/2;zc=(sh[0][2]+sh[1][2])/2;br=abs(sh[0][0]-sh[1][0])/2;yt=ys+.10*f;r0=br+.42*f
    def F(Q):
        d,arm,kop=LP.afst(Q);ch,sh_=math.cos(math.radians(hoek)),math.sin(math.radians(hoek));xr=(Q[:,0]-nk[0])*ch-(Q[:,2]-zc)*sh_;zr=(Q[:,0]-nk[0])*sh_+(Q[:,2]-zc)*ch;k=np.clip((yt-Q[:,1])/(yt-onder_),0,1.1);r=r0+(straal-r0)*k**.8;a=np.arctan2(Q[:,0],Q[:,2]-zc);ko=np.maximum(np.hypot(Q[:,0],(Q[:,2]-zc)*(1.42-.30*k))-r*(1+.035*np.cos(7*a)*k),Q[:,1]-yt);e=smin(d-off*f,ko,.42*f);u=np.clip((nk[1]-Q[:,1])/(nk[1]-onder_),0,1);w=(open_[0]+(open_[1]-open_[0])*u)*f
        sn=np.maximum.reduce([onder_-Q[:,1]+.10*f*np.sin(a*3+1),(Q[:,1]-(nk[1]+(hoog+kraag)*f))-.30*np.maximum(0,nk[2]-Q[:,2])+.42*np.maximum(0,Q[:,2]-nk[2]),np.where(zr>.05*f,w-np.abs(xr),-1.)]+([np.minimum(-(1.04+.46*np.clip((ys-Q[:,1])/(2.4*f),0,1))*f-Q[:,0],Q[:,2]-(zc-.42*f))] if armvrij else []));return smax(e,onder_-.2-Q[:,1],.05),sn
    b=max(straal,r0)+1.0;lo,hi=(-b,onder_-.6,zc-b),(b,nk[1]+1.1*f,zc+b);v,t=kleed(LP,F,lo,hi,h*f**.5);K=g.NKK;B=[([g.o[g.bu]]*K,g.bt,.0045)]+[([fr[-1]]*K,tt,dk) for fr,tt,dk in g.bots[1:]]
    va=np.where(v[:,1]>nk[1]-.42*f,.80,0.)*(np.hypot(v[:,0]-nk[0],v[:,2]-nk[2])<1.15*f)
    sl=hashlib.md5(repr((v.round(2).sum(0).tolist(),len(v),na,massa,buig,[len(q[1]) for q in B],g.o.round(2).sum(0).tolist())).encode()).hexdigest()[:12];p=M0+f'sim/{g.naam}_{naam}_{sl}.npz'
    if lu:
        p=p.replace('.npz','_L.npz');n0=g.NKK-1;Ta=[1,1+na]+[1+na+2*(j+1) for j in range(len(g.KEYS)-g.NKK)];ln=lambda fr:[fr[n0],fr[n0]]+list(fr[n0+1:]);R0,tt0=g.KEYS[n0]['spine01'];vr=(v-tt0)@R0;rk=[vr@M['spine01'][0].T+M['spine01'][1] for M in ln(g.KEYS)]
        if os.path.exists(p):FRk=list(np.load(p)['f'].astype(float))
        else:FRk=simuleer((v,t),[(ln(fr),tt,dk) for fr,tt,dk in g.bots],Ta,len(Ta),0,vast=va,rek=rk,grond=g.m.y0+.02 if g.grond else None,neem=Ta,massa=massa,buig=buig);np.savez(p,f=np.array(FRk,np.float32))
        r=rond(FRk,0,1,len(lu.get('E',[])));KLAD[(g.naam,naam)]=kd=dict(f=FRk,t=t,L=[])
    elif os.path.exists(p):r=np.load(p)['r']
    else:r=simuleer((v,t),B,2,K,na,vast=va,rek=[v]*K,grond=g.m.y0+.02 if g.grond else None,neem=None,massa=massa,buig=buig);np.savez(p,r=r)
    W_=Gl.Weefsel(t,len(v));r=Gl.glad(r,W_,14,2);r=Gl.buiten(r,cKDTree(g.o[g.bu]),g.o[g.bu],normaal(g.o,g.L.t)[g.bu],.05,W_)
    if lu:kd['W_']=W_
    N=normaal(r,t);d,i=LP.T.query(r,k=4);w=1/(d+.08);w/=w.sum(1,keepdims=True);W=(LP.W[i]*w[:,:,None]).sum(1)
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**7+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);rd=cKDTree(v[rp]).query(v)[0];a=np.arctan2(v[:,0],v[:,2]-zc+1e-6)
    nv=np.abs(a[t].max(1)-a[t].min(1))>3.;T1=t[~nv];uv=np.stack([a*1.75,v[:,1]],1);g.voeg(naam,mat,r,T1,uv,vier(W),np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N)
    if nv.any():                                                   # naad achter: dezelfde punten, andere maat voor het patroon
        uv2=uv.copy();m=a<0;uv2[m,0]+=2*np.pi*1.75;g.voeg(naam,mat,r,t[nv],uv2,vier(W),np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N)
    if lu:
        kd['W']=vier(W);kd['ex']=np.stack([np.minimum(rd,3),np.zeros(len(v))],1);kd['L']=[(T1,uv)]+([(t[nv],uv2)] if nv.any() else []);g.bots=g.bots+[([FRk[1]]*g.NKK+list(FRk[2:]),t,.0045)];return r,t
    g.bots=g.bots+[([r]*K,t,.0045)];return r,t
def schootkleed(g,mat,R=.55,off=.19,na=24,h=.10):
    """lang gewaad van iemand in kleermakerszit: valt vanaf de taille over schoot, knieen en voeten tot op de grond"""
    from scipy import ndimage as nd
    f=g.k.f;L=g.L;o=g.o[g.bu];vl=g.m.y0;h=h*f;rm=g.k.tai+.03;R0,t0=g.P.M['spine04'];hg=lambda v:((v-t0)@R0)[:,1]-rm
    Q=[o[(L.arm<.3)&(L.kop<.3)]]+[d['v'][d['W'][:,2:].sum(1)<.12] for d in g.D if d['mat'].get('soort')=='stof' and d['naam'] in('broek','hemd','tailleband')];Q=np.concatenate(Q);Q=Q[hg(Q)<.55*f]
    A=o[(L.arm>.3)&(L.la>.9)];lo=Q.min(0)-1.3*f;hi=Q.max(0)+1.3*f;lo[1]=vl-.6*f;G=[np.arange(lo[k],hi[k]+h,h) for k in range(3)];sh=tuple(len(q) for q in G);X,Y,Z=np.meshgrid(*G,indexing='ij');P=np.stack([X,Y,Z],-1).reshape(-1,3)
    d=cKDTree(Q).query(P,distance_upper_bound=R*f+h)[0].reshape(sh);vol=d<R*f;vol=np.maximum.accumulate(vol[:,::-1],axis=1)[:,::-1]                      # alles onder de benen hoort erbij: de stof valt recht naar beneden
    ed=nd.distance_transform_edt(vol)*h;eb=nd.distance_transform_edt(~vol)*h;s=np.where(vol,(R-off)*f-ed,(R-off)*f+eb)
    # onder de handen door
    XZ=np.stack([X[:,0].ravel(),Z[:,0].ravel()],1);yh=np.full(len(XZ),99.);[yh.__setitem__(q,min(yh[q],A[i,1])) for i,l in enumerate(cKDTree(XZ).query_ball_point(A[:,[0,2]],.24*f)) for q in l]
    yb=np.full(len(XZ),-99.);[yb.__setitem__(q,max(yb[q],Q[i,1])) for i,l in enumerate(cKDTree(XZ).query_ball_point(Q[:,[0,2]],.14*f)) for q in l]
    kap=np.where(yh<90,np.maximum(yh-.12*f,yb+.06*f),99.).reshape(X[:,0].shape);s=np.maximum(s,Y-kap[:,None,:]);s=nd.gaussian_filter(np.clip(s,-1.2*f,1.2*f),1.15)
    v,t,_,_=measure.marching_cubes(s,0.);v=v*h+lo;t=t[:,::-1];v,t=knip(v,t,np.maximum(vl+.05*f-v[:,1],hg(v)));u,i=np.unique(t,return_inverse=True);v=v[u];t=i.reshape(-1,3);N=normaal(v,t)
    if N[:,1].mean()<0:t=t[:,::-1]
    K=g.NKK;B=[([g.o[g.bu]]*K,g.bt,.0045)]+[([fr[-1]]*K,tt,dk) for fr,tt,dk in g.bots[1:]];va=np.where(hg(v)>-.22*f,1.,0.);sl=hashlib.md5(repr((v.round(2).sum(0).tolist(),len(v),na,[len(q[1]) for q in B])).encode()).hexdigest()[:12];p=M0+f'sim/{g.naam}_schoot_{sl}.npz'
    if os.path.exists(p):r=np.load(p)['r']
    else:r=simuleer((v,t),B,2,K,na,vast=va,rek=[v]*K,grond=vl+.02,neem=None,massa=.30,buig=.9);np.savez(p,r=r)
    W_=Gl.Weefsel(t,len(v));r=Gl.glad(r,W_,14,2);r=Gl.buiten(r,cKDTree(g.o[g.bu]),g.o[g.bu],normaal(g.o,g.L.t)[g.bu],.05,W_);N=normaal(r,t);rd=cKDTree(v[W_.rd>0]).query(v)[0];W=np.zeros((len(v),4));W[:,0]=1
    g.voeg('schoot',mat,r,t,np.stack([v[:,0],v[:,2]-v[:,1]],1),W,np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N);g.bots=g.bots+[([r]*K,t,.0045)];return r,t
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
def opgestoken(g,kl,speld=True,knot=True,vol=.13):
    """glad naar achteren, met een knot en een grote gouden speld (Angas 1849)"""
    f=g.k.f;A,oog=_wortels(g);uq,iv=np.unique(A,return_inverse=True);tk=iv.reshape(-1,3);nk=normaal(g.V,g.L.t)[uq];d=np.sort(np.concatenate([tk[:,[0,1]],tk[:,[1,2]],tk[:,[2,0]]]),1);q=d[:,0].astype(np.int64)*10**7+d[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);P0=g.V[uq];rd=np.clip(cKDTree(P0[rp]).query(P0)[0]/.5,0,1)**.5;W=WM[uq];v=P0+nk*((.02+vol*rd)*f)[:,None];o=huid(g.P.M,v,W);f_,oog,top,a,z0,z1=_kop(g);g.voeg('haarkap',dict(soort='lok',kl=list(kl)),o,tk,np.stack([P0[:,0]*2.2,P0[:,2]*1.],1),vier(W),np.stack([np.full(len(uq),3.),np.zeros(len(uq))],1),None,None,normaal(o,tk))
    if not knot:return
    n,m=44,20;th=np.linspace(0,2*np.pi,n,endpoint=False);ph=np.linspace(0,np.pi,m);B=np.stack([np.sin(ph)[None]*np.sin(th)[:,None]*.46,np.tile(np.cos(ph),(n,1))*.40,np.sin(ph)[None]*np.cos(th)[:,None]*.34],2)*f*(1+.05*np.sin(th[:,None]*3+ph[None]*5)[:,:,None])+np.array([0,oog+.55*f,z0-.22*f]);g.hoofdding('knot',dict(soort='lok',kl=list(kl)),B.reshape(-1,3),_rooster(n,m),np.stack([np.repeat(th*1.2,m),np.tile(ph,n)],1))
    if speld:t=np.linspace(0,2*np.pi,10,endpoint=False);x=np.linspace(-.78,.78,8);P=np.stack([np.repeat(x,10)*f,np.tile(np.cos(t),8)*.035*f+oog+.62*f+np.repeat(x,10)*.10*f,np.tile(np.sin(t),8)*.035*f+z0-.26*f],1);T=np.array([q for i in range(7) for j in range(10) for q in([i*10+j,(i+1)*10+j,(i+1)*10+(j+1)%10],[i*10+j,(i+1)*10+(j+1)%10,i*10+(j+1)%10])]);g.hoofdding('speld',STOF((.62,.40,.10),ruw=.3,glans=1.,vuil=0),P,T,P[:,:2])
def krul2(s,kl,lengte=.30,lagen=11,grens=None,grof=1.):
    """kort kroeshaar in laagjes, alleen boven de haargrens (dus nooit bij neus, wenkbrauwen of kin)"""
    A,oog=_wortels(s);u,i=np.unique(A,return_inverse=True);t=i.reshape(-1,3);N=normaal(s.V,s.L.t)[u];P=s.V[u];e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**6+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**6,uu[cn==1]%10**6]));d_=cKDTree(P[rp]).query(P)[0];rd=np.clip(d_/.30,0,1)**.5;rz=np.clip(d_/.50,0,1);V=[];T=[];ex=[]
    for j in range(lagen):h=(j+.4)/lagen;V.append(P+N*(lengte*h*np.maximum(rd,.12))[:,None]);T.append(t+j*len(P));ex.append(np.stack([np.full(len(P),h*3),rz],1))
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

# ---------- afwerking: manchetten en knopen
def manchet(g,mat,hoog=.45,uit=.05,wie=(-1,1),naam='manchet',taps=.10):
    """band om de pols, over het einde van de mouw; sluit de mouw netjes af"""
    f=g.k.f;P=g.P;B=g.o[g.bu];M=[d['v'] for d in g.D if d['naam'] in('hemd','jas') and d['mat'].get('soort')=='stof'];Q=np.concatenate(M) if M else np.zeros((0,3))
    for zij in wie:
        z='.L' if zij>0 else '.R';a,b=P.punt('wrist'+z),P.punt('lowerarm01'+z);d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,[0,1.,0]) if abs(d[1])<.9 else np.cross(d,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(d,x);n,m=44,9;S=np.linspace(-.02*f,hoog*f,m);R=np.zeros((m,n));th=np.linspace(0,2*np.pi,n,endpoint=False)
        for j,s in enumerate(S):
            c=a+d*s
            for C,q_,ex in((B,92,.045*f),(Q,60,.02*f)):
                k=np.abs((C-c)@d)<.11*f;q=C[k]-c;ro=np.hypot(q@x,q@y);k2=ro<.80*f;q=q[k2];ro=ro[k2]
                if len(ro)<6:continue
                an=np.arctan2(q@y,q@x)
                for i,h in enumerate(th):
                    dd=np.abs((an-h+np.pi)%(2*np.pi)-np.pi)<.42
                    if dd.sum()>1:R[j,i]=max(R[j,i],min(np.percentile(ro[dd],q_)+ex,.50*f))
        ok=R>0;gem=R[ok].mean() if ok.any() else .35*f;R=np.where(ok,R,gem)
        for _ in range(5):R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
        R=np.minimum(R,np.percentile(R,75)*1.12)+uit*f+taps*f*np.linspace(0,1,m)[:,None]**1.5;R[0]-=.030*f;V=np.array([a+d*S[j]+x*(math.cos(h)*R[j,i])+y*(math.sin(h)*R[j,i]) for i,h in enumerate(th) for j in range(m)]);T=_rooster(n,m);N=normaal(V,T);c=np.repeat(a[None],len(V),0)+np.outer((V-a)@d,d)
        if ((V-c)*N).sum(1).mean()<0:T=T[:,::-1];N=-N
        W=np.zeros((len(V),4));W[:,3 if zij>0 else 2]=1;e=np.minimum(S-S[0],S[-1]-S);g.voeg(naam,mat,V,T,np.stack([np.repeat(th*.42*f,m),np.tile(S,n)],1),W,np.stack([np.minimum(np.tile(e,n)*3,3),np.zeros(len(V))],1),None,None,N)
def knopen(g,laag,kl,n,y0,y1,open_=False,r=.042,glans=1.,dx=.10):
    """rij knopen op een kledingstuk: midden voor, of langs de rand van een open voorpand"""
    if laag not in getattr(g,'KLR',{}):return
    v,t,w,p=g.KLR[laag];f=g.k.f;N=normaal(p,t);zc=(g.k.z0+g.k.z1)/2;VV=[];TT=[];NN=[];o=0
    for y in np.linspace(y1,y0,n):
        k=np.where((np.abs(v[:,1]-y)<.15*f)&(v[:,2]>zc+.15*f)&(np.abs(v[:,0])<1.6*f))[0]
        if not len(k):continue
        if open_:
            q=k[v[k,0]<0]
            if not len(q):continue
            x0=v[q,0].max()-dx*f;j=q[np.abs(v[q,0]-x0)<.11*f]
        else:j=k[np.abs(v[k,0])<.12*f]
        if len(j)<2:continue
        w_=np.exp(-((v[j,1]-y)/(.07*f))**2)+1e-3;w_/=w_.sum();c=(p[j]*w_[:,None]).sum(0);nn=(N[j]*w_[:,None]).sum(0);nn/=np.linalg.norm(nn)+1e-9;a=np.cross(nn,[0,1.,0]);a/=np.linalg.norm(a)+1e-9;b=np.cross(nn,a);m1,m2=10,5;th=np.linspace(0,2*np.pi,m1,endpoint=False);ph=np.linspace(0,np.pi/2,m2);X=np.array([c+(a*math.cos(h)+b*math.sin(h))*math.sin(q)*r*f+nn*(math.cos(q)*r*.62*f+.012*f) for h in th for q in ph]);T=_rooster(m1,m2);n_=normaal(X,T)
        if (n_@nn).mean()<0:T=T[:,::-1];n_=-n_
        VV.append(X);TT.append(T+o);NN.append(n_);o+=len(X)
    if VV:V=np.concatenate(VV);W=np.zeros((len(V),4));W[:,0]=1;g.voeg('knoop',STOF(kl,ruw=.34,glans=glans,vuil=0.),V,np.concatenate(TT),V[:,:2]*.1,W,np.stack([np.full(len(V),3.),np.zeros(len(V))],1),None,None,np.concatenate(NN))
def zachteborst(V,f,hoe=.24):
    """borstkas zachter en minder uitgesproken, zodat stof er los overheen valt"""
    w=WM[:,NRB['breast.L']]+WM[:,NRB['breast.R']];k=w>.02;V=V.copy();V[:,2]-=w*hoe*f;q=BF[BG=='body'];e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]);from scipy.sparse import coo_matrix;A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(V),len(V))).tocsr();A.data[:]=1;d=np.maximum(np.asarray(A.sum(1)).ravel(),1);m=np.clip(w*3,0,1)[:,None]
    for _ in range(22):V=V+.5*m*((A@V)/d[:,None]-V)
    return V

# ---------- korte haren uit een stuk huid: baard, snor, bakkebaard
def haartjes(g,naam,kl,R0,N0,D0,lengte,breed,seed=1,seg=4,zwaar=.5,var=.35,W=None):
    """R0 wortels, N0 huidnormalen, D0 groeirichting; elk haarbaantje buigt onder zijn gewicht (alles in rust)"""
    rng=np.random.default_rng(seed);n=len(R0);f=g.k.f;L=lengte*f*rng.uniform(1-var,1+var,n);d=N0*.45+D0+rng.normal(0,.22,(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);P=[R0+N0*.004*f];v=d
    for j in range(seg):v=v+np.array([0,-zwaar/seg,0]);v/=np.linalg.norm(v,axis=1,keepdims=True);P.append(P[-1]+v*(L/seg)[:,None])
    P=np.stack(P,1);tg=np.gradient(P,axis=1);tg/=np.linalg.norm(tg,axis=2,keepdims=True)+1e-9;bn=np.cross(tg,N0[:,None]);bn/=np.linalg.norm(bn,axis=2,keepdims=True)+1e-9;nn=np.cross(bn,tg);u=np.linspace(0,1,seg+1);w=(breed*f*rng.uniform(.7,1.3,n))[:,None]*(1-.55*u[None]**2);X=np.stack([P-bn*w[:,:,None]*.5,P+bn*w[:,:,None]*.5],2).reshape(-1,3);No=np.stack([nn-bn*.5,nn+bn*.5],2).reshape(-1,3);No/=np.linalg.norm(No,axis=1,keepdims=True);m=seg+1;b=np.arange(n)[:,None]*(2*m);T=np.concatenate([np.concatenate([b+2*a+np.array([[0,2,3]]),b+2*a+np.array([[0,3,1]])]) for a in range(seg)]);uv=np.stack([np.repeat(np.arange(n),2*m)+np.tile([0,.98],n*m),np.tile(np.repeat(u,2),n)*np.repeat(L,2*m)],1);vn=np.tile(np.repeat(u,2),n)
    Wv=np.repeat(W,2*m,0);o=huid(g.P.M,X,Wv);N2=huid(g.P.M,X+No*.1,Wv)-o;N2/=np.linalg.norm(N2,axis=1,keepdims=True);g.voeg(naam,dict(soort='hk',kl=list(kl),kort=1),o,T,uv,vier(Wv),np.stack([np.full(len(X),3.),vn],1),None,None,N2)
def _uitkaart(g,stuk,n,seed,drempel=110,keur=None):
    """wortels gelijk verdeeld over het dekkende deel van een baardkaart"""
    d=U+'bodyparts06_cc-by/clothes/'+stuk;c=mhclo(d+'/'+[q for q in os.listdir(d) if q.endswith('.mhclo')][0]);V,VT,fv,ft=leesobj(d+'/'+c['obj']);P,W=pas(c,g.V);a,b=tri2(fv,ft);im=np.asarray(Image.open(d+'/'+[q for q in os.listdir(d) if q.endswith('.png') and 'normal' not in q and '_hn' not in q][0]).convert('RGBA'))[...,3];hh,ww=im.shape;rng=np.random.default_rng(seed);A=P[a];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1);t=rng.choice(len(a),n*5,p=ar/ar.sum());w=rng.dirichlet((1,1,1),n*5);uv=(VT[b[t]]*w[:,:,None]).sum(1);al=im[np.clip(((1-uv[:,1])*hh).astype(int),0,hh-1),np.clip((uv[:,0]*ww).astype(int),0,ww-1)];X=(A[t]*w[:,:,None]).sum(1);k=al>drempel*rng.uniform(.4,1.6,len(al))
    if keur is not None:k&=keur(X)
    k=np.where(k)[0][:n];X=X[k];Wv=(W[a[t[k]]]*w[k][:,:,None]).sum(1);_,i=g.L.T.query(X,k=3);N=g.L.N[i].mean(1);N/=np.linalg.norm(N,axis=1,keepdims=True);return X,N,Wv
def baard(g,kl,soort='kort',seed=1):
    """echte haren: kort geknipt, halflang of vol; met snor"""
    f=g.k.f;L,n,br,zw={'kort':(.105,1500,.050,.35),'half':(.27,1900,.060,.75),'lang':(.62,2300,.075,1.0)}[soort];X,N,W=_uitkaart(g,'grinsegold_full_beard',n,seed);oog=g.L.J['eye.L'][0][1];kin=X[:,1].min();k=np.clip((X[:,1]-kin)/(oog-.55*f-kin),0,1);X2=X;D=np.stack([np.sign(X[:,0])*.12*np.ones(len(X)),-np.ones(len(X)),.30*np.ones(len(X))],1);LL=L*(1.05-.72*k)                                           # onder langer dan bij het oor
    for q in range(4):
        s=(k>=q/4)&(k<(q+1)/4+(q==3))
        if s.sum()>5:haartjes(g,'baard',kl,X2[s],N[s],D[s],float(LL[s].mean()),br,seed+q,5 if soort=='lang' else 3,zw,.38,W[s])
    snorhaar(g,kl,seed+9,.13 if soort!='kort' else .09,360)
def snorhaar(g,kl,seed=1,lengte=.085,n=150):
    f=g.k.f;X,N,W=_uitkaart(g,'grinsegold_moustache',n,seed);s=np.sign(X[:,0]+1e-6);b=np.clip(np.abs(X[:,0])/(.30*f),0,1);D=np.stack([s*(.55+.75*b),-.70+.15*b,.12+0*b],1);haartjes(g,'snorhaar',kl,X,N*.6,D,lengte,.045,seed,3,.30,.30,W)
def bakkebaard(g,kl,maat=1.,seed=1):
    """bakkebaarden van rond 1825"""
    f=g.k.f;V=g.V;b=g.bu;kp=b[g.L.kop>.9];q=V[kp];oog=g.L.J['eye.L'][0][1];cz=(q[:,2].min()+q[:,2].max())/2;bx=np.abs(q[:,0]).max();t=g.L.t;c=V[t].mean(1);k=(WM[t].dot(KOPW).min(1)>.8)&(c[:,1]<oog+.30*f)&(c[:,1]>oog-(.35+.62*maat)*f)&(c[:,2]>cz+.02*f+.22*f*np.clip((oog-c[:,1])/f,0,1))&(c[:,2]<cz+(.34+.10*np.clip((oog-c[:,1])/f,0,1))*f)&(np.abs(c[:,0])>.60*bx);T=t[k]
    if not len(T):return
    A=V[T];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1);rng=np.random.default_rng(seed);n=720;i=rng.choice(len(T),n,p=ar/ar.sum());w=rng.dirichlet((1,1,1),n);X=(A[i]*w[:,:,None]).sum(1);Wv=(WM[T[i]]*w[:,:,None]).sum(1);_,j=g.L.T.query(X,k=3);N=g.L.N[j].mean(1);N/=np.linalg.norm(N,axis=1,keepdims=True);D=np.tile([0,-.9,.35],(n,1));haartjes(g,'bakkebaard',kl,X,N*.7,D,.15,.055,seed,3,.3,.35,Wv)
# ---------- hoofddoek, linnen muts en kappie
def _vrijvanhoofd(g,P,af):
    """punten net buiten het hoofd houden"""
    b=g.bu[(g.L.kop>.55)];T=cKDTree(g.V[b]);N=g.L.N[(g.L.kop>.55)];sh=P.shape;p=P.reshape(-1,3).copy()
    for _ in range(3):d,i=T.query(p,k=4);w=1/(d+.03)**2;w/=w.sum(1,keepdims=True);n=(N[i]*w[:,:,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;s=(((p[:,None]-g.V[b][i])*N[i]).sum(-1)*w).sum(1);h=np.where(s<af,af-s,0);p+=n*h[:,None]
    return p.reshape(sh)
def hoofddoek(g,mat,seed=1,slagen=5,dik=.15,punt=1.):
    """doek die om het hoofd is gewonden en laag in de nek geknoopt"""
    f,oog,top,a,z0,z1=_kop(g);rng=np.random.default_rng(seed);cz=(z0+z1)/2;n,m=132,40;th=np.linspace(0,2*np.pi,n,endpoint=False);P=np.zeros((n,m,3));U_=np.zeros((n,m,2));vo=np.cos(th);c0=np.array([0,oog+.42*f,cz-.05*f]);b=(z1-z0)/2
    # ondergrond: volgt het hoofd van kruin tot haargrens, half over de oren, tot in de nek
    rand=oog+f*np.interp(vo,[-1,-.45,0,.35,.75,1],[-.62,-.58,-.22,.18,.50,.58])
    for j in range(m):
        u=j/(m-1);ph=u*np.pi/2;y=top+.13*f-(top+.13*f-rand)*(1-np.cos(ph)) if False else (top+.13*f)*(1-u)**1.0+rand*u;yy=top+.13*f-(top+.13*f-rand)*np.sin(ph)**1.6 if False else top+.13*f-(top+.13*f-rand)*(1-np.cos(ph));r=np.sin(ph)**.92;pl=.030*f*np.sin(7*th+5.5*u+seed)*u*(1-.3*u);P[:,j]=np.stack([np.sin(th)*((a+.12*f)*r+pl),yy,cz-.04*f+vo*((b+.12*f)*r+pl)],1);U_[:,j]=np.stack([th*1.0*f,np.full(n,u*1.7*f)],1)
    P=_vrijvanhoofd(g,P,.085*f);g.hoofdding('doek',mat,P.reshape(-1,3),_rooster(n,m),U_.reshape(-1,2))
    # windingen: schuine banen met plooien, om en om
    n,m=150,22;th=np.linspace(0,2*np.pi,n,endpoint=False);vo=np.cos(th)
    for k in range(slagen):
        q=k/max(1,slagen-1);ka=(-1)**k*math.radians(15-4*q+3*rng.uniform(-1,1));br=(.62-.10*q)*f*rng.uniform(.92,1.08);hv=oog+(.80+.20*q)*f;ha=oog+(-.10+.30*q)*f;fa=rng.uniform(0,6.28);P=np.zeros((n,m,3));U_=np.zeros((n,m,2));s_=np.linspace(-1,1,m)
        for j,s in enumerate(s_):
            y=(hv+ha)/2+(hv-ha)/2*vo+np.sin(th)*a*math.tan(ka)+s*br/2*(1+.12*np.sin(2*th+fa));u=np.clip((y-(oog+.25*f))/(top-oog-.12*f),-1,1);sch=np.sqrt(np.clip(1-np.clip(u,0,1)**2.6,.05,1));pl=np.abs(np.sin(3.2*np.pi*(s+1)/2+1.1*np.sin(th+fa)+.5*np.sin(3*th+k)))**.7;r=(.13+dik*(1-abs(s)**3)*(.55+.45*pl)+.030*k)*f;P[:,j]=np.stack([np.sin(th)*(a*sch+r),y,cz-.04*f+vo*(b*sch+r)],1);U_[:,j]=np.stack([th*1.0*f,np.full(n,s*br/2)],1)
        P=_vrijvanhoofd(g,P,(.11+.02*k)*f);e=np.tile((1-np.abs(s_))*br/2,n);g.hoofdding('winding',mat,P.reshape(-1,3),_rooster(n,m),U_.reshape(-1,2),np.stack([np.minimum(e*4+.7,3),np.zeros(len(e))],1))
    if not punt:return
    # knoop en twee punten, vast tegen de doek in de nek
    K=np.array([0,oog-.34*f,z0-.20*f]);nn,mm=20,12;t=np.linspace(0,2*np.pi,nn,endpoint=False);ph=np.linspace(0,np.pi,mm);B=np.stack([np.sin(ph)[None]*np.sin(t)[:,None]*.24,np.tile(np.cos(ph),(nn,1))*.17,np.sin(ph)[None]*np.cos(t)[:,None]*.17],2)*f*(1+.09*np.sin(t[:,None]*3+ph[None]*4)[:,:,None])+K;g.hoofdding('knoop_',mat,B.reshape(-1,3),_rooster(nn,mm),np.stack([np.repeat(t*.25*f,mm),np.tile(ph*.2*f,nn)],1))
    for s_,l in((-1,.95*punt),(1,.72*punt)):
        nn,mm=22,9;t=np.linspace(0,1,nn);Q=np.zeros((nn,mm,3))
        for j in range(mm):u=j/(mm-1)-.5;w=(.10+.30*np.sin(np.pi*np.clip(t*.75+.05,0,1)))*f;Q[:,j]=np.stack([s_*(.06+.26*t)*f+u*w,K[1]-.02*f-t*l*f+.02*f*np.sin(t*8+s_),K[2]-.06*f-.14*f*np.sin(t*2.2)+.045*f*np.sin(u*9+t*3)],1)
        g.hoofdding('knoop_',mat,Q.reshape(-1,3),_rooster(nn,mm,False),np.stack([np.repeat(t*l*f,mm),np.tile(np.linspace(0,.35*f,mm),nn)],1))
def _muts(g,mat,voor,ruim=.13,plooi=.028,zak=1.,nk=26):
    """bol van een linnen muts: van de rand rond het gezicht naar laag achter op het hoofd. geeft de rand terug"""
    f,oog,top,a,z0,z1=_kop(g);cz=(z0+z1)/2;pm=np.radians(128);n,m=120,34;ph=np.linspace(-pm,pm,n);P=np.zeros((n,m,3));U_=np.zeros((n,m,2));co=oog+.12*f;ho=top-co+ruim*f;ao=a+ruim*f;zo=np.interp(np.abs(ph)/pm,[0,.35,.7,1],[z1-voor*f,z1-(voor+.16)*f,cz+.22*f,cz+.10*f]);Bz=z0-.16*f*zak;By=oog-.34*f
    for j in range(m):
        u=j/(m-1);h=u*np.pi/2;ro=np.cos(h)**.58*(1+.13*zak*np.sin(np.pi*u));cy=co+(By-co)*u**1.7;pl=1+plooi*np.sin(ph*nk)*ss(np.array([u]),.25,.95)[0];P[:,j]=np.stack([np.sin(ph)*ao*ro*pl,cy+np.cos(ph)*ho*ro*pl,zo+(Bz-zo)*np.sin(h)**1.15],1);U_[:,j]=np.stack([ph*1.0*f,np.full(n,u*2.0*f)],1)
    P=_vrijvanhoofd(g,P,ruim*.98*f);g.hoofdding('muts',mat,P.reshape(-1,3),_rooster(n,m,False),U_.reshape(-1,2));return ph,P,(f,oog,top,a,z0,z1,cz,pm)
def _linten(g,mat,P,f,oog,cz):
    """twee linten van de rand van de muts onder de kin door, met een strikje"""
    V=g.V[g.bu];kin=V[(g.L.kop>.8)&(np.abs(V[:,0])<.12*f)&(V[:,1]<oog-.55*f)];ky=kin[:,1].min()-.06*f if len(kin) else oog-1.05*f;kz=kin[kin[:,1]<kin[:,1].min()+.20*f][:,2].max()-.16*f if len(kin) else cz+.4*f;E=np.array([0,ky,kz]);b=[]
    for s_,A in((-1,P[0,1]),(1,P[-1,1])):
        t=np.linspace(0,1,16);M=(A+E)/2+np.array([s_*.10*f,-.10*f,0]);c=((1-t)**2)[:,None]*A+(2*t*(1-t))[:,None]*M+(t**2)[:,None]*E;c=_vrijvanhoofd(g,c[:,None],.045*f)[:,0];w=.055*f;Q=np.stack([c+np.array([0,0,-w]),c+np.array([s_*.012*f,0,0]),c+np.array([0,0,w])],1);g.hoofdding('lint',mat,Q.reshape(-1,3),_rooster(16,3,False),np.stack([np.repeat(t*.9*f,3),np.tile([0,.05*f,.1*f],16)],1))
    for s_ in(-1,1):
        for l,dy,br in((.24,-.02,.10),(.20,-.34,.06)):
            t=np.linspace(0,1,10);w=br*f*np.sin(np.pi*np.clip(t*.8+.12,0,1));c=np.stack([s_*l*f*t,dy*f*t**1.2,.05*f+.05*f*np.sin(np.pi*t)],1)+E;Q=np.stack([c-np.array([0,1,0])*w[:,None]*.5,c+np.array([0,0,.02*f]),c+np.array([0,1,0])*w[:,None]*.5],1);g.hoofdding('lint',mat,Q.reshape(-1,3),_rooster(10,3,False),np.stack([np.repeat(t*l*f,3),np.tile([0,.05*f,.1*f],10)],1))
def linnenmuts(g,mat,linten=True,diep=.22):
    """zachte linnen muts met geplooide rand; het haar blijft bij het voorhoofd zichtbaar"""
    ph,P,(f,oog,top,a,z0,z1,cz,pm)=_muts(g,mat,.52);n=len(ph)*3;p2=np.linspace(-pm,pm,n);E=np.stack([np.interp(p2,ph,P[:,0,k]) for k in range(3)],1);uit=np.stack([np.sin(p2),np.cos(p2)*.8,np.full(n,.55)],1);uit/=np.linalg.norm(uit,axis=1,keepdims=True);m=7;Q=np.zeros((n,m,3));tg=np.gradient(E,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    for j in range(m):u=j/(m-1);Q[:,j]=E+uit*(diep*f*u)[...,None] if False else E+uit*(diep*f*u)+np.cross(tg,uit)*(.050*f*u**.8*np.sin(p2*46))[:,None]
    g.hoofdding('ruche',mat,Q.reshape(-1,3),_rooster(n,m,False),np.stack([np.repeat(p2*1.0*f,m),np.tile(np.linspace(0,diep*f,m),n)],1),np.stack([np.tile(np.minimum((1-np.linspace(0,1,m))*diep*f*3,3),n),np.zeros(n*m)],1))
    if linten:_linten(g,mat,P,f,oog,cz)
def kappie(g,mat):
    """witte kappie van de trek: diepe doorgestikte rand die om het gezicht buigt, geplooide bol, strook in de nek en linten"""
    ph,P,(f,oog,top,a,z0,z1,cz,pm)=_muts(g,mat,.30,ruim=.15,plooi=.040,zak=1.25,nk=30);n=len(ph);m=26;Q=np.zeros((n,m,3));U_=np.zeros((n,m,2));L=(.98-.42*(np.abs(ph)/pm)**2.4)*f
    for j in range(m):u=j/(m-1);Q[:,j]=P[:,0]+np.stack([np.sin(ph)*(.03+.13*u-.10*u**3)*f,np.cos(ph)*(.03+.12*u-.05*u**3)*f-.16*f*u*(np.abs(ph)/pm)**3,L*u],1);U_[:,j]=np.stack([ph*1.0*f,u*L],1)
    sm=dict(mat,pat=3,p=[.115*f,.10],kl2=[q*.80 for q in mat['kl']]);g.hoofdding('kappierand',sm,Q.reshape(-1,3),_rooster(n,m,False),U_.reshape(-1,2))
    # strook in de nek, vast aan de onderrand van de bol
    R=np.concatenate([P[0,::-1][::-1],P[-1,::-1]]);t=np.linspace(0,1,len(R));k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))];n2=150;s=np.linspace(0,k[-1],n2);E=np.stack([np.interp(s,k,R[:,i]) for i in range(3)],1);uit=E-np.array([0,0,cz]);uit[:,1]=0;uit/=np.linalg.norm(uit,axis=1,keepdims=True)+1e-9;m=9;S_=np.zeros((n2,m,3))
    for j in range(m):u=j/(m-1);S_[:,j]=E+np.array([0,-1.,0])*(.78*f*u)+uit*((.04+.26*u)*f*(1+.30*np.sin(s/f*17)*u))[:,None]
    S_=_vrijvanhoofd(g,S_,.05*f);g.hoofdding('nekstrook',mat,S_.reshape(-1,3),_rooster(n2,m,False),np.stack([np.repeat(s,m),np.tile(np.linspace(0,.78*f,m),n2)],1));_linten(g,mat,P,f,oog,cz)
def mutsje(g,mat,seed=1):linnenmuts(g,mat)

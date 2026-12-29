# lang golvend haar met zichtbare lokken: spits toelopend bij de haargrens, golven die per streng samen lopen, drie tinten
from haar import *
from haar import _wortels,_rdaf
def lokken_rib(s,kl,lengte=3.0,n=2100,dik=.058,golf=.085,scheiding=0.,seed=1,hoed=False,krulf=None,breed=.125):
    rng=np.random.default_rng(seed);f=s.m.H/17.2;A,oog=_wortels(s);V=s.V
    uq,iv=np.unique(A,return_inverse=True);tk=iv.reshape(-1,3);nk=normaal(V,s.L.t)[uq];vk=V[uq]+nk*.022*f;Wk=WM[uq];ok=huid(s.P.M,vk,Wk);rdk=_rdaf(vk,tk,.42*f);s.voeg('haarkap',dict(soort='kap',kl=[q*.60 for q in kl]),ok,tk,np.stack([V[uq][:,0],V[uq][:,1]],1),vier(Wk),np.stack([np.full(len(uq),3.),rdk],1),None,None,normaal(ok,tk))
    P=V[A];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*(1+1.8*np.exp(-rdk[tk].mean(1)*3.));t=rng.choice(len(A),n,p=ar/ar.sum());w=rng.dirichlet((1,1,1),n);R0=(P[t]*w[:,:,None]).sum(1);rand=(rdk[tk][t]*w).sum(1)
    b=s.bu;TT=cKDTree(V[b]);NN=s.L.N;kp=V[b][s.L.kop>.9];cz=(kp[:,2].min()+kp[:,2].max())/2;bz=np.abs(kp[np.abs(kp[:,1]-oog)<.3*f][:,0]).max();ns=26
    # strengen: groepjes lokken met dezelfde golf en dezelfde tint
    ns_=95;ks=R0[rng.choice(n,ns_,replace=False)];st=cKDTree(ks).query(R0)[1];SF=rng.uniform(0,6.28,ns_);SR=rng.uniform(.85,1.25,ns_);ST_=rng.choice(3,ns_,p=(.30,.45,.25));SL=rng.uniform(.90,1.08,ns_)
    B={0:[],1:[],2:[]}
    for i in range(n):
        g=st[i];p=R0[i].copy();sd=np.sign(p[0]-scheiding*f) or 1.;L=lengte*f*SL[g]*rng.uniform(.84,1.05);ds=L/ns;h=rng.uniform(.03,.21)*f;pad=[p.copy()];voor=p[2]>cz+.10*f;v=np.array([sd*.75,.45,-.25 if p[2]>cz else -.45])
        for j in range(ns):
            d,ii=TT.query(p);nn=NN[ii];q=np.array([0,-1.,0]);q-=nn*(q@nn)*(1 if d<.5*f else 0)
            if p[2]>cz+.10*f and p[1]>oog-.2*f:q+=np.array([sd*1.25,.10,-.80])*(1.2 if abs(p[0])<bz*.86 else .35)
            if p[1]<oog-1.35*f:q=q+np.array([-.75*np.sign(p[0])*(abs(p[0])>.75*bz),-.35,.0])      # op de schouder niet naar buiten uitwaaieren
            v=v*.70+q/(np.linalg.norm(q)+1e-6)*.40;v/=np.linalg.norm(v)+1e-9;p=p+v*ds;d,ii=TT.query(p);nn=NN[ii];af=(p-V[b][ii])@nn;k_=s.L.kop[ii];h_=h*min(1,(j+1)/4)+.03*f+(.42*f*(1-k_))     # over de kraag heen, niet erdoor
            if d<1.3*f and af<h_:p+=nn*(h_-af)*(1. if k_>.6 else .55)
            if p[1]<oog+.42*f and p[2]>cz+.25*f and abs(p[0])<bz*1.02:p[0]=sd*(bz*1.02+.02*f)
            pad.append(p.copy())
        pad=np.array(pad);u=np.linspace(0,1,len(pad))
        for _ in range(3):pad[1:-1]=(pad[:-2]+2*pad[1:-1]+pad[2:])/4
        tg=np.gradient(pad,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;_,ii=TT.query(pad);nn=NN[ii];nn=nn-tg*(nn*tg).sum(1,keepdims=True);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;bn=np.cross(tg,nn)
        op=np.clip((u*L/f-.25)/1.1,0,1);op=op*op*(3-2*op);op*=.55+.65*u;fa=SF[g]+rng.normal(0,.30);w0=6.28*SR[g]/(1.05*f)*L;am=golf*f*rng.uniform(.75,1.25)
        pad=pad+bn*(am*op*np.sin(w0*u+fa))[:,None]+nn*(am*.75*op*(1+np.cos(w0*u+fa)))[:,None]
        sp=np.clip(u*L/f/(.34 if rand[i]<.75 else .10),0,1);w_=breed*f*rng.uniform(.65,1.30)*(.10+.90*sp)*(1-.50*u**2.0)
        if voor and rand[i]<.55:w_*=.55                                       # fijn haar aan de haargrens
        X=np.stack([pad-bn*w_[:,None]*.5,pad+nn*(w_*.22)[:,None],pad+bn*w_[:,None]*.5],1).reshape(-1,3);No=np.stack([nn-bn*.55,nn,nn+bn*.55],1).reshape(-1,3);No/=np.linalg.norm(No,axis=1,keepdims=True)
        T=np.array([t_ for a in range(len(pad)-1) for c in range(2) for t_ in ([a*3+c,(a+1)*3+c,(a+1)*3+c+1],[a*3+c,(a+1)*3+c+1,a*3+c+1])]);B[int(ST_[g]) if rng.random()<.8 else int(rng.integers(3))].append((X,T,No,np.stack([i+np.tile([0,.49,.98],len(pad)),np.repeat(u*L,3)],1),np.repeat(u,3)))
    R,t_=s.P.M['head']
    for c,mk in((0,.58),(1,1.),(2,1.55)):
        off=0;T=[]
        for q in B[c]:T.append(q[1]+off);off+=len(q[0])
        X,No,uv,vn=[np.concatenate([q[j] for q in B[c]]) for j in(0,2,3,4)];T=np.concatenate(T);o=X@R.T+t_;No=No@R.T;F=np.cross(o[T[:,1]]-o[T[:,0]],o[T[:,2]]-o[T[:,0]])
        if (F*No[T[:,0]]).sum(1).mean()<0:T=T[:,::-1]
        W=np.zeros((len(o),4));W[:,1]=1;s.voeg('lokken',dict(soort='hk',kl=[q*mk for q in kl]),o,T,uv,W,np.stack([np.full(len(o),3.),vn],1),None,None,No)

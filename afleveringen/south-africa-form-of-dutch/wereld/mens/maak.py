# bouwt een compleet mens: lichaam, ogen, wenkbrauwen, baard, haar, kleding met echte plooien -> <naam>.mens
import sys,os,json,time,hashlib;sys.path.insert(0,'/tmp/claude-0/s/482401277063/scratchpad/kaap/mens');from stof import *;from houding import *;import glad as Gl
from PIL import Image
M0='/tmp/claude-0/s/482401277063/scratchpad/kaap/mens/';U=M0+'uit/';TEX='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/tex/mens/';os.makedirs(TEX,exist_ok=True);os.makedirs(M0+'af',exist_ok=True);os.makedirs(M0+'sim',exist_ok=True)
KOPW=np.zeros(len(BONES));KOPW[NRB['neck01']]=.22;KOPW[NRB['neck02']]=.55;KOPW[NRB['neck03']]=.9;KOPW[NRB['head']]=1
for b in BONES:
    p=OUD[b]
    while p:
        if p=='head':KOPW[NRB[b]]=1
        p=OUD[p]
def vier(W):
    o=np.zeros((len(W),4));o[:,1]=W@KOPW
    for k,z in((2,'.R'),(3,'.L')):
        w=np.zeros(len(BONES))
        for b in BONES:
            if b.endswith(z):
                if any(b.startswith(q) for q in('upperarm','lowerarm','wrist','metacarpal','finger')):w[NRB[b]]=1
                elif b.startswith('shoulder01'):w[NRB[b]]=.35
        o[:,k]=W@w
    o[:,0]=np.maximum(0,1-o[:,1:].sum(1));return o/o.sum(1,keepdims=True)
def leesobj(p):
    V,VT,FV,FT,G=mh._obj(p);q=lambda a:np.array([x if len(x)==4 else x[:4] if len(x)>4 else x+[x[-1]]*(4-len(x)) for x in a]);return V,VT,q(FV),q(FT)
def tri2(fv,ft):
    a=np.concatenate([fv[:,[0,1,2]],fv[:,[0,2,3]]]);b=np.concatenate([ft[:,[0,1,2]],ft[:,[0,2,3]]]);m=(a[:,0]!=a[:,1])&(a[:,1]!=a[:,2])&(a[:,0]!=a[:,2]);return a[m],b[m]
NF=16
def rond(FRk,fase,n0=10,e=0):
    """laatste hele pas uit de stofberekening, netjes rondlopend gemaakt. e: beelden aan het eind waarin iemand tot stilstand komt; fase NF is die stilstand"""
    if fase>=NF:return FRk[-1]
    F_=FRk[:len(FRk)-e];C=F_[-(NF+1):];n=len(F_)-1-n0;j=(fase-(n-NF))%NF;return C[j]-(C[NF]-C[0])*(j/NF-.5)
KLAD={}
class Figuur:
    def __init__(s,naam,V,lang=1.):
        s.naam=naam;s.V=V;s.m=Mens(V);s.lang=lang;s.D=[];s.L=None
    def klaar(s):
        """houding staat; reken huid en hulpvormen uit"""
        m=s.m;s.P=m.P.reken();s.o=huid(s.P.M,s.V,WM);s.L=Lijf(s.V)
        Vk=s.V.copy()
        for r,w in zip(('african','asian','caucasian'),s.ras):
            for z in('left','right'):
                i,x=doel(f'expression/units/{r}/eye-{z}-closure');np.add.at(Vk,i,x*w/sum(s.ras))
        s.dk=huid(s.P.M,Vk,WM)-s.o;s.Vk=Vk
        Vm=s.V.copy()                                                # mond open: om te kunnen voorlezen
        for r,w in zip(('african','asian','caucasian'),s.ras):i,x=doel(f'expression/units/{r}/mouth-open');np.add.at(Vm,i,x*w/sum(s.ras)*.62)
        s.dm=huid(s.P.M,Vm,WM)-s.o;s.Vm=Vm
        Va=s.V.copy();[np.add.at(Va,doel(q)[0],doel(q)[1]*w) for q,w in(('torso/torso-scale-depth-incr',.10),('torso/torso-scale-horiz-incr',.035))];s.da=huid(s.P.M,Va,WM)-s.o;s.da-=0
        s.NKK=11;lu=getattr(s,'lus',None);s.KEYS=[tussen(lu['P0'] if lu else s.P,i/(s.NKK-1)) for i in range(s.NKK)]+(lu['M']+lu.get('E',[]) if lu else []);s.TIJD=[1+4*i for i in range(s.NKK)]+([1+4*(s.NKK-1)+2*(j+1) for j in range(len(lu['M'])+len(lu.get('E',[])))] if lu else []);s.FR=lu['FR'] if lu and 'FR' in lu else [huid(M,s.V,WM) for M in s.KEYS]
        if lu:lu['FR']=s.FR
        s.bu=np.unique(s.L.t);inv=np.full(len(s.V),-1);inv[s.bu]=np.arange(len(s.bu));s.bt=inv[s.L.t];s.dek=np.zeros(len(s.V),bool);s.bots=[([f[s.bu] for f in s.FR],s.bt,.004)];return s
    def gew(s,v,k=4):
        d,i=s.L.T.query(v,k=k);w=1/(d+.05);w/=w.sum(1,keepdims=True);return (s.L.W[i]*w[:,:,None]).sum(1),i,w
    def voeg(s,naam,mat,v,t,uv,W4,ex=None,dk=None,da=None,N=None,rust=None,dm=None):
        s.D.append(dict(naam=naam,mat=mat,v=v,t=t,uv=uv,W=W4,ex=ex,dk=dk,da=da,N=N,dm=dm))
    # ---------- lichaam
    def lijf(s,mat,zonder=()):
        m=(BG=='body');fv,ft=BF[m],BFT[m];a,b=tri2(fv,ft);k=~s.dek[a].all(1);a,b=a[k],b[k];s.paar('huid',mat,a,b,s.o,BT,WM,s.dk,s.da,s.dm)
    def paar(s,naam,mat,a,b,P,UV,W,dk=None,da=None,dm=None):
        q=a.astype(np.int64)*1000003+b;u,i=np.unique(q.ravel(),return_inverse=True);vi=(u//1000003).astype(int);ti=(u%1000003).astype(int);t=i.reshape(-1,3);N=normaal(P,a)[vi];s.voeg(naam,mat,P[vi],t,UV[ti],vier(W[vi]),None,None if dk is None else dk[vi],None if da is None else da[vi],N,dm=None if dm is None else dm[vi])
    def hulp(s,groep,mat,naam):m=np.isin(BG,groep);a,b=tri2(BF[m],BFT[m]);s.paar(naam,mat,a,b,s.o,BT,WM,s.dk)
    def ding(s,map_,mat,naam,f=None,schaal=None,alfa=None,weg=None,dicht=None):
        """voorwerp uit de MakeHuman-kast dat op het lichaam past"""
        c=[q for q in os.listdir(map_) if q.endswith('.mhclo')][0];c=mhclo(map_+'/'+c);V,VT,fv,ft=leesobj(map_+'/'+c['obj']);P,W=pas(c,s.V);Pk,_=pas(c,s.Vk);Pm,_=pas(c,s.Vm)
        if f is not None:P2=f(P);Pk=Pk+P2-P;Pm=Pm+P2-P;P=P2
        if alfa is not None:                                         # alleen de vlakken houden die in de verfkaart dekkend zijn
            im=np.asarray(Image.open(alfa).convert('RGBA'))[...,3];hh,ww=im.shape;uv=VT[ft].mean(1);k=im[np.clip(((1-uv[:,1])*hh).astype(int),0,hh-1),np.clip((uv[:,0]*ww).astype(int),0,ww-1)]>127;fv,ft=fv[k],ft[k]
        if weg:                                                      # stukken weglaten die op de verfkaart binnen deze vakken liggen
            uv=VT[ft].mean(1);k=np.ones(len(ft),bool)
            for u0,u1,v0,v1 in weg:k&=~((uv[:,0]>u0)&(uv[:,0]<u1)&(1-uv[:,1]>v0)&(1-uv[:,1]<v1))
            fv,ft=fv[k],ft[k]
        a,b=tri2(fv,ft)
        if dicht:                                                     # kleine gaten in het voorwerp dichten (wreef van de schoen)
            e=np.concatenate([a[:,[0,1]],a[:,[1,2]],a[:,[2,0]]]).astype(np.int64);k=np.sort(e,1);kk=k[:,0]*10**6+k[:,1];u_,ix,cn=np.unique(kk,return_index=True,return_counts=True);r=e[ix[cn==1]];nx={int(q[0]):int(q[1]) for q in r};L_=[]
            while nx:
                s0=next(iter(nx));l=[s0];q=nx.pop(s0)
                while q!=s0 and q in nx:l.append(q);q=nx.pop(q)
                L_.append(l)
            for l in L_:
                om=np.linalg.norm(P[l]-P[np.roll(l,-1)],axis=1).sum()
                if len(l)>3 and om<dicht[0]:
                    c_=len(P);nr=normaal(P,a)[l].mean(0);P,Pk,Pm=[np.vstack([X,X[l].mean(0)+nr*.03]) for X in(P,Pk,Pm)];W=np.vstack([W,W[l].mean(0)]);ui=len(VT);VT=np.vstack([VT,[dicht[1]]]);na_=np.array([[l[(i+1)%len(l)],l[i],c_] for i in range(len(l))]);a=np.vstack([a,na_]);b=np.vstack([b,np.full((len(l),3),ui)]);s.wreef=getattr(s,'wreef',[])+[(P[c_],nr,W[c_])]
        o=huid(s.P.M,P,W);dk=huid(s.P.M,Pk,W)-o;s.paar(naam,mat,a,b,o,VT,W,dk,None,huid(s.P.M,Pm,W)-o);return c
    def krul(s,kl,lengte=.30,lagen=11,grens=.17,grof=1.):
        """kort kroeshaar in laagjes op de haargrens van de huidkaart"""
        im=np.asarray(Image.open(SKN('young_african_male')+'/young_darkskinned_male_diffuse.png').convert('L')).astype(float)/255;hh,ww=im.shape;m=(BG=='body');fv,ft=BF[m],BFT[m];a,b=tri2(fv,ft);uv=BT[b].mean(1);l=im[np.clip(((1-uv[:,1])*hh).astype(int),0,hh-1),np.clip((uv[:,0]*ww).astype(int),0,ww-1)];k=(l<grens)&(WM[a].dot(KOPW).min(1)>.8)&(s.V[a][:,:,1].min(1)>s.V[np.unique(BF[BG=='helper-l-eye'])][:,1].mean()-.62*s.m.H/17.2);a=a[k];u,i=np.unique(a,return_inverse=True);t=i.reshape(-1,3);N=normaal(s.V,s.L.t)[u];P=s.V[u];e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0]*10**6+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**6,uu[cn==1]%10**6]));rd=np.clip(cKDTree(P[rp]).query(P)[0]/.20,0,1)**.45;V=[];T=[];ex=[]
        for j in range(lagen):h=(j+.4)/lagen;V.append(P+N*(lengte*h*rd)[:,None]);T.append(t+j*len(P));ex.append(np.stack([np.full(len(P),h*3),rd],1))
        v=np.concatenate(V);W=np.tile(WM[u],(lagen,1));o=huid(s.P.M,v,W);Nn=huid(s.P.M,v+np.tile(N,(lagen,1))*.1,W)-o;Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);s.voeg('krul',dict(soort='krul',kl=list(kl),grof=grof),o,np.concatenate(T),v[:,:2]*.1,vier(W),np.concatenate(ex),None,None,Nn)
    # ---------- kleding
    def draag(s,naam,mat,f,lo,hi,h=.16,vast=None,uv='lijf',buiten=True,meng=None,bots=.0045,na=26,dekken=True,sim=True,zoom=14,vlak=3,marge=.045,dekm=.14,**kw):
        t0=time.time();v,t=kleed(s.L,f,lo,hi,h);w,i,ww=s.gew(v);
        if meng is not None:w=meng(v,w)
        if dekken:
            sn=f(s.V+0)[1];d_=np.zeros(len(s.V),bool);dm=np.full(len(s.bu),dekm);nk_=s.L.J['neck01'][0];dm[(np.hypot(s.L.P[:,0],s.L.P[:,2]-nk_[2])<1.15)&(s.L.P[:,1]>nk_[1]-.75)]=max(dekm,.50);vb=f(s.V[s.bu]+s.L.N*.25)[1]<-dm
            if naam in('rok','broek','wikkel','kous'):vb&=s.L.arm<.25
            else:vb&=~((s.L.arm>.3)&(s.L.la>1.80))
            d_[s.bu]=vb;s.dek|=d_
        RK=[huid(M,v,w) for M in s.KEYS];lu=getattr(s,'lus',None);va=vast(v) if vast is not None else None
        if sim:
            sl=hashlib.md5(repr((v.round(2).sum(0).tolist(),len(v),RK[-1].round(2).sum(0).tolist(),kw,na,h,None if va is None else round(float(va.sum()),2),len(s.bots),[len(b[1]) for b in s.bots])).encode()).hexdigest()[:12];p=M0+f'sim/{s.naam}_{naam}_{sl}.npz'
            if lu:
                p=p.replace('.npz','_L.npz')
                if os.path.exists(p):FRk=list(np.load(p)['f'].astype(float))
                else:FRk=simuleer((v,t),s.bots,s.TIJD,len(s.TIJD),0,vast=va,rek=RK,grond=s.m.y0+.02 if s.grond else None,neem=s.TIJD,**kw);np.savez(p,f=np.array(FRk,np.float32))
                r=rond(FRk,lu['fase'],e=len(lu.get('E',[])))
            elif os.path.exists(p):z=np.load(p);r=z['r'];FRk=list(z['f'])
            else:
                L_=simuleer((v,t),s.bots,4,s.NKK,na,vast=va,rek=RK,grond=s.m.y0+.02 if s.grond else None,neem=4,**kw);r=L_[-1];FRk=L_[:s.NKK]
                np.savez(p,r=r,f=np.array(FRk))
        else:r=RK[-1] if not lu else huid(s.P.M,v,w);FRk=RK
        if buiten:
            # volgende laag botst ook op deze stof: gebruik de tussenstanden
            s.bots=s.bots+[([q for q in FRk] if lu else [q for q in FRk[:-1]]+[r],t,bots)]
        # nabewerking: gladde zoom, geen kreukels, nergens huid erdoor
        W_=Gl.Weefsel(t,len(v));r=Gl.glad(r,W_,zoom,vlak);No_=normaal(s.o,s.L.t)[s.bu];r=Gl.buiten(r,cKDTree(s.o[s.bu]),s.o[s.bu],No_,marge,W_)
        if naam=='hemd':nk_=s.L.J['neck01'][0];r=Gl.sluit(r,W_,cKDTree(s.o[s.bu]),s.o[s.bu],No_,(v[:,1]>nk_[1]-1.15)&(np.hypot(v[:,0],v[:,2]-nk_[2])<1.7))
        if not hasattr(s,'KLR'):s.KLR={}
        s.KLR[naam]=(v,t,w,r)
        UV,ex=s.uvs(v,t,uv);n_=normaal(r,t);da=(s.da[s.bu][i]*ww[:,:,None]).sum(1)
        # losse hoekpunten op de naad tussen mouw en lijf
        s.voeg(naam,mat,*s.naad(r,t,UV,ex,vier(w),da,n_));s.kl_=(v,t,w,r);return r,t
    def uvs(s,v,t,soort):
        J=s.L.J;d,i=s.L.T.query(v);am=s.L.arm[i];c=J['spine03'][0];u=np.arctan2(v[:,0],v[:,2]-c[2]+.2);r0=1.75;A=np.stack([u*r0,v[:,1]],1);B=A.copy();
        for z,y in(('.L',1),('.R',-1)):
            a,e,p=J['upperarm01'+z][0],J['lowerarm01'+z][0],J['wrist'+z][0];m=v[:,0]*y>0;q1=e-a;q2=p-e;l1,l2=np.linalg.norm(q1),np.linalg.norm(q2);k1=((v-a)@q1)/l1;k2=((v-e)@q2)/l2;la=np.where(k1<l1,np.minimum(k1,l1),l1+np.maximum(0,k2));ax=np.where((k1<l1)[:,None],q1/l1,q2/l2);b=np.where((k1<l1)[:,None],a+ax*k1[:,None],e+ax*np.maximum(0,k2)[:,None]);rr=v-b;e1=np.cross(ax,np.array([0,0,1.]));e1/=np.linalg.norm(e1,axis=1,keepdims=True);e2=np.cross(ax,e1);h=np.arctan2((rr*e2).sum(1),(rr*e1).sum(1)*1.);B[m]=np.stack([h*.75,la],1)[m]
        # rand: afstand tot de zoom
        e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**7+e[:,1];uu,cn=np.unique(q,return_counts=True);rn=uu[cn==1];rp=np.unique(np.concatenate([rn//10**7,rn%10**7])).astype(int);rd=cKDTree(v[rp]).query(v)[0] if len(rp) else np.full(len(v),9.)
        if soort=='been':
            for z,y in(('.L',1),('.R',-1)):
                h,e=J['upperleg01'+z][0],J['foot'+z][0];m=(v[:,0]*y>0);A[m]=np.stack([np.arctan2(v[:,0]-h[0]-(e[0]-h[0])*np.clip((h[1]-v[:,1])/(h[1]-e[1]),0,1),v[:,2]-h[2])*.85+y*3,v[:,1]],1)[m]
        return (A,B,am if soort=='lijf' else am*0),np.minimum(rd,3.)
    def naad(s,r,t,UV,ex,W4,da,n_):
        A,B,am=UV;mo=(am[t]>.5).sum(1)>=2;out=[];off=0;R=[[] for _ in range(8)]
        for k,(sel,uv) in enumerate(((~mo,A),(mo,B))):
            if not sel.any():continue
            T=t[sel];c=uv[T]
            # omslag van de hoek (naad achter): punten verdubbelen
            per=(1.75 if k==0 else .75)*2*math.pi;w=c[:,:,0].max(1)-c[:,:,0].min(1)>per*.5;cc=c.copy();cc[:,:,0]=np.where(w[:,None]&(c[:,:,0]<0),c[:,:,0]+per,c[:,:,0]);key=T.astype(np.int64)*4+(w[:,None]&(c[:,:,0]<0))*1;u,i=np.unique(key.ravel(),return_inverse=True);vi=(u//4).astype(int);sh=(u%4)==1;uv2=uv[vi].copy();uv2[sh,0]+=per
            out.append(i.reshape(-1,3)+off);off+=len(vi)
            for q,x in zip(R,(r[vi],uv2,W4[vi],ex[vi],da[vi],n_[vi],np.full(len(vi),float(k)))):q.append(x)
        v2,uv2,w2,e2,d2,n2,k2=[np.concatenate(q) for q in R[:7]];return v2,np.concatenate(out),uv2,w2,np.stack([e2,k2],1),None,d2,n2
    def onder(s,buiten,binnen,ruim=.05,ver=.45,zacht=(.03,.16)):
        """duw de onderste laag stof net onder de bovenste, zodat een hemd nooit door een vest heen steekt"""
        from mathutils.bvhtree import BVHTree
        o=[d for d in s.D if d['naam']==buiten][0];b=BVHTree.FromPolygons(o['v'].tolist(),o['t'].tolist());T=o['v'][o['t']];fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);sg=1. if (fn*o['N'][o['t'][:,0]]).sum(1).mean()>0 else -1.;tot=0
        for d in s.D:
            if d['naam'] not in binnen:continue
            v=d['v']=d['v'].copy()
            for i in range(len(v)):
                q,nn,_,di=b.find_nearest(v[i].tolist(),ver)
                if q is None:continue
                nn=np.array(nn)*sg;h=v[i]-np.array(q);l=h@nn;tg=np.linalg.norm(h-nn*l)
                if l>-ruim and tg<zacht[1]:v[i]-=(l+ruim)*nn*(1-ss(tg,*zacht));tot+=1
        print('   onder',buiten,tot,flush=True)
    # ---------- schaduw in de plooien
    def ao(s,n=14,ver=2.2):
        from mathutils.bvhtree import BVHTree;from mathutils import Vector
        V=[];T=[];o=0
        for d in s.D:
            if d['mat'].get('soort') in('brauw','haar','krul'):continue
            V.append(d['v']);T.append(d['t']+o);o+=len(d['v'])
        V=np.concatenate(V);T=np.concatenate(T);y0=s.m.y0;V=np.concatenate([V,[[-40,y0,-40],[40,y0,-40],[40,y0,40],[-40,y0,40]]]);T=np.concatenate([T,[[len(V)-4,len(V)-2,len(V)-3],[len(V)-4,len(V)-1,len(V)-2]]]);b=BVHTree.FromPolygons(V.tolist(),T.tolist());rng=np.random.default_rng(4);i=np.arange(n)+.5;ph=np.arccos(1-1*i/n*.97);th=np.pi*(1+5**.5)*i;H=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
        for d in s.D:
            N=d['N'];v=d['v'];a=np.where(np.abs(N[:,[1]])<.9,np.array([[0,1.,0]]),np.array([[1.,0,0]]));x=np.cross(a,N);x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9;y=np.cross(N,x);R=H[:,0][None,:,None]*x[:,None]+H[:,1][None,:,None]*y[:,None]+H[:,2][None,:,None]*N[:,None];O=v+N*.035;res=np.ones(len(v))
            for j in range(len(v)):
                p=O[j];h=0.
                for r in R[j]:
                    q=b.ray_cast(p,r,ver)[3]
                    if q is not None:h+=1-q/ver*.7
                res[j]=1-h/n
            d['ao']=res
    # ---------- opslaan in poppenmaat
    def schrijf(s,pad=None):
        K=s.m.K;q=s.lang/K;y0=s.m.y0;f=lambda v:np.stack([v[:,2],v[:,1]-y0,-v[:,0]],1)*q;g=lambda n:np.stack([n[:,2],n[:,1],-n[:,0]],1);P=s.P
        piv=dict(hoofd=f(P.punt('neck01')[None])[0].tolist(),armR=f(P.punt('upperarm01.R')[None])[0].tolist(),armL=f(P.punt('upperarm01.L')[None])[0].tolist())
        B=[];off=0;kop=dict(piv=piv,delen=[],hand={z:f(P.punt('wrist.'+z)[None])[0].tolist() for z in 'RL'},greep={z:f(P.punt('finger3-1.'+z)[None])[0].tolist() for z in 'RL'},oog=f((P.punt('eye.L')+P.punt('eye.R'))[None]/2)[0].tolist())
        def bij(a):
            nonlocal off
            b=a.tobytes();b+=b'\0'*((-len(b))%4);B.append(b);o=off;off+=len(b);return o
        for d in s.D:
            e=dict(naam=d['naam'],mat=d['mat'],n=len(d['v']),m=len(d['t'])*3);e['pos']=bij(f(d['v']).astype('<f4'));e['nor']=bij((np.clip(np.c_[g(d['N']),np.zeros(len(d['N']))],-1,1)*127).astype('i1'));e['uv']=bij(d['uv'].astype('<f4'));e['idx']=bij(d['t'].astype('<u4'));w=np.round(d['W']*255).astype(int);w[:,0]+=255-w.sum(1);e['gew']=bij(np.clip(w,0,255).astype('u1'));x=np.zeros((len(d['v']),4));x[:,0]=np.clip(d.get('ao',np.ones(len(d['v']))),0,1)*255
            if d['ex'] is not None:x[:,1]=np.clip(d['ex'][:,0]/3,0,1)*255;x[:,2]=d['ex'][:,1]*255
            e['ex']=bij(x.astype('u1'))
            for k in('dk','da','dm'):
                if d[k] is not None and np.abs(d[k]).max()>1e-3:e[k]=bij((g(d[k])*q).astype('<f4'))
            kop['delen'].append(e)
        j=json.dumps(kop).encode();j+=b' '*((-len(j)-4)%4);pad=pad or M0+os.environ.get('MENSUIT','af')+f'/{s.naam}.mens'
        with open(pad,'wb') as h:h.write(np.array([len(j)],'<i4').tobytes());h.write(j);[h.write(b) for b in B]
        print(s.naam,sum(len(d['v']) for d in s.D),'punten',sum(len(d['t']) for d in s.D),'driehoeken',round(os.path.getsize(pad)/1e6,1),'MB',flush=True)
def schrijf_lus(G,S,pad=None,sta=None):
    """zestien fasen van dezelfde figuur in een bestand: per onderdeel de punten (16 bits) en normalen (8 bits) van elke fase"""
    s=G[0];K=s.m.K;q=s.lang/K;y0=s.m.y0;f=lambda v:np.stack([v[:,2],v[:,1]-y0,-v[:,0]],1)*q;g=lambda n:np.stack([n[:,2],n[:,1],-n[:,0]],1);B=[];off=0
    def bij(a):
        nonlocal off
        b=a.tobytes();b+=b'\0'*((-len(b))%4);B.append(b);o=off;off+=len(b);return o
    pt=lambda z,b:f(z.P.punt(b)[None])[0].tolist()
    L=dict(F=len(G),S=S*s.lang,piv=[dict(hoofd=pt(z,'neck01'),armR=pt(z,'upperarm01.R'),armL=pt(z,'upperarm01.L')) for z in G],hand=[{a:pt(z,'wrist.'+a) for a in 'RL'} for z in G],greep=[{a:pt(z,'finger3-1.'+a) for a in 'RL'} for z in G],oog=[f((z.P.punt('eye.L')+z.P.punt('eye.R'))[None]/2)[0].tolist() for z in G])
    kop=dict(piv=L['piv'][0],hand=L['hand'][0],greep=L['greep'][0],oog=L['oog'][0],lus=L,delen=[])
    for i,d in enumerate(s.D):
        n=len(d['v']);e=dict(naam=d['naam'],mat=d['mat'],n=n,m=len(d['t'])*3);A=np.stack([f(z.D[i]['v']) for z in G]);N=np.stack([g(z.D[i]['N']) for z in G]);assert A.shape==(len(G),n,3),(d['naam'],A.shape)
        lo,hi=A.min((0,1)),A.max((0,1));sc=np.maximum((hi-lo)/65000,1e-9);e['lo']=(lo+sc*32500).tolist();e['ls']=sc.tolist();e['lp']=bij(np.round((A-lo)/sc-32500).astype('<i2'));e['ln']=bij((np.clip(N,-1,1)*127).astype('i1'))
        e['pos']=bij(A[0].astype('<f4'));e['nor']=bij((np.clip(np.c_[N[0],np.zeros(n)],-1,1)*127).astype('i1'));e['uv']=bij(d['uv'].astype('<f4'));e['idx']=bij(d['t'].astype('<u4'));w=np.round(d['W']*255).astype(int);w[:,0]+=255-w.sum(1);e['gew']=bij(np.clip(w,0,255).astype('u1'));x=np.zeros((n,4));x[:,0]=np.clip(d.get('ao',np.ones(n)),0,1)*255
        if d['ex'] is not None:x[:,1]=np.clip(d['ex'][:,0]/3,0,1)*255;x[:,2]=d['ex'][:,1]*255
        e['ex']=bij(x.astype('u1'))
        for k in('dk','dm'):
            if d[k] is not None and np.abs(d[k]).max()>1e-3:e[k]=bij((g(d[k])*q).astype('<f4'))
        if sta is not None:                                          # staande houding om naartoe te bewegen; alleen als het weefsel punt voor punt gelijk is
            z=sta.D[i] if i<len(sta.D) else None
            if z is not None and z['naam']==d['naam'] and len(z['v'])==n and len(z['t'])==len(d['t']):e['sp']=bij(f(z['v']).astype('<f4'));e['sn']=bij((np.clip(g(z['N']),-1,1)*127).astype('i1'))
            else:print('   geen staande vorm voor',d['naam'],flush=True)
        kop['delen'].append(e)
    if sta is not None:L['sta']=dict(piv=dict(hoofd=pt(sta,'neck01'),armR=pt(sta,'upperarm01.R'),armL=pt(sta,'upperarm01.L')),hand={a:pt(sta,'wrist.'+a) for a in 'RL'},greep={a:pt(sta,'finger3-1.'+a) for a in 'RL'})
    j=json.dumps(kop).encode();j+=b' '*((-len(j)-4)%4);pad=pad or M0+os.environ.get('MENSUIT','af')+f'/{s.naam}.mens'
    with open(pad,'wb') as h:h.write(np.array([len(j)],'<i4').tobytes());h.write(j);[h.write(b) for b in B]
    print(s.naam,sum(len(d['v']) for d in s.D),'punten',sum(len(d['t']) for d in s.D),'driehoeken',round(os.path.getsize(pad)/1e6,1),'MB','lus',flush=True)
def huidtex(naam,meng,tint=(1,1,1),gamma=1.,verz=.78):
    """meng: [(map, aandeel)..] huiden met dezelfde indeling door elkaar"""
    p=TEX+naam+'.jpg'
    if os.path.exists(p):return 'mens/'+naam+'.jpg'
    o=0;t=0
    for q,w in meng:
        f=[x for x in os.listdir(q) if x.endswith('.png')][0];o=o+w*np.asarray(Image.open(q+'/'+f).convert('RGB')).astype(np.float32);t+=w
    o=np.clip(o/t/255,0,1)**gamma;l=(o*np.array([.3,.59,.11])).sum(-1,keepdims=True);o=(l+(o-l)*verz)*np.array(tint);Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(p,quality=92);return 'mens/'+naam+'.jpg'
SKN=lambda n:U+'sys/skins/'+n
def alfatex(bron,naam,br=1024):
    p=TEX+naam+'.png'
    if not os.path.exists(p):Image.open(bron).convert('RGBA').resize((br,br),Image.LANCZOS).save(p)
    return 'mens/'+naam+'.png'

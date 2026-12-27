# alle mensen van de film als echte mensen. leest dezelfde beschrijvingen als figuur/volk.py en bouwt ze met huid, haar en gevallen stof
#   MENSUIT=af python volkmens.py naam naam ...
import re,zlib
from kleerkast import *
from haar import *
from klasmens import S1
import lopen as Lo
VP='/tmp/claude-0/s/482401277063/scratchpad/kaap/figuur/volk.py'
# letter -> afkomst (afrikaans, aziatisch, europees), huiden, tint
def HS(g,a,m):return [(SKN(f'{a}_{q}_{g}'),w) for q,w in m if w>.03]
RAS={'g':((.03,.05,.92),(('caucasian',1.),),(1.,.97,.93)),'j':((.05,.10,.85),(('caucasian',.92),('asian',.08)),(.95,.90,.84)),'a':((.03,.05,.92),(('caucasian',1.),),(1.,.97,.93)),
'k':((.92,.04,.04),(('african',1.),),(.96,.95,.95)),'d':((.86,.08,.06),(('african',.92),('asian',.08)),(1.,.98,.96)),'i':((.60,.34,.06),(('african',.66),('asian',.34)),(.98,.95,.91)),
'h':((.40,.48,.12),(('african',.46),('asian',.54)),(.98,.93,.87)),'f':((.12,.78,.10),(('african',.18),('asian',.82)),(.97,.93,.86)),'l':((.56,.38,.06),(('african',.42),('asian',.58)),(1.,.92,.82))}
# armen ten opzichte van de schouder: (vooruit, naar buiten, omhoog); richting van de vingers en van de handrug, 'i' = naar binnen
NEER=((.004,.030,-.155),(.045,.036,-.290),None,None,'los')
A2={'neer':(NEER,NEER),'voor':(((.0,.040,-.150),(.128,-.062,-.176),(.10,.98,-.16),(.88,.10,.42),'over'),((.0,.040,-.150),(.112,-.052,-.198),(.10,.98,-.06),(.90,-.10,.40),'over')),
'schrijf':(((.05,.030,-.14),(.190,-.060,-.155),(.85,.40,-.25),(0,.2,1),'schrijf'),((.04,.030,-.14),(.170,-.050,-.165),(.9,.3,-.1),(0,0,1),'los')),
'draag':(((.01,.030,-.15),(.155,-.040,-.135),(.85,.3,.05),(-.3,-.7,.3),'boek'),)*2,
'wijs':(((.10,.020,-.10),(.240,-.005,-.045),(1,0,.08),(0,-.3,1),'wijs'),NEER),
'staf':(((.06,.045,-.13),(.170,.030,-.075),(.6,.6,.15),(.2,-1,0),'vuist'),NEER),
'hoog':(((.05,.075,.05),(.080,.060,.185),(.2,0,1),(-1,0,.2),'open'),)*2,
'reik':(((.10,.010,-.10),(.235,-.020,-.045),(1,0,.02),(0,-.2,1),'los'),)*2,
'strek':(((.135,.030,-.050),(.300,-.012,-.020),(1,-.02,.10),(.15,-.35,.95),'open'),((.130,.030,-.062),(.290,-.020,-.045),(1,.04,.04),(.12,-.30,.95),'open')),
'steun':(((.045,.050,-.13),(.135,.045,-.235),(.7,.2,-.4),(.2,-.8,.5),'vuist'),((0,.035,-.15),(.110,-.090,-.180),(.5,.85,-.05),(.6,0,.7),'los')),
'borst':(((.02,.025,-.15),(.125,-.135,-.085),(.35,.9,.15),(1,0,.2),'plat'),)*2,
'houdt':(((.015,.045,-.150),(.108,-.058,-.052),(.05,.86,.50),(1,-.05,.05),'boek'),NEER),
'smeek':(((.085,.025,-.075),(.222,-.005,.035),(.88,.10,.44),(.42,-.15,-.88),'open'),((.015,.045,-.150),(.108,-.058,-.052),(.05,.86,.50),(1,-.05,.05),'boek')),
'vuisth':(((.030,.060,.045),(.050,.052,.200),(.10,0,1),(.2,1,.1),'vuist'),NEER),
'bord':(((.02,.045,-.14),(.150,.075,-.105),(.30,.10,1.),(.2,-1,.1),'vuist'),)*2,
'hamer':(((.075,.070,-.045),(.170,.062,.075),(.30,.05,.95),(.05,-1,.05),'vuist'),((.040,.055,-.13),(.170,.050,-.120),(.92,.20,.05),(-.05,.05,1),'los'))}
A2['khorust']=(((.030,.045,-.140),(.140,-.020,-.165),(.86,.50,-.10),(.10,-.75,.62),'los'),NEER)
A2['khorand']=(NEER,((.022,.055,-.145),(.112,-.055,-.120),(.30,.92,.16),(.95,-.25,.10),'boek'))
A2['khoneer']=(((.004,.040,-.155),(.050,.048,-.288),None,None,'los'),NEER)
Figuur.krul=krul2
from haar import hashlib,LijfP,Gl
def mantel_kho(g,naam,mat,onder_,straal,zij=-1,rand=(.35,.9),over=True,off=.22,massa=.6,buig=1.6,na=30,h=.16,hoog=.10,seed=1):
    """open kaross: hangt recht van de schouders, aan de kant 'zij' (-1 rechts, 1 links) open zodat die arm vrij is. rand: plaats van de voorste zoom voorbij het midden, bij hals en onderrand. over: huid blijft over de vrije schouder liggen"""
    f=g.k.f;L_=g.L;LP=LijfP(g);k_=(L_.la<1.02)|(L_.arm<.4)|(L_.P[:,0]*zij<0);LP.P=g.o[g.bu][k_];LP.N=normaal(g.o,L_.t)[g.bu][k_];LP.T=cKDTree(LP.P);LP.kop=L_.kop[k_];LP.arm=L_.arm[k_];LP.W=L_.W[k_];R,t0=g.P.M['spine01'];nk=R@g.L.J['neck01'][0]+t0;sh=[g.P.punt('upperarm01'+z) for z in('.L','.R')];ys=(sh[0][1]+sh[1][1])/2;zc=(sh[0][2]+sh[1][2])/2;br=abs(sh[0][0]-sh[1][0])/2;yt=ys+.10*f;r0=br+.40*f
    def F(Q):
        d,arm,kop=LP.afst(Q);xr=(Q[:,0]-nk[0])*zij;zr=Q[:,2]-zc;k=np.clip((yt-Q[:,1])/(yt-onder_),0,1.1);rr=r0+(straal-r0)*k**.9;a=np.arctan2(Q[:,0],zr);ko=np.maximum(np.hypot(Q[:,0],zr*(1.42-.30*k))-rr*(1+.028*np.cos(5*a+seed)*k),Q[:,1]-yt);e=smin(d-off*f,ko,.42*f);u=np.clip((nk[1]-Q[:,1])/(nk[1]-onder_),0,1)
        w=(rand[0]+(rand[1]-rand[0])*u+.07*np.sin(u*9+seed))*f;vr=np.minimum(xr+w,zr+.10*f+.30*f*ss(u,.12,.35)*(xr>.6*f))
        if over:vr=np.minimum(vr,np.maximum(ys-1.05*f+.35*np.clip(xr-1.2*f,0,f)-Q[:,1],.95*f-xr))
        zoom=onder_+f*(.16*np.sin(a*2+seed)+.09*np.sin(a*5+2*seed)+.05*np.sin(a*9+seed))
        sn=np.maximum.reduce([zoom-Q[:,1],(Q[:,1]-(nk[1]+hoog*f))-.30*np.maximum(0,nk[2]-Q[:,2])+.42*np.maximum(0,Q[:,2]-nk[2]),vr]);return smax(e,onder_-.7*f-Q[:,1],.05),sn
    b=max(straal,r0)+1.0;lo,hi=(-b,onder_-1.*f,zc-b),(b,nk[1]+1.1*f,zc+b);v,t=kleed(LP,F,lo,hi,h*f**.5);K=g.NKK;B=[([g.o[g.bu]]*K,g.bt,.0045)]+[([fr[-1]]*K,tt,dk) for fr,tt,dk in g.bots[1:]]
    va=np.where(v[:,1]>nk[1]-.42*f,.80,0.)*(np.hypot(v[:,0]-nk[0],v[:,2]-nk[2])<1.15*f)
    va=np.maximum(va,.5*(v[:,1]>ys+.02*f))
    sl=hashlib.md5(repr((v.round(2).sum(0).tolist(),len(v),na,massa,buig,[len(q[1]) for q in B],g.o.round(2).sum(0).tolist(),round(float(va.sum()),2))).encode()).hexdigest()[:12];p=M0+f'sim/{g.naam}_{naam}_{sl}.npz'
    if os.path.exists(p):r=np.load(p)['r']
    else:r=simuleer((v,t),B,2,K,na,vast=va,rek=[v]*K,grond=g.m.y0+.02 if g.grond else None,neem=None,massa=massa,buig=buig);np.savez(p,r=r)
    W_=Gl.Weefsel(t,len(v));r=Gl.glad(r,W_,5,2);r=Gl.buiten(r,cKDTree(g.o[g.bu]),g.o[g.bu],normaal(g.o,g.L.t)[g.bu],.05,W_)
    N=normaal(r,t);d,i=LP.T.query(r,k=4);w=1/(d+.08);w/=w.sum(1,keepdims=True);W=(LP.W[i]*w[:,:,None]).sum(1)
    # de huid volgt de vrije arm niet: die arm beweegt los van de mantel
    W=vier(W);pass
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**7+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);rd=cKDTree(v[rp]).query(v)[0];a=np.arctan2(v[:,0],v[:,2]-zc+1e-6)
    nv=np.abs(a[t].max(1)-a[t].min(1))>3.;T1=t[~nv];uv=np.stack([a*1.75,v[:,1]],1);g.voeg(naam,mat,r,T1,uv,W,np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N)
    if nv.any():                                                   # naad achter: dezelfde punten, andere maat voor het patroon
        uv2=uv.copy();m=a<0;uv2[m,0]+=2*np.pi*1.75;g.voeg(naam,mat,r,t[nv],uv2,W,np.stack([np.minimum(rd,3),np.zeros(len(v))],1),None,None,N)
    g.bots=g.bots+[([r]*K,t,.0045)];return r,t
def ketting(g,mat,n=46,diep=1.15,r=.062):
    """snoer van koperen kralen om de hals, ligt op huid en kleding"""
    f=g.k.f;c=g.P.punt('neck01');Q=np.concatenate([g.o[g.bu]]+[d['v'] for d in g.D if d['mat'].get('soort')=='stof' and d['naam']=='hemd']);T_=cKDTree(Q);V=[];TT=[];o=0;na,nb=8,6;ta=np.linspace(0,2*np.pi,na,endpoint=False);tb=np.linspace(0,np.pi,nb);S=np.array([[np.sin(b)*np.cos(a),np.cos(b),np.sin(b)*np.sin(a)] for a in ta for b in tb]);ix=lambda i,j:(i%na)*nb+j;T0=np.array([q for i in range(na) for j in range(nb-1) for q in([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])])
    pad=[]
    for th in np.linspace(0,2*np.pi,400,endpoint=False):
        y=c[1]+.34*f-diep*f*((1+math.cos(th))/2)**1.7;s=3.*f
        while s>.3*f:
            p=np.array([c[0]+math.sin(th)*s*.8,y,c[2]+math.cos(th)*s])
            if T_.query(p)[0]<r*f*1.5:break
            s-=.02*f
        pad.append(p)
    pad=np.array(pad)
    for _ in range(12):pad=(np.roll(pad,1,0)+2*pad+np.roll(pad,-1,0))/4
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[pad,pad[:1]],axis=0),axis=1))];pd=np.r_[pad,pad[:1]]
    n=int(L[-1]/(2.15*r*f))
    for q in np.linspace(0,L[-1],n,endpoint=False):
        p=np.array([np.interp(q,L,pd[:,k]) for k in range(3)]);V.append(p+S*r*f);TT.append(T0+o);o+=len(S)
    v=np.concatenate(V);t=np.concatenate(TT);nn=np.tile(S,(n,1));t=t[:,::-1] if (normaal(v,t)*nn).sum()<0 else t;W=np.zeros((len(v),4));W[:,0]=1;g.voeg('ketting',mat,v,t,v[:,:2],W,np.stack([np.full(len(v),3.),np.zeros(len(v))],1),None,None,nn)
def armen(m,arm,hands=None):
    A=A2.get(arm,A2['neer'])
    for zij,(e,h,d,n,v) in zip((-1,1),A):
        p=m.P.reken().punt('upperarm01'+('.L' if zij>0 else '.R'));S=np.array([p[2]/m.K,p[0]/m.K,(p[1]-m.y0)/m.K]);q=lambda o:(S[0]+o[0],S[1]+zij*o[1],S[2]+o[2]);ri=lambda o:None if o is None else (o[0],-zij*o[1],o[2])
        m.arm(zij,q(e),q(h),ri(d),ri(n));m.vingers(zij,v)
def hoed(g,mat,soort='hoed'):
    """vilten hoed met brede rand, of hoge hoed"""
    L=g.L;V=g.V;f=g.k.f;q=V[g.bu[(L.kop>.9)]];top=q[:,1].max();oog=L.J['eye.L'][0][1];y0=oog+.62*f;sel=np.abs(q[:,1]-y0)<.2*f;a=np.abs(q[sel,0]).max()+.10*f;z1,z0=q[sel,2].max()+.10*f,q[sel,2].min()-.10*f;b=(z1-z0)/2;c=np.array([0,y0,(z0+z1)/2]);n=140;th=np.linspace(0,2*np.pi,n,endpoint=False);H=(top-y0)+(.34*f if soort=='hoed' else 1.15*f);br=1.28*f if soort=='hoed' else .52*f
    pr=[(1+.0,.0)]+[(1.-.05*u-(.10 if soort=='hoed' else -.02)*u**2,H*u) for u in np.linspace(.04,.90,12)]+[(np.cos(u*np.pi/2)**.7*(.85 if soort=='hoed' else .97),H*(.90+.10*np.sin(u*np.pi/2))) for u in np.linspace(.05,1,12)]
    pr=[('r',1-u) for u in np.linspace(0,1,14)]+pr;m=len(pr);P=np.zeros((n,m,3));U_=np.zeros((n,m,2));lg=0
    for j,(r,h) in enumerate(pr):
        if r=='r':w=h*br;P[:,j]=np.stack([np.sin(th)*(a+w),np.full(n,-.02*f)+h**1.6*f*(.14*np.cos(2*th)*(1 if soort=='hoed' else .5)+.05*np.sin(3*th+1)-.04),np.cos(th)*(b+w)],1)+c
        else:P[:,j]=np.stack([np.sin(th)*a*r,np.full(n,h)-(.10*f*np.exp(-(np.sin(th)*a*r/(.35*f))**2)*(j>m-9) if soort=='hoed' else 0),np.cos(th)*b*r],1)+c
        lg+=0 if j==0 else np.linalg.norm(P[0,j]-P[0,j-1]);U_[:,j]=np.stack([th*1.1,np.full(n,lg)],1)
    ix=lambda i,j:(i%n)*m+j;T=np.array([t for i in range(n) for j in range(m-1) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);g.hoofdding('hoed',mat,P.reshape(-1,3),T,U_.reshape(-1,2))
    jj=[14,15,16];Bd=np.stack([(P[:,j]-c)*np.array([1.03,1,1.03])+c for j in jj],1);ix=lambda i,j:(i%n)*3+j;T=np.array([t for i in range(n) for j in range(2) for t in ([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])]);g.hoofdding('hoedband',STOF([q*.35 for q in mat['kl']],vuil=.1),Bd.reshape(-1,3),T,np.stack([np.repeat(th*1.1,3),np.tile([0,.1,.2],n)],1))
def strepen(kl2,r=None,n=26):return dict(kl2=kl2,pat=1,p=(9./n,.35))
def ruit(kl2,n=28):return dict(kl2=kl2,pat=2,p=(9./n,.34))
def stofvan(kl,pat=None,**k):
    if isinstance(pat,dict):return STOF(kl,pat['kl2'],pat['pat'],pat['p'],**k)
    if isinstance(pat,(tuple,list)) and pat and pat[0]==4:return STOF(kl,pat[2],7,(1.5,1),**k)
    return STOF(kl,**k)
ZELFDE={'krotoa1o':'krotoa2','krotoa1':'krotoa2','krotoa3':'krotoa2','effendiz':'effendi','gurus':'guru','oud25b':'oud25','jong25w':'jong25','herder1s':'herder1','kh85s':'kh85','khkind':'herderkind','herder1kho':'herder1','herder2kho':'herder2'}
def mens(pose='sta',huid='a',lang=1.,arm='neer',haars='kort',haar=(.03,.022,.018),dek=None,dekkl=(.5,.1,.08),dekpat=None,baard=None,baardkl=(.05,.045,.04),boven=(.3,.3,.3),bovenpat=None,zoom=None,onder=(.1,.1,.14),onderpat=None,kous=None,rokl=None,rokkl=None,rokpat=None,jas=None,mantel=None,kraagw=None,schort=None,gordel=None,vest=None,das=None,schoen=(.05,.035,.025),voeten=1,buik=0.,kraag=True,yaw=0,pitch=0,lid=.0145,vrouw=False,lach=.6,kind=0.,hands=('open','open'),blik=(0.,0.),khoi=False,muts=None,punt=None,rond=None,kap=None,knot=None,pruik=None,cape=None,wikkel=None,broekw=None,broekk=False,rokjas=False,hlang=None,sandalen=None,ringen=False,leeft=None,hemdlang=0.,das2=1.1,opening=None,pas=None,zwaai=.075,los=False,gz=None,jasopen=None,jasmouw=.18,knoop=None,manch=None,capeh=0.,capeopen=(-.5,.02),armvrij=False,schoot=False,hemdvrij=False,bakke=None,trui=None,mm=None,rimpel=0.,kaross=None,snoer=None):
    pose=mens.forceer or pose;naam=mens.naam;sd=zlib.crc32(ZELFDE.get(naam,naam).encode())%997;rg=np.random.default_rng(sd);ras,hk,tint=RAS[huid];grijs=np.mean(haar)>.33 and not(kind) and haar[2]>.8*haar[0];lft=leeft or (16-9*kind if kind else 66 if grijs else 44 if baard in('lang','half') else 31+sd%13);man=0. if vrouw else 1.
    lt='old' if lft>55 else 'middleage' if lft>40 else 'young';g_='female' if vrouw else 'male';det={'nose/nose-scale-horiz':float(rg.uniform(-.25,.35)),'head/head-oval':float(rg.uniform(0,.5)),'mouth/mouth-scale-horiz':float(rg.uniform(-.3,.3)),'*cheek/cheek-bones':float(rg.uniform(-.1,.5)),'nose/nose-hump':float(rg.uniform(-.2,.4)) if ras[2]>.5 else 0.}
    if kind>.5:det['head/head-fat']=.1
    if gz:det.update(gz)
    lc=max(0,lach);V=vorm(ras,man if not kind else (.02 if vrouw else .98),lft,.45 if lft>=10 else .5,.46+min(.35,buik*9)+(.06 if lft>50 else 0),.5,.6 if lft>=10 else .5,details=det,mimiek={'mouth-corner-puller':.28*lc,**({'mouth-depression':.35} if lach<0 else {}),'eye-left-closure':.12+max(0,.0145-lid)*60,'eye-right-closure':.12+max(0,.0145-lid)*60,**(mm or {})})
    V=zachteborst(V,(V[:,1].max()-V[:,1].min())/17.2,(.30 if vrouw and not kind else .04));g=Figuur(naam,V,lang);g.ras=ras;g.grond=True;m=g.m;lus=mens.lus
    if lus:g.naam='L'+naam
    rug={'sta':1,'loop':4,'zit':6,'buig':34,'kniel':12,'kleermaker':14}[pose]+(4 if arm=='schrijf' else 0);v1,v2,v3,v4=[float(rg.uniform(*q)) for q in((-4,4),(-.5,.7),(-6,6),(-3,3))]
    if lus:                                                          # alle fasen van de pas, een keer per persoon uitgerekend
        S=pas or (.47 if (vrouw or rokl is not None or wikkel) else .55);c=KLAD.get((g.naam,'pas'));
        def sta_(m):m.buig(rug=rug,draai=v1);benen(m,pose,v2);m.hoofd(-yaw if yaw else v3,pitch+(4 if pose!='sta' else 0),v4);armen(m,arm,hands);m.P.reken()
        def fase_(m,p,zak):zak=Lo.stap(m,p,S,(3. if pose!='buig' else 24.)+.25*max(0,pitch),zak);m.hoofd(-yaw*.3 if yaw else v3*.5,pitch*.7+1.3*math.cos(4*math.pi*p),v4*.5);Lo.armen_loop(m,arm,p,A2,zwaai);m.P.reken();return zak
        if c is None:
            zak=None;PP=[]
            for j in range(NF):m2=Mens(V);zak=fase_(m2,j/NF,zak);PP.append(m2.P)
            c=KLAD[(g.naam,'pas')]=dict(P0=PP[0],M=[PP[(j+1)%NF].M for j in range(Lo.NW)],zak=zak,S=S)
            if naam in STA2:                                         # na de laatste pas tot stilstand komen, zodat de kleding meezakt
                m3=Mens(V);sta_(m3);A_=c['M'][-1];B_=m3.P.M;og=lambda u:{b:(machtR_((1-u)*A_[b][0]+u*B_[b][0]),(1-u)*A_[b][1]+u*B_[b][1]) for b in B_};c['E']=[og(u) for u in np.linspace(.1,1,10)]+[B_]*8
        sta_(m) if mens.fase>=NF else fase_(m,mens.fase/NF,c['zak']);g.lus=dict(c,fase=mens.fase);c.setdefault('deel',g.lus)
        if 'FR' in c['deel']:g.lus['FR']=c['deel']['FR']
    else:m.buig(rug=rug,draai=v1);benen(m,pose,v2);m.hoofd(-yaw if yaw else v3,pitch+(4 if pose!='sta' else 0),v4);armen(m,arm,hands)
    g.klaar();k=g.k=Kast(g);k.klep=pose not in('kleermaker','kniel');f=k.f;K=m.K;rm=k.tai+.03
    lange=rokl is not None;losst=bool(jas or vest or mantel or trui)
    if khoi:onder=kaross['huid'] if kaross else onder if not man else (.23,.145,.085);rokl=rokl or (.30 if man and not kind else .20,.120 if man else .135);lange=True;schoen=None;gordel=None
    # benen
    if wikkel:
        kl_,zw=wikkel[:2];F_,lo,hi=k.boven(k.y0+zw*K,.10,.02,0,rok=1.72*f*(1 if not kind else .92),riem=k.tai-.2*f,riemoff=.16,laag=-1.02,voor=.0,arms=.34);g.draag('wikkel',stofvan(kl_,wikkel[2] if len(wikkel)>2 else None,vuil=.55),F_,lo,hi,.155*f**.5,vast=lambda v:.95*ss(v[:,1],k.nek[1]-1.75*f,k.nek[1]-1.35*f),na=22,massa=.28,buig=.4)
    if wikkel and not zoom:pass
    elif lange:
        z0,r0=rokl;z0=max(.058,z0);F_,lo,hi=k.boven(k.y0+max(.02,z0)*K,.20,.02,0,rok=r0*K*1.05,riem=rm,riemoff=.08,laag=-3.2*f,voor=0.);zz=k.y0+max(.02,z0)*K
        def rok_(Q):d,sn=F_(Q);return d,np.maximum(zz-Q[:,1],Q[:,1]-(rm+.12*f))
        g.draag('rok',stofvan(rokkl or onder,rokpat if not khoi else dict(kl2=[q*1.45 for q in onder],pat=8,p=(1,1)),grof=1.,ruw=.95 if not khoi else .86),rok_,lo,(hi[0],rm+1.,hi[2]),.17,vast=lambda v:1.*(v[:,1]>rm-.18*f),na=20,massa=.3,buig=1.3,stijf=40,uv='been0');g.bots=[(g.bots[0][0],g.bots[0][1],g.bots[0][2])]+g.bots[1:]
        if schort:
            # schort: ligt precies op de plooien van de rok
            zs=k.y0+schort[1]*K;zc=(k.z0+k.z1)/2;v0,t0,w0,r0_=g.kl_;hh=np.clip((rm-v0[:,1])/(rm-zs),0,1);sn=np.maximum.reduce([zs-v0[:,1],v0[:,1]-(rm+.06*f),np.abs(v0[:,0])-(1.18+.72*hh)*f,zc+.15*f-v0[:,2]]);VV,TT=knip(np.hstack([v0,r0_]),t0,sn);u,ii=np.unique(TT,return_inverse=True);VV=VV[u];TT=ii.reshape(-1,3);vr,rr=VV[:,:3],VV[:,3:];Ns=normaal(rr,TT);e=np.sort(np.concatenate([TT[:,[0,1]],TT[:,[1,2]],TT[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**7+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);rd=cKDTree(vr[rp]).query(vr)[0];W4=np.zeros((len(vr),4));W4[:,0]=1
            g.voeg('schort',STOF(schort[0],vuil=.45,grof=.8),rr+Ns*.075,TT,vr[:,:2]*np.array([1.,1.]),W4,np.stack([np.minimum(rd,3),np.zeros(len(vr))],1),None,None,Ns)
    elif broekk:
        F_,lo,hi=k.broek(k.knie-(.95 if pose!='kleermaker' else 1.0)*f if pose!='kleermaker' else k.enk+.18*f,.55,k.tai+.25*f,off=.14);g.draag('broek',stofvan(onder,onderpat,vuil=.5),F_,lo,hi,.16*f**.5,vast=lambda v:.95*(v[:,1]>k.tai-.15*f),na=20,massa=.26,buig=1.4,stijf=34,uv='been',zoom=14 if pose!='kleermaker' else 26,vlak=3 if pose!='kleermaker' else 12,dekm=.14 if pose!='kleermaker' else 1.6)
    elif kous:
        F_,lo,hi=k.broek(k.knie-.30*f,.62 if broekw is None else broekw,k.tai+.25*f,off=.16);g.draag('broek',stofvan(onder,onderpat),F_,lo,hi,.16*f**.5,vast=lambda v:.95*((v[:,1]>k.tai-.15*f)|(v[:,1]<k.knie-.14*f)),na=20,massa=.26,buig=.6,uv='been')
        F_,lo,hi=k.broek(k.enk-.20*f,.0,k.knie-.05*f,off=.055);g.draag('kous',STOF(kous,grof=.7,vuil=.25),F_,lo,hi,.13*f**.5,sim=False,buiten=False,uv='been');bw=WM[:,BEENB].sum(1)>.5;g.dek|=bw&(g.V[:,1]<k.knie-.2*f)&(g.V[:,1]>k.enk-.34*f)
    else:
        F_,lo,hi=k.broek(k.enk+(.55 if not schoen else .30)*f if pose!='kleermaker' else k.enk+.16*f,.34 if broekw is None else broekw,k.tai+.25*f);g.draag('broek',stofvan(onder,onderpat),F_,lo,hi,.16*f**.5,vast=lambda v:.95*(v[:,1]>k.tai-.15*f),na=20,massa=.26,buig=1.2,stijf=34,uv='been',zoom=14 if pose not in('kleermaker','kniel') else 26,vlak=3 if pose not in('kleermaker','kniel') else 10,dekm=.14 if pose!='kleermaker' else 1.6)
    # bovenlijf
    wambuis=bool(kraagw);los=los or pose=='buig';instop=(lange and not los) or not(lange or wambuis or los or broekk or hemdlang)
    zo=(rm-.12*f if instop else k.kr+.12*f if wambuis else k.kr-(.55 if pose in('sta','loop') and not lange else .10)*f) if zoom is None else k.y0+zoom*K
    if hemdlang:zo=k.kr-hemdlang*f
    hemd=not khoi and (wikkel is None or hemdlang)
    if hemd:F_,lo,hi=k.boven(zo,.135+(.05 if not losst else 0)+(.05 if vrouw and not kind else 0),1.90,.10 if not jas else .05,riem=rm if gordel or instop else None,riemoff=.10,laag=.16 if not kind else .02,voor=.42 if not kind else .30,los=.03 if losst else (.10 if not los else .20),schouders=.42 if not kind else .26,pols=0. if manch is False else 1.)
    if kaross:
        h_=kaross['huid'];F_,lo,hi=k.boven(k.tai-.6*f,.12,.02,0,laag=-.22,voor=.12,arms=.58);g.draag('hemd',stofvan(h_,dict(kl2=[q*1.4 for q in h_],pat=8,p=(1,1)),ruw=.88),F_,lo,hi,.145*f**.5,vast=k.nekvast(k.tai,schouder=.9),na=16,massa=.3,buig=1.2);ringband(g,'gordel',STOF([q*.55 for q in h_],vuil=.2),rm+.03*f,.20*f,uit=.05,plooi=1,dik=.03,seed=sd,scheef=.05)
        mantel_kho(g,'mantel',stofvan(kaross['kl'],kaross['pat'],grof=1.8,ruw=1.),k.y0+kaross['zoom']*K,kaross['wijd']*K,zij=kaross['zij'],rand=kaross['rand'],over=kaross.get('over',True),seed=sd)
        z_=kaross['zij'];vb_=(g.L.arm>.3)&(g.L.la>.80)&(g.L.P[:,0]*z_<0);g.dek[g.bu[vb_]]=True
        if snoer:ketting(g,dict(STOF(snoer,ruw=.42,vuil=.1)),diep=1.35)
    if khoi and (vrouw or kind):F_,lo,hi=k.boven(k.tai-.5*f,.10,.02,0,laag=-.75,voor=.10,arms=.36);g.draag('hemd',stofvan((.21,.13,.075),dict(kl2=(.33,.22,.135),pat=8,p=(1,1)),ruw=.86),F_,lo,hi,.145*f**.5,vast=k.nekvast(k.tai,schouder=.9),na=16,massa=.3,buig=1.2)
    vrij=hemdvrij and hemd and not lange;bt=g.bots
    if vrij:fr_,tt_,dk_=g.bots[-1];vb_=g.KLR['broek'][0][:,1];g.bots=g.bots[:-1]+[(fr_,tt_[(vb_[tt_]<k.tai-(.55 if pose!='kniel' else .30)*f).all(1)],dk_)]                    # de broekrand tilt het hemd niet op
    if hemd:g.draag('hemd',stofvan(boven,bovenpat,grof=.8),F_,lo,hi,.145*f**.5,vast=k.nekvast(rm if gordel or instop else None,schouder=.5,manchet=.9),na=22,massa=.22,buig=.9,stijf=30,vlak=5)
    if vrij:g.bots=bt+g.bots[-1:];g.onder('hemd',('broek',),ruim=.05,ver=.9,zacht=(.03,.45))
    if hemd and instop and not lange:g.onder('broek',('hemd',));ringband(g,'tailleband',stofvan(onder,onderpat),k.tai+.12*f,.24*f,uit=.045,plooi=0,dik=.0,seed=sd,scheef=.0)
    if hemd and lange and instop and not schort and not khoi and not gordel:ringband(g,'tailleband',stofvan(rokkl or onder,rokpat),rm+.03*f,.20*f,uit=.045,plooi=1,dik=.03,seed=sd,scheef=.02)
    if vest:F_,lo,hi=k.boven(k.tai-.75*f,.30,.02,0,laag=-.02,voor=.30,open_=k.vtop(k.tai-3,.10,.26),arms=.30,schouders=.60);g.draag('vest',stofvan(vest[0],vest[1] if len(vest)>1 else None),F_,lo,hi,.15*f**.5,vast=k.nekvast(None,schouder=.75),na=20,sim=False,vlak=4);g.onder('vest',('hemd',))
    if trui:                                                         # gebreide trui met v-hals, met of zonder mouwen
        F_,lo,hi=k.boven(k.tai-(.78 if not lange else .10)*f,.27,1.84 if len(trui)>1 and trui[1] else .02,.06,laag=-.02,voor=.30,open_=k.vtop(k.nek[1]-1.75*f,.02,.60),arms=.30,schouders=.45,riem=k.tai-.55*f if not lange else None,riemoff=.20);g.draag('trui',stofvan(trui[0],trui[2] if len(trui)>2 else None,grof=1.5,ruw=1.),F_,lo,hi,.15*f**.5,vast=k.nekvast(None,schouder=.75),na=20,sim=False,vlak=4);g.onder('trui',('hemd','tailleband'))
    if jas:
        zj=k.y0+jas[1]*K;b1=.30+(jas[4] if len(jas)>4 else .03)*5;F_,lo,hi=k.boven(zj,.36,1.80,jasmouw,laag=.02,voor=.30,rok=max(1.55*f+(k.tai-zj)*.26,(jas[3] if len(jas)>3 else .122)*K*1.12),riem=k.tai-.1*f,riemoff=.30+buik*8,open_=k.vtop(zj-1,*(jasopen or (.22,b1))),schouders=.75)
        if rokjas:
            F0=F_;zc_=(k.z0+k.z1)/2
            def F_(Q):d,sn=F0(Q);return d,np.maximum(sn,np.minimum(k.tai-.30*f-Q[:,1],(Q[:,2]-(zc_-.05*f)+.10*(k.tai-Q[:,1]))*1.))
        g.draag('jas',stofvan(jas[0],jas[2] if len(jas)>2 else None,grof=1.1),F_,lo,hi,.16*f**.5,vast=k.nekvast(None,schouder=.7,manchet=.75 if arm=='hoog' else 0.),na=24,massa=.45,buig=2.6,stijf=40,vlak=4);g.onder('jas',('hemd','vest','trui','broek','tailleband','rok'),ruim=.05 if not jasopen else .10,ver=.45 if not jasopen else .9)
    if schoot:schootkleed(g,stofvan(boven,bovenpat,grof=.9));ringband(g,'gordel',stofvan(boven,bovenpat,grof=.9),k.tai+.05*f,.34*f,uit=.05,plooi=3,dik=.06,seed=sd,scheef=.02)
    if mantel:mantel_los(g,'mantel',stofvan(mantel[0],mantel[4] if len(mantel)>4 else None,grof=1.8 if khoi else 1.2,ruw=1.),k.y0+max(.07,mantel[1])*K,mantel[2]*K*1.12,open_=opening or ((-.9,-.5) if khoi else (.22,.95)),off=.26,kraag=.0,armvrij=armvrij)
    if mantel and khoi:vb_=(g.L.arm>.3)&(g.L.la>.80)&((g.L.P[:,0]>0) if armvrij else True);g.dek[g.bu[vb_]]=True        # armen onder de mantel kunnen er nooit doorheen prikken
    if mantel and not khoi:g.onder('mantel',('hemd','vest','broek','tailleband','schoot','gordel'),ruim=.06,ver=.7)
    if cape:mantel_los(g,'cape',stofvan(cape[0],cape[2] if len(cape)>2 else None),k.sch[1]-cape[1]*f,(1.95+.30*max(0,cape[1]-1.3))*f,open_=capeopen,off=.15,massa=.34,buig=1.1,h=.15,hoek=capeh)
    if gordel:ringband(g,'gordel',STOF(gordel),rm+.05,.34*f,uit=.07,plooi=3,dik=.10,seed=sd)
    if schort and lange:ringband(g,'schortband',STOF(schort[0],vuil=.3,grof=.8),rm+.02*f,.20*f,uit=.035,plooi=1,dik=.03,seed=sd,scheef=.02)
    if das:halsdoek(g,STOF(das,vuil=.05,grof=.5),seed=sd,punten=das2)
    if kraagw:
        of=.52 if jas else .36 if mantel else .27;nk=k.nek
        def kr_(Q):d,arm_,la,kop=k.L.afst(Q);ro=np.hypot(Q[:,0]*.92,Q[:,2]-nk[2]-.10);return d-of,np.maximum.reduce([ro-kraagw[1]*K*.76,Q[:,1]-(nk[1]+.06*f)-.35*np.maximum(0,nk[2]-Q[:,2]),nk[1]-1.9*f-Q[:,1],np.where(Q[:,2]>nk[2],.035+.10*(nk[1]-Q[:,1])-np.abs(Q[:,0]),-1)])
        g.draag('kraag',STOF(kraagw[0],vuil=.05,grof=.6),kr_,(-3*f,nk[1]-2.2*f,-2.6*f),(3*f,nk[1]+.7*f,2.8*f),.13*f**.5,sim=False,buiten=False,dekken=False,zoom=24,vlak=5);g.onder('kraag',('hemd','jas','vest','mantel'),ruim=.03,ver=.9)
    # afwerking: manchetten en knopen
    if manch:manchet(g,STOF(manch[0],vuil=.05,grof=.6),manch[1]*1.,uit=.045,taps=manch[2] if len(manch)>2 else .10,wie=manch[3] if len(manch)>3 else (-1,1))
    elif hemd and not hemdlang and manch is not False:manchet(g,stofvan(boven,bovenpat,grof=.8),.36,uit=.02,taps=.02)
    if knoop:
        for q in knoop:knopen(g,q[0],q[1],q[2],k.tai+q[3]*f,k.nek[1]+q[4]*f,open_=q[5] if len(q)>5 else False,r=q[6] if len(q)>6 else .042)
    if sandalen:sandaal(g,sandalen)
    if lange and schoen and not kous:F_,lo,hi=k.broek(k.enk-.20*f,.0,k.knie+.2*f,off=.050);g.draag('kous',STOF((.34,.33,.30),grof=.7,vuil=.3),F_,lo,hi,.13*f**.5,sim=False,buiten=False,uv='been',dekken=False)
    if ringen:riemen(g,n=11)
    if schoen and voeten:kleed_mh(g,'shoes04' if man else 'shoes03',tuple(np.clip(np.array(schoen)*9,.15,1.1)),1024);g.onder('kleed',('kous',),ruim=.09,ver=.7)
    # gezicht
    Hk=HS(g_,lt,hk);hr=None;kw={};lk=0
    if haars=='krul':kw['krul']=dict(lengte=.13 if man else .24,lagen=8 if man else 11,grens=.21)
    elif dek in('tulband','kufi') or grijs and not vrouw:hr='short02' if not dek or dek in('hoed','hoog') else None
    elif haars=='lok':hr=None;lk=hlang or (2.7 if not kind else 1.9)
    elif haars=='lang':hr='long01' if sd%2 else 'braid01'
    else:hr=('short01','short02','short04')[sd%3]
    if (punt or rond) or (dek=='doek' and ras[0]>.3):kw=dict(krul=dict(lengte=.09,lagen=6));hr=None;lk=0
    elif dek in('doek','kappie') or muts or kap or knot or pruik:hr=None;kw={};lk=0
    bd={'snor':(None,None),'kort':('grinsegold_full_beard','grinsegold_moustache'),'half':('grinsegold_full_beard','grinsegold_moustache'),'lang':('grinsegold_full_beard','grinsegold_moustache')}.get(baard,(None,None))
    gezicht(g,oudtex(g,rimpel,('v2_' if huid!='f' or lt!='old' else 'v3_')+naam,Hk,tint if not(lt=='old' and (ras[0]>.5 or huid=='f')) else (.92,.97,1.02),1.02 if ras[2]>.5 else 1.05,.76 if not(lt=='old' and (ras[0]>.5 or huid=='f')) else .52),brauw=((8,12) if man and not kind else (1,1))[sd%2],wimper=2,haar=hr,haarkl=tuple(np.array(haar)*(.30 if hr else 1)),baard=None,snor=None,onderhoed=dek in('hoed','hoog'),oog='brown' if ras[2]<.5 or huid=='j' or sd%3==0 else ('blue','green')[sd%2] if os.path.exists(U+'sys/eyes/materials/blue_eye.png') else 'brown',**kw)
    if baard=='snor':snorhaar(g,tuple(baardkl),sd)
    elif baard:globals()['baard'](g,tuple(baardkl),baard,sd)
    if bakke:bakkebaard(g,tuple(haar),bakke,sd)
    if lk:g.lokken(tuple(haar),lk,n=1700 if lk>1.5 else 1300,breed=.135 if lk>1.5 else .115,hoed=dek in('hoed','hoog'),golf=.055 if lk>1.5 else .025,scheiding=float(rg.uniform(-.12,.12)),seed=sd)
    if pruik:g.lokken(tuple(pruik),4.2,n=1500,breed=.120,golf=.115,scheiding=0,seed=sd,krulf=4.2)
    if knot:opgestoken(g,tuple(knot))
    if (muts or kap) and vrouw:opgestoken(g,tuple(np.array(haar) if haar!=(.03,.022,.018) or ras[2]<.5 else (.20,.13,.07)),speld=False,knot=False,vol=.035)
    if muts:mutsje(g,STOF(muts,vuil=.05,grof=.6),sd%4)
    if kap:kappie(g,STOF(kap,vuil=.1,grof=.6))
    if punt:puntmuts(g,STOF(punt,[q*1.5 for q in punt],7,(1.5,1),ruw=1.,grof=1.6),STOF([q*.55 for q in punt],grof=2.))
    if rond:rondmuts(g,STOF(rond,[q*1.4 for q in rond],7,(1.5,1),ruw=1.,grof=1.6))
    ST=stofvan(dekkl,dekpat)
    if dek in('hoed','hoog'):hoed(g,STOF(dekkl,ruw=1.,vuil=.2),dek)
    elif dek=='doek':hoofddoek(g,ST,sd%7)
    elif dek=='tulband':tulband(g,ST,wind=7,dik=.28,breed=.6,hoog=.14,los=1.6 if sd%2 else 0,seed=sd%9,kapje=STOF((.16,.05,.04)))
    elif dek=='kufi':kufi(g,ST)
    if lus:
        if mens.fase==0:g.ao(n=12)
        return g
    if mens.forceer:return g
    g.ao(n=12);g.schrijf();return g
mens.lus=False;mens.fase=0;mens.forceer=None
STA2={'jong25','oud25','oud25b'}                                      # stilstand uit dezelfde stofberekening als de pas
def oudtex(g,rimpel,naam,*a):
    if not rimpel:return huidtex(naam,*a)
    naam='r2_'+naam.split('_',1)[1];p=TEX+naam+'.jpg'
    if not os.path.exists(p):
        r=huidtex(naam,*a);from rimpel import rimpels;J=g.L.J;rimpels(g.V,np.array(J['eye.L'][0]),np.array(J['eye.R'][0]),p,kracht=rimpel)
    return 'mens/'+naam+'.jpg'
def machtR_(R):u,_,v=np.linalg.svd(R);return u@np.diag([1,1,np.sign(np.linalg.det(u@v))])@v
STAAN={'st1','st2','st3','st4','st5','st6','krotoa1','reede','secr','trek1','trek2','trek3','dien1','dien2','dien3','dien4','boer85','ank1','ank2','ank3','ank4','ank5','ank6'}   # kunnen ook stilstaan
# de beschrijvingen zelf komen uit volk.py
_t=open(VP).read();W=(.62,.59,.52);S_=lambda *v:np.array(v,F)
for _r in re.findall(r"^((?:W|WI|LIN2?|ZW|[A-Z]{1,4}\d?)\s*=\s*\([^\n]*\))\s*(?:#.*)?$",_t,re.M):
    try:exec(_r)
    except Exception:pass
_m=re.search(r"^LIN.*$",_t,re.M)
if _m:exec(_m.group(0))
kaal=rund=schaap=lambda *a,**k:None
_i=_t.index("KRO=dict(");_j=_t.index("}\n",_t.index("KL={",_i))+1;exec(_t[_i:_j])
exec(open('/tmp/claude-0/s/482401277063/scratchpad/kaap/mens/kleding.py').read())
K_('herder2kho','sta','i',1.0,khoi=True,haars='krul',kaross=dict(huid=(.125,.077,.045),kl=(.36,.265,.165),pat=VLEK((.46,.37,.25)),zoom=.240,wijd=.168,zij=-1,rand=(.42,1.05)),snoer=(.42,.20,.09),arm='khorust',schoen=None,yaw=-14)
K_('herder1kho','sta','k',1.02,khoi=True,haars='krul',rond=(.17,.105,.06),kaross=dict(huid=(.17,.112,.067),kl=(.13,.075,.042),pat=VLEK((.20,.12,.07)),zoom=.235,wijd=.168,zij=-1,rand=(-.10,.55),over=False),arm='khoneer',sandalen=(.13,.08,.045),schoen=None)
K_('herder3kho','sta','k',.96,khoi=True,haars='krul',kaross=dict(huid=(.105,.066,.040),kl=(.25,.18,.125),pat=VLEK((.40,.33,.25)),zoom=.245,wijd=.165,zij=1,rand=(.40,.95)),arm='khorand',sandalen=(.13,.08,.045),schoen=None,leeft=46)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time()
        if n[0]=='L':                                                # lopende versie: zestien fasen
            mens.naam=n[1:];mens.lus=True;G=[]
            for mens.fase in range(NF):G.append(KL[n[1:]]())
            mens.lus=False;mens.fase=0;st=None
            if n[1:] in STAAN:mens.forceer='sta';st=KL[n[1:]]();mens.forceer=None
            if n[1:] in STA2:mens.lus=True;mens.fase=NF;st=KL[n[1:]]();mens.lus=False;mens.fase=0
            schrijf_lus(G,G[0].lus['S'],sta=st)
        else:
            mens.naam=n
            try:KL[n]()
            except Exception:
                import traceback;traceback.print_exc();continue
        print(n,round(time.time()-t),'s',flush=True)

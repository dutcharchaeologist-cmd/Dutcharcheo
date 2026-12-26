# alle mensen en dieren van de film, uit een algemene bouwer.   FIJN=1.2 python volk.py naam naam ...
import sys,time,os
import figuur as Fm0
Fm0.FIJN=float(os.environ.get('FIJN','1'))
from figuur import *
import figuur as Fm
Fm.HUID.update({'f':(.60,.38,.25),'g':(.74,.53,.41),'h':(.47,.28,.17),'i':(.36,.20,.12),'j':(.70,.48,.36),'k':(.27,.145,.085),'l':(.52,.31,.18)})
S_=lambda *v:np.array(v,F)
POSE={
'sta':dict(T0=(0,0,.455),T1=(.004,0,.675),NK=(.006,0,.742),H=(.022,0,.838),bk=[((0,.047,.42),(.004,.056,.045))]*2,vt=[(.030,.056,.020)]*2),
'loop':dict(T0=(0,0,.450),T1=(.020,0,.668),NK=(.026,0,.735),H=(.044,0,.830),bk=[((0,.046,.42),(.105,.054,.050)),((0,.046,.42),(-.085,.054,.062))],vt=[(.135,.056,.022),(-.062,.056,.034)]),
'zit':dict(T0=(0,0,.335),T1=(.014,0,.550),NK=(.018,0,.617),H=(.036,0,.713),zit=1),
'buig':dict(T0=(0,0,.450),T1=(.085,0,.645),NK=(.112,0,.704),H=(.150,0,.790),bk=[((0,.047,.42),(.004,.056,.045))]*2,vt=[(.030,.056,.020)]*2),
'kniel':dict(T0=(-.065,0,.150),T1=(.010,0,.375),NK=(.018,0,.435),H=(.050,0,.527),kniel=1),
'kleermaker':dict(T0=(-.015,0,.115),T1=(.030,0,.315),NK=(.035,0,.375),H=(.066,0,.468),kleer=1)}
ARM={'neer':[((.012,-.150,-.115),(.040,-.142,-.245)),((.012,.150,-.115),(.040,.142,-.245))],
'voor':[((.030,-.150,-.110),(.110,-.050,-.175)),((.030,.150,-.110),(.108,.055,-.187))],
'schrijf':[((.085,-.150,-.150),(.190,-.070,-.170)),((.075,.150,-.150),(.180,.075,-.175))],
'draag':[((.060,-.150,-.120),(.165,-.085,-.115)),((.060,.150,-.120),(.165,.085,-.115))],
'wijs':[((.115,-.130,-.045),(.235,-.105,.010)),((.012,.150,-.115),(.040,.142,-.245))],
'staf':[((.070,-.160,-.100),(.165,-.150,-.010)),((.012,.150,-.115),(.040,.142,-.245))],
'hoog':[((.060,-.170,.030),(.090,-.150,.165)),((.060,.170,.030),(.090,.150,.165))],
'reik':[((.115,-.110,-.030),(.245,-.070,.020)),((.110,.110,-.040),(.240,.075,.005))],
'steun':[((.060,-.175,-.095),(.150,-.165,-.180)),((.030,.150,-.110),(.108,.055,-.187))],
'borst':[((.045,-.155,-.115),(.120,-.030,-.085)),((.045,.155,-.115),(.128,.028,-.105))]}
def mens(pose='sta',huid='a',lang=1.,arm='neer',haars='kort',haar=(.03,.022,.018),dek=None,dekkl=(.5,.1,.08),dekpat=None,baard=None,baardkl=(.05,.045,.04),boven=(.3,.3,.3),bovenpat=None,zoom=None,onder=(.1,.1,.14),onderpat=None,kous=None,rokl=None,rokkl=None,rokpat=None,jas=None,mantel=None,kraagw=None,schort=None,gordel=None,vest=None,das=None,schoen=(.05,.035,.025),voeten=1,buik=0.,kraag=True,yaw=0,pitch=0,lid=.0145,vrouw=False,lach=.6,kind=0.,hands=('open','open'),blik=(0.,0.)):
    # kind: 0 volwassen .. 1 klein kind (groter hoofd, smaller lijf)
    g=Fig();p=POSE[pose];kd=1-.16*kind;T0,T1,NK,H=[S_(*p[k]) for k in('T0','T1','NK','H')];br=(1-.10*(vrouw))*(1-.06*kind);hs=.96+.13*kind;H=H+S_(.004*kind,0,.012*kind)
    huidk=Fm.HUID[huid];sy=.096*br;S=lambda y:(T1[0],y*sy,T1[2]+.016)
    # benen
    if p.get('zit'):
        be=lambda P:U(.020,ell(P,(-.005,0,.315),(.105,.105*br+.004,.075)),*[U(.018,cap(P,(.0,y*.050,.310),(.205,y*.066,.300),.060,.046),cap(P,(.205,y*.066,.298),(.215,y*.066,.050),.044,.034)) for y in(-1,1)]);vt=[(.245,y*.066,.020) for y in(-1,1)];bb=((-.14,-.17,-.005),(.31,.17,.42))
    elif p.get('kniel'):
        be=lambda P:U(.020,ell(P,(-.075,0,.135),(.095,.110,.085)),*[U(.016,cap(P,(-.05,y*.05,.125),(.150,y*.075,.052),.060,.048),cap(P,(.150,y*.075,.046),(-.130,y*.058,.036),.043,.030)) for y in(-1,1)]);vt=[(-.165,y*.055,.026) for y in(-1,1)];bb=((-.24,-.17,-.005),(.23,.17,.26))
    elif p.get('kleer'):
        be=lambda P:U(.022,ell(P,(-.02,0,.085),(.105,.115,.080)),*[U(.018,cap(P,(0,y*.05,.085),(.155,y*.182,.072),.060,.047),cap(P,(.155,y*.182,.070),(.205,-y*.020,.042),.044,.031)) for y in(-1,1)]);vt=[(.225,-y*.052,.030) for y in(-1,1)];bb=((-.16,-.26,-.005),(.28,.26,.20))
    else:
        B=p['bk'];be=lambda P:U(.020,ell(P,T0-S_(0,0,.015),(.080+buik*.4,.095*br+.004,.070)),*[cap(P,S_(*B[i][0])*S_(1,y,1),S_(*B[i][1])*S_(1,y,1),.055,.037) for i,y in enumerate((-1,1))]);vt=[tuple(S_(*p['vt'][i])*S_(1,y,1)) for i,y in enumerate((-1,1))];bb=((-.17,-.15,-.005),(.19,.15,.53))
    if rokl is None or not (pose in('sta','loop','buig')):
        if kous:                                                    # kniebroek met kousen
            zk=.215 if not p.get('zit') else None
            if zk:g.deel('broek',onder,lambda P:smax(be(P)-.010-.004*np.sin(np.arctan2(P[:,1],P[:,0])*9),zk-P[:,2],.010)+plooi(P,.0018,80),(bb[0][0]-.02,bb[0][1]-.02,zk-.02),(bb[1][0]+.02,bb[1][1]+.02,bb[1][2]),.0050,4200,.8,onderpat);g.deel('kous',kous,lambda P:smax(be(P)+.007,P[:,2]-zk-.012,.006),bb[0],(bb[1][0],bb[1][1],zk+.03),.0046,2200,.75)
            else:g.deel('broek',onder,lambda P:be(P)+plooi(P,.0016,80),*bb,.0050,4600,.8,onderpat)
        else:g.deel('broek',onder,lambda P:be(P)+plooi(P,.0016,80),*bb,.0050,4600,.8,onderpat)
    if rokl is not None:
        rk=rokkl or onder
        if pose in('sta','loop','buig'):
            z0,r0=rokl;g.deel('rok',rk,lambda P:rok(P,(.006,0),(T0[0],0),z0,.50,r0,.094*br,1.25,11,.012,(.94,1.))+plooi(P,.0014),(-r0-.03,-r0-.03,z0-.02),(r0+.04,r0+.03,.53),.0052,6400,.8,rokpat)
            if z0>.05:g.deel('been',kous or huidk,lambda P:np.minimum(*[cap(P,(0,y*.045,z0+.03),(vt[i][0]-.026,y*.048,.045),.034,.024) for i,y in enumerate((-1,1))]),(-.14,-.10,.0),(.15,.10,z0+.06),.0046,1600,.55)
        elif p.get('zit'):g.deel('rok',rk,lambda P:smax(U(.045,ell(P,(-.01,0,.32),(.125,.135,.085)),cap(P,(.02,0,.315),(.205,0,.300),.110,.105),rok(P,(.215,0),(.200,0),rokl[0],.33,.150,.120,1.,10,.010)),rokl[0]-P[:,2],.01)+plooi(P,.0016),(-.16,-.18,rokl[0]-.02),(.40,.18,.44),.0056,6400,.8,rokpat)
        else:g.deel('rok',rk,lambda P:U(.05,ell(P,(-.03,0,.085),(.175,.170,.090)),ell(P,(.06,0,.055),(.150,.165,.058)))+plooi(P,.0022),(-.24,-.21,-.01),(.25,.21,.20),.0056,6000,.8,rokpat)
    if voeten:
        for i,f in enumerate(vt):g.deel('schoen' if schoen else 'voet',schoen or huidk,lambda P,f=f:smax(ell(P,S_(f[0]+.002,f[1],f[2]),(.060,.029,.030 if schoen else .024)),-P[:,2]+.001,.004),S_(*f)-S_(.075,.045,f[2]+.004),S_(*f)+S_(.075,.045,.050),.0040,900,.35 if schoen else .55)
    # romp
    romp=lambda P:U(.024,cap(P,T0,T1,.092*br*kd+buik,.084*br*kd+buik*.5),cap(P,S(-1),S(1),.046*kd))+plooi(P,.0016)
    lo,hi=np.minimum(T0,T1)-S_(.15+buik,.17,.09),np.maximum(T0,T1)+S_(.16+buik,.17,.11)
    zm=zoom if zoom is not None else (.418 if pose in('sta','loop','buig') and rokl is None else None);los=bool(jas or vest or mantel)
    if zm and not los:g.deel('boven',boven,lambda P:smax(smin(romp(P)-.004,rok(P,(T0[0],0),(T0[0],0),zm,.56,.112*br+buik,.100*br+buik,1.,7,.005),.012),zm+.004*np.sin(P[:,1]*38)-P[:,2],.006),S_(lo[0],lo[1],zm-.03),hi,.0048,5600,.8,bovenpat)
    else:g.deel('boven',boven,lambda P:romp(P)+(.003 if los else 0),lo,hi,.0048,5200,.8,bovenpat)
    if kraag and not kraagw:g.deel('kraag',tuple(np.array(boven)*.85),lambda P:smax(np.abs(nl((P-NK-S_(0,0,-.012)),axis=1)-.051*kd)-.0052,np.abs(P[:,2]-NK[2]+.010+.10*(P[:,0]-NK[0]))-.011,.004),NK-.075,NK+.075,.0036,1400,.8)
    if kraagw:                                                       # platte witte kraag, zeventiende eeuw
        of=.019 if jas else .0095;kr=kraagw[1]
        g.deel('kraag',kraagw[0],lambda P:(lambda ro:smax(smax(smax(romp(P)-of-.0012*np.sin(np.arctan2(P[:,1],P[:,0]-NK[0])*22),-(romp(P)-of+.0075),.003),ro-kr,.004),smax(NK[2]-.150-P[:,2],.0035-np.abs(P[:,1])-np.clip(NK[0]+.03-P[:,0],0,1)*4,.002),.003))(np.sqrt((P[:,0]-NK[0]-.012)**2+(P[:,1]*.80)**2+((P[:,2]-NK[2]+.05)*.35)**2)),NK-S_(.17,.19,.17),NK+S_(.20,.19,.03),.0040,3800,.82)
    if vest:g.deel('vest',vest[0],lambda P:smax(smax(romp(P)-.0078,-(romp(P)+.004),.003),smax(P[:,0]-(T1[0]+.040+np.abs(P[:,1])*.55),np.abs(P[:,1])-.106*br,.006),.004),lo,hi,.0042,4400,.72,vest[1] if len(vest)>1 else None)
    if das:g.deel('das',das,lambda P:U(.004,ell(P,NK+S_(.050,0,-.030),(.011,.013,.012)),cap(P,NK+S_(.058,0,-.045),NK+S_(.092+buik,0,-.170),.0085,.0145)),NK+S_(.0,-.05,-.21),NK+S_(.14+buik,.05,.01),.0034,800,.6)
    if jas:
        zj=jas[1];wd=jas[3] if len(jas)>3 else .122
        lj=lambda P:smin(romp(P)-.0085,rok(P,(T0[0],0),(T0[0],0),zj,.52,wd*br+buik,.108*br+buik,1.,8,.005),.012)
        g.deel('jas',jas[0],lambda P:smax(smax(lj(P)-.004,-(romp(P)+.004),.003),smax(P[:,0]-(T1[0]+(jas[4] if len(jas)>4 else .030)+np.abs(P[:,1])*.75),P[:,2]-NK[2]+.007,.006),.004),S_(lo[0]-.05,lo[1]-.04,zj-.02),S_(hi[0]+.03,hi[1]+.03,NK[2]+.03),.0048,6800,.76,jas[2] if len(jas)>2 else None)
    if schort:g.deel('schort',schort[0],lambda P:smax(smax((rok(P,(.006,0),(T0[0],0),rokl[0] if rokl else .2,.50,(rokl[1] if rokl else .12),.094*br,1.25,11,.012,(.94,1.)) if rokl else romp(P))-.0065,np.abs(P[:,1])-.085-.12*np.clip(.5-P[:,2],0,1),.006),smax(-(P[:,0]-.0),(schort[1])-P[:,2],.004),.004),(-.02,-.22,schort[1]-.02),(.32,.22,.55),.0046,3200,.85)
    if gordel:zg=T0[2]+.030;g.deel('gordel',gordel,lambda P:smax(romp(P)-.0125,np.abs(P[:,2]-zg)-.016,.006)+.0012*np.sin(P[:,2]*430+P[:,1]*30),T0-S_(.14+buik,.14,.05),T0+S_(.15+buik,.14,.09),.0040,2200,.75)
    AR=ARM[arm] if isinstance(arm,str) else arm;mk=jas[0] if jas else boven;mp=(jas[2] if len(jas)>2 else None) if jas else bovenpat
    if isinstance(arm,str):AR=[tuple(S_(T1[0]+q[0]*kd,q[1]*br,T1[2]+q[2]*kd) for q in a) for a in AR]
    for y,(e,h),hsrt in zip((-1,1),AR,hands):
        s0=S(y);g.groep('armR' if y<0 else 'armL',s0);g.deel('mouw',mk,lambda P,s0=s0,e=e,h=h:mouw(P,s0,e,h,(.046*kd,.038*kd,.032*kd)),np.minimum(np.minimum(s0,e),h)-.075,np.maximum(np.maximum(s0,e),h)+.075,.0046,2400,.8,mp)
        d=S_(*h)-S_(*e);d/=nl(d);up=(0,y*-1.,.2) if arm=='neer' else (0,0,1)
        if arm=='neer':d=d+S_(.12,0,-.05)
        hand(g,tuple(S_(*h)+d*.022),tuple(d),huid,up,hsrt,.90*kd)
    if mantel:                                                       # omslag van huiden of een lange mantel, open aan de voorkant
        g.groep('lijf');mkl,zl,rl,opn=mantel[:4];mp2=mantel[4] if len(mantel)>4 else None
        ml=lambda P:U(.030,rok(P,(T0[0]-.012,0),(T1[0]-.004,0),zl,T1[2]+.035,rl,.128*br,1.1,9,.010,(.92,1.10)),cap(P,S(-1),S(1),.066*kd),*[cap(P,S(y),AR[0 if y<0 else 1][0],.060*kd,.054*kd) for y in(-1,1)])
        g.deel('mantel',mkl,lambda P:smax(smax(ml(P),-(ml(P)+.011),.004),smax(P[:,0]-(T1[0]+opn-.020)-np.abs(P[:,1])*opn*3.0,P[:,2]-NK[2]+.012,.008),.005),(-rl-.05,-rl-.09,zl-.02),(rl+.06,rl+.09,NK[2]+.03),.0050,8200,.84,mp2)
    g.groep('hoofd',NK);n0=len(g.d);hoofd(g,H,yaw,pitch,0,huid,dek,dekkl,haar=haar,haars=haars,baard=baard,baardkl=baardkl,s=hs,nek=NK,lid=lid,vrouw=vrouw or kind>.3,lach=lach,blik=blik)
    if dekpat:
        for q in g.d[n0:]:
            if q['naam']==dek:q['pat']=dekpat
    g.schaal=lang;return g
# ---------- dieren
def rund(kl=(.30,.14,.07),k2=(.62,.55,.44),hoorn=(.55,.47,.33),kop=0.,graas=0.,lang=1.):
    g=Fig();rg=np.random.default_rng(int(kl[0]*999))
    def lijf(P):
        d=U(.05,ell(P,(-.02,0,.42),(.30,.120,.135)),ell(P,(.17,0,.47),(.125,.095,.125)),ell(P,(-.24,0,.44),(.110,.108,.115)),ell(P,(.10,0,.555),(.090,.050,.055)))
        for x,y,v in((.19,.068,.02),(.19,-.068,-.03),(-.235,.070,-.02),(-.235,-.070,.03)):d=smin(d,U(.015,cap(P,(x,y,.36),(x+v*.4,y,.19),.046,.027),cap(P,(x+v*.4,y,.19),(x+v,y,.035),.026,.023)),.030)
        return d+.0016*np.sin(P[:,0]*60+np.sin(P[:,2]*44)*2)
    g.deel('lijf_',kl,lijf,(-.40,-.17,.0),(.33,.17,.66),.0062,8200,.75,(4,(5.2,1.0,0.),k2));g.deel('hoef',(.05,.04,.03),lambda P:np.minimum.reduce([cap(P,(x+v,y,.040),(x+v+.008,y,.012),.026,.029) for x,y,v in((.19,.068,.02),(.19,-.068,-.03),(-.235,.070,-.02),(-.235,-.070,.03))]),(-.32,-.12,-.02),(.27,.12,.08),.005,1200,.4)
    g.deel('staart',kl,lambda P:U(.01,cap(P,(-.335,0,.50),(-.385,.01,.36),.014,.010),cap(P,(-.385,.01,.36),(-.372,.012,.20),.010,.008),ell(P,(-.370,.012,.165),(.020,.020,.050))),(-.42,-.04,.09),(-.29,.05,.55),.0048,900,.8)
    N=(.265,0,.545);g.groep('hoofd',N);a=math.radians(-52*graas+10);Hh=S_(.40-.02*graas,0,.60-.36*graas);R=draai(kop,18+58*graas,0);L=lambda f:(lambda P:f((P-Hh)@R))
    g.deel('nek',kl,lambda P:cap(P,N,tuple(Hh+R@S_(-.075,0,-.005)),.078,.052),np.minimum(N,Hh)-.12,np.maximum(N,Hh)+.12,.0060,1800,.75,(4,(5.2,1.0,0.),k2))
    def kopf(q):
        d=U(.030,ell(q,(-.035,0,.010),(.062,.050,.055)),cap(q,(.0,0,.0),(.105,0,-.028),.040,.030),ell(q,(.112,0,-.032),(.028,.032,.026)))
        for y in(-1,1):d=smin(d,ell(q,(-.070,y*.078,.010),(.015,.034,.0095)),.010);d=smax(d,-ell(q,(.137,y*.013,-.026),(.007,.006,.006)),.003)
        return d
    g.deel('kop',kl,L(kopf),Hh-.19,Hh+.19,.0050,3600,.7,(4,(6.5,1.0,2.),k2));g.deel('snuit',(.10,.065,.055),L(lambda q:ell(q,(.128,0,-.034),(.018,.027,.020))),Hh-.19,Hh+.19,.0045,400,.35,None,0.)
    for y in(-1,1):g.deel('oogr',(.012,.008,.006),L(lambda q,y=y:ell(q,(.012,y*.0425,.018),(.0085,.0050,.0075))),Hh-.12,Hh+.12,.0022,200,.12,None,0.);g.deel('hoorn',hoorn,L(lambda q,y=y:U(.008,cap(q,(-.050,y*.030,.050),(-.045,y*.110,.075),.0150,.0125),cap(q,(-.045,y*.110,.075),(-.015,y*.170,.130),.0125,.0085),cap(q,(-.015,y*.170,.130),(.005,y*.180,.205),.0085,.0035))),Hh-.26,Hh+.30,.0042,1000,.35,None,.15)
    g.schaal=lang;return g
def schaap(kl=(.52,.45,.34),k2=(.30,.17,.09),graas=0.,lang=1.):
    g=Fig()
    def lijf(P):
        d=U(.035,ell(P,(-.01,0,.235),(.165,.088,.090)),ell(P,(-.165,0,.215),(.050,.066,.070)))+.0058*np.sin(P[:,0]*88)*np.sin(P[:,1]*88)*np.sin(P[:,2]*88+1)
        for x,y in((.105,.045),(.105,-.045),(-.115,.047),(-.115,-.047)):d=smin(d,cap(P,(x,y,.17),(x+.004,y,.022),.021,.0125),.014)
        return d
    g.deel('lijf_',kl,lijf,(-.24,-.12,-.01),(.19,.12,.35),.0052,5200,.92,(4,(7.,1.,1.),k2));N=(.135,0,.290);g.groep('hoofd',N);Hh=S_(.205,0,.345-.24*graas);R=draai(0,22+50*graas,0);L=lambda f:(lambda P:f((P-Hh)@R))
    g.deel('nek',kl,lambda P:cap(P,N,tuple(Hh+R@S_(-.030,0,-.004)),.048,.032),np.minimum(N,Hh)-.08,np.maximum(N,Hh)+.08,.0052,1000,.9)
    g.deel('kop',k2,L(lambda q:np.minimum(U(.016,ell(q,(-.010,0,.004),(.036,.027,.029)),cap(q,(.0,0,.0),(.058,0,-.016),.023,.015)),np.minimum(*[cap(q,(-.022,y*.024,.008),(-.030,y*.068,-.014),.008,.012) for y in(-1,1)]))),Hh-.10,Hh+.10,.0034,1600,.75)
    for y in(-1,1):g.deel('oogr',(.012,.008,.006),L(lambda q,y=y:ell(q,(.006,y*.0230,.008),(.0050,.0030,.0045))),Hh-.06,Hh+.06,.0016,120,.12,None,0.)
    g.schaal=lang;return g
W=(.56,.52,.43);ZW=(.028,.026,.028);LIN=(.44,.37,.26);LIN2=(.33,.26,.17);WI=(.80,.80,.80)
def kaal(f):                                   # ongeverfd houten poppetje: alles een kleur, geen slijtage, een stuk
    g=f()
    for d in g.d:
        if d['naam'] in('oogwit','iris','pupil','glim','mond','wenkbrauw'):d['kleur']=(.30,.30,.30)
        else:d['kleur']=WI
        d['pat']=None;d['slijt']=0;d['g']='lijf'
        d['n']=max(60,int(d['n']*(.055 if d['naam'] not in('hoofd','hand') else .075)))
    g.d=[d for d in g.d if d['naam'] not in('glim','pupil','lippen','mond','ooglid','oogwit')]
    return g
KRO=dict(vrouw=True,huid='l',haars='krul',boven=(.115,.17,.24),onder=(.115,.17,.24),rokl=(.055,.185),schort=(W,.10),kraagw=((.60,.57,.50),.108),lid=.0155)
KL={
# 1652: aan boord en in het fort
'klerk':lambda:mens('zit','g',haars='lok',haar=(.17,.095,.045),boven=(.15,.085,.05),onder=(.10,.065,.045),kraagw=((.62,.59,.52),.118),arm='schrijf',hands=('wijs','open'),pitch=30,yaw=-6,lid=.0100),
'riebeeck':lambda:mens('sta','g',1.0,haars='lok',haar=(.10,.060,.035),baard='snor',baardkl=(.10,.060,.035),boven=ZW,onder=ZW,kous=(.05,.05,.055),jas=(ZW,.17,None,.150,.06),kraagw=((.66,.63,.57),.128),arm='staf',hands=('vuist','open'),schoen=(.02,.018,.018)),
'heer1':lambda:mens('sta','j',1.02,haars='lok',haar=(.24,.15,.075),dek='hoed',dekkl=(.035,.030,.028),baard='kort',baardkl=(.20,.12,.06),boven=(.20,.075,.05),onder=(.12,.05,.035),kous=(.42,.38,.30),kraagw=((.62,.59,.52),.120),arm='voor'),
'heer2':lambda:mens('sta','g',.98,haars='kort',haar=(.07,.045,.03),dek='hoed',dekkl=(.12,.085,.05),boven=(.10,.13,.16),onder=(.09,.075,.06),kous=(.36,.33,.27),gordel=(.10,.055,.03),kraagw=((.60,.57,.50),.110),arm='neer'),
'herder1':lambda:mens('loop','k',1.02,haars='krul',mantel=((.21,.115,.060),.20,.185,.045,(4,(6.,1.,3.),(.42,.29,.17))),boven=(.18,.095,.055),onder=(.24,.15,.085),arm='staf',hands=('vuist','open'),schoen=(.12,.07,.04),gordel=(.50,.44,.32),kraag=False),
'herder2':lambda:mens('sta','i',1.0,haars='krul',mantel=((.16,.10,.065),.17,.185,.050,(4,(5.,1.,1.),(.33,.21,.12))),boven=(.20,.11,.065),onder=(.22,.135,.08),arm='voor',schoen=(.12,.07,.04),gordel=(.46,.40,.30),kraag=False,yaw=-14),
'herderin':lambda:mens('loop','d',.95,vrouw=True,dek='doek',dekkl=(.28,.16,.085),haars='krul',mantel=((.25,.145,.080),.13,.190,.030,(4,(7.,1.,5.),(.44,.31,.19))),boven=(.22,.12,.07),onder=(.26,.16,.09),rokl=(.17,.135),arm='draag',schoen=(.12,.07,.04),gordel=(.52,.46,.33),kraag=False),
'herderkind':lambda:mens('loop','k',.62,kind=1.,haars='krul',mantel=((.27,.16,.09),.24,.170,.045),boven=(.22,.12,.07),onder=(.24,.15,.09),schoen=None,kraag=False),
'krotoa1':lambda:mens('sta',lang=.66,kind=.9,arm='draag',yaw=0,**KRO),
'krotoa1o':lambda:mens('sta',lang=.66,kind=.9,arm='voor',yaw=0,pitch=-4,**KRO),
'krotoa2':lambda:mens('sta',lang=.94,arm='voor',**KRO),
# 1658: de kinderen van het eerste slavenschip, de school, en de 630 houten poppen
'ank1':lambda:mens('loop','k',.70,kind=.8,haars='krul',boven=LIN,onder=LIN2,rokl=(.20,.120),kraag=False,schoen=None,arm='voor',pitch=16,lid=.0130),
'ank2':lambda:mens('loop','d',.62,kind=1.,haars='krul',boven=LIN2,onder=LIN2,kraag=False,schoen=None,arm='neer',pitch=10,yaw=-8,lid=.0140),
'ank3':lambda:mens('loop','i',.78,kind=.6,vrouw=True,dek='doek',dekkl=(.36,.24,.13),boven=LIN2,onder=LIN,rokl=(.12,.150),kraag=False,schoen=None,arm='borst',pitch=18,lid=.0125),
'ank4':lambda:mens('loop','k',.58,kind=1.,haars='krul',boven=LIN,onder=LIN,rokl=(.24,.115),kraag=False,schoen=None,arm='voor',yaw=10,pitch=6,lid=.0150),
'ank5':lambda:mens('loop','d',.97,haars='krul',boven=LIN2,onder=LIN2,kraag=False,schoen=None,arm='neer',pitch=20,lid=.0125),
'ank6':lambda:mens('loop','k',.93,vrouw=True,dek='doek',dekkl=(.44,.38,.28),boven=LIN,onder=LIN2,rokl=(.09,.165),kraag=False,schoen=None,arm='draag',pitch=16,lid=.0125),
'leer1':lambda:mens('zit','k',.72,kind=.8,haars='krul',boven=LIN,onder=LIN2,kraag=False,schoen=None,arm='schrijf',pitch=6,lid=.0150),
'leer2':lambda:mens('zit','d',.68,kind=.9,vrouw=True,dek='doek',dekkl=(.38,.27,.15),boven=LIN2,onder=LIN2,rokl=(.12,.15),kraag=False,schoen=None,arm='schrijf',pitch=10,yaw=8,lid=.0145),
'leer3':lambda:mens('zit','i',.76,kind=.6,haars='krul',boven=(.34,.27,.18),onder=LIN2,kraag=False,schoen=None,arm='schrijf',pitch=4,yaw=-10,lid=.0150),
'meester58':lambda:mens('sta','g',1.0,haars='lok',haar=(.20,.12,.06),baard='kort',baardkl=(.18,.11,.055),boven=ZW,onder=ZW,kous=(.05,.05,.055),jas=(ZW,.30,None,.135,.05),kraagw=((.62,.59,.53),.115),arm='draag',pitch=8),
'reede':lambda:mens('loop','j',1.02,haars='lok',haar=(.34,.27,.18),dek=None,boven=(.44,.36,.24),onder=(.16,.055,.035),kous=(.55,.52,.45),jas=((.26,.070,.045),.20,None,.150,.045),kraagw=((.64,.61,.55),.075),arm='wijs',schoen=(.02,.018,.018),buik=.022),
'secr':lambda:mens('loop','g',.98,haars='lok',haar=(.10,.065,.04),boven=(.12,.12,.13),onder=(.10,.10,.11),kous=(.34,.32,.28),jas=((.13,.14,.16),.24,None,.138,.04),kraagw=((.62,.59,.53),.070),arm='schrijf',pitch=24,lid=.0120),
'boer85':lambda:mens('sta','g',1.03,haars='lok',haar=(.28,.18,.09),dek='hoed',dekkl=(.13,.09,.055),baard='kort',baardkl=(.24,.15,.08),boven=(.33,.24,.14),onder=(.17,.12,.075),kous=(.40,.36,.28),gordel=(.10,.055,.03),arm='wijs'),
'kh85':lambda:mens('sta','k',1.0,haars='krul',mantel=((.20,.115,.065),.22,.180,.050,(4,(6.,1.,2.),(.38,.26,.15))),boven=(.40,.33,.23),onder=(.23,.15,.09),arm='reik',schoen=(.12,.07,.04),kraag=False),
'kd1':lambda:mens('sta','g',.60,kind=1.,vrouw=True,haars='lang',haar=(.45,.32,.16),boven=(.40,.13,.09),onder=(.40,.13,.09),rokl=(.09,.165),schort=(W,.14),arm='voor',lid=.0155),
'kd2':lambda:mens('sta','j',.64,kind=.9,haars='lok',haar=(.22,.13,.06),boven=(.14,.20,.28),onder=(.20,.15,.10),kous=(.42,.38,.30),arm='reik',lid=.0155),
'lo1':lambda:mens('sta','f',.62,kind=1.,vrouw=True,haars='lok',haar=(.12,.075,.04),boven=LIN,onder=(.24,.30,.32),rokl=(.13,.150),kraag=False,schoen=None,arm='reik',lid=.0155),
'lo2':lambda:mens('loop','k',.58,kind=1.,haars='krul',boven=LIN,onder=(.30,.21,.12),kraag=False,schoen=None,arm='hoog',lid=.0155),
'lo3':lambda:mens('kleermaker','a',.86,kind=.9,haars='krul',boven=(.36,.27,.16),onder=LIN2,kraag=False,schoen=None,arm='schrijf',pitch=20),
'lo4':lambda:mens('kniel','g',.84,kind=1.,vrouw=True,haars='lok',haar=(.34,.23,.12),boven=LIN,onder=(.34,.17,.11),rokl=(.1,.1),kraag=False,schoen=None,arm='reik',pitch=22),
'lo5':lambda:mens('loop','d',.66,kind=.8,vrouw=True,dek='doek',dekkl=(.42,.12,.08),dekpat=ruit((.56,.50,.38),28),boven=LIN2,onder=(.20,.26,.20),rokl=(.12,.145),kraag=False,schoen=None,arm='voor',lid=.0155),
'pop1':lambda:kaal(lambda:mens('sta','a',1.0,haars='krul',boven=WI,onder=WI,kraag=False,schoen=None,arm='neer')),
'pop2':lambda:kaal(lambda:mens('sta','a',.94,vrouw=True,dek='doek',dekkl=WI,boven=WI,onder=WI,rokl=(.05,.165),kraag=False,schoen=None,arm='voor')),
'pop3':lambda:kaal(lambda:mens('sta','a',.64,kind=1.,haars='krul',boven=WI,onder=WI,kraag=False,schoen=None,arm='neer')),
'pop4':lambda:kaal(lambda:mens('sta','a',.98,baard='kort',haars='kort',dek='doek',dekkl=WI,boven=WI,onder=WI,rokl=(.10,.140),kraag=False,schoen=None,arm='borst')),
'pop5':lambda:kaal(lambda:mens('loop','a',.96,haars='krul',boven=WI,onder=WI,kraag=False,schoen=None,arm='draag')),
'pop6':lambda:kaal(lambda:mens('sta','a',.70,kind=.8,vrouw=True,haars='lok',boven=WI,onder=WI,rokl=(.09,.150),kraag=False,schoen=None,arm='voor')),
# 1825: de veiling, en de keuken
'oud25':lambda:mens('buig','d',.90,vrouw=True,haars='krul',haar=(.66,.63,.57),boven=(.34,.29,.23),onder=(.23,.21,.24),rokl=(.05,.165),gordel=(.30,.24,.17),kraag=False,arm='steun',hands=('vuist','open'),pitch=6,lid=.0130,lach=-.2),
'oud25b':lambda:mens('buig','d',.90,vrouw=True,haars='krul',haar=(.66,.63,.57),boven=(.34,.29,.23),onder=(.23,.21,.24),rokl=(.05,.165),gordel=(.30,.24,.17),kraag=False,arm='reik',pitch=-6,lid=.0145,lach=-.6),
'jong25':lambda:mens('sta','k',.80,kind=.45,haars='krul',boven=LIN,onder=(.19,.17,.16),kraag=False,schoen=None,arm='neer',pitch=8,lid=.0150,lach=-.2),
'jong25w':lambda:mens('kniel','k',.80,kind=.45,haars='krul',boven=LIN,onder=(.19,.17,.16),kraag=False,schoen=None,arm='reik',pitch=-8,lid=.0155,lach=-.8),
'afslag':lambda:mens('sta','g',1.02,haars='lok',haar=(.22,.14,.07),boven=(.60,.57,.50),onder=(.33,.30,.24),jas=((.055,.085,.070),.20,None,.128,.045),das=(.62,.60,.54),arm='hoog',hands=('vuist','open'),schoen=(.02,.018,.018),buik=.020),
'bied1':lambda:mens('sta','j',1.02,haars='lok',haar=(.12,.075,.04),dek='hoog',dekkl=(.030,.028,.030),boven=(.52,.46,.34),onder=(.40,.36,.28),jas=((.050,.070,.115),.19,None,.128,.040),das=(.60,.58,.52),arm='voor',schoen=(.02,.018,.018)),
'bied2':lambda:mens('sta','g',.99,haars='kort',haar=(.30,.21,.11),dek='hoog',dekkl=(.17,.13,.09),baard='kort',baardkl=(.28,.19,.10),boven=(.44,.30,.14),onder=(.13,.11,.10),jas=((.20,.115,.060),.21,None,.126,.040),das=(.30,.07,.05),arm='wijs',schoen=(.02,.018,.018)),
'bied3':lambda:mens('sta','g',1.04,haars='lok',haar=(.36,.26,.14),dek='hoed',dekkl=(.46,.36,.20),baard='half',baardkl=(.34,.24,.13),boven=(.42,.37,.28),onder=(.24,.17,.10),jas=((.28,.20,.12),.24,None,.130,.045),arm='borst',schoen=(.10,.06,.035)),
'bied4':lambda:mens('sta','j',.97,haars='kort',haar=(.42,.40,.36),dek='hoog',dekkl=(.045,.042,.045),boven=(.55,.52,.45),onder=(.09,.09,.10),jas=((.045,.043,.048),.17,None,.128,.036),das=(.62,.60,.55),arm='neer',schoen=(.02,.018,.018),buik=.030),
'bied5':lambda:mens('sta','g',.95,vrouw=True,haars='lang',haar=(.20,.12,.06),dek='kappie',dekkl=(.52,.49,.42),boven=(.30,.09,.08),onder=(.30,.09,.08),rokl=(.02,.185),arm='voor'),
'teenstra':lambda:mens('sta','g',1.0,haars='lok',haar=(.33,.22,.11),boven=(.50,.45,.35),onder=(.30,.26,.20),jas=((.13,.16,.10),.20,None,.128,.040),das=(.62,.60,.54),arm='schrijf',hands=('wijs','open'),pitch=26,lid=.0115,schoen=(.03,.022,.018)),
'kok25':lambda:mens('sta','i',.96,vrouw=True,dek='doek',dekkl=(.46,.13,.08),dekpat=ruit((.60,.55,.42),28),boven=(.40,.34,.26),onder=(.16,.19,.24),rokl=(.05,.175),schort=(W,.12),kraag=False,arm='reik',pitch=14,lid=.0125),
'kind25':lambda:mens('zit','k',.66,kind=.9,haars='krul',boven=LIN,onder=LIN2,kraag=False,schoen=None,arm='schrijf',pitch=10,lid=.0150),
'kind25b':lambda:mens('zit','g',.64,kind=.9,vrouw=True,haars='lang',haar=(.50,.37,.20),boven=(.22,.27,.33),onder=(.22,.27,.33),rokl=(.12,.15),kraag=False,arm='schrijf',pitch=8,yaw=10,lid=.0150),
# de trek naar het noorden
'trek1':lambda:mens('loop','g',1.04,haars='lok',haar=(.30,.20,.10),dek='hoed',dekkl=(.40,.31,.18),baard='lang',baardkl=(.28,.18,.09),boven=(.34,.27,.18),onder=(.20,.15,.10),jas=((.23,.15,.085),.33,None,.122,.040),arm='staf',hands=('vuist','open'),schoen=(.12,.07,.04)),
'trek2':lambda:mens('loop','j',.95,vrouw=True,haars='lang',haar=(.24,.15,.08),dek='kappie',dekkl=(.56,.53,.46),boven=(.20,.24,.32),onder=(.20,.24,.32),rokl=(.03,.180),schort=(W,.10),arm='draag'),
'trek3':lambda:mens('loop','g',.62,kind=1.,haars='lang',haar=(.52,.38,.20),dek='hoed',dekkl=(.44,.34,.20),boven=(.36,.30,.20),onder=(.18,.14,.10),arm='voor',schoen=(.12,.07,.04)),
'dien1':lambda:mens('loop','k',1.0,haars='krul',dek='hoed',dekkl=(.30,.23,.14),boven=(.40,.34,.24),onder=(.22,.18,.13),vest=((.18,.10,.06),),arm='staf',hands=('vuist','open'),kraag=False,schoen=None),
'dien2':lambda:mens('loop','d',.95,vrouw=True,dek='doek',dekkl=(.42,.12,.08),boven=(.36,.30,.22),onder=(.24,.17,.12),rokl=(.07,.170),gordel=(.46,.40,.28),kraag=False,schoen=None,arm='draag',pitch=12),
'dien3':lambda:mens('loop','i',.98,haars='krul',boven=(.33,.26,.17),onder=(.18,.15,.12),kraag=False,schoen=None,arm='draag',pitch=14,gordel=(.14,.08,.045)),
'dien4':lambda:mens('loop','k',.60,kind=1.,haars='krul',boven=LIN,onder=LIN2,kraag=False,schoen=None,arm='neer',pitch=4),
# de school van Tuan Guru en Abu Bakr Effendi
'guru':lambda:mens('kleermaker','f',1.0,haars='kort',haar=(.05,.04,.035),dek='tulband',dekkl=(.62,.59,.51),baard='half',baardkl=(.32,.29,.26),boven=(.50,.46,.37),onder=(.36,.31,.24),mantel=((.17,.20,.16),.02,.190,.050),kraag=False,schoen=None,arm='schrijf',hands=('wijs','open'),pitch=22,lid=.0120),
'gurus':lambda:mens('sta','f',1.0,haars='kort',haar=(.05,.04,.035),dek='tulband',dekkl=(.62,.59,.51),baard='half',baardkl=(.32,.29,.26),boven=(.50,.46,.37),onder=(.36,.31,.24),rokl=(.06,.165),mantel=((.17,.20,.16),.10,.175,.050),kraag=False,arm='draag',pitch=6,lid=.0145,schoen=(.10,.06,.035)),
'effendi':lambda:mens('sta','j',1.03,haars='kort',haar=(.06,.045,.035),dek='tulband',dekkl=(.66,.64,.58),baard='lang',baardkl=(.085,.060,.045),boven=(.52,.47,.36),onder=(.30,.26,.20),rokl=(.05,.170),mantel=((.15,.055,.045),.07,.182,.055),kraag=False,arm='draag',pitch=4,lid=.0150,schoen=(.05,.035,.025)),
'effendiz':lambda:mens('kleermaker','j',1.03,haars='kort',haar=(.06,.045,.035),dek='tulband',dekkl=(.66,.64,.58),baard='lang',baardkl=(.085,.060,.045),boven=(.52,.47,.36),onder=(.30,.26,.20),mantel=((.15,.055,.045),.02,.195,.055),kraag=False,schoen=None,arm='schrijf',hands=('wijs','open'),pitch=16,yaw=8,lid=.0125),
'ml1':lambda:mens('sta','f',.98,haars='kort',haar=(.03,.024,.02),dek='kufi',dekkl=(.58,.54,.45),baard='kort',baardkl=(.05,.04,.035),boven=(.26,.32,.30),onder=(.40,.36,.28),rokl=(.10,.150),arm='voor',schoen=(.10,.06,.035)),
'ml2':lambda:mens('sta','h',1.0,haars='kort',haar=(.03,.024,.02),dek='tulband',dekkl=(.52,.20,.10),baard='half',baardkl=(.20,.18,.16),boven=(.44,.38,.26),onder=(.18,.20,.26),vest=((.30,.10,.07),),arm='borst',schoen=(.10,.06,.035)),
'ml3':lambda:mens('sta','l',.95,vrouw=True,haars='lang',haar=(.03,.024,.02),dek='doek',dekkl=(.52,.44,.30),dekpat=strepen((.20,.26,.34),(0,1,0),26),boven=(.38,.13,.12),onder=(.20,.24,.30),rokl=(.04,.170),arm='voor'),
'rund1':lambda:rund(),'rund2':lambda:rund((.10,.065,.050),(.46,.38,.29),kop=14),'rund3':lambda:rund((.42,.25,.12),(.66,.60,.48),graas=1.),'rund4':lambda:rund((.56,.47,.34),(.27,.13,.07),kop=-18,lang=.94),'kalf':lambda:rund((.36,.19,.095),(.60,.52,.40),(.40,.33,.24),kop=8,lang=.55),
'schaap1':lambda:schaap(),'schaap2':lambda:schaap((.44,.32,.20),(.18,.10,.06),graas=1.),'schaap3':lambda:schaap((.58,.53,.43),(.10,.075,.06),graas=.4,lang=.86)}
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time();g=KL[n]();k=g.bouw(g.schaal);g.schrijf(n+'.fig');print(n,k,'driehoeken',round(time.time()-t,1),'s',flush=True)

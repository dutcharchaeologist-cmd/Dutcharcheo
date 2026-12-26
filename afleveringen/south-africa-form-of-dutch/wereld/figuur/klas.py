# de klas naar de prent van G.F. Angas (1849): meester met tulband en aanwijsstok, acht leerlingen
import sys,time,os
import figuur as Fm0
Fm0.FIJN=float(os.environ.get('FIJN','1'))
from figuur import *
OPEN=False
class Kop(Fig):
    def deel(s,*a,**k):
        if s.g=='hoofd' or not OPEN:Fig.deel(s,*a,**k)
def meester():
    g=Kop();zd=-.125;B=(.075,.135,.225);S2=(.50,.42,.29)
    lijf=lambda P:U(.030,cap(P,(-.03,0,.17),(.02,0,.585+zd),.120,.106),rok(P,(.05,0),(-.02,0),.0,.27,.325,.122,1.15,11,.019,(1.10,.90)),cap(P,(.02,-.10,.605+zd),(.02,.10,.605+zd),.056,.056))+plooi(P,.0022)
    g.deel('gewaad',B,lijf,(-.42,-.38,-.01),(.46,.38,.58),.0064,9500,.74,rondom(S2,26,.0,0.))
    g.deel('voorpand',(.60,.52,.39),lambda P:smax(lijf(P)-.0042,smax(np.abs(P[:,1])-(.036+.05*np.clip(.50-P[:,2],0,1)),-(P[:,0]-.02),.006),.004),(-.05,-.13,.02),(.46,.13,.56),.0048,3000,.8)
    g.deel('gordel',(.36,.07,.045),lambda P:smax(lijf(P)-.0085,np.abs(P[:,2]-.262+.02*P[:,0])-.022,.006)+.0016*np.sin(P[:,2]*420),(-.20,-.19,.20),(.22,.19,.32),.0042,2600,.72)
    g.deel('sjaal',(.56,.47,.33),lambda P:U(.010,cap(P,(-.05,.072,.655+zd),(.118,.088,.55+zd),.024,.022),cap(P,(.118,.088,.55+zd),(.158,.082,.36+zd),.021,.025),cap(P,(-.05,-.072,.655+zd),(-.05,.072,.655+zd),.024),cap(P,(-.05,-.072,.655+zd),(.108,-.082,.585+zd),.024,.021))+.0026*np.sin(P[:,1]*230+P[:,2]*30),(-.10,-.13,.18),(.20,.15,.60),.0042,3200,.85,strepen((.38,.06,.04),(0,0,1),17))
    for y,e,h in((-1,(.10,-.215,.44+zd),(.235,-.150,.515+zd)),(1,(.09,.210,.40+zd),(.225,.120,.345+zd))):
        g.groep('armR' if y<0 else 'armL',(.02,y*.125,.60+zd));g.deel('mouw',B,lambda P,y=y,e=e,h=h:mouw(P,(.02,y*.125,.60+zd),e,h,(.060,.056,.060)),np.minimum((.02,y*.125,.60+zd),np.minimum(e,h))-A(.08,.08,.08),np.maximum((.02,y*.125,.60+zd),np.maximum(e,h))+A(.08,.08,.08),.0050,4200,.74,strepen(S2,(.55,-y*.45,-.75),15))
    g.groep('armR');hand(g,(.262,-.137,.527+zd),(.82,.30,.38),'a',(.3,-.5,.8),'vuist',1.12);g.groep('armL');hand(g,(.250,.102,.330+zd),(.92,-.22,-.30),'a',(.2,0,1),'open',1.12)
    g.groep('hoofd',(.030,.004,.690+zd));hoofd(g,(.070,.012,.800+zd),*((0,0,0) if OPEN else (-14,30,-4)),'a','tulband',(.62,.55,.42),haars=None,baard='half',baardkl=(.13,.11,.095),s=1.06,nek=(.02,0,.64+zd),lid=.0150 if OPEN else .0092,kz=.0006 if OPEN else -.0022)
    return g
def kind(pose,huid,dek,dekkl,hemd,broek,vest=None,yaw=0,pitch=28,haars='kort',verfdek=None,kijk=None,h1='open',armen=None,dicht=False,gordel=(.34,.07,.045),lid=.0100,kz=-.0018):
    if OPEN:lid,kz,dicht,yaw,pitch=.0155,.0006,False,0,0
    g=Kop()
    if pose=='kleermaker':
        T0,T1,NK,H=(-.015,0,.115),(.030,0,.315),(.035,0,.375),(.066,0,.468);be=lambda P:U(.022,ell(P,(-.02,0,.085),(.105,.115,.080)),*[U(.018,cap(P,(0,y*.05,.085),(.155,y*.182,.072),.060,.047),cap(P,(.155,y*.182,.070),(.205,-y*.020,.042),.044,.031)) for y in(-1,1)])
        vt=[(.225,-y*.052,.034) for y in(-1,1)];bb=((-.16,-.26,-.005),(.28,.26,.20))
    if pose=='kniel':
        T0,T1,NK,H=(-.065,0,.150),(.010,0,.375),(.018,0,.435),(.050,0,.527);be=lambda P:U(.020,ell(P,(-.075,0,.135),(.095,.110,.085)),*[U(.016,cap(P,(-.05,y*.05,.125),(.150,y*.075,.052),.060,.048),cap(P,(.150,y*.075,.046),(-.130,y*.058,.036),.043,.030)) for y in(-1,1)])
        vt=[(-.165,y*.055,.030) for y in(-1,1)];bb=((-.24,-.17,-.005),(.23,.17,.26))
    if pose=='sta':
        T0,T1,NK,H=(0,0,.410),(.008,0,.605),(.010,0,.668),(.030,0,.762);be=lambda P:U(.020,ell(P,(0,0,.395),(.080,.095,.070)),*[cap(P,(0,y*.045,.38),(.004,y*.052,.040),.053,.036) for y in(-1,1)])+.0022*np.sin(P[:,2]*85+P[:,1]*30)
        vt=[(.028,y*.054,.022) for y in(-1,1)];bb=((-.12,-.14,-.005),(.13,.14,.48))
    g.deel('broek',broek,lambda P:be(P)+plooi(P,.0016,80),*bb,.0050,4600,.8)
    for f in vt:g.deel('voet',HUID[huid] if pose!='sta' else (.07,.045,.03),lambda P,f=f:ell(P,f,(.050,.026,.024)),A(*f)-.06,A(*f)+.06,.0042,700,.55)
    sy=.088;S=lambda y:(T1[0],y*sy,T1[2]+.018)
    romp=lambda P:U(.022,cap(P,T0,T1,.090,.080),cap(P,S(-1),S(1),.045))+plooi(P,.0018)
    g.deel('hemd',hemd,romp,A(*T0)-(.13,.17,.06),A(*T1)+(.13,.17,.10),.0048,5200,.82);g.deel('kraag',tuple(np.array(hemd)*1.06),lambda P:U(.006,smax(np.abs(nl((P-A(*NK)-A(0,0,-.012))*A(1,1,1.0),axis=1)-.050)-.0052,np.abs(P[:,2]-NK[2]+.010+.10*(P[:,0]-NK[0]))-.013,.004)),A(*NK)-.075,A(*NK)+.075,.0036,1500,.82)
    zg=T0[2]+(.045 if pose!='sta' else .030);g.deel('gordel',gordel,lambda P:smax(U(.022,cap(P,T0,T1,.090,.080))-.0125,np.abs(P[:,2]-zg)-.019,.006)+.0014*np.sin(P[:,2]*430+P[:,1]*30),A(*T0)-(.13,.13,.06),A(*T0)+(.14,.13,.13),.0040,2200,.75)
    if vest:g.deel('vest',vest[0],lambda P:smax(smax(romp(P)-.0078,-(romp(P)+.004),.003),smax(P[:,0]-(T1[0]+.040+np.abs(P[:,1])*.55),np.abs(P[:,1])-.106,.006),.004),A(*T0)-(.12,.13,.02),A(*T1)+(.12,.13,.055),.0042,4200,.72,vest[1] if len(vest)>1 else None)
    AR=armen or [((.105,-.140,T1[2]-.135),(.195,-.062,T1[2]-.150)),((.105,.140,T1[2]-.135),(.190,.070,T1[2]-.150))]
    for y,(e,h) in zip((-1,1),AR):
        s0=S(y);g.groep('armR' if y<0 else 'armL',s0);g.deel('mouw',hemd,lambda P,s0=s0,e=e,h=h:mouw(P,s0,e,h,(.042,.036,.031)),np.minimum(np.minimum(s0,e),h)-.075,np.maximum(np.maximum(s0,e),h)+.075,.0046,2200,.82)
        d=A(*h)-A(*e);d/=nl(d);hand(g,tuple(A(*h)+d*.022),tuple(d+A(.15,-y*.25,-.12)),huid,(0,0,1),h1 if y<0 else 'open',.86)
    n0=len(g.d);g.groep('hoofd',NK);hoofd(g,H,yaw,pitch,0,huid,dek,dekkl,haars=haars,s=.93,nek=NK,dicht=dicht,lid=lid,kz=kz,lach=1.)
    if verfdek:
        for q in g.d[n0:]:
            if q['naam']==dek:q['pat']=verfdek
    return g
W=(.56,.50,.385)
KL={'leraar':lambda:meester(),
'k1':lambda:kind('kleermaker','b','doek',(.36,.06,.04),W,(.36,.31,.24),((.085,.125,.10),strepen((.42,.33,.13),(0,1,0),26)),yaw=4,pitch=34,verfdek=ruit((.60,.53,.40),30),h1='wijs'),
'k2':lambda:kind('kleermaker','a','doek',(.075,.155,.27),W,(.42,.34,.24),((.24,.125,.06),strepen((.52,.40,.20),(0,1,0),24)),yaw=22,pitch=26,verfdek=strepen((.58,.52,.40),(.2,.3,1),26),gordel=(.10,.20,.26)),
'k3':lambda:kind('kleermaker','d',None,W,(.44,.39,.30),(.22,.18,.15),((.07,.09,.165),),yaw=10,pitch=32,haars='krul',gordel=(.45,.33,.12)),
'k4':lambda:kind('kniel','a','doek',(.50,.38,.13),W,(.48,.42,.33),yaw=-6,pitch=22,verfdek=ruit((.30,.055,.04),28),gordel=(.10,.20,.16)),
'k5':lambda:kind('kniel','b','doek',(.58,.52,.41),(.17,.26,.28),(.30,.21,.15),yaw=8,pitch=20,verfdek=strepen((.08,.18,.30),(.3,.2,1),24)),
'k6':lambda:kind('sta','c','punthoed',(.52,.37,.17),W,(.38,.33,.26),((.27,.085,.05),strepen((.48,.36,.16),(0,1,0),24)),yaw=0,pitch=6,armen=[((.07,-.130,.470),(.150,-.060,.500)),((.07,.130,.470),(.150,.050,.485))],lid=.0150,kz=0.,gordel=(.08,.16,.24)),
'k7':lambda:kind('sta','a','doek',(.55,.48,.36),(.30,.20,.11),(.20,.17,.15),yaw=20,pitch=24,verfdek=strepen((.32,.055,.035),(.1,.4,1),25),gordel=(.46,.36,.18)),
'k8':lambda:kind('sta','b','doek',(.085,.18,.23),(.15,.21,.165),(.34,.29,.22),yaw=-18,pitch=30,verfdek=ruit((.55,.47,.34),29),dicht=True)}
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time();OPEN=n.endswith('o');g=KL[n[:-1] if OPEN else n]();k=g.bouw();g.schrijf(n+'.fig');print(n,k,'driehoeken',round(time.time()-t,1),'s',flush=True)

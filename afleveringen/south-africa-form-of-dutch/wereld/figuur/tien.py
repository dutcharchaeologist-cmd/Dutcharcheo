# tien mensen van nu die thuis Afrikaans spreken: staand, gesneden en beschilderd
import sys,time,os
import figuur as Fm0
Fm0.FIJN=float(os.environ.get('FIJN','1'))
from figuur import *
import figuur as Fm
Fm.HUID.update({'f':(.60,.38,.25),'g':(.74,.53,.41),'h':(.47,.28,.17),'i':(.36,.20,.12),'j':(.70,.48,.36)})
def mens(huid='a',lang=1.,haars='kort',haar=(.03,.022,.018),dek=None,dekkl=(.5,.1,.08),dekpat=None,baard=None,baardkl=(.05,.045,.04),boven=(.3,.3,.3),bovenpat=None,onder=(.1,.1,.14),rok_=None,rokpat=None,jas=None,armen=None,yaw=0,pitch=0,schoen=(.05,.035,.025),buik=0.,kraag=True,s=1.,lid=.0145):
    g=Fig();T0,T1,NK,H=(0,0,.455),(.004,0,.675),(.006,0,.742),(.022,0,.838)
    be=lambda P:U(.020,ell(P,(0,0,.440),(.082+buik*.4,.098,.070)),*[cap(P,(0,y*.047,.42),(.004,y*.056,.045),.056,.038) for y in(-1,1)])+.0020*np.sin(P[:,2]*85+P[:,1]*30)
    if not rok_:g.deel('broek',onder,be,(-.13,-.15,-.005),(.14,.15,.53),.0050,4600,.8)
    else:
        z0,r0=rok_;g.deel('rok',onder,lambda P:rok(P,(.004,0),(0,0),z0,.50,r0,.092,1.2,9,.010,(.92,1.))+plooi(P,.0014),(-r0-.03,-r0-.03,z0-.02),(r0+.03,r0+.03,.53),.0052,5200,.8,rokpat)
        g.deel('been',HUID[huid],lambda P:np.minimum(*[cap(P,(0,y*.045,z0+.03),(.004,y*.048,.045),.034,.024) for y in(-1,1)]),(-.06,-.10,.0),(.07,.10,z0+.06),.0046,1500,.55)
    for y in(-1,1):g.deel('schoen',schoen,lambda P,y=y:smax(ell(P,(.030,y*.056,.020),(.064,.031,.034)),-P[:,2]+.001,.004),(-.05,y*.056-.045,-.004),(.11,y*.056+.045,.07),.0040,900,.35)
    S=lambda y:(T1[0],y*.096,T1[2]+.016)
    romp=lambda P:U(.024,cap(P,T0,T1,.092+buik,.084+buik*.5),cap(P,S(-1),S(1),.046))+plooi(P,.0016)
    zm=.418 if not rok_ else .470;hem=(lambda P:smax(romp(P)+.003,.46-P[:,2],.006)) if (jas or (rok_ and not kraag)) else lambda P:smax(smin(romp(P)-.004,rok(P,(0,0),(0,0),zm,.56,.112+buik,.100+buik,1.,7,.005),.012),zm+.004*np.sin(P[:,1]*38)-P[:,2],.006);g.deel('boven',boven,hem,(-.15-buik,-.17,.38),(.16+buik,.17,.78),.0048,5600,.8,bovenpat)
    if kraag:g.deel('kraag',tuple(np.array(boven)*.8),lambda P:smax(np.abs(nl((P-A(*NK)-A(0,0,-.012))*A(1,1,1.0),axis=1)-.051)-.0052,np.abs(P[:,2]-NK[2]+.010+.10*(P[:,0]-NK[0]))-.011,.004),A(*NK)-.075,A(*NK)+.075,.0036,1400,.8)
    if jas:
        lj=lambda P:smin(romp(P)-.0085,rok(P,(0,0),(0,0),jas[1],.50,.122+buik,.108+buik,1.,6,.004),.01)
        g.deel('jas',jas[0],lambda P:smax(smax(lj(P)-.004,-(romp(P)+.004),.003),smax(P[:,0]-(T1[0]+.030+np.abs(P[:,1])*.75),P[:,2]-.735,.006),.004),(-.19-buik,-.20,jas[1]-.02),(.19+buik,.20,.79),.0048,6000,.76,jas[2] if len(jas)>2 else None)
    AR=armen or [((.012,-.150,.560),(.040,-.142,.430)),((.012,.150,.560),(.040,.142,.430))];mk=jas[0] if jas else boven;mp=(jas[2] if len(jas)>2 else None) if jas else bovenpat
    for y,(e,h) in zip((-1,1),AR):
        s0=S(y);g.groep('armR' if y<0 else 'armL',s0);g.deel('mouw',mk,lambda P,s0=s0,e=e,h=h:mouw(P,s0,e,h,(.046,.038,.032)),np.minimum(np.minimum(s0,e),h)-.075,np.maximum(np.maximum(s0,e),h)+.075,.0046,2400,.8,mp)
        d=A(*h)-A(*e);d/=nl(d);hand(g,tuple(A(*h)+d*.022),tuple(d+A(.12,0,-.05)),huid,(0,y*-1.,.2),'open',.90)
    g.groep('hoofd',NK);n0=len(g.d);hoofd(g,H,yaw,pitch,0,huid,dek,dekkl,haar=haar,haars=haars,baard=baard,baardkl=baardkl,s=.96,nek=NK,lid=lid)
    if dekpat:
        for q in g.d[n0:]:
            if q['naam']==dek:q['pat']=dekpat
    g.schaal=lang;return g
GR=(.50,.48,.45);BL=(.55,.40,.20);WIT=(.58,.54,.46)
KL={
'm0':lambda:mens('h',.98,dek='doek',dekkl=(.10,.30,.30),dekpat=ruit((.52,.46,.34),26),haars=None,boven=(.42,.12,.14),onder=(.12,.10,.16),rok_=(.10,.170),rokpat=strepen((.44,.36,.24),(0,0,1),14),armen=[((.030,-.150,.565),(.110,-.050,.500)),((.030,.150,.565),(.108,.055,.488))]),
'm1':lambda:mens('g',1.05,haar=(.30,.20,.10),baard='kort',baardkl=(.28,.18,.09),boven=(.22,.30,.18),bovenpat=ruit((.50,.46,.34),20),onder=(.40,.33,.22),dek='hoed',dekkl=(.40,.30,.18),buik=.018),
'm2':lambda:mens('a',.80,haars='krul',boven=(.52,.50,.44),onder=(.08,.10,.18),jas=((.06,.09,.20),.40),armen=[((.020,-.148,.560),(.060,-.128,.440)),((.020,.148,.560),(.085,.110,.560))]),
'm3':lambda:mens('i',1.03,haars='krul',baard='kort',boven=(.10,.24,.34),onder=(.14,.13,.13),bovenpat=strepen((.52,.48,.38),(0,0,1),17)),
'm4':lambda:mens('g',.97,haars='lang',haar=(.52,.36,.17),boven=(.55,.50,.42),onder=(.14,.26,.40),rok_=(.24,.145),jas=((.30,.10,.12),.42)),
'm5':lambda:mens('f',.99,haars='lang',haar=(.04,.028,.022),boven=(.46,.34,.10),onder=(.10,.11,.15),armen=[((.030,-.150,.565),(.100,-.060,.520)),((.012,.150,.560),(.040,.142,.430))]),
'm6':lambda:mens('a',1.0,haars='kort',haar=(.36,.34,.31),baard='half',baardkl=(.40,.38,.35),dek='kufi',dekkl=(.56,.52,.42),boven=(.56,.52,.43),onder=(.56,.52,.43),rok_=(.12,.140),kraag=False),
'm7':lambda:mens('j',1.02,haar=(.48,.46,.43),haars='kort',boven=(.55,.53,.48),onder=(.10,.10,.11),jas=((.13,.13,.15),.38),buik=.012),
'm8':lambda:mens('h',.72,haars='krul',boven=(.55,.30,.08),onder=(.14,.20,.32),lid=.0155),
'm9':lambda:mens('j',.94,haar=(.56,.53,.50),haars='lang',boven=(.30,.38,.44),onder=(.24,.27,.33),rok_=(.16,.155),rokpat=ruit((.50,.46,.38),22),armen=[((.030,-.150,.565),(.108,-.052,.495)),((.030,.150,.565),(.106,.056,.482))])}
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time();g=KL[n]();k=g.bouw(g.schaal);g.schrijf(n+'.fig');print(n,k,'driehoeken',round(time.time()-t,1),'s',flush=True)

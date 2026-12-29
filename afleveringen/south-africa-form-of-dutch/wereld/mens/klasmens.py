# de klas van 1849 naar de prent van G.F. Angas, met echte mensen
from kleerkast import *
def leraar():
    ras=(.34,.52,.14);V=vorm(ras,1,54,.42,.46,.5,.55,details={'nose/nose-scale-horiz':.25,'nose/nose-hump':.35,'nose/nose-scale-depth':.25,'*cheek/cheek-bones':.45,'*cheek/cheek-volume':-.35,'head/head-oval':.4,'*eyes/eye-bag':.35,'head/head-fat':-.25,'forehead/forehead-scale-vert':.2,'mouth/mouth-scale-horiz':-.15},mimiek={'eye-left-closure':.42,'eye-right-closure':.42})
    g=Figuur('leraar',V);g.ras=ras;g.grond=True;m=g.m;m.buig(rug=15,draai=-5);benen(m,'kniel');m.hoofd(-14,26,-4)
    m.arm(-1,(.03,-.27,.31),(.205,-.145,.372),(.80,.42,.12),(-.25,-.65,.72));m.vingers(-1,'schrijf');m.arm(1,(.02,.26,.28),(.175,.120,.232),(.86,-.30,-.32),(.25,.05,1));m.vingers(1,'los',.7);g.klaar();k=g.k=Kast(g)
    rm=k.tai+.10
    f,lo,hi=k.boven(k.kr-1.2,.030,.02,0,laag=.30,voor=.24);g.draag('hemd',STOF((.62,.585,.50),grof=.8),f,lo,hi,.15,sim=False,buiten=False,dekken=False);g.bots=[(g.bots[0][0],g.bots[0][1],.0085)]
    f,lo,hi=k.boven(k.y0+.55,.26,1.86,.62,riem=rm,riemoff=.16,rok=3.55,open_=k.vtop(rm,.05,.66));g.draag('gewaad',STOF((.085,.125,.205),(.60,.545,.43),1,(.74,.40),.92,1.1),f,lo,hi,.135,vast=k.nekvast(rm),na=30,massa=.26,buig=.55)
    ringband(g,'gordel',STOF((.33,.052,.038),(.42,.10,.06),1,(2.2,.3),.85,1.0),rm,.62,uit=.10,plooi=5,dik=.16)
    s=k.sch;n=k.nek;p=[(.98,rm-1.4,n[2]-2.25),(1.05,rm+.7,n[2]-2.15),(1.02,s[1]-.7,n[2]-2.0),(.98,s[1]+.55,n[2]-1.25),(.94,s[1]+1.30,n[2]-.10),(.95,s[1]+.72,n[2]+1.25),(.95,s[1]-.7,n[2]+1.95),(.92,rm+.7,n[2]+2.15),(.88,rm-.9,n[2]+2.35),(.86,rm-2.1,n[2]+2.45)]
    doekstrook(g,'sjaal',STOF((.66,.625,.54),(.40,.06,.045),3,(.55,.25),.95,1.0),p,1.30,vast=lambda v,u:.9*(np.abs(u-.47)<.08),massa=.2,buig=.25,kw=6)
    gezicht(g,huidtex('leraar',[(SKN('old_african_male'),.42),(SKN('old_asian_male'),.58)],(.95,1.0,.98),1.02,.70),brauw=9,baard='grinsegold_full_beard',snor='grinsegold_moustache',haarkl=(.10,.09,.08),baardkl=(.17,.16,.15))
    tulband(g,STOF((.70,.665,.58),grof=.9),wind=8,dik=.30,breed=.66,hoog=.16,los=1.9,kapje=STOF((.16,.05,.04)))
    g.ao();g.schrijf();return g
W=(.64,.605,.52)
def leerling(naam,ras,lft,pose,lang,houd,hoofd,armen,broekkl,hemdkl=W,vest=None,jas=None,dek=None,haar=None,det={},mim={},huidm=None,var=0.,blik=0.,sj=None,gew=.45,brauw=10,vuil=.3,krul=None):
    hemdkl=STOF(hemdkl,grof=.8,vuil=vuil) if isinstance(hemdkl,tuple) else hemdkl
    V=vorm(ras,.98,lft,.45,gew,.5,.6,details=dict({'head/head-fat':.15},**det),mimiek=mim);g=Figuur(naam,V,lang);g.ras=ras;g.grond=True;m=g.m;m.buig(**houd);benen(m,pose,var);m.hoofd(*hoofd)
    for zij,(e,h,d,n,v) in zip((-1,1),armen):m.arm(zij,e,h,d,n);m.vingers(zij,*(v if isinstance(v,tuple) else (v,)))
    g.klaar();k=g.k=Kast(g);rm=k.tai+.02
    f,lo,hi=k.broek(k.enk+.55*k.f,.34,k.tai+.25*k.f);g.draag('broek',broekkl,f,lo,hi,.16*k.f**.5,vast=lambda v:.95*(v[:,1]>k.tai-.15*k.f),na=20,massa=.26,buig=.5,uv='been')
    zo=k.kr-.5*k.f if pose!='sta' else k.kr-.9*k.f
    f,lo,hi=k.boven(zo,.115,1.90,.30,riem=rm if sj else None,riemoff=.10,laag=.14,los=.03 if vest or jas else .12);g.draag('hemd',hemdkl,f,lo,hi,.145*k.f**.5,vast=k.nekvast(rm if sj else None,schouder=.5),na=24,massa=.17,buig=.18)
    if vest:
        kl,vz,b1=vest;f,lo,hi=k.boven(k.tai-.75*k.f+vz,.30,.02,0,laag=-.02,voor=.30,open_=k.vtop(k.tai-3,.10,b1),arms=.42,schouders=.75);g.draag('vest',kl,f,lo,hi,.15*k.f**.5,vast=k.nekvast(None,schouder=.75),na=21,massa=.4,buig=2.2);g.onder('vest',('hemd',))
    if jas:
        kl,vz,b1=jas;f,lo,hi=k.boven(k.kr+vz,.40,1.84,.20,laag=.02,voor=.34,open_=k.vtop(k.tai-4,.16,b1),schouders=.75);g.draag('jas',kl,f,lo,hi,.155*k.f**.5,vast=k.nekvast(None,schouder=.7),na=23,massa=.42,buig=2.0);g.onder('jas',('hemd','vest'))
    if sj:ringband(g,'gordel',sj,rm+.05,.50*k.f,uit=.08,plooi=4,dik=.13,seed=len(naam)+ord(naam[-1]))
    hk=huidm or [(SKN('young_african_male'),ras[0]),(SKN('young_asian_male'),ras[1]+ras[2])]
    gezicht(g,huidtex(naam,hk,(.90,.90,.87),1.06,.74),brauw=brauw,wimper=2,haar=haar,haarkl=(.026,.021,.018),krul=krul)
    if dek=='toering':doekje(g,STOF((.30,.10,.07)),2);toering(g,dict(soort='stro',kl=[.50,.36,.18]),None)
    elif dek:tulband(g,dek[0],**dict(dict(wind=5,dik=.24,breed=.52,hoog=.13,klein=.90,seed=ord(naam[-1]),kapje=STOF([(a*(1-dek[0]['p'][1]*.8)+b*dek[0]['p'][1]*.8)*.92 for a,b in zip(dek[0]['kl'],dek[0]['kl2'])]),vol=1),**dek[1]))
    g.ao();g.schrijf();return g
S1=lambda a,b,p=(.30,.4),**q:STOF(a,b,1,p,**q)
BR=STOF((.26,.20,.13),(.36,.29,.20),1,(.26,.3),.95,1.1)
LL={
# vooraan: jongen met tulband en vest van schapenvacht, zijn boek ligt open op de standaard
'k1':dict(ras=(.30,.62,.08),lft=11.5,pose='kleermaker',lang=.86,houd=dict(rug=20,draai=6),hoofd=(8,30,3),armen=[((.04,-.24,.17),(.205,-.075,.155),(.9,.35,-.25),(.1,-.2,1),'wijs'),((.03,.25,.17),(.180,.115,.150),(.9,-.35,-.2),(0,.3,1),'los')],broekkl=S1((.30,.25,.18),(.42,.35,.24),(.22,.5)),vest=(STOF((.33,.29,.22),(.46,.41,.32),4,(.16,1),1.,1.8,vuil=.5),0,.30),dek=(STOF((.10,.13,.20),(.56,.50,.38),2,(.26,.32)),dict(wind=6)),mim={'mouth-corner-puller':.15}),
# rechts achter hem: kijkt naar het boek van zijn buurman, en kijkt straks op
'k2':dict(ras=(.42,.50,.08),lft=12.5,pose='kleermaker',lang=.90,houd=dict(rug=13,draai=-3),hoofd=(6,14,0),armen=[((.04,-.24,.18),(.190,-.085,.170),(.9,.35,-.1),(0,-.2,1),'los'),((.03,.25,.19),(.190,.100,.175),(.9,-.3,-.1),(0,.2,1),'los')],broekkl=BR,vest=(S1((.20,.115,.06),(.44,.34,.18),(.16,.35)),0,.26),dek=(STOF((.075,.14,.24),(.60,.55,.44),1,(.30,.42)),dict(wind=6)),sj=STOF((.05,.105,.14)),det={'*eyes/eye-scale':.25},mim={'mouth-corner-puller':.18,'eyebrows-left-inner-up':.35,'eyebrows-right-inner-up':.35,'eyebrows-left-extern-up':.25,'eyebrows-right-extern-up':.25}),
'k3':dict(ras=(.86,.10,.04),lft=11,pose='kleermaker',lang=.86,houd=dict(rug=17,draai=4),hoofd=(8,27,-3),armen=[((.04,-.24,.17),(.200,-.090,.160),(.9,.3,-.2),(0,-.3,1),'los'),((.03,.25,.17),(.215,.085,.165),(.9,-.4,-.2),(0,.2,1),'wijs')],broekkl=STOF((.33,.28,.20)),vest=(STOF((.065,.080,.15)),0,.24),sj=STOF((.30,.215,.085)),dek=None,krul=dict(lengte=.36,lagen=12),var=.6),
# links vooraan: twee jongens op hun knieen rond een klein boek
'k4':dict(ras=(.34,.60,.06),lft=10.5,pose='kniel',lang=.84,houd=dict(rug=20),hoofd=(-6,26,0),armen=[((.05,-.22,.22),(.215,-.070,.205),(.85,.2,-.5),(.3,-.2,1),'wijs'),((.05,.22,.22),(.190,.095,.175),(.85,-.2,-.5),(.3,.2,1),'los')],broekkl=S1((.40,.35,.26),(.27,.23,.17),(.18,.35)),dek=(STOF((.46,.35,.12),(.32,.06,.04),2,(.28,.3)),dict(wind=5)),sj=STOF((.09,.18,.14))),
'k5':dict(ras=(.52,.42,.06),lft=12,pose='kniel',lang=.88,houd=dict(rug=15),hoofd=(8,22,0),armen=[((.05,-.22,.25),(.200,-.080,.215),(.85,.2,-.4),(.3,-.2,1),'los'),((.05,.22,.25),(.205,.080,.205),(.85,-.2,-.4),(.3,.2,1),'los')],broekkl=STOF((.30,.22,.15)),hemdkl=STOF((.20,.28,.29)),dek=(STOF((.62,.565,.45),(.09,.17,.28),1,(.34,.35)),dict(wind=6))),
# staand achteraan
'k6':dict(ras=(.22,.70,.08),lft=12,pose='sta',lang=.86,houd=dict(rug=2),hoofd=(2,5,2),armen=[((.02,-.20,.50),(.130,-.060,.520),(.6,.8,.1),(.2,-.4,.8),'los'),((.02,.20,.50),(.135,.055,.500),(.6,-.8,.1),(.2,.4,.8),'los')],broekkl=STOF((.34,.29,.22)),vest=(S1((.24,.075,.045),(.48,.36,.16),(.2,.3)),.1,.22),jas=(STOF((.17,.15,.12)),-1.0,.75),dek='toering',mim={'mouth-corner-puller':.55},var=.5),
'k7':dict(ras=(.38,.54,.08),lft=13,pose='sta',lang=.90,houd=dict(rug=3,draai=8),hoofd=(26,9,0),armen=[((.0,-.17,.50),(.045,-.125,.400),None,None,'los'),((.03,.20,.52),(.150,.050,.500),(.5,-.8,.1),(.3,.5,.8),'los')],broekkl=STOF((.18,.155,.13)),jas=(STOF((.27,.175,.095),ruw=1.),-1.4,.62),dek=(STOF((.60,.53,.40),(.33,.05,.035),1,(.36,.4)),dict(wind=6)),mim={'mouth-corner-puller':.35},var=-.4),
'k8':dict(ras=(.58,.36,.06),lft=12.5,pose='sta',lang=.88,houd=dict(rug=5),hoofd=(-8,26,0),armen=[((.05,-.18,.52),(.185,-.070,.535),(.8,.3,.35),(-.4,-.7,.3),'boek'),((.05,.18,.52),(.185,.070,.535),(.8,-.3,.35),(-.4,.7,.3),'boek')],broekkl=STOF((.32,.27,.20)),vest=(STOF((.13,.20,.15),(.40,.34,.2),1,(.2,.25)),.1,.24),dek=(STOF((.085,.18,.22),(.56,.48,.34),2,(.24,.34)),dict(wind=5)),sj=STOF((.34,.07,.045)))}
KL={'leraar':leraar,**{n:(lambda n=n:leerling(n,**LL[n])) for n in LL}}
if __name__=='__main__':
    for n in sys.argv[1:]:t=time.time();KL[n]();print(n,round(time.time()-t),'s',flush=True)

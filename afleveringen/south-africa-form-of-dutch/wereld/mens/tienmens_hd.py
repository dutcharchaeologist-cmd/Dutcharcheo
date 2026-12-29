# tien mensen van nu die thuis Afrikaans spreken (verhouding uit de volkstelling van 2022: zes van de tien niet wit)
from kleerkast import *
from klasmens import S1
def schoen(g,n,tint=(1,1,1)):kleed_mh(g,n,tint,1024)
def geen_logo(im):
    """het merkteken op het shirt wegwerken met de kleur eromheen"""
    a=np.asarray(im).astype(np.float32);h,w=a.shape[:2];b=(a[...,0]>a[...,2]*1.05)&(a[...,0]>90);m=np.zeros((h,w),bool);m[:,:]=b
    from scipy import ndimage as nd
    grijs=(np.abs(a[...,0]-a[...,2])<30)&(a.mean(-1)>125);m=nd.binary_dilation(m|grijs,iterations=9);y=np.zeros_like(a);k=nd.gaussian_filter((~m).astype(np.float32),26);
    for c in range(3):y[...,c]=nd.gaussian_filter(np.where(m,0,a[...,c]),26)/np.maximum(k,1e-3)
    ruis=np.random.default_rng(2).normal(0,3.5,(h,w,1));a=np.where(m[...,None],y+ruis,a);im.paste(Image.fromarray(np.clip(a,0,255).astype(np.uint8)))
HK=lambda *q:[(SKN(n),w) for n,w in q]
AM,AV,ZM,ZV,WM_,WV,OW,OWV,MA,MZ='young_asian_male','young_asian_female','young_african_male','young_african_female','young_caucasian_male','young_caucasian_female','old_caucasian_male','old_caucasian_female','middleage_african_male','middleage_asian_female'
def persoon(naam,ras,man,lft,lang,huid_,kleren=(),armen=None,houd=dict(rug=1),hoofd=(0,0,0),var=0.,haar=None,haarkl=(.03,.024,.02),krul=None,baard=None,snor=None,baardkl=None,gew=.5,spier=.45,det={},mim={'mouth-corner-puller':.2},oog='brown',dek=None,sim=None,tint=(1,1,1),gamma=1.,verz=.80,brauw=8):
    V=vorm(ras,man,lft,spier if lft>=10 else .5,gew,.5,.6 if lft>=10 else .5,details=det,mimiek=mim);g=Figuur(naam,V,lang);g.ras=ras;g.grond=True;m=g.m;m.buig(**houd);benen(m,'sta',var);m.hoofd(*hoofd)
    A=armen or [((.012,-.17,.50),(.035,-.150,.415),None,None,'los'),((.012,.17,.50),(.035,.150,.415),None,None,'los')]
    for zij,(e,h,d,n,v) in zip((-1,1),A):m.arm(zij,e,h,d,n);m.vingers(zij,v)
    g.klaar();g.k=Kast(g)
    if sim:sim(g)
    for q in kleren:kleed_mh(g,q[0],*(q[1:2] or [(1,1,1)]),**(q[2] if len(q)>2 else {}))
    gezicht(g,huidtex(naam.replace('hd',''),HK(*huid_),tint,gamma,verz),brauw=brauw,wimper=2 if man>.5 else 3,oog=oog,baard=baard,snor=snor,haar=haar,haarkl=haarkl,baardkl=baardkl,krul=krul)
    if dek:dek(g)
    g.ao(n=12);g.schrijf();return g
VOOR=[((.02,-.20,.50),(.115,-.050,.470),(.5,.85,-.05),(.6,0,.7),'los'),((.02,.20,.50),(.125,.045,.455),(.5,-.85,-.05),(.6,0,.7),'los')]
def rokpak(bl,rk,zoom=.30,wijd=2.35,mouw=1.88,mouww=.20):
    def f(g):
        k=g.k;rm=k.tai+.05;F_,lo,hi=k.boven(k.y0+zoom*k.H*.935,.20,.02,0,rok=wijd*k.f,riem=rm,riemoff=.08,laag=-3.2*k.f,voor=0.);
        def rok_(Q):
            d,sn=F_(Q);return d,np.maximum(sn*0-1,np.maximum(k.y0+zoom*k.H*.935-Q[:,1],Q[:,1]-(rm+.12*k.f)))
        g.draag('rok',rk,rok_,lo,(hi[0],rm+1.,hi[2]),.16,vast=lambda v:1.*(v[:,1]>rm-.18*k.f),na=20,massa=.3,buig=.6,uv='been0')
        f2,lo,hi=k.boven(k.kr+.2*k.f,.16,mouw,mouww,laag=.12,los=.06);g.draag('bloes',bl,f2,lo,hi,.145,vast=k.nekvast(None,schouder=.6),na=22,massa=.18,buig=.2)
    return f
def gewaad(kl,zoom=.055,wijd=2.7):
    def f(g):
        k=g.k;F_,lo,hi=k.boven(k.y0+zoom*k.H,.22,1.92,.22,rok=wijd*k.f,laag=.18,voor=.28);g.draag('gewaad',kl,F_,lo,hi,.155,vast=k.nekvast(None,schouder=.6),na=22,massa=.2,buig=.25)
    return f
from haar import hoofddoek
KL={
'm0hd':lambda:persoon('m0hd',(.36,.44,.20),0,46,.93,[(AV,.42),(ZV,.58)],sim=rokpak(STOF((.40,.105,.13)),S1((.085,.095,.16),(.30,.27,.22),(.5,.12))),armen=VOOR,hoofd=(6,2,2),gew=.62,dek=lambda g:hoofddoek(g,STOF((.205,.040,.052),(.62,.47,.26),1,(.085,.22),vuil=.10),3,5,.15,1.),kleren=[('shoes03',)]),
# zes die niet wit zijn
'm0':lambda:persoon('m0',(.36,.44,.20),0,46,.93,[(AV,.42),(ZV,.58)],sim=rokpak(STOF((.40,.105,.13)),S1((.085,.095,.16),(.30,.27,.22),(.5,.12))),armen=VOOR,hoofd=(6,2,2),gew=.62,dek=lambda g:doekje(g,STOF((.10,.27,.27),(.52,.46,.34),4,(.55,1)),2),kleren=[('shoes03',)]),
'm2':lambda:persoon('m2',(.42,.42,.16),1,12,.80,[(ZM,.55),(AM,.45)],kleren=[('male_elegantsuit01',(.42,.52,1.0)),('shoes03',)],hoofd=(-4,-2,0),krul=dict(lengte=.16,lagen=8),armen=[((.012,-.15,.50),(.045,-.135,.420),None,None,'los'),((.03,.19,.52),(.135,.070,.555),(.6,-.6,.3),(.4,.5,.5),'boek')],var=.4),
'm3':lambda:persoon('m3',(.92,.04,.04),1,38,1.02,[(MA,.6),(ZM,.4)],kleren=[('male_casualsuit05',(1.0,.98,.90)),('shoes04',)],krul=dict(lengte=.09,lagen=6),hoofd=(5,0,0),var=-.5,gew=.55,tint=(1.02,1,.98)),
'm5':lambda:persoon('m5',(.34,.40,.26),0,27,.95,[(AV,.60),(ZV,.40)],kleren=[('female_casualsuit01',(1.05,.80,.36),dict(verz=.12,schoon=geen_logo)),('shoes05',)],haar='ponytail01',haarkl=(.030,.020,.015),hoofd=(-6,-1,-2),armen=[((.03,-.20,.52),(.110,-.045,.490),(.5,.85,.05),(.6,0,.7),'los'),((.012,.17,.50),(.035,.148,.418),None,None,'los')],var=.6),
'm8':lambda:persoon('m8',(.46,.36,.18),1,8,.68,[(ZM,.50),(AM,.50)],kleren=[('male_casualsuit06',(1.25,.62,.22)),('shoes06',)],krul=dict(lengte=.20,lagen=9),hoofd=(10,-4,3),mim={'mouth-corner-puller':.6}),
'm6':lambda:persoon('m6',(.30,.58,.12),1,64,.98,[('old_asian_male',.55),('old_african_male',.45)],sim=gewaad(STOF((.66,.635,.565),grof=.8,vuil=.08)),baard='grinsegold_full_beard',snor='grinsegold_moustache',baardkl=(.24,.235,.225),haarkl=(.16,.155,.15),dek=lambda g:kufi(g,STOF((.62,.59,.50),(.30,.24,.14),4,(.16,1))),armen=VOOR,hoofd=(-3,2,0),kleren=[('shoes03',)]),
# vier witte mensen
'm1':lambda:persoon('m1',(.04,.04,.92),1,55,1.04,[(OW,.55),('middleage_caucasian_male',.45)],kleren=[('male_casualsuit01',(1.18,1.05,.78),dict(verz=.6)),('fedora01',(.85,.66,.42)),('shoes01',)],baard='grinsegold_full_beard',snor='grinsegold_moustache',baardkl=(.20,.145,.090),haarkl=(.14,.10,.06),oog='blue',gew=.66,var=.5,hoofd=(4,0,0)),
'm4':lambda:persoon('m4',(.02,.06,.92),0,34,.97,[(WV,1)],kleren=[('female_elegantsuit01',(.72,.80,1.0),dict(verz=.6)),('shoes03',)],haar='long01',haarkl=(.30,.20,.10),oog='green',hoofd=(-3,0,2),armen=VOOR),
'm7':lambda:persoon('m7',(.02,.03,.95),1,68,1.0,[(OW,1)],kleren=[('male_elegantsuit01',(1.35,1.30,1.22)),('shoes04',)],haar='short02',haarkl=(.36,.355,.34),oog='blue',hoofd=(3,2,0),gew=.62,var=-.4),
'm9':lambda:persoon('m9',(.02,.03,.95),0,72,.92,[(OWV,1)],sim=rokpak(STOF((.30,.37,.43)),STOF((.21,.235,.28),(.42,.39,.32),2,(.36,.14)),zoom=.36,wijd=2.1),haar='bob02',haarkl=(.46,.45,.43),oog='blue',armen=VOOR,hoofd=(-5,3,0),gew=.62,kleren=[('shoes03',)])}
if __name__=='__main__':
    for n in sys.argv[1:]:t=time.time();KL[n]();print(n,round(time.time()-t),'s',flush=True)

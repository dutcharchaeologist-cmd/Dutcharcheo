import sys,klasmens_mo as K
from klasmens import *
import hand_mo as Hm
for n in sys.argv[1:]:
    p=K.L5 if n=='k5' else LL[n];V=vorm(p['ras'],.98,p['lft'],.45,.45,.5,.6,details=dict({'head/head-fat':.15},**p.get('det',{})),mimiek=p.get('mim',{}));g=Figuur(n,V,p['lang']);m=g.m;m.buig(**p['houd']);benen(m,p['pose'],p.get('var',0));m.hoofd(*p['hoofd']);q=p['lang']/m.K;c=lambda b:(lambda o:np.array([o[2]*q,(o[1]-m.y0)*q,-o[0]*q]).round(3))(m.P.punt(b))
    print(n,'schouder',c('upperarm01.R'))
    Hm.dijarmen(m,p['lang']) if n=='k5' else Hm.boekarmen(m,n,p['lang'])
    for z in('.R','.L'):
        print(z,'elleboog',c('lowerarm01'+z),'pols',c('wrist'+z),'toppen',[(lambda R,t,o:(lambda o:np.array([o[2]*q,(o[1]-m.y0)*q,-o[0]*q]).round(3).tolist())(R@o+t))(*m.P.M[f'finger{f}-3'+z],m.J[f'finger{f}-3'+z][1]) for f in(2,4)])
    if n!='k5':
        b=Hm.BK[n]
        for zij in(-1,1):
            H=handp=Hm.handpunten(m,zij,p['lang'],True);print('   met onderarm vrij',b.boven(H).min().round(4),'op bladzij',(b.boven(H)<.004).sum())

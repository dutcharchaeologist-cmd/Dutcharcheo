# mo: k5 zittend in gebed, k1 en k2 met de handen op het boek op schoot
import klasmens as Km
from klasmens import *
import hand_mo as Hm,inspect
LEEG={}
s=inspect.getsource(Km.leerling)
def r(a,b):
    global s;assert s.count(a)==1,a;s=s.replace(a,b)
r("g=Figuur(naam,V,lang);","g=Figuur(naam,V,lang);g.naam=naam+'mo';")
i=s.index("    for zij,(e,h,d,n,v) in zip((-1,1),armen):");j=s.index("    g.klaar()")
s=s[:i]+"    Hm.dijarmen(m,lang) if naam=='k5' else Hm.boekarmen(m,naam,lang)\n"+s[j:]
exec(s)
L5=dict(LL['k5'],houd=dict(rug=5),hoofd=(0,17,0))
KL={'k5mo':lambda:leerling('k5',**L5),'k1mo':lambda:leerling('k1',**LL['k1']),'k2mo':lambda:leerling('k2',**LL['k2'])}
if __name__=='__main__':
    for n in sys.argv[1:]:t=time.time();KL[n]();print(n,round(time.time()-t),'s',flush=True)

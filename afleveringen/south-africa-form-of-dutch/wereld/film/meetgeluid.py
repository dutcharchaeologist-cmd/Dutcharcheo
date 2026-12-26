# hoe hard zijn stem en omgeving per scene
import re,sys,numpy as np
src=open('mengen2.py').read().split("fo=int(.9*R)")[0];sys.argv=['x','/tmp/x.wav','0','66.29'];exec(src)
q=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
for n,a,b in (('macro',0,8),('woord',8,14),('klas',14.5,21.5),('kaart',22,27),('klas2',27.6,30),('afrikaans',30.3,32.8),('bord',33,36.8),('zes',37.2,41),('terug',41.3,47.3),('portret',47.7,50.2),('kind',50.4,52),('duik',52,55),('zee',55.5,66)):
    s=slice(int(a*R),int(b*R));print('%-10s stem %.0f  bed %.0f  tikken %.0f  verschil %.0f'%(n,q(v[s]),q((bed*duck[:,None])[s]),q(hit[s]),q(v[s])-q((bed*duck[:,None]+hit)[s])))

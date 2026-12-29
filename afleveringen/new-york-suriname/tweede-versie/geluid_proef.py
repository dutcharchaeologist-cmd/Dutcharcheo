# het geluid van het proefstuk, 0:00 tot 1:05. keuze van de maker: geen zee, geen wind, geen water, geen wapperende vlaggen en geen ping. alleen stem en voorwerpen
from geluidkern import *
VERBODEN={'zee','wind','schip','vlag','woud','kamer','lont','koper','ketting'}
begin(66)
teller=lambda t,duur,n,db=-20:[P('zwengel',t+duur*(i+.35)/n,db+rg.uniform(-2,1.5),.16,van=1.0+.41*i%6,fo=.07,snel=rg.uniform(.92,1.1)) for i in range(n)]
# A schilderij, jaarteller, haven
P('kaart',1.75,-29,2.4,van=.3,fo=1.,lp=5200)
for i in range(16):P('zwengel',1.35+i*.107,-31+.35*i,.13,van=.8+(.37*i)%8,fo=.06,snel=1.12-.012*i)
P('bons',3.18,-25,.4,lp=2400)
# C het dek: het kanon rolt naar voren
P('rol',8.22,-14,1.35,van=6.0,fi=.08,fo=.18,lp=2600);P('bons',9.36,-14,.6,lp=1500);P('touw',8.35,-27,1.0,van=.3,pan=-.3)
# D portretten
P('papval',11.78,-17,1.2);P('kaart',11.45,-29,.9,van=1.4,fo=.5);P('bons',12.95,-25,.3,lp=2600,pan=-.4);P('lijst',13.80,-18,.6);P('bons',13.82,-22,.4,lp=900)
# F en G het fort op de kaart en op de prent
P('kaart',19.0,-22,2.6,van=2.2,fo=1.2);P('pen',21.9,-22,1.25,van=.6,fo=.15);P('papval',23.88,-18,1.2,pan=.1);P('kaart',23.5,-28,1.2,van=4.6,fo=.6);P('pen',24.3,-22,1.25,van=1.9,fo=.15,pan=-.3)
# H het kanonschot op het schilderij
P('kanon',27.55,-15,3.9,fi=.004,fo=2.,lp=4200)
# I twee vlaggen
P('touw',33.25,-24,1.1,van=.2);P('touw',34.0,-24,1.3,van=1.0)
for t,p in((35.55,-.6),(36.15,.6)):P('bons',t,-25,.3,lp=2200,pan=p)
# J weegschaal: alleen een zachte houten plof als er iets in de schaal komt
teller(38.95,1.2,6,-17);P('bons',41.92,-17,.6,lp=1400,pan=-.5);P('bons',44.22,-17,.6,lp=1400,pan=.5);P('touw',44.8,-27,1.0,van=.4,pan=-.4);P('touw',45.4,-27,1.0,van=1.3,pan=.4);P('touw',46.4,-27,1.1,van=.8,pan=-.4)
# L de kaart van 1673
P('kaart',48.88,-21,2.8,van=3.0,fo=1.3)
# M terug naar 1664
teller(55.78,1.27,9,-17)
assert not VERBODEN&{r[1] for r in LOG},'verboden geluid gebruikt'
print('gebruikt:',sorted({r[1] for r in LOG}))
mix('mix_proef.wav','vo.wav',0,65.0)

# het geluid van het proefstuk, 0:00 tot 1:05
from geluidkern import *
begin(66)
teller=lambda t,duur,n,db=-20:[P('zwengel',t+duur*(i+.35)/n,db+rg.uniform(-2,1.5),.16,van=1.0+.41*i%6,fo=.07,snel=rg.uniform(.92,1.1)) for i in range(n)]
# A schilderij, jaarteller, haven
sfeer('zee',-.2,5.2,-30,.02,.25,van=30);sfeer('schip',0,2.6,-33,.02,1.2,van=20);P('dreun',0.,-20,4.5,fi=.25,fo=2.5,lp=260);P('kaart',1.75,-29,2.4,van=.3,fo=1.,lp=5200)
for i in range(16):P('zwengel',1.35+i*.107,-31+.35*i,.13,van=.8+(.37*i)%8,fo=.06,snel=1.12-.012*i)
P('bons',3.18,-25,.4,lp=2400);P('koper',3.2,-34,1.4,van=.05,fo=.8)
# B de vloot
sfeer('zee',5.08,8.2,-28,.10,.12,van=62);sfeer('schip',5.08,8.2,-29,.10,.12,van=48);sfeer('vlag',5.1,7.2,-31,.05,1.0,van=2,pan=.35);sfeer('wind',5.0,11.4,-34,.5,.3,van=12)
# C het dek: het kanon rolt naar voren
sfeer('schip',8.12,11.4,-24,.08,.15,van=70);sfeer('zee',8.1,11.4,-31,.1,.15,van=90);P('rol',8.22,-13,1.35,van=6.0,fi=.08,fo=.18,lp=2600);P('bons',9.36,-13,.6,lp=1500);P('touw',8.35,-25,1.0,van=.3,pan=-.3);P('dreun',9.36,-22,2.6,fi=.01,fo=1.4,lp=170);sfeer('lont',8.6,11.4,-41,.6,.2,van=3,pan=.3)
sfeer('kamer',11.3,65.5,-46,.3,.6,van=10)
# D portretten
P('papval',11.78,-17,1.2);P('kaart',11.45,-29,.9,van=1.4,fo=.5);P('koper',12.96,-24,1.2,van=.05,fo=.8,pan=-.4);P('bons',12.95,-25,.3,lp=2600,pan=-.4);P('lijst',13.80,-18,.6);P('bons',13.82,-22,.4,lp=900)
# E de jacht
sfeer('schip',16.28,19.1,-32,.12,.2,van=110);sfeer('zee',16.28,19.1,-32,.12,.2,van=10);sfeer('wind',16.28,19.1,-35,.2,.2,van=50)
# F en G het fort op de kaart en op de prent
P('kaart',19.0,-22,2.6,van=2.2,fo=1.2);P('pen',21.9,-22,1.25,van=.6,fo=.15);P('papval',23.88,-18,1.2,pan=.1);P('kaart',23.5,-28,1.2,van=4.6,fo=.6);P('pen',24.3,-22,1.25,van=1.9,fo=.15,pan=-.3)
# H het kanonschot op het schilderij
P('kanon',27.55,-15,3.9,fi=.004,fo=2.,lp=4200);sfeer('zee',27.6,31.4,-32,.3,.4,van=100);sfeer('schip',27.6,31.4,-34,.4,.5,van=30)
# I twee vlaggen
sfeer('vlag',31.35,36.0,-28,.15,1.4,van=6,pan=.1);P('touw',33.25,-22,1.1,van=.2);P('touw',34.0,-22,1.3,van=1.0);sfeer('wind',31.4,38.4,-36,.3,.4,van=80)
for t,p in((35.55,-.6),(36.15,.6)):P('koper',t,-27,1.1,van=.05,fo=.8,pan=p);P('bons',t,-26,.3,lp=2200,pan=p)
# J weegschaal
teller(38.95,1.2,6,-17);P('koper',40.2,-31,1.2,van=1.2,fo=.8);P('bons',41.92,-15,.6,lp=1700,pan=-.5);P('ketting',41.94,-20,2.6,van=.2,fo=1.2,pan=-.5);P('koper',41.93,-22,2.0,van=.05,fo=1.4,pan=-.4);P('bons',44.22,-15,.6,lp=1700,pan=.5);P('ketting',44.24,-20,3.0,van=3.4,fo=1.6,pan=.5);P('koper',44.23,-22,2.2,van=2.4,fo=1.5,pan=.4)
sfeer('vlag',44.7,46.9,-33,.2,.6,van=11);P('touw',44.8,-26,1.0,van=.4,pan=-.4);P('touw',45.4,-26,1.0,van=1.3,pan=.4);P('touw',46.4,-26,1.1,van=.8,pan=-.4);P('ketting',46.1,-30,2.6,van=4.6,fo=1.4)
# L de kaart van 1673, en New York eruit
P('kaart',48.88,-21,2.8,van=3.0,fo=1.3);sfeer('zee',49.6,53.2,-37,.8,.4,van=70);P('ketting',53.52,-17,2.2,van=.2,fo=1.3,pan=-.3);P('koper',53.5,-23,2.2,van=3.4,fo=1.5,pan=-.3);P('dreun',53.6,-23,2.4,fi=.2,fo=1.4,lp=200)
# M terug naar 1664, de Hudson
teller(55.78,1.27,9,-17);P('koper',57.1,-31,1.2,van=1.2,fo=.8);sfeer('woud',57.0,62.2,-29,1.2,.5,van=14);sfeer('wind',57.2,62.2,-35,1.,.4,van=100)
# O Nieuw-Amsterdam
sfeer('zee',61.9,65.6,-33,.4,.8,van=40);sfeer('schip',61.9,65.6,-34,.4,.8,van=140)
mix('mix_proef.wav','vo.wav',0,65.0)

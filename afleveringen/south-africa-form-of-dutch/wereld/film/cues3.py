# geluid bij versie 3. (geluid, filmtijd, begin in bestand, duur, dB, links/rechts, infade, uitfade, {extra})
L_=[(4.23,-.18,.92),(4.85,-.06,1.0),(5.75,.05,.95),(6.65,.16,1.04),(6.93,.28,.88)]   # letters landen: W A T R E (binnen het beeld van links naar rechts)
CUES=[('kamer',0,2,54.6,6,0,.05,1.4,dict(lus=1,bed=1)),
# 0-3 s: de stok schuift over vezels
('pen',.02,3.05,.95,-20,.1,.05,.3,dict(hi=2200)),('pen',.72,3.30,2.35,-14,-.2,.15,.35,dict(hi=2600)),
# tik op elke Arabische letter, precies op de klank; daarna landt de houten letter
*[('tik',t-.05,0,.28,-13,p,0,.12,dict(hi=3800,tempo=tp)) for t,p,tp in ((3.84,.15,.9),(4.46,.05,1.0),(5.36,-.05,.94),(6.26,-.15,1.06))],
*[('blok',t-.03,0,.33,-10.5,p,0,.08,dict(tempo=tp)) for t,p,tp in L_],
*[('blok',t+.10,0,.33,-25,p,0,.08,dict(tempo=tp*1.35)) for t,p,tp in L_],
# rimpel door de inkt bij het woord "water"
('druppel',7.16,5.75,1.3,-9,0,0,.7,dict(tempo=.82)),('rimpel',7.22,2.0,4.2,-17,0,.5,2.4,dict(lo=180,hi=5200)),
# de camera glijdt laag langs de inkt
('zucht_diep',8.5,2.2,2.6,-20,.15,1.0,1.4,dict(hi=1100)),('zucht_diep',10.5,16.6,2.2,-20,-.1,.8,1.2,dict(hi=1200)),
# "Dutch": de letters krijgen kleur, de stok streept aan
('pen',12.72,6.1,.95,-17,0,.1,.3,dict(hi=3000)),
# terug naar de klas
('zucht_diep',13.3,16.3,4.0,-18,0,1.6,1.8,dict(hi=1000)),
('klas',14.6,8,9.6,9,.1,2.6,3.0,dict(lo=160,hi=4200,bed=1)),('stof',16.2,3.0,2.6,15,-.2,.5,.8,dict(hi=5000)),('blad',18.15,0,1.4,-14,-.5,0,.4,dict(hi=6000)),('stof',19.8,8.0,2.4,14,.3,.4,.8,dict(hi=5000)),
# de kaart: donkerder, hout en touw
('zucht_diep',21.4,2.0,5.0,-18,0,1.8,2.4,dict(hi=900)),('pen',21.5,0,5.4,-20,-.1,.5,1.0,dict(hi=3400)),
('laag',21.8,6,7.4,-10,0,2.4,2.6,dict(hi=420,bed=1)),('romp',22.6,20,5.8,-2,.2,1.4,1.8,dict(hi=2600,bed=1)),('touw',24.4,3.2,3.2,-7,.25,.5,1.2,dict(hi=3600)),('zee',23.6,40,4.2,6,-.1,1.4,1.8,dict(hi=2400,bed=1)),
# terug bij de klas: zo spraken ze thuis
('klas',26.8,30,5.0,12,-.1,1.2,1.8,dict(lo=160,hi=4200,bed=1)),('zucht_diep',28.6,16.6,3.4,-17,.2,1.2,1.6,dict(hi=1300)),
('pen',29.85,3.3,3.4,-11,.2,.15,.4,dict(hi=4200)),
# het bord: kaal metaal, een buis die aangaat, verder stil
('metaal_laag',32.86,0,4.6,-11,0,0,3.0,dict(hi=1500)),('metaal',32.90,.93,.95,-15,0,0,.5,dict(hi=2400)),('buis_aan',32.95,.93,1.6,-12,.1,0,.5),('buis_zoem',33.35,3,10.0,-9,.1,.25,3.2,dict(bed=1,env=[(0,1),(3.4,1),(5.2,.35),(10,.05)])),('laag',32.9,20,5.4,-9,0,.8,2.4,dict(hi=300,bed=1)),
# zes mensen in het licht
*[('blok',37.34+.30*i,0,.33,-12,-.5+.19*i,0,.10,dict(tempo=.62+.03*i,hi=1700)) for i in range(6)],
('zucht_diep',40.9,2.4,4.6,-16,0,1.8,2.2,dict(hi=1000)),('klas',42.6,50,5.4,5,0,2.0,2.2,dict(lo=160,hi=3600,bed=1)),
# het portret valt neer
('zucht_diep',47.25,17.9,.9,-15,.4,.3,.3,dict(hi=1600)),('lijst',47.82,0,.79,-7,.4,0,.1,dict(tempo=.86)),('metaal',48.05,1.95,.9,-26,.4,0,.5,dict(hi=900)),
('zucht_diep',49.2,2.2,2.4,-19,-.1,1.0,1.2,dict(hi=1000)),('stof',50.1,11.0,1.7,18,0,.2,.7,dict(hi=5200)),
# het water komt eerst in het geluid, daarna pas in beeld
('rimpel',51.9,0,4.4,-15,0,2.2,1.0,dict(lo=120,env=[(0,.25),(1.4,.6),(2.6,1),(4.4,1)])),('zucht_diep',51.6,15.4,3.4,-13,0,1.8,.6,dict(hi=1400)),('rimpel',53.7,9.0,4.6,-9,.1,1.2,1.6,dict(lo=90)),
('duik',54.35,.42,2.6,-7,0,.25,1.4,dict(hi=5000)),('boven',55.95,0,2.0,-10,-.1,.08,.8),
('zee',54.6,3,11.7,14,0,2.2,.8,dict(bed=1)),('romp',56.2,10.6,10.1,-3,.1,1.8,.8,dict(bed=1)),('zeil',57.4,12.0,8.9,-11,.35,1.5,2.0,dict(bed=1)),('touw',58.2,12.5,4.2,-9,-.3,.6,1.4),('meeuwen',58.0,22,8.3,7,.2,2.2,1.0,dict(lo=500,bed=1)),
('duik',61.57,5.72,2.2,-9,-.15,0,1.2,dict(hi=6000)),('romp',61.62,22.1,2.0,-11,-.1,.02,1.0),('touw',63.3,5.0,2.6,-11,.3,.3,.8)]

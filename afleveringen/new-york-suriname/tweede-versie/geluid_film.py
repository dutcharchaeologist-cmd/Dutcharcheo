# geluid_film.py [vo] [uit] : het geluid van de hele film. keuze van de maker: geen zee, geen wind, geen water, geen wapperende vlaggen, geen ping.
# alleen de stem en zachte geluiden van voorwerpen op tafel, plus het kanon waar er echt geschoten wordt
import sys,re,json,geluidkern as gk
from geluidkern import *
gk.GD='geluid2/';VERBODEN={'zee','wind','schip','vlag','woud','kamer','lont','koper','ketting','teller'}
begin(790);S_=json.load(open(W+'shotlijst.json'));SHOT={(r['m'],r['id']):(r['t0'],r['t1']) for r in S_}
def tel(t0,t1,n,db=-18):
    n=int(min(max(n,4),(t1-t0)*9));[P('zwengel',t0+(t1-t0)*(i+.35)/n,db+rg.uniform(-2,1.5),.16,lp=3400,van=1.0+.41*i%6,fo=.07,snel=rg.uniform(.92,1.1)) for i in range(n)];P('bons',t1+.04,db-8,.35,lp=2200)
bord=lambda t,pan=0,db=-26:P('bons',t+.42,db+rg.uniform(-1,1),.3,lp=2400,pan=pan)
papier=lambda t,db=-19,pan=0:P('papval',t+.28,db+rg.uniform(-1,1),1.2,pan=pan)
pen=lambda t,d,db=-25,pan=0:P('pen',t,db+rg.uniform(-1,1),max(.35,min(1.3,d)),van=[.6,1.9,2.6][int(t*7)%3],fo=.15,pan=pan)
vlag_=lambda t,db=-26:(P('touw',t,db,1.1,van=.2),P('touw',t+.75,db,1.2,van=1.0))
def slag(t0,t1,n,db=-24):
    for i in range(n):
        t=t0+(t1-t0)*i/max(1,n-1)+rg.uniform(-.06,.06);P(['kanon','kanonlaag'][i%2],t,db+rg.uniform(-2.5,1),3.0,fi=.004,fo=1.6,lp=3800,pan=rg.uniform(-.5,.5),snel=rg.uniform(.9,1.1))
FL=json.load(open(W+'flitsen.json'))
def vuur(shot,db=-24):
    # elke knal valt op een vuurflits die echt in beeld is (tijden uit flitsen.py); flitsen binnen 0,09 s zijn samen een iets hardere knal
    G=[]
    for t,x in sorted(FL[shot]):
        if G and t-G[-1][0]<.09:G[-1][1].append(x)
        else:G.append([t,[x]])
    for i,(t,X) in enumerate(G):P(['kanon','kanonlaag'][i%2],t,db+min(3,1.5*(len(X)-1))+rg.uniform(-1.5,1),3.0,fi=.004,fo=1.6,lp=3800,pan=max(-.5,min(.5,(sum(X)/len(X)-640)/900)),snel=rg.uniform(.9,1.1))
# ---- 0:00 tot 1:05, gelijk aan het goedgekeurde proefstuk
P('kaart',1.75,-29,2.4,van=.3,fo=1.,lp=5200);[P('zwengel',1.35+i*.107,-31+.35*i,.13,lp=3400,van=.8+(.37*i)%8,fo=.06,snel=1.12-.012*i) for i in range(16)];P('bons',3.18,-25,.4,lp=2400)
P('rol',8.22,-14,1.35,van=6.0,fi=.08,fo=.18,lp=2600);P('bons',9.36,-14,.6,lp=1500);P('touw',8.35,-27,1.0,van=.3,pan=-.3)
P('papval',11.78,-17,1.2);P('kaart',11.45,-29,.9,van=1.4,fo=.5);P('bons',12.95,-25,.3,lp=2600,pan=-.4);P('lijst',13.80,-18,.4);P('bons',13.82,-22,.4,lp=900)
P('kaart',19.0,-22,2.6,van=2.2,fo=1.2);P('pen',21.9,-22,1.25,van=.6,fo=.15);P('papval',23.88,-18,1.2,pan=.1);P('kaart',23.5,-28,1.2,van=4.6,fo=.6);P('pen',24.3,-22,1.25,van=1.9,fo=.15,pan=-.3)
P('kanon',27.55,-15,3.9,fi=.004,fo=2.,lp=4200);P('touw',33.25,-24,1.1,van=.2);P('touw',34.0,-24,1.3,van=1.0)
for t,p in((35.55,-.6),(36.15,.6)):P('bons',t,-25,.3,lp=2200,pan=p)
tel(38.95,40.15,6,-17);P('bons',41.92,-17,.6,lp=1400,pan=-.5);P('bons',44.22,-17,.6,lp=1400,pan=.5);[P('touw',t,-27,1.0,van=v,pan=p) for t,v,p in((44.8,.4,-.4),(45.4,1.3,.4),(46.4,.8,-.4))]
P('kaart',48.88,-21,2.8,van=3.0,fo=1.3);tel(55.78,57.05,9,-17);papier(60.92,-20,.3)
# ---- alles wat uit de scènes zelf af te lezen is: jaartellers, naambordjes, vallend papier
EIGEN={(3,'HA'),(9,'MK'),(9,'KH'),(9,'WO')}
for n in range(3,13):
    s=open(W+f'p{n}.js').read()
    for m in re.finditer(r"J[A-Z]=\[\[([\d.]+),([\d.]+),(\d+),(\d+)\]",s):
        a,b,x,y=float(m[1]),float(m[2]),int(m[3]),int(m[4])
        if a>60 and x!=y:tel(a,b,abs(y-x),-18)
    for m in re.finditer(r"t0:([\d.]+),(?:t1:[\d.]+,)?shots:\['(\w+)'",s):
        t=float(m[1]);a,b=SHOT.get((n,m[2]),(0,0))
        if a-.35<t<b:bord(max(t,a-.3),pan=rg.uniform(-.3,.3))
    for m in re.finditer(r"\{id:'(\w+)'[^}]*?op:([\d.]+)",s):
        if (n,m[1]) not in EIGEN:papier(float(m[2]),-20)
# ---- scène voor scène
P('kaart',65.0,-25,2.4,van=.3,fo=1.,lp=5200);P('hout',66.9,-27,.8,lp=2600);P('kaart',68.45,-24,1.6,van=2.2,fo=.8);[pen(t,d,-26) for t,d in((69.0,1.3),(70.4,1.2),(71.8,1.3),(73.55,.95),(75.3,.6),(75.9,.6),(79.0,1.3),(95.2,1.2),(99.6,1.2),(102.5,1.2))];papier(84.9,-20);pen(87.45,.4,-27);pen(87.85,.6,-27);pen(88.45,.4,-27)
pen(122.9,.8);pen(124.4,1.0);[P('bons',125.80+i*.098,-30+rg.uniform(-2,1),.18,lp=900,pan=-.4+.08*i) for i in range(11)];P('scheur',163.38,-17,1.6,fo=.4);vlag_(205.9);P('hout',208.35,-25,1.0,lp=3000);pen(193.4,1.3)
pen(239.0,.9);pen(239.9,.8);pen(240.7,1.0);pen(241.9,.9);pen(255.1,1.3,-27);pen(256.5,1.3,-27);pen(259.0,1.3,-27);pen(260.4,1.3,-27);[pen(271.1+i*.55,.5,-27) for i in range(4)];vuur('6O',-24);vlag_(319.5,-28);pen(339.1,1.1,-27)
[pen(t,d,-26) for t,d in((351.6,1.0),(355.2,.6),(355.95,.65),(356.7,.4),(357.38,.57),(361.4,1.0),(367.7,1.0),(418.75,.9),(420.4,1.2),(424.2,1.2))];P('stempel',369.50,-15,.8,van=0,fo=.3);P('bons',369.53,-20,.4,lp=1200);vlag_(394.0,-28);[pen(400.6+i*.35,.35,-24) for i in range(5)];vlag_(430.0)
P('kaart',454.1,-26,1.8,van=.3,fo=1.,lp=5200);slag(475.7,477.8,6,-25);pen(487.2,1.3);P('kanonlaag',500.92,-14,3.6,fi=.004,fo=2.,lp=4200);vuur('8O',-23);vuur('8P',-23);vlag_(512.0);P('hout',523.65,-25,1.0,lp=3000);P('bons',524.6,-24,.3,lp=2200)
pen(532.5,1.3);pen(533.8,1.2);[pen(536.5+i*.28,.35,-29) for i in range(9)];[P('bons',553.05+i*.13,-27+rg.uniform(-2,1),.2,lp=1000,pan=.4) for i in range(9)];P('hout',556.68,-23,1.0,lp=3500,pan=-.3);[P('bons',557.63+i*.12,-20+rg.uniform(-1,1),.45,lp=1500) for i in range(4)];P('bons',558.72,-24,.3,lp=2600,pan=.3);P('hout',559.52,-24,1.0,lp=3000,pan=.4)
pen(573.9,1.0);pen(574.9,.8);pen(582.0,.8,-26);pen(582.4,.8,-26);pen(596.0,1.2);pen(605.6,1.3);pen(611.2,.9);pen(611.9,.9);vlag_(625.3);P('hout',628.65,-25,1.0,lp=3000);P('bons',629.7,-24,.3,lp=2200);vlag_(645.0)
[P('bons',676.75+i*.16,-27+rg.uniform(-2,1),.2,lp=1000,pan=-.4) for i in range(9)];pen(682.0,.8);pen(683.0,.7);[P('bons',687.57+i*.35,-23,.4,lp=1400,pan=[-.5,0,.5][i]) for i in range(3)]
pen(722.4,1.3);pen(735.2,1.0);pen(747.9,.6);pen(748.5,.9);pen(766.6,.9)
gebruikt={r[1] for r in LOG};assert not VERBODEN&gebruikt,VERBODEN&gebruikt
print('gebruikt:',sorted(gebruikt),len(LOG),'plaatsingen')
mix(sys.argv[2] if len(sys.argv)>2 else 'mix_film.wav',sys.argv[1] if len(sys.argv)>1 else 'vo2.wav',0,790.0)
import csv
with open(W+'geluidslijst_film.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['start (s)','geluid','duur (s)','niveau (dB)']);[w.writerow(r) for r in sorted(LOG)]

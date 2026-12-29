# geluidfilm.py : alle geluiden van de hele film, op tijd van stem en beeld. maakt twee losse sporen (sfeer en effecten) en de geluidslijst
import numpy as np,subprocess,sys,json,re,csv
from scipy.signal import butter,sosfilt
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');G='geluid2/';SR=48000;DUUR=768.
ZZ=json.load(open(D+'zinnen.json'));z=lambda i:ZZ[i]['van'];e=lambda i:ZZ[i]['tot'];rg=np.random.default_rng(1667)
C={};LOG=[];n_=int(DUUR*SR)+SR*4;SP={'sfeer':np.zeros((n_,2),np.float32),'effect':np.zeros((n_,2),np.float32)}
AMB={'stad','haven','dorp','woud','kamer','wind','riet','roei','schip','boeg','vuur','kook','vloed','klok','klokken','nacht','beek','projector','gracht','meeuw','koets','menigte','zeeslag','mars','paarden','rommel','molen','roffel'}
def lees(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',D+G+n+'.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def luid(x):
    s=butter(2,[60,12000],'band',fs=SR,output='sos');y=sosfilt(s,x.mean(1));b=int(.2*SR);q=[np.sqrt((y[i:i+b]**2).mean()) for i in range(0,max(1,len(y)-b),b)] or [np.sqrt((y**2).mean())];return 20*np.log10(np.percentile(q,70)+1e-9)
def zet(n,t,dur,db,fi=.05,fo=.4,van=0,lp=0,hp=0,pan=0,snel=1.,piek=False,om=False):
    if n not in C:C[n]=lees(n)
    b=C[n];x=b[int(van*SR):int((van+dur*snel)*SR)].copy()
    if len(x)<200:print('LEEG',n,t);return
    LOG.append((round(t,2),n,round(min(dur,len(x)/SR/snel),2),round(db,1)))
    if om:x=x[::-1].copy()
    if snel!=1:i=np.arange(0,len(x)-1,snel);x=np.stack([np.interp(i,np.arange(len(x)),x[:,k]) for k in(0,1)],1).astype(np.float32)
    if lp:x=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),x,axis=0).astype(np.float32)
    if hp:x=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),x,axis=0).astype(np.float32)
    g=10**((db-(20*np.log10(np.abs(x).max()+1e-9) if piek else luid(x)))/20)
    if not piek:c=10**((db+12)/20)/g;x=c*np.tanh(x/c)
    v=np.ones(len(x),np.float32);a,b_=min(int(fi*SR),len(x)),min(int(fo*SR),len(x));v[:a]=np.sin(np.linspace(0,np.pi/2,max(a,1)))[:a];v[len(v)-b_:]*=np.cos(np.linspace(0,np.pi/2,b_))
    x=x*(g*v)[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)],np.float32)*1.414;M=SP['sfeer' if n in AMB else 'effect'];i=int(t*SR);j=min(len(M),i+len(x))
    if i>=0:M[i:j]+=x[:j-i]
P=lambda n,t,db,dur=1.5,**k:zet(n,t,dur,db,piek=True,fi=.004,**k)          # een enkel geluid, op piek
def sfeer(n,a,b,db,fi=.9,fo=1.1,**k):zet(n,a,b-a,db,fi=fi,fo=fo,**k)       # achtergrond van a tot b
pen=lambda t,dur,db=-25,van=0,**k:zet('pen',t,dur,db,piek=True,fi=.05,fo=.2,van=van%24,**k)
valt=lambda t,db=-20,pan=0:P('papval',t+.40,db,1.3,pan=pan)                # papier dat neerkomt, t = moment van loslaten
def blokken(t,duur,n,a=-35,b=-26):
    for i in range(n):P('blok',t+duur*(i/n)**.85+rg.uniform(0,.04),rg.uniform(a,b),.4,fo=.12,snel=rg.uniform(.85,1.7),hp=220,pan=rg.uniform(-.7,.7))
def bord(t,db=-20,pan=0):P('bons',t,db,.5,lp=2600,pan=pan,fo=.25);P('lijst',t-.02,db-5,1.1,pan=pan)
# ---- opening (zelfde als de goedgekeurde opening)
T=re.search(r'TIJD=window\.TIJD\|\|\{([^}]*)\}',open(D+'opening.js').read())[1];Z={k:float(v) for k,v in re.findall(r'(\w+):([\d.]+)',T)};h,s,v,j,b,q,o,x=Z['horizon'],Z['suriname'],Z['verhaal'],Z['jaar'],Z['beide'],Z['vraag'],Z['ogen'],Z['stuk']
sfeer('stad',0,5.6,-27,.03,2.2,van=20);zet('hoorn',.9,5.5,-33,.1,2.5,lp=1100,pan=.35)
P('rommel',h-.45,-17,4.6,van=4,lp=260,fo=2.);P('papier1',h+.25,-16,3.5,fo=.8,pan=-.25);P('papier2',h+1.0,-17,4.3,fo=1.2,pan=.25);blokken(h+1.35,2.1,34)
sfeer('haven',h+1.9,s+1.0,-29,1.4,1.2,van=31);sfeer('dorp',h+2.5,s+1.2,-29,1.0,1.2,van=44)
sfeer('wind',s+.1,s+3.7,-32,.8,1.2,van=30);P('papier2',s+.8,-24,3.6,fo=1.2,pan=.2);P('lijst',s+2.45,-17,1.2,pan=.3);P('bons',s+2.82,-19,.5,lp=1400,pan=.3)
sfeer('woud',s+3.0,v+2.4,-24,1.3,1.7,van=62);sfeer('roei',s+3.4,v+1.8,-27,1.2,1.5,van=22);sfeer('haven',s+3.6,v+1.6,-36,1.2,1.4,van=80,lp=2600)
P('papier1',v+2.1,-26,3.4,fo=1.,pan=-.3);P('lijst',v+2.95,-19,1.2,pan=-.5);P('bons',v+3.32,-21,.5,lp=1400,pan=-.5);pen(v+3.1,1.7,-22,2.2);P('bons',v+3.55,-27,.5,lp=900,pan=.5);P('bons',v+3.75,-27,.5,lp=900,pan=-.5)
P('bons',j+.40,-13,.55,lp=2600);P('stempel',j+.40,-17,1.0);P('rommel',j+.41,-20,1.1,van=12,lp=130,fo=.9);P('papier1',j+.86,-32,1.2,van=.6)
P('touw',b-1.25,-26,1.2,pan=-.45,van=.5);P('touw',b-.80,-27,1.1,pan=.45,van=2.2);sfeer('vlag',b-.7,b+1.7,-37,.3,1.6,pan=-.35,van=3);sfeer('vlag',b-.3,b+1.9,-37,.3,1.6,pan=.35,van=9)
P('papier1',x+.05,-24,1.0,van=1.2);P('papval',x+.45,-17,1.3);P('bons',x+.64,-19,.55,lp=1100,pan=-.12);P('papier1',x+.80,-27,2.0,van=.5,fo=.9);pen(q+.35,1.7,-23,6.2)
# ---- kamertoon onder alles wat op de tafel gebeurt
for a,b_ in((v+1.6,164),(213.5,454),(480,768)):
    t=a
    while t<b_:sfeer('kamer',t,min(b_,t+110),-47,1.5,2.,van=rg.uniform(0,5));t+=108
# ---- 2: twee forten, Nieuw-Amsterdam, de hoed
pen(z(13)+2.1,1.9,-25,3);pen(z(14)+.4,2.0,-26,9);P('papier1',49.6,-25,1.4);valt(49.9,-19);valt(50.5,-22,.3);pen(z(15)+.5,2.2,-29,14)
P('rommel',z(16)+.2,-23,3.6,van=8,lp=240,fo=2.);P('papier1',z(16)+.3,-20,2.6,pan=-.2);blokken(z(16)+2.0,z(17)-z(16)-1.2,38);sfeer('haven',z(16)+2.2,z(20)+3.4,-31,1.6,1.4,van=20);sfeer('dorp',z(17)-.5,z(20)+3.0,-30,1.2,1.4,van=70);sfeer('gracht',z(17)+3.6,z(18)-.2,-29,.8,.9,van=2);sfeer('meeuw',z(18)-.6,z(19)+1.6,-36,.8,1.2,van=6)
bord(z(18)+.45,-22);P('papier2',z(20)+2.3,-25,2.4);pen(z(20)+4.6,1.6,-25,2);pen(z(20)+6.3,1.6,-25,12);P('bons',z(22)+.12,-21,.5,lp=700)
pen(z(23)+.6,2.6,-25,5);sfeer('beek',z(23)+1.4,z(24)+1.9,-31,.8,1.,van=40);sfeer('projector',z(23)+1.4,z(24)+1.7,-38,.6,.8,van=12);sfeer('schip',z(24)+1.2,z(24)+4.0,-37,.8,1.,van=20)
# ---- 3: de hertog van York
for a,k in((z(28)-.1,1),(z(29)-.1,5),(z(30)+.3,9)):zet('gracht',a,1.5,-33,.15,.6,van=k)
P('papier1',z(30)+1.6,-24,2.2);blokken(z(30)+2.4,1.5,18,-37,-29);sfeer('haven',z(30)+2.4,z(31)+1.2,-33,.9,1.2,van=60);valt(z(31)+1.35,-27,-.1);valt(z(31)+4.4,-20,.2);pen(z(32)+1.5,1.0,-25,4);pen(z(33)-.95,.55,-25,11)
for i in range(20):P('bons',z(33)+.87+i*.066,rg.uniform(-33,-26),.4,lp=520,pan=rg.uniform(-.5,.5),snel=rg.uniform(.8,1.3))
sfeer('haven',z(34)+1.2,z(36)+.5,-33,1.,1.2,van=90);bord(z(30)+4.4,-26);P('papier2',z(35)+.6,-27,2.2)
sfeer('haven',z(37)+1.8,z(38)+1.6,-31,.8,1.,van=120);sfeer('schip',z(38)+.4,z(39)+1.2,-32,.9,1.1,van=55);sfeer('koets',z(39)+1.0,e(39)+.5,-35,.8,1.,van=30);valt(z(38)+1.5,-27,.4);pen(z(40)+2.0,1.0,-25,8);pen(z(40)+3.0,1.0,-25,18)
sfeer('schip',z(41)+.7,z(42)+.5,-26,1.2,1.3,van=88);sfeer('wind',z(41)+.7,z(42)+.8,-36,1.,1.2,van=60);sfeer('haven',z(42)+.6,164.6,-33,1.,1.2,van=150);bord(z(42)+1.6,-26)
# ---- 4: de kamer aan het water
sfeer('boeg',163.0,167.6,-28,1.2,.9,van=10);sfeer('meeuw',163.6,167.4,-36,1.,1.1,van=22);sfeer('gracht',166.9,186,-36,.8,1.5,lp=1500);sfeer('gracht',185,204,-36,1.5,1.5,lp=1500,van=1);sfeer('gracht',203,213.4,-36,1.5,1.,lp=1500,van=4);sfeer('kamer',167,213.6,-42,1.,1.,van=30);sfeer('klok',168.2,213.2,-39,2.,1.2,van=5)
P('musket',z(44)+5.2,-23,2.0,van=1.0,fo=.6);valt(180.3,-22,-.2);valt(179.9,-23,.25);P('scheur',z(48)+1.15,-19,1.5,van=.3,fo=.4);P('papier1',z(49)+1.7,-22,2.4,pan=.2)
sfeer('schip',z(50)+.4,z(52)+.2,-31,1.4,1.6,van=10,lp=3000);P('anker',z(50)+3.9,-27,3.4,van=1.5,fo=1.4,lp=2600,pan=.2);valt(200.8,-20);pen(z(53)+1.8,1.3,-24,6)
sfeer('boeg',212.7,216.0,-27,.7,1.4,van=44);sfeer('haven',213.6,221.0,-32,1.2,1.6,van=5);P('touw',217.4,-23,1.6,van=.4);sfeer('vlag',217.8,220.2,-27,.4,1.2,van=5);bord(221.25,-18)
for i in range(7):
    P('trom',z(55)+.1+i*.86,-19-i*.7,1.3,van=5.67 if i%2==0 else 8.74,lp=2200,pan=.15,fo=.8)
    if i in(1,3,5):zet('roffel',z(55)+.42+i*.86,.46,-31-i,.2,.1,van=7.5,lp=2600,pan=.15)
# ---- 5: suiker
P('papier2',225.3,-25,2.4);sfeer('wind',z(58)+2.4,z(60)+2.0,-37,1.2,1.4,van=15);sfeer('vlag',z(59)+.2,z(60)+3.2,-33,.8,1.2,van=12);pen(z(60)+1.2,1.7,-25,7);sfeer('woud',z(60)+4.0,z(61)+1.3,-28,.9,1.1,van=20);valt(z(60)+4.05,-24,-.2);valt(z(60)+4.65,-24,.2)
sfeer('kook',z(61)+.9,z(61)+4.8,-34,.8,.9,van=20);P('papier1',z(61)+4.9,-27,2.0);sfeer('riet',z(62)+.8,z(62)+4.8,-25,.7,.9);sfeer('projector',z(62)+.9,z(62)+4.4,-38,.6,.8,van=40)
sfeer('molen',z(61)+1.0,z(63)+1.6,-30,1.4,.5,van=22,lp=2600);sfeer('vuur',z(62)+3.0,z(65)+1.5,-24,1.3,1.4,van=15);sfeer('kook',z(62)+3.4,z(65)+1.2,-31,1.2,1.2,van=44);sfeer('nacht',z(62)+3.6,z(65)+1.4,-32,1.6,1.4,van=30)
for i in range(4):pen(z(63)+1.9+i*.75,.7,-25,3+i*5)
valt(z(66)+.22,-25);sfeer('vuur',z(67)+.1,z(67)+1.8,-28,.5,.7,van=70);sfeer('menigte',z(67)+.1,z(67)+1.8,-38,.5,.7,van=20);blokken(z(67)+1.35,1.3,30,-34,-26);pen(z(68)+1.3,.9,-25,2);
# ---- 6: Evertsen, Zeeland, de aanval op Suriname
sfeer('zeeslag',z(69)+2.4,e(69)+1.2,-28,1.0,1.3,van=12);sfeer('schip',z(69)+2.6,e(69)+1.2,-37,.9,1.2,van=30);P('bons',z(72)+.67,-23,.5,lp=700,pan=-.2);valt(z(72)+3.8,-23,.2)
for a,d,k in((1.45,.9,4),(2.4,.95,10),(3.4,1.2,17)):pen(z(73)+a,d,-25,k)
for a,g,k in((1.25,-17,1.),(1.6,-18,1.12),(2.0,-18,.92),(2.4,-20,1.05)):P('munten',z(74)+a,g,1.6,snel=k,pan=rg.uniform(-.4,.4))
P('munt',z(74)+2.9,-26,1.4);sfeer('haven',z(75)+1.0,z(76)+.6,-28,.9,1.1,van=100);sfeer('meeuw',z(75)+1.2,z(76)+.4,-35,.8,1.,van=40);sfeer('schip',z(76)+.5,z(77)+1.6,-31,1.2,1.4,van=120);sfeer('boeg',z(76)+.8,z(77)+1.6,-33,1.2,1.4,van=70);sfeer('woud',z(77)+.6,z(79)+.4,-34,1.2,1.2,van=90)
sfeer('zeeslag',z(79)+.1,z(80)+.6,-24,.4,1.6,van=30)
for a,g,p_ in((.45,-13,-.4),(1.5,-15,.3),(2.7,-14,-.2),(3.9,-16,.4)):P('kanon_ver',z(79)+a,g,4.,pan=p_,fo=2.)
sfeer('woud',z(80)+.7,e(81)+.9,-25,.9,1.3,van=130);valt(z(81)+1.2,-27,-.3);bord(z(83)-.05,-21);sfeer('vlag',z(82)+.4,z(84)+1.,-31,.7,1.2,van=2)
# ---- 7: Breda
sfeer('vlag',z(84)+.3,z(87)+.2,-32,.8,1.2,van=8);pen(z(87)-.1,1.6,-24,4);valt(z(88)+1.7,-25,-.4);valt(z(89)+.9,-25,.2);sfeer('menigte',z(89)+1.8,z(90)+.7,-36,.7,.9,van=60,lp=2500)
for a,d,k in((z(90)+.9,1.1,3),(z(93)+.2,1.0,9)):pen(a,d,-25,k)
P('boek',z(90)+.35,-24,2.2,pan=-.2);P('blad',z(91)+1.0,-17,.9);P('blad',z(92)+.55,-18,.9,pan=.2);P('papier1',z(93)+.30,-23,1.6,pan=.35);P('sluiter',z(94)+1.40,-15,1.0);pen(z(96)+.6,1.1,-24,5);pen(z(98)+.9,1.1,-24,13);sfeer('wind',z(100)+.6,z(101)+.3,-34,.7,.12,van=80);P('ijs',z(101)+.15,-18,3.4,van=1.,fo=1.2)
sfeer('zeeslag',z(102)+2.3,z(104)+.6,-24,.5,1.8,van=60)
for a,g,p_ in((2.7,-13,.4),(3.9,-15,-.3),(5.2,-14,.2)):P('kanon_ver',z(102)+a,g,4.,pan=p_,fo=2.)
P('touw',z(104)-.4,-22,1.6,van=.6);sfeer('vlag',z(104)-.1,z(106)+.2,-29,.4,1.3,van=14);P('touw',e(109)-1.9,-22,1.6,van=2.2);sfeer('vlag',e(109)-1.6,z(110)+.8,-28,.4,.9,van=6);valt(z(110)-.4,-21);valt(z(110)+.8,-24,-.3);pen(z(111)+1.5,3.4,-26,1);pen(z(112)+.2,.8,-26,8);pen(z(113)+.2,1.7,-26,12)
# ---- 9: 1672, het raam, de aanval
P('sluiter',z(115)+1.55,-15,1.0);sfeer('zeeslag',z(116)+.6,e(116)+.7,-31,.7,.9,van=80);P('bons',z(116)+1.12,-26,.5,lp=2200,pan=-.25);P('bons',z(116)+2.82,-23,.5,lp=2200,pan=.2);sfeer('paarden',z(117)+.5,z(117)+3.7,-22,.7,1.,van=3.5);sfeer('menigte',z(117)+.6,z(117)+3.5,-37,.6,.9,van=100);sfeer('vloed',z(117)+3.0,e(117)+1.0,-24,.7,1.,van=30);sfeer('projector',z(117)+3.3,e(117)+.8,-39,.5,.7,van=90)
sfeer('wind',z(118)+.3,z(119)+1.6,-34,.8,1.2,van=110);P('papier1',z(118)+1.1,-24,2.);blokken(z(118)+1.7,1.1,16,-37,-30);sfeer('boeg',z(119)+.9,z(120)+1.3,-27,1.1,.8,van=80);sfeer('schip',z(119)+1.5,z(121)+1.8,-31,1.,1.6,van=30)
a=z(120)+.9;sfeer('kamer',a,z(126)+1.,-42,.8,.8,van=8);sfeer('klok',a+.6,z(126)+.8,-39,1.6,.9,van=30);sfeer('gracht',a,a+19,-36,.8,1.4,lp=1500);sfeer('gracht',a+18,z(126)+1.,-36,1.4,.8,lp=1500,van=3)
pen(z(125)+.5,.9,-25,4);pen(z(125)+2.9,.8,-25,15);sfeer('boeg',z(126)+.7,z(128)+.9,-27,.7,1.4,van=100);sfeer('haven',z(127)-.4,z(128)+1.6,-32,1.,1.2,van=40);sfeer('roei',z(128)+.1,z(129)+.4,-23,.8,.9,van=30);sfeer('schip',z(129)-.4,z(132)+1.2,-28,1.,1.4,van=60);sfeer('boeg',z(129)-.4,z(132)+.6,-35,1.,1.,van=20)
P('papier1',z(129)+2.2,-24,2.2,fo=.8);P('zand',z(130)+.1,-24,3.,fo=.8)
sfeer('zeeslag',z(131)+.25,z(134)+.8,-21,.15,2.4,van=6)
for t_,n,g,p_ in((.36,'kanon_dicht',-9,.1),(.80,'kanon_ver',-12,-.5),(1.20,'kanon_dicht',-11,.45),(1.95,'kanon_ver',-12,-.2),(2.5,'kanon_ver',-13,.5),(3.2,'kanon_ver',-14,-.4),(4.1,'kanon_ver',-16,.2)):P(n,z(131)+t_,g,4.6,pan=p_,fo=2.4)
sfeer('mars',z(133)-.1,z(134)+2.4,-24,.5,1.6,van=4);sfeer('roepen',z(133)+.05,z(133)+4.5,-28,.3,1.4);P('touw',z(134)+.9,-21,1.6,van=.4);sfeer('vlag',z(134)+1.2,z(135)+.4,-26,.5,1.1,van=3);bord(z(134)+3.0,-23);bord(z(135)+1.42,-17)
sfeer('boeg',z(136)+.6,z(138)-1.0,-31,1.,1.1,van=120);sfeer('schip',z(136)+.7,z(138)-1.0,-34,1.,1.1,van=140);bord(z(137)+.2,-19);P('papier2',z(138)-1.9,-25,2.2)
# ---- 10: teruggeven
sfeer('wind',z(138)-.6,z(142)-.2,-36,1.2,1.3,van=50);P('stempel',z(138)+.75,-23,1.);pen(z(141)+.1,1.6,-24,3);sfeer('schip',z(142)+.2,e(142)+.2,-31,.7,.9,van=100);sfeer('boeg',z(142)+.2,e(142)+.2,-33,.7,.9,van=50)
for a,g,k in((1.1,-17,1.),(1.5,-18,.9),(1.85,-20,1.1)):P('munten',z(142)+a,g,1.6,snel=k)
for i in range(7):P('munt',z(143)+1.35+i*.17,rg.uniform(-27,-22),.9,snel=rg.uniform(1.,1.4),pan=rg.uniform(-.3,.5))
P('musket',z(144)+.45,-20,1.4,van=2.);
for i in range(5):P('bons',z(144)+1.22+i*.10,rg.uniform(-20,-16),.6,lp=1500,snel=rg.uniform(.75,1.),pan=.1*i-.2)
P('blok',z(144)+2.3,-22,.4,snel=.8);sfeer('schip',z(145)-.4,e(145)+.4,-31,1.,1.1,van=20);sfeer('boeg',z(145)-.4,e(145)+.4,-33,1.,1.1,van=30);P('papier1',z(145)+2.7,-20,1.6);sfeer('menigte',z(146)+.6,e(146)+.3,-35,.7,.9,van=80);sfeer('paarden',z(146)+.6,e(146)+.3,-31,.7,.9,van=2)
P('bons',z(147)+.35,-24,.5,lp=2200,pan=-.3);P('bons',z(147)+.42,-25,.5,lp=2200,pan=.3);pen(z(147)-.05,.9,-25,6);P('bons',z(147)+1.8,-22,.5,lp=2200,pan=-.3);sfeer('menigte',z(148)+.5,z(148)+3.6,-32,.7,1.,van=110,lp=3200);pen(z(149)+.4,1.3,-24,5);pen(z(149)+2.0,1.0,-24,16);valt(z(149)+2.35,-20)
for a,g,k in((1.95,-17,1.),(2.3,-18,.92),(2.7,-19,1.08)):P('munten',z(150)+a,g,1.6,snel=k)
sfeer('vlag',z(151)+1.0,z(153)+.6,-29,.8,1.2,van=10);sfeer('woud',z(151)+1.0,z(153)+.6,-35,.8,1.2,van=10)
# ---- 11: Westminster
sfeer('menigte',z(153)+1.0,z(154)+.4,-37,.6,.8,van=30,lp=2500);P('papier1',z(154)+.7,-27,1.8);pen(z(154)+.9,.9,-26,4);P('ijs',z(155)+.55,-23,1.7,van=8.,fo=.6);sfeer('projector',z(156)+.0,z(156)+1.4,-29,.2,.5,van=20,snel=1.9);P('boek',z(157)+.2,-24,2.2,pan=.2);P('blad',z(157)+.75,-17,.9);pen(z(157)+1.0,.9,-25,9);valt(z(157)+2.05,-20);pen(z(160)-.5,.9,-24,3);pen(z(162)-.5,.9,-24,12)
P('papier1',z(162)+.3,-25,2.);sfeer('haven',z(162)+1.2,z(164)+.6,-32,.9,1.,van=10);P('touw',z(163)+1.30,-22,1.5,van=.4);sfeer('vlag',z(163)+1.9,e(163)+.6,-29,.4,.6,van=9);bord(e(163)+.35,-17);sfeer('haven',z(166)+.8,z(167)+.1,-33,.9,1.,van=60);sfeer('meeuw',z(166)+.9,e(166),-37,.8,1.,van=10);pen(z(166)+2.35,.95,-25,7);sfeer('schip',e(166)-.8,z(167)+1.0,-32,.7,.9,van=70);P('munt',z(167)+.45,-15,1.8,snel=.62);valt(z(167)+1.15,-22,.2)
sfeer('wind',z(169)+.4,z(172)+.4,-36,1.,1.1,van=140);pen(z(169)+1.4,1.4,-24,2);pen(z(170)-.1,1.4,-24,12);P('blad',z(172)+.55,-19,.9,pan=-.3);P('blad',z(172)+1.0,-19,.9,pan=.3);valt(z(171)+.75,-23,-.3);valt(z(171)+1.05,-23,.3);P('ijs',z(173)+.45,-24,1.2,van=8.,fo=.5);sfeer('projector',z(174)-.05,z(174)+1.2,-30,.2,.5,van=20,snel=1.9)
sfeer('stad',z(175)+.6,z(176)+1.5,-29,1.1,1.,van=40);zet('hoorn',z(175)+1.0,4.4,-34,.4,2.,lp=1300,pan=.3);P('papval',z(176)+1.75,-19,1.3);sfeer('haven',z(176)+1.3,z(178)-.2,-31,1.1,1.6,van=20);sfeer('schip',z(177)+1.4,z(178)+.2,-32,1.5,1.6,van=90);sfeer('wind',z(177)+.4,z(178)+.4,-35,1.2,1.4,van=20)
P('kanon_ver',z(177)+4.5,-21,4.5,pan=-.4,fo=2.4,lp=1800);P('kanon_ver',z(177)+6.1,-23,4.5,pan=.2,fo=2.4,lp=1600);P('papier2',z(178)+1.0,-27,2.2);pen(z(178)+2.6,1.5,-25,4);valt(z(178)+3.75,-20);P('papier1',z(179)-.95,-25,1.2,pan=.3);sfeer('vlag',e(179)+1.6,z(181)+.4,-29,.8,1.0,van=2)
# ---- 12: verkocht, en Amsterdam
sfeer('wind',z(180)+.4,z(182)+.2,-37,1.,1.1,van=70);sfeer('vlag',z(181)+1.0,z(183)+.8,-29,.7,1.,van=9);sfeer('woud',z(181)+1.0,z(183)+.9,-35,.8,1.,van=50);sfeer('haven',z(183)+.8,z(183)+3.3,-32,.8,1.,van=130);sfeer('meeuw',z(183)+.8,z(183)+3.3,-36,.7,.9,van=50);pen(z(183)+2.95,.75,-26,3);pen(z(183)+3.7,.5,-26,8);pen(z(183)+5.2,1.0,-26,14);valt(z(183)+6.4,-20)
for a,g,k in((1.15,-18,1.),(1.5,-18,.92),(1.85,-19,1.08)):P('munten',z(184)+a,g,1.5,snel=k,pan=(a-1.5)*1.2)
P('kraak',z(184)+2.6,-25,1.6,van=3.,fo=.5,pan=.3);bord(z(184)+2.45,-24,-.4);bord(z(185)+.45,-24);bord(z(186)+.45,-22,.4);valt(z(187)+.2,-20,.2);valt(z(187)+.75,-21,-.3);valt(z(187)+2.5,-20,.3);valt(z(187)+3.35,-21,-.1)
P('papier1',z(188)+1.4,-27,2.2);pen(z(189)+.4,1.0,-25,6);pen(z(189)+3.5,1.0,-25,17);sfeer('schip',z(190)+.5,e(190)+.4,-27,1.2,1.4,van=100);sfeer('wind',z(190)+.5,e(190)+.4,-37,1.,1.2,van=90);valt(z(190)+.65,-23);pen(z(190)+1.0,3.7,-26,1)
sfeer('beek',z(191)+.7,z(191)+3.8,-25,.9,1.2,van=100);sfeer('woud',z(191)+.7,z(193)+.2,-30,1.,1.8,van=140);pen(z(193)+.1,.9,-26,4);pen(z(194)+.7,.9,-26,15);sfeer('wind',z(195)+.8,z(196)+.8,-36,1.,1.1,van=30);pen(z(196)-.35,.55,-26,2);pen(z(196)+.2,.75,-26,9);P('papier1',z(196)+.30,-24,1.2,pan=-.3);sfeer('riet',z(197)+1.8,e(197)+.4,-26,.8,1.,van=6);sfeer('projector',z(197)+1.9,e(197)+.3,-38,.6,.8,van=140)
sfeer('menigte',z(198)+.5,z(199)+.4,-28,.8,1.3,van=40);sfeer('vlag',z(198)+.6,z(198)+3.0,-28,.6,1.,van=5);P('kraak',z(200)-.45,-19,1.7,van=9.,fo=.4);P('bons',z(200)+.98,-20,.5,lp=1500)
sfeer('klokken',z(200)+.7,z(201)+1.6,-27,.7,1.8,van=22);sfeer('koets',z(200)+.8,z(201)+.6,-30,.7,1.,van=60);sfeer('haven',z(201)+.6,z(202)+1.4,-31,1.,1.4,van=70);sfeer('dorp',z(201)+.8,z(202)+1.2,-32,.9,1.3,van=100);sfeer('gracht',z(202)+.2,767.6,-33,1.3,3.,van=3);sfeer('gracht',e(202)+.1,767.6,-27,1.6,3.,van=9);sfeer('koets',e(202)+.1,767.8,-32,1.8,3.2,van=100);sfeer('klokken',e(202)+.3,767.8,-29,1.6,3.4,van=60)
N=int(DUUR*SR)
for k,M in SP.items():
    M=M[:N];f=int(.8*SR);M[-f:]*=np.linspace(1,0,f)[:,None];print(k,'piek %.1f dB'%(20*np.log10(np.abs(M).max()+1e-9)));subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',D+'spoor_%s.wav'%k],input=M.astype(np.float32).tobytes())
TI={'stad':'Ambience, Air, City, Skyline, Distant Traffic, Hum','hoorn':'Boats, Horn, Ship, Ferry, Medium Close','rommel':'Designed, Rumble, Low, Sub, Slight Air','haven':'Ambience, Historical, Busy Harbor, Nature Layer 01','dorp':'Medieval Village, Voices, Farm Animals, Workers Hammering, Calm 02','papier1':'Paper, Handle, Large, Old, Crispy, Movement 01','papier2':'Paper, Handle, Large, Old, Crispy, Movement 02','woud':'Ambience, Tropical, Dawn, Amazonian Rainforest 01','riet':'Vegetation, Grass, Wheat In Wind 04','pen':'Objects, Writing, Writing Letters, Pen 02','stempel':'Tools, Hand, Stamp, Grab, Handle, Seal, Impact','bons':'Wood, Impact, Wooden Object, Heavy, Drop On Floor 02','vlag':'Cloth, Flap, Flag, Strong Wind, Medium','touw':'Boats, Mechanism, Sailboat, Rope, Pull, Squeaks','kamer':'Ambience, Room Tone, Library 03','wind':'Ambience, Alpine, High Mountain Silence, Calm Wind, Deep','roei':'Boats, Rowboat, Rowing, Wooden Oars, Water Splashing, Wood Creak','lijst':'Objects, Household, Picture Frame, Large, Hang On Wall 02','blok':'Toys, Toy Train, Wooden Track Piece, Place Down 02','papval':'Paper, Flutter, Laminated, Large Sheet, Drop 02',
'kanon_ver':'Guns, Artillery, Cannon, Fire, Distant','zeeslag':'Ambience, Warfare, Medieval, War, Naval Battle, Medium Bombardment, Cannons','kanon_dicht':'Guns, Artillery, Cannon, Fire, Close','mars':'Weapons, Armor, Marching, Group, Medieval Warriors, Rhythmic, Sanken 100k 02 (AB)','munten':'Objects, Coin, Money, Coins, Handful, Drop Onto Wood','munt':'Objects, Coin, Money, Single, Down On Table, Spin 02','vuur':'Fire, Crackle, Fireplace, Indoor, Open, Calm, Close, Crackling, Sub Bass','kook':'Liquid & Mud, Bubbles, Boiling, Thick Pea Stew, Deep, Growly','schip':'Ambience, Nautical, Interior, Sail, Boat, Cabin, Creak, Squeak, Ocean, Water, Waves','boeg':'Boats, Bow Wash, At Sea, Waves Lapping, Clashing Against Hull','paarden':'Footsteps, Horse, Gallop Passby','vloed':'Water, Flow, Fast River Flowing Over Driftwood','zand':'Dirt & Sand, Movement, Sand, Slide, Fine Sand, Glass, Hourglass, Pour','klok':'Clocks, Tick, Antique Hall Clock, Pendulum Ticking','scheur':'Paper, Rip, Letter Paper Tear','klokken':'Bells, Large, Church Bells Ringing at Old Town Square, Central Europe','nacht':'Ambience, Tropical, Rainforest, Night, Insects, Frogs, South Andaman','beek':'Ambience, Forest, Birds Chirping, River Close By','projector':'Communications, Audio Visual, 8mm Projector, Bauer P8TS Universal, 18fps Playback','sluiter':'Communications, Camera, KMZ Zenit 12XP Camera, Shutter 02','ijs':'Ice, Friction, Subtle Ice Pressure, Cracks 01','kraak':'Wood, Friction, Heavy, Creaks, Furniture','gracht':'Water, Lap, Waves, Lapping, Gentle','meeuw':'Birds, Sea, Seagulls, Large Flock, Pier 01','koets':'Ambience, Urban, Street, Alley, Cobblestone, Horse Carriage, Bruges, Belgium','anker':'Boats, Mechanism, Anchor, Small, On Chain, Throw Overboard','menigte':'Crowds, Walla, Large, Exterior, Outside Cathedral, Busy, Neutral Mood','musket':'Guns, Antique, Musket, General Handling 02','roepen':'Crowds, Loop Group, Army Charging Into Battle','molen':'Machines, Antique, Designed Machinery, Wood, Rotation, Gear Combination 04','trom':'Musical, Percussion, Snare Drum, Single Hits, Hard To Soft','roffel':'Musical, Percussion, Snare Drum, Snares Off, Rolls, Crescendo','blad':'Objects, Book, Page Turn','boek':'Objects, Book, Book, Large, Page, Rub'}
with open(D+'geluidslijst.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['start','duur (s)','spoor','geluid','titel in Epidemic Sound','niveau (dB)'])
    for a,b,c,d in sorted(LOG):w.writerow(['%d:%05.2f'%(a//60,a%60),c,'sfeer' if b in AMB else 'effect',b,TI.get(b,''),d])
print(len(LOG),'geluiden,',len({l[1] for l in LOG}),'verschillende')

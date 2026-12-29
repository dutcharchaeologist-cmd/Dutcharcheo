import sys,os
B='/tmp/claude-0/s/482401277063/scratchpad/';sys.path.insert(0,B+'tafel');sys.argv_=sys.argv;import types,numpy as np
# zelfde opmaak op 1920x1080: alles maal 1,5
Z=1.5;q_=open(B+'tafel/mont.py').read()
for a_,b_ in [('W,H=1280,720','W,H=1920,1080'),('def rij(ws,g,x,y,uit,mid=False,kl=IV,fo=.18):','def rij(ws,g,x,y,uit,mid=False,kl=IV,fo=.18):\n    g=int(g*1.5)'),('b=7*(1-k)+9*(1-u)','b=10.5*(1-k)+13.5*(1-u)'),('g=190;','g=285;'),('bl=min(9,v*2.2)','bl=min(13.5,v*3.3)'),("woord('Captain Cook',64)","woord('Captain Cook',96)"),('6*(1-k)','9*(1-k)'),('m,l=woord(s,19);plak(c,m,W-24-l,H-40','m,l=woord(s,28);plak(c,m,W-36-l,H-60'),('gaussian_filter(m,9)*1.7','gaussian_filter(m,13.5)*1.7')]:
    assert q_.count(a_)==1,(q_.count(a_),a_);q_=q_.replace(a_,b_)
m=types.ModuleType('mont');m.__file__=B+'tafel/mont.py';exec(compile(q_,'mont','exec'),m.__dict__)
from PIL import Image
from scipy import ndimage as nd
A=sys.argv;OUT=A[1];rij=m.rij;GO=m.GO
m.TX[:]=[(s,g,x,y,a,34.35 if abs(b-35.1)<.01 else b,k,o) for s,g,x,y,a,b,k,o in m.TX]
def J(s,a,b,g=150,k=GO):m.TX.extend(rij([(w,a+i*.16) for i,w in enumerate(s.split())],g,.055,.60,b,kl=k))
IV=m.IV
J('25 October',62.3,64.3,120,IV);J('Gillis Miebais',66.0,68.2,120,IV);J('Dirk Hartog',69.9,72.4,120,IV);J('1622',114.6,117.4);J('VOC',157.5,159.4);J('1621',162.6,165.2);J('1623',181.0,184.4);J('1606',280.1,283.4);J('1642–1644',329.2,332.6);J('1645',350.6,353.6);J('33° south',419.3,423.8);J('1717',443.6,446.6);J('1756',479.8,483.2);J('1697',518.6,522.2)
H='transl. J.E. Heeres, 1899';D='Illustrative document · '+H
m.CR[:]=[('Rijksmuseum, NG-NM-825',9.9,13.3),('N. Visscher, Orbis terrarum nova et accuratissima tabula · Rijksmuseum',14.3,17.4),('Relief exaggerated · illustrative model',18.0,21.3),('East India House, Amsterdam, 1663–64 · Rijksmuseum',23.0,26.2),('Batavia, c. 1662 · Rijksmuseum',28.0,30.3),('Illustrative model',36.6,39.2),('Illustrative documents',44.6,49),
('Rijksmuseum, NG-NM-825',58.5,63),('Approximate route',72.4,76),('Shark Bay today · stock footage',78.8,83),('Cape of Good Hope, 1676 · Rijksmuseum',92.3,95),('Measuring the height of the sun, c. 1650 · Rijksmuseum',97.7,101),('Approximate route · illustrative model',102.4,107),(D,116,121),(D,135,139.5),(D,151.4,154.6),('Cloves, 1596–1610 · Nutmeg, 1619 · Rijksmuseum',129.6,133),('Pepper and porcelain from the VOC ship Witte Leeuw · Rijksmuseum',156.0,159.2),('Roads of Texel, 1671 · Rijksmuseum',160.3,162.4),('Banda (Neyra), c. 1662 · Portrait of J.P. Coen · Rijksmuseum',163.7,171.5),('Approximate route · relief exaggerated',182,187),(D,205.2,210.4),('Rijksmuseum',212.8,216.4),('Coins: later examples from a VOC wreck · Rijksmuseum',232.9,236.8),('Illustrative document',241.0,246),(D,258.2,264),('Illustrative model · approximate location',281.5,287),('VOC ship’s journal, 1696 · Nationaal Archief',298.8,304.8),('Antonio van Diemen, 17th century · Rijksmuseum',323.7,328.2),('Believed to be Abel Tasman, c. 1637 · National Library of Australia',329.5,332),('Approximate routes',333,339.6),(D,348.6,358.8),(D,373.4,377.6),('Approximate trade routes',378.6,383),(D,385.4,388.2),('Harvest landscape, 17th century · Rijksmuseum',430.7,433.4),('Silver from Potosí, early 18th century · Rijksmuseum',435.0,437.4),('Batavia in 1629 · Rijksmuseum',445.4,450.6),('Illustrative document',457.8,468),(D,480.4,484),(D,492,499),('Illustrative models',518.6,523),('Journal of Willem de Vlamingh, 1696 · Nationaal Archief',525,530),('Illustration',532,540.4),('Illustration · words from De Vlamingh’s plate, 1697',543.8,550.6),(D,553.6,558.8),(D,569,578.7),('Rijksmuseum, NG-NM-825',579.8,584.4)]
VAL=[22.35,27.75,45.27,91.6,96.9,114.4,155.4,159.6,162.9,165.4,188.6,225.2,238.6,297.9,322.8,346.4,444.6,456.9,479.0,524.0,542.0,552.0]
HIT=[(.5,7),(1.15,9),(1.8,14),(56.12,8)]+[(t,3) for t in(42.55,42.85,43.15,43.45,43.75)]+[(t,3.5) for t in VAL]
FR=None
def beeld(f):
    t=f/24;c=m.ld(f'{B}wereld/film/frh/{f:05d}.jpg');sx=sy=0
    for a,k in HIT:
        q=t-a
        if 0<=q<.5:e=k*np.exp(-q*11);sx+=1.5*e*np.sin(q*95+a);sy+=1.5*e*np.cos(q*83)
    if abs(sx)+abs(sy)>.3:c=nd.shift(c,(sy,sx,0),order=1,mode='nearest')
    c=c*m.VG;m.tekst(c,t);r=np.random.default_rng(f);g=nd.gaussian_filter(r.standard_normal((540,960)).astype(np.float32),.7);g=np.repeat(np.repeat(g,2,0),2,1)[...,None];c=c+g*.022*(.30+np.sqrt(np.clip(c.mean(2,keepdims=True),0,1)));return (np.clip(c,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);k,n,a,b=map(int,A[2].split('/'))
    for f in range(a,b)[k::n]:
        p=f'{OUT}/{f:05d}.jpg'
        if not os.path.exists(p):Image.fromarray(beeld(f)).save(p,quality=96,subsampling=0)
    print('KLAAR',flush=True)

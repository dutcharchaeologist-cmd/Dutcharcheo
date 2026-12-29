# 9 augustus 1673: ongeveer 600 man onder Anthony Colve landen aan de Hudson boven de stad. Zes compagnieën van 95 man, 30 man bij de boten; de sloepen liggen met de boeg op het zand
hz=lambda x,y:max(.05,float(G.hoogte(x,y)));P2=lambda s_,d_:LS+LU*s_+LN*d_;koers=degrees(atan2(-LU.y,-LU.x));r=random.Random(5);n=0
for c in range(6):p=P2((9,-9,-27)[c//2]-2.4*K,(18.5,36.)[c%2]);compagnie(G,p.x,p.y,koers,man=94,zaad=c+1,t=T,wind=wind,vaan='NL',hz=hz)
for i in range(13):
    s_=-43+i*8.1+r.uniform(-1.6,1.6);d0=next((d for d in np.arange(-16,14,.4) if float(G.kust(*P2(s_,d)))>0),0.);p=P2(s_,d0-2.3+r.uniform(-.5,.8));sloep((p.x,p.y,.10),degrees(atan2(LN.y,LN.x))+r.uniform(-19,19),8.6)
    for k in range(r.choice((1,2,3,3))):q=P2(s_+r.uniform(-2.6,2.6),d0+r.uniform(1.,6.5));soldaat(q.x,q.y,hz(q.x,q.y),radians(koers)+r.uniform(-.9,.9)-pi/2,i*7+k)
for s_,d_ in((-20,-21),(9,-33),(33,-24)):p=P2(s_,d_+4.*K);sloep((p.x,p.y,.03),degrees(atan2(LN.y,LN.x))+r.uniform(-7,7),8.6)

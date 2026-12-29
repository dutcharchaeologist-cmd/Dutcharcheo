# de Nederlandse troepen komen over Broadway naar het fort; de sloepen liggen nog bij de landingsplek boven de stad
hz=lambda x,y:max(.05,float(G.hoogte(x,y)));r=random.Random(5);W_B=[(6,92),(13,121),(21,148),(34,173),(49,198),(63,222)]
for c,(x,y) in enumerate(W_B):compagnie(G,x-1.1*K,y-1.8*K,-121.,man=98,files=12,zaad=c+1,t=T,wind=wind,vaan='NL',hz=hz)
for i in range(13):
    s_=-43+i*8.1;P2=LS+LU*s_;d0=next((d for d in np.arange(-16,14,.4) if float(G.kust(*(P2+LN*d)))>0),0.);p=P2+LN*(d0-2.);sloep((p.x,p.y,.10),degrees(atan2(LN.y,LN.x))+r.uniform(-19,19),8.6)

# ---------------- extra detail (na masten en vlaggen, voor de materialen)
rnd=random.Random(11);dk=lambda t:S(t)+ext(min(t,.999))-.075
KLEDING=['Blauw','Bruin','Oker','Linnen','Roest','Grijs']
def man(p,h=.098,ri=0.,pose='sta',kl=None,hoed=None,kan=0.):
 """klein mensje: voeten op p, kijkrichting ri (graden), houding"""
 p=V(p);kl=kl or rnd.choice(KLEDING);br=rnd.choice(['Bruin','Grijs','Blauw','Linnen']);hoed=hoed if hoed is not None else rnd.choice(['muts','hoed','hoed','bloot'])
 f=V((cos(radians(ri)),sin(radians(ri)),0));s=V((-f.y,f.x,0));up=(V((0,0,1))+f*kan).normalized();q=lambda a,b,c:p+f*(a*h)+s*(b*h)+up*(c*h)
 st=.055 if pose!='klim' else .075;kn=.03
 for k in(-1,1):
  vo=q(.02*k if pose=='trek' else 0,k*st,0) if pose!='trek' else q(.13*k,k*.05,0)
  knie=(q(0,k*st,.25)+vo*0) if pose!='klim' else q(.10,k*st*1.1,.28+.05*k)
  if pose=='klim':vo=q(.0,k*st,.02+.10*(k>0))
  if pose=='zit':knie=q(.20,k*st,.30);vo=q(.22,k*st,.06)
  heup=q(0,k*.045,.48) if pose!='zit' else q(0,k*.045,.30)
  B.tube([vo,vo.lerp(knie,.9)],[.026*h,.032*h],rnd.choice(['Linnen','Grijs','Bruin','Blauw']),5);B.tube([knie,heup],[.044*h,.058*h],br,6);B.ball(vo+f*(.03*h),.034*h,'Zwart',(1.5,.8,.7),5)
 dz=-.18 if pose=='zit' else 0;hel={'trek':-.16,'klim':.05,'zit':-.10,'roer':.05}.get(pose,0);sch=q(hel*.9,0,.80+dz);hp=q(0,0,.46+dz)
 B.tube([hp,hp.lerp(sch,.45),sch,q(hel*1.0,0,.84+dz)],[.078*h,.080*h,.092*h,.045*h],kl,8);B.tube([q(-.0,0,.465+dz),q(0,0,.485+dz)],.082*h,'Zwart',8)
 A={'sta':((-.02,.13,.50),(.02,-.13,.50)),'trek':((.24,.05,.62),(.30,-.05,.66)),'klim':((.16,.10,1.02),(.16,-.10,.86)),'wijs':((.05,.13,.52),(.42,-.12,.86)),'zit':((.26,.09,.52+dz),(.26,-.09,.52+dz)),'kijk':((.17,.04,.90),(.20,-.05,.90)),'reling':((.14,.12,.56),(.14,-.12,.56)),'draag':((.16,.10,.60),(.16,-.10,.60)),'roer':((.2,.1,.6),(.2,-.1,.6))}.get(pose,((0,.13,.5),(0,-.13,.5)))
 for (a,b,c),k in zip(A,(1,-1)):
  sc=q(hel*.9,k*.095,.775+dz);hd=q(a,b*1.0,c);el=sc.lerp(hd,.5)+s*(k*.035*h)-up*(.03*h);B.tube([sc,el,hd],[.034*h,.030*h,.024*h],kl,5);B.ball(hd,.026*h,'Huid',(1,1,1),5)
 ko=q(hel*1.15,0,.925+dz);B.ball(ko,.062*h,'Huid',(1,.88,1.18),7);B.ball(ko-f*(.012*h)+up*(.012*h),.064*h,rnd.choice(['Haar','Haar','Oker']),(1,.95,1.08),6)
 if hoed=='hoed':B.lathe(ko+up*(.028*h),[(0,.0),(.0,.135*h),(.010*h,.135*h),(.014*h,.068*h),(.085*h,.058*h),(.095*h,.0)],'Vilt',10)
 if hoed=='muts':B.lathe(ko+up*(.018*h),[(0,.070*h),(.03*h,.070*h),(.075*h,.045*h),(.09*h,0)],rnd.choice(['Roest','Blauw','Grijs']),8)
 if pose=='kijk':B.tube([q(.13,0,.925),q(.40,0,.95)],[.014*h,.020*h],'Brons',7)
def ton(c,r,L_,ax=V((0,0,1))):
 B.lathe(V(c)-ax*(L_/2),[(0,0),(0,r*.80),(.01*L_,r*.84),(L_*.25,r*.97),(L_*.5,r),(L_*.75,r*.97),(L_*.99,r*.84),(L_,r*.80),(L_*.97,r*.76),(L_*.97,0)],'Ton',12,ax)
 for u in(.07,.27,.73,.93):B.lathe(V(c)-ax*(L_/2)+ax*(u*L_-.006*L_),[(0,r*(.865+.42*u*(1-u)*1.02)),(.03*L_,r*(.875+.42*u*(1-u)*1.02))],'IJzer',12,ax)
def rol(c,r,lagen=3,n=14):
 for j in range(lagen):B.tube([V(c)+V((r*(1-.06*(j%2))*cos(k*tau/n),r*(1-.06*(j%2))*sin(k*tau/n),j*r*.19)) for k in range(n+1)],r*.105,'Touw',5,False)
def blok(p,ax=V((0,0,1)),r=.0085):B.ball(p,r,'Blok',(1,.62,1.35),6);B.tube([V(p)-V((0,r*.68,0)),V(p)+V((0,r*.68,0))],r*.34,'IJzer',5)
# --- bouten op de berghouten, scheepstrap, wrijfhouten, talglijn
for sd in(-1,1):
 for dz,r in((-.22,.0125),(-.14,.0135),(-.035,.0115)):
  for k,t in enumerate(np.linspace(.015,.965,72)):
   p=H(t,S(t)+dz,sd,.004);n=nrm(t,S(t)+dz,sd);B.ball(p+n*(r*.86)+V((0,0,(.0045 if k%2 else -.0045))),.0030,'IJzer',(1,1,1),4)
 for t in(.555,.575,.595,.615):
  P=[H(t,z,sd,.007) for z in np.linspace(S(t)-.25,S(t)+.05,7)];B.tube(P,.0062,'Noten',6)
 for z in np.linspace(.055,S(.50)+.045,9):
  a=H(.492,z,sd,.004);b=H(.508,z,sd,.004);n=nrm(.50,z,sd);B.box((a+b)/2+n*.007,(b-a)*.55,n*.009,V((0,0,.0035)),'Noten')
 tt=np.linspace(0,.985,60);v=[]
 for t in tt:
  for z in(-.004,.014,.024,.030+.012*noise.noise(V((t*31,sd,0)))):v.append(H(t,max(z,0),sd,.0013))
 B.add(v,[(i*4+j,i*4+4+j,i*4+5+j,i*4+1+j) for i in range(59) for j in range(3)],'Talg',0,True)
 # luiktouwtjes en scharnieren van de geschutspoorten
 for tt_,dz,h in((np.linspace(.13,.80,9),-.088,.024),(np.linspace(.41,.70,5),.012,.019)):
  for t in tt_:
   p=H(t,S(t)+dz,sd,.004);n=nrm(t,S(t)+dz,sd);u=(H(t+.01,S(t)+dz,sd)-H(t-.01,S(t)+dz,sd)).normalized();w=V((0,0,1))
   for k in(-.6,.6):
    B.tube([p+w*(h+.055)+u*(k*h*.8),p+w*(h+.026)+n*.040+u*(k*h)],.0013,'Touw',4,False);B.box(p+w*(h+.013)+n*.012+u*(k*h),u*.0022,(n*.8+w*.45).normalized()*.016,(w*.8-n*.45).normalized()*.0045,'IJzer')
# --- dek: trappen, bel, kaapstander, tonnen, kisten, touwrollen, dekkanonnen
def trap(t0,z0_,z1_,y,ri=1):
 x=X(t0,z0_);n=6
 for i in range(n):B.box((x+ri*.010*i*1.05,y,z0_+(i+.6)*(z1_-z0_)/n),(.0075,0,0),(0,.028,0),(0,0,.0022),'Noten')
 for k in(-1,1):B.tube([(x-ri*.005,y+k*.030,z0_),(x+ri*.010*n*1.05,y+k*.030,z1_+.004)],.004,'Noten',5);B.tube([(x-ri*.005,y+k*.030,z0_+.05),(x+ri*.010*n*1.05,y+k*.030,z1_+.052)],.0022,'Touw',4)
trap(.385,dk(.40),dk(.34),.17,-1);trap(.385,dk(.40),dk(.34),-.17,-1);trap(.730,dk(.72),dk(.76),.15,1);trap(.730,dk(.72),dk(.76),-.15,1);trap(.180,dk(.20),dk(.14),.12,-1)
bx=X(.752,.6);bz=dk(.77)
for k in(-1,1):B.tube([(bx,k*.030,bz),(bx,k*.030,bz+.10)],.006,'Noten',6)
B.box((bx,0,bz+.105),(.012,0,0),(0,.045,0),(0,0,.005),'Goud');B.lathe((bx,0,bz+.050),[(0,.019),(.006,.018),(.018,.011),(.034,.009),(.040,0)],'Goud',12);B.tube([(bx,0,bz+.09),(bx,0,bz+.10)],.003,'IJzer',5)
kx=X(.30,.6);kz=dk(.30);B.lathe((kx,0,kz),[(0,.030),(.012,.030),(.016,.017),(.055,.014),(.060,.030),(.080,.030),(.083,0)],'Noten',14)
for i in range(6):a_=i*tau/6;B.tube([(kx+.028*cos(a_),.028*sin(a_),kz+.070),(kx+.105*cos(a_),.105*sin(a_),kz+.072)],.0032,'Rondhout',5)
for x_,y_,l in((.43,-.17,0),(.445,-.205,0),(.43,-.20,1),(.66,.19,0),(.675,.16,0),(.55,-.19,2),(.565,-.19,2),(.557,-.19,3),(.83,.10,0),(.335,.20,0),(.35,.215,0)):
 zz=dk(x_)
 if l<2:ton((X(x_,.5),y_,zz+.026+(.0 if not l else .052)),.021,.050)
 else:ton((X(x_,.5),y_,zz+.022+(.036 if l==3 else 0)),.021,.052,V((0,1,0)))
for x_,y_,s_,ro in((.69,-.17,.024,.2),(.705,-.13,.018,.7),(.40,.05,.022,.4),(.86,-.09,.019,.1)):
 zz=dk(x_);e=V((cos(ro),sin(ro),0));g_=V((-sin(ro),cos(ro),0));c_=V((X(x_,.5),y_,zz+s_*.8));B.box(c_,e*s_*1.2,g_*s_,V((0,0,s_*.8)),'Paneel')
 for k in(-1,1):
  for z_ in(-.7,.7):B.box(c_+g_*(k*s_)+V((0,0,z_*s_*.8)),e*s_*1.22,g_*.0014,V((0,0,.003)),'IJzer')
for x_,y_,r in((.60,.20,.020),(.62,-.21,.017),(.47,.225,.018),(.80,-.13,.018),(.88,.05,.017),(.22,.16,.018),(.20,-.17,.017),(.10,.12,.016)):rol((X(x_,.5),y_,dk(x_)+.004),r,4)
for sd in(-1,1):
 for t in(.44,.52,.66,.24,.30):
  z=dk(t);p=V((X(t,z),sd*(wd(t,z)-.055),z+.022));B.tube([p-V((0,sd*.045,0)),p+V((0,sd*.018,0)),p+V((0,sd*.062,.002))],[.0115,.0092,.0078],'IJzer',9);B.box(p-V((0,sd*.012,.012)),(.013,0,0),(0,.030,0),(0,0,.007),'Rood')
  for a_,b_ in((-1,-1),(1,-1),(-1,1),(1,1)):B.lathe(p+V((a_*.015-.003,sd*(b_*.020-.012),-.016)),[(0,0),(0,.0075),(.006,.0075),(.006,0)],'Noten',9,V((1,0,0)))
 # nagelbank met opgeschoten touwen
 for t in list(np.linspace(.41,.70,11))+list(np.linspace(.80,.93,5)):
  z=S(t)+ext(t)-.018;p=V((X(t,z),sd*(wd(t,z)-.012),z));B.tube([p+V((0,0,.014)),p-V((0,0,.018))],.0018,'Noten',4);B.tube([p+V((.0,0,.004)),p+V((.0075,-sd*.004,-.018)),p+V((0,-sd*.006,-.036)),p+V((-.0075,-sd*.004,-.018)),p+V((0,0,.004))],.0022,'Touw',4,False)
# ankertros vanaf de kluis, kluisgaten
for sd in(-1,1):
 t=.955;h0=H(t,S(t)-.075,sd,.004);n=nrm(t,S(t)-.075,sd);B.lathe(h0,[(-.002,.017),(.008,.015),(.009,.009)],'IJzer',12,n);a0=H(.905,S(.905)-.01,sd,.028)+V((0,0,.112));B.tube([h0+n*.004,h0+n*.028-V((0,0,.030)),h0.lerp(a0,.45)+n*.042-V((0,0,.085)),a0+n*.012-V((0,0,.028)),a0],.0062,'Touw',7,False);B.lathe(a0-V((.0,0,.012)),[(-.003,.014),(0,.016),(.003,.014)],'IJzer',10,V((0,1,0)))
# roosterwerk op het galjoen
for u in np.linspace(.10,.80,16):
 y_=.088*(1-u)*.9;c_=V((X(.985,zb),0,zb+.055)).lerp(tip,u)-V((0,0,.05*sin(u*pi)));B.box(c_,(.0032,0,0),(0,y_+.006,0),(0,0,.0025),'Noten')
# --- tuigage: blokken, geitouwen, buikgordings, boelijnen, bonnetten
def zeilpunt(c,w1,w2,h,d,u,q,arc=.07):   # zelfde vorm als zeil()
 w=w1+(w2-w1)*q;be=d*(1-abs(u)**2.6)*(sin(pi*(.03+.80*q**.85)))+d*.16*q;return c+yd*(u*w/2*(1-.035*sin(q*pi)))+wn*be+V((0,0,-h*q+arc*h*(1-u*u)*q**3*2.0))
ZL_=[(c1,1.18,1.12,.62,.20,PM(1.40),True),(c2,.74,1.02,.56,.17,PM(2.03),False),(c3,1.02,.96,.50,.17,PF(1.25),True),(c4,.62,.88,.50,.145,PF(1.80),False)]
for c,L1,w2,h,d,top_,onder in ZL_:
 cz=c-V((0,0,.018))+wn*.012;w1=L1*.90;pt=lambda u,q,o=.006:zeilpunt(cz,w1,w2,h,d,u,q)+wn*o
 for u in(-.62,-.24,.24,.62):                         # buikgordings voor het zeil langs
  B.tube([pt(u,q,.007) for q in np.linspace(.02,.985,12)],.0014,'Touw',4,False);blok(cz+yd*(u*w1/2)+V((0,0,.030)),r=.0065);rope(cz+yd*(u*w1/2)+V((0,0,.030)),top_+V((0,0,-.03)),0,.0013)
 for k in(-1,1):                                      # geitouwen, noktakels en boelijnen
  B.tube([pt(k*.985,.985,-.008),(pt(k*.985,.985)+cz+yd*(k*.12))/2-wn*.03,cz+yd*(k*.12)-V((0,0,.012))],.0015,'Touw',4,False);blok(pt(k*.995,.99,-.004),r=.0085);blok(c+yd*(k*L1*.49)-V((0,0,.020)),r=.0085);blok(c+yd*(k*L1*.49)+V((0,0,.018)),r=.0070)
  bl=pt(k*.99,.62,0)+wn*.10+V((.10,0,-.02))
  for q in(.42,.62,.82):B.tube([pt(k*.99,q,0),bl],.0013,'Touw',4,False)
  blok(bl,r=.0055)
 # voetpaarden onder de ra
 for k in(-1,1):B.tube([c+yd*(k*L1*(.03+.44*u))-V((0,0,.004+.052*sin(pi*u)**.8))-wn*.012 for u in np.linspace(0,1,9)],.0015,'Touw',4,False)
 for k in np.linspace(-.46,.46,15):B.tube([c+yd*(k*L1)+V((0,0,.0)),c+yd*(k*L1)+V((0,0,.0))+yd*.004],.0150-.010*abs(k)**1.5,'Touw',8)
 if onder:                                             # bonnet: onderste baan, met een rijglijn vastgezet
  B.tube([pt(u,.735,.0045) for u in np.linspace(-.995,.995,40)],.0026,'Touw',4,False);zz=[]
  for i,u in enumerate(np.linspace(-.985,.985,61)):zz.append(pt(u,.735+(.016 if i%2 else -.016),.0055))
  B.tube(zz,.0011,'Touw',3,False)
 else:
  B.tube([pt(u,.30,.0045) for u in np.linspace(-.99,.99,30)],.0016,'Touw',4,False)
# pardoens en vlaggelijnen, juffers op de stagen
for P,h_,t in((PM,2.02,.345),(PF,1.80,.705)):
 for sd in(-1,1):
  e=H(t,S(t)+.05,sd,.006);rope(P(h_),e,0,.0020);blok(e+V((0,0,.030)),r=.0075)
for (a_,b_) in((PM(1.40),b0+V((-.10,0,-.02))),(PF(1.25),b0.lerp(b1,.62)),(PM(2.03),PF(1.25))):
 for u in(.90,.93):B.ball(a_.lerp(b_,u),.0105,'Zwart',(1,.6,1),7)
rope(s1-V((0,0,.02)),s0+V((-.03,0,.04)),0,.0010);rope(PM(2.40)+masts['groot'][4],PM(1.40)+V((.02,.05,0)),0,.0010)
# --- bemanning
mx=lambda t,y,dz=0:V((X(t,.5),y,dk(t)+dz))
man(mx(.50,-.215),pose='reling',ri=-90);man(mx(.535,-.222),pose='wijs',ri=-60);man(mx(.60,.12),pose='trek',ri=180);man(mx(.625,.12),pose='trek',ri=180);man(mx(.65,.115),pose='trek',ri=180);man(mx(.45,-.02),pose='draag',ri=20);man(mx(.70,-.05),pose='sta',ri=140)
B.tube([mx(.60,.12,.062)-V((.03,0,0)),mx(.65,.115,.066)],.0022,'Touw',4,False);rope(mx(.60,.12,.062)-V((.03,0,0)),PM(1.18)+V((.03,.03,0)),0,.0022)
man(mx(.84,-.13),pose='wijs',ri=-20,kl='Oker');man(mx(.885,.06),pose='sta',ri=10);man(mx(.79,.05),pose='trek',ri=0);man(mx(.92,-.02),pose='kijk',ri=5,kl='Blauw')
man(mx(.27,-.20),pose='kijk',ri=-70,kl='Zwart',hoed='hoed',h=.102);man(mx(.31,-.10),pose='sta',ri=-60,kl='Roest',hoed='hoed');man(mx(.22,.08),pose='roer',ri=0);man(mx(.17,-.18),pose='reling',ri=-95);man(mx(.08,-.10),pose='sta',ri=-40,kl='Blauw');man(mx(.11,.12),pose='wijs',ri=60)
man(PM(1.415)+V((.03,-.06,0)),pose='kijk',ri=-50,h=.092);man(PF(1.275)+V((.05,-.05,0)),pose='wijs',ri=-15,h=.092);man(PM(1.415)+V((-.05,.05,0)),pose='sta',ri=120,h=.092)
def klim(P,h1,t,sd,u):   # in het want
 b=H(t,S(t)+.062,sd,.043);hd=P(h1-.03);p=b.lerp(hd,u);man(p+V((0,sd*.010,0)),pose='klim',ri=(90 if sd<0 else -90),kan=-.02 if sd<0 else -.02,h=.092)
klim(PM,1.36,.42,-1,.30);klim(PM,1.36,.44,-1,.52);klim(PF,1.22,.76,-1,.36);klim(PM,1.36,.42,1,.40);klim(PZ,1.42,.10,-1,.25)
for c,L1,ks in((c1,1.18,(-.40,-.31,.30)),(c3,1.02,(-.36,.28)),(c2,.74,(-.33,))):
 for k in ks:man(c+yd*(k*L1)-wn*.020-V((0,0,.052)),pose='trek',ri=degrees(atan2(wn.y,wn.x)),h=.090)

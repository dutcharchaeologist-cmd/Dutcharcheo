# klimmen: een tree op (op), over de achterplank (ov), knielen (kn). voeten staan stil in de scene; de weg van het lichaam staat in SPOOR
import json
from houding import *
from scipy.interpolate import PchipInterpolator as Pch
F_=lambda *k:Pch([q[0] for q in k],[q[1] for q in k])
def maakop():
    D,H=.3125,.26875
    return dict(D=D,H=H,
     Rx=F_((0,0),(.12,-.02),(.24,0),(.31,.05),(.42,D-.01),(.47,D),(1,D)),Rz=F_((0,0),(.05,0),(.20,.20),(.29,H+.075),(.36,H+.06),(.46,H),(1,H)),Rh=F_((0,0),(.10,-26),(.20,-22),(.32,4),(.42,3),(.47,0),(1,0)),
     px=F_((0,0),(.14,-.012),(.30,.02),(.44,.13),(.56,.225),(.70,.285),(.86,D+.004),(1,D)),pz=F_((0,0),(.16,-.010),(.40,-.004),(.52,.05),(.64,.14),(.78,.24),(.90,H-.004),(1,H)),
     lo=.56,Lh=F_((0,0),(.36,0),(.48,-24),(.56,-46),(.66,-50),(.78,-34),(.92,-4),(.97,0),(1,0)),Lx=F_((.56,0),(.66,-.02),(.75,.05),(.86,.23),(.95,D),(1,D)),Lz=F_((.56,0),(.66,.17),(.76,H+.10),(.86,H+.07),(.96,H),(1,H)),
     rug=F_((0,0),(.18,6),(.36,17),(.52,20),(.70,10),(.88,1),(1,0)),kop=F_((0,0),(.15,9),(.45,8),(.75,2),(1,0)))
def maakov():
    D,H=.475,0.
    return dict(D=D,H=H,
     Rx=F_((0,0),(.12,-.02),(.24,.05),(.34,.20),(.44,.375),(.52,D-.005),(.55,D),(1,D)),Rz=F_((0,0),(.04,0),(.16,.21),(.25,.315),(.35,.33),(.44,.25),(.54,0),(1,0)),Rh=F_((0,0),(.10,-28),(.22,-14),(.34,6),(.46,0),(.54,0),(1,0)),
     px=F_((0,0),(.14,-.012),(.28,.02),(.40,.11),(.52,.235),(.64,.36),(.78,.46),(.90,D+.004),(1,D)),pz=F_((0,0),(.2,-.006),(.40,-.010),(.52,-.022),(.64,-.004),(.8,0),(1,0)),
     lo=.58,Lh=F_((0,0),(.40,0),(.50,-26),(.58,-46),(.68,-44),(.78,-22),(.90,-6),(.97,0),(1,0)),Lx=F_((.58,0),(.67,.02),(.75,.15),(.84,.33),(.91,.44),(.97,D),(1,D)),Lz=F_((.58,0),(.66,.19),(.74,.33),(.84,.33),(.90,.21),(.97,0),(1,0)),
     rug=F_((0,0),(.18,8),(.36,18),(.54,16),(.74,10),(.90,1),(1,0)),kop=F_((0,0),(.15,10),(.45,10),(.75,4),(1,0)))
K={'op':maakop(),'ov':maakov()};SPOOR={}
def basis(m):
    J=m.J;Q=m.K;hy=(J['upperleg01.L'][0][1]-m.y0)/Q;hb=J['upperleg01.L'][0][0]/Q;rz=J['upperleg01.L'][0][2]/Q;th=np.linalg.norm(J['lowerleg01.L'][0]-J['upperleg01.L'][0])/Q;sh=np.linalg.norm(J['foot.L'][0]-J['lowerleg01.L'][0])/Q;return hy,hb,rz,th,sh,(J['foot.L'][0][1]-m.y0)/Q
def klim(m,p,soort,pitch,st,A2):
    rug,v1,v2,v3,v4=st;hy,hb,rz,th,sh,en=basis(m);k=K[soort];P=m.P;bx=.074
    def rol(h):h=math.radians(h);return bx-(bx*math.cos(h)+en*math.sin(h)),-bx*math.sin(h)+en*math.cos(h)      # op de bal van de voet
    bR=(-.012+.05*max(0,v2),-hb-.022,-.24);bL=(.012+.02*v2,hb+.010,.16)
    rx,rz_,rh=float(k['Rx'](p)),float(k['Rz'](p)),float(k['Rh'](p));lh=float(k['Lh'](p));a,b=rol(lh)
    if p<=k['lo']:lx,lz,le=a,0.,b
    else:w=ss_((p-k['lo'])/(.97-k['lo']));lx,lz,le=a*(1-w)+float(k['Lx'](p)),float(k['Lz'](p)),b
    a2,b2=rol(rh) if p<.12 else (0,en);re=b2;rx+=a2*(1-p/.12) if p<.12 else 0
    zr=min(rz_,lz);px=float(k['px'](p));hz=hy-.006+float(k['pz'](p))
    for x,y,z in((rx+bR[0],bR[1],rz_+re),(lx+bL[0],bL[1],lz+le)):
        d=(th+sh)**2*.994**2-(x-px)**2-(abs(y)-hb)**2
        if d>0:hz=min(hz,z+math.sqrt(d))
    SPOOR.setdefault(soort,{})[round(p*16)]=(px,zr)
    P.T=np.array([0,(hz-zr-hy)*m.K,-rz*m.K]);m.buig(rug=rug+float(k['rug'](p)),draai=v1+(6*math.sin(2*math.pi*p)))
    for y,x,z,h,b in((-1,rx,rz_+re,rh,bR),(1,lx,lz+le,lh,bL)):
        c,s=math.cos(math.radians(h)),math.sin(math.radians(h));e=(x+b[0]-px,b[1],z-zr);m.been(y,(e[0]*.5+.45,b[1]*1.12,(e[2]+hz-zr)*.5+.06),e,((c,b[2]*c,s),))
        t=max(0,-h)*(1.1 if (y>0 and p<=k['lo']) else .3)
        for i in range(1,6):P.C[f'toe{i}-1'+('.L' if y>0 else '.R')]=[((1,0,0),-t)]
    P.reken();m.hoofd(v3*(1-math.sin(math.pi*p)),pitch+float(k['kop'](p)),v4)
    a=math.sin(math.pi*p)**2
    for zij,(e,h,d,n,v) in zip((-1,1),(A2['neer'][0],A2['neer'][1])):
        q=m.P.reken().punt('upperarm01'+('.L' if zij>0 else '.R'));S=np.array([q[2]/m.K,q[0]/m.K,(q[1]-m.y0)/m.K]);g=a*(.75+.35*zij*math.cos(2*math.pi*(p-.05)))
        m.arm(zij,(S[0]+e[0]-.02*g,S[1]+zij*(e[1]+.035*g),S[2]+e[2]),(S[0]+h[0]+.085*g,S[1]+zij*(h[1]+.030*g),S[2]+h[2]+.055*g),None,None);m.vingers(zij,v)
    m.P.reken();return 0
ss_=lambda t:(lambda q:q*q*(3-2*q))(min(1,max(0,t)))
def kniel(m,p,pitch,st,A2,reikke):
    v=.5-.5*math.cos(2*math.pi*p)
    if v>.999:reikke(m,0,pitch);return 0
    rug,v1,v2,v3,v4=st;hy,hb,rz,th,sh,en=basis(m);mx=lambda a,b:a+(b-a)*v;P=m.P;xk=.100;a=math.radians(34);z1=.047+th*math.cos(a);x1=xk-th*math.sin(a);m.buig(rug=mx(rug,6)+10*math.sin(math.pi*v),draai=mx(v1,-6));P.T=np.array([0,(mx(hy-.006,z1)-hy)*m.K,(mx(0,x1)-rz)*m.K])
    for y in(1,-1):
        s0=(.012+.02*v2,hb+.010) if y>0 else (-.012+.05*max(0,v2),-hb-.022);h=math.pi*v;q=math.sin(math.pi*v);m.been(y,(mx(.4,xk+.2),mx(s0[1]*1.1,y*(hb+.030)),mx(.25,-.02)),(mx(s0[0],xk-sh*.985),mx(s0[1],y*(hb-.004)),mx(en,.040)+.05*q),((math.cos(h),-y*.10*v+(.16 if y>0 else -.24)*(1-v),-math.sin(h)+.02*v),(math.sin(h),0,math.cos(h))))
    m.hoofd(mx(v3,-22),mx(pitch,4),mx(v4,0))
    for zij,(e,h,d,n,f) in zip((-1,1),A2['neer']):
        q=m.P.reken().punt('upperarm01'+('.L' if zij>0 else '.R'));S=np.array([q[2]/m.K,q[0]/m.K,(q[1]-m.y0)/m.K]);W0=np.array([.172,zij*.105,.285]);E0=np.array([.05,zij*.20,.30]);k=v
        a0=S+np.array([e[0],zij*e[1],e[2]]);w0=S+np.array([h[0],zij*h[1],h[2]]);d0=np.array([.15,0,-1.]);n0=np.array([.1,zij*1.,0])
        m.arm(zij,tuple(mx(a0,E0)),tuple(mx(w0,W0)+np.array([.03,0,.03])*math.sin(math.pi*v)),None if v<.01 else tuple(mx(d0,np.array([.80,-zij*.05,-.50]))),None if v<.01 else tuple(mx(n0,np.array([.50,0,.86]))));m.vingers(zij,f if v<.4 else 'over')
    m.P.reken();return 0

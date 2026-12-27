from boek_mo import *
HEL=.0;BUI=.35
TH=.34;BK={'k1':Boek((.145,.074,0),TH,1.0),'k2':Boek((.145,.079,0),TH,1.0),'lo3':Boek((.145,.083,0),TH,.97)}
def boekarmen(m,naam,lang):
    b=BK[naam];n=(math.sin(TH),0,math.cos(TH));r=lambda v:(v[0]*math.cos(TH),v[1],-v[0]*math.sin(TH)+v[2])
    # n en d in (vooruit, omhoog, rechts)
    N=(n[0],n[2],0);D=lambda f,i,z,o=0.:(f*math.cos(TH)+o*math.sin(TH),-f*math.sin(TH)+o*math.cos(TH),-i*z)
    li=lambda z,v,X:b.punt(X*z,v,.02)
    if naam=='k2':
        for zij,X,v in((-1,.098,-.045),(1,.104,-.030)):z=-zij;rust(m,zij,lang,b.boven,(-.005,.165,z*.175),li(z,v,X),D(.80,.55,z),N,'over')
    else:
        T=b.punt(.050,.018,.0008);rust(m,-1,lang,b.boven,(-.005,.165,.175),T+np.array([-.055,.04,.045]),D(.78,.50,1),N,'wijs',.8,tip=(2,T))
        rust(m,1,lang,b.boven,(-.005,.165,-.175),li(-1,-.035,.104),D(.80,.55,-1),N,'over')
def dijarmen(m,lang):
    """handen vlak op de dijen, vingertoppen net voor de knie; de stof van de broek ligt ertussen"""
    q=lang/m.K;P=deel(A3+'af3/k5.mens',('broek',))
    def H(p):
        o=np.full(len(p),9.)
        dd=np.hypot(P[None,:,0]-p[:,None,0],P[None,:,2]-p[:,None,2]);Y=np.where(dd<.009,P[None,:,1],-9).max(1);k=Y>0;o[k]=p[k,1]-Y[k];return o
    for zij in(-1,1):
        s=-zij;z='.L' if zij>0 else '.R';c=lambda b:(lambda p:np.array([p[2]*q,(p[1]-m.y0)*q,-p[0]*q]))(m.P.reken().punt(b+z));h,k=c('upperleg01'),c('lowerleg01');d=(k-h)/np.linalg.norm(k-h);n=np.array([-d[1],d[0],0]);n/=np.linalg.norm(n);print('   heup',h.round(3),'knie',k.round(3))
        w=k-d*.080+np.array([0,.05,s*.006]);rust(m,zij,lang,H,(-.045,.19,s*.135),w,(d[0],d[1]+HEL,-s*.10),(n[0],n[1],s*.05),'over',BUI)
        h=H(handpunten(m,zij,lang));X=handpunten(m,zij,lang);print('   vrij per x',[(round(a,3),round(float(h[(abs(X[:,0]-a)<.006)].min()),4)) for a in np.arange(X[:,0].min(),X[:,0].max(),.012)])

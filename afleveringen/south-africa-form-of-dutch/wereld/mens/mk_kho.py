s=open('volkmens.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
r("Figuur.krul=krul2","""A2['khorust']=(((.030,.045,-.140),(.140,-.020,-.165),(.86,.50,-.10),(.10,-.75,.62),'los'),NEER)
A2['khorand']=(NEER,((.022,.055,-.145),(.112,-.055,-.120),(.30,.92,.16),(.95,-.25,.10),'boek'))
A2['khoneer']=(((.004,.040,-.155),(.050,.048,-.288),None,None,'los'),NEER)
Figuur.krul=krul2
from haar import hashlib,LijfP,Gl
def mantel_kho(g,naam,mat,onder_,straal,zij=-1,rand=(.35,.9),over=True,off=.22,massa=.6,buig=1.6,na=30,h=.16,hoog=.10,seed=1):
    \"\"\"open kaross: hangt recht van de schouders, aan de kant 'zij' (-1 rechts, 1 links) open zodat die arm vrij is. rand: plaats van de voorste zoom voorbij het midden, bij hals en onderrand. over: huid blijft over de vrije schouder liggen\"\"\"
    f=g.k.f;LP=LijfP(g);R,t0=g.P.M['spine01'];nk=R@g.L.J['neck01'][0]+t0;sh=[g.P.punt('upperarm01'+z) for z in('.L','.R')];ys=(sh[0][1]+sh[1][1])/2;zc=(sh[0][2]+sh[1][2])/2;br=abs(sh[0][0]-sh[1][0])/2;yt=ys+.10*f;r0=br+.40*f
    def F(Q):
        d,arm,kop=LP.afst(Q);xr=(Q[:,0]-nk[0])*zij;zr=Q[:,2]-zc;k=np.clip((yt-Q[:,1])/(yt-onder_),0,1.1);rr=r0+(straal-r0)*k**.9;a=np.arctan2(Q[:,0],zr);ko=np.maximum(np.hypot(Q[:,0],zr*(1.42-.30*k))-rr*(1+.028*np.cos(5*a+seed)*k),Q[:,1]-yt);e=smin(d-off*f,ko,.42*f);u=np.clip((nk[1]-Q[:,1])/(nk[1]-onder_),0,1)
        w=(rand[0]+(rand[1]-rand[0])*u+.07*np.sin(u*9+seed))*f;vr=np.minimum(xr+w,zr+.10*f+.30*f*ss(u,.12,.35)*(xr>.6*f))
        if over:vr=np.minimum(vr,np.maximum(ys-.30*f-Q[:,1],.95*f-xr))
        zoom=onder_+f*(.16*np.sin(a*2+seed)+.09*np.sin(a*5+2*seed)+.05*np.sin(a*9+seed))
        sn=np.maximum.reduce([zoom-Q[:,1],(Q[:,1]-(nk[1]+hoog*f))-.30*np.maximum(0,nk[2]-Q[:,2])+.42*np.maximum(0,Q[:,2]-nk[2]),vr]);return smax(e,onder_-.7*f-Q[:,1],.05),sn
    b=max(straal,r0)+1.0;lo,hi=(-b,onder_-1.*f,zc-b),(b,nk[1]+1.1*f,zc+b);v,t=kleed(LP,F,lo,hi,h*f**.5);K=g.NKK;B=[([g.o[g.bu]]*K,g.bt,.0045)]+[([fr[-1]]*K,tt,dk) for fr,tt,dk in g.bots[1:]]
    va=np.where(v[:,1]>nk[1]-.42*f,.80,0.)*(np.hypot(v[:,0]-nk[0],v[:,2]-nk[2])<1.15*f)
    va=np.maximum(va,.5*(v[:,1]>ys+.02*f))
    sl=hashlib.md5(repr((v.round(2).sum(0).tolist(),len(v),na,massa,buig,[len(q[1]) for q in B],g.o.round(2).sum(0).tolist(),round(float(va.sum()),2))).encode()).hexdigest()[:12];p=M0+f'sim/{g.naam}_{naam}_{sl}.npz'
    if os.path.exists(p):r=np.load(p)['r']
    else:r=simuleer((v,t),B,2,K,na,vast=va,rek=[v]*K,grond=g.m.y0+.02 if g.grond else None,neem=None,massa=massa,buig=buig);np.savez(p,r=r)
    W_=Gl.Weefsel(t,len(v));r=Gl.glad(r,W_,5,2);r=Gl.buiten(r,cKDTree(g.o[g.bu]),g.o[g.bu],normaal(g.o,g.L.t)[g.bu],.05,W_)
    N=normaal(r,t);d,i=LP.T.query(r,k=4);w=1/(d+.08);w/=w.sum(1,keepdims=True);W=(LP.W[i]*w[:,:,None]).sum(1)
    # de huid volgt de vrije arm niet: die arm beweegt los van de mantel
    j=2 if zij<0 else 3;W[:,0]+=W[:,j];W[:,j]=0
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);q=e[:,0].astype(np.int64)*10**7+e[:,1];uu,cn=np.unique(q,return_counts=True);rp=np.unique(np.concatenate([uu[cn==1]//10**7,uu[cn==1]%10**7])).astype(int);rd=cKDTree(v[rp]).query(v)[0];a=np.arctan2(v[:,0],v[:,2]-zc+1e-6)
    UITVOER
def ketting(g,mat,n=46,diep=1.15,r=.062):
    \"\"\"snoer van koperen kralen om de hals, ligt op huid en kleding\"\"\"
    f=g.k.f;c=g.P.punt('neck01');Q=np.concatenate([g.o[g.bu]]+[d['v'] for d in g.D if d['mat'].get('soort')=='stof' and d['naam'] in('hemd','mantel')]);T_=cKDTree(Q);V=[];TT=[];o=0;na,nb=8,6;ta=np.linspace(0,2*np.pi,na,endpoint=False);tb=np.linspace(0,np.pi,nb);S=np.array([[np.sin(b)*np.cos(a),np.cos(b),np.sin(b)*np.sin(a)] for a in ta for b in tb]);ix=lambda i,j:(i%na)*nb+j;T0=np.array([q for i in range(na) for j in range(nb-1) for q in([ix(i,j),ix(i+1,j),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i,j+1)])])
    pad=[]
    for th in np.linspace(0,2*np.pi,400,endpoint=False):
        y=c[1]+.02*f-diep*f*((1+math.cos(th))/2)**1.7;s=3.*f
        while s>.3*f:
            p=np.array([c[0]+math.sin(th)*s*.8,y,c[2]+math.cos(th)*s])
            if T_.query(p)[0]<r*f*1.5:break
            s-=.02*f
        pad.append(p)
    pad=np.array(pad)
    for _ in range(12):pad=(np.roll(pad,1,0)+2*pad+np.roll(pad,-1,0))/4
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[pad,pad[:1]],axis=0),axis=1))];pd=np.r_[pad,pad[:1]]
    n=int(L[-1]/(2.15*r*f))
    for q in np.linspace(0,L[-1],n,endpoint=False):
        p=np.array([np.interp(q,L,pd[:,k]) for k in range(3)]);V.append(p+S*r*f);TT.append(T0+o);o+=len(S)
    v=np.concatenate(V);t=np.concatenate(TT);nn=np.tile(S,(n,1));t=t[:,::-1] if (normaal(v,t)*nn).sum()<0 else t;W=np.zeros((len(v),4));W[:,0]=1;g.voeg('ketting',mat,v,t,v[:,:2],W,np.stack([np.full(len(v),3.),np.zeros(len(v))],1),None,None,nn)""")
h=open('haar.py').read().split('\n');i=[k for k,q in enumerate(h) if q.startswith('def mantel_los')][0]
j=[k for k in range(i,len(h)) if 'a=np.arctan2(v[:,0],v[:,2]-zc+1e-6)' in h[k]][0];st=[]
for q in h[j+1:]:
    if q.startswith(' '):st.append(q)
    else:break
print('\n'.join(st)[:3000]);s=s.replace('    UITVOER','\n'.join(st))
r("'khkind':'herderkind'}","'khkind':'herderkind','herder1kho':'herder1','herder2kho':'herder2'}")
r("rimpel=0.):\n","rimpel=0.,kaross=None,snoer=None):\n")
r("    if khoi and (vrouw or kind):","""    if kaross:
        h_=kaross['huid'];F_,lo,hi=k.boven(k.tai-.6*f,.12,.02,0,laag=-.30,voor=.12,arms=.40);g.draag('hemd',stofvan(h_,dict(kl2=[q*1.4 for q in h_],pat=8,p=(1,1)),ruw=.88),F_,lo,hi,.145*f**.5,vast=k.nekvast(k.tai,schouder=.9),na=16,massa=.3,buig=1.2);ringband(g,'gordel',STOF([q*.55 for q in h_],vuil=.2),rm+.03*f,.20*f,uit=.05,plooi=1,dik=.03,seed=sd,scheef=.05)
        mantel_kho(g,'mantel',stofvan(kaross['kl'],kaross['pat'],grof=1.8,ruw=1.),k.y0+kaross['zoom']*K,kaross['wijd']*K,zij=kaross['zij'],rand=kaross['rand'],over=kaross.get('over',True),seed=sd)
        z_=kaross['zij'];vb_=(g.L.arm>.3)&(g.L.la>.80)&(g.L.P[:,0]*z_<0);g.dek[g.bu[vb_]]=True
        if snoer:ketting(g,dict(STOF(snoer,ruw=.42,vuil=.1)),diep=.95)
    if khoi and (vrouw or kind):""")
r("onder=onder if not man else (.23,.145,.085)","onder=kaross['huid'] if kaross else onder if not man else (.23,.145,.085)")
r("if __name__=='__main__':","""K_('herder2kho','sta','i',1.0,khoi=True,haars='krul',kaross=dict(huid=(.20,.125,.072),kl=(.36,.265,.165),pat=VLEK((.46,.37,.25)),zoom=.265,wijd=.150,zij=-1,rand=(.42,1.05)),snoer=(.42,.20,.09),arm='khorust',schoen=None,yaw=-14)
K_('herder1kho','sta','k',1.02,khoi=True,haars='krul',rond=(.17,.105,.06),kaross=dict(huid=(.26,.175,.105),kl=(.13,.075,.042),pat=VLEK((.20,.12,.07)),zoom=.255,wijd=.155,zij=-1,rand=(-.10,.55),over=False),arm='khoneer',sandalen=(.13,.08,.045),schoen=None)
K_('herder3kho','sta','k',.96,khoi=True,haars='krul',kaross=dict(huid=(.15,.095,.058),kl=(.25,.18,.125),pat=VLEK((.40,.33,.25)),zoom=.275,wijd=.150,zij=1,rand=(.40,.95)),arm='khorand',sandalen=(.13,.08,.045),schoen=None,leeft=46)
if __name__=='__main__':""")
open('volkmens_kho.py','w').write(s)

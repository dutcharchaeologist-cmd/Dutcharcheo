"""Bouwt een gestileerd VOC-schip (ca. 1616) met wapperende Prinsenvlag. Geen replica van een bestaand schip.
Gebruik: blender -b --factory-startup -P engine/voc_schip.py -- UIT.blend [--vlag prinsen|rwb] [--test MAP] [--shot zij|achter|spiegel]"""
import bpy,sys,os,random,time
import numpy as np
from math import *
from mathutils import Vector as V, noise
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
OUT=os.path.abspath(A[0]);FLAG=A[A.index('--vlag')+1] if '--vlag' in A else 'prinsen';SHOT=A[A.index('--shot')+1] if '--shot' in A else None;TEST=os.path.abspath(A[A.index('--test')+1]) if '--test' in A else None
TEX=A[A.index('--tex')+1] if '--tex' in A else os.path.join(os.path.dirname(os.path.abspath(__file__)),'schip-texturen')
bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(7)
class M:
 def __init__(s):s.v=[];s.f=[];s.m=[];s.a=[];s.sm=[];s.uv=[]
 def add(s,v,f,m,a=0,sm=True,uv=None):
  k=len(s.v);s.v+=[tuple(p) for p in v];s.uv+=uv or [(p[0]*1.3,p[1]*1.3+p[2]) for p in v];s.a+=(a if isinstance(a,list) else [a]*len(v))
  for q in f:s.f.append(tuple(i+k for i in q));s.m.append(m);s.sm.append(sm)
 def tube(s,P,r,m,n=6,cap=True):
  P=[V(p) for p in P];N=len(P);R=r if isinstance(r,(list,tuple)) else [r]*N;v=[]
  for i,p in enumerate(P):
   t=(P[min(i+1,N-1)]-P[max(i-1,0)]).normalized();u=(V((0,0,1)) if abs(t.z)<.9 else V((1,0,0)));e=t.cross(u).normalized();g=t.cross(e)
   v+=[p+(e*cos(k*tau/n)+g*sin(k*tau/n))*R[i] for k in range(n)]
  f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(N-1) for k in range(n)]
  if cap:f+=[tuple(range(n))[::-1],tuple(range((N-1)*n,N*n))]
  s.add(v,f,m,[p[0]*.3 for p in v])
 def box(s,c,ex,ey,ez,m):
  c,ex,ey,ez=map(V,(c,ex,ey,ez));s.add([c+ex*i+ey*j+ez*k for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],m,0,False)
 def raam(s,c,hy,hz,o):
  c=V(c);s.add([c+V((o,y*hy,z*hz)) for y,z in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'Spiegel',0,False,[(x/900,1-y/1200) for x,y in((396,648),(504,648),(504,510),(396,510))])
  for a_,b_ in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):s.tube([c+V((o,a_[0]*hy,a_[1]*hz)),c+V((o,b_[0]*hy,b_[1]*hz))],.0035,'Goud',5)
 def lathe(s,c,pr,m,n=14,ax=V((0,0,1))):
  c=V(c);e=ax.orthogonal().normalized();g=ax.cross(e);v=[c+ax*z+(e*cos(k*tau/n)+g*sin(k*tau/n))*r for z,r in pr for k in range(n)]
  s.add(v,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)],m)
 def ball(s,c,r,m,st=(1,1,1),n=10):
  v=[V(c)+V((st[0]*r*sin(i*pi/n)*cos(k*tau/n),st[1]*r*sin(i*pi/n)*sin(k*tau/n),st[2]*r*cos(i*pi/n))) for i in range(n+1) for k in range(n)]
  s.add(v,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(n) for k in range(n)],m)
 def obj(s,name,mats):
  me=bpy.data.meshes.new(name);me.from_pydata(s.v,[],s.f);me.update()
  me.attributes.new('pl','FLOAT','POINT').data.foreach_set('value',np.array(s.a,np.float32))
  if len(s.uv)==len(s.v):me.attributes.new('tx','FLOAT2','POINT').data.foreach_set('vector',np.array(s.uv,np.float32).ravel())
  names=sorted(set(s.m));[me.materials.append(mats[n]) for n in names];me.polygons.foreach_set('material_index',[names.index(n) for n in s.m]);me.polygons.foreach_set('use_smooth',s.sm)
  o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
B=M()
# ---------------- romp
STEP=[(.16,.27),(.36,.155),(.745,.06),(1.01,.15)]
def S(t):return .36+.33*max(0,(.47-t)/.47)**1.8+.15*max(0,(t-.6)/.4)**1.8
def ext(t):return next(e for q,e in STEP if t<q)
def top(t):return S(t)+ext(t)
def bp(t):
 s=max(0,(t-.60)/.40);return .345*(.80+.20*sin(min(t/.42,1)*pi/2))*(max(0,1-s**2.5))**.58
def wd(t,z):
 f=.86+.14*sin(min(z/.2,1)*pi/2) if z<.2 else 1-.40*((z-.2)/.8)
 if t<.28 and z<.34:f*=1-.45*(1-t/.28)*(1-z/.34)
 return bp(t)*f
def X(t,z):return -1.22+2.36*t+.13*z*max(0,(t-.7)/.3)-.15*z*max(0,1-t/.22)
def H(t,z,sd,o=0):
 p=V((X(t,z),sd*wd(t,z),z))
 if o:p+=nrm(t,z,sd)*o
 return p
def nrm(t,z,sd):
 e=.004;t=min(max(t,e),.985);a=V((X(t+e,z)-X(t-e,z),sd*(wd(t+e,z)-wd(t-e,z)),0));b=V((0,sd*(wd(t,z+e)-wd(t,z-e)),2*e));n=a.cross(b).normalized();return n if n.y*sd>0 else -n
ts=sorted(set(list(np.linspace(0,.6,46))+list(1-(1-np.linspace(0,1,40))**1.9*.4)+[q+d for q,_ in STEP[:-1] for d in(-.0012,.0012)]))
def zs(t):return list(np.linspace(0,S(t)+.05,16))+list(np.linspace(S(t)+.05,top(t),7))[1:]
R=len(zs(0))
def extq(i):   # sectie van kolom i
 q=ts[i];return ext(min(q,.999))
for sd in(-1,1):
 v=[];a=[];uv=[]
 for t in ts:
  for z in zs(t)[:16]:v.append(H(t,z,sd));a.append(z-S(t)+2);uv.append((X(t,z)/.89+(sd>0)*.37,(z-S(t))/.5))
 B.add(v,[(i*16+j,(i+1)*16+j,(i+1)*16+j+1,i*16+j+1) for i in range(len(ts)-1) for j in range(15)],'Romp',a,True,uv)
 q0=0
 for q1,e in STEP:
  tt=[t for t in ts if q0<=t<q1] or [q0];n=8;v=[];uv=[];hh=e-.05
  for t in tt:
   for k in range(n):
    z=S(t)+.05+hh*k/(n-1);v.append(H(t,z,sd,.0015));w=.035 if hh<.03 else 0;uv.append((X(t,z)/(max(hh,.07)*2.33),(k/(n-1))*(1 if hh>.03 else .06)))
  B.add(v,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(tt)-1) for j in range(n-1)],'Fries',0,True,uv);q0=q1
# spiegel
z0=zs(0);B.add([H(0,z,sd) for z in z0 for sd in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(R-1)],'Romp',[min(z-S(0)+2,2.03) for z in z0 for _ in(0,1)],True,[(sd*wd(0,z)/.89,(z-S(0))/.5) for z in z0 for sd in(-1,1)])
# berghouten en relingen
line=lambda dz,sd,o,t0=0,t1=1,n=70:[H(t,S(t)+dz,sd,o) for t in(t0+(t1-t0)*(1-(1-np.linspace(0,1,n))**1.5))]
for sd in(-1,1):
 for dz,r,m in((-.22,.012,'Teer'),(-.14,.013,'Teer'),(-.035,.011,'Teer'),(.045,.0085,'Goud')):B.tube(line(dz,sd,.004,0,.997),r,m)
 q=0
 for e,x in STEP:
  tt=np.linspace(q+.002,min(e-.002,.997),34);B.tube([H(t,S(t)+x,sd,.002) for t in tt],.0095,'Goud')
  if x>.1:                                      # balusters met handreling
   u=[H(t,S(t)+x,sd)+V((0,0,.048)) for t in tt];B.tube(u,.006,'Noten')
   for p in u[::3]:B.tube([p-V((0,0,.048)),p],.0045,'Goud',5)
  q=e
 B.tube([H(1,z,sd,0)*1 for z in np.linspace(0,top(1),8)],.017,'Noten')
# dekken en schotten
q=0;prev=None
for e,x in STEP:
 tt=np.linspace(q+.001,min(e-.001,.99),22);v=[];a=[]
 for t in tt:
  z=S(t)+x-.075
  for k in np.linspace(-1,1,9):v.append(V((X(t,z),k*wd(t,z)*.985,z)));a.append(k*wd(t,z))
 duv=[(p.x/.62,p.y/.35) for p in v]
 B.add(v,[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(21) for j in range(8)],'Dek',a,False,duv)
 if prev is not None:
  t=q;lo,hi_=sorted((S(t)+prev-.075,S(t)+x-.075));w=wd(t,lo)*.97;w2=wd(t,hi_)*.97;xx=X(t,lo);B.add([(xx,-w,lo),(xx,w,lo),(xx,w2,hi_),(xx,-w2,hi_)],[(0,1,2,3)],'Paneel',0,False)
  s_=1 if x<prev else -1
  for k in(-.5,.5):
   if hi_-lo>.08:B.raam((xx,k*w,(lo+hi_)/2),.026,.026,s_*.006)
  B.tube([(xx+s_*.005,-w2,hi_),(xx+s_*.005,w2,hi_)],.008,'Goud')
 prev=x;q=e
# geschutspoorten
for sd in(-1,1):
 for rij,(tt,dz) in enumerate(((np.linspace(.13,.80,9),-.088),(np.linspace(.41,.70,5),.012))):
  for t in tt:
   z=S(t)+dz;p=H(t,z,sd,.004);n=nrm(t,z,sd);u=(H(t+.01,S(t+.01)+dz,sd)-H(t-.01,S(t-.01)+dz,sd)).normalized();w=n.cross(u).normalized();w=w if w.z>0 else -w;h=.024 if rij==0 else .019
   B.box(p,u*(h+.007),n*.003,w*(h+.007),'Rood');B.box(p+n*.003,u*h,n*.0015,w*h,'Zwart')
   B.box(p+w*(h+.010)+n*.021,u*(h+.003),(n*.8-w*-.45).normalized()*.021,(w*.8-n*.45).normalized()*.003,'Rood')
   B.tube([p,p+n*.040,p+n*.044,p+n*.055,p+n*.058],[.0105,.0095,.0115,.0115,.007],'Brons',8)
# rusten (puttingborden)
def chan(t0,t1,sd,dz=.052):
 P=[(H(t,S(t)+dz,sd),nrm(t,S(t)+dz,sd)) for t in np.linspace(t0,t1,6)];v=[]
 for p,n in P:v+=[p,p+n*.045,p+n*.045+V((0,0,.01)),p+V((0,0,.01))]
 B.add(v,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(5) for j in range(4)],'Noten',0,False);return [p+n*.043+V((0,0,.012)) for p,n in P]
# spiegelversiering
def T(k,z,o=.008):p=V((X(0,z)-o,k*wd(0,z),z));return p
zt=top(0)
import json as _j
HM=bpy.data.images.load(TEX+'/spiegel_hoogte.jpg');HM.colorspace_settings.name='Non-Color';hw,hh=HM.size;hp=np.empty(hw*hh*4,np.float32);HM.pixels.foreach_get(hp);hp=hp.reshape(hh,hw,4)[...,0]
hv=lambda u,v:float(hp[min(hh-1,int(v*hh)),min(hw-1,max(0,int(u*hw)))])
ZL,ZV=.50,.60                                    # paneel: v=.70 is de bovenrand van de romp
zt=ZL+.70*ZV;nu,nv=170,230;v=[];uv=[]
def ph(q):
 z=ZL+q*ZV;w=wd(0,min(z,zt))*1.03;m=1 if q<=.70 else max(0,1-((q-.70)/.30)**2)**.5;return z,w,m
for j in range(nv+1):
 q=min(j/nv,.9995);z,w,m=ph(q)
 for i in range(nu+1):
  u=(i/nu*2-1)*m;v.append((X(0,min(z,zt))-.15*max(0,z-zt)*0-.010-.016*hv((1-u)/2,q)-.012*(1-u*u),u*w,z));uv.append(((1-u)/2,q))
B.add(v,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],'Spiegel',0,True,uv)
arc=[]
for k in np.linspace(0,pi,40):arc.append(V((X(0,zt)-.016,wd(0,zt)*1.03*cos(k),zt+.30*ZV*sin(k))))
B.tube(arc,.011,'Goud');B.add([p+V((.012,0,0)) for p in arc],[tuple(range(40))],'Noten',0,False)
B.tube([T(k,ZL-.008,.016) for k in np.linspace(-1.02,1.02,12)],.012,'Goud');
for sd in(-1,1):B.tube([V((X(0,z)-.012,sd*wd(0,z)*1.03,z)) for z in np.linspace(ZL,zt,12)],.0095,'Goud')
c=V((X(0,.89)-.018,0,zt-.035))
for sd in(-1,1):
 B.ball(V((X(0,zt)-.006,sd*wd(0,zt)*1.04,zt+.012)),.019,'Goud',(1,1,1.7))
 # zijgalerij
 g=[(t,z) for t in np.linspace(.0,.105,6) for z in(.44,.52,.60,.68,.74)];v=[]
 for t,z in g:v.append(H(t,z,sd,.055*sin((z-.42)/.34*pi)**.5*(1-(t/.115)**4) if z<.75 else 0))
 B.add(v,[(i*5+j,i*5+5+j,i*5+6+j,i*5+1+j) for i in range(5) for j in range(4)],'Spiegel',0,False,[((.02+.46*(t/.105)) if sd<0 else (.48-.46*(t/.105)),.135+(z-.44)/.30*.45) for t,z in g])
 for j in(0,4):B.tube([v[i*5+j]+nrm(.05,.5,sd)*.003 for i in range(6)],.007,'Goud')
 B.lathe(H(.05,.74,sd,.03),[(0,.045),(.03,.036),(.055,.012),(.08,.004)],'Goud',10)
for y,h in((0,.275),(-.13,.19),(.13,.19)):       # heklantaarns
 p=V((X(0,zt)-.05,y,zt+h));B.tube([V((X(0,zt)+.02,y*.9,zt+.06)),p-V((0,0,.04))],.006,'Brons');B.lathe(p,[(-.04,.004),(-.034,.022),(-.03,.022)],'Goud',8);B.lathe(p,[(-.03,.016),(.022,.024)],'Lantaarn',8);B.lathe(p,[(.022,.028),(.038,.018),(.055,.003)],'Goud',8)
B.box((X(0,.2)-.02,0,.21),(.012,0,0),(0,.010,0),(0,0,.22),'Noten')
# galjoen
zb=S(1);tip=V((X(1,zb)+.44,0,zb+.10))
for dz,w0,r,m in((.10,.085,.010,'Goud'),(.0,.10,.011,'Noten'),(-.09,.10,.012,'Noten'),(-.18,.07,.013,'Noten')):
 for sd in(-1,1):
  a=V((X(.985,zb+dz),sd*w0,zb+dz));B.tube([a.lerp(tip,u)+V((0,sd*.018*sin(u*pi),-.06*sin(u*pi)-.02*u*(dz<0))) for u in np.linspace(0,1,14)],r,m)
for u in np.linspace(.12,.86,8):
 l=[V((X(.985,zb),0,zb+.10)).lerp(tip,u)+V((0,sd*(.085*(1-u)+.018*sin(u*pi)),-.06*sin(u*pi)-d*(1-u)*.8)) for sd,d in((-1,0),(-1,.19),(1,.19),(1,0))];B.tube(l,.006,'Noten')
B.ball(tip+V((.020,0,.012)),.030,'Goud',(1.5,.8,.9));B.ball(tip+V((.062,0,.040)),.022,'Goud');B.ball(tip+V((.052,0,.044)),.028,'Goud',(.6,1,1.05));B.ball(tip+V((.083,0,.034)),.010,'Goud',(1.4,1,.8))
for sd in(-1,1):B.tube([tip+V((.03,sd*.014,.005)),tip+V((.062,sd*.018,-.004)),tip+V((.080,sd*.012,.012))],.007,'Goud')
# dekuitrusting
zd=S(.55)-.015
B.box((X(.62,zd),0,zd+.012),(.10,0,0),(0,.075,0),(0,0,.010),'Noten')
for i in range(-6,7):B.box((X(.62,zd)+i*.0145,0,zd+.023),(.003,0,0),(0,.068,0),(0,0,.002),'Teer')
for i in range(-4,5):B.box((X(.62,zd),i*.0155,zd+.023),(.094,0,0),(0,.003,0),(0,0,.0022),'Teer')
xb=X(.475,zd);v=[]                                   # sloep
for i in range(13):
 s=i/12*2-1;w=.058*(1-abs(s)**2.6)
 for j in range(7):u=j/6*pi;v.append((xb+s*.165,.09-w*cos(u),zd+.075+.02*s*s-.045*sin(u)*(1-.5*abs(s)**3)))
B.add(v,[(i*7+j,i*7+7+j,i*7+8+j,i*7+1+j) for i in range(12) for j in range(6)],'Paneel',0)
for sd in(-1,1):B.tube([(xb+(i/6-1)*.165,.09+sd*.058*(1-abs(i/6-1)**2.6),zd+.076+.02*(i/6-1)**2) for i in range(13)],.0045,'Goud')
for i in(-.5,0,.5):B.box((xb+i*.165,.09,zd+.068),(.008,0,0),(0,.05,0),(0,0,.003),'Noten')
# ---------------- masten, ra's, zeilen
BR=radians(33);yd=V((sin(BR),cos(BR),0));wn=V((cos(BR),-sin(BR),0))   # wind schuin van achteren
ROPE=.0024
def rope(p,q,sag=.0,r=ROPE):
 p,q=V(p),V(q);B.tube([p.lerp(q,u)-V((0,0,sag*sin(u*pi))) for u in((0,1) if not sag else np.linspace(0,1,8))],r,'Touw',4,False)
def yard(c,L_,r):B.tube([c+yd*(k*L_/2) for k in(-1,-.6,-.1,.1,.6,1)],[r*.45,r*.8,r,r,r*.8,r*.45],'Rondhout',8)
def zeil(c,w1,w2,h,d,arc=.07,yd_=None,wn_=None,cl=8):
 Y=yd_ or yd;Wn=wn_ or wn;n,m=28,24;v=[];a=[];zu=[]
 for j in range(m+1):
  q=j/m;w=w1+(w2-w1)*q
  for i in range(n+1):
   u=i/n*2-1;be=d*(1-abs(u)**2.6)*(sin(pi*(.03+.80*q**.85)))+d*.16*q
   wr=.006*noise.noise(V((u*5,q*3,c.x*3)))*4*(1-abs(u))+.007*cos(u*cl*pi)*(1-q)**3
   v.append(c+Y*(u*w/2*(1-.035*sin(q*pi)))+Wn*(be+wr)+V((0,0,-h*q+arc*h*(1-u*u)*q**3*2.0)));a.append((u+1)/2*cl);zu.append(((u+1)/2*cl/8+c.x*.7,-q*h/w1*cl/8+c.z))
 k=n+1;B.add(v,[(j*k+i,j*k+i+1,j*k+k+i+1,j*k+k+i) for j in range(m) for i in range(n)],'Zeil',a,True,zu)
 rim=v[:k]+[v[j*k+n] for j in range(1,m+1)]+[v[m*k+i] for i in range(n-1,-1,-1)]+[v[j*k] for j in range(m-1,0,-1)];B.tube(rim+[rim[0]],.0042,'Touw',5,False)
 for i in range(1,n,3):B.tube([v[i]+V((0,0,.012)),v[i]+Wn*.012,v[i]-V((0,0,.006))],.0025,'Touw',4,False)
 return v[m*k],v[m*k+n],v[k*(m//2)],v[k*(m//2)+n]
masts={}
def mast(nm,t,h1,h2,h3,r,rake):
 z=S(t)+ext(t)-.08;b=V((X(t,z),0,z));ax=V((rake,0,1)).normalized();P=lambda h:b+ax*(h-z)
 B.tube([P(z),P(h1+.09)],[r,r*.72],'Rondhout',10);o=V((r*1.0,0,0));B.tube([P(h1-.05)+o,P(h2+.05)+o],[r*.62,r*.40],'Rondhout',8);B.tube([P(h2)+o*1.5,P(h3)+o*1.5],[r*.32,r*.14],'Rondhout',6)
 B.lathe(P(h1),[(-.05,r*.8),(-.012,r*3.4),(0,r*3.9),(.055,r*4.3),(.062,r*4.3),(.062,r*4.0),(.006,r*3.6),(.006,0)],'Noten',18);B.lathe(P(h1),[(.053,r*4.35),(.066,r*4.4),(.066,r*4.1)],'Goud',18)
 B.lathe(P(h2)+o,[(-.03,r*.4),(0,r*1.7),(.028,r*1.9),(.028,0)],'Noten',12)
 for q in np.linspace(z+.12,h1-.12,5):B.tube([P(q-.008),P(q+.008)],r*1.12,'Touw',10)
 B.ball(P(h3)+o*1.5,.011,'Goud');masts[nm]=(P,h1,h2,h3,o);return P
def shrouds(P,h1,t0,t1,n,dz=.052):
 for sd in(-1,1):
  base=chan(t0,t1,sd,dz);Q=[base[0].lerp(base[-1],i/(n-1)) if n>1 else base[0] for i in range(n)];Q=[min(base,key=lambda b:abs(b.x-q.x)).lerp(q,.6) for q in Q];hd=P(h1-.03)
  for q in Q:rope(q,hd,0,.0030);B.ball(q+V((0,0,.012)),.009,'Zwart',(1,.7,1),6);rope(q-V((0,0,.012)),q-V((0,0,.075)),0,.003)
  for k in range(1,22):
   u=k/24;B.tube([q.lerp(hd,u) for q in Q],.0016,'Touw',3,False)
def topshr(P,h1,h2,o,r):
 for sd in(-1,1):
  Q=[P(h1+.06)+V((x,sd*r*4.1*cos(x/(r*5)),0)) for x in(-r*2.4,0,r*2.4)]
  for q in Q:rope(q,P(h2-.01)+o,0,.0022)
  for k in range(1,14):B.tube([q.lerp(P(h2-.01)+o,k/15) for q in Q],.0013,'Touw',3,False)
PM=mast('groot',.47,1.36,2.02,2.42,.030,-.02);PF=mast('fok',.80,1.22,1.80,2.14,.027,.03);PZ=mast('bezaan',.155,1.42,1.80,2.02,.021,-.06)
shrouds(PM,1.36,.365,.465,6);shrouds(PF,1.22,.72,.80,5);shrouds(PZ,1.42,.06,.13,4,.16)
topshr(PM,1.36,2.02,masts['groot'][4],.030);topshr(PF,1.22,1.80,masts['fok'][4],.027)
def rig(P,hy,L1,w2,h,d,sheet,brace,o=V((.045,0,0))):
 c=P(hy)+o;yard(c,L1,.0145);cl=zeil(c-V((0,0,.018))+wn*.012,L1*.90,w2,h,d);hd=P(hy+.16)
 for k in(-1,1):
  e=c+yd*(k*L1*.48);rope(e,hd);
  if brace:rope(e,V(brace)+V((0,k*.10,0)),.02)
 for q,k in zip(cl[:2],(-1,1)):
  for s in sheet(k):rope(q,s,.008,.0027)
 return c,cl
hs=lambda t,dz=.05:(lambda k:[H(t,S(t)+dz,k)])
c1,k1=rig(PM,1.24,1.18,1.12,.62,.20,lambda k:[H(.30,S(.30)+.16,k),H(.62,S(.62)+.05,k)],(X(.05,1),0,top(.05)))
c2,k2=rig(PM,1.90,.74,1.02,.56,.17,lambda k:[c1+yd*(k*.55)],PZ(1.35))
c3,k3=rig(PF,1.11,1.02,.96,.50,.17,lambda k:[H(.66,S(.66)+.05,k),H(.95,S(.95)+.13,k)],PM(1.15))
c4,k4=rig(PF,1.69,.62,.88,.50,.145,lambda k:[c3+yd*(k*.48)],PM(1.75))
# boegspriet met blinde
b0=V((X(.93,.55),0,S(.93)+.10));b1=V((X(1,.5)+.86,0,1.04));B.tube([b0,b0.lerp(b1,.5),b1],[.026,.021,.012],'Rondhout',9);B.ball(b1,.013,'Goud')
c5=b0.lerp(b1,.74)-V((0,0,.035));yd5=V((.12,1,0)).normalized();w5=V((1,-.12,0)).normalized();B.tube([c5+yd5*(k*.36) for k in(-1,-.5,0,.5,1)],[.005,.009,.011,.009,.005],'Rondhout',8)
k5=zeil(c5-V((0,0,.014)),.62,.58,.27,.085,.05,yd5,w5,6)
for q,k in zip(k5[:2],(-1,1)):rope(q,H(.94,S(.94)+.1,k),.02);rope(c5+yd5*(k*.35),b1)
B.lathe(b0.lerp(b1,.93),[(-.01,.012),(.02,.045),(.05,.05),(.05,0)],'Noten',12)
# stagen
rope(PM(1.40),b0+V((-.10,0,-.02)),0,.0042);rope(PM(2.03),PF(1.25),0,.003);rope(PF(1.25),b0.lerp(b1,.62),0,.004);rope(PF(1.80),b0.lerp(b1,.93),0,.003);rope(PZ(1.44),V((X(.44,.5),0,S(.44)+.02)),0,.0032)
for sd in(-1,1):rope(PM(2.02),H(.33,S(.33)+.15,sd));rope(PF(1.80),H(.70,S(.70)+.06,sd));rope(PM(2.40),PM(2.05)+V((0,sd*.05,0)))
# bezaan: latijnzeil
l0=PZ(1.02)+V((.33,-.03,-.23));l1=PZ(1.62)+V((-.36,-.02,.17));B.tube([l0,l0.lerp(l1,.5),l1],[.006,.013,.005],'Rondhout',8)
cl=V((X(0,1)-.02,-.02,1.16));n=26;v=[];a=[];lu=[]
for j in range(n+1):
 for i in range(n+1):
  p=l0.lerp(l1,i/n);foot=l0.lerp(cl,i/n);q=j/n;p=p.lerp(foot,q);be=.035*sin(pi*q*.92)*sin(pi*(i/n))**.8;v.append(p+V((.25,-.97,0))*be-V((0,0,.012)));a.append(i/n*7);lu.append((i/n*.875,-q*.8))
B.add(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],'Zeil',a,True,lu);rope(l0,cl,-.0,.004);rope(l1,cl,0,.004);rope(cl,V((X(0,zt),0,zt)),0,.003);rope(l1,PM(2.0));rope(l0,H(.25,S(.25)+.16,-1))
# ankers
for sd in(-1,1):
 p=H(.905,S(.905)-.01,sd,.028);B.tube([p+V((0,0,.10)),p-V((0,0,.10))],.0075,'Zwart');B.tube([p+V((-.055,0,-.065)),p+V((-.03,0,-.095)),p-V((0,0,.106)),p+V((.03,0,-.095)),p+V((.055,0,-.065))],.007,'Zwart');B.box(p+V((0,0,.085)),(.045,0,0),(0,.007,0),(0,0,.007),'Noten')
# ---------------- vlaggen (apart object, wappert met de Wave-modifier)
F=M();wd_=V((.80,-.60,0));sh=[]
def vlag(p,L_,h,cols,taper=0,am=.035,fase=0):
 n,m=44,12;v=[]
 for j in range(m+1):
  for i in range(n+1):
   s=i/n;q=j/m;hh=h*(1-taper*s);z=-h*(taper*s/2)-q*hh-.10*L_*s**1.6;v.append(V(p)+wd_*(s*L_)+V((.60,.80,0))*(am*(sin(s*8.5-fase+q*1.1)+.45*sin(s*17+q*2.3+fase))*s**.75)+wd_*(-.05*L_*s*q)+V((0,0,z+.012*sin(s*11+q*2)*s)));sh.append(s**.8)
 k=n+1
 for j in range(m):F.add([],[],'x')
 b=len(F.v);F.v+=[tuple(x) for x in v];F.a+=[i/n for j in range(m+1) for i in range(k)]
 for j in range(m):
  for i in range(n):F.f.append((b+j*k+i,b+j*k+i+1,b+j*k+k+i+1,b+j*k+k+i));F.m.append(cols[j*len(cols)//m]);F.sm.append(True)
tri=['Vlag oranje' if FLAG=='prinsen' else 'Vlag rood','Vlag wit','Vlag blauw']
s0=V((X(0,zt)+.03,0,zt+.02));s1=s0+V((-.20,0,.84));B.tube([s0,s1],[.0125,.007],'Rondhout',8);B.ball(s1,.015,'Goud')
vlag(s1-V((-.006,0,.02)),.66,.40,tri,0,.075);vlag(PM(2.41)+masts['groot'][4],.42,.215,tri,0,.048,1);vlag(PF(2.13)+masts['fok'][4],.46,.085,tri,.75,.03,2);vlag(PZ(2.01)+masts['bezaan'][4],.36,.075,tri,.75,.025,3)
# ---------------- materialen
mats={}
def mat(n):
 m=bpy.data.materials.new('VOC '+n);m.use_nodes=True;mats[n]=m;nt=m.node_tree;return m,nt,next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
class K:
 def __init__(s,nt):s.nt=nt;s.l=nt.links.new;s.tc=s.N('ShaderNodeTexCoord').outputs['Object']
 def N(s,t,**k):
  x=s.nt.nodes.new(t)
  for q,v in k.items():setattr(x,q,v)
  return x
 def noise(s,sc,d=5,st=(1,1,1)):
  q=s.N('ShaderNodeMapping');q.inputs['Scale'].default_value=st;q.inputs['Location'].default_value=(3.71,5.37,1.93);s.l(s.tc,q.inputs[0]);t=s.N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=d;s.l(q.outputs[0],t.inputs['Vector']);return t.outputs[0]
 def ramp(s,f,st,const=False):
  r=s.N('ShaderNodeValToRGB');e=r.color_ramp.elements
  if const:r.color_ramp.interpolation='CONSTANT'
  while len(e)<len(st):e.new(.5)
  for q,(p,c) in zip(e,st):q.position=p;q.color=(*c,1)
  s.l(f,r.inputs[0]);return r.outputs[0]
 def mul(s,a,b,k=1):
  x=s.N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=k;s.l(a,x.inputs[6]);s.l(b,x.inputs[7]);return x.outputs[2]
 def math(s,op,a,b=None):
  x=s.N('ShaderNodeMath',operation=op);s.l(a,x.inputs[0])
  if b is not None:
   if isinstance(b,(int,float)):x.inputs[1].default_value=b
   else:s.l(b,x.inputs[1])
  return x.outputs[0]
 def attr(s):return s.N('ShaderNodeAttribute',attribute_name='pl').outputs['Fac']
 def seam(s,f,w=.09):g=s.math('FRACT',f);return s.ramp(g,[(0,(.25,)*3),(w,(1,)*3),(1-w,(1,)*3),(1,(.25,)*3)])
 def bump(s,h,p,st,di):
  b=s.N('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;s.l(h,b.inputs['Height']);s.l(b.outputs[0],p.inputs['Normal'])
G=lambda x:(x,)*3
def wood(n,c0,c1,rough=.5,sc=8,st=(.25,2.5,3.5),plank=None):
 m,nt,p=mat(n);k=K(nt);g=k.noise(sc,8,st);c=k.ramp(g,[(.3,c0),(.7,c1)])
 if plank:
  s=k.seam(k.math('MULTIPLY',k.attr(),plank));c=k.mul(c,s,.85);k.bump(k.math('ADD',g,s),p,.35,.006)
 else:k.bump(g,p,.25,.006)
 k.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;return k,c,p
wood('Noten',(.06,.026,.012),(.17,.078,.034));wood('Rondhout',(.20,.105,.045),(.36,.205,.095),.45,9,(3,3,.3));wood('Paneel',(.16,.075,.032),(.30,.155,.070),.5)
wood('Groen',(.014,.050,.038),(.024,.078,.060),.42);wood('Teer',(.012,.009,.007),(.035,.025,.018),.42)
def img(k,f,cs=True):
 x=k.N('ShaderNodeTexImage');x.image=bpy.data.images.load(TEX+'/'+f,check_existing=True);x.interpolation='Cubic'
 if not cs:x.image.colorspace_settings.name='Non-Color'
 k.l(k.N('ShaderNodeAttribute',attribute_name='tx').outputs['Vector'],x.inputs[0]);return x.outputs[0]
def hsv(k,c,s,v,h=.5):
 x=k.N('ShaderNodeHueSaturation');x.inputs['Hue'].default_value=h;x.inputs['Saturation'].default_value=s;x.inputs['Value'].default_value=v;k.l(c,x.inputs['Color']);return x.outputs[0]
def sat(k,c):x=k.N('ShaderNodeSeparateColor',mode='HSV');k.l(c,x.inputs[0]);return x.outputs[1]
def bw(k,c):x=k.N('ShaderNodeRGBToBW');k.l(c,x.inputs[0]);return x.outputs[0]
def sep(k,c):x=k.N('ShaderNodeSeparateColor');k.l(c,x.inputs[0]);return x.outputs
m,nt,p=mat('Romp');k=K(nt);e=img(k,'eik.jpg');at=k.math('ADD',k.attr(),-1.5);at=k.math('ADD',at,k.math('MULTIPLY',k.math('ADD',k.noise(5,4),-.5),.03))
c=k.mul(e,k.ramp(at,[(.0,(.10,.085,.075)),(.255,(.13,.10,.085)),(.30,(.80,.72,.62)),(.55,(.92,.85,.75))]));c=k.mul(c,k.ramp(k.noise(2.2,6),[(.3,G(.62)),(.65,G(1))]),.8)
k.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.44;p.inputs['Coat Weight'].default_value=.18;p.inputs['Coat Roughness'].default_value=.3;k.bump(bw(k,e),p,.55,.006)
m,nt,p=mat('Dek');k=K(nt);e=img(k,'eik.jpg');k.l(hsv(k,e,.85,1.25),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.7;k.bump(bw(k,e),p,.4,.004)
def carved(n,f,hf,em):
 m,nt,p=mat(n);k=K(nt);e=img(k,f);h=img(k,hf,False);hs=sep(k,h);hg=hs[0]
 k.l(hsv(k,e,1.08,1.35),p.inputs['Base Color']);k.l(k.ramp(hg,[(.30,G(0)),(.62,G(.28))]),p.inputs['Metallic']);k.l(k.ramp(hg,[(.25,G(.55)),(.7,G(.34))]),p.inputs['Roughness']);k.bump(k.math('ADD',hg,k.math('MULTIPLY',bw(k,e),.12)),p,.55,.008)
 if em:k.l(k.mul(k.mul(k.ramp(bw(k,e),[(.02,G(.03)),(.16,(.60,.17,.025)),(.5,(1,.36,.06)),(.9,(1,.55,.16))]),k.ramp(sat(k,e),[(.18,G(.03)),(.42,G(1))])),(lambda x:(k.l(hs[1],x.inputs[0]),k.l(hs[1],x.inputs[1]),k.l(hs[1],x.inputs[2]),x.outputs[0])[-1])(k.N('ShaderNodeCombineColor'))),p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1.25
carved('Spiegel','spiegel.jpg','spiegel_hoogte.jpg',True);carved('Fries','fries.jpg','fries_hoogte.jpg',False)
def plain(n,c,r=.5,me=0,em=0,ec=None):
 m,nt,p=mat(n);p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
 if em:p.inputs['Emission Color'].default_value=(*(ec or c),1);p.inputs['Emission Strength'].default_value=em

m,nt,p=mat('Goud');k=K(nt);g=k.noise(22,6);k.l(k.ramp(g,[(.30,(.16,.075,.02)),(.48,(.55,.30,.075)),(.7,(.74,.46,.14))]),p.inputs['Base Color']);k.l(k.ramp(g,[(.3,G(.62)),(.65,G(.30))]),p.inputs['Roughness']);p.inputs['Metallic'].default_value=.8;k.bump(g,p,.25,.004)
plain('Brons',(.17,.105,.045),.4,.8);plain('Zwart',(.012,.010,.009),.55);plain('Rood',(.24,.022,.012),.5);plain('Touw',(.115,.075,.042),.9)
plain('Raam',(.22,.10,.03),.12,0,.75,(1,.36,.07));plain('Lantaarn',(.4,.18,.05),.2,0,.9,(1,.28,.035))
def cloth(n,c0,c1,tr,seams):
 m,nt,p=mat(n);k=K(nt);c=k.ramp(k.noise(3.2,7),[(.28,c0),(.68,c1)])
 if seams:
  c=k.mul(c,k.ramp(k.noise(70,3),[(.3,G(.88)),(.7,G(1))]));s=k.seam(k.attr(),.035);c=k.mul(c,s,.45);k.bump(k.math('ADD',s,k.noise(6,5)),p,.25,.012)
 k.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.88;t=k.N('ShaderNodeBsdfTranslucent');k.l(c,t.inputs[0]);x=k.N('ShaderNodeMixShader');x.inputs[0].default_value=tr
 o=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL');k.l(p.outputs[0],x.inputs[1]);k.l(t.outputs[0],x.inputs[2]);k.l(x.outputs[0],o.inputs[0])
m,nt,p=mat('Zeil');k=K(nt);e=img(k,'zeil.jpg');c=k.mul(e,k.ramp(k.noise(1.7,6),[(.28,(.92,.83,.70)),(.65,(1.0,.97,.90))]));k.l(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.88;k.bump(k.math('ADD',bw(k,e),k.math('MULTIPLY',k.noise(5,5),.35)),p,.45,.012)
q=k.N('ShaderNodeBsdfTranslucent');k.l(c,q.inputs[0]);x=k.N('ShaderNodeMixShader');x.inputs[0].default_value=.45;o=next(y for y in nt.nodes if y.type=='OUTPUT_MATERIAL');k.l(p.outputs[0],x.inputs[1]);k.l(q.outputs[0],x.inputs[2]);k.l(x.outputs[0],o.inputs[0])
cloth('Vlag oranje',(.80,.20,.015),(.95,.30,.03),.4,False);cloth('Vlag rood',(.50,.012,.015),(.65,.02,.02),.4,False);cloth('Vlag wit',(.74,.70,.62),(.88,.85,.78),.4,False);cloth('Vlag blauw',(.012,.045,.20),(.02,.075,.32),.4,False)
ship=B.obj('VOC-schip',mats);flag=F.obj('VOC-vlag',mats);flag.parent=ship
g=flag.vertex_groups.new(name='wind');[g.add([i],F.a[i]**.8,'REPLACE') for i in range(len(F.v))]
w=flag.modifiers.new('Wapperen','WAVE');w.use_normal=True;w.use_x=True;w.use_y=False;w.use_cyclic=True;w.height=.045;w.width=.20;w.narrowness=9;w.speed=.022;w.time_offset=-200;w.vertex_group='wind'
[i.pack() for i in bpy.data.images if i.source=='FILE' and i.packed_file is None]
bpy.data.libraries.write(OUT,{ship,flag},compress=True,fake_user=True);print('SCHIP',len(B.f),len(F.f),[round(x,2) for x in ship.dimensions],round(min(v[0] for v in B.v),2))
if TEST:
 S_=bpy.context.scene
 m,nt,p=mat('Tafel');p.inputs['Base Color'].default_value=(.20,.14,.09,1);p.inputs['Roughness'].default_value=.6;bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(m)
 def L(at,to,e,c,s):
  l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=c;l.size=s;o=bpy.data.objects.new('l',l);S_.collection.objects.link(o);o.location=at;o.rotation_euler=(V(to)-V(at)).to_track_quat('-Z','Y').to_euler()
 L((-3,-4,4),(0,0,.8),190,(1,.84,.66),1);L((4,3,2.4),(0,0,.8),170,(1,.55,.25),.6);L((0,-6,2),(0,0,1),45,(.6,.75,1),4);L((-5,1.5,2.6),(-1.2,0,.8),70,(1,.86,.7),.8)
 cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S_.collection.objects.link(co);S_.camera=co;cam.lens=60
 S_.render.engine='CYCLES';S_.cycles.samples=40;S_.cycles.use_denoising=True;S_.cycles.max_bounces=4;S_.render.resolution_x,S_.render.resolution_y=1280,800;S_.view_settings.look='AgX - Medium High Contrast'
 for n,at,to,fr in((('zij',(.6,-8.6,1.9),(.2,0,1.27),10),('achter',(-4.6,-3.0,1.7),(-.6,0,1.0),20),('spiegel',(-3.6,-1.0,1.15),(-1.2,0,.86),20)) if not SHOT else [s for s in (('zij',(.6,-8.6,1.9),(.2,0,1.27),10),('achter',(-4.6,-3.0,1.7),(-.6,0,1.0),20),('spiegel',(-3.6,-1.0,1.15),(-1.2,0,.86),20)) if s[0]==SHOT]):
  co.location=at;co.rotation_euler=(V(to)-V(at)).to_track_quat('-Z','Y').to_euler();S_.frame_set(fr);S_.render.filepath=f'{TEST}/{n}.png';t=time.time();bpy.ops.render.render(write_still=True);print('BEELD',n,round(time.time()-t,1))

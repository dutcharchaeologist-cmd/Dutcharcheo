"""krotoa2kr: zelfde figuur als krotoa2 (lijf, gezicht, kleding uit het bestand), met nieuw haar van echte krullen, zachte haargrens en een gewone linnen halsrand"""
import sys,json,numpy as np
from scipy.spatial import cKDTree
from PIL import Image,ImageFilter
from scipy import ndimage as nd
M='/tmp/claude-0/s/482401277063/scratchpad/kaap/';VAN,NAAR=(sys.argv+['krotoa2','krotoa2kr'][len(sys.argv)-1:])[1:3];f=.93/17.2;rng=np.random.default_rng(1658)
b=open(M+f'mens/afv/{VAN}.mens','rb').read();n=int(np.frombuffer(b,'<i4',1)[0]);K=json.loads(b[4:4+n]);o=4+n
VEL=dict(pos=('<f4',3),nor=('i1',4),uv=('<f4',2),gew=('u1',4),ex=('u1',4),dk=('<f4',3),da=('<f4',3),dm=('<f4',3))
D=[]
for d in K['delen']:
    q=dict(naam=d['naam'],mat=d['mat'],idx=np.frombuffer(b,'<u4',d['m'],o+d['idx']).reshape(-1,3).copy())
    for a,(t,c) in VEL.items():
        if a in d:q[a]=np.frombuffer(b,t,d['n']*c,o+d[a]).reshape(-1,c).copy()
    D.append(q)
deel=lambda s:[q for q in D if q['naam']==s][0]
nm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
sst=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
# ---------- assen van het hoofd uit de ogen: X naar voren, Y omhoog, Z opzij
H=deel('huid');oo=deel('oog')['pos'];mid=np.median(oo[:,2]);R_=oo[oo[:,2]>mid].mean(0);L_=oo[oo[:,2]<mid].mean(0);oog=(R_+L_)/2;az=nm(R_-L_);ax=nm(np.cross([0,1,0],az));ay=np.cross(az,ax);As=np.stack([ax,ay,az]);naarh=lambda p:((p-oog)@As.T)/f;uith=lambda q:(q@As)
P=naarh(H['pos']);T=H['idx'];kop=H['gew'][:,1]>230;kp=P[kop&(P[:,1]>-.3)];x1=kp[:,0].max();x0=kp[:,0].min();cx=(x0+x1)/2;print('kop',x0,x1,kp[:,1].max(),np.abs(kp[:,2]).max())
def haarlijn(q):
    """hoogte boven de haargrens (in f), negatief is kale huid"""
    s=(q[...,0]-cx)/(x1-cx);z=q[...,2];l=np.interp(s,[-1,-.45,-.12,.08,.22,.40,.58,.80,1.],[-.75,-.72,-.42,-.20,-.06,.20,.46,.59,.60]);return q[...,1]-l-.018*np.sin(z*7.3+.7)-.010*np.sin(z*17.+2.)
# ---------- haarwortels in de huidkaart geschilderd: van huid naar donker in een zachte overgang
im=Image.open(M+'film/tex/'+H['mat']['map']).convert('RGB');w=im.size[0];tx=np.asarray(im).astype(float)/255;PM=np.full((w,w,3),np.nan,np.float32);uv=H['uv']
tk=T[(kop[T]).all(1)&(P[T][:,:,1]>-1.1).all(1)]
for t in tk:
    c=uv[t]*[w,-w]+[0,w]-.5;lo=np.maximum(np.floor(c.min(0)).astype(int)-1,0);hi=np.minimum(np.ceil(c.max(0)).astype(int)+2,w)
    if (hi-lo).max()>400:continue
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]));e1,e2=c[1]-c[0],c[2]-c[0];de=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(de)<1e-9:continue
    dx,dy=X-c[0,0],Y-c[0,1];u=(dx*e2[1]-dy*e2[0])/de;v=(dy*e1[0]-dx*e1[1])/de;m=(u>-.03)&(v>-.03)&(u+v<1.03);PM[Y[m],X[m]]=(P[t[0]]*(1-u-v)[m][:,None]+P[t[1]]*u[m][:,None]+P[t[2]]*v[m][:,None])
ok=~np.isnan(PM[...,0]);iu=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True) if 0 else None
di,(iy,ix)=nd.distance_transform_edt(~ok,return_indices=True);PF=PM[iy,ix];d=haarlijn(PF)
oor=lambda U:np.max([1-sst(np.hypot((U[...,0]-cx_)/.034,(U[...,1]-cy_)/.036),.82,1.05) for cx_,cy_ in((765/900,1-333/900),(765/900,1-597/900))],0)
yy,xx=np.mgrid[0:w,0:w];OM=oor(np.stack([(xx+.5)/w,1-(yy+.5)/w],-1))
rr=np.random.default_rng(3);n1=nd.gaussian_filter(rr.normal(size=(w,w)),(1.1,3.));n1/=n1.std();n2=nd.gaussian_filter(rr.normal(size=(w,w)),9);n2/=n2.std()
m=sst(d+.035*n1+.025*n2,-.13,.24)**1.15*(1-OM)*(di<8);dn=np.array([.085,.062,.050]);do=(tx.mean(-1,keepdims=True)*.0+dn*(1+.16*np.clip(n1,-2,2))[...,None])
# de kortgeknipte schaduw uit de oude kaart onder de nieuwe haargrens weghalen: daar gewone voorhoofdshuid
g=tx.copy();sel=(d<-.02)&(d>-.75)&(di<8)&(PF[...,0]>cx-.05)&(PF[...,1]>.25);ref=tx[ok&(d<-.12)&(PF[...,1]>.18)&(PF[...,1]<.40)&(np.abs(PF[...,2])<.45)&(PF[...,0]>cx)].mean(0);print('voorhoofd',ref)
tx=tx*(1-m[...,None]*.965)+do*m[...,None]*.965;Image.fromarray((np.clip(tx,0,1)*255).astype(np.uint8)).save(M+f'film/tex/mens/v2_{NAAR}.jpg',quality=94);H['mat']=dict(H['mat'],map=f'mens/v2_{NAAR}.jpg')
# ---------- krullen
Nh=nm(H['nor'][:,:3].astype(float))@As.T;dv=haarlijn(P);ov=oor(uv)
tk=T[(kop[T]).all(1)&(dv[T].max(1)>-.12)&(ov[T].max(1)<.5)&(P[T][:,:,1]>-.95).all(1)];A=P[tk];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)
oorp=P[(ov>.5)&kop];oT=cKDTree(oorp)
def wortels(m_,keur):
    t=rng.choice(len(tk),m_*8,p=ar/ar.sum());w_=rng.dirichlet((1,1,1),m_*8);q=(P[tk[t]]*w_[:,:,None]).sum(1);nn=nm((Nh[tk[t]]*w_[:,:,None]).sum(1));k=np.where((rng.random(len(q))<keur(haarlijn(q)))&((q[:,1]>-.34)|(np.abs(q[:,2])<.42)))[0][:m_];return q[k],nn[k]
def krullen(q,nn,L,r,spoed,br,nseg,plat,tint0,bos=None):
    """elke krul: een smal lint dat om zijn groeirichting draait"""
    m_=len(q);u=np.linspace(0,1,nseg+1);voor=sst(q[:,0],cx+.05,cx+.75)
    kam=np.stack([-1.0*np.ones(m_),.55*voor-.55*(1-voor),.30*np.sign(q[:,2])*np.minimum(1,np.abs(q[:,2])*2)],1);kam=nm(kam-nn*(kam*nn).sum(1,keepdims=True))
    ri=nm(nn*(1-plat)[:,None]+kam*plat[:,None]+rng.normal(0,.20,(m_,3))*(1-.6*plat)[:,None]);a=nm(np.cross(ri,rng.normal(size=(m_,3))));c=np.cross(ri,a)
    fa=rng.uniform(0,6.283,m_);tw=L/spoed*rng.choice([-1,1],m_);am=np.minimum(1,u[None]*L[:,None]/(r[:,None]*1.2));h=6.283*tw[:,None]*u[None]+fa[:,None]
    if bos is not None:                                              # haren van een lokje draaien samen: zo zie je echte krulletjes
        ri=nm(ri[bos]*.80+ri*.20+.25*nn);a=nm(a[bos]-ri*(a[bos]*ri).sum(1,keepdims=True));c=np.cross(ri,a);tw=tw[bos]*L/L[bos];h=6.283*tw[:,None]*u[None]+(fa[bos]+rng.normal(0,.45,m_))[:,None]
    pad=q[:,None]-nn[:,None]*.012+ri[:,None]*(L[:,None]*u[None])[...,None]+(a[:,None]*np.cos(h)[...,None]+c[:,None]*np.sin(h)[...,None])*(r[:,None]*am)[...,None]
    pad[...,1]-=(.16*L[:,None]*u[None]**2)*(1-plat)[:,None]
    los=((pad-q[:,None])*nn[:,None]).sum(-1);pad+=nn[:,None]*np.maximum(0,.010+.0*u[None]-los)[...,None]*(u[None]>0)[...,None]
    tg=nm(np.gradient(pad,axis=1));uit=nm(pad-(q[:,None]+ri[:,None]*(L[:,None]*u[None])[...,None])+nn[:,None]*.6*r[:,None,None]);bn=nm(np.cross(tg,uit));uit=np.cross(bn,tg);uit*=np.sign((uit*nn[:,None]).sum(-1,keepdims=True)+.35)
    wd=br[:,None]*np.clip(np.minimum(.55+u*3,(1.02-u)*3.2),0,1)[None]
    X=np.stack([pad-bn*wd[...,None]*.5,pad+bn*wd[...,None]*.5],2);No=nm(np.stack([uit-bn*.75,uit+bn*.75],2)+nn[:,None,None]*.45)
    ns=nseg+1;ba=np.arange(m_)[:,None,None]*(2*ns)+np.arange(nseg)[None,:,None]*2;I=np.concatenate([ba+np.array([0,2,3]),ba+np.array([0,3,1])],1).reshape(-1,3)
    UV=np.stack([(rng.uniform(0,60,m_))[:,None,None]+np.array([0,.035])[None,None]*np.ones((m_,ns,1)),np.repeat((L[:,None]*u[None])[...,None],2,2)*1.4],-1)
    hoog=np.clip(los/.24,0,1);ao=np.clip(tint0[:,None]+(1-tint0[:,None])*sst(hoog,.05,.95),0,1)*rng.uniform(.50,1.,m_)[:,None]
    return X.reshape(-1,3),No.reshape(-1,3),UV.reshape(-1,2),np.repeat(ao[...,None],2,2).reshape(-1),I
S=[]
q,nn=wortels(9500,lambda d:sst(d,-.03,.26)*.98);d=haarlijn(q);bi=sst(d,.02,.55);_,bo=cKDTree(q[:1500]).query(q);zij=1-.26*sst(np.abs(q[:,2]),.50,.82);od=oT.query(q)[0];kn=sst(od,.05,.40);m_=len(q)
L=(.15+.20*bi*(.45+.55*kn))*zij*rng.uniform(.80,1.10,m_)*(1+.16*rng.uniform(-1,1,m_)[bo]);S.append(krullen(q,nn,L,rng.uniform(.050,.074,m_)[bo]*(.66+.34*bi),rng.uniform(.110,.150,m_)[bo],rng.uniform(.013,.025,m_)*(.62+.38*bi),30,np.clip(.72-.62*bi,.0,1)+.0*d,.26+.35*(1-bi),bo))
# fijne korte haartjes langs de grens: dunnen uit naar voorhoofd en slapen
q,nn=wortels(4600,lambda d:sst(d,-.15,.10)**1.7*(1-sst(d,.16,.34)));d=haarlijn(q);m_=len(q);k=sst(d,-.10,.14);S.append(krullen(q,nn,(.07+.12*k)*rng.uniform(.7,1.25,m_),rng.uniform(.012,.026,m_),rng.uniform(.09,.15,m_),rng.uniform(.0055,.0085,m_)*(.75+.45*k),12,np.full(m_,.86),np.full(m_,.75)))
V,No,UV,ao,I=[],[],[],[],[];off=0
for a,c,e,g_,i in S:V.append(a);No.append(c);UV.append(e);ao.append(g_);I.append(i+off);off+=len(a)
V=np.concatenate(V);No=np.concatenate(No);ao=np.concatenate(ao);m_=len(V);gw=np.zeros((m_,4),'u1');gw[:,1]=255;ex=np.zeros((m_,4),'u1');ex[:,0]=ao*255;ex[:,1]=255
D=[q for q in D if q['naam']!='krul']+[dict(naam='krul',mat=dict(soort='lok',kl=[.062,.046,.037]),pos=(uith(V*f)+oog).astype('<f4'),nor=(np.c_[uith(No),np.zeros(m_)]*127).astype('i1'),uv=np.concatenate(UV).astype('<f4'),gew=gw,ex=ex,idx=np.concatenate(I).astype('<u4'))]
# ---------- hals van het hemd: gladde rand, geen gestikte bies, wel een smal gerold zoompje
h=deel('hemd');h['mat']=dict(h['mat'],vuil=-.02);p=h['pos'].astype(float);_,first,inv=np.unique((p*1e5).round().astype(int),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();t=inv[h['idx']];e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1);e=e[e[:,0]!=e[:,1]];ue,cn=np.unique(e,axis=0,return_counts=True);r=ue[cn==1];bu={}
for a,c in r:bu.setdefault(a,[]).append(c);bu.setdefault(c,[]).append(a)
lus=[];gez=set()
for s in bu:
    if s in gez:continue
    l=[s];gez.add(s)
    while True:
        v=[c for c in bu[l[-1]] if c not in gez]
        if not v:break
        l.append(v[0]);gez.add(v[0])
    lus.append(l)
pw=p[first];lus=[l for l in lus if len(l)>20];print('randen',[(len(l),pw[l].mean(0).round(3).tolist()) for l in lus]);l=max(lus,key=lambda l:pw[l].mean(0)[1]);Q=pw[l]
# gelijkmatig verdelen en de rand glad maken (golfjes eruit, grote vorm blijft)
def rond_(Q,n):
    C=np.r_[Q,Q[:1]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,s[-1],n,endpoint=False),s,C[:,j]) for j in range(3)],1)
G=rond_(Q,360);F_=np.fft.rfft(G,axis=0);F_[7:]=0;F_[4:7]*=np.array([.8,.5,.25])[:,None];G=np.fft.irfft(F_,360,axis=0)
kt=cKDTree(G);dG=G[kt.query(Q)[1]]-Q;dd,ii=cKDTree(Q).query(p);print('randverschuiving',np.linalg.norm(dG,axis=1).max()/f);p+=dG[ii]*(1-sst(dd,.0,.42*f))[:,None]
h['pos']=p.astype('<f4')
# het zoompje: rolletje van 0,035 dm dik dat licht rimpelt
n_,mm=360,8;tg=nm(np.roll(G,-1,0)-np.roll(G,1,0));_,i=cKDTree(p).query(G);nn=nm(nd.gaussian_filter1d(h['nor'][i,:3].astype(float),6,axis=0,mode='wrap'));nn=nm(nn-tg*(nn*tg).sum(1,keepdims=True));sd=np.cross(tg,nn);hk=np.linspace(0,2*np.pi,mm,endpoint=False);s_=np.arange(n_)/n_;gof=1+.05*np.sin(s_*2*np.pi*13);C=G+nn*.004*f
Vh=C[:,None]+(nn[:,None]*(np.cos(hk)*.011)[None,:,None]+sd[:,None]*(np.sin(hk)*.026)[None,:,None])*f*gof[:,None,None];Nz=nm(nn[:,None]*(np.cos(hk)/.011)[None,:,None]+sd[:,None]*(np.sin(hk)/.026)[None,:,None])
ixx=lambda a,c:(a%n_)*mm+c%mm;a_,c_=np.meshgrid(np.arange(n_),np.arange(mm),indexing='ij');Ih=np.concatenate([np.stack([ixx(a_,c_),ixx(a_+1,c_),ixx(a_+1,c_+1)],-1),np.stack([ixx(a_,c_),ixx(a_+1,c_+1),ixx(a_,c_+1)],-1)]).reshape(-1,3)
fn=np.cross(Vh.reshape(-1,3)[Ih[:,1]]-Vh.reshape(-1,3)[Ih[:,0]],Vh.reshape(-1,3)[Ih[:,2]]-Vh.reshape(-1,3)[Ih[:,0]])
if (fn*Nz.reshape(-1,3)[Ih[:,0]]).sum()<0:Ih=Ih[:,::-1]
z=dict(naam='halszoom',mat=dict(h['mat']),pos=Vh.reshape(-1,3).astype('<f4'),nor=(np.concatenate([Nz.reshape(-1,3),np.zeros((n_*mm,1))],1)*127).astype('i1'),uv=np.stack([np.repeat(s_*9.,mm),np.tile(np.arange(mm)*.012,n_)],1).astype('<f4'),gew=np.repeat(h['gew'][i],mm,0),ex=np.repeat(h['ex'][i],mm,0),idx=Ih.astype('<u4'));z['ex'][:,1]=255;z['ex'][:,0]=np.maximum(z['ex'][:,0],150)
if 'da' in h:z['da']=np.repeat(h['da'][i],mm,0)
D.append(z)
# ---------- wegschrijven
B=[];off=0
def bij(a):
    global off
    c=np.ascontiguousarray(a).tobytes();c+=b'\0'*((-len(c))%4);B.append(c);r=off;off+=len(c);return r
K['delen']=[]
for q in D:
    e=dict(naam=q['naam'],mat=q['mat'],n=len(q['pos']),m=q['idx'].size,idx=bij(q['idx'].astype('<u4')))
    for a,(t,_) in VEL.items():
        if a in q:e[a]=bij(q[a].astype(t))
    K['delen'].append(e)
j=json.dumps(K).encode();j+=b' '*((-len(j)-4)%4);pad=M+f'mens/afv/{NAAR}.mens'
with open(pad,'wb') as hh:hh.write(np.array([len(j)],'<i4').tobytes());hh.write(j);[hh.write(c) for c in B]
print(NAAR,sum(len(q['pos']) for q in D),'punten',sum(len(q['idx']) for q in D),'driehoeken',off/1e6,'MB')

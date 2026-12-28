# land, water en grondschildering van 1660: hoogte en kustafstand (binnen fijn, buiten grof), grondkaart 4096, bomen
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import json,numpy as np,cv2,time
from pyproj import Transformer
t0=time.time();N=WERK+'nyc/';U=WERK+'ny/film/';S=json.load(open(N+'data/stad1660.json'))
T=Transformer.from_crs(4326,2263,always_xy=True);OX,OY=T.transform(-74.01370,40.70415);F=.3048006096012192
LL=lambda L:np.stack([(lambda x,y:((x-OX)*F,(y-OY)*F))(*T.transform(lo,la)) for la,lo in L])
k=np.array(S['kust']);NW=np.array([(330,1600),(560,2700),(760,4200),(1200,9000)]);NO=np.array([(9000,12000),(2900,5200),(2450,3300),(2420,2100),(2380,1200),(2180,880),(1700,870),(1250,820),(900,640),(720,470),(600,300)])
man=np.concatenate([NW[::-1],[(110,760)],k[1:-1],NO[::-1]])
li=LL([(40.7300,-73.9620),(40.7180,-73.9665),(40.7080,-73.9705),(40.7030,-73.9720),(40.6985,-73.9755),(40.7000,-73.9800),(40.7048,-73.9830),(40.7046,-73.9900),(40.7030,-73.9955),(40.6995,-73.9982),(40.6950,-74.0008),(40.6905,-74.0035),(40.6860,-74.0065),(40.6815,-74.0105),(40.6775,-74.0150),(40.6730,-74.0165),(40.6690,-74.0110),(40.6700,-74.0010),(40.6640,-74.0010),(40.6560,-74.0130),(40.6400,-74.0300),(40.6100,-74.0400),(40.5800,-74.0000),(40.5800,-73.7000),(40.8000,-73.7000),(40.7900,-73.8600),(40.7750,-73.9300),(40.7500,-73.9550)])
gi=LL([(40.6935,-74.0165),(40.6925,-74.0130),(40.6900,-74.0125),(40.6880,-74.0145),(40.6880,-74.0175),(40.6900,-74.0195),(40.6920,-74.0190)])
nj=LL([(40.7600,-74.0230),(40.7350,-74.0290),(40.7150,-74.0350),(40.7070,-74.0370),(40.7000,-74.0560),(40.6900,-74.0700),(40.6650,-74.1000),(40.6500,-74.1300),(40.6500,-74.5000),(40.9000,-74.5000),(40.9000,-73.9500)])
def ruis(sh,cel,z):
    r=np.random.default_rng(z);h,w=sh;o=np.zeros(sh,np.float32);a=1;s=0
    for c in cel:g=r.random((int(h/c)+3,int(w/c)+3)).astype(np.float32);o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);s+=a;a*=.5
    return o/s
def veld(x0,y0,nx,ny,st):   # rij 0 = noord
    M=np.zeros((ny,nx),np.uint8)
    for q in(man,li,gi,nj):cv2.fillPoly(M,[np.round(((q-[x0,y0])/st*[1,-1]+[0,ny-1])*16).clip(-3e6,3e6).astype(np.int32)],1,cv2.LINE_8,4)
    d=cv2.distanceTransform(M,cv2.DIST_L2,5)*st-cv2.distanceTransform(1-M,cv2.DIST_L2,5)*st;return M,d.astype(np.float32)
# binnen: -760..1040 oost, -760..1240 noord, 3 m
def hoogte(M,d,st,x0,y0,nx,ny):
    X=x0+np.arange(nx)*st;Y=y0+(ny-1-np.arange(ny))*st;X,Y=np.meshgrid(X,Y);r=ruis(M.shape,[int(260/st)+1,int(90/st)+1,int(34/st)+1],5)
    s=np.clip(d,0,None);ss=lambda v,a,b:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1));h=1.5*ss(s,0,9)+3.0*ss(s,8,70)+3.6*ss(s,70,260)+(r-.5)*3.2*ss(s,30,160)
    inl=ss(s,300,1500);h+=inl*(r-.35)*26;L=(X>1300)&(Y<900);h=np.where(L,h+ss(s,20,140)*16*(.6+.8*r),h);h=np.where(d<0,np.maximum(-6,d*.09-.5),h)
    f=np.hypot(X+20,Y);g=ss(-f,-118,-72);h=np.where(d>0,h*(1-g)+6.4*g,h);return h.astype(np.float32)
x0,y0,st,nx,ny=-760,-760,3.,601,667;M,d=veld(x0,y0,nx,ny,st);h=hoogte(M,d,st,x0,y0,nx,ny)
X0,Y0,ST,NX,NY=-7000,-9000,60.,300,330;MM,DD=veld(X0,Y0,NX,NY,ST);HH=hoogte(MM,DD,ST,X0,Y0,NX,NY)
np.concatenate([h.ravel(),d.ravel()]).astype(np.float32).tofile(U+'bin_/land_in.bin');np.concatenate([HH.ravel(),DD.ravel()]).astype(np.float32).tofile(U+'bin_/land_uit.bin')
Xm,Ym,Sm,Nm,Km=-1400,-2600,12.,500,460;M3,D3=veld(Xm,Ym,Nm,Km,Sm);H3=hoogte(M3,D3,Sm,Xm,Ym,Nm,Km);np.concatenate([H3.ravel(),D3.ravel()]).astype(np.float32).tofile(U+'bin_/land_mid.bin')
# grondkaart: 4096 px over -480..748 oost, -480..748 noord (0.3 m per beeldpunt)
gx,gy,gs,gn=-480,-480,.3,4096;P=lambda q:np.round(((np.asarray(q,float)-[gx,gy])/gs*[1,-1]+[0,gn])*16).astype(np.int32);R=ruis((gn,gn),[400,130,40,12],9);R2=ruis((gn,gn),[60,18,6,3],11)
def kl(a,b,r):return (np.array(a,np.float32)*(1-r[...,None])+np.array(b,np.float32)*r[...,None])
gras=kl((82,88,50),(122,118,74),np.clip(R*1.7-.35,0,1))*(.78+.44*R2)[...,None];aard=kl((132,110,80),(170,148,112),np.clip(R2*1.6-.3,0,1))*(.84+.32*R)[...,None]
G=gras.copy();rng=np.random.default_rng(3);B=[]
def lijn(p,q,w):m=np.zeros((gn,gn),np.uint8);cv2.line(m,tuple(P([p])[0]),tuple(P([q])[0]),255,max(1,int(w/gs)),cv2.LINE_AA,4);return m
stad=np.zeros((gn,gn),np.uint8);wal=np.array(S['wal']);cv2.fillPoly(stad,[P(np.concatenate([k[1:24],[k[-2]],wal[::-1]]))],255,cv2.LINE_AA,4);sf=cv2.GaussianBlur(stad,(0,0),14).astype(np.float32)/255
G=G*(1-sf[...,None])+aard*sf[...,None]
def binnen(poly,pts):return np.array([cv2.pointPolygonTest(np.asarray(poly,np.float32),(float(a),float(b)),True) for a,b in pts])
for bi,b in enumerate(S['blokken']):
    q=np.array(b['p']);m=np.zeros((gn,gn),np.uint8);cv2.fillPoly(m,[P(q)],255,cv2.LINE_AA,4);mf=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255;G=G*(1-mf*.9)+(gras*np.array([1.02,1.04,.92]))*mf*.9
    c=q.mean(0);L=np.linalg.norm(np.roll(q,-1,0)-q,axis=1);i=L.argmax();u=(q[(i+1)%len(q)]-q[i])/L[i];v=np.array([-u[1],u[0]]);r=max(np.linalg.norm(q-c,axis=1));a=-r
    while a<r:
        w=rng.uniform(11,19);e=-r
        while e<r:
            l=rng.uniform(13,26);mid=c+u*(a+w/2)+v*(e+l/2);dd=binnen(q,[mid])[0]
            if dd>7:
                s=rng.random();hk=np.array([mid+u*w*.43*sx+v*l*.43*sy for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]);mm=np.zeros((gn,gn),np.uint8) if 0 else None
                bb=P(hk)//16;xa,ya=bb.min(0)-3;xb,yb=bb.max(0)+3;xa,ya=max(xa,0),max(ya,0);sub=G[ya:yb,xa:xb]
                if sub.size:
                    z=np.zeros(sub.shape[:2],np.uint8);cv2.fillPoly(z,[P(hk)-np.array([xa,ya])*16],255,cv2.LINE_AA,4);zf=z.astype(np.float32)[...,None]/255
                    if s<.42:
                        yy,xx=np.mgrid[ya:yb,xa:xb];wx=gx+xx*gs;wy=gy+(gn-yy)*gs;rij=(wx*u[0]+wy*u[1]) if rng.random()<.5 else (wx*v[0]+wy*v[1]);g=(.5+.5*np.sin(rij*2*np.pi/1.3))[...,None];kk=np.array([(62,86,34),(92,108,40),(74,96,52),(110,104,48)][rng.integers(0,4)],np.float32);sub[:]=sub*(1-zf*.85)+(kk*g+np.array((104,82,56),np.float32)*(1-g))*zf*.85
                    elif s<.80:
                        for p1 in np.arange(-w*.36,w*.37,4.6):
                            for p2 in np.arange(-l*.36,l*.37,4.8):
                                o=mid+u*p1+v*p2+rng.normal(0,.35,2)
                                if rng.random()<.86:B.append((o[0],o[1],rng.uniform(1.4,2.3),0))
                    else:sub[:]=sub*(1-zf*.5)+np.array((118,122,58),np.float32)*zf*.5
                    cv2.polylines(sub,[ (P(hk)-np.array([xa,ya])*16)],True,(92,80,58),1,cv2.LINE_AA,4)
            e+=l
        a+=w
# fort binnen: zand; strandje; gracht
mf=np.zeros((gn,gn),np.uint8);cv2.fillPoly(mf,[P(np.array(S['fort'])*1.0)],255,cv2.LINE_AA,4);f_=mf.astype(np.float32)[...,None]/255;G=G*(1-f_)+aard*1.08*f_
D=cv2.warpAffine(d,np.array([[gs/st,0,(gx-x0)/st],[0,gs/st,(ny-1)-((gy+gn*gs)-y0)/st]],np.float32),(gn,gn),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP);w=np.clip(1-(D-1+R2*5-2)/9,0,1)[...,None]*(D[...,None]>-8);G=G*(1-w*.85)+np.array((186,170,134),np.float32)*(.8+.35*R2[...,None])*w*.85
A=np.zeros((gn,gn),np.uint8)
for g,b in((S['gracht'],7.5),(S['bever'],3.6)):
    for p,q in zip(g[:-1],g[1:]):A=np.maximum(A,lijn(np.array(p),np.array(q),b))
kade=cv2.GaussianBlur(cv2.dilate(A,np.ones((9,9),np.uint8)),(0,0),1.5).astype(np.float32)[...,None]/255;G=G*(1-kade*.8)+np.array((112,92,66),np.float32)*kade*.8
cv2.imwrite(U+'tex/grond.jpg',np.clip(G,0,255).astype(np.uint8)[...,::-1],[1,91]);cv2.imwrite(U+'tex/grond_w.png',cv2.resize(A,(2048,2048),interpolation=cv2.INTER_AREA))
# bomen buiten de stad: bosjes en losse bomen (klein gebied; verderop doet het bladerdak het werk)
H=np.array([x[:2] for x in S['huizen']]);n=0
for _ in range(60000):
    p=np.array([rng.uniform(-300,1000),rng.uniform(-200,1200)]);i=int((p[0]-x0)/st);j=int((ny-1)-(p[1]-y0)/st)
    if d[j,i]<14 or R[int(np.clip(gn-(p[1]-gy)/gs,0,gn-1)),int(np.clip((p[0]-gx)/gs,0,gn-1))]<.47:continue
    if (p[0]-168)*(-.777)+(p[1]-401)*(-.63)>-22 or n>5200:continue
    B.append((p[0],p[1],rng.uniform(2.6,5.4),1));n+=1
B=[b for b in B if np.abs(H-np.array(b[:2])).max(1).min()>7.5];np.array(B,np.float32).tofile(U+'bin_/bomen.bin')
json.dump({'in':[x0,y0,st,nx,ny],'uit':[X0,Y0,ST,NX,NY],'mid':[Xm,Ym,Sm,Nm,Km],'grond':[gx,gy,gs*gn]},open(U+'tex/land.json','w'));json.dump(S,open(U+'tex/stad1660.json','w'));print('bomen',len(B),'land',round(float(M.mean()),3),'hoogte',h.max().round(1),round(time.time()-t0,1),'s')
cv2.imwrite(N+'foto/grond_k.jpg',cv2.resize(np.clip(G,0,255).astype(np.uint8)[...,::-1],(1400,1400),interpolation=cv2.INTER_AREA))

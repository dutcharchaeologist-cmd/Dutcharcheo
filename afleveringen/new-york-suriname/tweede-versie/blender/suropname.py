# suropname.py SHOT K UIT breedte samples : de shots aan de Suriname (fort, rivier, regenwoud), nagebouwd. Schepen komen van zee, dus van noord naar zuid de rivier op. K = 0 (begin) .. 1 (eind)
from sur3d import *
S_,K,U_,W_,SP=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);H_=W_*9//16
# camera: [plek, doel, lens] aan begin en eind ; vlag op het fort ; vloot: [x,y,koers,groot,zeil]
Z7=[(262,60,-92,1,0),(286,150,-91,1,1),(318,64,-93,1,0),(250,190,-90,0,1),(296,246,-92,0,0),(338,176,-91,0,1),(270,312,-90,0,0)]
SH={'6B':dict(cam=[((-318,-648,54),(6,-356,0),32),((-288,-622,50),(10,-350,0),33)],zon=(.64,.50,-.56),vlag='UNIE',vloot=[(252,-330,-96,0,3)],wie='EN',vaart=0,duur=5.4,lucht='kloofendal_48d_partly_cloudy_puresky_4k.hdr',stuk=150),
 '6N2':dict(cam=[((322,-205,62),(112,2,6),36),((286,-158,46),(112,2,8),38)],vlag='UNIE',vloot=[],duur=3.0),
 '6O':dict(cam=[((372,232,21),(158,16,11),34),((346,196,18),(150,10,12),35)],vlag='UNIE',vloot=Z7,wie='NL',vaart=2.2,duur=5.,vuur=0),
 '6R2':dict(cam=[((74,74,33),(122,-14,20),30),((84,62,31),(126,-22,21),31)],vlag='STATEN',vloot=[(236,-40,-88,1,3),(262,-122,-90,1,3),(290,40,-92,0,3)],wie='NL',vaart=0,duur=3.1),
 '7H':dict(cam=[((-70,-250,104),(150,34,2),31),((-18,-214,88),(150,30,4),32)],vlag='STATEN',vloot=[(250,-20,-88,1,3),(300,90,-92,0,3)],wie='NL',vaart=0,duur=4.4),
 '7J2':dict(cam=[((352,330,34),(196,40,8),36),((336,286,30),(182,24,9),36)],vlag='STATEN',vloot=[(266,170,-93,1,1),(300,104,-92,1,0),(246,78,-94,1,1),(312,232,-91,1,0),(270,262,-92,0,1)],wie='EN',vaart=2.6,duur=3.2)}[S_]
T=K*SH['duur'];wind=(-.86,-.45);t0=time.time();sc=leeg();G=SGrond();grond_neer();W=oerwoud();n,KB,KP=woud(G,W);surfort(G,1,None);surdorp(G);riet(G);riet_dak(G);PR_=plantage(G)
mx,my=FC.x-FR*.55,FC.y+FR*.75;o=vlag(SH['vlag'],10.5,6.6,T,.7,nx=70,ny=30);o.matrix_world=Matrix.Translation((mx,my,1.9+24.3))@Matrix.Rotation(atan2(wind[1],wind[0]),4,'Z')
r=np.random.default_rng(5);x=r.uniform(8,200,1600);y=r.uniform(-300,330,1600);k=(np.hypot(x-FC.x,y-FC.y)>62)&(G.kust(x,y)>5)&(G._p(SO,x,y,0)>.5)&~((x<128)&(y<-200));x,y=x[k],y[k]
for a,b,me,s0,s1 in((0,24,KP[0],.75,1.1),(24,46,KP[1],.75,1.1),(46,60,KP[2],.75,1.),(60,72,KB[1],.6,.9),(72,84,W['kroon'][2],.5,.8),(84,190,W['onder'][1],.35,.8),(190,300,KP[7],.6,1.2),(300,380,KP[4],.7,1.1),(380,430,KP[5],.7,1.2)):planten(G,x[a:b],y[a:b],me,s0,s1,5+a)
print('bomen',n,'%.0f s'%(time.time()-t0),flush=True)
u=K;(p0,q0,l0),(p1,q1,l1)=SH['cam'];p,q,l=V(p0).lerp(V(p1),u),V(q0).lerp(V(q1),u),l0+(l1-l0)*u;co=camera(p,q,l);bpy.context.view_layer.update();kr_=(q-p);lucht(SH.get('lucht','kloofendal_48d_partly_cloudy_puresky_4k.hdr'),SH.get('stuk',150),(kr_.x,kr_.y),1.05);zon(SH.get('zon',(-.60,-.42,-.50)),5.2,(1,.84,.62),1.)
Z=golven.Zee(.26,6.,radians(-80),1.0,4);w=zee(co,Z,2.+T,W_,H_,zeemat((.074,.062,.030),.05,.40),kust=G.kust,kustschuim=.25);SP_=[]
if SH['vloot']:
    ST={0:pinas_vast('vol',1.,1.),1:pinas_vast('half',{'*':1.,'forecourse':0.,'maincourse':0.,'mizzen_course':0.,'spritsail':0.},1.)};ST[3]=pinas_vast('dicht',0.,0.) if any(v[4]==3 for v in SH['vloot']) else None;zeildoek()
    for i,(x,y,k,g,zl) in enumerate(SH['vloot']):
        rd=radians(k);x+=cos(rd)*SH['vaart']*T;y+=sin(rd)*SH['vaart']*T;c,U,DO=ST[zl];s=1. if g else .70;M=zet(c,(x,y,-2.5*s),k,.6*sin(.8*T+i*2)+.8,.3*sin(T+i),s);vlaggen(M,U,SH['wie'],wind,T,i*1.9,oorlog=1,vlagschip=(i==1 and SH['wie']=='NL' and SH['vaart']>0));SP_.append(((x,y,0),k,.62 if SH['vaart'] else .1))
        if SH.get('vuur') and i in(0,2):# kruitdamp aan de kant van het fort
            kruitdamp([(M@DO[d]+V((-2.,0,0)),V((-1,0,.05)),8.5) for d in DO if (M@DO[d]).x<(M@V((0,0,0))).x][:8],.95,wind=wind,oud=.12+.5*K+.15*i,zaad=i+3)
    boegwater(w,SP_)
if SH.get('vuur'):kruitdamp([((FC.x+33,FC.y+7,8.),V((1,.25,.05)),9.),((FC.x+29,FC.y+19,8.),V((1,.5,.05)),9.)],.9,wind=wind,oud=.3+.4*K,zaad=9)
if S_=='6B':rook(PR_,16.,.5,(.80,.79,.77),wind=wind,zaad=4)
instel(U_,W_,H_,SP,.25,dr=4);heiig(4200,(.46,.54,.58));reken()
from kleuring import kleur
import cv2
cv2.imwrite(U_.replace('.png','_k.jpg'),kleur(cv2.imread(U_,-1)[...,:3],korrel=0),[1,96])

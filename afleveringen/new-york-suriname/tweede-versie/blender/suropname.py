# suropname.py SHOT K UIT breedte samples : de shots aan de Suriname (fort, rivier, regenwoud, plantage), nagebouwd. Schepen komen van zee, dus van noord naar zuid de rivier op. K = 0 (begin) .. 1 (eind)
from sur3d import *
S_,K,U_,W_,SP=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);H_=W_*9//16
# camera: [plek, doel, lens] aan begin en eind ; vlag op het fort ; vloot: [x,y,koers,schaal,zeil] ; zeil 0 vol, 1 half, 3 opgedoekt met dichte poorten, 4 opgedoekt met open poorten
# 6O: op zondag 27 februari 1667 (nieuwe stijl) lagen de vier grote schepen vlak voor het fort voor anker; bij de baai boven het fort werd geland (Byam)
Z4=[(214,106,-93,1.,4),(212,40,-90,1.,4),(209,-26,-88,1.,4),(204,-84,-91,.80,4)]
SH={'6B':dict(cam=[((-252,-652,47),(-26,-424,3),36),((-226,-626,43),(-22,-420,3),37)],zon=(.64,.50,-.56),vlag=None,vloot=[],wie='EN',vaart=0,duur=5.4,lucht='kloofendal_48d_partly_cloudy_puresky_4k.hdr',stuk=150),
 '6N2':dict(cam=[((262,-122,42),(110,2,3),38),((240,-98,35),(110,2,4),39)],vlag='UNIE',vloot=[],half=1,duur=3.0),
 '6O':dict(cam=[((108,204,30),(172,-14,5),34),((117,186,26),(174,-16,6),35)],vlag='UNIE',vloot=Z4,wie='NL',vaart=0,half=1,brand=1,duur=5.,open=1),
 '6R2':dict(cam=[((66,86,31),(124,-22,17),30),((76,74,29),(128,-28,18),31)],vlag='STATEN',vloot=[(226,-46,-88,1.,3),(262,-132,-90,1.,3),(300,46,-92,.7,3)],wie='NL',vaart=0,half=1,brand=1,duur=3.1),
 '7J2':dict(cam=[((352,330,34),(196,40,8),36),((336,286,30),(182,24,9),36)],vlag='STATEN',vloot=[(262,170,-92,1.,1),(300,104,-91,1.,0),(246,78,-92,1.,1),(308,226,-92,1.,0),(276,18,-90,.7,1)],wie='EN',vaart=2.6,duur=3.2,wind=(.12,-.99))}[S_]
T=K*SH['duur'];wind=SH.get('wind',(-.86,-.45));t0=time.time();sc=leeg();G=SGrond();grond_neer();W=oerwoud();plant_=S_=='6B'
n,KB,KP=woud(G,W,vrij_=(lambda x,y:(x>112)&(x<330)&(y>-480)&(y<-180)) if plant_ else (lambda x,y:(x>30)&(x<215)&(y>42)&(y<340)) if S_=='6O' else None,rand3d=S_=='6N2');print('bos %.0f s'%(time.time()-t0),flush=True);PR_=[];DR=[]
if not plant_:surfort(G,SH.get('half',0),None);DR=surdorp(G,SH.get('brand',0))
if S_ in('6R2','6O'):print('soldaten',fortvolk(1,S_=='6O'),flush=True)
if 1:pass
if not plant_ and S_!='7J2':hooggras(G,SH['cam'][0][0],PADEN,VLK if SH.get('brand') else [(e,q,7.5) for e,q,_ in DORP])
(p0,q0,l0),(p1,q1,l1)=SH['cam'];rietvelden(G,p0)
if plant_:PR_=plantage(G)
print('bouw %.0f s'%(time.time()-t0),flush=True);mx,my=FC.x-FR*.55,FC.y+FR*.75
if SH['vlag']:o=vlag(SH['vlag'],10.5,6.6,T,.7,nx=70,ny=30);o.matrix_world=Matrix.Translation((mx,my,1.9+24.3))@Matrix.Rotation(atan2(wind[1],wind[0]),4,'Z')
r=np.random.default_rng(5);x=r.uniform(8,200,1600);y=r.uniform(-300,330,1600);k=(np.hypot(x-FC.x,y-FC.y)>62)&(G.kust(x,y)>5)&(G._p(SO,x,y,0)>.5)&~((x<128)&(y<-200))&~((np.abs(x-90)<16)&(y>30));k&=np.hypot(x-SH['cam'][0][0][0],y-SH['cam'][0][0][1])>(95 if S_=='6O' else 60);x,y=x[k],y[k]
for a,b,me,s0,s1 in((0,24,W['palm'][0],.75,1.1),(24,46,W['palm'][1],.70,1.),(46,60,W['palm'][2],.75,1.1),(60,72,W['kroon'][0],.6,.9),(72,84,W['kroon'][2],.5,.8),(84,190,W['onder'][1],.35,.8),(190,300,pisang(5),.7,1.2),(300,380,W['onder'][2],.3,.6),(380,430,pisang(6),.7,1.2)):planten(G,x[a:b],y[a:b],me,s0,s1,5+a)
x=r.uniform(-60,190,700);y=r.uniform(-260,330,700);k=(np.hypot(x-FC.x,y-FC.y)>58)&(G.kust(x,y)>7)&(G._p(SO,x,y,0)>.5)&~((np.abs(x-92)<14)&(y>20))&~((x<128)&(y<-190));x,y=x[k],y[k]
for j in range(3):planten(G,x[j*42:(j+1)*42],y[j*42:(j+1)*42],stronk(j+1),.6,1.25,820+j)
planten(G,x[130:152],y[130:152],boomstam(1),.6,1.2,824)
u=K;p,q,l=V(p0).lerp(V(p1),u),V(q0).lerp(V(q1),u),l0+(l1-l0)*u;co=camera(p,q,l);bpy.context.view_layer.update();kr_=(q-p);lucht(SH.get('lucht','kloofendal_48d_partly_cloudy_puresky_4k.hdr'),SH.get('stuk',150),(kr_.x,kr_.y),1.05);zon(SH.get('zon',(-.60,-.42,-.50)),5.2,(1,.84,.62),1.)
Z=golven.Zee(.26,6.,radians(-80),1.0,4);w=zee(co,Z,2.+T,W_,H_,zeemat((.100,.076,.043),.07,.40,spiegel=.32,ondiep=(.150,.112,.064),troebel=.62 if plant_ else .30),kust=G.kust,kustschuim=.25);SP_=[];SCH=[]
if SH['vloot']:
    HALF={'*':1.,'forecourse':0.,'maincourse':0.,'mizzen_course':0.,'spritsail':0.};MK={0:lambda:pinas_vast('vol',1.,1.,latijn=0),1:lambda:pinas_vast('half',HALF,1.,latijn=0),3:lambda:pinas_vast('dicht',0.,0.,anker=1),4:lambda:pinas_vast('dichtopen',0.,1.,anker=1)};ST={z:MK[z]() for z in sorted(set(v[4] for v in SH['vloot'])|({1} if SH.get('open') else set()))};zeildoek();vs=SH['vaart']
    for i,(x,y,k,s,zl) in enumerate(SH['vloot']):
        rd=radians(k);x+=cos(rd)*vs*T;y+=sin(rd)*vs*T;c,U,DO=ST[zl];M=zet(c,(x,y,-2.5*s),k,.5*sin(.8*T+i*2)+(.8 if vs else .1),.3*sin(T+i),s);vlaggen(M,U,SH['wie'],wind,T,i*1.9,oorlog=1,vlagschip=(i==1 and SH['wie']=='NL' and SH.get('half',0)));SP_.append(((x,y,0),k,.62 if vs else .06));SCH.append((M,DO))
    if SH.get('open'):# de doggerboot, een kits en sloepen vol soldaten roeien en zeilen naar de baai boven het fort
        for i,(x,y,k,s) in enumerate(((205,-214,203,.36),(222,-262,205,.33))):c,U,_=ST[1];y-=.9*T;x-=1.6*T;M=zet(c,(x,y,-2.5*s),k,1.,0,s);SP_.append(((x,y,0),k,.25));vlaggen(M,U,SH['wie'],wind,T,i*2.,maat=.55,oorlog=0)
        for i,(x,y,k) in enumerate(((186,-168,196),(192,-190,200),(180,-206,192))):sloep((x-1.3*T,y-.35*T,.03),k,9.)
    boegwater(w,SP_)
if PR_:rook(PR_[::2]+[(PR_[1][0]+2.,PR_[1][1],PR_[1][2]+1.)],17.,.42,(.66,.64,.62),wind=wind,zaad=4)
if DR and S_=='6O':rook(DR,17.,.30,(.62,.60,.57),wind=wind,zaad=7)
KD=os.environ.get('KRUIT') and S_=='6O'
if KD:
    import kruit
    tk=K*5.16;rk=random.Random(5)
    for a,b,R_,z,f_ in((0.,.105,FB*.86,4.25,1.25),(0.,-.105,FB*.86,4.25,3.1),(tau/5,-.105,FB*.815,2.55,2.2)):q=a+b;kruit.schot(V((FC.x+cos(q)*(R_+2.4),FC.y+sin(q)*(R_+2.4),1.9+z+1.15)),(cos(a),sin(a),.03),tk-f_,wind,zaad=700+int(f_*10),kracht=.95)
    for i,(M,DO) in enumerate(SCH):FT=[(-.05,.55,1.7,1.1)[i]+(rk.uniform(0,1.0) if (i,q)!=(0,2) else -.03)+(2.3 if q%3==2 and i else 0) for q in range(16)];kruit.breedzij(M,DO,(-1,0),lambda q:tk-FT[q%16],wind,zaad=i+1)
instel(U_,W_,H_,SP,.25,dr=4);KD and kruit.snel(4.,1);heiig(4200,(.46,.54,.58));reken()
from kleuring import kleur
import cv2
cv2.imwrite(U_.replace('.png','_k.jpg'),kleur(cv2.imread(U_,-1)[...,:3],korrel=0),[1,96])

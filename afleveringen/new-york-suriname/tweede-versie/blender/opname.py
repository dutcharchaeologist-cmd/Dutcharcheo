# opname.py SHOT K UIT breedte samples : maakt een beeld van een stad- of zeeshot met precies de camera en de schepen uit de film. K = 0 (begin) .. 1 (eind)
from nieuwams import *
import json
S_,K,U_,W,SP=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);H=W*9//16
R={l.split()[0]:list(map(int,l.split()[1:])) for l in open(D+'shots.txt')};mod,f0,f1=R[S_];J=json.load(open(D+'cam_p%d.json'%mod));F=sorted(int(f) for f in J if f0<=int(f)<f1);T=K*(f1-f0)/24
def cam_(r):M=np.array(r['cam']['mw']).reshape(4,4).T.copy();M[:3,3]*=100;return Matrix(KM@M),r['cam']['fov'],r['cam']['aspect']
# de camera legt maar een deel van de oude weg af (rustiger, en alles blijft in beeld)
KC=K*{'4M':.42,'1B':.6,'3W2':.7,'4E':.6,'4H2':.6,'8I':.6,'8O':.8,'8P':.8,'8Q':.6,'8R':.8,'10F2':.6}.get(S_,1.)
q=KC*(len(F)-1);i=min(int(q),len(F)-2);u=q-i;(A,fa,asp),(B_,fb,_)=cam_(J[str(F[i])]),cam_(J[str(F[i+1])]);fov=fa+(fb-fa)*u;L_=A.to_translation().lerp(B_.to_translation(),u);Qr=A.to_quaternion().slerp(B_.to_quaternion(),u)
q=K*(len(F)-1);i=min(int(q),len(F)-2);u=q-i;SA,SB_=J[str(F[i])]['schepen'],J[str(F[i+1])]['schepen'];schepen=[]
for a,b in zip(SA,SB_):
    P=[]
    for m in(a,b):m=np.array(m).reshape(4,4).T;x=m[:3,0];P.append((m[0,3]*100,-m[2,3]*100,degrees(atan2(-x[2],x[0])),np.linalg.norm(x)*100))
    d=(P[1][2]-P[0][2]+180)%360-180;schepen.append((P[0][0]+(P[1][0]-P[0][0])*u,P[0][1]+(P[1][1]-P[0][1])*u,P[0][2]+d*u,P[0][3]))
# de schepen varen rustiger dan in de vorige versie: een echt schip haalt zo'n 4 tot 5 meter per seconde
VA={'4E':.17,'8I':.5,'10F2':.3,'1B':.45}.get(S_,.33)
for j,m in enumerate(J[str(F[0])]['schepen']):
    if j<len(schepen):m=np.array(m).reshape(4,4).T;x0_,y0_=m[0,3]*100,-m[2,3]*100;x,y,k,s=schepen[j];schepen[j]=(x0_+(x-x0_)*VA,y0_+(y-y0_)*VA,k,s)
# 9 augustus 1673: de Nederlandse oorlogsschepen liggen voor anker in de Hudson, vlak voor het fort en met de zijkant ernaartoe
ANK=S_ in('8O','8P','8Q','8R','8I')
if S_=='8I':schepen=[(x,y,200.,s) for x,y,k,s in schepen if s>12.5]
if S_=='4E':schepen=[(-5,-596+14*K,89,13.8),(-114,-676+14*K,80,13.8),(94,-716+14*K,86,13.8),(29,-816+14*K,90,13.8)]
if S_=='4N':schepen=[(-6+16*K,-292,5,13.8),(-106+16*K,-304,7,13.8)]
if S_=='1B' or S_=='1C':schepen=[q for q in schepen if q[3]>12.5 or q[1]<200]
if S_=='8Q':schepen=[(430,38,-131,11.),(-90,222,-72,13.4)]
if S_=='8R':schepen=[(-132,222,84,13.4),(-120,312,86,13.4),(-98,398,88,13.4)]
if S_ in('8O','8P'):schepen=[(-186,-128,88,13.4),(-194,-62,90,13.4),(-192,6,91,13.4),(-186,74,92,13.4),(-178,140,94,13.4)]
# per shot: vlag van het fort, vlag van de vloot (de grote schepen) en van de koopvaarders, zeilen, zon en lucht
Z_=(.55,.83)      # wind op 9 augustus 1673 (gelijk in de shots 8O, 8P, 8Q en 8R)
CF={'1B':dict(fort='UNIE',vloot='NL',rest='EN',wind=(-.57,.82)),'1C':dict(fort='UNIE',vloot='NL',rest='EN',wind=(-.57,.82)),'3W2':dict(fort='WIC',vloot='NL',rest='NL'),'4E':dict(fort='WIC',vloot='EN',rest='NL',wind=(.46,.89)),'4H2':dict(fort='WIC',vloot='NL',rest='NL'),'4M':dict(fort='WIC',vloot='EN',rest='NL',wind=(.80,-.60)),'4N':dict(fort=None,vloot='EN',rest='NL',wind=(.80,-.60),zon=(.92,-.24,-.30),helder=1.5,bel=.5),'8I':dict(fort='UNIE',vloot='NL',rest='EN',wind=(.86,.50)),'8O':dict(fort='UNIE',vloot='NL',rest='EN',wind=Z_),'8P':dict(fort='UNIE',vloot='NL',rest='EN',wind=Z_),'8Q':dict(fort='UNIE',vloot='NL',rest='EN',wind=Z_),'8R':dict(fort='UNIE',vloot='NL',rest='EN',wind=Z_),'10F2':dict(fort='STATEN',vloot='NL',rest='NL',wind=(.35,-.94))}[S_]
# landingsplek van de 600 man: de oever van de Hudson boven de stad, bij het oude kerkhof (s langs de oever naar het noorden, d landinwaarts)
LS=V((-34.,275.));LU=V((.33,.944));LN=V((.944,-.33));sd=lambda x,y:((x-LS.x)*LU.x+(y-LS.y)*LU.y,(x-LS.x)*LN.x+(y-LS.y)*LN.y)
if S_ in('8Q','8R'):
    zone=lambda x,y:(lambda q:(q[0]>-44)&(q[0]<62)&(q[1]>-6)&(q[1]<50))(sd(np.asarray(x,float),np.asarray(y,float)));VRIJ_BOS.append(zone);VRIJ_HUIS.append(zone)
if S_=='10F2':fa=fortaf();VRIJ_BOS.append(lambda x,y:fa(x,y)<40);VRIJ_HUIS.append(lambda x,y:fa(x,y)<46)      # in oktober 1673 liet Colve de huizen en tuinen onder de wallen opruimen
wind=CF.get('wind',(.85,.5));t0=time.time();sc=leeg();G=Grond();vier=CF.get('stad',1)
if S_=='3W2':molen()
if vier:_,B=alles(CF['fort'],T,wind=wind,fort=CF['fort'] is not None,hoogte=1-.80*K if S_ in('8R','10F2') else 1.)
else:B=bomen.soorten();terrein();ver_bos(G,B,30000,5200)
ver_dak(G);print('stad %.0f s'%(time.time()-t0),flush=True);zon(CF.get('zon',(.74,.36,-.40)),5.2,(1,.76,.52),1.)
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);C().link(co);sc.camera=co;co.matrix_world=Matrix.Translation(L_)@Qr.to_matrix().to_4x4();cd.sensor_width=36;cd.lens=18/(tan(radians(fov)/2)*asp);cd.clip_end=30000;cd.clip_start=.1
# eigen camera voor shots die een nieuwe opzet krijgen: [plek, doel, lens] aan begin en eind
CAM={'4E':[((30,-950,8),(0,-640,17),36),((40,-926,9.5),(2,-620,17),37)],'1B':[((-96,-560,46),(40,-200,6),30),((-82,-524,42),(44,-190,6),31)],'8I':[((-34,-296,4.2),(62,-336,11),38),((-27,-300,4.6),(63,-336,12),39)],'8O':[((-75,-306,37),(-122,0,6),31),((-79,-290,34),(-124,0,7),31.5)],'8P':[((62,70,40),(-119,-14,3),28),((52,62,37),(-119,-16,3),28.5)],'8Q':[((-152,356,33),(-14,201,3),30),((-130,336,27.5),(-12,210,3),31)]}.get(S_)
if CAM:(p0,q0,l0),(p1,q1,l1)=CAM;e_=K*K*(3-2*K);pp,qq=V(p0).lerp(V(p1),e_),V(q0).lerp(V(q1),e_);co.matrix_world=Matrix.Translation(pp)@(qq-pp).to_track_quat('-Z','Y').to_matrix().to_4x4();cd.lens=l0+(l1-l0)*e_
if S_=='4H2':co.matrix_world=Matrix.Translation(co.matrix_world.translation)@Matrix.Rotation(radians(5.5),4,'Z')@Matrix.Rotation(radians(1.5),4,co.matrix_world.to_3x3().col[0])@co.matrix_world.to_3x3().to_4x4()      # vlag van het fort netjes buiten beeld
bpy.context.view_layer.update();kr_=-co.matrix_world.to_3x3().col[2];lucht(CF.get('lucht','table_mountain_2_puresky_4k.hdr'),CF.get('stuk',60),(kr_.x,kr_.y),CF.get('helder',1.15))
if vier:rook(schoorstenen(70),9.,.34,wind=wind)
VG={'1C':dict(plek=(-14,-322,5.0),doel=(-12,0),soort='dek',cam=[((-.62,-2.75,1.74),(.10,1.6,1.10),31,2.3),((-.30,-1.15,1.80),(-.25,4.,1.52),34,330.)],lont=((.98,-.35,0),(1.10,-.05,1.46))),
 '4N':dict(plek=(-34,-34,17.2),doel=(-46,-190),soort='wal',cam=[((-.70,-2.85,1.78),(.12,1.6,1.14),31,2.6),((-.42,-1.35,1.86),(-.10,4.,1.60),34,165.)],lont=((1.12,-.55,0),(1.22,-.25,1.46)))}.get(S_)
if VG:
    import dek3d
    voor=set(C());(dek3d.scheepsdek if VG['soort']=='dek' else dek3d.walstuk)();dek3d.lontstok(*VG['lont']);px,py,pz=VG['plek'];dx,dy=VG['doel'][0]-px,VG['doel'][1]-py;ML=Matrix.Translation((px,py,pz))@Matrix.Rotation(atan2(dy,dx)-pi/2,4,'Z')@Matrix.Rotation(radians(.8*sin(.8*T)) if VG['soort']=='dek' else 0,4,'Y');dek3d.verplaats(voor,ML)
    (a0,a1,a2,a3),(b0,b1,b2,b3)=VG['cam'];e=K*K*(3-2*K);P0=ML@V(a0).lerp(V(b0),e);P1=ML@V(a1).lerp(V(b1),e);co.matrix_world=Matrix.Translation(P0)@(P1-P0).to_track_quat('-Z','Y').to_matrix().to_4x4();cd.lens=a2+(b2-a2)*e;cd.dof.use_dof=True;cd.dof.aperture_fstop=3.2;cd.dof.focus_distance=exp(log(a3)+(log(b3)-log(a3))*max(0,min(1,(K-.35)/.35)));bpy.context.view_layer.update()
    # schepen en mensen die precies op deze plek zouden staan, weglaten
KD=os.environ.get('KRUIT') and S_ in('8O','8P')      # met KRUIT=1: mondingsvuur en kruitdamp erbij (tijd loopt van 0 tot 4,4 s)
if KD:
    import kruit
    tk=K*4.4;rk=random.Random(8);FT=[[(-.06,2.0,.55,2.6,1.25)[j]+(rk.uniform(0,.75) if (j,i)!=(0,3) else -.02) for i in range(16)] for j in range(5)] if S_=='8O' else [[-(3.0,4.4,2.2,3.8,5.)[j]+rk.uniform(0,1.2) for i in range(16)] for j in range(5)]
    if S_=='8P':
        g_=0
        for m in exemplaren(lijst()[692]):
            p=V((m[0,3],m[1,3]));d=V((m[0,1],m[1,1])).normalized();d=d if d.dot(p-V((-20.7,1.2)))>0 else -d
            if d.x>-.25 or hypot(p.x-62,p.y-70)<78:continue
            q=p-d;kruit.schot(V((q.x+d.x*2.3,q.y+d.y*2.3,12.75)),(d.x,d.y,.03),tk-(-.05,1.1,2.1,.55,1.6,2.7)[g_%6],wind,zaad=900+g_,kracht=.95);g_+=1
        print('fortstukken die vuren',g_,flush=True)
Z=golven.Zee(CF.get('hs',.55),8.,radians(40),1.05,2);w=zee(co,Z,3.+T,W,H,zeemat(CF.get('water',(.010,.052,.086)),.05,.45),kust=G.kust);SPR=[]
if schepen:
    LAT=1 if S_ in('4M','4N') else 0      # met de wind recht van achteren was het schuine zeil opgedoekt
    vol,U,_=pinas_vast('vol',1.,1.,latijn=LAT);half,U2,_=pinas_vast('half',{'*':1.,'forecourse':0.,'maincourse':0.,'mizzen_course':0.,'spritsail':0.},1.,latijn=LAT);dicht,U3,_=pinas_vast('dicht',0.,0.);ank=pinas_vast('anker',0.,1.,anker=1) if ANK else None;zeildoek();groot=max(s[3] for s in schepen)
    eerste=next((j for j,q in enumerate(schepen) if q[3]>groot*.93 and q[3]>12.5),-1)
    for j,(x,y,k,s) in enumerate(schepen):
        if VG and VG['soort']=='dek' and hypot(x-VG['plek'][0],y-VG['plek'][1])<70:continue
        vl_=s>groot*.93 and s>12.5;c,u_=(ank[0],ank[1]) if ANK else ((vol,U),(half,U2))[j%2] if vl_ else (dicht,U3);sch=1.12 if vl_ else .92;h=.9*sin(.9*T+j*2.1)+(1.6 if vl_ else .3);M=zet(c,(x,y,-2.5*sch+.12*sin(1.1*T+j*1.7)),k,h,.5*sin(1.2*T+j),sch);vlaggen(M,u_,CF['vloot'] if vl_ else CF['rest'],wind,T,j*1.9,oorlog=vl_,vlagschip=vl_ and CF['vloot']=='NL' and j==eerste);SPR.append(((x,y,0),k,.06 if ANK else 1. if vl_ else .12))
        if KD and vl_:kruit.breedzij(M,ank[2],(1,.05),lambda i,j=j:tk-FT[j%5][i%16],wind,zaad=j+1)
    boegwater(w,SPR)
exec(open(D+'extra_%s.py'%S_).read()) if os.path.exists(D+'extra_%s.py'%S_) else None
instel(U_,W,H,SP,CF.get('bel',.35),dr=4);KD and kruit.snel(4.,1);heiig(CF.get('mist',5200),(.40,.47,.56));reken()
from kleuring import kleur
import cv2
cv2.imwrite(U_.replace('.png','_k.jpg'),kleur(cv2.imread(U_,-1)[...,:3],korrel=0),[1,96])

# maakt de stad van 1660 uit de Castello-kaart: blokken, huizen, tuinen, gracht, wal, kustlijn, in meters rond het fort
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import numpy as np,json
from scipy.interpolate import RBFInterpolator
N=WERK+'nyc/';k=3000/2284
# kaartpunt (getoond) -> echte plek (m)
P=np.array([(1735,478,168.8,401.3),(1735,1350,486,155.9),(1735,1003,354.6,248.4),(1735,718,255.5,330.3),(1485,725,212,237.3),(1183,840,181.6,89.8),(1015,1017,179.4,-13.6),(945,1088,177.6,-77.2),(690,985,59.2,-115.7),(820,832,43.2,-11),(985,640,31.5,98.7),(1468,500,100.7,291.5),(545,770,-61.8,-110.1),(770,890,49.4,-61.6),(1365,1200,334,70.3),(1360,1245,358.7,42.8),(760,645,-2,-6)],float)
F=RBFInterpolator(P[:,:2]*k,P[:,2:],kernel='thin_plate_spline',smoothing=60000.,degree=1)
C=lambda pts:F((np.array(pts,float)+560))          # uitsnede -> m
D=lambda pts:F(np.array(pts,float)*k)               # getoonde kaart -> m
print('fout ijkpunten (m):',np.round(np.linalg.norm(F(P[:,:2]*k)-P[:,2:],axis=1),1))
rng=np.random.default_rng(1660);H=[];BL=[];R=lambda a,b:float(rng.uniform(a,b))
def huis(p,n,w=None,d=None,s=None):
    w=w or R(5.4,7.6);d=d or R(8.5,12.5);s=s if s is not None else int(rng.integers(0,6));c=p-n*(d/2+R(0,.8))
    H.append([round(float(c[0]),2),round(float(c[1]),2),round(float(np.arctan2(n[0],n[1])),4),round(w,2),round(d,2),round(R(3.6,6.2),2),s,round(R(0,1),3)])
def blok(pts,randen,naam=''):
    q=C(pts);BL.append({'p':q.round(2).tolist(),'n':naam});m=len(q);A=np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1))
    for i,dicht in randen.items():
        a,b=q[i],q[(i+1)%m];L=np.linalg.norm(b-a);t=(b-a)/L;n=np.array([t[1],-t[0]])*(1 if A>0 else -1);x=R(.5,3)
        while x<L-5:
            w=R(5.4,7.6)
            if rng.random()<dicht:
                if x+w<L-.4:huis(a+t*(x+w/2),n,w)
                x+=w+(R(.15,.7) if rng.random()<.72 else R(1.5,4))
            else:x+=R(5,11)
blok([(190,465),(278,412),(345,530),(378,608),(332,660)],{0:.15,4:.75,3:.6},'pearl_n')
blok([(135,485),(165,478),(330,690),(230,828),(65,710)],{1:.72},'whitehall')
blok([(440,600),(655,855),(625,880),(388,700)],{0:.85,1:.8,2:.95,3:.7},'pearl_z')
blok([(455,580),(530,515),(572,560),(495,635)],{0:.8,1:.85,2:.8,3:.85},'klein')
blok([(560,700),(628,645),(742,765),(665,835)],{0:.75,1:.8,2:.85,3:.85},'brug')
blok([(545,485),(655,365),(905,600),(755,745)],{0:.7,1:.6,2:.9,3:.6},'brouwer')
blok([(675,345),(718,288),(950,565),(925,582)],{0:.8,1:.55,3:.45,2:.5},'markt')
blok([(752,220),(1100,160),(1345,130),(1365,360),(1180,425),(990,520)],{0:.75,1:.72,3:.35,4:.55,5:.45},'heere_o')
blok([(1372,125),(1680,100),(1675,340),(1395,362)],{0:.4,2:.25},'heere_n')
blok([(1055,555),(1160,492),(1275,440),(1388,435),(1460,780),(1298,858)],{0:.35,1:.4,2:.15,5:.12},'gracht_n')
blok([(1415,435),(1670,415),(1655,738),(1490,768)],{0:.3,1:.5,2:.2},'smee')
blok([(885,705),(1030,585),(1160,725),(1280,870),(1225,1000),(1050,890)],{0:.9,1:.3,2:.3,3:.5,4:.3,5:.3},'slyck')
blok([(815,800),(858,750),(960,850),(1150,915),(1145,975),(1000,930),(900,870)],{0:.8,4:.9,5:.95,6:.9},'hoogh')
blok([(725,895),(790,825),(915,912),(880,1005),(800,965)],{0:.7,1:.7,2:.45,3:.6,4:.65},'water1')
blok([(905,990),(930,925),(1055,975),(1030,1050),(950,1015)],{0:.4,1:.55,2:.6,3:.55,4:.5},'water2')
blok([(1050,1050),(1070,980),(1208,1022),(1192,1082)],{0:.5,1:.5,2:.6,3:.6},'water3')
blok([(1260,1028),(1305,905),(1400,840),(1560,785),(1655,770),(1695,1198),(1540,1185),(1360,1085)],{0:.4,1:.35,2:.3,3:.6,4:.62,5:.35,6:.75,7:.5},'wal')
q=(np.array([(790,395),(1180,300),(1725,200),(1728,455),(1240,470),(1130,470),(848,497)],float)*k-560).tolist();blok(q,{3:.5,5:.55},'heere_w')
q=(np.array([(605,560),(625,575),(633,700),(580,737),(562,700)],float)*k-560).tolist();blok(q,{3:.6,4:.3},'fort_w')
# Stuyvesants huis en het pakhuis van de compagnie
gr=C([(236,775)])[0];zijde=C([(330,690)])[0]-C([(230,828)])[0];t=zijde/np.linalg.norm(zijde);n=np.array([t[1],-t[0]]);H.append([*gr.round(2).tolist(),float(np.arctan2(n[0],n[1])),20,13,7.5,6,.5])
pa,pb=C([(512,640)])[0],C([(590,565)])[0];t=(pb-pa)/np.linalg.norm(pb-pa);n=np.array([-t[1],t[0]]);c=(pa+pb)/2-n*5;H.append([*c.round(2).tolist(),float(np.arctan2(n[0],n[1])),float(np.linalg.norm(pb-pa)*.92),9,6.5,7,.3])
# fort: vier bastions
fd=D([(617,592),(690,618),(738,560),(797,492),(818,560),(800,585),(830,650),(850,640),(908,697),(830,705),(765,745),(712,797),(700,735),(722,712),(690,655),(665,655)])
kust=D([(2060,75),(1740,150),(1290,265),(1040,330),(780,395),(690,452),(592,520),(560,610),(545,690),(500,870),(468,965),(462,1010),(480,1052),(545,1088),(585,1050),(612,1082),(678,1005),(760,1040),(900,1115),(944,1086),(936,1136),(1010,1180),(1100,1215),(1330,1270),(1365,1290),(1500,1350),(1600,1385),(1720,1392),(1760,1372),(2110,1378)])
wal=D([(1745,165),(1728,330),(1735,455),(1735,560),(1735,800),(1735,1000),(1735,1185),(1738,1350)])
bast=D([(1780,380),(1780,580),(1762,790),(1755,985),(1755,1175)])
gracht=D([(945,1088),(1015,1017),(1183,840),(1260,775),(1330,740),(1410,728)]);bever=D([(1060,715),(1165,840)])
stad={'huizen':H,'blokken':BL,'fort':fd.round(2).tolist(),'kust':kust.round(2).tolist(),'wal':wal.round(2).tolist(),'bastions':bast.round(2).tolist(),'gracht':gracht.round(2).tolist(),'bever':bever.round(2).tolist(),'molen':D([(757,470)])[0].round(2).tolist(),'galg':D([(560,840)])[0].round(2).tolist(),'steiger':D([(765,1048),(735,1095)]).round(2).tolist(),'steiger2':D([(1022,1185),(1010,1200)]).round(2).tolist(),'kerkhof':D([(1132,382),(1240,378),(1245,462),(1133,466)]).round(2).tolist(),'poort':D([(1735,478)])[0].round(2).tolist(),'waterpoort':D([(1738,1350)])[0].round(2).tolist()}
json.dump(stad,open(N+'data/stad1660.json','w'));print('huizen',len(H),'fort x',fd[:,0].min().round(),fd[:,0].max().round(),'y',fd[:,1].min().round(),fd[:,1].max().round())
import cv2
G=np.full((1500,1900,3),(205,190,150),np.uint8);tr=lambda q:np.round((np.asarray(q,float)-[-330,-330])*[1.9,-1.9]+[0,1500]).astype(np.int32)
cv2.fillPoly(G,[np.concatenate([tr(kust),tr([(700,700)]),tr([(100,760)])])],(150,190,160))
for b in BL:cv2.fillPoly(G,[tr(b['p'])],(110,160,120))
cv2.fillPoly(G,[tr(fd)],(120,130,150));cv2.polylines(G,[tr(gracht)],False,(200,120,40),8);cv2.polylines(G,[tr(wal)],False,(40,60,90),5)
for x,y,a,w,d,h,s,_ in H:
    n=np.array([np.sin(a),np.cos(a)]);t=np.array([n[1],-n[0]]);c=np.array([x,y]);cv2.fillPoly(G,[tr([c+t*w/2+n*d/2,c-t*w/2+n*d/2,c-t*w/2-n*d/2,c+t*w/2-n*d/2])],(40,60,170))
from geo import S
for nm in('PEARL ST','BROAD ST','BROADWAY','WALL ST','STONE ST','BEAVER ST','WILLIAM ST','WHITEHALL ST','STATE ST','GREENWICH ST'):
    for s in S[nm]:cv2.polylines(G,[tr(s)],False,(30,30,30),1)
cv2.imwrite(N+'foto/stad1660.png',G)

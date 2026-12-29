import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import json,sys,numpy as np
sys.argv=['x'];exec(open(WERK+'ny/echt/plan1916/pas.py').read())
O2=np.c_[A,np.ones(len(A))];M2,*_=np.linalg.lstsq(O2,W,rcond=None);r2=W-O2@M2;R2=RBFInterpolator(A/300,r2,kernel='thin_plate_spline',smoothing=.3,degree=1);G=lambda q:np.c_[q,np.ones(len(q))]@M2+R2(np.asarray(q,float)/300)
T=WERK+'ny/film/tex/tuin.json';j=json.load(open(T))
kar=[(805,516),(925,512),(877,548),(965,530),(1095,520),(1205,503),(1470,478),(1440,503),(1545,500),(700,520),(665,540),(1335,1210),(990,1210),(560,1115),(1230,770),(1590,1520),(1790,455),(2080,455),(480,905),(1480,790)]
p=G(np.array(kar,float));ri=G(np.array(kar,float)+[12,0])-p;j['karren']=[[round(float(a),1),round(float(b),1),round(float(np.arctan2(d[0],d[1]))+(np.pi if i%3==0 else 0),3)] for i,((a,b),d) in enumerate(zip(p,ri))]
hz=[(1795,520,7,9),(1872,512,6.5,9),(1928,512,6.5,8),(2025,512,7.5,10),(1850,1468,8,11),(1905,1470,6.5,9),(2055,1466,7.5,10)]
p=G(np.array([h[:2] for h in hz],float));ri=G(np.array([h[:2] for h in hz],float)+[0,-12])-p;j['buitenhuizen']=[[round(float(a),1),round(float(b),1),round(float(np.arctan2(d[0],d[1])),3),h[2],h[3],4.6,[0,3,1,2,3,1,0][i],round(.13*i%1,3)] for i,((a,b),d,h) in enumerate(zip(p,ri,hz))]
json.dump(j,open(T,'w'));print(j['karren'][:4],j['buitenhuizen'],len(j['rotsen']))

# haalt gebouwen binnen een venster uit het stadsmodel (voeten, EPSG:2263) -> lokale meters rond Fort Amsterdam
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import zipfile,re,sys,numpy as np,pickle,time
from pyproj import Transformer
da,x0,x1,y0,y1,out=sys.argv[1],*map(float,sys.argv[2:6]),sys.argv[6]
T=Transformer.from_crs(4326,2263,always_xy=True);OX,OY=T.transform(-74.01370,40.70415);F=.3048006096012192
z=zipfile.ZipFile(WERK+'nyc/data/da.zip');f=z.open('DA_WISE_GMLs/%s_3D_Buildings_Merged.gml'%da)
S=b'<bldg:Building ';E=b'</bldg:Building>';buf=b'';B=[];n=0;t=time.time()
rp=re.compile(rb'<gml:posList>([^<]+)</gml:posList>');ff=re.compile(rb'<gml:posList>\s*([-\d.]+) ([-\d.]+)')
sp=re.compile(rb'<bldg:(Ground|Roof|Wall)Surface (.*?)</bldg:\1Surface>',re.S);poly=re.compile(rb'<gml:Polygon>(.*?)</gml:Polygon>',re.S)
def doe(b):
    m=ff.search(b)
    if not m:return
    x,y=float(m[1]),float(m[2])
    if not(x0<=x<=x1 and y0<=y<=y1):return
    P={'Ground':[],'Roof':[],'Wall':[]}
    for s in sp.finditer(b):
        for q in poly.finditer(s[2]):
            R=[]
            for r in rp.finditer(q[1]):
                a=np.array(r[1].split(),float).reshape(-1,3);a[:,0]=(a[:,0]-OX)*F;a[:,1]=(a[:,1]-OY)*F;a[:,2]*=F;R.append(a.astype(np.float32))
            if R:P[s[1].decode()].append(R)
    i=re.search(rb'name="BIN">\s*<gen:value>(\d+)',b);B.append((int(i[1]) if i else 0,P))
while True:
    c=f.read(1<<24)
    if not c:break
    buf+=c;p=0
    while True:
        i=buf.find(S,p)
        if i<0:break
        j=buf.find(E,i)
        if j<0:break
        doe(buf[i:j]);n+=1;p=j+len(E)
    buf=buf[p:]
pickle.dump({'oorsprong':(OX,OY),'geb':B},open(out,'wb'));H=[max(a[0][:,2].max() for a in P['Roof']) if P['Roof'] else 0 for _,P in B]
print(da,'gezien',n,'bewaard',len(B),'hoogste',round(max(H)),'m, muren',sum(len(P['Wall']) for _,P in B),'daken',sum(len(P['Roof']) for _,P in B),round(time.time()-t),'s')

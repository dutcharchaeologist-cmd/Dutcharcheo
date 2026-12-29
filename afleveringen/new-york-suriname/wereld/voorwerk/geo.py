import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import json,numpy as np
from pyproj import Transformer
T=Transformer.from_crs(4326,2263,always_xy=True);OX,OY=T.transform(-74.01370,40.70415);F=.3048006096012192
def L(lo,la):x,y=T.transform(np.asarray(lo),np.asarray(la));return np.stack([(x-OX)*F,(y-OY)*F],-1)
S={}
for d in json.load(open(WERK+'nyc/data/straten.json')):
    if 'the_geom' not in d:continue
    for c in d['the_geom']['coordinates']:
        c=np.array(c);S.setdefault(d.get('full_street_name','?').strip(),[]).append(L(c[:,0],c[:,1]))
def dicht(a,n=1.5):
    o=[]
    for s in S[a]:
        for p,q in zip(s[:-1],s[1:]):
            k=max(1,int(np.linalg.norm(q-p)/n));o.append(p+(q-p)*np.linspace(0,1,k+1)[:,None])
    return np.concatenate(o)
def kruis(a,b):
    A,B=dicht(a),dicht(b);D=np.linalg.norm(A[:,None]-B[None],axis=2);i,j=np.unravel_index(D.argmin(),D.shape);return ((A[i]+B[j])/2).round(1),round(float(D[i,j]),1)
if __name__=='__main__':
    for a,b in [('BROADWAY','WALL ST'),('WALL ST','PEARL ST'),('WALL ST','WILLIAM ST'),('WALL ST','BROAD ST'),('BROAD ST','EXCHANGE PL'),('BROAD ST','BEAVER ST'),('BROAD ST','STONE ST'),('BROAD ST','PEARL ST'),('BROAD ST','S  WILLIAM ST'),('WHITEHALL ST','PEARL ST'),('WHITEHALL ST','STONE ST'),('BROADWAY','BEAVER ST'),('BROADWAY','EXCHANGE PL'),('BROADWAY','MORRIS ST'),('STATE ST','PEARL ST'),('STATE ST','BRIDGE ST'),('WHITEHALL ST','BRIDGE ST'),('BROAD ST','BRIDGE ST'),('WILLIAM ST','STONE ST'),('WILLIAM ST','BEAVER ST'),('WILLIAM ST','EXCHANGE PL'),('HANOVER SQ','PEARL ST'),('WALL ST','GREENWICH ST'),('GREENWICH ST','BATTERY PL'),('GREENWICH ST','RECTOR ST'),('PEARL ST','OLD SLIP'),('PEARL ST','MAIDEN LN')]:
        try:print(a,'x',b,*kruis(a,b))
        except KeyError as e:print('mist',e)

# legt de schouder en het rugpand van het vest van gr5le tegen het hemd (geen donkere kier bij het armsgat)
import numpy as np,json
from scipy.spatial import cKDTree
b=bytearray(open('gr5le_eerste.mens','rb').read());n=int(np.frombuffer(bytes(b[:4]),'<i4')[0]);k=json.loads(bytes(b[4:4+n]));o=4+n
D={d['naam']:d for d in k['delen']};P=lambda d:np.frombuffer(bytes(b),'<f4',d['n']*3,o+d['pos']).reshape(-1,3).astype(float)
def nor(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);m=np.zeros_like(v);[np.add.at(m,t[:,i],f) for i in range(3)];return m/(np.linalg.norm(m,axis=1)[:,None]+1e-12)
ss=lambda x,a,c:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(c-a),0,1))
h,V=D['hemd'],D['vest'];hv=P(h);ht=np.frombuffer(bytes(b),'<u4',h['m'],o+h['idx']).reshape(-1,3);hn=nor(hv,ht);v=P(V);t=np.frombuffer(bytes(b),'<u4',V['m'],o+V['idx']).reshape(-1,3)
on=np.frombuffer(bytes(b),'i1',V['n']*4,o+V['nor']).reshape(-1,4)[:,:3]/127.;teken=np.sign((nor(v,t)*on).sum(1).mean())
c=np.array([0,0,0]);uit=np.sign((hn*(hv-hv.mean(0))).sum(1).mean());hn*=uit
i=cKDTree(hv).query(v,k=8)[1];p=hv[i].mean(1);q=hn[i].mean(1);q/=np.linalg.norm(q,axis=1)[:,None];af=((v-p)*q).sum(1)
w=ss(np.abs(v[:,2]),.050,.085)*ss(v[:,1],.52,.62)*ss(-v[:,0],-.030,.000);w=np.maximum(w,ss(np.abs(v[:,2]),.036,.056)*ss(v[:,1],.715,.755));ex=np.maximum(0,af-.003)
print('voor',np.percentile(af[w>.5],[5,50,95,100]).round(4));dv=-(ex*w)[:,None]*q
E_=np.unique(np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1),axis=0)
for _ in range(3):
    s=np.zeros_like(v);g=np.zeros(len(v))
    for a,c in((0,1),(1,0)):np.add.at(s,E_[:,a],dv[E_[:,c]]);np.add.at(g,E_[:,a],1)
    dv=.5*dv+.5*s/np.maximum(g,1)[:,None]
v2=v+dv;af2=((v2-p)*q).sum(1);print('na',np.percentile(af2[w>.5],[0,5,50,95,100]).round(4),'verplaatst',int((np.linalg.norm(dv,axis=1)>.001).sum()),'van',len(v))
b[o+V['pos']:o+V['pos']+V['n']*12]=v2.astype('<f4').tobytes();N=np.zeros((len(v),4),'i1');N[:,:3]=np.clip(nor(v2,t)*teken,-1,1)*127;b[o+V['nor']:o+V['nor']+V['n']*4]=N.tobytes()
open('afv/gr5le.mens','wb').write(b)

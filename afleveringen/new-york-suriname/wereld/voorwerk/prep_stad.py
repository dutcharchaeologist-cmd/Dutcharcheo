# maakt van het stadsmodel een drager voor de luchtfoto: driehoeken, middelpunt per gebouw, kleur per gebouw; en de foto zelf (ontgrauwd) met watermasker
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import pickle,numpy as np,cv2,json,time,mapbox_earcut as ec
N=WERK+'nyc/';U=WERK+'ny/film/';t0=time.time()
p=np.load(N+'data/uit_pose1.npy');im=cv2.imread(N+'foto/battery.jpg');H0,W0=im.shape[:2]
def Rm(yaw,pit,rol):
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit),np.cos(rol),np.sin(rol);f=np.array([sy*cp,cy*cp,sp]);r=np.array([cy,-sy,0.]);u=np.cross(r,f);return np.stack([r*cr+u*sr,-r*sr+u*cr,f])
M=Rm(*p[3:6]);proj=lambda X:(lambda Q:np.stack([W0/2+p[8]+p[6]*Q[:,0]/Q[:,2],H0/2+p[9]-p[6]*Q[:,1]/Q[:,2],Q[:,2]],1))((M@(X-p[:3]).T).T)
json.dump({'pos':p[:3].tolist(),'M':M.tolist(),'f':p[6],'cx':float(W0/2+p[8]),'cy':float(H0/2+p[9]),'W':W0,'H':H0,'yaw':p[3],'pitch':p[4],'rol':p[5]},open(U+'tex/pose.json','w'))
# foto: zwartpunt, contrast, kleur
f=im.astype(np.float32)/255;lo=np.array([.205,.180,.178],np.float32);f=np.clip((f-lo)/(1.0-lo),0,1);f=f**.86;l=f.mean(2,keepdims=True);f=np.clip(l+(f-l)*1.32,0,1);f=np.clip(f*np.array([.985,1.0,1.02],np.float32)+np.array([.012,.006,.0],np.float32),0,1);out=(f*255).astype(np.uint8)
cv2.imwrite(U+'tex/battery.jpg',out,[1,93])
# water: blauw, glad, samenhangend
h=cv2.cvtColor(cv2.resize(out,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2HSV);b,g,r=cv2.split(cv2.resize(out,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.int16));gr=cv2.GaussianBlur((b+g+r)/3,(0,0),1);v=cv2.GaussianBlur(np.abs(gr-cv2.GaussianBlur(gr,(0,0),6)),(0,0),4)
m=((b-r>4)&(gr<125)&(v<7)).astype(np.uint8);m[:200]=0;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,lab,st,_=cv2.connectedComponentsWithStats(m);keep=np.zeros(n,np.uint8);keep[[i for i in range(1,n) if st[i,4]>2600]]=1;m=keep[lab];m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));cv2.imwrite(U+'tex/water_m.png',cv2.GaussianBlur(m*255,(0,0),1.6))
def lees(fn,sel):
    d=pickle.load(open(N+'data/'+fn,'rb'))['geb'];o=[]
    for bn,P in d:
        if not P['Roof'] or not P['Wall']:continue
        A=np.concatenate([a[0] for a in P['Roof']]);G=np.concatenate([a[0] for a in P['Ground']]) if P['Ground'] else A
        lo,hi=G.min(0),G.max(0);c=(lo+hi)/2;z1=A[:,2].max()
        if sel(c,z1,hi-lo):o.append((bn,P,c,float(G[:,2].min()),float(z1)))
    return o
B=lees('man.pkl',lambda c,z,s:-430<c[0]<3000 and c[1]<2300 and c[1]>-460 and (z>14 or np.hypot(c[0],c[1])<900))+lees('bkl.pkl',lambda c,z,s:c[0]<3300 and (z>16 or c[0]<2300) and s[0]*s[1]>90)
print('gebouwen',len(B),round(time.time()-t0,1))
def tri(poly):
    r=[a[:-1] if len(a)>1 and np.allclose(a[0],a[-1]) else a for a in poly];r=[a for a in r if len(a)>2]
    if not r:return None
    X=np.concatenate(r).astype(np.float64);a=r[0].astype(np.float64);q=np.roll(a,-1,0);nn=np.array([((a[:,1]-q[:,1])*(a[:,2]+q[:,2])).sum(),((a[:,2]-q[:,2])*(a[:,0]+q[:,0])).sum(),((a[:,0]-q[:,0])*(a[:,1]+q[:,1])).sum()]);L=np.linalg.norm(nn)
    if L<.05:return None
    nn/=L;k=int(np.abs(nn).argmax());uv=np.delete(X,k,1)
    if len(X)==3:I=np.array([0,1,2])
    elif len(X)==4 and len(r)==1:I=np.array([0,1,2,0,2,3])
    else:I=ec.triangulate_float64(uv-uv.mean(0),np.cumsum([len(a) for a in r]).astype(np.uint32))
    if len(I)<3:return None
    T=X[I].reshape(-1,3,3);w=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@nn;T[w<0]=T[w<0][:,::-1];return T.reshape(-1,3),nn
P_,N_,C_=[],[],[];ids=np.full((H0//2,W0//2),-1,np.float32);LST=[]
for i,(bn,P,c,z0,z1) in enumerate(B):
    for s in('Roof','Wall'):
        for poly in P[s]:
            t=tri(poly)
            if t is None:continue
            X,nn=t;P_.append(X);N_.append(np.repeat([nn],len(X),0));C_.append(np.full(len(X),i));q=proj(poly[0].astype(float));
            if q[:,2].min()>30:LST.append((q[:,2].mean(),i,q[:,:2]/2,nn[2]))
LST.sort(key=lambda x:-x[0])
for z,i,q,_ in LST:
    if q[:,0].max()<0 or q[:,1].max()<0 or q[:,0].min()>W0/2 or q[:,1].min()>H0/2:continue
    cv2.fillPoly(ids,[np.round(q*16).astype(np.int32)],float(i),cv2.LINE_8,4)
hs=cv2.resize(out,(W0//2,H0//2),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32);ii=ids.reshape(-1).astype(int);ok=ii>=0;cnt=np.bincount(ii[ok],minlength=len(B));K=np.stack([np.bincount(ii[ok],hs[ok][:,k],minlength=len(B)) for k in(2,1,0)],1)/np.maximum(cnt,1)[:,None]
rng=np.random.default_rng(7);bak=np.array([[150,135,120],[170,160,148],[120,105,96],[140,140,145],[95,98,108]])[rng.integers(0,5,len(B))];K[cnt<60]=bak[cnt<60]
P_=np.concatenate(P_).astype(np.float32);N_=np.concatenate(N_);C_=np.concatenate(C_)
aC=np.array([[c[0],c[1],z1,rng.random()] for _,_,c,z0,z1 in B],np.float32)
Q=np.stack([P_[:,0],P_[:,2],-P_[:,1]],1)*.01;Q.astype(np.float32).tofile(U+'bin_/stad_p.bin');(np.stack([N_[:,0],N_[:,2],-N_[:,1]],1)*127).astype(np.int8).tofile(U+'bin_/stad_n.bin')
np.stack([aC[C_,0]*.01,-aC[C_,1]*.01,aC[C_,2]*.01,aC[C_,3]],1).astype(np.float32).tofile(U+'bin_/stad_c.bin');K[C_].clip(0,255).astype(np.uint8).tofile(U+'bin_/stad_k.bin')
print('driehoeken',len(P_)//3,'zichtbaar gekleurd',int((cnt>=60).sum()),round(time.time()-t0,1),'s')

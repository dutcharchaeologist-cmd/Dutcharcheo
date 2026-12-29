# flitsen.py SHOT clip.mp4 [begin_s] [snelheid] : zoekt de momenten waarop een kanon afgaat (nieuwe feloranje vlek) en geeft de tijden in de film
import cv2,numpy as np,sys,json
S,F=sys.argv[1],sys.argv[2];b0=float(sys.argv[3]) if len(sys.argv)>3 else 0.;v=float(sys.argv[4]) if len(sys.argv)>4 else 1.
r=next(r for r in json.load(open(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'shotlijst.json'))) if '%d%s'%(r['m'],r['id'])==S);c=cv2.VideoCapture(F);fps=c.get(5);V=[];T=[];k=0
while 1:
    ok,i=c.read()
    if not ok:break
    i=cv2.resize(i,(1280,720),interpolation=cv2.INTER_AREA).astype(np.int16);O=globals().setdefault('oud',[]);O.append(i);w_=O[max(0,len(O)-5)] if len(O)>1 else i*0;m=((i[...,2]>238)&(i[...,1]>135)&(i[...,2]-i[...,0]>55)&(i[...,2]-w_[...,2]>45)).astype(np.uint8);del O[:-5];m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));n,_,st,ce=cv2.connectedComponentsWithStats(m);nu=[tuple(ce[q]) for q in range(1,n) if st[q,4]>=9 and (k>0 or (i[max(0,int(ce[q][1])-3):int(ce[q][1])+4,max(0,int(ce[q][0])-3):int(ce[q][0])+4].min(2).max()>150))]
    for p in nu:
        if not any(abs(p[0]-q[0])<34 and abs(p[1]-q[1])<22 and k-kq<=5 for q,kq in V):T.append((k/fps,round(p[0]),round(p[1])))
        V=[(q,kq) for q,kq in V if k-kq<=6]+[(p,k)]
    k+=1
BLIJFT=[]
c=cv2.VideoCapture(F);c.set(1,14);ok,i=c.read();i=cv2.resize(i,(1280,720),interpolation=cv2.INTER_AREA).astype(np.int16);n,_,st,ce=cv2.connectedComponentsWithStats(((i[...,2]>225)&(i[...,1]>120)&(i[...,2]-i[...,0]>40)).astype(np.uint8));BLIJFT=[ce[q] for q in range(1,n) if st[q,4]>=5]
T=[(t,x,y) for t,x,y in T if t>.03 or not any(abs(q[0]-x)<16 and abs(q[1]-y)<12 for q in BLIJFT)]
d=r['t1']-r['t0'];U=[(round(r['t0']+(t-b0)/v,2),x,y) for t,x,y in T if 0<=(t-b0)/v<d];print(S,'beelden',k,'flitsen in de clip',len(T),'in de film',len(U));print(U)
import os
J=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'flitsen.json');o=json.load(open(J)) if os.path.exists(J) else {};o[S]=[[t,x] for t,x,y in U];json.dump(o,open(J,'w'))

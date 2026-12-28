# knipt het verzegelde stuk los van de witte achtergrond en meet het relief van het waszegel; aan de kleuren verandert niets
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import cv2,numpy as np,json,sys
sys.path.insert(0,WERK+'ny/echt');from diep import diepte
E=WERK+'ny/echt/';F=WERK+'ny/film/'
i=cv2.imread(E+'bron/breda.jpg');i=i[60:2888,60:3560];H,W=i.shape[:2];m=i.min(2)
bg=(m>247).astype(np.uint8);k=cv2.copyMakeBorder(bg,1,1,1,1,cv2.BORDER_CONSTANT,value=1);n,l,s,_=cv2.connectedComponentsWithStats(k,connectivity=4);gr=[q for q in range(1,n) if s[q,4]>1200 and k[l==q][0]==1];bg=np.isin(l,gr+[l[0,0]])[1:-1,1:-1]
vast=cv2.morphologyEx((~bg).astype(np.uint8),cv2.MORPH_OPEN,np.ones((61,61),np.uint8));vast=cv2.copyMakeBorder(vast,60,60,60,60,cv2.BORDER_CONSTANT,value=0);vast=cv2.morphologyEx(vast,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8))[60:-60,60:-60]
a=np.clip((250.-cv2.GaussianBlur(m.astype(np.float32),(0,0),1.))/70.,0,1);a=np.where(cv2.dilate(vast,np.ones((3,3),np.uint8))>0,1.,np.clip((a-.45)/.4,0,1)*(~bg));a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2)
c=i[:, :].copy();r=cv2.dilate((a<.98).astype(np.uint8),np.ones((5,5),np.uint8));w=1750;h=int(round(H*w/W))
y,x=np.where(cv2.resize(a,(w//4,h//4))>.5);print('doek',W,H,'inhoud',x.min()*4/w,x.max()*4/w,y.min()*4/h,y.max()*4/h)
# zegel: middelpunt en straal zoeken op kleur (bruine was)
hsv=cv2.cvtColor(cv2.resize(i,(W//4,H//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2HSV);z=((hsv[...,1]>120)&(hsv[...,2]>45)).astype(np.uint8);z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8));z=cv2.morphologyEx(z,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(121,121)));n,l,s,ce=cv2.connectedComponentsWithStats(z);q=1+np.argmax(s[1:,4]);cn,_=cv2.findContours((l==q).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);(ex,ey),(ea,eb),ang=cv2.fitEllipse(max(cn,key=len));ex,ey,ea,eb=[v*4 for v in (ex,ey,ea,eb)];print('zegel',ex,ey,ea/2,eb/2,ang)
R=int(max(ea,eb)/2*1.08);x0,y0=int(ex-R),int(ey-R);cr=cv2.copyMakeBorder(i,R,R,R,R,cv2.BORDER_REPLICATE)[y0+R:y0+3*R,x0+R:x0+3*R];d=diepte(cr,518);d=cv2.resize(d,(512,512));g=cv2.cvtColor(cv2.resize(cr,(512,512),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
yy,xx=np.mgrid[0:512,0:512];rr=np.hypot(xx-256,yy-256)/256*1.08;bn=rr<.97;d=(d-np.percentile(d[bn],2))/(np.percentile(d[bn],98)-np.percentile(d[bn],2));A=np.c_[xx[bn],yy[bn],np.ones(bn.sum())];v,_,_,_=np.linalg.lstsq(A,d[bn],rcond=None);d2=d-(v[0]*xx+v[1]*yy+v[2]);fijn=(g-cv2.GaussianBlur(g,(0,0),5));z=np.clip(.5+d2*.45+fijn*.5,0,1);z=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.)
cv2.imwrite(F+'tex/breda.jpg',c,[1,92]);cv2.imwrite(F+'tex/breda_a.png',(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)*255).astype(np.uint8));mm=np.zeros((512,512),np.uint8);cv2.ellipse(mm,((ex-x0)*512/(2*R),(ey-y0)*512/(2*R)) and (int((ex-x0)*512/(2*R)),int((ey-y0)*512/(2*R))),(int(ea/2*512/(2*R)),int(eb/2*512/(2*R))),ang,0,360,255,-1);mm=cv2.GaussianBlur(mm,(0,0),1.5);cv2.imwrite(F+'tex/breda_z.png',np.dstack([mm*0,mm,(z*255).astype(np.uint8)]))
json.dump(dict(w=W,h=H,zx=ex/W,zy=ey/H,zr=R/W),open(F+'tex/breda.json','w'))
v=np.hstack([cv2.resize(cr,(512,512)),cv2.cvtColor((z*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)]);t=cv2.resize((i*a[...,None]+np.array([60,90,40])*(1-a[...,None])).astype(np.uint8),(int(W*512/H),512),interpolation=cv2.INTER_AREA);cv2.imwrite(E+'breda_v.jpg',np.hstack([v,t]),[1,88])

import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import numpy as np,cv2,json,sys
sys.argv=['x'];exec(open(WERK+'ny/echt/plan1916/pas.py').read())
IM=cv2.imread('/root/.claude/uploads/b2300da6-395c-515e-9ab1-1469cbc03f38/a96744a8-image.jpg')
N=4096;K=256;f=F(None,.25);g=(np.arange(K+1)/K*1228-480);X,Y=np.meshgrid(g,268-g);q=f(np.c_[X.ravel(),Y.ravel()]).reshape(K+1,K+1,2).astype(np.float32)
# van grof raster naar vol (bikubisch)
def groot(a):
    u=(np.arange(N)+.5)/N*K;mx,my=np.meshgrid(u.astype(np.float32),u.astype(np.float32));return cv2.remap(a,mx,my,cv2.INTER_CUBIC)
mx,my=groot(q[...,0]),groot(q[...,1]);T=cv2.remap(IM,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0))
np.savez_compressed('kaart.npz',mx=mx[::4,::4],my=my[::4,::4]);cv2.imwrite('tuin_ruw.jpg',T,[1,93]);D=json.load(open(WERK+'ny/film/tex/stad1660.json'))
v=T.copy();s=N/1228.;px=lambda e,n:(int((e+480)*s),int((748-n)*s))
for b in D['blokken']:cv2.polylines(v,[np.array([px(*p) for p in b['p']],np.int32)],True,(255,0,0),2,cv2.LINE_AA)
for h in D['huizen']:
    e,n,a,w,d=h[:5];c,s_=np.cos(a),np.sin(a);R=[(x*c+z*s_,-x*s_+z*c) for x,z in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))];cv2.polylines(v,[np.array([px(e+x,n+y) for x,y in R],np.int32)],True,(0,0,255),2,cv2.LINE_AA)
cv2.polylines(v,[np.array([px(*p) for p in D['fort']],np.int32)],True,(255,0,255),2,cv2.LINE_AA);cv2.polylines(v,[np.array([px(*p) for p in D['wal']],np.int32)],False,(255,0,255),2,cv2.LINE_AA)
y0,x0=px(0,520)[1],px(-140,0)[0];y1,x1=px(0,-260)[1],px(540,0)[0];print(x0,y0,x1,y1);c=v[y0:y1,x0:x1];cv2.imwrite('over.jpg',cv2.resize(c,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA),[1,88]);cv2.imwrite('stuk.jpg',v[px(0,130)[1]:px(0,-130)[1],px(20,0)[0]:px(330,0)[0]],[1,88])

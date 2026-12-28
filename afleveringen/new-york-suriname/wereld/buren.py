# buren.py STUK BEELD [BEELD...] : legt elk verdacht beeld naast zijn twee buren, met de grootste afwijking uitvergroot
import sys,json,subprocess,os,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/';m=sys.argv[1];F=[int(x) for x in sys.argv[2:]];a=next(x[1] for x in json.load(open(D+'stukken.json')) if x[0]==m)
def pak(f):
    p=D+'hd_%s/%05d.jpg'%(m,f)
    if os.path.exists(p):return cv2.imread(p)
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%((f-a+.02)/24),'-i',D+'seg/%s.mp4'%m,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;return np.frombuffer(r,np.uint8).reshape(1080,1920,3)
R=[]
for f in F:
    A=[pak(q) for q in(f-1,f,f+1)];g=[cv2.GaussianBlur(x.astype(np.float32),(0,0),6) for x in A];d=np.maximum(0,np.abs(g[1]-(g[0]+g[2])/2).max(2)-.5*np.abs(g[0]-g[2]).max(2));y,x=np.unravel_index(d.argmax(),d.shape);x0=min(max(0,x-240),1440);y0=min(max(0,y-135),810);rij=[cv2.resize(q,(480,270),interpolation=cv2.INTER_AREA) for q in A[1:2]]+[q[y0:y0+270,x0:x0+480] for q in A];cv2.putText(rij[0],'%d afwijking %.0f'%(f,d.max()),(6,18),0,.55,(90,230,255),1);R.append(np.hstack(rij));print(f,'los afwijkend %.1f op (%d,%d)'%(d.max(),x,y))
cv2.imwrite(D+'buren.jpg',np.vstack(R),[1,88])

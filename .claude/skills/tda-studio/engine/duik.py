"""Duik in een oude kaart die verandert in de 3D-kaart.
python duik.py PLAN.json UITMAP [--beelden ..] [--deel k/n]. Punten koppelen dezelfde plek op beide kaarten."""
import sys,os,json,subprocess,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator
Image.MAX_IMAGE_PIXELS=None
A=sys.argv;L=json.load(open(A[1]));BS=os.path.dirname(os.path.abspath(A[1]));OUT=A[2];os.makedirs(OUT,exist_ok=True)
W,H=L.get('maat',[1280,720]);FPS=24;NF=int(L['seconden']*FPS)
im=Image.open(os.path.join(BS,L['oude_kaart'])).convert('RGB');PY=[np.asarray(im)]
while PY[-1].shape[1]>W:q=Image.fromarray(PY[-1]);PY.append(np.asarray(q.resize((q.width//2,q.height//2),Image.BOX)))
oud=np.array([p[0] for p in L['punten']],float);nw=np.array([p[1] for p in L['punten']],float)*[W/1280,H/720]
G=np.c_[nw,np.ones(len(nw))];M=np.linalg.lstsq(G,oud,rcond=None)[0].T;A1,b1=M[:,:2],M[:,2]          # scherm -> oude kaart
mid=np.array([W/2,H/2]);c1=A1@mid+b1;s1=np.sqrt(abs(np.linalg.det(A1)));s0=im.width/W*L.get('begin_breedte',1.0);c0=np.array(L['begin_midden'],float)
hk=np.array([[x,y] for x in(-.3*W,W/2,1.3*W) for y in(-.3*H,1.3*H)]);rs=oud-(nw@A1.T+b1)
gx,gy=np.meshgrid(np.linspace(0,W-1,81),np.linspace(0,H-1,46));R=RBFInterpolator(np.r_[nw,hk],np.r_[rs,0*hk],smoothing=40)(np.c_[gx.ravel(),gy.ravel()]).reshape(46,81,2)
R=np.stack([nd.zoom(R[...,i],(H/46,W/81),order=1) for i in(0,1)],2)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
r=subprocess.run(['ffmpeg','-v','error','-i',os.path.join(BS,L['nieuwe_kaart']),'-vf',f'fps={FPS},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout;V=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
t0,t1=L['duik'];f0,f1=L['wissel'];vg=np.hypot((xx-W/2)/W,(yy-H/2)/H)
def oude(t):
    e=float(np.clip((t-t0)/(t1-t0),0,1));e=e*e*e*(e*(6*e-15)+10);e=e+.02*(t/t1)*(1-e);s=s0*(s1/s0)**e;c=c1+(c0-c1)*(s-s1)/(s0-s1);m=(np.eye(2)*(1-e)+A1/s1*e)*s
    X=m[0,0]*(xx-mid[0])+m[0,1]*(yy-mid[1])+c[0];Y=m[1,0]*(xx-mid[0])+m[1,1]*(yy-mid[1])+c[1];k=float(ss(t,f0-1.4,f0+.5));X=X+R[...,0]*k;Y=Y+R[...,1]*k
    l=int(np.clip(np.floor(np.log2(max(s,1))),0,len(PY)-1));q=2**l;p=PY[l];o=np.stack([nd.map_coordinates(p[...,i],[Y/q-.5+.5/q,X/q-.5+.5/q],order=1,mode='nearest',output=np.float32) for i in range(3)],2)/255
    bu=np.minimum(np.minimum(X,im.width-X),np.minimum(Y,im.height-Y))/s;return o,ss(bu,L.get('rand',70)/s,L.get('rand',70)/s+30)
for f in ([int(v) for v in A[A.index('--beelden')+1].split(',')] if '--beelden' in A else (lambda k,n:range(NF)[k::n])(*map(int,(A[A.index('--deel')+1] if '--deel' in A else '0/1').split('/')))):
    t=f/FPS;w=float(ss(t,f0,f1))
    n=V[int(np.clip((t-f0-.35*(f1-f0))*FPS,0,len(V)-1))].astype(np.float32)/255 if w>0 else 0
    if t<f1+1.2:
        o,b=oude(t);g=float(ss(t,t0,f0));o=o*np.array([1.0,.90,.72],np.float32)*(1-(.35+.75*g)*ss(vg,.25,.85))[...,None]*(1-.12*g)
        o=o*b[...,None]+np.array([.035,.024,.016],np.float32)*(1-b[...,None])
        ln=np.clip(o.mean(2)/np.maximum(nd.uniform_filter(o.mean(2),31),.02),0,1.04);lw=float(1-ss(t,f1-.1,f1+1.2))*w;n=n*(1-lw*(1-ln)*1.1)[...,None] if w>0 else n
        c=o*(1-w)+n*w
    else:c=n
    Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{f:04d}.png')
print('KLAAR',flush=True)

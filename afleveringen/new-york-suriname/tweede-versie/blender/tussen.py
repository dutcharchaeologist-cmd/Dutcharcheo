# tussen.py MAP UITMAP [k/n] (met AF=modulenaam worden de beelden meteen afgewerkt door af(beeldnummer,beeld,uitmap) uit die module) : maakt vloeiende beelden tussen berekende sleutelbeelden, met de echte diepte van elk punt (geen gokwerk): elk beeldpunt wordt teruggezocht in het vorige en het volgende sleutelbeeld
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,json,sys,numpy as np
cv2.setNumThreads(2)
M,U=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/';k,n=map(int,(sys.argv[3] if len(sys.argv)>3 and '/' in sys.argv[3] else '0/1').split('/'));J=json.load(open(M+'cam.json'));W,H=J['W'],J['H'];K=sorted(J['sleutels']);C={int(f):v for f,v in J['cam'].items()};os.makedirs(U,exist_ok=True)
xx,yy=np.meshgrid(np.arange(W,dtype=np.float32)+.5,np.arange(H,dtype=np.float32)+.5);Q={}
def diepte(f):
    """diepte langs de kijkas in meters; het EXR-bestand wordt een keer omgezet"""
    n=M+'d%05d.npy'%f
    if not os.path.exists(n):
        import bpy
        i=bpy.data.images.load(M+'d%05d.exr'%f);a=np.empty(i.size[0]*i.size[1]*4,np.float32);i.pixels.foreach_get(a);np.save(n+'.%d.tmp.npy'%os.getpid(),np.minimum(a.reshape(i.size[1],i.size[0],4)[::-1,:,0],5e4).copy());os.replace(n+'.%d.tmp.npy'%os.getpid(),n);bpy.data.images.remove(i)
    d=np.load(n);return np.where(d<.02,3000.,d).astype(np.float32)      # lucht heeft geen diepte: heel ver weg
def mat(c):R=np.array(c['m']).reshape(4,4);return R[:3,:3],R[:3,3],c['f']
def sleutel(f):
    if f not in Q:
        for o in [o for o in Q if abs(o-f)>40]:Q.pop(o)
        kl=cv2.imread(M+'k%05d.png'%f,-1);kl=kl[...,:3].astype(np.float32)/(65535. if kl.dtype==np.uint16 else 255.);d=diepte(f);Q[f]=(kl,d)
    return Q[f]
def uit(c,x,y,z):
    """beeldpunt en diepte (langs de kijkas) naar een plek in de wereld"""
    R,t,f=mat(c);X=(x-W/2)/f*z;Y=-(y-H/2)/f*z;P=np.stack([X,Y,-z],-1);return P@R.T.astype(np.float32)+t.astype(np.float32)
def in_(c,P):
    R,t,f=mat(c);p=(P-t.astype(np.float32))@R.astype(np.float32);z=-p[...,2];zz=np.maximum(z,1e-3);return p[...,0]/zz*f+W/2,-p[...,1]/zz*f+H/2,z
def haal(f,s):
    """beeld van sleutel s gezien vanuit de camera van beeld f"""
    kl,d=sleutel(s);cf,cs=C[f],C[s]
    if f==s:return kl,np.ones((H,W),np.float32)
    z=d.copy()
    for i in range(7):
        P=uit(cf,xx,yy,z);qx,qy,_=in_(cs,P);dz=cv2.remap(d,qx-.5,qy-.5,cv2.INTER_NEAREST if i<6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);P2=uit(cs,qx,qy,dz);px,py,z2=in_(cf,P2);z=np.where(z2>.02,z2,z)
    P=uit(cf,xx,yy,z);qx,qy,_=in_(cs,P);dz=cv2.remap(d,qx-.5,qy-.5,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);P2=uit(cs,qx,qy,dz);px,py,_=in_(cf,P2);fout=np.hypot(px-xx,py-yy);w=np.clip(1.6-fout,0,1)*((qx>0)&(qy>0)&(qx<W)&(qy<H));w=cv2.GaussianBlur(cv2.erode(w.astype(np.float32),np.ones((3,3))),(0,0),1.2);return np.clip(cv2.remap(kl,qx-.5,qy-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),0,1),w
F=sorted(C);AF=os.environ.get('AF')
if AF:
    import importlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));AF=importlib.import_module(AF)
if len(sys.argv)>3 and sys.argv[3]=='diepte':
    for f in K:diepte(f)
    print('diepte klaar',len(K));sys.exit()
for j,f in enumerate(F):
    if j%n!=k or os.path.exists(U+('%05d.jpg' if AF else '%05d.png')%f):continue
    a=max([s for s in K if s<=f],default=K[0]);b=min([s for s in K if s>=f],default=K[-1]);t=0 if a==b else (f-a)/(b-a);t=t*t*(3-2*t);A,wa=haal(f,a)
    if a==b:o=A
    else:B,wb=haal(f,b);wa=wa*(1-t)+1e-4*(1-t)+1e-6;wb=wb*t+1e-4*t+1e-6;o=(A*wa[...,None]+B*wb[...,None])/(wa+wb)[...,None]
    AF.af(f,np.clip(o,0,1),U) if AF else cv2.imwrite(U+'%05d.png'%f,(np.clip(o,0,1)*65535+.5).astype(np.uint16))
print('klaar',k)

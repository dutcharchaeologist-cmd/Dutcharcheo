# plakken.py UIT.mp4 VAN TOT   : zet de stukken achter elkaar (met onzichtbare naden), plakt de teksten en maakt er film van
import sys,subprocess,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
UIT,A,B=sys.argv[1],int(float(sys.argv[2])*24),int(round(float(sys.argv[3])*24));exec(open('teksten.py').read());exec(open('stukken.py').read())
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(float(np.clip((x-a)/(b-a),0,1)))
MT={'bron':('tex/fell-i.ttf',31,0),'middel':('tex/fell-i.ttf',62,0),'groot':('tex/serif.ttf',128,2)}
def regel(s,so):
    f=ImageFont.truetype(*MT[so][:2]);x0,y0,x1,y1=f.getbbox(s);m=70;im=Image.new('L',(x1-x0+2*m,y1-y0+2*m),0);ImageDraw.Draw(im).text((m-x0,m-y0),s,font=f,fill=255);a=np.asarray(im).astype(np.float32)/255;sch=np.clip(nd.gaussian_filter(a,13)*2.3+nd.gaussian_filter(a,4)*.8,0,1);return a,sch,m
TT=[(regel(s,so),a,b,so,x,y) for s,a,b,so,x,y in T]
def lees(p):return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
def beeld(f):
    # welk stuk hoort bij dit beeld
    L=[(m,f-n0,n0,n1) for m,n0,n1 in STUK if n0<=f<n1];c=lees('%s/%05d.jpg'%(L[0][0],L[0][1]))
    if len(L)>1:
        u=ss(f,L[1][2]-1,L[0][3]);d=lees('%s/%05d.jpg'%(L[1][0],L[1][1]));c=np.sqrt(c*c*(1-u)+d*d*u)
    else:c=c.copy()
    t=f/24;H,W=c.shape[:2]
    for (a,sch,m),t0,t1,so,x,y in TT:
        q=ss(t,t0,t0+.55)*(1-ss(t,t1-.45,t1))
        if q<=0:continue
        h,w=a.shape;X=int(x-m) if x>=0 else int(W+x-w+m);Y=int(H+y-m-(h-2*m)*0) if y<0 else int(y-m);X+=int((1-ss(t,t0,t0+.9))*(-14 if x>=0 else 14));y0,x0=max(0,Y),max(0,X);y1,x1=min(H,Y+h),min(W,X+w);sl=(slice(y0-Y,y1-Y),slice(x0-X,x1-X));k=c[y0:y1,x0:x1];k*=1-sch[sl][...,None]*q*(.62 if so!='bron' else .55);k+=(np.array((1.,.975,.915),np.float32)-k)*a[sl][...,None]*q*(.97 if so!='bron' else .90)
    return (np.clip(c,0,1)*255+.5).astype(np.uint8).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-preset',os.environ.get('PR','medium'),'-crf',os.environ.get('CRF','17'),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',UIT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as ex:
    F=list(range(A,B))
    for i in range(0,len(F),24):
        for r in ex.map(beeld,F[i:i+24]):p.stdin.write(r)
p.stdin.close();p.wait();print('klaar',UIT,B-A,'beelden')

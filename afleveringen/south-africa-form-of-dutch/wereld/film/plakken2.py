# plakken.py UIT.mp4 VAN TOT   : zet de stukken achter elkaar (met onzichtbare naden), plakt de teksten en maakt er film van
import sys,subprocess,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
UIT,A,B=sys.argv[1],int(float(sys.argv[2])*24),int(round(float(sys.argv[3])*24));VS=os.environ.get('VS','2');exec(open('teksten%s.py'%VS).read());exec(open('stukken%s.py'%VS).read())
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(float(np.clip((x-a)/(b-a),0,1)))
CT,CI,CD='tex/LibreCaslonText_wght.ttf','tex/LibreCaslonText-Italic_wght.ttf','tex/LibreCaslonDisplay-Regular.ttf'
MT={'bron':(CT,27,.5,430),'inkt':(CT,27,.5,470),'onder':(CT,50,.6,560),'titel':(CD,96,1.5,0),'jaar':(CD,178,2.,0),'cijfer':(CD,196,2.,0),'lijn':(None,0,0,0)}
def regel(s,so):
    m=260 if so in('jaar','titel','cijfer') else 80
    if so=='lijn':a=np.zeros((4+2*m,int(s)+2*m),np.float32);a[m+1:m+3,m:-m]=1;a[m:m+4,m:-m]=np.maximum(a[m:m+4,m:-m],.35)
    else:
        p,g,sp,w=MT[so];f=ImageFont.truetype(p,g)
        if w:f.set_variation_by_axes([w])
        x=m;W_=int(f.getlength(s)+sp*len(s))+2*m;asc,des=f.getmetrics();im=Image.new('L',(W_,asc+des+2*m),0);d=ImageDraw.Draw(im)
        for i,ch in enumerate(s):d.text((x,m),ch,font=f,fill=255);x+=f.getlength(s[:i+1])-f.getlength(s[:i])+sp
        a=np.asarray(im).astype(np.float32)/255
    sch=np.clip(nd.gaussian_filter(a,17)*2.2+nd.gaussian_filter(a,5)*.75,0,1)
    if m>80:sch=1-(1-sch)*(1-np.clip(nd.gaussian_filter(np.maximum(a,nd.gaussian_filter(a,20)*1.6),62)*2.3,0,.78))      # zachte donkere waas achter een titel
    return a,sch,m
TT=[(regel(s,so),a,b,so,x,y) for s,a,b,so,x,y in T]
def lees(p):
    import time
    while os.environ.get('WACHT') and not os.path.exists(p):time.sleep(1)
    if os.environ.get('WACHT') and time.time()-os.path.getmtime(p)<2:time.sleep(2)
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
def beeld(f):
    # welk stuk hoort bij dit beeld
    L=[(q[0],f-(q[3] if len(q)>3 else q[1]),q[1],q[2]) for q in STUK if q[1]<=f<q[2]];c=lees('%s/%05d.jpg'%(L[0][0],L[0][1]))
    if len(L)>1:
        u=ss(f,L[1][2]-1,L[0][3]);d=lees('%s/%05d.jpg'%(L[1][0],L[1][1]));c=np.sqrt(c*c*(1-u)+d*d*u)
    else:c=c.copy()
    t=f/24;H,W=c.shape[:2]
    for (a,sch,m),t0,t1,so,x,y in TT:
        q=ss(t,t0,t0+.55)*(1-ss(t,t1-.45,t1))
        if q<=0:continue
        h,w=a.shape;X=int(x-m) if x>=0 else int(W+x-w+m);Y=int(H+y-m) if y<0 else int(y-m);Y+=int(round((1-ss(t,t0,t0+.8))*9));y0,x0=max(0,Y),max(0,X);y1,x1=min(H,Y+h),min(W,X+w);sl=(slice(y0-Y,y1-Y),slice(x0-X,x1-X));k=c[y0:y1,x0:x1];k*=1-sch[sl][...,None]*q*(0. if so=='inkt' else .58 if so!='bron' else .62);k+=(np.array((.13,.085,.05) if so=='inkt' else (1.,.978,.925),np.float32)-k)*(a[sl]*np.clip((ss(t,t0,t0+.75)*1.35-np.linspace(0,.35,w,dtype=np.float32)[None,sl[1]])/1.,0,1))[...,None]*(1-ss(t,t1-.45,t1))*(.88 if so=='inkt' else .98 if so!='bron' else .92)
    return (np.clip(c,0,1)*255+.5).astype(np.uint8).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-preset',os.environ.get('PR','medium'),*(['-b:v',os.environ['BIT'],'-maxrate','20M','-bufsize','40M'] if 'BIT' in os.environ else ['-crf',os.environ.get('CRF','17')]),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',UIT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as ex:
    F=list(range(A,B))
    for i in range(0,len(F),24):
        for r in ex.map(beeld,F[i:i+24]):p.stdin.write(r)
p.stdin.close();p.wait();print('klaar',UIT,B-A,'beelden')

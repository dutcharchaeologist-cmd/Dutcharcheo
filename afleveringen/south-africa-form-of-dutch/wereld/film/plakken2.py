# plakken.py UIT.mp4 VAN TOT   : zet de stukken achter elkaar (met onzichtbare naden), plakt de teksten en maakt er film van
import sys,subprocess,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
UIT,A,B=sys.argv[1],int(float(sys.argv[2])*24),int(round(float(sys.argv[3])*24));VS=os.environ.get('VS','2');exec(open('teksten%s.py'%VS).read());exec(open('stukken%s.py'%VS).read())
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(float(np.clip((x-a)/(b-a),0,1)))
CT,CI,CD='tex/LibreCaslonText_wght.ttf','tex/LibreCaslonText-Italic_wght.ttf','tex/LibreCaslonDisplay-Regular.ttf'
MT={'bron':(CT,31,.5,470),'waas':(CT,31,.5,490),'inkt':(CT,31,.5,520),'noot':(CT,41,.5,540),'inkto':(CT,50,.6,560),'onder':(CT,50,.6,560),'titel':(CD,96,1.5,0),'jaar':(CD,178,2.,0),'cijfer':(CD,196,2.,0),'lijn':(None,0,0,0)}
def regel(s,so):
    m=260 if so in('jaar','titel','cijfer') else 80
    if so=='lijn':a=np.zeros((4+2*m,int(s)+2*m),np.float32);a[m+1:m+3,m:-m]=1;a[m:m+4,m:-m]=np.maximum(a[m:m+4,m:-m],.35)
    else:
        p,g,sp,w=MT[so];f=ImageFont.truetype(p,g)
        if w:f.set_variation_by_axes([w])
        x=m;W_=int(f.getlength(s)+sp*len(s))+2*m;asc,des=f.getmetrics();im=Image.new('L',(W_,asc+des+2*m),0);d=ImageDraw.Draw(im)
        for i,ch in enumerate(s):d.text((x,m),ch,font=f,fill=255);x+=f.getlength(s[:i+1])-f.getlength(s[:i])+sp
        a=np.asarray(im).astype(np.float32)/255
    sch=np.clip(nd.gaussian_filter(a,30)*4.4+nd.gaussian_filter(a,7)*.9,0,1) if so=='waas' else np.clip(nd.gaussian_filter(a,19)*2.9+nd.gaussian_filter(a,5)*.85,0,1)
    if m>80:sch=1-(1-sch)*(1-np.clip(nd.gaussian_filter(np.maximum(a,nd.gaussian_filter(a,20)*1.6),62)*2.3,0,.78))      # zachte donkere waas achter een titel
    return a,sch,m
def breek(s,so):      # te lange regels worden er twee
    if so=='lijn':return [s]
    p,g,sp,w=MT[so];f=ImageFont.truetype(p,g)
    if w:f.set_variation_by_axes([w])
    L=lambda q:f.getlength(q)+sp*len(q)
    if L(s)<=1500 or so in('titel','jaar','cijfer') or ' ' not in s:return [s]
    W=s.split(' ');k=min(range(1,len(W)),key=lambda i:max(L(' '.join(W[:i])),L(' '.join(W[i:])))-(260 if W[i-1][-1] in '.;' and len(W[i-1])>4 else 60 if W[i-1][-1] in ',:' else 0)+(300 if len(W[i-1])<=4 and W[i-1][-1]=='.' else 0));return [' '.join(W[:k]),' '.join(W[k:])]
TT=[(regel(q,so),a,b,so,x,y-(len(Q)-1-i)*(MT[so][1]+10 if so!='lijn' else 0)) for s,a,b,so,x,y in T for Q in [breek(s,so)] for i,q in enumerate(Q)]
DK={'inkt':0.,'inkto':0.,'bron':.72,'noot':.74,'waas':.80}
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
        h,w=a.shape;X=int(x-m) if x>=0 else int(W+x-w+m);Y=int(H+y-m) if y<0 else int(y-m);Y+=int(round((1-ss(t,t0,t0+.8))*9));y0,x0=max(0,Y),max(0,X);y1,x1=min(H,Y+h),min(W,X+w);sl=(slice(y0-Y,y1-Y),slice(x0-X,x1-X));k=c[y0:y1,x0:x1];k*=1-sch[sl][...,None]*q*DK.get(so,.60);k+=(np.array((.97,.94,.87),np.float32)-k)*(sch[sl][...,None]*q*.42 if so[:4]=='inkt' else 0.);k+=(np.array((.13,.085,.05) if so[:4]=='inkt' else (1.,.978,.925),np.float32)-k)*(a[sl]*np.clip((ss(t,t0,t0+.75)*1.35-np.linspace(0,.35,w,dtype=np.float32)[None,sl[1]])/1.,0,1))[...,None]*(1-ss(t,t1-.45,t1))*(.92 if so[:4]=='inkt' else .98 if so not in('bron','waas') else .95)
    return (np.clip(c,0,1)*255+.5).astype(np.uint8).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-preset',os.environ.get('PR','medium'),*(['-b:v',os.environ['BIT'],'-maxrate','20M','-bufsize','40M'] if 'BIT' in os.environ else ['-crf',os.environ.get('CRF','17')]),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',UIT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as ex:
    F=list(range(A,B))
    for i in range(0,len(F),24):
        for r in ex.map(beeld,F[i:i+24]):p.stdin.write(r)
p.stdin.close();p.wait();print('klaar',UIT,B-A,'beelden')

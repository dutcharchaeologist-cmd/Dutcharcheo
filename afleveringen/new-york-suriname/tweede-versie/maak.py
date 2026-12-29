# maak.py BEELDENMAP UIT.mp4 VAN TOT [mix.wav] [breedte] [crf] [bronregels.csv] : beelden, bronregels en geluid samen tot een film (24 beelden per seconde)
import sys,csv,subprocess,os,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,U,A,B=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);MIX=sys.argv[5] if len(sys.argv)>5 and sys.argv[5]!='-' else None;W=int(sys.argv[6]) if len(sys.argv)>6 else 1920;CRF=sys.argv[7] if len(sys.argv)>7 else '17';REG=sys.argv[8] if len(sys.argv)>8 else 'bronregels.csv';H=W*9//16;k=W/1920
sec=lambda s:sum(float(x)*60**i for i,x in enumerate(reversed(s.split(':'))))
T=[(sec(r[0]),sec(r[1]),[x for x in r[2:] if x]) for r in csv.reader(open(D+REG)) if r and r[0][0].isdigit()] if REG!='-' else []
F=lambda n,s:ImageFont.truetype(D+'tex/'+n,max(8,int(round(s*k))))
def plaat(regels):
    R=regels[-1]=='R';regels=regels[:-1] if R else regels
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L);s=Image.new('L',(W,H),0);ds=ImageDraw.Draw(s);f=F('LibreCaslonText_wght.ttf',37);f.set_variation_by_axes([500]);g=F('LibreCaslonText_wght.ttf',32)
    for i,r in enumerate(regels):
        fn=f if i==0 else g;x,y=(W-60*k-d.textlength(r,font=fn) if R else 60*k),H-(50+(len(regels)-i)*48)*k;ds.text((x+1.5*k,y+2*k),r,font=fn,fill=255,stroke_width=max(1,int(2.4*k)),stroke_fill=255);d.text((x,y),r,font=fn,fill=(250,244,230,255) if i==0 else (240,232,214,232))
    s=np.array(s.filter(ImageFilter.GaussianBlur(3.4*k)),np.float32)/255;a=np.array(L,np.float32)[...,[2,1,0,3]];al=a[...,3:]/255;sch=np.clip(s*1.35,0,.76)[...,None];kl=a[...,:3]*al;ta=al+sch*(1-al);yy=np.where(ta[...,0].max(1)>.003)[0];y0,y1=max(0,yy.min()-1),yy.max()+2;return kl[y0:y1],1-ta[y0:y1],y0,y1
P=[(a,b,*plaat(r)) for a,b,r in T if b>A/24-.5 and a<B/24+.5];fade=.30;cv2.setNumThreads(1)
arg=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r','24','-i','-']+(['-ss',str(A/24),'-t',str((B-A)/24),'-i',MIX] if MIX else [])+['-map','0:v']+(['-map','1:a','-c:a','aac','-b:a','320k','-ar','48000'] if MIX else [])+['-c:v','libx264','-preset',os.environ.get('PRE','faster'),'-crf',CRF,'-maxrate',os.environ.get('MAXR','16M'),'-bufsize','32M','-profile:v','high','-pix_fmt','yuv420p','-g','48','-keyint_min','24','-sc_threshold','0','-bf','2','-flags','+cgop','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',U]
o=subprocess.Popen(arg,stdin=subprocess.PIPE,cwd=D);mist=[]
def doe(n):
    q=n
    while q>=A and not os.path.exists(D+M+'/%05d.jpg'%q):q-=1
    if q!=n:mist.append(n)
    i=cv2.imread(D+M+'/%05d.jpg'%q)
    if i.shape[1]!=W:i=cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA if i.shape[1]>W else cv2.INTER_CUBIC)
    t=n/24
    for t0,t1,kl,rest,y0,y1 in P:
        a=min(1,max(0,min((t-t0)/fade,(t1-t)/fade)))
        if a>0:i[y0:y1]=np.clip(i[y0:y1].astype(np.float32)*(1-a)+(i[y0:y1]*rest+kl)*a+.5,0,255).astype(np.uint8)
    return i.tobytes()
with ThreadPoolExecutor(3) as ex:
    for s in range(A,B,24):
        for b in ex.map(doe,range(s,min(B,s+24))):o.stdin.write(b)
o.stdin.close();o.wait();print(U,B-A,'beelden, zonder eigen beeld:',len(mist))

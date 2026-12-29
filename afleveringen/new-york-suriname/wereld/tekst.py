# tekst.py MAP MIX UIT.mp4 VAN TOT [crf] : bronregels en (tijdelijke) ondertitels over de beelden, met geluid erbij
import sys,re,json,subprocess,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,MIX,UIT,A,B=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);CRF=sys.argv[6] if len(sys.argv)>6 else '18'
T=json.load(open(D+'teksten.json'));im=cv2.imread(D+'%s/%05d.jpg'%(M,A));H,W=im.shape[:2];k=W/1920
F=lambda n,s:ImageFont.truetype(D+'tex/'+n,max(8,int(s*k)))
def plaat(regels,soort):
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L);s=Image.new('L',(W,H),0);ds=ImageDraw.Draw(s)
    if soort=='stem':
        f=F('LibreCaslonText_wght.ttf',46);f.set_variation_by_axes([500]);D_=[(r,f,None,H-(66+(len(regels)-i)*58)*k,(250,244,230,255)) for i,r in enumerate(regels)]
    elif soort=='merk':
        f=F('LibreCaslonText_wght.ttf',21);D_=[(r,f,W-60*k-d.textlength(r,font=f),(34+i*30)*k,(250,244,230,190)) for i,r in enumerate(regels)]
    else:
        f=F('LibreCaslonText_wght.ttf',28);f.set_variation_by_axes([500]);g=F('LibreCaslonText_wght.ttf',23);D_=[(r,f if i==0 else g,60*k,H-(52+(len(regels)-i)*37)*k,(250,244,230,255) if i==0 else (240,232,214,225)) for i,r in enumerate(regels)]
    for r,fn,x,y,kl in D_:
        x=(W-d.textlength(r,font=fn))/2 if x is None else x;ds.text((x+1.5*k,y+2*k),r,font=fn,fill=255,stroke_width=max(1,int(2.2*k)),stroke_fill=255);d.text((x,y),r,font=fn,fill=kl)
    s=np.array(s.filter(ImageFilter.GaussianBlur(3.2*k)),np.float32)/255;a=np.array(L,np.float32);al=a[...,3:]/255;sch=np.clip(s*1.25,0,.72)[...,None]
    kl=a[...,:3][...,::-1]*al;ta=al+sch*(1-al);yy=np.where(ta[...,0].max(1)>.003)[0];y0,y1=max(0,yy.min()-1),yy.max()+2;return kl[y0:y1],1-ta[y0:y1],y0,y1
P=[(t0,t1,*plaat(r,s)) for t0,t1,s,r in T];fade=.30
def beeld(f):
    im=cv2.imread(D+'%s/%05d.jpg'%(M,f)).astype(np.float32);t=f/24
    for t0,t1,kl,rest,y0,y1 in P:
        a=min(1,max(0,min((t-t0)/fade,(t1-t)/fade)))
        if a>0:b=im[y0:y1];im[y0:y1]=b*(1-a)+(b*rest+kl)*a
    return np.clip(im+.5,0,255).astype(np.uint8).tobytes()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r','24','-i','-','-ss',str(A/24),'-i',D+MIX,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf',CRF,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',D+UIT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as e:
    for i in range(A,B,48):
        for r in e.map(beeld,range(i,min(B,i+48))):p.stdin.write(r)
p.stdin.close();p.wait();print(UIT,'klaar')

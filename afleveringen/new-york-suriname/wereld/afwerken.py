# afwerken.py STUK [crf] [breedte] : leest het schone tussenbestand van een stuk, zet de bronregels erover en schrijft klaar/STUK.mp4 (gelijke instellingen, dus los aan elkaar te plakken)
import sys,json,subprocess,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M=sys.argv[1];CRF=sys.argv[2] if len(sys.argv)>2 else '17';BR=int(sys.argv[3]) if len(sys.argv)>3 else 1920
A,B=next((a,b) for m,a,b in json.load(open(D+'stukken.json')) if m==M);W,H=BR,BR*9//16;k=W/1920;UIT=D+('klaar/' if BR==1920 else 'klein/');os.makedirs(UIT,exist_ok=True)
T=[q for q in json.load(open(D+'teksten.json')) if q[2]=='bron' and q[1]>A/24-.1 and q[0]<B/24+.1]
F=lambda n,s:ImageFont.truetype(D+'tex/'+n,max(8,int(round(s*k))))
def plaat(regels):
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L);s=Image.new('L',(W,H),0);ds=ImageDraw.Draw(s);f=F('LibreCaslonText_wght.ttf',35);f.set_variation_by_axes([500]);g=F('LibreCaslonText_wght.ttf',28.5)
    for i,r in enumerate(regels):
        fn=f if i==0 else g;x,y=60*k,H-(52+(len(regels)-i)*45)*k;ds.text((x+1.5*k,y+2*k),r,font=fn,fill=255,stroke_width=max(1,int(2.4*k)),stroke_fill=255);d.text((x,y),r,font=fn,fill=(250,244,230,255) if i==0 else (240,232,214,232))
    s=np.array(s.filter(ImageFilter.GaussianBlur(3.4*k)),np.float32)/255;a=np.array(L,np.float32);al=a[...,3:]/255;sch=np.clip(s*1.35,0,.76)[...,None];kl=a[...,:3]*al;ta=al+sch*(1-al);yy=np.where(ta[...,0].max(1)>.003)[0];y0,y1=max(0,yy.min()-1),yy.max()+2;return kl[y0:y1],1-ta[y0:y1],y0,y1
P=[(a,b,*plaat(r)) for a,b,_,r in T];fade=.30;n=W*H*3
i=subprocess.Popen(['ffmpeg','-v','error','-i',D+'seg/%s.mp4'%M]+(['-vf','scale=%d:%d:flags=area'%(W,H)] if BR!=1920 else [])+['-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r','24','-i','-','-c:v','libx264','-preset','medium','-crf',CRF,'-profile:v','high','-pix_fmt','yuv420p','-g','48','-keyint_min','24','-sc_threshold','0','-bf','2','-flags','+cgop','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000',UIT+M+'.mp4'],stdin=subprocess.PIPE)
def doe(q):
    f,buf=q;t=(A+f)/24;im=None
    for t0,t1,kl,rest,y0,y1 in P:
        a=min(1,max(0,min((t-t0)/fade,(t1-t)/fade)))
        if a>0:
            if im is None:im=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
            b=im[y0:y1].astype(np.float32);im[y0:y1]=np.clip(b*(1-a)+(b*rest+kl)*a+.5,0,255).astype(np.uint8)
    return buf if im is None else im.tobytes()
f=0
with ThreadPoolExecutor(3) as ex:
    while True:
        L=[]
        while len(L)<24:
            b=i.stdout.read(n)
            if len(b)<n:break
            L.append((f,b));f+=1
        if not L:break
        for r in ex.map(doe,L):o.stdin.write(r)
o.stdin.close();o.wait();print(M,f,'beelden van',B-A,'klaar' if f==B-A else 'MIST BEELDEN',round(os.path.getsize(UIT+M+'.mp4')/1e6),'MB')

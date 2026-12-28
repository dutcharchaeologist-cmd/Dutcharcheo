# labelvel.py MAP UIT.jpg KOLOMMEN BREEDTE [frames,...] : testbeelden met de bronregel erop, zoals in de film, op een vel met tijd
import cv2,csv,numpy as np,sys,os,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');m,u,kol,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);L=sorted(glob.glob(m+'/*.jpg'))
if len(sys.argv)>5:L=['%s/%05d.jpg'%(m,int(q)) for q in sys.argv[5].split(',') if os.path.exists('%s/%05d.jpg'%(m,int(q)))]
sec=lambda s:sum(float(x)*60**i for i,x in enumerate(reversed(s.split(':'))))
R=[(sec(r[0]),sec(r[1]),[x for x in r[2:] if x]) for r in csv.reader(open(D+'bronregels_film.csv')) if r and r[0][0].isdigit()]
def plaat(regels,W,H):
    k=W/1920;Rr=regels[-1]=='R';regels=regels[:-1] if Rr else regels;F=lambda s:ImageFont.truetype(D+'tex/LibreCaslonText_wght.ttf',max(6,int(round(s*k))))
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L);s=Image.new('L',(W,H),0);ds=ImageDraw.Draw(s);f=F(37);f.set_variation_by_axes([500]);g=F(32)
    for i,r in enumerate(regels):
        fn=f if i==0 else g;x,y=(W-60*k-d.textlength(r,font=fn) if Rr else 60*k),H-(50+(len(regels)-i)*48)*k;ds.text((x+1.5*k,y+2*k),r,font=fn,fill=255,stroke_width=max(1,int(2.4*k)),stroke_fill=255);d.text((x,y),r,font=fn,fill=(250,244,230,255) if i==0 else (240,232,214,232))
    s=np.array(s.filter(ImageFilter.GaussianBlur(3.4*k)),np.float32)/255;a=np.array(L,np.float32)[...,[2,1,0,3]];al=a[...,3:]/255;sch=np.clip(s*1.35,0,.76)[...,None];return a[...,:3]*al,1-(al+sch*(1-al))
V=[]
for p in L:
    i=cv2.imread(p);n=int(os.path.basename(p)[:5]);t=n/24;i=cv2.resize(i,(b,int(round(b*9/16))),interpolation=cv2.INTER_AREA);H,W=i.shape[:2]
    for a,z,r in R:
        if a<=t<=z:kl,rest=plaat(r,W,H);i=np.clip(i*rest+kl,0,255).astype(np.uint8)
    q='%d  %d:%05.2f'%(n,t//60,t%60);cv2.rectangle(i,(0,0),(9*len(q),17),(0,0,0),-1);cv2.putText(i,q,(4,13),0,.45,(110,235,255),1,cv2.LINE_AA);V.append(i)
while len(V)%kol:V.append(np.zeros_like(V[0]))
cv2.imwrite(u,np.vstack([np.hstack(V[j:j+kol]) for j in range(0,len(V),kol)]),[1,90]);print(len(L))

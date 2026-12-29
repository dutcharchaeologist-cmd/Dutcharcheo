# maak.py : drie miniaturen (1280x720) voor de New York-Suriname-film, uit echte foto's en een echt portret. alleen kleur, uitsnede en tekst zijn van ons
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'tex/');E=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../echt/');U=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../miniatuur/');AN=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../../thumb/anton.ttf');W,H=2560,1440
rd=lambda p:cv2.imread(p)[...,::-1].astype(np.float32)/255
def snij(a,x,y,b,w=W,h=H):
    """uitsnede: x,y = middelpunt in delen van het beeld, b = breedte van de uitsnede in delen"""
    hh,ww=a.shape[:2];bw=b*ww;bh=bw*h/w;x0=np.clip(x*ww-bw/2,0,ww-bw);y0=np.clip(y*hh-bh/2,0,max(0,hh-bh));M=np.float32([[bw/w,0,x0],[0,bh/h,y0]]);return cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
def kleur(a,c=1.15,s=1.2,g=1.,t=(1,1,1)):
    a=np.clip(a,0,1)**g;l=a@np.float32([.299,.587,.114]);a=l[...,None]+(a-l[...,None])*s;a=(a-.5)*c+.5;return np.clip(a*np.float32(t),0,1)
def scherp(a,r=3,k=.7):return np.clip(a+(a-cv2.GaussianBlur(a,(0,0),r))*k,0,1)
def tekst(a,regels,anker='lb',marge=(90,70),reg=.98):
    """regels = [(tekst, grootte, kleur)], van boven naar beneden"""
    F=[ImageFont.truetype(AN,g) for _,g,_ in regels];B=[f.getbbox(t) for f,(t,_,_) in zip(F,regels)];hs=[(b[3]-b[1])*1.13*reg for b in B];tot=sum(hs);x=marge[0];y=H-marge[1]-tot if anker[1]=='b' else marge[1]
    im=Image.fromarray((a*255).astype(np.uint8));sh=Image.new('L',(W,H),0);ds=ImageDraw.Draw(sh);P=[]
    for f,b,h,(t,g,k) in zip(F,B,hs,regels):
        wd=b[2]-b[0];xx=x if anker[0]=='l' else (W-wd)/2 if anker[0]=='c' else W-x-wd;P.append((xx-b[0],y-b[1],t,f,k));ds.text((xx-b[0]+10,y-b[1]+16),t,font=f,fill=255,stroke_width=34,stroke_fill=255);y+=h
    s=np.asarray(sh.filter(ImageFilter.GaussianBlur(26)),np.float32)/255;q=np.asarray(im,np.float32)/255*(1-.88*s[...,None]);im=Image.fromarray((q*255).astype(np.uint8));d=ImageDraw.Draw(im)
    for xx,yy,t,f,k in P:d.text((xx,yy),t,font=f,fill=(8,10,18),stroke_width=17,stroke_fill=(8,10,18))
    for xx,yy,t,f,k in P:d.text((xx,yy),t,font=f,fill=k)
    return np.asarray(im,np.float32)/255
def vig(a,k=.45):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);r=((x/W-.5)**2*3.2+(y/H-.5)**2*3.2);return a*(1-k*np.clip(r,0,1))[...,None]
WIT=(255,255,255);GEEL=(255,208,36)
ny=rd(T+'battery.jpg');su=rd(E+'suriname/11-surinamerivier-gunsi.jpg')
def pijl(a,punten,b,kl):
    """dikke gebogen pijl met donkere rand"""
    P=np.float32(punten);n=60;t=np.linspace(0,1,n)[:,None];C=(1-t)**2*P[0]+2*t*(1-t)*P[1]+t**2*P[2];d=C[-1]-C[-8];d/=np.linalg.norm(d);nn=np.float32([-d[1],d[0]]);kop=np.float32([C[-1]+d*b*1.75,C[-1]+nn*b*1.35-d*b*.15,C[-1]-nn*b*1.35-d*b*.15]);im=(a*255).astype(np.uint8).copy()
    for r,k in((b+44,(8,10,18)),(b,kl)):
        cv2.polylines(im,[C.astype(np.int32)],False,k,int(r),cv2.LINE_AA);kk=kop.mean(0)+(kop-kop.mean(0))*(1+(44 if k==(8,10,18) else 0)/b*.62);cv2.fillPoly(im,[kk.astype(np.int32)],k,cv2.LINE_AA)
    return im.astype(np.float32)/255
# A: links Manhattan, rechts het regenwoud, een ruil ertussen
def A():
    l=vig(scherp(kleur(snij(ny,.475,.40,.72),1.25,1.25,.80,(1.04,1.0,.96)),3,.6),.3);r=scherp(kleur(snij(su,.80,.42,.40),1.18,1.45,.92,(.98,1.06,.90)),3,.6);y,x=np.mgrid[0:H,0:W].astype(np.float32);g=x-(W*.54+(H/2-y)*.22);m=np.clip(g/3+.5,0,1)[...,None];a=l*(1-m)+r*m;rand=np.exp(-(np.abs(g)/16)**4)[...,None];a=a*(1-rand)+rand;a=a*(1-.55*np.exp(-(np.abs(g)/95)**2)[...,None]*(1-rand))
    a=pijl(a,[(W*.36,H*.27),(W*.53,H*.07),(W*.655,H*.235)],78,GEEL);a=pijl(a,[(W*.70,H*.43),(W*.53,H*.63),(W*.405,H*.465)],78,WIT);return tekst(a,[('WORST TRADE?',400,WIT)],'cb',(0,40))
# B: Manhattan in de kleuren van de Nederlandse vlag
def B():
    a=scherp(kleur(snij(ny,.375,.475,.75),1.28,1.0,.78),3,.7);l=(a@np.float32([.299,.587,.114]))[...,None];y=np.mgrid[0:H,0:W][0].astype(np.float32);x=np.mgrid[0:H,0:W][1].astype(np.float32);v=y+18*np.sin(x/210.)+9*np.sin(x/83.+1);b0,b1=H*.405,H*.635;k=np.zeros((H,W,3),np.float32);k[...]=np.float32([.80,.07,.10]);k[v>b0]=np.float32([1.,1.,1.]);k[v>b1]=np.float32([.07,.22,.62]);k=cv2.GaussianBlur(k,(0,0),3)
    vl=np.clip(k*(l*1.35+.10),0,1);hem=np.clip((y-H*.165-9*np.sin(x/140.))/(H*.012),0,1)[...,None];water=np.clip((x-W*.60-(y-H*.55)*-.35)/260,0,1)[...,None];m=hem*(.86-.42*water);a=a*(1-m)+vl*m;return tekst(vig(a,.35),[('GAVE',400,WIT),('IT BACK',400,GEEL)],'rb',(80,54))
# C: Stuyvesant voor de stad: het echte portret loopt aan de donkere kant over in de stad
def C():
    a=vig(scherp(kleur(snij(ny,.33,.43,.62),1.22,1.2,.80,(1.05,1.,.94)),3,.6),.25);p=rd(E+'mensen/24-peter-stuyvesant-nyhs.jpg');h0,w0=p.shape[:2];s=H*1.42/h0;p=cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);p=scherp(kleur(p,1.10,1.15,.74,(1.03,1.,.97)),2.5,.5);y0=int(H*.055*1.42);p=p[y0:y0+H];w=p.shape[1];x0=W-w+150;b=np.zeros((H,W,3),np.float32);e=min(W,x0+w);b[:,x0:e]=p[:,:e-x0]
    x=np.mgrid[0:H,0:W][1].astype(np.float32);l=b@np.float32([.3,.6,.1]);l=cv2.GaussianBlur(l,(0,0),9);vast=np.clip((x-(x0+w*.13))/(w*.13),0,1);aan=np.clip((l-.075)/.10,0,1);aan=cv2.GaussianBlur(cv2.morphologyEx(aan.astype(np.float32),cv2.MORPH_CLOSE,np.ones((61,61))),(0,0),9);m=np.maximum(vast,aan)*np.clip((x-x0-8)/60,0,1);m=m[...,None];a=a*(1-.45*np.clip((x-W*.40)/(W*.25),0,1))[...,None]*(1-m)+b*m;return tekst(a,[('BAD',440,WIT),('DEAL?',440,GEEL)],'lb',(80,54))
if __name__=='__main__':
    for n,f in(('A',A),('B',B),('C',C)):
        q=np.clip(f(),0,1);im=Image.fromarray((q*255).astype(np.uint8)).resize((1280,720),Image.LANCZOS);im.save(U+'mini-%s.jpg'%n,quality=95);print(n,'klaar')
    L=[Image.open(U+'mini-%s.jpg'%n) for n in'ABC'];v=Image.new('RGB',(1950,560),(20,20,20))
    for i,im in enumerate(L):v.paste(im.resize((640,360),Image.LANCZOS),(5+i*650,5));v.paste(im.resize((320,180),Image.LANCZOS),(5+i*650,372));v.paste(im.resize((168,94),Image.LANCZOS),(345+i*650,372))
    v.save(U+'vel.jpg',quality=92)

import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance,ImageChops
W,H=1920,1080;A=lambda s:ImageFont.truetype('anton.ttf',s)
def bas(im,con=1.08,sat=1.15):
    b=im.filter(ImageFilter.GaussianBlur(26));a=np.asarray(im).astype(float);g=np.asarray(b).astype(float);a=255-(255-a)*(255-g*.16)/255
    im=Image.fromarray(a.clip(0,255).astype('u1'));return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(con)).enhance(sat)
def donker(im,cx,cy,rx,ry,k):
    y,x=np.mgrid[0:H,0:W];m=np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))*k;a=np.asarray(im).astype(float)*(1-m[...,None])+np.array([2,5,14])*m[...,None];return Image.fromarray(a.astype('u1'))
def vig(im,k=.45):
    y,x=np.mgrid[0:H,0:W];r=np.hypot((x-W/2)/(W/2),(y-H/2)/(H/2));m=1-k*np.clip(r-.55,0,1)**1.4;return Image.fromarray((np.asarray(im)*m[...,None]).clip(0,255).astype('u1'))
def tekst(im,s,x,y,g,kl=(255,255,255),rand=10,hoek=0):
    f=A(g);b=f.getbbox(s);w,h=b[2]-b[0],b[3]-b[1];P=70;L=Image.new('RGBA',(w+2*P,h+2*P));M=Image.new('L',L.size);ImageDraw.Draw(M).text((P-b[0],P-b[1]),s,font=f,fill=255);O=Image.new('L',L.size);ImageDraw.Draw(O).text((P-b[0],P-b[1]),s,font=f,fill=255,stroke_width=rand)
    if hoek:
        M=M.rotate(hoek,Image.BICUBIC,expand=1);O=O.rotate(hoek,Image.BICUBIC,expand=1)
    sh=Image.new('L',(W,H));sh.paste(O,(x-P+8,y-P+14));sh=sh.filter(ImageFilter.GaussianBlur(20)).point(lambda v:min(255,int(v*1.25)))
    im=Image.composite(Image.new('RGB',(W,H),(0,2,8)),im,sh);im.paste((4,8,18),(x-P,y-P),O);im.paste(kl,(x-P,y-P),M);return im,w,h
def klaar(im,n):im.resize((1280,720),Image.LANCZOS).save(n,quality=95)
# A
im=bas(Image.open('vlag.png').convert('RGB'));im=vig(donker(im,430,230,620,330,.72))
im,w,h=tekst(im,'NO',60,52,300);im,_,_=tekst(im,'THANKS',60,52+h+42,222,(255,208,32));klaar(im,'A.jpg')
# B stempel
im=bas(Image.open('goud.png').convert('RGB'),1.1,1.18);im=vig(im)
f=A(226);s='REJECTED';b=f.getbbox(s);w,h=b[2]-b[0],b[3]-b[1];P=46;k=18;Z=(w+2*P+2*k+20,h+2*P+2*k+20);M=Image.new('L',Z);d=ImageDraw.Draw(M);d.rounded_rectangle((8,8,Z[0]-8,Z[1]-8),26,outline=255,width=k+4);d.text((P+k+10-b[0],P+k+10-b[1]),s,font=f,fill=255)
r=np.random.default_rng(4);n=np.asarray(Image.fromarray((r.random((Z[1]//5,Z[0]//5))*255).astype('u1')).resize(Z,Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))).astype(float)/255;n2=np.asarray(Image.fromarray((r.random((Z[1]//60+2,Z[0]//60+2))*255).astype('u1')).resize(Z,Image.BICUBIC)).astype(float)/255
slijt=np.clip((n*.6+n2*.55-.24)/.10,0,1);M=Image.fromarray((np.asarray(M)*(.10+.90*slijt)).astype('u1'));O=M.filter(ImageFilter.MaxFilter(9))
M=M.rotate(9,Image.BICUBIC,expand=1);O=O.rotate(9,Image.BICUBIC,expand=1);x,y=1300-M.width//2,455-M.height//2
sh=O.filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*.8));im.paste((255,240,214),(x,y),O.point(lambda v:int(v*.96)));im.paste((196,8,10),(x,y),M);klaar(im,'B.jpg')
# C schotel
bg=Image.open('tex/kaart.jpg').convert('RGB').crop((3300,1500,3300+2400,1500+1350)).resize((W,H));bg=bg.filter(ImageFilter.GaussianBlur(5));bg=Image.fromarray((np.asarray(bg)*np.array([.36,.23,.11])).astype('u1'))
D=1500;p=Image.open('tex/plate4.jpg').convert('RGB').crop((180,150,3930,3900)).resize((D,D),Image.LANCZOS)
a=np.asarray(p).astype(float)/255;g=a.mean(2);lok=np.asarray(p.convert('L').filter(ImageFilter.GaussianBlur(34))).astype(float)/255;g2=np.clip(.44+(g-lok)*3.6+(lok-.42)*.9,0,1);yy,xx=np.mgrid[0:D,0:D]/D;li=.38+1.05*np.exp(-(((xx-.46)/.42)**2+((yy-.20)/.34)**2));c=np.dstack([g2*1.16,g2*.92,g2*.62])*li[...,None];p=Image.fromarray((c*255).clip(0,255).astype('u1'))
m=Image.new('L',(D,D));ImageDraw.Draw(m).ellipse((6,6,D-6,D-6),fill=255);m=m.filter(ImageFilter.GaussianBlur(2));X,Y=640,60
sh=Image.new('L',(W,H));sh.paste(m,(X+30,Y+40));sh=sh.filter(ImageFilter.GaussianBlur(40));bg=Image.composite(Image.new('RGB',(W,H)),bg,sh);bg.paste(p,(X,Y),m)
im=vig(donker(bas(bg,1.1,1.1),300,560,560,620,.80),.35);im,w,h=tekst(im,'150 YEARS',56,560,250,(255,208,32));im,_,_=tekst(im,'BEFORE COOK',56,560+h+44,190);klaar(im,'C.jpg')
o=Image.new('RGB',(1280,1800),(24,24,24))
for i,q in enumerate('ABC'):
    t=Image.open(q+'.jpg');o.paste(t.resize((1024,576)),(0,600*i));o.paste(t.resize((168,94),Image.LANCZOS),(1064,600*i+40));o.paste(t.resize((210,118),Image.LANCZOS),(1050,600*i+180))
o.save('p.jpg',quality=92)

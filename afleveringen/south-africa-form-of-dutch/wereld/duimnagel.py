import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
im=Image.open('woord/duim/00000.jpg').convert('RGB')
def maak(regel,uit,kl=(255,255,255),zoom=1.0,dx=0,dy=0):
    W,H=im.size;w=int(W/zoom);h=int(H/zoom);x=int((W-w)/2+dx);y=int((H-h)/2+dy);b=im.crop((x,y,x+w,y+h)).resize((1280,720),Image.LANCZOS)
    b=ImageEnhance.Color(b).enhance(1.35);b=ImageEnhance.Contrast(b).enhance(1.14);a=np.asarray(b).astype(np.float32)/255
    yy,xx=np.mgrid[0:720,0:1280];v=np.clip((yy-430)/250,0,1)[...,None]**1.3;a=a*(1-.62*v)+np.array([.05,.03,.02])*.62*v
    b=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8));f=ImageFont.truetype('/tmp/claude-0/s/482401277063/scratchpad/thumb/anton.ttf',196);d=ImageDraw.Draw(b);tw=d.textlength(regel,font=f);X=(1280-tw)/2;Y=480
    s=Image.new('L',b.size,0);ImageDraw.Draw(s).text((X+5,Y+8),regel,font=f,fill=255,stroke_width=10,stroke_fill=255);s=s.filter(ImageFilter.GaussianBlur(9));b.paste((8,5,3),mask=s.point(lambda q:int(q*.92)))
    d=ImageDraw.Draw(b);d.text((X,Y),regel,font=f,fill=kl,stroke_width=5,stroke_fill=(14,9,6));b.save(uit,quality=93);b.resize((320,180),Image.LANCZOS).save(uit.replace('.jpg','_klein.jpg'),quality=90)
maak('THIS IS DUTCH','thumb-A.jpg',zoom=1.10,dx=-70,dy=22)


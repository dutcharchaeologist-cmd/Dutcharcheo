# strook.py UIT KOL BREEDTE map:beeld,beeld,... map:a:b:stap ... : beelden op een vel met nummer en tijd
import sys,os
from PIL import Image,ImageDraw,ImageFont
U,K,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);L=[]
for a in sys.argv[4:]:
    q=a.split(':');F=[int(x) for x in q[1].split(',')] if len(q)==2 else list(range(int(q[1]),int(q[2]),int(q[3])));L+=[(q[0],f) for f in F]
H=B*9//16;S=Image.new('RGB',(K*(B+4),((len(L)+K-1)//K)*(H+4)),(16,16,16));d=ImageDraw.Draw(S);fo=ImageFont.truetype('tex/LibreCaslonText_wght.ttf',max(13,B//34))
for i,(m,f) in enumerate(L):
    p='%s/%05d.jpg'%(m,f);x,y=(i%K)*(B+4),(i//K)*(H+4)
    if os.path.exists(p):S.paste(Image.open(p).resize((B,H),Image.LANCZOS),(x,y))
    t='%s %d  %.2f'%(m,f,f/24);d.rectangle((x,y,x+d.textlength(t,font=fo)+8,y+B//34+8),fill=(0,0,0));d.text((x+4,y+2),t,font=fo,fill=(255,214,110))
S.save(U,quality=90);print(S.size)

# vellenk.py MAP UIT kolommen rijen breedte : contactvellen met tijd erbij
import sys,os
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/';U,O,K,R,B=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);F=sorted(f for f in os.listdir(D+U) if f.endswith('.jpg'))
if len(sys.argv)>7:F=[f for f in F if int(sys.argv[6])<=int(f[:5])<int(sys.argv[7])]
H=B*9//16;f_=ImageFont.truetype(D+'tex/LibreCaslonText_wght.ttf',max(13,B//28));n=0
for s in range(0,len(F),K*R):
    L=F[s:s+K*R];im=Image.new('RGB',(K*B,((len(L)+K-1)//K)*H));d=ImageDraw.Draw(im)
    for i,f in enumerate(L):
        x,y=(i%K)*B,(i//K)*H;im.paste(Image.open(D+U+'/'+f).convert('RGB').resize((B,H),Image.LANCZOS),(x,y));k=int(f[:5]);t=k/24;w=f'{k}  {int(t//60)}:{t%60:04.1f}';d.rectangle([x,y,x+d.textlength(w,font=f_)+8,y+B//20],fill=(0,0,0));d.text((x+4,y),w,font=f_,fill=(255,230,120))
    im.save(D+f'{O}_{n:02d}.jpg',quality=86);n+=1
print(n,'vellen',len(F),'beelden')

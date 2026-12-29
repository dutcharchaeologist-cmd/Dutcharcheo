# proefbeeld.py f1,f2,... UIT.jpg [kolommen] [breedte] : losse filmbeelden met tekst erop, op een vel
import sys,os
from PIL import Image,ImageDraw
F_=[int(x) for x in sys.argv[1].split(',')];U_=sys.argv[2];K_=int(sys.argv[3]) if len(sys.argv)>3 else 3;B_=int(sys.argv[4]) if len(sys.argv)>4 else 860
src=open('plakken2.py').read().split("p=subprocess.Popen(")[0];sys.argv=['x','x.mp4','0','70'];exec(src)
H_=B_*9//16;R_=(len(F_)+K_-1)//K_;s=Image.new('RGB',(K_*B_,R_*H_));d=ImageDraw.Draw(s);f_=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for i,f in enumerate(F_):
    try:b=beeld(f)
    except FileNotFoundError:continue
    im=Image.frombytes('RGB',(1920,1080),b);s.paste(im.resize((B_,H_),Image.LANCZOS),((i%K_)*B_,(i//K_)*H_));d.text(((i%K_)*B_+6,(i//K_)*H_+4),'%d  %.2f s'%(f,f/24),fill=(255,60,40),font=f_)
s.save(U_,quality=88);print(s.size)

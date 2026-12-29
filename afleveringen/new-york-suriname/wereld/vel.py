import sys,glob,os
from PIL import Image,ImageDraw,ImageFont
d,k,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);F=sorted(glob.glob(d+'/*.jpg'));h=w*9//16;r=-(-len(F)//k);S=Image.new('RGB',(k*w,r*h));f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(12,w//40))
for i,p in enumerate(F):
    im=Image.open(p).convert('RGB').resize((w,h),1);n=os.path.basename(p)[:-4];d_=ImageDraw.Draw(im);d_.text((6,4),n+(' %.1fs'%(int(n)/24) if n.isdigit() else ''),fill=(255,220,80),font=f,stroke_width=2,stroke_fill=(0,0,0));S.paste(im,(i%k*w,i//k*h))
S.save(d+'_vel.jpg',quality=88);print(d+'_vel.jpg',S.size)

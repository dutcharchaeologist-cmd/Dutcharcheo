import sys,glob
from PIL import Image,ImageDraw
d,kol,br=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);kies=sys.argv[4].split(',') if len(sys.argv)>4 else None
fs=sorted(glob.glob(d+'/*.jpg'));fs=[f for f in fs if not kies or str(int(f.split('/')[-1][:-4])) in kies];h=br*9//16;s=Image.new('RGB',(kol*br,((len(fs)+kol-1)//kol)*h),(20,20,20))
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB').resize((br,h),Image.LANCZOS);g=ImageDraw.Draw(im);n=int(f.split('/')[-1][:-4]);g.rectangle((0,0,86,13),fill=(0,0,0));g.text((3,1),'%d  %.1fs'%(n,n/24),fill=(255,220,120));s.paste(im,(i%kol*br,i//kol*h))
s.save(d+'_vel.jpg',quality=88);print(s.size,len(fs))

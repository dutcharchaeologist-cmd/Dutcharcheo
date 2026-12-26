import sys,glob
from PIL import Image
d,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);fs=sorted(glob.glob(d+'/*.jpg'));h=w*9//16;R=(len(fs)+n-1)//n;s=Image.new('RGB',(n*w,R*h))
for i,f in enumerate(fs): s.paste(Image.open(f).resize((w,h),Image.LANCZOS),((i%n)*w,(i//n)*h))
s.save(d+'_vel.jpg',quality=88);print(s.size,[f[-9:-4] for f in fs])

import cv2,sys,numpy as np
sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from kleuring import kleur
from PIL import Image,ImageDraw,ImageFont
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');B=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/uit/')
def film(n):
    import os
    S=sorted((int(f[:5]),f) for f in os.listdir(D+'seg') if f.endswith('.mp4') and '.deel' not in f);q=[s for s in S if s[0]<=n]
    if q:
        c=cv2.VideoCapture(D+'seg/'+q[-1][1])
        if n-q[-1][0]<c.get(7):c.set(1,n-q[-1][0]);return c.read()[1]
    return None
L=[('Kanon (8:15)',cv2.imread(D+'u8/12007.jpg'),B+'k2.png'),('Engelse schepen (2:15)',film(3240),B+'v1.png'),('Nieuw-Amsterdam (2:55)',cv2.imread(D+'w_p4/04279.jpg'),B+'n1.png'),('Fort James (8:31)',film(12259),B+'n2.png'),('Suriname (6:00)',cv2.imread(D+'w_p6/%05d.jpg'%8),B+'s1.png')]
import glob
k=sorted(glob.glob(D+'w_p6/*.jpg'));f=[p for p in k if 7455<=int(p[-9:-4])<=7660];print([int(p[-9:-4]) for p in k][:60]);L[4]=(L[4][0],cv2.imread(f[len(f)//2]) if f else None,L[4][2])
W,H=1000,562;R=[];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30);F2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
for t,a,b in L:
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA) if a is not None else np.zeros((H,W,3),np.uint8);b=cv2.resize(kleur(cv2.imread(b,-1)[...,:3]),(W,H),interpolation=cv2.INTER_AREA);r=np.full((H+54,W*2+12,3),24,np.uint8);r[54:,:W]=a;r[54:,W+12:]=b;R.append((t,r))
im=Image.fromarray(np.vstack([r for _,r in R])[:,:,::-1]);d=ImageDraw.Draw(im)
for i,(t,_) in enumerate(R):y=i*(H+54);d.text((14,y+9),t+'  -  nu in de film',font=F,fill=(235,225,205));d.text((W+26,y+9),'nieuw, uit Blender',font=F,fill=(255,205,110))
im.save(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../../proefbeelden-blender.jpg'),quality=92);print(im.size)

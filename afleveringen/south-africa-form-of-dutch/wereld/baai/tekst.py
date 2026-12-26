# grote woorden en bronregels over het proefje.  python tekst.py k/n
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
k,n=map(int,sys.argv[1].split('/'));F_='/tmp/claude-0/s/482401277063/scratchpad/indonesie/werk/wereld/film/tex/EBGaramond-Italic.ttf'
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def woord(s,g):
    f=ImageFont.truetype(F_,g);w=int(f.getlength(s))+90;im=Image.new('L',(w,int(g*1.6)));ImageDraw.Draw(im).text((40,g*.12),s,font=f,fill=255);return np.asarray(im).astype(np.float32)/255
G=[('1652',8.9,11.6,190),('1788',14.1,17.0,190)]
C=[('Plan of Table Bay, c. 1788 · Rijksmuseum',.4,5.4),('Mountains: modern elevation data, height exaggerated · ships are illustrative models',5.8,11.0),('Fort, garden and town: illustrative reconstruction',11.4,16.9)]
GM=[(woord(s,g),a,b,g) for s,a,b,g in G];CM=[(woord(s,21),a,b) for s,a,b in C]
def plak(c,m,x,y,kl,a,sch):
    H,W=c.shape[:2];h,w=m.shape;x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h);q=m[y0-y:y1-y,x0-x:x1-x][...,None]*a;s=np.clip(nd.gaussian_filter(m,8)*1.6,0,1)[y0-y:y1-y,x0-x:x1-x][...,None]*a*sch;r=c[y0:y1,x0:x1]*(1-s);c[y0:y1,x0:x1]=r*(1-q)+np.array(kl,np.float32)*q
os.makedirs('ut',exist_ok=True)
for f in range(k,408,n):
    p='ut/%05d.jpg'%f
    if os.path.exists(p) or not os.path.exists('fr/%05d.jpg'%f): continue
    t=f/24;c=np.asarray(Image.open('fr/%05d.jpg'%f).convert('RGB')).astype(np.float32)/255;H,W=c.shape[:2]
    for m,a,b,g in GM:
        q=ss(t,a,a+.35)*(1-ss(t,b-.4,b) if b<16.9 else 1)
        if q>0: plak(c,m,int(.055*W)-40,int(.62*H),(.98,.80,.50),q,.8)
    for m,a,b in CM:
        q=ss(t,a,a+.4)*(1-ss(t,b-.4,b))
        if q>0: plak(c,m,W-m.shape[1]+16,H-46,(.90,.83,.68),q*.92,.8)
    c*=float(ss(t,-.02,.5))*float(1-ss(t,16.6,17.0)*.0);Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(p,quality=95)

# woord (240 beelden) en zee (222 beelden) in een doorlopende beweging, met kleine bronregels.  python plak.py k/n
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
k,n=map(int,sys.argv[1].split('/'));OV=14;TOT=240+222-OV;os.makedirs('opening2',exist_ok=True)
F_='woord/tex/EBGaramond-Italic.ttf';ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(float(np.clip((x-a)/(b-a),0,1)))
def regel(s,g):
    f=ImageFont.truetype(F_,g);w=int(f.getlength(s))+90;im=Image.new('L',(w,int(g*1.7)));ImageDraw.Draw(im).text((40,g*.15),s,font=f,fill=255);return np.asarray(im).astype(np.float32)/255
C=[('Bayân al-Dîn, by Abu Bakr Effendi, printed in 1877 · letters traced from a photograph of page 4',.5,6.9),('Table Bay, 1652 · illustrative reconstruction · mountains from modern elevation data',12.6,18.3)];CM=[(regel(s,30),a,b) for s,a,b in C];J=regel('1652',250)
def plak(c,m,x,y,kl,a,sch=.7):
    H,W=c.shape[:2];h,w=m.shape;x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h);q=m[y0-y:y1-y,x0-x:x1-x][...,None]*a;s=np.clip(nd.gaussian_filter(m,9)*1.5,0,1)[y0-y:y1-y,x0-x:x1-x][...,None]*a*sch;r=c[y0:y1,x0:x1]*(1-s);c[y0:y1,x0:x1]=r*(1-q)+np.array(kl,np.float32)*q
L=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
for f in range(k,TOT,n):
    p='opening2/%05d.jpg'%f
    if os.path.exists(p): continue
    if f<240-OV: c=L(('woord/wb/%05d.jpg' if f<116 else 'woord/whd/%05d.jpg')%f).copy()
    elif f>=240: c=L('baai/zhd/%05d.jpg'%(f-240+OV)).copy()
    else: u=ss(f,240-OV-1,240);c=np.sqrt(L('woord/whd/%05d.jpg'%f)**2*(1-u)+L('baai/zhd/%05d.jpg'%(f-240+OV))**2*u)
    t=f/24;H,W=c.shape[:2]
    for i,(m,a,b) in enumerate(CM):
        q=ss(t,a,a+.5)*(1-ss(t,b-.4,b))
        if q>0 and i==0: plak(c,m,W-m.shape[1]+10,H-66,(.20,.11,.05),q*.95,0)
        if q>0 and i==1: plak(c,m,W-m.shape[1]+10,H-66,(1.,.98,.92),q*.95,.75)
    q=ss(t,13.0,13.7)*(1-ss(t,18.0,18.5))
    if q>0: plak(c,J,58,10,(1.,.985,.94),q*.97,.38)
    Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(p,quality=95)

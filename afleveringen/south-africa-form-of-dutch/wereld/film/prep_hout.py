# echt ogend hout: jaarringen, vezels, poriën. tegelt aan alle kanten. tex/hout.jpg (kleur, neutraal) en tex/houtb.jpg (reliëf)
import numpy as np
from PIL import Image
H,W=1024,2048;r=np.random.default_rng(11);fy=np.fft.fftfreq(H)[:,None];fx=np.fft.fftfreq(W)[None]
def ruis(lx,ly,m=1.):      # periodieke ruis met lengte lx langs en ly dwars op de nerf (in punten)
    k=np.exp(-((fx*lx)**2+(fy*ly)**2)*m*3.2);z=np.fft.ifft2(np.fft.fft2(r.standard_normal((H,W)))*k).real;return z/z.std()
y,x=np.mgrid[0:H,0:W].astype(float)
w1=ruis(900,150)*.55+ruis(420,60)*.18+ruis(1500,420)*.7;fase=y/H*17+w1*1.15                        # 17 ringen, golvend
saw=fase%1.;ring=np.where(saw<.78,(saw/.78)**2.4,1-(saw-.78)/.22);ring=np.clip(ring,0,1)
vez=ruis(170,1.5)*.55+ruis(60,1.0)*.45;por=ruis(46,1.15);por=np.clip((por-1.55)/1.1,0,1)*(.35+.65*np.clip(1-ring*1.3,0,1));vlek=ruis(700,260)
kn=np.zeros((H,W))
for cx,cy,R in((430,300,17),(1490,770,13)):
    dx=(x-cx+W/2)%W-W/2;dy=(y-cy+H/2)%H-H/2;d=np.sqrt((dx/2.1)**2+dy**2);kn=np.maximum(kn,np.exp(-(d/R)**2));ring=ring*(1-np.exp(-(d/(R*2.6))**2))+np.exp(-(d/(R*2.6))**2)*(.5+.5*np.sin(d*.62+w1))
L=.80-.20*ring+.045*vez-.30*por+.040*vlek-.46*kn;L=np.clip(L,.12,1.05)
k=np.stack([L,L*(.965-.035*ring-.03*kn),L*(.915-.085*ring-.05*kn)],2);Image.fromarray((np.clip(k,0,1)*255).astype(np.uint8)).save('tex/hout.jpg',quality=92)
b=.62-.10*ring+.10*vez-.55*por-.2*kn;Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).save('tex/houtb.jpg',quality=92);print(L.mean(),L.std())

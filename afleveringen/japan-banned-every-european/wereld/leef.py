# Laat een echt schilderij leven: golvend water, drijvende schepen, wolkenschaduw, langzame camera.
# Gebruik: python leef.py uit.mp4 <seconden> <eerste beeld> <laatste beeld>   (bronbeeld en uitsnede staan bovenin)
import numpy as np, subprocess, sys
from PIL import Image
from scipy import ndimage as ndi
LW,LH=1440,810; SW,SH=2000,1125; K=SW/LW; OW,OH=1280,720; FPS=24; DUR=float(sys.argv[2]); N=int(FPS*DUR)
F0=int(sys.argv[3]); F1=int(sys.argv[4])
im=Image.open('baai_4000.jpg').convert('RGB'); x0,x1,y0=190,3810,475; h=int((x1-x0)*9/16)
cr=im.crop((x0,y0,x1,y0+h))
O=np.asarray(cr.resize((SW,SH),Image.LANCZOS)).astype(np.float32)
L=np.asarray(cr.resize((LW,LH),Image.LANCZOS)).astype(np.float32)
r,g,b=L[...,0],L[...,1],L[...,2]
m=(b-r>8)&(b>=g-6)&(b>95)&(b<215)&(g-r<28); m[:int(LH*0.10),:]=False
m=ndi.binary_opening(m,iterations=1); m=ndi.binary_closing(m,iterations=3)
lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); m=(lab==np.argmax(sz)+1)
water=ndi.binary_fill_holes(ndi.binary_closing(m,iterations=3))
medL=np.stack([ndi.median_filter(L[...,c],size=45) for c in range(3)],-1)
dev=np.abs(L-np.stack([ndi.median_filter(L[...,c],size=23) for c in range(3)],-1)).max(-1)
obj=ndi.binary_opening(dev>36,iterations=1)&ndi.binary_erosion(water,iterations=5)
obj=ndi.binary_dilation(obj,iterations=2)
def up(a,mode=Image.BILINEAR): return np.asarray(Image.fromarray(a).resize((SW,SH),mode))
med=np.stack([up(medL[...,c]) for c in range(3)],-1)
soft=np.clip(ndi.gaussian_filter(obj.astype(np.float32),2.0)*2.2,0,1); soft=up(soft)[...,None]
BG=O*(1-soft)+med*soft
W=up(ndi.gaussian_filter(ndi.binary_erosion(water,iterations=3).astype(np.float32),4))
labL,n=ndi.label(ndi.binary_dilation(obj,iterations=3)); sl=ndi.find_objects(labL); ships=[]
rng=np.random.default_rng(7)
for i,s in enumerate(sl):
    area=(labL[s]==i+1).sum()
    if area<25: continue
    ys,xs=s; pad=6
    a0=max(0,ys.start-pad); a1=min(LH,ys.stop+pad); b0=max(0,xs.start-pad); b1=min(LW,xs.stop+pad)
    al=np.clip(ndi.gaussian_filter((labL[a0:a1,b0:b1]==i+1).astype(np.float32),1.2)*1.6,0,1)
    Y0=int(a0*K); Y1=int(a1*K); X0=int(b0*K); X1=int(b1*K)
    al=np.asarray(Image.fromarray(al).resize((X1-X0,Y1-Y0),Image.BILINEAR))
    big=area>1500
    vx=(-26.0 if big else rng.uniform(-9,9)); vy=(2.0 if big else rng.uniform(-2,2))
    ships.append((Y0,X0,O[Y0:Y1,X0:X1].copy(),al,vx*K,vy*K,rng.uniform(0,6.28),0.9 if big else rng.uniform(0.6,1.4)))
print('schepen',len(ships),flush=True)
yy,xx=np.mgrid[0:SH,0:SW].astype(np.float32); persp=0.30+0.70*(yy/SH)
oy,ox=np.mgrid[0:OH,0:OW].astype(np.float32)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
def ease(u): return u*u*(3-2*u)
for f in range(F0,F1):
    t=f/FPS; A=4.2*K
    X=xx/K; Y=yy/K
    dx=A*persp*(np.sin(2*np.pi*(X/95+Y/160-t/2.6))+0.6*np.sin(2*np.pi*(X/41-Y/67+t/1.7)))
    dy=A*0.7*persp*(np.sin(2*np.pi*(Y/38-t/2.1)+X*0.021)+0.5*np.sin(2*np.pi*(Y/17+X/120-t/1.3)))
    cx=xx+dx*W; cy=yy+dy*W
    F=np.stack([ndi.map_coordinates(BG[...,c],[cy,cx],order=1,mode='nearest') for c in range(3)],-1)
    # glinstering
    gl=np.sin(2*np.pi*(X/23+Y/9-t/0.9))*np.sin(2*np.pi*(X/61-Y/31+t/1.9))
    F*= (1+0.075*W*persp*np.clip(gl,0,1))[...,None]
    # schepen
    for (sy,sx,patch,a,vx,vy,ph,bobsp) in ships:
        ddx=vx*t/7.0; ddy=vy*t/7.0+1.3*K*np.sin(2*np.pi*t/2.4*bobsp+ph)
        ix=int(np.floor(ddx)); iy=int(np.floor(ddy)); fx=ddx-ix; fy=ddy-iy
        p=ndi.shift(patch,(fy,fx,0),order=1,mode='nearest'); al=ndi.shift(a,(fy,fx),order=1,mode='constant')
        Y0=sy+iy; X0=sx+ix; hh,ww=al.shape
        if Y0<0 or X0<0 or Y0+hh>SH or X0+ww>SW: continue
        reg=F[Y0:Y0+hh,X0:X0+ww]; reg[:]=reg*(1-al[...,None])+p*al[...,None]
    # wolkenschaduw
    sh=np.exp(-(((X-(-300+t/DUR*2100))/420)**2+((Y-LH*0.62)/300)**2))
    F*=(1-0.16*sh)[...,None]
    # camera: langzaam naar het eiland toe
    u=ease(f/(N-1)); z=1.0+0.50*u
    fxc=SW*(0.50-0.13*u)+3*np.sin(t*0.9); fyc=SH*(0.50-0.03*u)+2*np.sin(t*0.7+1)
    sxm=fxc+(ox-OW/2)*(SW/OW)/z; sym=fyc+(oy-OH/2)*(SH/OH)/z
    out=np.stack([ndi.map_coordinates(F[...,c],[sym,sxm],order=1,mode='nearest') for c in range(3)],-1)
    ff.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes())
    
ff.stdin.close(); ff.wait(); print('KLAAR',flush=True)

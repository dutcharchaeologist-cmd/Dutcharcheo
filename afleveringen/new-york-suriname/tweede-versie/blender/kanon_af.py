# kanon_af.py : afwerking van het kanonshot (8M): zelfde kleur als de andere Blender-beelden, het tekstlabel bij het papier, spoor korrel
import cv2,json,os,re,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from kleuring import kleur
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../');B=D+'blender/';J=json.load(open(B+'k8m/cam.json'));W,H=J['W'],J['H']
mond=np.array(list(map(float,re.search(r'mond <Vector \(([^)]*)\)',open(B+'uit/kr.log',errors='ignore').read()).group(1).split(','))))
T0=498.95;DUUR=.55                       # het label komt op bij "In the muzzle of his cannon"
F1=ImageFont.truetype(D+'film/fell.ttf',84);F2=ImageFont.truetype(D+'film/fell-i.ttf',56)
def scherm(fr,P):
    c=J['cam'][str(fr)];R=np.array(c['m']).reshape(4,4);p=(P-R[:3,3])@R[:3,:3];z=-p[2];return p[0]/z*c['f']+W/2,-p[1]/z*c['f']+H/2
def label(fr):
    """doorzichtige laag met lijntje en tekst; None zolang het label er nog niet is"""
    a=(fr/24.-T0)/DUUR
    if a<=0:return None
    a=min(1.,a);a=a*a*(3-2*a);x0,y0=scherm(fr,mond+np.array([0,-.075,.034]));kx,ky=x0+96,y0-150;tx,ty=kx+24,ky-62
    L=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(L);k=(240,228,196,255);u=min(1.,a*1.6);ex,ey=x0+(kx-x0)*u,y0+(ky-y0)*u
    g.line([(x0,y0),(ex,ey)],fill=k,width=3);g.ellipse([x0-6,y0-6,x0+6,y0+6],fill=k)
    if u>=1:g.line([(kx,ky),(kx+18,ky)],fill=k,width=3)
    T=Image.new('RGBA',(W,H),(0,0,0,0));t=ImageDraw.Draw(T);t.text((tx,ty),'The commission',font=F1,fill=(246,236,210,255));t.text((tx+3,ty+100),'rolled up in the muzzle',font=F2,fill=(230,216,182,255))
    ta=max(0.,min(1.,(a-.25)/.75));T.putalpha(T.getchannel('A').point(lambda v:int(v*ta)));L=Image.alpha_composite(L,T)
    S=Image.new('RGBA',(W,H),(0,0,0,0));S.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.9))));S=Image.alpha_composite(S,Image.new('RGBA',(W,H),(0,0,0,0)))
    uit=Image.alpha_composite(Image.merge('RGBA',(*Image.new('RGB',(W,H),(0,0,0)).split(),S.getchannel('A').point(lambda v:int(v*.82)))),L)
    if a<1:uit.putalpha(uit.getchannel('A').point(lambda v:int(v*a)))
    return uit
def af(fr,o,U):
    """o: beeld 0..1 BGR; schrijft het afgewerkte filmbeeld"""
    i=kleur((o*65535+.5).astype(np.uint16),korrel=0);L=label(fr)
    if L is not None:
        l=np.asarray(L).astype(np.float32)/255.;i=(i.astype(np.float32)*(1-l[...,3:])+l[...,2::-1]*255.*l[...,3:])
    i=i.astype(np.float32);r=np.random.default_rng(fr);n=cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),.7)*1.6;i=i+n[...,None]*1.5*(1.1-.6*i.mean(2,keepdims=True)/255.)
    cv2.imwrite(U+'%05d.jpg'%fr,np.clip(i,0,255).astype(np.uint8),[1,96])
if __name__=='__main__':
    import sys;fr=int(sys.argv[1]);af(fr,cv2.imread(B+'k8m/k%05d.png'%min(J['sleutels'],key=lambda s:abs(s-fr)),-1)[...,:3].astype(np.float32)/65535.,sys.argv[2])

# prep_globe.py : oude wereldbol. kusten uit Natural Earth (publiek domein, via npm world-atlas land-50m / land-110m), zelf getekend in inkt en waterverf
#   tex/bolk.jpg = hele bol 2048x1024 ; tex/bolg.jpg = lengte -30..75, breedte -50..60 op 38 punten per graad
import json,os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
D=os.path.dirname(os.path.abspath(__file__))+'/'
def lees(f):
    J=json.load(open(D+'../npm_wa/package/'+f));sc,tr=J['transform']['scale'],J['transform']['translate'];A=[np.cumsum(np.array(a,float),0)*np.array(sc)+np.array(tr) for a in J['arcs']]
    ring=lambda r:np.concatenate([(A[i] if i>=0 else A[~i][::-1])[(0 if k==0 else 1):] for k,i in enumerate(r)])
    return [[ring(r) for r in pol] for g in J['objects']['land']['geometries'] for pol in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]
def teken(f,uit,lo0,lo1,la0,la1,ppd,plus,k=1.):
    W,H=int((lo1-lo0)*ppd),int((la1-la0)*ppd);q=2 if ppd<20 else 1;K=lambda r:[((x-lo0)*ppd*q,(la1-y)*ppd*q) for x,y in r];m=Image.new('L',(W*q,H*q),0);d=ImageDraw.Draw(m)
    for pol in lees(f):
        if np.abs(np.diff(pol[0][:,0])).max()>180 and len(pol[0])<400:continue
        d.polygon(K(pol[0]),fill=255)
        for g in pol[1:]:d.polygon(K(g),fill=0)
    m=np.asarray(m.resize((W,H),Image.LANCZOS)).astype(np.float32)/255;m=nd.gaussian_filter(m,.7);rg=np.random.default_rng(4)
    def n(s):
        z=max(1,int(s/3));a=rg.standard_normal((H//z+2,W//z+2)).astype(np.float32);a=nd.gaussian_filter(a,s/z,mode='wrap');a=(a-a.min())/(a.max()-a.min());return np.asarray(Image.fromarray(a).resize((W,H),Image.BICUBIC)) if z>1 else a[:H,:W]
    v=n(60*k)*.6+n(18*k)*.4;af=np.minimum(nd.distance_transform_edt(m<.5),200*k)/k;binn=np.minimum(nd.distance_transform_edt(m>=.5),200*k)/k
    c=np.zeros((H,W,3),np.float32);c[:]=(150,163,150);c+=((v-.5)*34)[...,None];c*=(1-.20*np.exp(-af/14))[...,None]
    for r in (7,14,22,31):c*=(1-.13*np.exp(-((af-r)/1.3)**2)*np.exp(-r/40))[...,None]
    L=np.zeros_like(c);L[:]=(206,184,140);L+=((n(40*k)-.5)*46)[...,None]*np.array([1,.9,.6]);L*=(1-.26*np.exp(-binn/9))[...,None];c=c*(1-m[...,None])+L*m[...,None]
    c*=(1-.72*np.exp(-((m-.5)/.30)**2))[...,None];c*=(.93+.14*n(1.2))[...,None];im=Image.fromarray(c.clip(0,255).astype(np.uint8));dr=ImageDraw.Draw(im,'RGBA')
    for lo in range(-180,180,15):x=(lo-lo0)*ppd;dr.line([(x,0),(x,H)],fill=(70,50,30,80),width=max(1,int(k*1.2)))
    for la in range(-75,90,15):y=(la1-la)*ppd;dr.line([(0,y),(W,y)],fill=(70,50,30,80 if la else 170),width=max(1,int(k*(1.2 if la else 2.2))))
    F=lambda s,i=1:ImageFont.truetype(D+('tex/fell-i.ttf' if i else 'tex/fell.ttf'),s)
    for s,lo,la,g,i,sp in plus:
        f_=F(int(g*ppd),i);sp*=ppd;w=sum(f_.getlength(z)+sp for z in s)-sp;x=(lo-lo0)*ppd-w/2;y=(la1-la)*ppd-g*ppd*.6
        for z in s:dr.text((x,y),z,font=f_,fill=(52,30,16,215));x+=f_.getlength(z)+sp
    im.save(D+'tex/'+uit,quality=93);print(uit,im.size);return im
N=[('AFRICA',19,8,7.6,0,4.0),('Atlantic Ocean',-17,-22,3.6,1,.2),('Indian Ocean',62,-22,3.8,1,.2),('EUROPE',17,51,3.9,0,1.2),('Mediterranean Sea',18,34.6,1.7,1,.05)]
if sys.argv[1]=='k':teken('land-110m.json','bolk.jpg',-180,180,-90,90,2048/360,[],.5)
else:im=teken('land-50m.json','bolg.jpg',-30,75,-50,60,38,N,3.2);im.resize((im.size[0]//4,im.size[1]//4)).save(D+'zoom.jpg',quality=88)

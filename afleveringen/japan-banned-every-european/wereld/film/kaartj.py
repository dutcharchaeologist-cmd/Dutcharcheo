"""Nieuwe wereld: oude zeekaart (Janssonius, ca. 1658) in sepia, met Japan in zijn echte vorm en gemeten hoogtes.
python kaartj.py  ->  tex/kaart.jpg, tex/hoogte.png, tex/azie.jpg (sepia)"""
import os,io,math,json,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/482401277063/scratchpad/japan/';TD=B+'tiles8/';Z=8
S=175.;C=.814;X0,Y0,L0,B0=1300.,3770.,129.87,32.75        # Nagasaki ligt op (1300,3770)
px=lambda lon,lat:(X0+(lon-L0)*C*S,Y0-(lat-B0)*S)
RG=[1040,3100,2180,4130]
def tegel(t):
    p=TD+'%d_%d.png'%t
    if not os.path.exists(p):
        q=urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png',headers={'User-Agent':'map-renderer'})
        open(p,'wb').write(urllib.request.urlopen(q,timeout=60).read())
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def hoogte():
    xs=np.arange(RG[0],RG[1]);ys=np.arange(RG[2],RG[3]);lon=L0+(xs-X0)/(C*S);lat=B0-(ys-Y0)/S;n=2**Z
    mx=(lon+180)/360*n;my=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n
    tx0,tx1,ty0,ty1=int(mx.min()),int(mx.max()),int(my.min()),int(my.max());T=[(x,y) for x in range(tx0,tx1+1) for y in range(ty0,ty1+1)]
    with ThreadPoolExecutor(8) as ex:R=list(ex.map(tegel,T))
    M=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256),np.float32)
    for (x,y),a in zip(T,R):M[(y-ty0)*256:(y-ty0+1)*256,(x-tx0)*256:(x-tx0+1)*256]=a
    yy,xx=np.meshgrid((my-ty0)*256-.5,(mx-tx0)*256-.5,indexing='ij');h=nd.map_coordinates(M,[yy,xx],order=1,mode='nearest')
    LON,LAT=np.meshgrid(lon,lat);return h,LON,LAT
def sepia(g):
    g=np.clip((g-.10)/(.90-.10),0,1)[...,None];ink=np.array([.17,.115,.07],np.float32);pap=np.array([.95,.905,.80],np.float32);return ink+(pap-ink)*g
POLY=[(1330,2980),(1380,2880),(1280,2860),(1280,2780),(1460,2770),(1620,2790),(1900,2700),(2030,2680),(2100,2620),(2260,2620),(2320,2700),(2440,2690),(2600,2690),(2610,2880),(2740,2760),(2750,2460),(2800,2420),(3340,2420),(3340,3420),(3130,3420),(3120,3960),(2680,3960),(2680,3470),(2440,3640),(2060,3720),(1800,3720),(1790,4135),(1140,4135),(1140,3950),(990,3860),(970,3600),(1020,3210),(1140,3020),(1240,3040)]

def kompas(g,pm):
    """de kompaslijnen van de zeekaart terugvinden en door het nieuwe vlak heen trekken"""
    H,W=g.shape;gb=nd.gaussian_filter(g,1.);ok=(~nd.binary_dilation(pm,iterations=30)).astype(np.float32);ok[:330]=0;ok[4140:]=0;ok[:,:330]=0;ok[:,4880:]=0
    r=np.arange(90,3600,3.,dtype=np.float32)
    def meet(cx,cy,rot,n=32):
        th=np.radians(np.arange(n)*360./n+rot)[:,None];sx,sy=np.sin(th),-np.cos(th);x=cx+sx*r;y=cy+sy*r
        v=nd.map_coordinates(ok,[y,x],order=0,mode='constant')
        c=(nd.map_coordinates(gb,[y-sx*5,x+sy*5],order=1,mode='nearest')+nd.map_coordinates(gb,[y+sx*5,x-sy*5],order=1,mode='nearest'))/2-nd.map_coordinates(gb,[y,x],order=1,mode='nearest')
        nn=v.sum(1);return (c*v).sum(1)/np.maximum(nn,1),nn
    def score(cx,cy,rot):
        c,n=meet(cx,cy,rot);return float(np.clip(c,0,None)[n>60].sum())
    def fit(cx,cy,rot,st=(8,3,1)):
        for d in st:
            best=max(((score(cx+i*d,cy+j*d,rot),cx+i*d,cy+j*d) for i in range(-2,3) for j in range(-2,3)));cx,cy=best[1],best[2]
        return cx,cy,best[0]
    c0=fit(2570.,2320.,0.);rot=max(((score(c0[0],c0[1],q),q) for q in np.arange(-1.,1.01,.1)))[1];c0=fit(c0[0],c0[1],rot,(2,1));print('roos',c0,'draai',round(rot,2))
    C=[(c0[0],c0[1])];R0=1880.
    k1=fit(c0[0]+R0*np.sin(np.radians(225+rot)),c0[1]-R0*np.cos(np.radians(225+rot)),rot);R=float(np.hypot(k1[0]-c0[0],k1[1]-c0[1]));print('ring',round(R,1))
    for k in range(16):
        a=np.radians(k*22.5+rot);x,y=c0[0]+R*np.sin(a),c0[1]-R*np.cos(a)
        if -300<x<W+300 and -300<y<H+300:
            f=fit(x,y,rot,(4,2,1));C.append((f[0],f[1])) if f[2]>.25 else C.append((x,y))
        else:C.append((x,y))
    L=Image.new('L',(W,H),0);dr=ImageDraw.Draw(L);n=0
    for cx,cy in C:
        c,nn=meet(cx,cy,rot)
        for i in range(32):
            if nn[i]>60 and c[i]>.022:
                a=np.radians(i*11.25+rot);op=int(np.clip(c[i]*3.6,.14,.72)*255);dr.line([(cx+np.sin(a)*40,cy-np.cos(a)*40),(cx+np.sin(a)*5200,cy-np.cos(a)*5200)],fill=op,width=2);n+=1
    print('lijnen',n);return nd.gaussian_filter(np.asarray(L).astype(np.float32)/255,.7)
def maak():
    im=Image.open(B+'beeld/NG-501-86.jpg').convert('RGB');W,H=im.size;g=np.asarray(im.convert('L')).astype(np.float32)/255
    h,LON,LAT=hoogte();land=h>1.
    land&=~((LON<129.65)&(LAT>34.75))&~((LON<131.5)&(LAT>36.9))&~(LAT>41.6)&~((LAT>41.33)&(LON<140.75))
    sm=nd.gaussian_filter(land.astype(np.float32),1.3);land=sm>.5;lab,n=nd.label(land);sz=nd.sum(land,lab,range(1,n+1));land=np.isin(lab,1+np.flatnonzero(sz>=45));sm=nd.gaussian_filter(land.astype(np.float32),1.2)
    hl=np.where(land,np.maximum(h,0),0);print('land',land.mean().round(3),'max',hl.max())
    # masker van het gebied dat opnieuw getekend wordt
    pm=Image.new('L',(W,H),0);ImageDraw.Draw(pm).polygon(POLY,fill=255);pm=np.asarray(pm)>0
    pm[RG[2]:RG[3],RG[0]:RG[1]]|=nd.binary_dilation(land,iterations=46)
    M=np.clip(nd.gaussian_filter(nd.binary_erosion(pm,iterations=8).astype(np.float32),24),0,1)
    y0,y1,x0,x1=RG[2]-140,RG[3]+60,RG[0]-140,RG[1]+300;Mc=M[y0:y1,x0:x1];gc=g[y0:y1,x0:x1]
    # papier zonder inkt
    k=8;sm8=np.asarray(Image.fromarray((gc*255).astype(np.uint8)).resize((gc.shape[1]//k,gc.shape[0]//k),Image.BOX)).astype(np.float32)/255
    bg=nd.gaussian_filter(nd.grey_dilation(sm8,size=9),6);bg=np.asarray(Image.fromarray((bg*255).astype(np.uint8)).resize(gc.shape[::-1],Image.BICUBIC)).astype(np.float32)/255
    r=np.random.default_rng(3);bg=bg+nd.gaussian_filter(r.standard_normal(gc.shape).astype(np.float32),1.4)*.012+nd.gaussian_filter(r.standard_normal(gc.shape).astype(np.float32),9)*.02
    KL=kompas(g,pm)[y0:y1,x0:x1];new=bg*(1-KL);oy,ox=RG[2]-y0,RG[0]-x0;hh,ww=land.shape;sub=new[oy:oy+hh,ox:ox+ww]
    # zee-arcering langs de kust
    d=nd.distance_transform_edt(~land);yy,xx=np.mgrid[0:hh,0:ww].astype(np.float32);wob=nd.gaussian_filter(r.standard_normal((hh,ww)).astype(np.float32),(3,22))*9
    lijn=np.clip((np.cos((yy+wob)*2*np.pi/6.2)-.45)/.55,0,1);st=np.clip(1-d/40,0,1)**1.25*(~land)*(.75+.5*nd.gaussian_filter(r.standard_normal((hh,ww)).astype(np.float32),(1,14))*2.2)
    sub*=1-np.clip(lijn*st,0,1)*.62
    # land: licht getint, schaduw van de bergen als arcering
    gy,gx=np.gradient(nd.gaussian_filter(hl,1.6));sh=np.clip((gx-gy)/260.,-1,1);don=np.clip(sh,0,1)**.8;li=np.clip(-sh,0,1)
    arc=np.clip((np.cos((xx+yy)*2*np.pi/5.)-.2)/.8,0,1);sub*=np.where(land,1-.30*don*(.45+.55*arc)-.05,1);sub+=np.where(land,KL[oy:oy+hh,ox:ox+ww]*bg[oy:oy+hh,ox:ox+ww]*.55,0);sub+=np.where(land,.03*li,0)
    sub*=1-.86*np.exp(-((sm-.5)/.2)**2)
    new[oy:oy+hh,ox:ox+ww]=sub
    # namen in de spelling van de kaart zelf
    F='/tmp/claude-0/s/482401277063/scratchpad/japan/werk/verf/EBGaramond-Italic.ttf';t=Image.new('L',new.shape[::-1],0);dr=ImageDraw.Draw(t)
    def P(lon,lat):x,y=px(lon,lat);return x-x0,y-y0
    for s,lo,la in zip('IAPONIA',[132.55,134.2,136.5,137.75,138.85,139.9,140.7],[34.82,35.12,35.55,36.3,37.1,38.45,39.85]):
        x,y=P(lo,la);dr.text((x,y),s,font=ImageFont.truetype(F,84),fill=150,anchor='mm')
    for s,lo,la,dx,dy,an in [('Iedo',139.75,35.68,14,-6,'lm'),('Meaco',135.77,35.01,0,-22,'mb'),('Osacky',135.50,34.69,-4,24,'mt'),('Nangesaky',129.87,32.75,-16,4,'rm'),('Firando',129.55,33.37,-16,-2,'rm')]:
        x,y=P(lo,la);dr.ellipse((x-5,y-5,x+5,y+5),fill=255);dr.text((x+dx,y+dy),s,font=ImageFont.truetype(F,34),fill=235,anchor=an)
    t=np.asarray(t).astype(np.float32)/255;new=new*(1-.9*t)
    gc[:]=gc*(1-Mc)+new*Mc
    out=sepia(g);Image.fromarray((np.clip(out,0,1)*255+.5).astype(np.uint8)).save('tex/kaart.jpg',quality=93);print('kaart',W,H)
    # hoogtebeeld: rood = hoogte, groen = land
    TW=2048;TH=round(TW*hh/ww);rz=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((TW,TH),Image.BILINEAR))
    R=np.clip(rz(nd.gaussian_filter(hl,1.2))/2600.,0,1)**.8;G=np.clip(nd.gaussian_filter(rz(land.astype(np.float32)),1.3),0,1)
    Image.fromarray(np.stack([R*255,G*255,np.zeros_like(R)],-1).astype(np.uint8)).save('tex/hoogte.png');json.dump(dict(RG=RG,tex=[TW,TH],S=S,C=C,X0=X0,Y0=Y0,L0=L0,B0=B0),open('tex/hoogte.json','w'));print('hoogte',TW,TH)
def azie():
    if not os.path.exists('tex/azie_kleur.jpg'):os.rename('tex/azie.jpg','tex/azie_kleur.jpg')
    g=np.asarray(Image.open('tex/azie_kleur.jpg').convert('L')).astype(np.float32)/255;Image.fromarray((np.clip(sepia(g),0,1)*255+.5).astype(np.uint8)).save('tex/azie.jpg',quality=92)
if __name__=='__main__':
    if not os.path.exists('tex/kaart_reland.jpg'):os.rename('tex/kaart.jpg','tex/kaart_reland.jpg')
    maak();azie()

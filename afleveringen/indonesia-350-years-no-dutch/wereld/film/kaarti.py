"""Wereld voor de Indonesie-film: zeekaart van Blaeu (1635) in sepia, met de archipel in zijn echte vorm en gemeten hoogtes.
python kaarti.py  ->  tex/kaart.jpg (hele kaart), tex/regio.jpg + tex/regio_m.png (archipel, fijner), tex/hoogte.png, tex/hoogte.json"""
import os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/482401277063/scratchpad/indonesie/';TD=B+'tiles8/';Z=8
K=4930/1600.;F=2.5;SN=19.5*K;XJ=655*K;LJ=105.2;YE=900*K      # kaartpunten: Java-west op x=655, evenaar op y=900 (maat 1600)
RG=[round(425*K),4518,round(745*K),round(1115*K)]                # x0,x1,y0,y1 in kaartpunten; x1 = binnenrand van de kaart
k=lambda p:[(x*K,y*K) for x,y in p]
POLY=k([(432,770),(560,770),(585,800),(600,840),(622,878),(634,906),(722,906),(722,760),(905,758),(940,792),(948,838),(1000,860),(1062,856),(1130,846),(1142,903),(1470,903),(1470,1086),(1066,1086),(1066,1111),(985,1111),(985,1086),(602,1086),(602,1030),(578,1000),(520,950),(452,905),(432,850)])
F2='tex/EBGaramond-Italic.ttf'
def hoogte(lon,lat):
    n=2**Z;mx=(lon+180)/360*n;my=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n
    tx0,tx1,ty0,ty1=int(mx.min()),int(mx.max()),int(my.min()),int(my.max())
    M=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256),np.float32)
    for x in range(tx0,tx1+1):
        for y in range(ty0,ty1+1):
            a=np.asarray(Image.open(TD+'%d_%d.png'%(x,y)).convert('RGB')).astype(np.float32);M[(y-ty0)*256:(y-ty0+1)*256,(x-tx0)*256:(x-tx0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    yy,xx=np.meshgrid((my-ty0)*256-.5,(mx-tx0)*256-.5,indexing='ij');return nd.map_coordinates(M,[yy,xx],order=1,mode='nearest')
def sepia(g):
    g=np.clip((g-.10)/(.90-.10),0,1)[...,None];ink=np.array([.17,.115,.07],np.float32);pap=np.array([.95,.905,.80],np.float32);return ink+(pap-ink)*g
def kompas(g,pm):
    """de kompaslijnen van de zeekaart terugvinden; geeft lijnen als (cx,cy,hoek,sterkte) in kaartpunten"""
    H,W=g.shape;gb=nd.gaussian_filter(g,1.);ok=(~nd.binary_dilation(pm,iterations=30)).astype(np.float32);ok[:700]=0;ok[3990:]=0;ok[:,:400]=0;ok[:,4500:]=0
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
    c0=fit(810*K,765*K,0.,(16,8,3,1));rot=max(((score(c0[0],c0[1],q),q) for q in np.arange(-1.,1.01,.1)))[1];c0=fit(c0[0],c0[1],rot,(2,1));print('roos',[round(v/K,1) for v in c0[:2]],'draai',round(rot,2))
    C=[(c0[0],c0[1])];R0=530*K
    k1=fit(c0[0]+R0*np.sin(np.radians(90+rot)),c0[1]-R0*np.cos(np.radians(90+rot)),rot,(16,8,3,1));R=float(np.hypot(k1[0]-c0[0],k1[1]-c0[1]));print('ring',round(R/K,1))
    for j in range(16):
        a=np.radians(j*22.5+rot);x,y=c0[0]+R*np.sin(a),c0[1]-R*np.cos(a)
        if -300<x<W+300 and -300<y<H+300:
            f=fit(x,y,rot,(4,2,1));C.append((f[0],f[1])) if f[2]>.25 else C.append((x,y))
        else:C.append((x,y))
    L=[]
    for cx,cy in C:
        c,nn=meet(cx,cy,rot)
        for i in range(32):
            if nn[i]>60 and c[i]>.022:L.append((cx,cy,np.radians(i*11.25+rot),float(np.clip(c[i]*5.,.34,.62))))
    print('lijnen',len(L));return L
def lijnen(L,w,h,ox,oy,s,dik):
    im=Image.new('L',(w,h),0);dr=ImageDraw.Draw(im)
    for cx,cy,a,op in L:
        dr.line([((cx+np.sin(a)*40-ox)*s,(cy-np.cos(a)*40-oy)*s),((cx+np.sin(a)*5200-ox)*s,(cy-np.cos(a)*5200-oy)*s)],fill=int(op*255),width=dik)
    return nd.gaussian_filter(np.asarray(im).astype(np.float32)/255,.7*dik/2)
def maak():
    im=Image.open('tex/blaeu_kleur.jpg').convert('RGB');W,H=im.size;g=np.asarray(im.convert('L')).astype(np.float32)/255
    x0,x1,y0,y1=RG;W2=round((x1-x0)*F);H2=round((y1-y0)*F);xn=x0+(np.arange(W2)+.5)/F;yn=y0+(np.arange(H2)+.5)/F
    lon=LJ+(xn-XJ)/SN;lat=(YE-yn)/SN;print('regio',W2,H2,'lengte',lon[0].round(2),lon[-1].round(2),'breedte',lat[0].round(2),lat[-1].round(2))
    h=hoogte(lon,lat);LON,LAT=np.meshgrid(lon.astype(np.float32),lat.astype(np.float32));land=h>1.
    land&=~((LAT>1.0+(103.3-LON)*.9375)&(LON>98.5)&(LON<105))&~((LON>103.2)&(LON<106.5)&(LAT>-.35))&~((LON>=105)&(LON<108.6)&(LAT>.5))&~(LAT>7.3)
    land&=~((LON>119.4)&(LAT>4.6))&~((LON>124.)&(LAT>3.))&~((LAT<-10.05)&(LON>128.5))&~((LON<94.5)&(LAT>6.5))&~((LON>146.)&(LAT>-3.))
    del LON,LAT
    sm=nd.gaussian_filter(land.astype(np.float32),1.3);land=sm>.5;lab,n=nd.label(land);sz=nd.sum(land,lab,range(1,n+1));land=np.isin(lab,1+np.flatnonzero(sz>=30));del lab
    sm=nd.gaussian_filter(land.astype(np.float32),1.2);hl=np.where(land,np.maximum(h,0),0).astype(np.float32);del h;print('land',land.mean().round(3),'max',hl.max())
    # masker van het gebied dat opnieuw getekend wordt
    pmn=Image.new('L',(W,H),0);ImageDraw.Draw(pmn).polygon(POLY,fill=255);pm=np.asarray(pmn)>0
    L=kompas(g,pm)
    d=nd.distance_transform_edt(~land).astype(np.float32)
    pmh=np.asarray(pmn.crop((x0,y0,x1,y1)).resize((W2,H2),Image.BILINEAR))>127;pmh|=d<34
    M=np.clip(nd.gaussian_filter(nd.binary_erosion(pmh,iterations=8).astype(np.float32),14),0,1);del pmh
    ry=np.clip(np.minimum(np.arange(H2),H2-1-np.arange(H2))/30.,0,1)[:,None];rx=np.clip(np.arange(W2)/30.,0,1)[None,:];M*=ry*rx
    M[:,W2-40:]=np.maximum(M[:,W2-40:],(M[:,W2-41:W2-40]>.5)*ry)          # aan de oostrand loopt het land door tot de kaartrand
    gc=g[y0:y1,x0:x1];up=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((W2,H2),Image.BICUBIC)).astype(np.float32)/255
    # papier zonder inkt
    q=16;sm8=np.asarray(Image.fromarray((gc*255).astype(np.uint8)).resize((gc.shape[1]//q,gc.shape[0]//q),Image.BOX)).astype(np.float32)/255
    bg=up(nd.gaussian_filter(nd.percentile_filter(sm8,93,size=61),10));r=np.random.default_rng(3)
    bg=bg+nd.gaussian_filter(r.standard_normal((H2,W2)).astype(np.float32),1.4)*.012+nd.gaussian_filter(r.standard_normal((H2,W2)).astype(np.float32),9)*.02
    KL=lijnen(L,W2,H2,x0,y0,F,5);new=bg*(1-KL)
    # de evenaar, zoals op de kaart zelf
    ye=(YE-y0)*F;new[int(ye)-1:int(ye)+3]*=.50
    # zee-arcering langs de kust
    yy,xx=np.mgrid[0:H2,0:W2].astype(np.float32);wob=nd.gaussian_filter(r.standard_normal((H2,W2)).astype(np.float32),(3,22))*9
    lijn=np.clip((np.cos((yy+wob)*2*np.pi/6.2)-.45)/.55,0,1);del wob
    st=np.clip(1-d/40,0,1)**1.25*(~land)*(.75+.5*nd.gaussian_filter(r.standard_normal((H2,W2)).astype(np.float32),(1,14))*2.2)
    new*=1-np.clip(lijn*st,0,1)*.62;del lijn,st,d
    # land: licht getint, schaduw van de bergen als arcering
    gy,gx=np.gradient(nd.gaussian_filter(hl,1.6));sh=np.clip((gx-gy)/260.,-1,1);del gx,gy;don=np.clip(sh,0,1)**.8;li=np.clip(-sh,0,1);del sh
    arc=np.clip((np.cos((xx+yy)*2*np.pi/5.)-.2)/.8,0,1);del xx,yy
    new*=np.where(land,1-.34*don*(.45+.55*arc)-.085,1);new+=np.where(land,KL*bg*.55,0);new+=np.where(land,.03*li,0);del don,li,arc,KL
    new*=1-.86*np.exp(-((sm-.5)/.2)**2)
    # namen in de spelling van de kaart zelf
    t=Image.new('L',(W2,H2),0);dr=ImageDraw.Draw(t);P=lambda lo,la:((XJ+(lo-LJ)*SN-x0)*F,(YE-la*SN-y0)*F)
    def groot(s,a,b,sz):
        for i,c in enumerate(s):
            if c==' ':continue
            f=i/(len(s)-1);x,y=P(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f);dr.text((x,y),c,font=ImageFont.truetype(F2,sz),fill=150,anchor='mm')
    groot('SUMATRA',(97.2,3.75),(104.5,-3.75),104);groot('IAVA',(107.3,-7.05),(112.6,-7.75),60);groot('BORNEO',(111.4,.3),(116.4,1.0),118);groot('CELEBES',(119.75,-1.95),(121.75,-1.95),40);groot('NOVA GUINEA',(133.4,-2.3),(144.6,-6.4),104)
    for s,lo,la,dx,dy,an in [('Bantam',106.15,-6.03,-12,-22,'rb'),('Batavia',106.83,-6.13,8,-30,'lb'),('Achem',95.32,5.55,16,-4,'lm'),('Macassar',119.42,-5.14,-14,6,'rm'),('Amboina',128.18,-3.70,14,10,'lt'),('Banda',129.9,-4.52,14,4,'lm')]:
        x,y=P(lo,la);dr.ellipse((x-5,y-5,x+5,y+5),fill=255);dr.text((x+dx,y+dy),s,font=ImageFont.truetype(F2,32),fill=235,anchor=an)
    for s,lo,la in [('I. Timor',125.4,-10.1),('Bali',115.2,-9.05),('Gilolo',129.6,.9),('Ceram',129.5,-2.55),('Flores',121.2,-9.25),('Madura',113.5,-6.6)]:
        x,y=P(lo,la);dr.text((x,y),s,font=ImageFont.truetype(F2,30),fill=215,anchor='mm')
    new*=1-.9*np.asarray(t).astype(np.float32)/255
    reg=up(gc)*(1-M)+new*M;del new,bg
    Image.fromarray((np.clip(sepia(reg),0,1)*255+.5).astype(np.uint8)).save('tex/regio.jpg',quality=93)
    Image.fromarray((np.clip(M,0,1)*255).astype(np.uint8)).resize((W2//4,H2//4),Image.BOX).save('tex/regio_m.png');print('regio',W2,H2)
    gc[:]=np.asarray(Image.fromarray((np.clip(reg,0,1)*255).astype(np.uint8)).resize((x1-x0,y1-y0),Image.LANCZOS)).astype(np.float32)/255
    Image.fromarray((np.clip(sepia(g),0,1)*255+.5).astype(np.uint8)).save('tex/kaart.jpg',quality=93);print('kaart',W,H)
    # hoogtebeeld: rood = hoogte, groen = land
    TW=4096;TH=round(TW*H2/W2);rz=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((TW,TH),Image.BILINEAR))
    R=np.clip(rz(nd.gaussian_filter(hl,1.2))/4500.,0,1)**.8;G=np.clip(nd.gaussian_filter(rz(land.astype(np.float32)),1.0),0,1)
    Image.fromarray(np.stack([R*255,G*255,np.zeros_like(R)],-1).astype(np.uint8)).save('tex/hoogte.png')
    json.dump(dict(RG=RG,tex=[TW,TH],regio=[W2,H2],F=F,SN=SN,XJ=XJ,LJ=LJ,YE=YE,K=K),open('tex/hoogte.json','w'));print('hoogte',TW,TH)
if __name__=='__main__':maak()

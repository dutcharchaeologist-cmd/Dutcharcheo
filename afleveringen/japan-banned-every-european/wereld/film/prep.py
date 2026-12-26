# Beelden klaarzetten voor de wereld: python prep.py
import json,os,sys,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/482401277063/scratchpad/japan/beeld/';T='tex/'
def snij(src,naam,box=(0,0,1,1),mx=3000,q=92):
    im=Image.open(src if '/' in src else B+src).convert('RGB');W,H=im.size
    c=im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    if c.width>mx:c=c.resize((mx,round(mx*c.height/c.width)),Image.LANCZOS)
    c.save(T+naam+'.jpg',quality=q);print(naam,c.size,round(c.height/c.width,4));return c
def leef(src,naam,box,water,dr=36,sprites=True,mx=4096,LW=1440):
    """levend schilderij: achtergrond zonder schepen, watermasker en losse schepen"""
    im=Image.open(B+src).convert('RGB');W,H=im.size;c=im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    if c.width>mx:c=c.resize((mx,round(mx*c.height/c.width)),Image.LANCZOS)
    SW,SH=c.size;LH=round(LW*SH/SW);K=SW/LW;O=np.asarray(c).astype(np.float32);L=np.asarray(c.resize((LW,LH),Image.LANCZOS)).astype(np.float32)
    m=water(L);m=ndi.binary_opening(m,iterations=1);m=ndi.binary_closing(m,iterations=3)
    lab,n=ndi.label(m);sz=ndi.sum(m,lab,range(1,n+1));m=(lab==np.argmax(sz)+1);wat=ndi.binary_fill_holes(ndi.binary_closing(m,iterations=3))
    med=np.stack([ndi.median_filter(L[...,i],size=45) for i in range(3)],-1)
    dev=np.abs(L-np.stack([ndi.median_filter(L[...,i],size=23) for i in range(3)],-1)).max(-1)
    obj=ndi.binary_dilation(ndi.binary_opening(dev>dr,iterations=1)&ndi.binary_erosion(wat,iterations=5),iterations=2)
    up=lambda a:np.asarray(Image.fromarray(a).resize((SW,SH),Image.BILINEAR))
    info=dict(w=SW,h=SH,ships=[])
    if sprites:
        soft=up(np.clip(ndi.gaussian_filter(obj.astype(np.float32),2.0)*2.2,0,1))[...,None];BG=O*(1-soft)+np.stack([up(med[...,i]) for i in range(3)],-1)*soft
        labL,n=ndi.label(ndi.binary_dilation(obj,iterations=3));rng=np.random.default_rng(7);P=[];AW=2048;x=y=rh=0
        for i,s in enumerate(ndi.find_objects(labL)):
            ar=int((labL[s]==i+1).sum())
            if ar<25:continue
            a0=max(0,s[0].start-6);a1=min(LH,s[0].stop+6);b0=max(0,s[1].start-6);b1=min(LW,s[1].stop+6)
            al=np.clip(ndi.gaussian_filter((labL[a0:a1,b0:b1]==i+1).astype(np.float32),1.2)*1.6,0,1);Y0,Y1,X0,X1=int(a0*K),int(a1*K),int(b0*K),int(b1*K)
            al=np.asarray(Image.fromarray(al).resize((X1-X0,Y1-Y0),Image.BILINEAR));p=np.dstack([O[Y0:Y1,X0:X1],al*255]).astype(np.uint8);hh,ww=p.shape[:2]
            if x+ww+2>AW:x=0;y+=rh+2;rh=0
            big=ar>1500;P.append((p,x,y));info['ships'].append(dict(x=X0,y=Y0,w=ww,h=hh,ax=x,ay=y,vx=float(-26*K if big else rng.uniform(-9,9)*K),vy=float(2*K if big else rng.uniform(-2,2)*K),ph=float(rng.uniform(0,6.28)),bs=float(.9 if big else rng.uniform(.6,1.4)),big=int(big)));x+=ww+2;rh=max(rh,hh)
        AH=1;
        while AH<y+rh+2:AH*=2
        at=np.zeros((AH,AW,4),np.uint8)
        for p,x,y in P:at[y:y+p.shape[0],x:x+p.shape[1]]=p
        Image.fromarray(at).save(T+naam+'_s.png');info['atlas']=[AW,AH];mk=ndi.binary_erosion(wat,iterations=3)
    else:
        BG=O;mk=ndi.binary_erosion(wat,iterations=3)&~ndi.binary_dilation(obj,iterations=4)
    Image.fromarray(np.clip(BG,0,255).astype(np.uint8)).save(T+naam+'.jpg',quality=93)
    Image.fromarray((ndi.gaussian_filter(mk.astype(np.float32),4)*255).astype(np.uint8)).resize((1024,round(1024*SH/SW))).save(T+naam+'_m.png')
    json.dump(info,open(T+naam+'_s.json','w'));print(naam,SW,SH,'schepen',len(info['ships']),'water',round(float(wat.mean()),3))
if __name__=='__main__':
    wat=sys.argv[1:] or ['kaart','los','baai','eiland']
    if 'kaart' in wat:
        snij('NG-501-87.jpg','kaart',mx=5670,q=90);snij('azie1635.jpg','azie',mx=4930,q=88)
    if 'los' in wat:
        snij('RP-P-1926-688.jpg','priesters',(.205,.165,.835,.80));snij('NG-1978-110.jpg','maaltijd',(.08,.085,.925,.905));snij('/tmp/claude-0/s/482401277063/scratchpad/japan/klein/c_Siege_of_Hara_castle.jpg','hara')
        snij('RP-P-1911-629.jpg','hirado',(.11,.125,.885,.835));snij('KOG-ZG-1-11-55.jpg','plan',(.215,.075,.755,.80));snij('c_Dutch-Japanese_trading_pass_1609.jpg','pas',(.01,.02,.99,.985));snij('RP-P-1904-2411.jpg','kaempfer',(.045,.025,.935,.925))
    if 'baai' in wat:
        def w(L):
            r,g,b=L[...,0],L[...,1],L[...,2];m=(b-r>8)&(b>=g-6)&(b>95)&(b<215)&(g-r<28);m[:int(L.shape[0]*.12)]=False;return m
        leef('NG-1190.jpg','baai',(.05,.05,.95,.95),w)
    if 'eiland' in wat:
        def w2(L):
            r,g,b=L[...,0],L[...,1],L[...,2];return (b>r+4)&(b<150)&(r<110)&(np.abs(g-(r+b)/2)<22)
        leef('NG-1191.jpg','eiland',(.105,.105,.915,.87),w2,dr=30,sprites=False)

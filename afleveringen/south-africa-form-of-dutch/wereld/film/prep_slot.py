# prep_slot.py : beelden voor het slot: lucht bij avond, District Six, schilderijen, het dagboek van 1674, het woord
import numpy as np,json
from PIL import Image,ImageFilter,ImageDraw
from scipy import ndimage as nd
B='/tmp/claude-0/s/482401277063/scratchpad/kaap/bronbeeld/slot/';D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/tex/';I='/tmp/claude-0/s/482401277063/scratchpad/indonesie/beeld/'
# 1. alleen de lucht uit de avondfoto (EKS/Jaanus Ree, CC BY 2.0); onder de berg loopt de kleur door
a=np.asarray(Image.open(B+'5_tafelberg_avondrood.jpg').convert('RGB')).astype(np.float32);H,W=a.shape[:2];r=int(H*.545);s=a[:r];rand=nd.gaussian_filter(s[-40:].mean(0),(190,0));n=int(H*.16);k=np.linspace(0,1,n)[:,None,None];o=rand[None]*(1-k*.25)+np.array([196,150,120.])[None,None]*k*.25;rb=nd.gaussian_filter(s[-40:].mean(0),(420,0));kk=np.clip(np.linspace(0,2.2,n),0,1)[:,None,None];o=o*(1-kk)+(rb[None]*(1-k*.35)+np.array([188,146,122.])[None,None]*k*.35)*kk;m=np.concatenate([s,o],0);v=220
for i in range(v):
    q=(i+1)/(v+1);m[r-v+i]=m[r-v+i]*(1-q*.6)+rand*q*.6
im=Image.fromarray(m.clip(0,255).astype(np.uint8));im=im.resize((3000,int(im.size[1]*3000/im.size[0])),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2));im.save(D+'lucht.jpg',quality=92);print('lucht',im.size)
# 2. District Six (Coolcaesar, CC BY 4.0)
a=Image.open(B+'4_district_six_vanaf_signal_hill.jpg').convert('RGB');w,h=a.size;c=a.crop((int(w*.02),int(h*.22),int(w*.90),int(h*.86)));c.thumbnail((2000,2000),Image.LANCZOS);c.save(D+'d6.jpg',quality=92);print('d6',c.size)
# 3. Smit, Tafelbaai rond 1680 (Iziko, CC0): het doek zonder lijst en zonder de weerkaatsing bovenin
a=Image.open(B+'7_smit_tafelbaai.jpg').convert('RGB');c=a.crop((150,640,1775,1462));c.save(D+'smit.jpg',quality=93);print('smit',c.size)
a=Image.open(I+'SK-A-2513.jpg').convert('RGB');print('dubbels',a.size);a.thumbnail((2400,2400),Image.LANCZOS);a.save(D+'batavia.jpg',quality=93)
a=Image.open('/tmp/claude-0/s/482401277063/scratchpad/kaap/bronbeeld/paarl/sjdutoit_1883.png').convert('RGB');print('du toit',a.size);a.save(D+'dutoit.jpg',quality=93)
# 4. taxi's (Henry Trotter, 2001, publiek domein): alleen het bord en het busje; kenteken onleesbaar
a=Image.open(B+'4_mitchells_plain_taxis.jpg').convert('RGB');k=a.crop((690,490,770,540)).filter(ImageFilter.GaussianBlur(9));a.paste(k,(690,490));c=a.crop((478,0,905,560));c=c.resize((c.size[0]*2,c.size[1]*2),Image.LANCZOS);c.save(D+'taxi.jpg',quality=92);print('taxi',c.size)
# 5. dagboek juli 1674 (Nationaal Archief 1.04.02, inv. 4011, scan 166). de hele opslag zacht, alleen de zin over Krotoa scherp
a=Image.open(B+'1_NA_4011_0166.jpg').convert('RGB');W,H=a.size;box=(170,430,6240,5150);z=a.crop(box);z.resize((1500,int(1500*z.size[1]/z.size[0])),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1)).save(D+'dag74.jpg',quality=92);print('dag',z.size)
zb=(4040,3930,6040,4260);c=a.crop(zb);cw,ch=c.size;y,x=np.mgrid[0:ch,0:cw];X=x+zb[0];Y=y+zb[1]
def vak(x0,x1,y0,y1,s=16):return np.clip((X-x0)/s,0,1)*np.clip((x1-X)/s,0,1)*np.clip((Y-y0)/s,0,1)*np.clip((y1-Y)/s,0,1)
# regel 1: byna in een Neder-   regel 2: landtse vrouspersoon herformt
hel=(X-5150)*.030;al=np.maximum(np.clip((X-5146)/14,0,1)*np.clip((6010-X)/40,0,1)*np.clip((Y-(3985+hel))/16,0,1)*np.clip((4118+hel*1.0-Y)/14,0,1),np.clip((X-4075)/20,0,1)*np.clip((5395-X)/20,0,1)*np.clip((Y-(4098+(X-4090)*.030))/12,0,1)*np.clip((4222+(X-4090)*.030-Y)/14,0,1))
r=np.dstack([np.asarray(c),(al*255).astype(np.uint8)]);Image.fromarray(r.astype(np.uint8),'RGBA').save(D+'dag74z.png');json.dump(dict(box=box,zin=zb,W=W,H=H),open(D+'dag74.json','w'))
v=Image.new('RGB',c.size,(60,20,20));v.paste(c,(0,0),Image.fromarray((al*255).astype(np.uint8)));v.save('/tmp/claude-0/s/482401277063/scratchpad/kaap/film/zoom.jpg')
# 6. het woord alleen (w a t r), zonder de buren en de kaderlijn
a=np.asarray(Image.open(D+'woord.png').convert('L')).astype(np.float32);H,W=a.shape;y,x=np.mgrid[0:H,0:W];u=x/W*900;w_=y/H*568;ok=(u>143)&(u<752)&(w_>55)&(w_<505)&~((u<312)&(w_<262));b=np.where(ok,a,0);lb,n=nd.label(b>90);g=np.bincount(lb.ravel());print('delen',n,g[1:]);x0,x1=int(130/900*W),int(756/900*W);y0,y1=int(50/568*H),int(508/568*H);c=b[y0:y1,x0:x1];Image.fromarray(c.astype(np.uint8)).save(D+'watr.png');print('watr',c.shape[::-1])

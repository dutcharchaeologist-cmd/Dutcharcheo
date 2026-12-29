# kaart van ca. 1656 (4.VEL 803): grondkaart, scherp midden, water, en de bergen als losse papieren decorstukken
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import splprep,splev
A=Image.open('/tmp/claude-0/s/482401277063/scratchpad/kaap/verbeter/werk/water/groot/ca1656_kaart-fort-beek-tuin_NA-4VEL-803.jpg').convert('RGB');k=4904/1600
im=A.crop((40,40,4864,3680));im.resize((4096,int(4096*im.height/im.width)),Image.LANCZOS).save('tex/k56.jpg',quality=90);print('k56 vak in kijkmaat',40/k,40/k,4864/k,3680/k)
V=(860,400,1420,780);c=A.crop([int(q*k) for q in V]);c=c.resize((3584,int(3584*(V[3]-V[1])/(V[2]-V[0]))),Image.BICUBIC).filter(ImageFilter.UnsharpMask(3.2,120,1));c.save('tex/k56m.jpg',quality=92);print('midden',c.size)
# water: zee en de twee beken
zee=[(1032,748),(1055,733),(1085,722),(1100,718),(1118,717),(1138,722),(1145,735),(1152,745),(1168,752),(1178,765),(1195,782),(1225,797),(1245,777),(1270,760),(1300,735),(1318,721),(1332,700),(1335,660),(1341,640),(1375,625),(1395,592),(1407,575),(1390,558),(1350,520),(1335,480),(1300,455),(1250,420),(1190,375),(1600,375),(1600,1220),(1500,1170),(1420,1100),(1345,1080),(1290,1060),(1280,1035),(1340,990),(1270,950),(1130,945),(1070,925),(1025,880),(1010,830),(1018,778)]
b1=[(1033,545),(1031,560),(1045,577),(1056,592),(1056,607),(1060,625),(1062,640),(1073,650),(1088,655),(1095,672),(1101,690),(1108,705),(1110,720)];b2=[(1140,530),(1142,550),(1146,570),(1150,585),(1147,600),(1150,612),(1145,625),(1153,650),(1157,672),(1141,684),(1130,700),(1127,720)]
S=2.;M=Image.new('L',(3200,2442),0);g=ImageDraw.Draw(M);g.polygon([(x*S,y*S) for x,y in zee],fill=255)
for b,w in((b1,5.2),(b2,4.2)):
    t,_=splprep(np.array(b,float).T,s=3);x,y=splev(np.linspace(0,1,260),t);
    for i in range(260):r=w*S/2*(.45+.55*i/259);g.ellipse((x[i]*S-r,y[i]*S-r,x[i]*S+r,y[i]*S+r),fill=255)
m=np.asarray(M).astype(np.float32)/255;r=np.random.default_rng(2);z=nd.gaussian_filter(r.standard_normal(m.shape),5);z/=z.std();m2=np.clip((nd.gaussian_filter(m,1.6)+z*.05-.32)/.36,0,1);diep=nd.gaussian_filter(m,16);Image.fromarray((np.stack([m2,np.clip(diep,0,1),np.zeros_like(m2)],2)*255).astype(np.uint8)).save('tex/k56w.png')
# decorstukken: silhouet met de schaar uitgeknipt
def stuk(naam,top,onder,x0,x1,pad=6):
    W=int((x1-x0)*k*1.6);y0=min(y for _,y in top)-pad;H=int((onder-y0)*k*1.6);b=A.crop((int(x0*k),int(y0*k),int(x1*k),int(onder*k))).resize((W,H),Image.BICUBIC).filter(ImageFilter.UnsharpMask(2.4,90,1));P=np.array(top,float);xs=np.linspace(x0,x1,W);ys=np.interp(xs,P[:,0],P[:,1]);rr=nd.gaussian_filter1d(r.standard_normal(W),5);ys=ys-3.2+rr/rr.std()*.35;yy=np.arange(H)[:,None]/(1.6*k)+y0;a=np.clip((yy-ys[None])*1.6*k+.5,0,1);kant=np.clip(1-(yy-ys[None])/1.1,0,1)*a
    q=np.asarray(b).astype(np.float32)/255;q=q*(1-kant[...,None]*.6)+np.array([.93,.89,.78],np.float32)*kant[...,None]*.6;Image.fromarray((np.dstack([q,a])*255).clip(0,255).astype(np.uint8),'RGBA').save('tex/%s.png'%naam);print(naam,W,H,'boven',y0,'onder',onder,'x',x0,x1)
stuk('berg1',[(862,522),(880,505),(905,484),(916,460),(944,454),(958,456),(968,470),(985,468),(1004,455),(1016,425),(1186,428),(1194,452),(1210,470),(1226,484),(1246,492),(1262,470),(1300,465),(1313,478),(1330,520),(1350,566)],608,862,1350)
stuk('berg2',[(862,590),(905,560),(945,528),(985,552),(1035,515),(1085,542),(1128,500),(1178,526),(1212,556),(1262,536),(1310,565),(1350,598)],616,862,1350)

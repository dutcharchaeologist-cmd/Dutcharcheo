# hoogtegegevens (terrarium z12) omzetten naar het vlak van de oude kaart (1 eenheid = 100 kaartpunten)
import numpy as np,math,json
from PIL import Image
from scipy import ndimage as nd
Z=12;X0,X1,Y0,Y1=2255,2259,2454,2461
D=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):
        a=np.asarray(Image.open('t12/%d_%d.png'%(x,y)).convert('RGB')).astype(np.float32);D[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
def px(lat,lon):
    n=2**Z*256;return (lon+180)/360*n-X0*256,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n-Y0*256
# uitersten van Robbeneiland in de hoogtegegevens
a,b=px(-33.775,18.345);c,d=px(-33.835,18.392);S=D[int(b):int(d),int(a):int(c)];lab,n=nd.label(S>1.5);k=1+np.argmax(nd.sum(S>1.5,lab,range(1,n+1)));yy,xx=np.nonzero(lab==k)
N=(a+xx[yy.argmin()],b+yy.min());ZU=(a+xx[yy.argmax()],b+yy.max());W=(a+xx.min(),b+yy[xx.argmin()]);O=(a+xx.max(),b+yy[xx.argmax()]);print('eiland in tegelpunten N',N,'Z',ZU,'hoogste',S[lab==k].max())
# paspunten: (tegelpunt) -> (kaartpunt)
P=[(px(-33.9259,18.4277),(1252,3418)),(px(-33.9350,18.3890),(708,3522)),(px(-33.9175,18.4035),(899,3175)),(N,(497,833)),(ZU,(512,1418)),(W,(285,1080)),(O,(665,1255))]
A=[];B=[]
for (u,v),(m,q) in P: A+= [[u,-v,1,0],[v,u,0,1]];B+=[m,q]
s=np.linalg.lstsq(np.array(A,float),np.array(B,float),rcond=None)[0];print('schaal %.3f kaartpunt per tegelpunt, draaiing %.2f graden'%(math.hypot(s[0],s[1]),math.degrees(math.atan2(s[1],s[0]))))
for (u,v),(m,q) in P: print('  fout',round(s[0]*u-s[1]*v+s[2]-m),round(s[1]*u+s[0]*v+s[3]-q))
# raster in kaartpunten: x -300..2800, y -200..5200, stap 6
st=6;xs=np.arange(-300,2800,st);ys=np.arange(-200,5200,st);gx,gy=np.meshgrid(xs,ys);
from scipy.interpolate import RBFInterpolator
MK=np.array([p[1] for p in P],float);TK=np.array([p[0] for p in P],float);f=RBFInterpolator(MK,TK,kernel='thin_plate_spline',smoothing=20)
grof=8;q=np.stack([gx[::grof,::grof].ravel(),gy[::grof,::grof].ravel()],1);uv=f(q).reshape(gx[::grof,::grof].shape+(2,))
yy_,xx_=np.mgrid[0:gx.shape[0],0:gx.shape[1]];U=nd.map_coordinates(uv[...,0],[yy_/grof,xx_/grof],order=1,mode='nearest');V=nd.map_coordinates(uv[...,1],[yy_/grof,xx_/grof],order=1,mode='nearest')
H=nd.map_coordinates(D,[V,U],order=1,mode='nearest');H=np.where(H<0,0,H)
from PIL import ImageDraw
cr=lambda x,y:(318.8+1.0952*x,2720+1.0956*y);ov=lambda x,y:(x*2.7244,y*2.726)
kust=[(300,5200),(250,4700),(330,4300),(408,3898),(449,3734)]+[cr(*p) for p in [(80,800),(110,770),(160,700),(150,620),(160,550),(210,500),(290,490),(305,450),(320,350),(390,320),(430,270),(440,215),(500,160),(560,130),(620,160),(660,190),(700,235),(740,280),(780,310),(785,360),(795,420),(792,470),(795,500),(815,560),(840,590),(870,600),(1000,585),(1130,550),(1280,470),(1380,390),(1500,280)]]+[ov(*p) for p in [(765,980),(790,900),(780,760),(740,640),(690,540),(650,460),(640,400),(600,300),(575,210),(600,110),(605,40)]]+[(1650,-200),(2800,-200),(2800,5200)]
im=Image.new('L',(gx.shape[1],gx.shape[0]),0);ImageDraw.Draw(im).polygon([((x+300)/st,(y+200)/st) for x,y in kust],fill=255);land=np.asarray(im)>0
eil=[(98+1.0353*x,600+1.0357*y) for x,y in [(390,225),(440,225),(490,250),(512,280),(495,340),(478,420),(480,490),(470,520),(500,560),(540,620),(552,640),(520,700),(520,740),(490,785),(440,785),(400,780),(350,785),(315,795),(280,760),(230,720),(200,680),(190,600),(180,500),(182,420),(195,340),(220,290),(265,235),(300,222)]]
im=Image.new('L',(gx.shape[1],gx.shape[0]),0);ImageDraw.Draw(im).polygon([((x+300)/st,(y+200)/st) for x,y in eil],fill=255);eiland=np.asarray(im)>0
af=nd.distance_transform_edt(land|eiland);H=np.where(land,np.maximum(H,np.clip(af*1.2,0,7)),0)+np.where(eiland,np.clip(af*2.2,0,24),0);land=land|eiland
print(H.shape,H.max())
np.save('H.npy',H.astype(np.float32));json.dump(dict(x0=-300,y0=-200,st=st,nx=len(xs),ny=len(ys),hmax=float(H.max())),open('H.json','w'))
h=(np.clip(H/1200,0,1)*65535).astype(np.uint16);Image.fromarray(np.dstack([(h>>8).astype(np.uint8),(h&255).astype(np.uint8),(land).astype(np.uint8)*255])).save('tex/h.png')
g=np.hypot(*np.gradient(nd.gaussian_filter(H,1)));v=np.clip(H/900,0,1);Image.fromarray((v*255).astype(np.uint8)).resize((len(xs)//2,len(ys)//2)).save('h_kijk.png')

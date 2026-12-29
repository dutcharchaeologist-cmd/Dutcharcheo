# prep_berg.py : Tafelberg, Duivelspiek en Leeuwenkop uit echte hoogtegegevens (terrarium z12) -> tex/berg.json + tex/berg.bin
#   scene: x naar rechts = west, z naar de kijker = noord (gezien vanaf de baai naar het zuiden)
import numpy as np,math,json
from PIL import Image
from scipy import ndimage as nd
B='/tmp/claude-0/s/482401277063/scratchpad/kaap/baai/t12/';Z=12;X0,X1,Y0,Y1=2255,2259,2454,2461
D=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):a=np.asarray(Image.open(B+'%d_%d.png'%(x,y)).convert('RGB')).astype(np.float32);D[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
n_=2**Z*256
def px(lat,lon):return (lon+180)/360*n_-X0*256,(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n_-Y0*256
LAT0,LON0=-33.9235,18.4245                                            # het eerste fort
S=1.22;XF,ZF=-.36,.16;KN=110.92;KE=111.32*math.cos(math.radians(33.95))
nx,nz=420,300;xs=np.linspace(-8.2,6.6,nx);zs=np.linspace(-11.0,-.35,nz);gx,gz=np.meshgrid(xs,zs);E=-(gx-XF)/S;N=(gz-ZF)/S;lat=LAT0+N/KN;lon=LON0+E/KE;u,v=px(lat,lon);H=nd.map_coordinates(D,[v,u],order=3,mode='nearest');H=np.maximum(H,0)
print('hoogste',H.max(),'op x,z',gx.ravel()[H.argmax()].round(2),gz.ravel()[H.argmax()].round(2))
# extra fijn reliëf: geulen en banken op de steile delen
rng=np.random.default_rng(5);g=np.hypot(*np.gradient(nd.gaussian_filter(H,1.2)));st=np.clip((g-6)/26,0,1);r=sum(nd.zoom(rng.normal(size=(int(nz/k)+3,int(nx/k)+3)),k,order=3)[:nz,:nx]*w for k,w in((9,1.),(4.5,.55),(2.2,.35)));H=H+r*st*20
h=np.maximum(0,H-55);h=h*np.clip(h/70,0,1)**.6                        # vlakte sluit aan op de kaart
rand=np.minimum.reduce([np.clip((gx-xs[0])/1.6,0,1),np.clip((xs[-1]-gx)/1.2,0,1),np.clip((gz-zs[0])/1.2,0,1),np.clip((-1.70+1.32*np.clip((gx-1.9)/.9,0,1)-gz)/.60,0,1)]);h=h*rand*rand*(3-2*rand)
y=h/1000*S*1.32;q=np.clip(y/2.4*65535,0,65535).astype('<u2');q.tofile('tex/berg.bin');json.dump(dict(nx=nx,nz=nz,x0=float(xs[0]),x1=float(xs[-1]),z0=float(zs[0]),z1=float(zs[-1]),h=2.4),open('tex/berg.json','w'));print('hoogte in de scene',y.max().round(2))
Image.fromarray((np.clip(y/1.8,0,1)*255).astype(np.uint8)).resize((840,600)).save('volkvel.jpg')

# prep_kap.py : de Kaap als tafelreliëf, uit echte hoogtegegevens (terrarium z12) -> tex/kap.json + kap.bin + kap.jpg
#   scene: 1 km = 0,5; x naar rechts = west, z naar de kijker = noord; oorsprong = het Kasteel
import numpy as np,math,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
B='/tmp/claude-0/s/482401277063/scratchpad/kaap/baai/t12/';D_='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/tex/';Z=12;X0,X1,Y0,Y1=2255,2261,2454,2462
D=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):a=np.asarray(Image.open(B+'%d_%d.png'%(x,y)).convert('RGB')).astype(np.float32);D[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
n_=2**Z*256
def px(lat,lon):return (lon+180)/360*n_-X0*256,(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n_-Y0*256
LAT0,LON0=-33.9259,18.4275;S=.5;KN=110.92;KE=111.32*math.cos(math.radians(33.95))
def raster(nx,nz):
    xs=np.linspace(-14.6,5.7,nx);zs=np.linspace(-10.2,7.8,nz);gx,gz=np.meshgrid(xs,zs);E=-gx/S;N=gz/S;u,v=px(LAT0+N/KN,LON0+E/KE);return xs,zs,gx,gz,nd.map_coordinates(D,[v,u],order=1,mode='nearest')
# zee: alles onder een halve meter dat met de open zee verbonden is
xs,zs,gx,gz,H=raster(2030,1800);laag=nd.gaussian_filter(H,1.0)<1.2;lb,n=nd.label(laag);zee=np.zeros_like(laag)
for (ix,iz) in((1980,1500),(1950,600),(1500,40),(1000,30),(700,40),(1300,1700)):
    if lb[iz,ix]:zee|=lb==lb[iz,ix]
gr=np.bincount(lb.ravel());print('zee-aandeel',zee.mean().round(3),'vlakken',n)
land=~zee;lbl,m=nd.label(land);gr=np.bincount(lbl.ravel());klein=np.isin(lbl,np.where(gr<260)[0])&land;land&=~klein
kust=nd.distance_transform_edt(land)-nd.distance_transform_edt(~land)     # + = land, in pixels van 0,01
H=np.where(land,np.maximum(H,2),0);h=H/1000*S*1.75;h=nd.gaussian_filter(h,1.1)
h=np.where(land,.016+h,-.05);h=np.where(np.abs(kust)<3,np.clip(kust/3,-1,1)*.033-.017+np.where(land,h-.016,0)*np.clip(kust/3,0,1),h)
nx,nz=609,540;zf=(1800/nz,2030/nx);q=nd.zoom(nd.gaussian_filter(h,1.2),(nz/1800,nx/2030),order=1);q16=np.clip((q+.06)/1.3*65535,0,65535).astype('<u2');q16.tofile(D_+'kap.bin');json.dump(dict(nx=nx,nz=nz,x0=-14.6,x1=5.7,z0=-10.2,z1=7.8,h=1.3,y0=-.06),open(D_+'kap.json','w'));print('top',q.max().round(3),q.shape)
# de huid: papier, zand, fynbos en rots, met hoogtelijnen en een getekende kust
rg=np.random.default_rng(4);W,Hh=4060,3600;up=lambda a,o=1:nd.zoom(a,(Hh/a.shape[0],W/a.shape[1]),order=o);HH=up(H);L=up(kust);g=np.hypot(*np.gradient(nd.gaussian_filter(HH,2)));hel=np.clip(g/14,0,1)
r1=nd.zoom(rg.standard_normal((60,68)),(60,60),order=3)[:Hh,:W]
r1=np.pad(r1,((0,Hh-r1.shape[0]),(0,W-r1.shape[1])),mode='edge');r2=nd.gaussian_filter(rg.standard_normal((Hh,W)).astype(np.float32),2.2);r2/=r2.std();r3=nd.gaussian_filter(rg.standard_normal((Hh,W)).astype(np.float32),9);r3/=r3.std()
def m(a,b,k):return a+(b-a)*k[...,None]
zand=np.array([206,190,152.]);veld=np.array([163,157,108.]);groen=np.array([104,116,70.]);rots=np.array([137,128,115.]);C=np.broadcast_to(zand,(Hh,W,3)).copy()
C=m(C,veld,np.clip((HH-18)/60+r3*.16+.10,0,1)*.9);C=m(C,groen,np.clip((HH-90)/220+r3*.14,0,1)*np.clip(1-(HH-820)/200,0,1)*.9);C=m(C,rots,np.clip(hel*1.5-.32+r2*.06,0,1));C=m(C,rots*1.06,np.clip((HH-880)/140,0,1)*.7)
gy,gx_=np.gradient(nd.gaussian_filter(HH,1.6));sch=np.clip(1+(gx_*.55-gy*.8)*.020,.62,1.28);C*=sch[...,None];C*=(1+.035*r2+.03*r1)[...,None]
for st,br,k in((100,.055,.30),(500,.03,.42)):
    f=np.abs((HH/st)-np.round(HH/st))*st/np.maximum(np.hypot(*np.gradient(HH)),.35);lijn=np.clip(1-f/1.4,0,1)*(HH>st*.5);C=m(C,np.array([74,54,34.]),lijn*k)
kl=np.clip(1-np.abs(L*2)/2.6,0,1);C=m(C,np.array([60,44,30.]),kl*.8)
C=np.where((L<-.5)[...,None],np.array([196,186,158.]),C)
im=Image.fromarray(C.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);F=lambda s,i=0:ImageFont.truetype(D_+('fell-i.ttf' if i else 'fell.ttf'),s)
def P(la,lo):E=(lo-LON0)*KE;N=(la-LAT0)*KN;x,z=-E*S,N*S;return (x+14.6)/20.3*W,(z+10.2)/18*Hh
im.save(D_+'kap.jpg',quality=93);json.dump({k:[round(-(lo-LON0)*KE*S,3),round((la-LAT0)*KN*S,3)] for k,(la,lo) in {'kasteel':(-33.9259,18.4275),'d6':(-33.9320,18.4330),'tafelberg':(-33.9628,18.4098),'robben':(-33.8076,18.3695),'hanover':(-33.9930,18.5310),'manenberg':(-33.9840,18.5550),'bonteheuwel':(-33.9510,18.5480),'lavis':(-33.9480,18.5790),'mitchells':(-34.0470,18.6180),'athlone':(-33.9650,18.5030),'elsies':(-33.9330,18.5780)}.items()},open(D_+'kap_plek.json','w'));print(open(D_+'kap_plek.json').read())
k=im.resize((1218,1080));k.save('/tmp/claude-0/s/482401277063/scratchpad/kaap/film/volkvel.jpg',quality=88)

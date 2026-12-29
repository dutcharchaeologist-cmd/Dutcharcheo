import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from math import *
S='.';X0,Y0,NX,NY=24,15,7,6
W,H=NX*256,NY*256
el=np.zeros((H,W),np.float32)
for i in range(NX):
  for j in range(NY):
    a=np.asarray(Image.open(f'tiles/{X0+i}_{Y0+j}.png').convert('RGB')).astype(np.float32)
    el[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
N=32*256
def px(lon,lat):
  return ((lon+180)/360*N-X0*256,(1-asinh(tan(radians(lat)))/pi)/2*N-Y0*256)
t=json.load(open('/home/user/Dutcharcheo/.claude/skills/tda-studio/engine/lib/countries-10m.json'))
sc,tr=t['transform']['scale'],t['transform']['translate'];arcs=[]
for a in t['arcs']:
  x=y=0;o=[]
  for d in a: x+=d[0];y+=d[1];o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
  arcs.append(o)
def ring(r):
  o=[]
  for i in r:
    p=arcs[i] if i>=0 else arcs[~i][::-1]
    o+=p[1:] if o else p
  return o
K=4;im=Image.new('L',(W*K,H*K));dr=ImageDraw.Draw(im)
for g in t['objects']['countries']['geometries']:
  n=g['properties'].get('name')
  if n not in('Australia','Indonesia'):continue
  for poly in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
    r=ring(poly[0]);lo=sum(p[0] for p in r)/len(r);la=sum(p[1] for p in r)/len(r)
    if n=='Indonesia' and not(105<lo<114.6 and -8.9<la<-5.8):continue
    if n=='Australia' and la<-46: continue
    dr.polygon([(px(*p)[0]*K,px(*p)[1]*K) for p in r],fill=255)
m=np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)/255
m=nd.gaussian_filter(m,.55);f=np.clip((m-.2)/.6,0,1)
land=np.clip(el,0,4500)
hp=land-nd.gaussian_filter(land,14)
top=np.where(f>0,land*.00011+hp*.00040,0);top=nd.gaussian_filter(top,.6)
low=np.where(el>0,land*.000035+hp*.0001,np.clip(el,-6000,0)*.000006)
low=nd.gaussian_filter(low,.8)
np.savez('map.npz',f=f,top=top,low=low,other=nd.gaussian_filter((el>0).astype(np.float32),1)*(1-f))
json.dump({k:px(*v) for k,v in dict(sharkbay=(113.0,-25.7),bantam=(106.15,-6.0),aus=(134,-25),ind=(103,-19),tim=(127,-12.2)).items()},open('pts.json','w'))
print(W,H,f.mean(),top.max(),low.min())
from fontTools.ttLib import TTFont
F='/home/user/Dutcharcheo/.claude/skills/tda-studio/engine/lib/fonts/eb-garamond-latin-400-italic.woff2'
z=TTFont(F);z.flavor=None;z.save('g.ttf')

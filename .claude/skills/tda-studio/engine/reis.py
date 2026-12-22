"""3D-reiskaart met gemeten hoogtes, vaarlijnen, varende schepen en plaatsnamen.
Gebruik:  blender -b --factory-startup -P engine/reis.py -- kaart.json --out MAP [--still SEC] [--video] [--quality draft|hd]
Zie references/reiskaart.md. Hoogtes: Terrain Tiles (AWS Open Data), eenmalig gedownload en bewaard in --cache."""
import sys,os,json,argparse,urllib.request,time
from math import *
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('config');ap.add_argument('--out',required=True);ap.add_argument('--still',type=float,nargs='*');ap.add_argument('--video',action='store_true')
ap.add_argument('--quality',choices=['draft','hd'],default='draft');ap.add_argument('--cache',default=str(Path.home()/'.cache/tda-hoogte'));ap.add_argument('--ship',default=str(ROOT.parent/'templates/Schip.blend'));ap.add_argument('--lib',default=str(ROOT/'lib'));ap.add_argument('--step',type=int,default=1)
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
C=json.loads(Path(a.config).read_text('utf8'));OUT=Path(a.out).resolve();OUT.mkdir(parents=True,exist_ok=True)
W0,S0,E0,N0=C['bbox'];FPS=24;SEC=C.get('seconds',8);LAST=int(SEC*FPS)
HD=a.quality=='hd'
fr=lambda s:1+int(round(s*FPS))
# ---- projectie (Mercator)
def mx(lon):return (np.asarray(lon,float)+180)/360
def my(lat):return (1-np.arcsinh(np.tan(np.radians(np.asarray(lat,float))))/pi)/2
x0,x1,y0,y1=mx(W0),mx(E0),my(N0),my(S0)
GW=1500 if HD else 1100
GH=int(GW*(y1-y0)/(x1-x0))
if GH>GW*.8: GW=int(GW*GW*.8/GH);GH=int(GW*(y1-y0)/(x1-x0))
WIDTH=16. if GW>=GH*1.25 else 16.*GW/(GH*1.25);U=WIDTH/GW;HEIGHT=GH*U
def pos(lon,lat,z=0):
 return Vector((float((mx(lon)-x0)/(x1-x0)-.5)*WIDTH,float(.5-(my(lat)-y0)/(y1-y0))*HEIGHT,z))
# ---- hoogtedata
z=min(12,max(2,ceil(log2(GW/(256*(x1-x0))))));n=2**z
tx0,tx1,ty0,ty1=int(x0*n),min(n-1,int(x1*n)),int(y0*n),min(n-1,int(y1*n))
cache=Path(a.cache)/str(z);cache.mkdir(parents=True,exist_ok=True)
def get(t):
 p=cache/f'{t[0]}_{t[1]}.png'
 for k in range(4):
  if p.exists() and p.stat().st_size>100:return
  try:
   q=urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png',headers={'User-Agent':'map-renderer'})
   d=urllib.request.urlopen(q,timeout=30).read();tmp=p.with_suffix('.part');tmp.write_bytes(d);tmp.replace(p)
  except Exception as e:
   if k==3:raise SystemExit(f'Hoogtedata niet opgehaald: {e}')
   time.sleep(1+k)
TT=[(x,y) for x in range(tx0,tx1+1) for y in range(ty0,ty1+1)]
if len(TT)>300:raise SystemExit('Gebied te groot voor dit detail')
list(ThreadPoolExecutor(8).map(get,TT))
bpy.ops.wm.read_factory_settings(use_empty=True)
el=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256),np.float32)
for x,y in TT:
 im=bpy.data.images.load(str(cache/f'{x}_{y}.png'));im.colorspace_settings.name='Non-Color'
 px=np.empty(256*256*4,np.float32);im.pixels.foreach_get(px);px=np.rint(px.reshape(256,256,4)[::-1]*255)
 el[(y-ty0)*256:(y-ty0)*256+256,(x-tx0)*256:(x-tx0)*256+256]=px[...,0]*256+px[...,1]+px[...,2]/256-32768
 bpy.data.images.remove(im)
gx=(x0+(np.arange(GW)+.5)/GW*(x1-x0))*n*256-tx0*256-.5;gy=(y0+(np.arange(GH)+.5)/GH*(y1-y0))*n*256-ty0*256-.5
def bil(A,X,Y):
 X=np.clip(X,0,A.shape[1]-1.001);Y=np.clip(Y,0,A.shape[0]-1.001);i=X.astype(int);j=Y.astype(int);u=(X-i)[None];v=(Y-j)[:,None]
 return (A[j][:,i]*(1-u)+A[j][:,i+1]*u)*(1-v)+(A[j+1][:,i]*(1-u)+A[j+1][:,i+1]*u)*v
def blur(A,s):
 r=int(ceil(3*s));k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
 for ax in(0,1):
  P=np.pad(A,[(r,r) if i==ax else (0,0) for i in(0,1)],'edge');A=sum(w*np.take(P,np.arange(A.shape[ax])+i,ax) for i,w in enumerate(k))
 return A.astype(np.float32)
hgt=bil(el,gx,gy).astype(np.float32)
# ---- landmaskers uit world-atlas
D=json.loads((Path(a.lib)/'countries-10m.json').read_text('utf8'));sc,tr=D['transform']['scale'],D['transform']['translate']
ARC=[np.cumsum(np.array(q,float),0)*sc+tr for q in D['arcs']]
def ring(r):
 o=np.concatenate([(ARC[i] if i>=0 else ARC[~i][::-1])[:-1] for i in r]);o[:,0]=np.degrees(np.unwrap(np.radians(o[:,0])));return o
def fill(rings,K=3):
 acc=np.zeros((GH*K,GW*K+1),np.int32)
 for r,sh in[(r,sh) for r in rings for sh in(-360,0,360)]:   # ook over de datumgrens
  X=(mx(r[:,0]+sh)-x0)/(x1-x0)*GW*K;Y=(my(np.clip(r[:,1],-85,85))-y0)/(y1-y0)*GH*K
  if X.max()<0 or X.min()>GW*K or Y.max()<0 or Y.min()>GH*K:continue
  A,B=np.roll(X,-1),np.roll(Y,-1);lo=np.ceil(np.minimum(Y,B)-.5).clip(0,GH*K).astype(int);hi=np.ceil(np.maximum(Y,B)-.5).clip(0,GH*K).astype(int);c=hi-lo
  k=np.repeat(np.arange(len(X)),c)
  if not len(k):continue
  row=np.arange(len(k))-np.repeat(np.cumsum(c)-c,c)+lo[k];xx=X[k]+(row+.5-Y[k])*(A[k]-X[k])/(B[k]-Y[k])
  np.add.at(acc,(row,np.ceil(xx-.5).clip(0,GW*K).astype(int)),1)
 m=(np.cumsum(acc,1)[:,:-1]%2).astype(np.float32);return m.reshape(GH,K,GW,K).mean((1,3))
HL={(h if isinstance(h,str) else h['name']):(None if isinstance(h,str) else h.get('bbox')) for h in C.get('highlight',[])}
hr,ar,known=[],[],set()
for g in D['objects']['countries']['geometries']:
 nm=g['properties']['name'];known.add(nm)
 for poly in(g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
  rs=[ring(r) for r in poly];ar.append(rs)
  if nm in HL:
   b=HL[nm];c=rs[0].mean(0)
   if b is None or (b[0]<=c[0]<=b[2] and b[1]<=c[1]<=b[3]):hr.append(rs)
bad=[h for h in HL if h not in known]
if bad:raise SystemExit('Onbekend land in highlight: '+', '.join(bad))
def union(L):
 return fill([r for rs in L for r in rs]) if L else np.zeros((GH,GW),np.float32)
hi=np.clip((blur(union(hr),.6)-.2)/.6,0,1);land=np.zeros((GH,GW),np.float32)
land=np.clip(union(ar),0,1)
# aangrenzende landen delen randen: even-oneven blijft daar juist, kieren worden gedicht
land=np.maximum(land,(hgt>1)&(blur(land,1)>.35));land=blur(land.astype(np.float32),.6)
ref=hgt[(hi>.5)] if (hi>.5).any() else hgt[land>.5]
top=float(np.percentile(ref,99.7)) if len(ref) else 1000.
VS=C.get('relief_height',.42)/max(top,C.get('relief_min_range',900))   # kaarteenheden per meter
latm=(S0+N0)/2;unit_m=WIDTH and (E0-W0)*111320*cos(radians(latm))/WIDTH;EXAG=VS*unit_m
BASE=.20;hs=blur(hgt,.7)
lift=np.where(hi>0,hi*(BASE+np.clip(hs,-15,None)*VS),0)
low=np.where(land>.5,.012+np.clip(hs,0,None)*VS*.45,np.clip(hs,-6500,0)*4.5e-6)
low=np.where(land>.5,blur(low.astype(np.float32),.7),blur(low.astype(np.float32),2.2))
# kaartrand laten verlopen in het tafelblad
ex=np.minimum(np.arange(GW),np.arange(GW)[::-1])/(GW*.05);ey=np.minimum(np.arange(GH),np.arange(GH)[::-1])/(GW*.05)
fade=np.clip(np.minimum(ex[None],ey[:,None]),0,1);fade=fade*fade*(3-2*fade);low=low*fade-.030*(1-fade);landc=land*fade
xs,ys=np.meshgrid((np.arange(GW)+.5)*U-WIDTH/2,HEIGHT/2-(np.arange(GH)+.5)*U)
def co(r):return np.stack([xs,ys,lift*r+low*(1-hi)],-1).reshape(-1,3).astype(np.float32)
Zt=(lift+low*(1-hi))
def ground(v):
 i=min(GW-1,max(0,int((v.x+WIDTH/2)/U)));j=min(GH-1,max(0,int((HEIGHT/2-v.y)/U)));return float(Zt[j,i])
# ---- scène
S=bpy.context.scene;link=S.collection.objects.link
me=bpy.data.meshes.new('Kaart');I=np.arange(GW*GH).reshape(GH,GW);Q=np.stack([I[1:,:-1],I[1:,1:],I[:-1,1:],I[:-1,:-1]],-1).reshape(-1,4)
me.vertices.add(GW*GH);me.vertices.foreach_set('co',co(1).ravel());me.loops.add(Q.size);me.loops.foreach_set('vertex_index',Q.ravel().astype(np.int32))
me.polygons.add(len(Q));me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4,dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool))
for k_,v in(('hi',hi),('land',landc)):me.attributes.new(k_,'FLOAT','POINT').data.foreach_set('value',v.ravel().astype(np.float32))
ob=bpy.data.objects.new('Kaart',me);link(ob)
RISE=C.get('rise',[.3,2.0])
if RISE:
 ob.shape_key_add(name='Basis');k=ob.shape_key_add(name='Plat');k.data.foreach_set('co',co(.04).ravel())
 for f,v in((1,1),(fr(RISE[0]),1),(fr(RISE[1]),0)):k.value=v;k.keyframe_insert('value',frame=f)
def mat(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;return m,m.node_tree,next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
m,nt,p=mat('Kaart');L=nt.links.new
def N(t,**k):
 x=nt.nodes.new(t)
 for q,v in k.items():setattr(x,q,v)
 return x
tc=N('ShaderNodeTexCoord').outputs['Object']
def noise(s,d,st=(1,1,1),rot=0):
 q=N('ShaderNodeMapping');q.inputs['Scale'].default_value=st;q.inputs['Rotation'].default_value=(0,0,rot);q.inputs['Location'].default_value=(3.713,5.377,1.931);L(tc,q.inputs[0]);t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=d;L(q.outputs[0],t.inputs['Vector']);return t.outputs[0]
def ramp(s,st):
 r=N('ShaderNodeValToRGB');e=r.color_ramp.elements
 while len(e)<len(st):e.new(.5)
 for q,(x,c) in zip(e,st):q.position=x;q.color=(*c,1)
 L(s,r.inputs[0]);return r.outputs[0]
def mix(f,A,B):
 q=N('ShaderNodeMix',data_type='RGBA');L(f,q.inputs[0]);L(A,q.inputs[6]);L(B,q.inputs[7]);return q.outputs[2]
at=lambda s:N('ShaderNodeAttribute',attribute_name=s).outputs['Fac']
wd=noise(1.6,5,(.45,3.2,1),.12);fi=noise(11,8)
sea=ramp(wd,[(.3,(.050,.036,.026)),(.52,(.105,.077,.056)),(.72,(.165,.125,.092))])
dim=ramp(fi,[(.3,(.19,.14,.10)),(.7,(.28,.215,.155))]);sand=ramp(fi,[(.25,(.52,.395,.265)),(.55,(.68,.54,.385)),(.8,(.78,.645,.48))])
col=mix(ramp(at('land'),[(.05,(0,0,0)),(.75,(1,1,1))]),sea,dim);col=mix(ramp(at('hi'),[(0,(0,0,0)),(.06,(1,1,1))]),col,sand)
L(col,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.62
L(ramp(at('hi'),[(.02,(0,0,0)),(.06,(1,.17,.012)),(.2,(.80,.085,.006)),(.42,(.14,.018,.008)),(.6,(0,0,0))]),p.inputs['Emission Color'])
gl=p.inputs['Emission Strength'];g0=fr(RISE[0]) if RISE else 1;g1=fr(RISE[1]) if RISE else 2
for f,v in((g0,0),(g1+6,C.get('glow',1.5))):gl.default_value=v;gl.keyframe_insert('default_value',frame=f)
b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.03;q=N('ShaderNodeMath',operation='ADD');L(wd,q.inputs[0]);L(fi,q.inputs[1]);L(q.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
me.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.0302));bpy.context.object.data.materials.append(m)
def light_mat(name,c,s,t=None):
 m,nt,p=mat(name);p.inputs['Base Color'].default_value=(*c,1);p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=s;p.inputs['Roughness'].default_value=.8
 if t is not None:
  q=p.inputs['Alpha']
  for f,v in((fr(t),0),(fr(t)+14,1)):q.default_value=v;q.keyframe_insert('default_value',frame=f)
 return m
# ---- plaatsnamen
try:font=bpy.data.fonts.load(str(ROOT.parent/'templates/EBGaramond-Italic.ttf'))
except Exception:font=None
if C.get('font'):font=bpy.data.fonts.load(C['font'])
SZ=C.get('label_size',.34)
def text(s,at_,size,t,ang=0,align='CENTER',c=(.95,.80,.58),e_=.38):
 cu=bpy.data.curves.new(s,'FONT');cu.body=s;cu.size=size;cu.align_x=align;cu.space_character=1.12;cu.extrude=.004
 if font:cu.font=font
 cu.materials.append(light_mat('Naam '+s,c,e_,t));o=bpy.data.objects.new('Naam '+s,cu);link(o);o.location=at_;o.rotation_euler=(radians(18),0,radians(ang));o.visible_shadow=False;return o
for q in C.get('places',[]):
 v=pos(q['lon'],q['lat']);dx,dy=q.get('offset',[0,.16]);t=q.get('at',1.5);e=v+Vector((dx,dy,0))
 al_=q.get('align','CENTER');sz_=q.get('size',SZ);nl=q['name'].count('\n');ln=max(map(len,q['name'].split('\n')))*sz_*.42;sx=dx+{'LEFT':0,'RIGHT':-ln}.get(al_,-ln/2)
 e.z=max(ground(v+Vector((sx+ln*k/8,dy+u,0))) for k in range(9) for u in np.linspace(-.1-sz_*nl,.2,5))+.05+nl*sz_*.32
 al=q.get('align','CENTER');wdt=max(map(len,q['name'].split('\n')))*q.get('size',SZ)*.42;mid=e+Vector((wdt/2*{'LEFT':1,'RIGHT':-1}.get(al,0),.1,0))
 i=min(GW-1,max(0,int((mid.x+WIDTH/2)/U)));j=min(GH-1,max(0,int((HEIGHT/2-mid.y)/U)));licht=hi[j,i]>.5   # donkere inkt op licht land
 text(q['name'],e,q.get('size',SZ),t,q.get('angle',0),al,*(((.045,.022,.010),0) if licht else ()))
 if q.get('marker',True):
  v.z=ground(v)+.03;bpy.ops.mesh.primitive_torus_add(major_radius=.075,minor_radius=.013,location=v);o=bpy.context.object;o.data.materials.append(light_mat('Punt',(1,.42,.09),3,t))
# ---- vaarlijnen en schepen
def spline(P,n=600):
 P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
 for i in range(1,len(P)-2):
  p0,p1,p2,p3=P[i-1:i+3]
  for j in range(60):
   t=j/60;o.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
 o.append(P[-2]);A=np.array([v[:2] for v in o]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))];s=np.linspace(0,d[-1],n);return np.stack([np.interp(s,d,A[:,k]) for k in(0,1)],1),d[-1],[d[min(60*i,len(d)-1)]/d[-1] for i in range(len(P)-2)]
shipmesh=None;ease=lambda t:t*t*(3-2*t);WARN=[]
for ri,r in enumerate(C.get('routes',[])):
 A,Ln,frac=spline([pos(*q) for q in r['points']]);t0,t1=r.get('start',2),r.get('end',SEC-1)
 for q in A[25:-25:5]:
  i=min(GW-1,max(0,int((q[0]+WIDTH/2)/U)));j=min(GH-1,max(0,int((HEIGHT/2-q[1])/U)))
  if land[j,i]>.5:WARN.append(r.get('name','route %d'%ri));break
 rm=light_mat('Vaarlijn',tuple(r.get('color',[1,.36,.06])),4.5);nd=max(6,int(Ln/.17))
 box=bpy.data.meshes.new('streep');l,w,h=.052,.013,.007
 box.from_pydata([(x,y,z_) for x in(-l,l) for y in(-w,w) for z_ in(0,h)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)]);box.materials.append(rm)
 # stops: [{"point":6,"pause":0.6}] = aanleggen bij het 7e routepunt
 cut=[0]+[frac[q['point']] for q in r.get('stops',[])]+[1];pz=[q.get('pause',.6) for q in r.get('stops',[])]+[0];sail=t1-t0-sum(pz);wt=[(v-u)**.7 for u,v in zip(cut,cut[1:])];tm=t0;es,ts=[],[]
 for u,v,w_,pa in zip(cut,cut[1:],wt,pz):
  du=sail*w_/sum(wt)
  for s in np.linspace(0,1,200):es.append(u+(v-u)*ease(s));ts.append(tm+du*s)
  tm+=du+pa
 es=np.array(es)+np.arange(len(es))*1e-9;ts=np.array(ts)
 for i in range(nd):
  s=(i+.5)/nd;k=int(s*599);p0=A[max(0,k-2)];p1=A[min(599,k+2)];o=bpy.data.objects.new('streep',box);link(o);o.location=(*A[k],.028);o.rotation_euler.z=atan2(*(p1-p0)[::-1]);o.visible_shadow=False
  f=fr(float(np.interp(s,es,ts)))
  if f>1:
   for g,v in((1,True),(f,False)):o.hide_render=v;o.keyframe_insert('hide_render',frame=g)
 if r.get('ship',True):
  if shipmesh is None:
   with bpy.data.libraries.load(a.ship) as (src,dst):dst.objects=['VOC-schip','VOC-vlag']
   shipmesh=dst.objects
  o=bpy.data.objects.new('Schip '+r.get('name',str(ri)),shipmesh[0].data);link(o);vl=shipmesh[1].copy();link(vl);vl.parent=o;vl.location=(0,0,0);sz=r.get('ship_size',.42);o.scale=(sz,)*3;F_=np.arange(1,LAST+1);X=np.interp((F_-1)/FPS,ts,es)*599
  hd=[atan2(*(A[min(599,int(x)+10)]-A[max(0,int(x)-10)])[::-1]) for x in X];hd=np.unwrap(hd);kw=np.exp(-.5*(np.arange(-24,25)/9.)**2);kw/=kw.sum();hd=np.convolve(np.pad(hd,24,'edge'),kw,'valid')
  for f in list(range(1,LAST+1,2)):
   x=X[f-1];P=[float(np.interp(x,range(600),A[:,k])) for k in(0,1)]
   o.location=(*P,.012-.12*sz);o.rotation_euler=(.05*sin(f/24*2+ri),.025*sin(f/24*1.4+ri),hd[f-1]);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
# ---- licht en camera
def lamp(kind,at_,to,e,c,**k):
 l=bpy.data.lights.new(kind,kind);l.energy=e;l.color=c
 for q,v in k.items():setattr(l,q,v)
 o=bpy.data.objects.new(kind,l);link(o);o.location=at_;o.rotation_euler=(Vector(to)-Vector(at_)).to_track_quat('-Z','Y').to_euler()
lamp('SPOT',(-13,10,7.5),(.5,-.3,0),21000,(1,.83,.63),spot_size=radians(64),spot_blend=.9,shadow_soft_size=.4)
lamp('AREA',(4,-8,9),(0,0,0),420,(.80,.87,1),size=9)
w=bpy.data.worlds.new('Studio');S.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.06,.045,.035,1);bg.inputs[1].default_value=.12
cam=bpy.data.cameras.new('Camera');co_=bpy.data.objects.new('Camera',cam);link(co_);S.camera=co_;cam.lens=42;tgt=bpy.data.objects.new('Kijkpunt',None);link(tgt);q=co_.constraints.new('TRACK_TO');q.target=tgt;cam.dof.use_dof=True;cam.dof.focus_object=tgt;cam.dof.aperture_fstop=1.3
CK=C.get('camera') or [{'t':0,'look':[(W0+E0)/2,(S0+N0)/2],'dist':WIDTH*1.08,'tilt':38},{'t':SEC,'look':[(W0+E0)/2,(S0+N0)/2],'dist':WIDTH*.92,'tilt':42}]
for q in CK:
 v=pos(*q['look'],.1);t=radians(q.get('tilt',40));y=radians(q.get('turn',0));d=q['dist'];tgt.location=v;co_.location=v+Vector((-d*sin(t)*sin(y),-d*sin(t)*cos(y),d*cos(t)));f=max(1,min(LAST,fr(q['t'])))
 tgt.keyframe_insert('location',frame=f);co_.keyframe_insert('location',frame=f)
S.frame_end=LAST;S.render.fps=FPS;S.render.engine='CYCLES';c=S.cycles;c.samples=48 if HD else 16;c.use_denoising=True;c.max_bounces=3;c.adaptive_threshold=.03;S.render.use_persistent_data=True
S.render.resolution_x,S.render.resolution_y=(1920,1080) if HD else (960,540);S.view_settings.look='AgX - Medium High Contrast';S.render.image_settings.file_format='PNG'
info=dict(hoogtebron='Terrain Tiles (AWS Open Data), Terrarium, zoom %d'%z,gemeten_hoogtes=True,hoogte_overdrijving=round(EXAG,1),hoogste_punt_in_raster_m=round(float(hgt[land>.5].max())),laagste_land_m=round(float(hgt[hi>.5].min())) if (hi>.5).any() else None,routes_over_land=WARN,routes=[dict(name=r.get('name'),status=r.get('status','approximate')) for r in C.get('routes',[])],grenzen='world-atlas 10m, moderne kustlijn')
(OUT/'kaart-info.json').write_text(json.dumps(info,indent=1,ensure_ascii=False),'utf8');print('INFO',json.dumps(info,ensure_ascii=False))
S.render.filepath='//frames/####';bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Kaart.blend'),compress=True)
def shoot(f,p):
 t=time.time();S.frame_set(f);S.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
for s in(a.still if a.still is not None else ([] if a.video else [SEC*.75])):shoot(min(LAST,fr(s)),OUT/f'still_{s:g}.png')
if a.video:
 (OUT/'frames').mkdir(exist_ok=True)
 for f in range(1,LAST+1,a.step):
  p=OUT/'frames'/f'{f:04d}.png'
  if not p.exists():shoot(f,p)

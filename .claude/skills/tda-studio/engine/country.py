"""Generate a Blender map. No network or Python pip dependencies."""
import argparse,sys,os,json,math as m,unicodedata,re,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
N=json.loads((ROOT/'lib/country-names.json').read_text('utf8'))
def key(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()))
def resolve(s):
 d={key(k):n for n,terms in N.items() for k in [n]+terms}
 d.update({'amerika':'United States of America','vs':'United States of America','uk':'United Kingdom','vk':'United Kingdom','holland':'Netherlands','zuidkorea':'South Korea','vaticaanstad':'Vatican','engeland':'','tsjechie':'Czechia','uae':'United Arab Emirates','verenigdestaten':'United States of America','verenigdkoninkrijk':'United Kingdom'})
 if s in N:return s
 n=d.get(key(s))
 if n not in N:raise ValueError('Onbekend land of gebied: '+s+'   Gebruik --list.')
 return n
def project(g,D,scope):
 if g["properties"]["name"]=="Vatican":
  D=json.loads((ROOT/"lib/countries-50m.json").read_text("utf8"));g=next(i for i in D["objects"]["countries"]["geometries"] if i["properties"]["name"]=="Vatican")
 def arc(i):
  x=y=0;v=[]
  for dx,dy in D['arcs'][i if i>=0 else ~i]:
   x+=dx;y+=dy
   v.append(tuple(n*k+j for n,k,j in zip([x,y],D['transform']['scale'],D['transform']['translate'])))
  return v if i>=0 else v[::-1]
 def area(P):return abs(sum(x*v-y*u for (x,y),(u,v) in zip(P,P[1:]+P[:1])))
 rings=[[ [p for i in ring for p in arc(i)[:-1]] for ring in poly] for poly in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]
 largest=max(rings,key=lambda z:area(z[0]))[0]
 lon=sum(x for x,y in largest)/len(largest);lat=sum(y for x,y in largest)/len(largest)
 def project1(x,y):
  if abs(lat)>73:
   a=m.radians(x-lon);r=90-abs(y);return r*m.sin(a),-m.copysign(1,lat)*r*m.cos(a)
  return ((x-lon+180)%360-180)*m.cos(m.radians(lat)),y-lat
 polys=[[[project1(x,y) for x,y in r] for r in p if len(r)>2] for p in rings]
 polys=sorted([p for p in polys if p and area(p[0])>1e-12],key=lambda p:-area(p[0]))
 def box(pts):
  x,y=zip(*pts);return min(x),min(y),max(x),max(y)
 x,y,X,Y=box(polys[0][0]);pad=max(X-x,Y-y)*.57
 sel=polys if scope=='all' else [p for p in polys if any(x-pad<=u<=X+pad and y-pad<=v<=Y+pad for u,v in p[0])]
 if g['properties']['name']=='Indonesia' or g['properties']['name']=='Philippines':sel=polys
 x,y,X,Y=box([pt for p in sel for pt in p[0]])
 sc=min(12.3/(X-x),8.35/(Y-y))
 return [[ [((u-(X+x)/2)*sc,(v-(Y+y)/2)*sc) for u,v in r] for r in p] for p in sel],len(polys)-len(sel)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('country',nargs='?');ap.add_argument('--list',action='store_true');ap.add_argument('--out',default='maps');ap.add_argument('--scope',choices=['main','all'],default='main')
 ap.add_argument('--look',choices=['auto','low','rugged','flat'],default='auto');ap.add_argument('--quality',choices=['draft','hd'],default='hd');ap.add_argument('--seconds',type=int,default=8,choices=range(2,61),metavar='2-60');ap.add_argument('--video',action='store_true');ap.add_argument('--blender',default='blender');ap.add_argument('--check',action='store_true')
 internal='bpy' in sys.modules
 a=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if internal else None)
 if a.list:
  for n,v in sorted(N.items()):print(n,' / '.join(v))
  return
 D=json.loads((ROOT/'lib/countries-10m.json').read_text('utf8'))
 G={g['properties']['name']:g for g in D['objects']['countries']['geometries']}
 if a.check:
  for n in N:
   assert resolve(n)==n
   for mode in ('main','all'):assert project(G[n],D,mode)[0]
   if N[n]:assert resolve(N[n][0])==n and resolve(N[n][1])==n,n
  print(len(G),'geometries checked');return
 if not a.country:ap.error('Geef een land of --list')
 try:n=resolve(a.country)
 except ValueError as e:ap.error(str(e))
 out=Path(a.out).resolve()/key(n)
 if not internal:
  if out.exists() and any(out.iterdir()):ap.error('Uitvoermap al in gebruik. Kies een nieuwe --out.')
  if not shutil.which(a.blender):ap.error('Gebruik --blender met het volledige pad naar Blender 4.3.')
  if a.video and not shutil.which('ffmpeg'):ap.error('FFmpeg ontbreekt voor MP4.')
  subprocess.run([a.blender,'-b','--factory-startup','--python-exit-code','1','-P',str(Path(__file__).resolve()),'--']+sys.argv[1:],check=True)
  if a.video:subprocess.run(['ffmpeg','-n','-loglevel','error','-framerate','24','-i',str(out/'frames/%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'map.mp4')],check=True)
  print(out);return
 polys,omitted=project(G[n],D,a.scope)
 out.mkdir(exist_ok=True,parents=True)
 mode=a.look if a.look!='auto' else {'Netherlands':'low','Denmark':'low','Belgium':'low','Italy':'rugged','Japan':'rugged','Switzerland':'rugged','Austria':'rugged'}.get(n,'normal')
 (out/'map.json').write_text(json.dumps(dict(name=n,scope=a.scope,parts=len(polys),excluded=omitted,look=mode,source='world-atlas 50m, modern outlines' if n=='Vatican' else 'world-atlas 10m, modern outlines',relief='Illustrative only. No measured elevations.',seconds=a.seconds),indent=2),'utf8')
 build(n,polys,mode,a,out)
def build(name,polys,mode,a,out):
 import bpy as b
 from pathlib import Path
 from mathutils import Vector
 b.ops.wm.read_factory_settings(use_empty=True)
 S=b.context.scene
 S.render.engine='CYCLES'
 S.cycles.samples=48
 S.cycles.adaptive_threshold=.055
 S.cycles.max_bounces=1
 S.cycles.use_light_tree=True
 S.cycles.sample_clamp_indirect=1.5
 S.cycles.use_denoising=False
 S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1600,900,100
 S.render.fps=24
 S.frame_end=288
 S.world=b.data.worlds.new('Studio')
 S.world.color=(.034,.036,.048)
 S.view_settings.look='AgX - Medium High Contrast'
 def mat(n,col,metal=0,rough=.6,grain=0):
  a=b.data.materials.new(n);a.use_nodes=True
  N=a.node_tree.nodes;L=a.node_tree.links.new
  p=N.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
  p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
  if grain:
   t=N.new('ShaderNodeTexCoord');v=N.new('ShaderNodeTexNoise');v.inputs['Scale'].default_value=grain;v.inputs['Detail'].default_value=6;L(t.outputs['Object'],v.inputs[0])
   r=N.new('ShaderNodeValToRGB')
   for e,f in zip(r.color_ramp.elements,[.22,1.55]): e.color=(*[x*f for x in col],1)
   L(v.outputs[0],r.inputs[0]);L(r.outputs[0],p.inputs['Base Color'])
   u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.30;u.inputs['Distance'].default_value=.033;L(v.outputs[0],u.inputs['Height']);L(u.outputs[0],p.inputs['Normal'])
  return a
 paper=mat('Atlas',(.205,.136,.083),grain=9);wood=mat('Walnut',(.118,.045,.02),grain=10);ink=mat('Ink',(.047,.021,.01));gold=mat('Brass',(.76,.39,.11),.68,.35);land=mat('Sandstone',(.64,.437,.24),grain=4);linen=mat('Linen',(.82,.61,.35),grain=28)
 def mesh(n,v,f,a):
  d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=b.data.objects.new(n,d);S.collection.objects.link(o);o.data.materials.append(a);return o
 def line(v,w,a):
  c=b.data.curves.new('Stroke','CURVE');c.dimensions='3D';c.bevel_depth=w;c.bevel_resolution=1
  s=c.splines.new('POLY');s.points.add(len(v)-1)
  for p,x in zip(s.points,v):p.co=(*x,1)
  o=b.data.objects.new('Stroke',c);S.collection.objects.link(o);c.materials.append(a)
 def rod(p,q,r,a=wood):line([p,q],r,a)
 from mathutils import noise
 import numpy as np
 S.render.resolution_x,S.render.resolution_y=((768,432) if a.quality=='draft' else (1600,900))
 S.cycles.samples=6 if a.quality=='draft' else 28
 S.frame_end=a.seconds*24
 S['country']=name; S['terrain']='Illustrative relief only'
 table=mat('Charcoal slate',(.068,.048,.036),grain=3)
 stroke=mat('Chart lines',(.138,.092,.047),.16)
 mesh('Desk',[(-28,-28,0),(28,-28,0),(28,28,0),(-28,28,0)],[(0,1,2,3)],table)
 for i in range(-14,15):
  rod((i,-17,.002),(i,17,.002),.003,stroke);rod((-17,i,.002),(17,i,.002),.003,stroke)
 def pol(t,r):return (-6.5+r*m.cos(t),2.6+r*m.sin(t),.007)
 for r in [.81,.84,1,1.04]:line([pol(i*m.pi/90,r) for i in range(181)],.006,stroke)
 for i in range(32):
  t=i*m.pi/16;rod(pol(t,1.04),pol(t,18),.003,stroke);rod(pol(t,.86),pol(t,1),.01,stroke)
  if i%2==0:mesh('Wind',[pol(t,.04),pol(t+.35,.24),pol(t,1.4 if i%8==0 else .8 if i%4==0 else .5),pol(t-.35,.24)],[(0,1,2),(0,2,3)],stroke)
 # Group closed paths to preserve holes. Three physical strata.
 for z,h,material in [(.001,.12,wood),(.12,.153,gold),(.153,.236,land)]:
  c=b.data.curves.new('Outline','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=(h-z)/2
  for poly in polys:
   for ring in poly:
    s=c.splines.new('POLY');s.points.add(len(ring)-1);s.use_cyclic_u=True
    for p,(x,y) in zip(s.points,ring):p.co=(x,y,0,1)
  o=b.data.objects.new('Map | '+material.name,c);S.collection.objects.link(o);o.location.z=(z+h)/2;c.materials.append(material)
 if mode!='flat':
  step=.0195;V=[];F=[];rows=[[] for i in range(445)]
  for poly in polys:
   for ring in poly:
    for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]):
     for j in range(m.ceil(min(y,v)/step)+222,m.ceil(max(y,v)/step)+222):
      rows[j].append(x+((j-222)*step-y)*(u-x)/(v-y))
  mask=np.zeros((445,660),dtype=bool)
  for j,row in enumerate(rows):
   row.sort()
   for l,r in zip(row[::2],row[1::2]):mask[j,m.ceil(l/step)+330:m.ceil(r/step)+330]=True
  edge=mask.copy();factor=mask.astype(float)*.14
  for j in range(8):
   edge=edge & np.roll(edge,1,0)&np.roll(edge,-1,0)&np.roll(edge,1,1)&np.roll(edge,-1,1);factor+=edge*.1075
  idx=np.full_like(factor,-1,dtype=int)
  for j,i in zip(*np.where(mask)):
   x=(int(i)-330)*step;y=(int(j)-222)*step
   r=noise.ridged_multi_fractal((x*1.38,y*1.38,1.74),.88,2.2,5,1.0,2.0)
   k=.075+.12*(noise.noise((x*.55,y*.55,4.0))+.5)**2
   if mode=='low':k=.013
   if mode=='rugged':k*=1.33
   if name=='Australia' and mode=='normal':k=.042+.19*m.exp(-((x-4.45+.36*m.sin(1.7*y))/.74)**2)+.09*m.exp(-((x+3.9)/1.3)**2)
   idx[j,i]=len(V);V.append((x,y,.235+factor[j,i]*k*(.14+r**1.65)))
  for j,i in zip(*np.where(mask[1:,1:]&mask[:-1,1:]&mask[1:,:-1]&mask[:-1,:-1])):
   F.append((idx[j,i],idx[j,i+1],idx[j+1,i+1],idx[j+1,i]))
  if F:mesh('Illustrative relief',V,F,land)
 def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 for pos,energy,size,col in [((-6,6,5),1850,1.3,(1,.74,.46)),((5,-3,8),455,6,(.72,.8,1)),((6,6,3),310,2,(1,.55,.3))]:
  b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=energy;o.data.size=size;o.data.color=col;aim(o,(0,0,0))
 b.ops.object.camera_add();cam=S.camera=b.context.object;cam.data.type='ORTHO'
 for f,pos,zoom in [(1,(-2.2,-13,11),14.3),(S.frame_end,(1,-10,14),14.9)]:
  cam.location=pos;aim(cam,(0,0,.24));cam.data.ortho_scale=zoom
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.keyframe_insert('ortho_scale',frame=f)
 for ar in b.context.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False
 S.frame_set(S.frame_end//2);S.render.filepath='//frames/####'
 b.ops.wm.save_as_mainfile(filepath=str(out/'Map.blend'),compress=True)
 S.render.filepath=str(out/'Map.png');b.ops.render.render(write_still=True)
 if a.video:
  S.render.filepath=str(out/'frames/####');b.ops.render.render(animation=True)
if __name__=='__main__':main()

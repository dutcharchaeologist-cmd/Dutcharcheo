"""Blender 4.3 | stylised tabletop maquette, no historical route or measured elevation."""
import bpy as b, math as m, json, sys
from pathlib import Path
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=48
S.cycles.adaptive_threshold=.055
S.cycles.max_bounces=1
S.cycles.use_light_tree=False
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
import random
random.seed(22)
def lathe(x,y,v,a,N=48):
 mesh('Turned brass',[(x+r*m.cos(i*m.tau/N),y+r*m.sin(i*m.tau/N),z) for z,r in v for i in range(N)],[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(v)-1) for i in range(N)],a)
stain=mat('Sepia',(.084,.047,.024))
patina=mat('Old gold',(.38,.17,.036),.6)
red=mat('Oxblood',(.29,.035,.01))
def label(s,x,y,size,theta=0,a=ink):
 c=b.data.curves.new('Print','FONT');c.body=s;c.align_x='CENTER';c.size=size;c.space_character=1.25
 c.font=font;o=b.data.objects.new('Letterpress',c);S.collection.objects.link(o);o.location=(x,y,.009);o.rotation_euler.z=theta;c.materials.append(a)
fontpath=Path('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf')
font=b.data.fonts.load(str(fontpath)) if fontpath.exists() else b.data.fonts[0] if len(b.data.fonts) else b.data.curves.new('Roman','FONT').font
label('Oceanus Indicus',-1.42,-1.86,.32,-.04)
label('Terra Australis',.17,2.52,.25,.23)
label('Shark Bay',.86,-.52,.18,-.22)
label('1616',-4.65,.42,.23)
label('N',-4.65,3.98,.22)
for i in range(120):
 x=-6+i*.1
 rod((x,-3.04,.003),(x,-3.04+(.18 if i%5==0 else .06),.003),.005,ink)
for y in [-3.04,-3.08,-2.84]:rod((-6,y,.002),(6,y,.002),.006,ink)
mesh('Chart',[(-35,-35,0),(35,-35,0),(35,35,0),(-35,35,0)],[(0,1,2,3)],paper)
for i in range(-10,11):
 for j in [0,1]:
  rod((i*1.65,-19,.002) if j else (-19,i*1.65,.002),(i*1.65,19,.002) if j else (19,i*1.65,.002),.002,stain)
def polar(t,r):return (-4.65+r*m.cos(t),2.3+r*m.sin(t),.006)
for r in [.86,.91,1.04,1.12]:
 line([polar(i*m.pi/90,r) for i in range(181)],.008,ink)
for i in range(32):
 t=i*m.pi/16
 rod(polar(t,1.04),polar(t,13),.0025,stain)
 rod(polar(t,1.04),polar(t,.93),.012,ink)
 if i%2==0:
  mesh('Wind',[polar(t,.1),polar(t+.36,.26),polar(t,1.55 if i%8==0 else .86 if i%4==0 else .55),polar(t-.36,.26)],[(0,1,2),(0,2,3)],ink)
D=json.loads((Path(__file__).parent/'lib/countries-50m.json').read_text())
def arc(i):
 x=y=0;v=[]
 for dx,dy in D['arcs'][i if i>=0 else ~i]:
  x+=dx;y+=dy
  lon,lat=[n*k+j for n,k,j in zip([x,y],D['transform']['scale'],D['transform']['translate'])]
  v.append(((lon-113)*.335+1.25,(lat+25)*.37))
 return v if i>=0 else v[::-1]
g=next(i for i in D['objects']['countries']['geometries'] if i['properties']['name']=='Australia')
for poly in g['arcs']:
 pts=[p for k in poly[0] for p in arc(k)[:-1]];n=len(pts)
 if n<4:continue
 if n>1000:
  for k in range(1,5):
   line([(x-k*.041,y,.004) for x,y in pts+[pts[0]]],.005 if k==1 else .0027,stain)
 for z,h,a in [(0,.06,ink),(.06,.085,gold),(.085,.18,wood),(.18,.192,patina),(.192,.225,land)]:
  mesh('Coast',[(x,y,j) for j in (z,h) for x,y in pts],[(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)]+[tuple(range(n,2*n))],a)
 if n<1000:continue
 # Intersect a uniform heightfield with the coastline along each scanline.
 V=[];F=[];prev={};edges=list(zip(pts,pts[1:]+pts[:1]))
 step=.021
 for row in range(640):
  y=-5+row*step;cur={}
  cuts=sorted(x+(u-x)*(y-t)/(v-t) for (x,t),(u,v) in edges if (t>y)!=(v>y))
  for l,r in zip(cuts[::2],cuts[1::2]):
   for i in range(m.ceil(l/step),min(760,m.ceil(r/step))):
    x=i*step
    ridge=noise.ridged_multi_fractal((x*1.72,y*1.55,1.74),.88,2.2,5,1.0,2.0)
    base=.044+.16*m.exp(-((x-13.2+.22*m.sin(y*3))/.62)**2)+.139*m.exp(-((x-3.85-.57*m.sin(y*1.5))/.96)**2)+.11*m.exp(-((x-5.3)/1.9)**2-((y-1.9)/.7)**2)
    height=.223+min(1,(x-l)*4,(r-x)*4)*base*(.16+ridge**1.7)
    j=cur[i]=len(V);V.append((x,y,height))
    if i-1 in cur and i-1 in prev and i in prev:F.append((prev[i-1],prev[i],j,j-1))
  prev=cur
 mesh('Sculpted relief | illustrative',V,F,land)
wax=mat('Ivory wax',(.86,.61,.32),grain=5)
lathe(2.25,4.55,[(0,.63),(.05,.67),(.08,.67),(.11,.61),(.12,.49),(.18,.42),(.3,.34),(.31,0)],gold)
lathe(2.25,4.55,[(.3,.304),(1.32,.305),(1.34,.27),(1.28,0)],wax)
rod((2.25,4.55,1.28),(2.25,4.55,1.42),.023,ink)
fl=mat('Honey',(1,.35,.04));p=fl.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.45,.13,1);p.inputs['Emission Strength'].default_value=12
lathe(2.25,4.55,[(1.37,0),(1.45,.074),(1.52,.072),(1.61,.043),(1.78,0)],fl)
before=set(S.objects)
def section(t):
 return -1.24+2.55*t,.375*(.76+.25*m.sin(t*m.pi))*(1-t**6)**.65,.08*t**5+.24*(1-t)**5
def ring(h):
 return [(x+(.5-h)*.16*t,sg*w*(.62+.38*m.sin(h*1.88)),.018+.43*h+z*(.32+.68*h)) for sg in [-1,1] for i in range(33) for t in [(i if sg<0 else 32-i)/32] for x,w,z in [section(t)]]
for j in range(15):
 mesh('Strakes',ring(j/15)+ring((j+1)/15),[(i,(i+1)%66,66+(i+1)%66,66+i) for i in range(66)],wood if j%2 else stain)
 if j in [3,7,11,14]:line(ring((j+1)/15),.012,patina if j==3 else gold)
mesh('Deck',ring(1),[tuple(range(66))],paper)
for sg in [-1,1]:
 rail=[]
 for i in range(32):
  t=i/32;x,w,z=section(t);x-=.08*t
  h=.55+z+(.125 if i<7 else 0)
  rod((x,w*sg,.44+z),(x,w*sg,h),.009,wood)
  rail.append((x,w*sg,h))
  if i%3==0 and 4<=i<=25:
   rod((x,w*sg,.31+z),(x,(w+.027)*sg,.31+z),.039,ink)
  if i<7:rod((x,w*sg,.58+z),(x,w*sg,.64+z),.03,gold)
 line(rail,.013,gold)
 line([(x,y,z-.045) for x,y,z in rail],.009,wood)
for j in range(6):
 y=-.2+.08*j
 rod((-1.24,y,.58),(-1.24,y,.76),.027,gold)
for z in [.56,.77,.84]:rod((-1.24,-.29,z),(-1.24,.29,z),.019,patina)
rod((.88,0,.49),(1.94,0,.93),.024)
for x,H,w in [(-.89,1.86,.54),(-.17,2.46,1.08),(.67,2.14,.92)]:
 rod((x,0,.44),(x,0,H),.02)
 rod((x,0,.44),(x,0,H*.69),.035)
 lathe(x,0,[(H*.68-.06,.05),(H*.68,.126),(H*.68+.055,.125),(H*.68+.056,0)],wood,16)
 lathe(x,0,[(H*.68+.05,.13),(H*.68+.065,.13)],gold,16)
 for sg in [-1,1]:
  y=.335*sg
  for i in range(6):
   rod((x-.27+i*.068,y,.5),(x,0,H*.68),.004,ink)
  for i in range(1,14):
   u=i/16
   rod((x-.27*(1-u),y*(1-u),.5+(H*.68-.5)*u),(x+.07*(1-u),y*(1-u),.5+(H*.68-.5)*u),.0027,ink)
 for end in [-1.22,1.92]:rod((x,0,H-.09),(end,0,.77 if end<0 else .93),.0038,ink)
 for a,j,k in [(.83,H*.65,w),(H*.71,H*.87,w*.66)]:
  def pt(p,q):return (x+.72*p*k+.21*m.sin(q*m.pi)*k+.06,p*k,a+(j-a)*q+.22*p*p*(1-q))
  rod(pt(-.57,1),pt(.57,1),.015)
  for sg in [-.5,.5]:
   rod(pt(sg,1),(x,0,H-.04),.0034,ink);rod(pt(sg,0),(x-.28,.31*sg,.55),.0036,ink)
  V=[pt(u/16-.5,t/16) for u in range(17) for t in range(17)]
  mesh('Canvas',V,[(i,i+1,i+18,i+17) for i in range(272) if i%17!=16],linen)
  for i in range(0,17,2):line(V[i*17:i*17+17],.002,stain)
 mesh('Pennant',[(x,0,H),(x,0,H-.094),(x-.48,.08,H-.11)],[(0,1,2)],red)
ship=b.data.objects.new('Miniature',None);items=set(S.objects)-before;S.collection.objects.link(ship)
for o in items:o.parent=ship
ship.rotation_euler.z=.14
for f,x,y in [(1,-2.32,-.95),(144,-1.7,-.7),(288,-1.02,-.26)]:
 ship.location=(x,y,.005);ship.keyframe_insert('location',frame=f)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((2.0,4.0,1.75),435,.22,(1,.56,.235)),((-5,-3,6),180,5,(.72,.8,1)),((6,7,4),620,1,(1,.79,.53))]:
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.size=size;o.data.color=col;aim(o,(-1,-1,0))
b.ops.object.camera_add();cam=S.camera=b.context.object;cam.data.lens=48;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.25
for f,pos,target in [(1,(-2.61,-9.6,3.67),(-1.88,-.8,.99)),(144,(-1.45,-9.2,5.25),(-.55,-.18,.66)),(288,(.25,-10,10),(1.2,0,.38))]:
 cam.location=pos;aim(cam,target);cam.data.dof.focus_distance=(Vector(target)-cam.location).length
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=True,parents=True)
S.frame_set(144);S.render.filepath=str(out/'frame_')
b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(out/'Atlas.blend'))
for f in [1,288,144]:
 S.frame_set(f);S.render.filepath=str(out/f'{f}.png');b.ops.render.render(write_still=True)

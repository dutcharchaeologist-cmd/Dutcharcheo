import bpy,sys,os,time,random,numpy as np
from math import *
from mathutils import Vector
from PIL import Image
A=sys.argv; OUT,RX,SP,FR=A[1],int(A[2]),int(A[3]),eval(A[4])
R='/home/user/Dutcharcheo/.claude/skills/tda-studio/templates/Atlas.blend'
T='/tmp/claude-0/s/482401277063/scratchpad/map3d/tiles'
bpy.ops.wm.open_mainfile(filepath=R,use_scripts=False)
S=bpy.context.scene;O=bpy.data.objects
# ---------- echte hoogtes
X0,Y0,NX,NY=24,15,7,6
el=np.zeros((NY*256,NX*256),np.float32)
for i in range(NX):
  for j in range(NY):
    a=np.asarray(Image.open(f'{T}/{X0+i}_{Y0+j}.png').convert('RGB')).astype(np.float32)
    el[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
el=np.clip(el,0,None)
from scipy import ndimage as nd
hp=el-nd.gaussian_filter(el,12)
def smp(g,lon,lat):
  x=(lon+180)/360*8192-X0*256;y=(1-np.arcsinh(np.tan(np.radians(lat)))/pi)/2*8192-Y0*256
  return nd.map_coordinates(g,[y,x],order=1,mode='nearest')
rel=next(o for o in O if o.name.startswith('Sculpted relief'))
n=len(rel.data.vertices);co=np.zeros(n*3,np.float32);rel.data.vertices.foreach_get('co',co);co=co.reshape(-1,3)
lon=(co[:,0]-1.25)/.335+113;lat=co[:,1]/.37-25
edge=np.clip((co[:,2]-.223)*60,0,1)
co[:,2]=.226+edge*(smp(el,lon,lat)*.00020+np.clip(smp(nd.gaussian_filter(hp,.8),lon,lat),-120,500)*.00075+.012)
rel.data.vertices.foreach_set('co',co.ravel());rel.data.polygons.foreach_set('use_smooth',np.ones(len(rel.data.polygons),bool));rel.data.update()
# ---------- materialen
def new(name):
  m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree
  return m,nt,next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
class K:
  def __init__(s,nt): s.n=nt.nodes;s.l=nt.links.new;s.tc=s.n.new('ShaderNodeTexCoord')
  def noise(s,sc,de=6,st=(1,1,1),dist=0,co='Object'):
    m=s.n.new('ShaderNodeMapping');m.inputs['Scale'].default_value=st;s.l(s.tc.outputs[co],m.inputs[0])
    x=s.n.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=de;x.inputs['Distortion'].default_value=dist;s.l(m.outputs[0],x.inputs['Vector']);return x.outputs[0]
  def ramp(s,f,st):
    r=s.n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(st): e.new(.5)
    for q,(p,c) in zip(e,st): q.position=p;q.color=(*c,1)
    s.l(f,r.inputs[0]);return r.outputs[0]
  def mul(s,a,b,k=1,mode='MULTIPLY'):
    x=s.n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode;x.inputs[0].default_value=k;s.l(a,x.inputs[6]);s.l(b,x.inputs[7]);return x.outputs[2]
  def add(s,a,b,k=1):
    x=s.n.new('ShaderNodeMath');x.operation='MULTIPLY_ADD';s.l(b,x.inputs[0]);x.inputs[1].default_value=k;s.l(a,x.inputs[2]);return x.outputs[0]
  def bump(s,h,p,st,di):
    b=s.n.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;s.l(h,b.inputs['Height']);s.l(b.outputs[0],p.inputs['Normal'])
def swap(o,m): o.data.materials.clear();o.data.materials.append(m)
G=lambda v:(v,v,v)
# perkament
m,nt,p=new('Perkament');k=K(nt)
base=k.ramp(k.noise(.9,8),[(.28,(.25,.155,.082)),(.5,(.40,.275,.158)),(.72,(.50,.37,.225))])
fib=k.ramp(k.noise(26,6,(1,.22,1)),[(.3,G(.80)),(.7,G(1))])
st=k.ramp(k.noise(.55,5,dist=1.2),[(.30,(.50,.36,.24)),(.42,G(1)),(.60,G(1)),(.625,(.70,.55,.40)),(.65,G(1))])
fox=k.ramp(k.noise(7,2),[(.70,G(1)),(.77,(.60,.40,.25))])
c=k.mul(k.mul(k.mul(base,fib),st,.75),fox,.7);nt.links.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.68
h=k.add(k.noise(1.1,3),k.noise(30,5),.05);k.bump(h,p,.55,.16);swap(O['Chart'],m)
# zandsteen
m,nt,p=new('Zandsteen');k=K(nt)
c=k.ramp(k.noise(5,9),[(.3,(.44,.29,.165)),(.55,(.62,.45,.28)),(.75,(.72,.56,.38))]);nt.links.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.8
k.bump(k.noise(38,6),p,.35,.012);swap(rel,m);sand=m
# gloeiende rand
m,nt,p=new('Gloed');k=K(nt);p.inputs['Base Color'].default_value=(.04,.012,.005,1)
c=k.ramp(k.noise(6,5),[(.32,(.22,.018,.002)),(.52,(.95,.16,.015)),(.72,(1,.40,.07))]);nt.links.new(c,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=2.2;ember=m;glow=p.inputs['Emission Strength']
for f,v in((1,.25),(110,.5),(215,2.6)): glow.default_value=v;glow.keyframe_insert('default_value',frame=f)
for o in O:
  if o.name.startswith('Coast'):
    nm=o.data.materials[0].name
    if nm.startswith('Brass') or nm.startswith('Old gold'): swap(o,ember)
    if nm.startswith('Sandstone'): swap(o,sand)
# hout
for nm,cl in(('Walnut',((.075,.028,.012),(.21,.088,.036))),('Sepia',((.035,.015,.008),(.105,.044,.02)))):
  if nm!='Walnut' : continue
  m,nt,p=new('Noten');k=K(nt)
  c=k.ramp(k.noise(9,8,(.22,2.2,3.5),.5),[(.3,cl[0]),(.7,cl[1])]);nt.links.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.38;p.inputs['Coat Weight'].default_value=.25;p.inputs['Coat Roughness'].default_value=.25
  k.bump(k.noise(14,6,(.2,3,4)),p,.25,.012);walnut=m
# zeildoek: laat licht door
m,nt,p=new('Zeil');k=K(nt)
c=k.mul(k.ramp(k.noise(3,6),[(.3,(.52,.38,.23)),(.7,(.78,.63,.43))]),k.ramp(k.noise(60,3),[(.3,G(.86)),(.7,G(1))]))
nt.links.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.85
t=k.n.new('ShaderNodeBsdfTranslucent');nt.links.new(c,t.inputs[0]);mx=k.n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.5
ou=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');nt.links.new(p.outputs[0],mx.inputs[1]);nt.links.new(t.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],ou.inputs[0])
k.bump(k.noise(5,4),p,.4,.03);sail=m
ship=O['Miniature']
for o in list(ship.children):
  if o.type!='MESH' and o.type!='CURVE': continue
  nm=o.data.materials[0].name if o.data.materials else ''
  if o.name.startswith('Canvas'):
    swap(o,sail);o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2
  elif nm.startswith('Walnut'): swap(o,walnut)
  elif o.name.startswith('Deck'): swap(o,walnut)
  if o.name.startswith('Strakes'):
    q=o.modifiers.new('b','BEVEL');q.width=.004;q.segments=2
# zacht deinen
ship.rotation_mode='XYZ'
for f in range(1,289,6):
  ship.rotation_euler=(.030*sin(f/24*1.5),.016*sin(f/24*1.1+1),.14+.01*sin(f/24*.7));ship.keyframe_insert('rotation_euler',frame=f)
# ---------- kaars
wax=bpy.data.materials['Ivory wax'];p=next(x for x in wax.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
for l in list(p.inputs['Base Color'].links): wax.node_tree.links.remove(l)
p.inputs['Base Color'].default_value=(.86,.66,.40,1);p.inputs['Roughness'].default_value=.45
k=K(wax.node_tree);sx=k.n.new('ShaderNodeSeparateXYZ');k.l(k.tc.outputs['Object'],sx.inputs[0])
c=k.ramp(sx.outputs[2],[(.35,(0,0,0)),(1,(1,.36,.09))]);k.l(c,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.55
hon=next(x for x in bpy.data.materials['Honey'].node_tree.nodes if x.type=='BSDF_PRINCIPLED');hon.inputs['Emission Strength'].default_value=30;hon.inputs['Emission Color'].default_value=(1,.62,.25,1)
for o in O:
  if o.name.startswith('Turned brass'): o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
L=sorted([o for o in O if o.type=='LIGHT'],key=lambda o:o.location.x)
key=min(L,key=lambda o:(o.location-Vector((2,4,1.75))).length)
for o in L:
  if o is key: continue
  o.data.energy*=(1.0 if o.location.x<0 else .34)
key.data.energy=560;key.data.color=(1,.60,.27)
random.seed(4);v=1
for f in range(1,292,3):
  v+=(random.uniform(.92,1.07)-v)*.5;key.data.energy=560*v;key.data.keyframe_insert('energy',frame=f)
S.world.color=(.012,.014,.022)
if S.world.node_tree:
  for x in S.world.node_tree.nodes:
    if x.type=='BACKGROUND': x.inputs[0].default_value=(.10,.16,.22,1);x.inputs[1].default_value=.10
# ---------- stof in het licht
m,nt,p=new('Stof');p.inputs['Base Color'].default_value=(1,.8,.5,1);p.inputs['Emission Color'].default_value=(1,.62,.3,1);p.inputs['Emission Strength'].default_value=.8
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);d0=bpy.context.object;d0.data.materials.append(m);dm=d0.data;bpy.data.objects.remove(d0)
for i in range(110):
  o=bpy.data.objects.new('stof',dm);S.collection.objects.link(o);r=random.uniform(.0022,.0055);o.scale=(r,r,r)
  a=Vector((random.uniform(-4,4),random.uniform(-4.5,4),random.uniform(.3,3)));o.location=a;o.keyframe_insert('location',frame=1)
  o.location=a+Vector((random.uniform(-.5,.2),random.uniform(-.3,.3),random.uniform(-.1,.45)));o.keyframe_insert('location',frame=288);o.visible_shadow=False
# ---------- schip als los onderdeel
if OUT=='lib':
  dg=bpy.context.evaluated_depsgraph_get();dg.update();inv=ship.matrix_world.inverted();new_=[]
  for o in ship.children:
    if o.type not in('MESH','CURVE'): continue
    e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,depsgraph=dg);me.transform(inv@o.matrix_world)
    q=bpy.data.objects.new('deel',me);S.collection.objects.link(q);new_.append(q)
  bpy.ops.object.select_all(action='DESELECT')
  for q in new_: q.select_set(True)
  bpy.context.view_layer.objects.active=new_[0];bpy.ops.object.join();q=bpy.context.object;q.name='VOC-schip';q.data.name='VOC-schip'
  bpy.data.libraries.write(os.path.abspath('Schip.blend'),{q},compress=True,fake_user=True);print('LIB',len(q.data.polygons),q.dimensions,[m.name for m in q.data.materials]);sys.exit()
# ---------- render
c=S.cycles;c.samples=SP;c.use_denoising=True;c.max_bounces=4;c.transmission_bounces=2;c.adaptive_threshold=.03
S.render.use_persistent_data=True
S.render.resolution_x,S.render.resolution_y=RX,RX*9//16;S.render.image_settings.file_format='PNG'
S.view_settings.look='AgX - Medium High Contrast'
for f in FR:
  fn=os.path.abspath(f'{OUT}/{f:04d}.png')
  if os.path.exists(fn): continue
  t0=time.time();S.frame_set(f);S.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)

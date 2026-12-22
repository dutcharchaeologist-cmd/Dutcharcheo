import bpy,sys,json,numpy as np
from mathutils import Vector
from math import *
a=sys.argv; mode=a[1]; RX=int(a[2]); SP=int(a[3]); STEP=int(a[4])
D=np.load('map.npz');P=json.load(open('pts.json'))
f,top,low,oth=[D[k][::STEP,::STEP] for k in('f','top','low','other')]
H,W=f.shape;U=STEP/100;CX,CY=8.96,7.68
def w(p,z=0): return Vector((p[0]/100-CX,CY-p[1]/100,z))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
BASE=.34
top=.30*np.tanh(top/.30)
top[:int(600/STEP),:int(700/STEP)]*=.55
xs,ys=np.meshgrid(np.arange(W)*U-CX,CY-np.arange(H)*U)
def co(r): 
  z=np.where(f>0,f*(BASE*r+top*(.25+.75*r)),0)+low*(1-f)
  return np.stack([xs,ys,z],-1).reshape(-1,3).astype(np.float32)
me=bpy.data.meshes.new('map')
i=np.arange(W*H).reshape(H,W);q=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],-1).reshape(-1,4)
me.vertices.add(W*H);me.vertices.foreach_set('co',co(1).ravel())
me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32))
me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32))
me.update(calc_edges=True)
for n,v in(('f',f),('oth',oth),('ht',np.clip(top/.3,0,1))):
  at=me.attributes.new(n,'FLOAT','POINT');at.data.foreach_set('value',v.ravel().astype(np.float32))
ob=bpy.data.objects.new('map',me);sc.collection.objects.link(ob)
me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
ob.shape_key_add(name='B');k=ob.shape_key_add(name='flat');k.data.foreach_set('co',co(.03).ravel())
# material
m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links
bs=N.get('Principled BSDF') or next(n for n in N if n.type=='BSDF_PRINCIPLED')
def nd(t,**k):
  n=N.new(t)
  for a_,b in k.items(): setattr(n,a_,b)
  return n
def attr(n): return nd('ShaderNodeAttribute',attribute_name=n).outputs['Fac']
def ramp(src,st):
  r=nd('ShaderNodeValToRGB');e=r.color_ramp.elements
  while len(e)<len(st): e.new(.5)
  for x,(p,c) in zip(e,st): x.position=p;x.color=(*c,1)
  L.new(src,r.inputs[0]);return r.outputs[0]
def mix(fac,A,B):
  x=nd('ShaderNodeMix',data_type='RGBA');L.new(fac,x.inputs[0]);L.new(A,x.inputs[6]);L.new(B,x.inputs[7]);return x.outputs[2]
tc=nd('ShaderNodeTexCoord').outputs['Object']
def noise(scale,det,st=(1,1,1),rot=0):
  mp=nd('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;mp.inputs['Rotation'].default_value=(0,0,rot);L.new(tc,mp.inputs[0])
  n=nd('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=det;L.new(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
wood=noise(1.6,9,(.35,5,1),.12);fine=noise(9,8);grain=noise(40,4)
sea=ramp(wood,[(.3,(.045,.032,.023)),(.52,(.095,.069,.05)),(.72,(.15,.112,.083))])
scr=ramp(noise(2.2,3,(.25,14,1),.6),[(.70,(0,0,0)),(.735,(.10,.08,.06)),(.76,(0,0,0))])
add=nd('ShaderNodeMix',data_type='RGBA',blend_type='ADD');add.inputs[0].default_value=.5;L.new(sea,add.inputs[6]);L.new(scr,add.inputs[7]);sea=add.outputs[2]
dim=ramp(fine,[(.3,(.13,.097,.07)),(.7,(.20,.152,.112))])
sand=ramp(fine,[(.25,(.50,.38,.255)),(.55,(.66,.525,.375)),(.8,(.76,.63,.47))])
col=mix(attr('oth'),sea,dim)
isl=ramp(attr('f'),[(.0,(0,0,0)),(.06,(1,1,1))]);col=mix(isl,col,sand)
wall=ramp(attr('f'),[(.02,(0,0,0)),(.05,(1,.20,.03)),(.16,(.75,.10,.012)),(.32,(.12,.016,.008)),(.5,(0,0,0))])
L.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.62
L.new(wall,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.9;glow=bs.inputs['Emission Strength']
b=nd('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.04
s2=nd('ShaderNodeMath',operation='ADD');L.new(wood,s2.inputs[0]);L.new(fine,s2.inputs[1]);L.new(s2.outputs[0],b.inputs['Height']);L.new(b.outputs[0],bs.inputs['Normal'])
me.materials.append(m)
def emis(name,c,s):
  x=bpy.data.materials.new(name);x.use_nodes=True;p=next(n for n in x.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  p.inputs['Base Color'].default_value=(*c,1);p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=s;p.inputs['Roughness'].default_value=.8;return x
ink=emis('ink',(.80,.64,.44),.16);hot=emis('hot',(1,.33,.05),5)
fo=bpy.data.fonts.load('//g.ttf' if False else __import__('os').path.abspath('g.ttf'))
def text(s,p,size,rot,sp=1.25):
  c=bpy.data.curves.new(s,'FONT');c.body=s;c.font=fo;c.size=size;c.space_character=sp;c.align_x='CENTER';c.extrude=.002
  o=bpy.data.objects.new(s,c);o.location=w(p,.012);o.rotation_euler=(0,0,rot);c.materials.append(ink);sc.collection.objects.link(o);return o
text('Indian Ocean',(235,640),.44,-.35);text('Timor Sea',(800,548),.2,.45)
text('Java',(P['bantam'][0]+120,P['bantam'][1]+92),.27,-.12);text('Bantam',(P['bantam'][0]-68,P['bantam'][1]+12),.26,0,1.1)
text('Shark Bay',(P['sharkbay'][0]-85,P['sharkbay'][1]+30),.27,0,1.1)
# route
A=w(P['sharkbay'],.09)+Vector((-.12,0,0));B=w(P['bantam'],.09)+Vector((-.12,-.12,0))
C1=A+Vector((-1.1,1.1,0));C2=B+Vector((-.3,-2.2,0));n=44
for j in range(n):
  t=j/(n-1);p=(1-t)**3*A+3*(1-t)**2*t*C1+3*(1-t)*t*t*C2+t**3*B
  t2=t+.001;p2=(1-t2)**3*A+3*(1-t2)**2*t2*C1+3*(1-t2)*t2*t2*C2+t2**3*B;d=p2-p
  bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=(.075,.02,.012);o.rotation_euler=(0,0,atan2(d.y,d.x));o.data.materials.append(hot)
  fr=52+int(t*50)
  for g,h in((fr-1,True),(fr,False)): o.hide_render=h;o.keyframe_insert('hide_render',frame=g)
for p,fr in((A,46),(B,102)):
  bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.014,location=p);o=bpy.context.object;o.data.materials.append(hot)
  for g,h in((fr-1,True),(fr,False)): o.hide_render=h;o.keyframe_insert('hide_render',frame=g)
# lights
def light(t,loc,tgt,e,c,**k):
  l=bpy.data.lights.new(t,t);l.energy=e;l.color=c
  for x,y in k.items(): setattr(l,x,y)
  o=bpy.data.objects.new(t,l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
light('SPOT',(-13,9,7.5),(1.0,-.5,0),15000,(1,.83,.64),spot_size=radians(48),spot_blend=.95,shadow_soft_size=.35)
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True
bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.05,.035,.025,1);bg.inputs[1].default_value=.10
# camera
cam=bpy.data.cameras.new('c');co_=bpy.data.objects.new('c',cam);sc.collection.objects.link(co_);sc.camera=co_;cam.lens=42
em=bpy.data.objects.new('t',None);sc.collection.objects.link(em);cn=co_.constraints.new('TRACK_TO');cn.target=em
cam.dof.use_dof=True;cam.dof.focus_object=em;cam.dof.aperture_fstop=.9
for fr,c,t in((1,(-2.2,-11.2,15.6),(-.6,.35,0)),(120,(-3.6,-8.9,12.6),(-1.5,.95,0))):
  co_.location=c;em.location=t;co_.keyframe_insert('location',frame=fr);em.keyframe_insert('location',frame=fr)
kk=me.shape_keys.key_blocks['flat']
for fr,v in((1,1),(8,1),(50,0)): kk.value=v;kk.keyframe_insert('value',frame=fr)
for fr,v in((14,0),(56,1.9)): glow.default_value=v;glow.keyframe_insert('default_value',frame=fr)
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SP;cy.use_denoising=True;cy.max_bounces=3;cy.use_adaptive_sampling=True
sc.render.use_persistent_data=True
sc.render.resolution_x=RX;sc.render.resolution_y=RX*9//16;sc.render.fps=24
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.render.image_settings.file_format='PNG'
import os,time
for fr in (eval(a[5])):
  fn=os.path.abspath(f'{mode}/{fr:04d}.png')
  if os.path.exists(fn): continue
  t0=time.time();sc.frame_set(fr);sc.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',fr,round(time.time()-t0,1),flush=True)

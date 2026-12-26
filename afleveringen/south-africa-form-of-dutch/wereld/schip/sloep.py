# roeisloep met zes roeiers, stuurman en lege watervaten; riemen en roeiers bewegen apart
import sys,os
SK='/home/user/Dutcharcheo/.claude/skills/tda-studio/engine/';HIER=os.path.dirname(os.path.abspath(__file__));sys.argv=['x','--','/tmp/niet.blend','--tex',SK+'schip-texturen']
src=open(SK+'voc_schip.py').read();exec(compile(src[:src.index('# ---------------- romp')],'a','exec'));ex=open(HIER+'/extra.py').read()
S=lambda t:0;ext=lambda t:0;exec(compile(ex[:ex.index('def rol(')],'b','exec'))
bw=open(HIER+'/bouw.py').read();exec(bw[bw.index("KL={"):bw.index("IM={")]);mats={n:bpy.data.materials.new('w '+n) for n in KL}
for n,m in mats.items():
 m.use_nodes=True;q=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');q.inputs['Base Color'].default_value=(*KL[n],1);q.inputs['Roughness'].default_value=.6
# romp: overnaadse gangen. lengte 1.0, breedte .30
L_=1.0;W_=.150;half=lambda s:W_*(1-abs(s)**2.4)**.75;B=M();ob=[]
for sd in(-1,1):
 for g in range(6):
  a0,a1=g/6*1.45,(g+1)/6*1.45+.06;v=[]
  for i in range(25):
   s_=i/24*2-1
   for a_,o in((a0,.004),(a1,.0)):w=half(s_*.985);v.append((s_*.5+(.02*s_*(a_/1.5)),sd*(w*sin(min(a_,1.5)*1.05)+o),.012+.145*(1-cos(min(a_,1.52)))+.040*s_*s_*(a_/1.5)))
  B.add(v,[(i*2,i*2+2,i*2+3,i*2+1) for i in range(24)],'Paneel' if g<5 else 'Noten',0,False)
 B.tube([(s_*.5+.02*s_,sd*(half(s_*.985)*.999+.003),.150+.040*s_*s_) for s_ in np.linspace(-1,1,25)],.0065,'Noten',6)
B.box((0,0,.030),(.40,0,0),(0,.060,0),(0,0,.003),'Noten');B.tube([(-.5,0,.02),(-.52,0,.20)],.010,'Noten');B.tube([(.5,0,.02),(.535,0,.21)],.011,'Noten')
for x in(-.30,-.13,.04,.21,.36):B.box((x,0,.112),(.020,0,0),(0,half(x*2)*.90,0),(0,0,.005),'Rondhout')
for x,y,l in((.13,-.05,0),(.13,.05,0),(.29,0,0),(-.045,-.05,0),(-.045,.05,0)):ton((x,y,.095),.043,.105)
man((-.42,0,.045),h=.25,pose='zit',ri=0,kl='Zwart',hoed='hoed');B.tube([(-.47,0,.20),(-.60,0,.10)],.006,'Rondhout')
romp=B.obj('sloep-romp',mats);ob.append(romp)
for r,x in enumerate((.21,.04,-.13)):
 for sd in(-1,1):
  y=sd*.062;B=M();h=.25;zit=V((x,y,.117))
  # roeier kijkt naar achteren (-x)
  B2=B;man(zit-V((0,0,.30*h-.0)),h=h,pose='zit',ri=180,kl=['Linnen','Blauw','Roest','Oker','Bruin','Grijs'][r*2+(sd>0)],hoed=['muts','hoed','bloot'][(r+(sd>0))%3])
  B.v=[tuple(V(p)-zit) for p in B.v];o=B.obj('roeier_%d_%s'%(r,'b' if sd>0 else 's'),mats);o.location=zit;ob.append(o)
  B=M();hal=.15;bui=.44;B.tube([(0,-sd*hal,0),(0,sd*bui*.72,0)],[.0055,.0075],'Rondhout',7);B.add([(-.004,sd*bui*.70,-.004),(-.004,sd*bui,-.024),(.004,sd*bui,.024),(.004,sd*bui*.70,.004)],[(0,1,2,3)],'Rondhout',0,False);B.box((0,sd*bui*.86,0),(.0035,0,0),(0,sd*bui*.15,0),(0,0,.021),'Rondhout')
  o=B.obj('riem_%d_%s'%(r,'b' if sd>0 else 's'),mats);o.location=(x-.105,sd*(half((x-.105)*2)+.004),.172);ob.append(o)
for o in ob:
 for a in('pl','tx'):
  if a in o.data.attributes:o.data.attributes.remove(o.data.attributes[a])
bpy.ops.export_scene.gltf(filepath=HIER+'/sloep.glb',export_format='GLB',export_apply=True);print('SLOEP',os.path.getsize(HIER+'/sloep.glb')//1024,'kB',len(ob))

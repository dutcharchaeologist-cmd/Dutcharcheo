# schip met veel meer detail, rechtstreeks naar GLB.   python bouw.py UIT.glb [maat van de beelden]
import sys,os
UIT=os.path.abspath(sys.argv[1]);MAAT=int(sys.argv[2]) if len(sys.argv)>2 else 2048
SK='/home/user/Dutcharcheo/.claude/skills/tda-studio/engine/';HIER=os.path.dirname(os.path.abspath(__file__))
sys.argv=['x','--','/tmp/niet.blend','--tex',SK+'schip-texturen'];src=open(SK+'voc_schip.py').read();kop=src[:src.index('# ---------------- materialen')]
exec(compile(kop,'voc_schip','exec'));n0=len(B.f);exec(compile(open(HIER+'/extra.py').read(),'extra','exec'));print('vlakken',n0,'->',len(B.f))
KL={'Goud':(.66,.40,.12),'Brons':(.34,.21,.09),'Zwart':(.025,.024,.024),'Rood':(.40,.03,.02),'Touw':(.27,.19,.115),'Lantaarn':(1,.6,.25),'Vlag oranje':(.86,.27,.025),'Vlag wit':(.82,.79,.70),'Vlag blauw':(.03,.10,.32),'Noten':(.115,.058,.030),'Rondhout':(.36,.215,.11),'Paneel':(.19,.105,.055),'Teer':(.050,.036,.026),
 'IJzer':(.075,.070,.068),'Talg':(.17,.155,.115),'Ton':(.30,.18,.095),'Blok':(.20,.115,.06),'Huid':(.60,.38,.26),'Haar':(.13,.075,.035),'Vilt':(.045,.038,.034),'Linnen':(.68,.62,.50),'Blauw':(.065,.115,.215),'Bruin':(.155,.092,.052),'Oker':(.46,.30,.115),'Roest':(.38,.10,.045),'Grijs':(.24,.23,.21)}
IM={'Romp':'eik','Dek':'eik','Zeil':'zeil','Spiegel':'spiegel','Fries':'fries'};mats={n:bpy.data.materials.new('w '+n) for n in list(KL)+list(IM)}
import subprocess
def norm(naam,bron,sterkte,maat):   # hoogte -> normaalkaart
 f=HIER+'/n_%s.png'%naam
 im=bpy.data.images.load(bron);im.colorspace_settings.name='Non-Color';s=min(1,maat/max(im.size));im.scale(int(im.size[0]*s),int(im.size[1]*s));w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)[...,:3].mean(2)
 for _ in range(1):a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
 dx=(np.roll(a,-1,1)-np.roll(a,1,1))*sterkte;dy=(np.roll(a,-1,0)-np.roll(a,1,0))*sterkte;l=1/np.sqrt(dx*dx+dy*dy+1);o=np.ones((h,w,4),np.float32);o[...,0]=-dx*l*.5+.5;o[...,1]=-dy*l*.5+.5;o[...,2]=l*.5+.5
 q=bpy.data.images.new('n_'+naam,w,h);q.colorspace_settings.name='Non-Color';q.pixels.foreach_set(o.ravel());q.filepath_raw=f;q.file_format='PNG';q.save();return q
HO={'eik':(TEX+'/eik.jpg',5.5),'zeil':(TEX+'/zeil.jpg',4.0),'spiegel':(TEX+'/spiegel_hoogte.jpg',7.),'fries':(TEX+'/fries_hoogte.jpg',7.)};BI={};NI={}
for k in HO:
 im=bpy.data.images.load(TEX+'/'+k+'.jpg',check_existing=False);s=min(1,MAAT/max(im.size));im.scale(int(im.size[0]*s),int(im.size[1]*s));BI[k]=im;NI[k]=norm(k,*HO[k],MAAT)
for n,m in mats.items():
 m.use_nodes=True;nt=m.node_tree;p=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value={'Huid':.55,'Teer':.38,'Noten':.45,'Rondhout':.42,'Paneel':.45,'Romp':.50,'Dek':.72,'Zeil':.88,'IJzer':.42,'Zwart':.5}.get(n,.8)
 if n in IM:
  k=IM[n];uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UV';t=nt.nodes.new('ShaderNodeTexImage');t.image=BI[k];nt.links.new(uv.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],p.inputs['Base Color'])
  t2=nt.nodes.new('ShaderNodeTexImage');t2.image=NI[k];nt.links.new(uv.outputs[0],t2.inputs[0]);nm=nt.nodes.new('ShaderNodeNormalMap');nm.uv_map='UV';nt.links.new(t2.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],p.inputs['Normal'])
 else:p.inputs['Base Color'].default_value=(*KL[n],1)
 if n in('Goud','Brons','IJzer'):p.inputs['Metallic'].default_value={'Goud':.85,'Brons':.8,'IJzer':.55}[n];p.inputs['Roughness'].default_value={'Goud':.30,'Brons':.36,'IJzer':.48}[n]
 if n=='Lantaarn':p.inputs['Emission Color'].default_value=(1,.55,.2,1);p.inputs['Emission Strength'].default_value=1.6
ship=B.obj('VOC-schip',mats)
F.uv=[(a,0) for a in F.a];flag=F.obj('VOC-vlag',mats)
for o in(ship,flag):
 bpy.context.view_layer.objects.active=o;me=o.data;q=np.empty(len(me.vertices)*2,np.float32);me.attributes['tx'].data.foreach_get('vector',q);q=q.reshape(-1,2);u=me.uv_layers.new(name='UV');l=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',l);u.data.foreach_set('uv',q[l].ravel())
 for a in('pl','tx'):me.attributes.remove(me.attributes[a])
bpy.ops.export_scene.gltf(filepath=UIT,export_format='GLB',export_apply=True,export_image_format='JPEG',export_jpeg_quality=88,export_tangents=False);print('OK',os.path.getsize(UIT)//1024,'kB')

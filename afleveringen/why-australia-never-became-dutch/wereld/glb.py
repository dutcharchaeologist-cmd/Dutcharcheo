import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
with bpy.data.libraries.load('/home/user/Dutcharcheo/.claude/skills/tda-studio/templates/Schip.blend') as (a,b):b.objects=['VOC-schip','VOC-vlag']
T='/home/user/Dutcharcheo/.claude/skills/tda-studio/engine/schip-texturen/'
KL={'Goud':(.62,.38,.12),'Brons':(.30,.18,.08),'Zwart':(.03,.03,.03),'Rood':(.42,.03,.02),'Touw':(.24,.17,.10),'Raam':(.9,.55,.2),'Lantaarn':(1,.6,.25),'Vlag oranje':(.85,.28,.03),'Vlag rood':(.55,.03,.03),'Vlag wit':(.8,.77,.68),'Vlag blauw':(.03,.10,.32),'Noten':(.10,.05,.025),'Rondhout':(.34,.20,.10),'Paneel':(.16,.09,.05),'Groen':(.04,.13,.09),'Teer':(.05,.035,.025)}
IM={'Romp':'eik.jpg','Dek':'eik.jpg','Zeil':'zeil.jpg','Spiegel':'spiegel.jpg','Fries':'fries.jpg'}
for o in b.objects:
    S.collection.objects.link(o);me=o.data
    if 'tx' in me.attributes:
        q=np.empty(len(me.vertices)*2,np.float32);me.attributes['tx'].data.foreach_get('vector',q);q=q.reshape(-1,2);u=me.uv_layers.new(name='UV');l=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',l);u.data.foreach_set('uv',q[l].ravel())
    for i,m in enumerate(me.materials):
        n=m.name.replace('VOC ','').split('.')[0];k=bpy.data.materials.new('w '+n);k.use_nodes=True;p=next(x for x in k.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.6
        if n in IM:
            t=k.node_tree.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(T+IM[n]);s=1024/max(im.size);im.scale(int(im.size[0]*s),int(im.size[1]*s));t.image=im;k.node_tree.links.new(t.outputs[0],p.inputs['Base Color'])
        else:p.inputs['Base Color'].default_value=(*KL.get(n,(.3,.2,.1)),1)
        if n in('Goud','Brons'):p.inputs['Metallic'].default_value=.7;p.inputs['Roughness'].default_value=.35
        if n in('Raam','Lantaarn'):p.inputs['Emission Color'].default_value=(1,.55,.2,1);p.inputs['Emission Strength'].default_value=1.2
        print(n,end=' ');me.materials[i]=k
bpy.ops.export_scene.gltf(filepath='schip.glb',export_format='GLB',export_apply=True,export_image_format='JPEG');print('OK')

# kijkmodel.py : welke voorwerpen zitten er in een vrij model (zonder scripts uit te voeren)
import bpy,sys
for p in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(p,link=False) as (a,b):b.objects=a.objects
    print('==',p.split('/')[-1]);n=0
    for o in b.objects:
        if o is None:continue
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in sorted(b.objects,key=lambda o:o.name):
        if n<45:print('%-34s %-9s ouder=%-20s plek=%s maat=%s'%(o.name,o.type,o.parent.name if o.parent else '-',tuple(round(x,2) for x in o.matrix_world.translation),tuple(round(x,2) for x in o.dimensions)),len(o.data.polygons) if o.type=='MESH' else '')
        n+=1
    print(n,'voorwerpen;',[m.name for m in bpy.data.materials][:14])

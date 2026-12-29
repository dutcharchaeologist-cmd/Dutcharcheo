# kijkkanon.py : onderdelen en maten van het kanonmodel
import bpy
from mathutils import Vector as V
P=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/ph/');bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(P+'cannon_01/cannon_01_4k.blend',link=False) as (a,b):b.objects=[n for n in a.objects if n.startswith('cannon_01') and 'ball' not in n]
for o in b.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in b.objects:
    if o.type!='MESH':print(o.name,o.type,tuple(round(x,3) for x in o.location));continue
    c=[o.matrix_world@v.co for v in o.data.vertices];print(o.name,'ouder',o.parent.name if o.parent else None,'loc',tuple(round(x,3) for x in o.location),'rot',tuple(round(x,3) for x in o.rotation_euler),'min',tuple(round(min(p[i] for p in c),3) for i in range(3)),'max',tuple(round(max(p[i] for p in c),3) for i in range(3)),'mod',[m.type for m in o.modifiers],len(c))
br=next(o for o in b.objects if 'barrel' in o.name);c=[br.matrix_world@v.co for v in br.data.vertices]
import math
zc=sum(p.z for p in c)/len(c);h={}
for p in c:h.setdefault(round(p.y/.04)*.04,[]).append((abs(p.x),p.z))
for y in sorted(h):print('y %.2f  x max %.3f  z %.3f..%.3f  n %d'%(y,max(q[0] for q in h[y]),min(q[1] for q in h[y]),max(q[1] for q in h[y]),len(h[y])))

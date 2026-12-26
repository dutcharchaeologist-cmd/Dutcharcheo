"""Shipwrecks on the sea floor, things to record there, and sea life. Holland, 17th century.
Usage: python wreck.py <out.glb> [--cache folder] [--only name,name]
With --cache every model is kept in that folder: --only builds just those again (no glb), without --only everything that is missing is built and the glb is put together. Then:
  gltf-transform quantize out.glb ../assets/wreck.glb --quantize-position 14 --quantize-normal 8 --quantize-color 8
  python home_pack.py ../assets/wreck.glb
Pictures: python wreck_tex.py ../assets/tex"""
import wreck_kit
from wreck_kit import *
from wreck_hulls import *
from wreck_things import *
from wreck_life import *
if __name__ == '__main__':
    a = sys.argv; arg = lambda n: a[a.index(n) + 1] if n in a else None; C = wreck_kit.CACHE = arg('--cache'); only = arg('--only'); reset()
    if C: os.makedirs(C, exist_ok=True)
    for n in only.split(',') if only else [n for n in MODELS if not (C and os.path.exists(f'{C}/{n}.blend'))]: MODELS[n](); print('built', n, next(o['tris'] for o in OUT if o.name == n), flush=True)
    if not only:
        if C:
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            OUT.clear()
            for n in MODELS:
                with bpy.data.libraries.load(f'{C}/{n}.blend') as (src, dst): dst.objects = list(src.objects)
                o = dst.objects[0]; o.name = n; bpy.context.collection.objects.link(o); OUT.append(o)
                for s in o.material_slots: s.material = bpy.data.materials.get(s.material.name.split('.')[0]) or s.material
        export(OUT, a[1]); t = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT}; print('tris', sum(t.values()), t)

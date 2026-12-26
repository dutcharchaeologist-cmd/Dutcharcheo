"""The inn, the canal house and life in the street, Holland about 1650.
Usage: python home.py <out.glb> [--cache folder] [--only name,name] [--part inn|rooms|street|animals]
With --cache every model is kept in that folder: --only builds just those names again (no glb is written), without --only everything that is missing is built and the glb is put together.
--part writes a glb with the models of one place only, for when the game wants to load less at once.
Then pack, and paint the coats (the shapes for that lie in the cache folder):
  gltf-transform quantize out.glb ../assets/home.glb --quantize-position 14 --quantize-normal 8 --quantize-color 8
  python home_pack.py ../assets/home.glb; python home_tex.py ../assets/tex; python home_fur.py <cache folder> ../assets/tex"""
from home_kit import *
from home_inn import *
from home_rooms import *
from home_street import *
from home_animals import *
if __name__ == '__main__':
    import home_kit; a = sys.argv; arg = lambda n: a[a.index(n) + 1] if n in a else None; CACHE = home_kit.CACHE = arg('--cache'); only, part = arg('--only'), arg('--part'); reset()
    if part: MODELS = {n: f for n, f in MODELS.items() if f.__module__ == 'home_' + part}
    if CACHE: os.makedirs(CACHE, exist_ok=True)
    for n in only.split(',') if only else [n for n in MODELS if not (CACHE and os.path.exists(f'{CACHE}/{n}.blend'))]: MODELS[n](); print('built', n, flush=True)
    if not only:
        if CACHE:
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            OUT.clear()
            for n in MODELS:
                with bpy.data.libraries.load(f'{CACHE}/{n}.blend') as (src, dst): dst.objects = list(src.objects)
                o = dst.objects[0]; o.name = n; bpy.context.collection.objects.link(o); OUT.append(o)
                for s in o.material_slots: s.material = bpy.data.materials.get(s.material.name.split('.')[0]) or s.material
        export(OUT, a[1]); t = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT}; print('tris', sum(t.values()), t)

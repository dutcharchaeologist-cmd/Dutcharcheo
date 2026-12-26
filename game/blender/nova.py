"""The winter on Nova Zembla, 1596 to 1597: the house of driftwood, what stood in it, the ice, the open boat.
Usage: python nova.py <out.glb> [--cache folder] [--only name,name]
With --cache every model is kept in that folder: --only builds just those again (no glb is written), without --only whatever is missing is built and the glb is put together.
Then pack: gltf-transform quantize out.glb ../assets/nova.glb --quantize-position 14 --quantize-normal 8 --quantize-color 8; python nova_pack.py ../assets/nova.glb
Pictures: python nova_tex.py ../assets/tex"""
from nova_kit import *
import nova_kit
from nova_house import *
from nova_inside import *
from nova_out import *
if __name__ == '__main__':
    a = sys.argv; arg = lambda n: a[a.index(n) + 1] if n in a else None; C = CACHE[0] = arg('--cache'); only = arg('--only'); reset()
    if C: os.makedirs(C, exist_ok=True)
    for n in only.split(',') if only else [n for n in MODELS if not (C and os.path.exists(f'{C}/{n}.blend'))]:
        MODELS[n](); o = OUT[-1]; b = [Vector(c) for c in o.bound_box]; lo, hi = [min(q[i] for q in b) for i in range(3)], [max(q[i] for q in b) for i in range(3)]; print(f'{n}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris, x {lo[0]:.2f}..{hi[0]:.2f} y {lo[2]:.2f}..{hi[2]:.2f} z {-hi[1]:.2f}..{-lo[1]:.2f}', flush=True)
    if not only:
        if C:
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            OUT.clear()
            for n in MODELS:
                with bpy.data.libraries.load(f'{C}/{n}.blend') as (src, dst): dst.objects = list(src.objects)
                o = dst.objects[0]; o.name = n; bpy.context.collection.objects.link(o); OUT.append(o)
                for s in o.material_slots: s.material = bpy.data.materials.get(s.material.name.split('.')[0]) or s.material
        export(OUT, a[1]); print('models', len(OUT), 'tris', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT))

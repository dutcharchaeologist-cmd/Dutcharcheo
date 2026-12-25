"""Pictures of one person from the game in even light, plus the bare geometry, as a base for photo-like clothes and skin.
Usage: python folk_views.py <name> <out folder>    writes name_body.png (front, back, both sides), name_head.png (side, front, side), name.json (where each view sits) and name.npz"""
import bpy, sys, math, os, numpy as np
from mathutils import Vector
n, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/'); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=G + f'folk/{n}.glb'); sc = bpy.context.scene; ob = next(o for o in sc.objects if o.type == 'MESH' and o.name.startswith(n))
for o in list(sc.objects):
    if o.type == 'MESH' and o is not ob: bpy.data.objects.remove(o)
me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(ob.matrix_world); me.calc_loop_triangles(); names = [m.name for m in me.materials]
hairy = {i for i, m in enumerate(names) if 'strand' in m}; T = [t for t in me.loop_triangles if t.material_index not in hairy]
P = np.array([v.co for v in me.vertices], np.float32); N = np.array([l.normal for l in me.corner_normals] if hasattr(me.corner_normals[0], 'normal') else [c.vector for c in me.corner_normals], np.float32); U = np.array([u.uv for u in me.uv_layers[0].data], np.float32); C = np.array([c.color for c in me.color_attributes[0].data], np.float32); dom = me.color_attributes[0].domain
L = np.array([t.loops for t in T]); V = np.array([t.vertices for t in T]); np.savez_compressed(f'{out}/{n}.npz', p=P[V], n=N[L], uv=U[L], col=C[L] if dom == 'CORNER' else C[V], mat=np.array([t.material_index for t in T]), names=np.array(names))
bpy.data.objects.remove(ob); bare = bpy.data.objects.new('bare', me); sc.collection.objects.link(bare); import bmesh
b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in hairy], context='FACES'); b.to_mesh(me); b.free()
for m in me.materials:
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); s = t.nodes.new('ShaderNodeBsdfPrincipled'); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(G + f'tex/hd/folk/{n}.webp', check_existing=True); s.inputs['Roughness'].default_value = .9; t.links.new(i.outputs[0], s.inputs[0]); t.links.new(s.outputs[0], o.inputs[0])
    k = t.nodes.new('ShaderNodeTexImage'); k.image = bpy.data.images.load(G + f'tex/hd/folk/{n}_n.webp', check_existing=True); k.image.colorspace_settings.name = 'Non-Color'; q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(k.outputs[0], q.inputs[1]); t.links.new(q.outputs[0], s.inputs['Normal'])
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .8, .8, 1)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sun = bpy.data.lights.new('s', 'SUN'); sun.energy = .6; sun.angle = 2; so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.view_settings.view_transform = 'Standard'
X = P[V].reshape(-1, 3); yc = float(X[:, 1].min() + X[:, 1].max()) / 2; W = 2 * float(np.abs(X[:, 0]).max()) + .05; D = float(np.ptp(X[:, 1])) + .05; H = 2.0; lay = {}
def shot(name, views, tall, cz, px):
    """views: angle, centre along y, width in metres. All next to each other in one picture."""
    ims, x0, full, py = [], 0, sum(v[2] for v in views), round(px * tall / sum(v[2] for v in views)); lay[name] = dict(tall=tall, cz=cz, wide=full, views=[])
    for a, cy, wide in views:
        lay[name]['views'].append(dict(a=a, cy=cy, wide=wide, x=x0 / full)); x0 += wide; w1 = round(px * wide / full); a = math.radians(a); d = Vector((math.sin(a), -math.cos(a), 0)); co.location = Vector((0, cy * abs(math.sin(a)), cz)) + d * 5; co.rotation_euler = (math.pi / 2, 0, a); so.rotation_euler = (math.radians(45), 0, a); cam.ortho_scale = max(wide, tall); sc.render.resolution_x, sc.render.resolution_y = w1, py; f = os.path.abspath(f'{out}/_{n}.png'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f, check_existing=False); ims.append(np.array(i.pixels[:], np.float32).reshape(py, w1, 4)[::-1]); bpy.data.images.remove(i); os.remove(f)
    q = np.concatenate(ims, 1); i = bpy.data.images.new('o', q.shape[1], q.shape[0]); i.pixels = q[::-1].ravel(); i.filepath_raw = os.path.abspath(f'{out}/{n}_{name}.png'); i.file_format = 'PNG'; i.save()
r = min((1, 4 / 3, 16 / 9), key=lambda r: abs(r - 2 * (W + D) / H) + (9 if 2 * (W + D) / H > r + .02 else 0)); e = max(0, r * H - 2 * (W + D)) / 4; shot('body', ((0, 0, W + e), (180, 0, W + e), (90, yc, D + e), (-90, yc, D + e)), H, .97, 1400)
E = X.reshape(-1, 3, 3)[np.isin([names[t.material_index] for t in T], ['eye'])].reshape(-1, 3).mean(0); shot('head', ((90, .05, .311), (0, 0, .311), (-90, .05, .311)), .40, float(E[2]) - .01, 1400)
import json; json.dump(dict(lay, aspect=round(r, 2)), open(f'{out}/{n}.json', 'w')); print(n, 'eyes', E.round(3), names, 'ratio', round(r, 2), 'width', round(W, 2), 'depth', round(D, 2))

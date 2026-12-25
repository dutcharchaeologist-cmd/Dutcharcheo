"""Small modelling kit on top of Blender (bpy). Everything is written in game axes: x = port, y = up, z = bow."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

V = lambda *a: Vector(a)
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a, b: min(b, max(a, x))
def ss(x):
    x = clamp(x, 0, 1); return x * x * (3 - 2 * x)
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    S = Matrix.Diagonal((s, s, s, 1)) if not hasattr(s, '__len__') else Matrix.Diagonal((*s, 1))
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ S

PLAIN = {'brick', 'brick2', 'brick3', 'plaster', 'stone', 'tiles', 'tiles2', 'thatch', 'clap'}
SOFT = {'skin': .74, 'hair': .45, 'cloth': .45, 'sail': .82, 'trim': .3, 'plaster': .3}
class Kit:
    def __init__(self, seed=1):
        self.v, self.f, self.m, self.k, self.uv, self.smooth, self.mats, self.wt = [], [], [], [], [], [], [], []
        self.tag = None  # point -> {bone: weight}, for figures with a skeleton
        self.r = random.Random(seed)
    def mat(self, n):
        if n not in self.mats: self.mats.append(n)
        return self.mats.index(n)
    def raw(self, verts, faces, mat, var=1.0, uvs=None, M=None, smooth=True, jitter=0.0, grain=None):
        if mat in PLAIN: grain = None; jitter = 0
        o = len(self.v); mi = self.mat(mat)
        P = [M @ Vector(p) for p in verts] if M else [Vector(p) for p in verts]
        flip = M is not None and M.to_3x3().determinant() < 0
        self.v += P; self.wt += [self.tag(p) if self.tag else None for p in P]; j = var * (1 + self.r.uniform(-jitter, jitter)); off = (self.r.random() * 7, self.r.random() * 7)
        for n, f in enumerate(faces):
            ff = f[::-1] if flip else f
            if uvs: u = [uvs[i] for i in ff]
            else:  # box projection in metres, grain along the longest direction
                a, b, c = P[ff[0]], P[ff[1]], P[ff[2]]; nn = (b - a).cross(c - a); ax = max(range(3), key=lambda q: abs(nn[q])); q = [(1, 2), (0, 2), (0, 1)][ax]
                if grain is not None and q[0] == grain: q = (q[1], q[0])
                if grain is None and ax == 1: q = (2, 0)
                if grain is None and ax == 2: q = (1, 0)
                if mat in PLAIN: off = (0, 0)
                u = [(P[i][q[1]] / 2 + off[0], P[i][q[0]] / 2 + off[1]) for i in ff]
                if grain is not None: u = [(P[i][grain] / 2 + off[0], P[i][q[0] if q[1] == grain else q[1]] / 2 + off[1]) for i in ff]
            self.f.append([i + o for i in ff]); self.m.append(mi); self.k.append(j); self.uv.append(u); self.smooth.append(smooth)
    def grid(self, fn, nu, nv, mat, out=None, var=1.0, uv=None, jitter=0.0, M=None):
        P = [Vector(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
        F = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]
        if out is not None:
            s = 0
            for f in F:
                a, b, c, d = (P[i] for i in f); n = (c - a).cross(d - b); o = out((a + c) / 2) if callable(out) else Vector(out); s += n.dot(o)
            if s < 0: F = [f[::-1] for f in F]
        off = (self.r.random() * 5, self.r.random() * 5)
        U = [((uv(i / nu, j / nv, P[j * (nu + 1) + i])[0] + off[0], uv(i / nu, j / nv, P[j * (nu + 1) + i])[1] + off[1]) if uv else (P[j * (nu + 1) + i].z / 2 + off[0], (P[j * (nu + 1) + i].y + P[j * (nu + 1) + i].x) / 2 + off[1])) for j in range(nv + 1) for i in range(nu + 1)]
        self.raw(P, F, mat, var, U, M, True, jitter)
    def bm(self, b, mat, M=None, var=1.0, smooth=True, jitter=0.0, grain=None):
        b.verts.ensure_lookup_table(); b.verts.index_update()
        self.raw([v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces], mat, var, None, M, smooth, jitter, grain); b.free()
    def box(self, w, h, d, mat, M=None, bev=.015, var=1.0, jitter=.06, grain=None, seg=1, cut=0):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(w, h, d), verts=b.verts)
        if cut:
            dims = (w, h, d); ax = dims.index(max(dims)); es = [e for e in b.edges if abs((e.verts[0].co - e.verts[1].co)[ax]) > dims[ax] * .9]
            bmesh.ops.subdivide_edges(b, edges=es, cuts=cut, use_grid_fill=True)
        be = min(bev, min(w, h, d) * .32)
        if be > .002: bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5], offset=be, segments=seg, profile=.5, affect='EDGES')
        if grain is None: grain = (w, h, d).index(max(w, h, d))
        if M is not None:  # carry the grain direction through the rotation
            g = M.to_3x3() @ Vector([1 if i == grain else 0 for i in range(3)]); grain = max(range(3), key=lambda i: abs(g[i]))
        self.bm(b, mat, M, var, True, jitter, grain)
    def lathe(self, prof, n, mat, M=None, var=1.0, jitter=.04, arc=math.tau, uvs=1.0):
        full = arc > 6.2; P, F, U = [], [], []; L = 0
        for j, (r, y) in enumerate(prof):
            if j: L += math.hypot(r - prof[j - 1][0], y - prof[j - 1][1])
            for i in range(n + 1):
                a = i / n * arc; P.append((math.cos(a) * r, y, -math.sin(a) * r)); U.append((L / 2 * uvs, i / n * max(1, round(max(p[0] for p in prof) * 3)) * uvs))
        for j in range(len(prof) - 1):
            for i in range(n): a = j * (n + 1) + i; F.append([a, a + 1, a + n + 2, a + n + 1])
        F = [f for f in F if len({tuple(round(c, 5) for c in P[i]) for i in f}) > 2]
        self.raw(P, F, mat, var, U, M, True, jitter)
    def tube(self, pts, r, mat, n=8, r1=None, var=1.0, caps=True, M=None, jitter=.03, sq=1.0):
        pts = [Vector(p) for p in pts]; r1 = r if r1 is None else r1; P, F, U = [], [], []; N = len(pts); L = 0; prev = None
        for j, p in enumerate(pts):
            t = (pts[min(j + 1, N - 1)] - pts[max(j - 1, 0)]).normalized()
            if prev is None: a = t.orthogonal().normalized() if abs(t.y) > .95 else t.cross(V(0, 1, 0)).normalized()
            else: a = (prev - t * prev.dot(t)).normalized()
            prev = a; b = t.cross(a); q = lerp(r, r1, j / (N - 1)) if not callable(r) else r(j / (N - 1))
            if j: L += (p - pts[j - 1]).length
            for i in range(n + 1): w = i / n * math.tau; P.append(p + a * math.cos(w) * q + b * math.sin(w) * q * sq); U.append((L / 2, i / n * .5))
        for j in range(N - 1):
            for i in range(n): k = j * (n + 1) + i; F.append([k, k + 1, k + n + 2, k + n + 1])
        if caps:
            F.append(list(range(n))[::-1]); o = (N - 1) * (n + 1); F.append([o + i for i in range(n)])
        F = [f for f in F if len(set(f)) > 2]; self.raw(P, F, mat, var, U, M, True, jitter)
    def rod(self, a, b, r, mat, r1=None, n=8, **k): self.tube([a, b], r, mat, n, r1, **k)
    def ball(self, r, mat, M=None, seg=12, var=1.0, jitter=.02):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=max(4, seg * 2 // 3), radius=r); self.bm(b, mat, M, var, True, jitter)
    def torus(self, R, r, mat, M=None, n=20, k=8, var=1.0, arc=math.tau):
        self.tube([(math.cos(a) * R, 0, math.sin(a) * R) for a in [i / n * arc for i in range(n + 1)]], r, mat, k, var=var, M=M, caps=arc < 6.2)
    def poly(self, pts, d, mat, M=None, bev=.01, var=1.0, grain=None, jitter=.05):
        """Flat outline (x, y) with thickness d along z, bevelled."""
        b = bmesh.new(); vs = [b.verts.new((x, y, -d / 2)) for x, y in pts]; f = b.faces.new(vs); e = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, 0, d), verts=[q for q in e['geom'] if isinstance(q, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if bev: bmesh.ops.bevel(b, geom=[x for x in b.edges if x.calc_face_angle(0) > .9], offset=bev, segments=1, profile=.5, affect='EDGES')
        self.bm(b, mat, M, var, True, jitter, grain)
    def blob(self, balls, mat, M=None, res=.05, tris=1500, var=1.0, smooth=0):
        """Organic shape from metaballs: list of (x, y, z, r[, sx, sy, sz])."""
        mb = bpy.data.metaballs.new('mb'); mb.resolution = mb.render_resolution = res; mb.threshold = .6; ob = bpy.data.objects.new('mb', mb); bpy.context.collection.objects.link(ob)
        for q in balls:
            x, y, z, r = q[:4]; e = mb.elements.new(type='ELLIPSOID' if len(q) > 4 else 'BALL'); e.co = (x, y, z); e.radius = r * 1.55
            if len(q) > 4: e.size_x, e.size_y, e.size_z = q[4:7]
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob); o2 = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o2)
        me.calc_loop_triangles(); n = len(me.loop_triangles)
        if smooth: s = o2.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .5
        if n > tris: d = o2.modifiers.new('d', 'DECIMATE'); d.ratio = tris / n
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o2.evaluated_get(dg)); bpy.data.objects.remove(o2)
        self.raw([v.co.copy() for v in me2.vertices], [list(p.vertices) for p in me2.polygons], mat, var, None, M, True); bpy.data.meshes.remove(me2)

    def build(self, name, ao=True, dist=2.2, ground=None, samples=40, angle=38, power=1.15, floor=.16, flat=None, bones=None):
        """Blender mesh with materials, uv and baked ambient occlusion in the vertex colours."""
        me = bpy.data.meshes.new(name); me.from_pydata([(p.x, -p.z, p.y) for p in self.v], [], self.f)
        # flat = {material: colour}: colours go into the vertices and one material is enough. Materials not in flat keep their own.
        names = self.mats if flat is None else ['folk'] + [n for n in self.mats if n not in flat]; idx = self.m if flat is None else [names.index(self.mats[i]) if self.mats[i] in names else 0 for i in self.m]
        for n in names: me.materials.append(bpy.data.materials.get(n) or newmat(n))
        me.polygons.foreach_set('material_index', idx); me.polygons.foreach_set('use_smooth', self.smooth)
        u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', [c for f in self.uv for q in f for c in q])
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); me.set_sharp_from_angle(angle=math.radians(angle))
        col = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); me.color_attributes.active_color = col
        nl = len(me.loops); a = np.ones(nl, np.float32)
        if ao:
            sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = dist; g = None
            if ground is not None:
                gm = bpy.data.meshes.new('g'); R = 60; gm.from_pydata([(-R, -R, ground), (R, -R, ground), (R, R, ground), (-R, R, ground)], [], [[0, 1, 2, 3]]); g = bpy.data.objects.new('g', gm); bpy.context.collection.objects.link(g)
            bpy.context.view_layer.update()
            for o in bpy.context.view_layer.objects:
                if o: o.select_set(o == ob); o.hide_render = o not in (ob, g)  # other models at the same spot must not cast shadow
            bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); c = np.empty(nl * 4, np.float32); col.data.foreach_get('color', c); a = np.clip(c.reshape(-1, 4)[:, 0], 0, 1)
            for o in bpy.data.objects: o.hide_render = False
            if g: bpy.data.objects.remove(g)
        li = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', li)
        # average per vertex to remove bake noise, and keep faces and cloth light
        s = np.bincount(li, a, len(me.vertices)) / np.maximum(1, np.bincount(li, minlength=len(me.vertices))); a = .5 * a + .5 * s[li]
        mats = np.repeat(np.array(self.m), [len(f) for f in self.f]); soft = np.array([SOFT.get(n, 0) for n in self.mats], np.float32)[mats]; a = soft + (1 - soft) * a
        var = np.repeat(np.array(self.k, np.float32), [len(f) for f in self.f]); a = floor + (1 - floor) * np.power(a, power); a = np.clip(a * var * .86, 0, 1)
        warm = np.stack([a, a * (.94 + .06 * a), a * (.87 + .13 * a), np.ones(nl)], 1).astype(np.float32)
        if flat is not None: warm[:, :3] *= np.array([flat.get(n, (1, 1, 1)) for n in self.mats], np.float32)[mats]
        col.data.foreach_set('color', np.clip(warm, 0, 1).reshape(-1))
        if bones: return skin(ob, self.wt, bones)
        return ob

def skin(ob, wt, bones):
    """Skeleton whose bones all point straight up, so every joint starts without rotation in the game."""
    ar = bpy.data.armatures.new(ob.name + '_rig'); rig = bpy.data.objects.new(ob.name, ar); ob.name += '_mesh'; rig.name = ob.name[:-5]; bpy.context.collection.objects.link(rig); bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, parent) in bones.items(): e = ar.edit_bones.new(n); e.head = (p[0], -p[2], p[1]); e.tail = (p[0], -p[2], p[1] + .08); e.roll = 0; e.parent = ar.edit_bones.get(parent) if parent else None
    bpy.ops.object.mode_set(mode='OBJECT'); g = {n: ob.vertex_groups.new(name=n) for n in bones}
    for i, w in enumerate(wt):
        t = sum(w.values())
        for n, x in w.items():
            if x / t > .02: g[n].add([i], x / t, 'REPLACE')
    ob.parent = rig; m = ob.modifiers.new('rig', 'ARMATURE'); m.object = rig; return rig
COL = dict(oak=(.40, .22, .10), bottom=(.62, .56, .42), dark=(.035, .025, .02), paint=(.05, .16, .09), gold=(.80, .48, .10), deck=(.62, .43, .24), iron=(.06, .07, .08), red=(.45, .06, .04), rope=(.36, .27, .16), glass=(.9, .62, .25), spar=(.55, .34, .15), inner=(.42, .15, .08), stern=(.05, .16, .09), lamp=(1, .8, .4), white=(.85, .8, .7), black=(.01, .008, .006))
def newmat(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF'); c = COL.get(n, (.6, .6, .6)); vc = m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*c, 1); m.node_tree.links.new(vc.outputs[0], mx.inputs[7]); m.node_tree.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .35 if n == 'gold' else .7; return m
def hang(pics):
    """Give materials their picture, for previews only: call it after export()."""
    for n, f in pics.items():
        m = bpy.data.materials.get(n)
        if not m: continue
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f)); mx = next(q for q in m.node_tree.nodes if q.type == 'MIX'); m.node_tree.links.new(t.outputs[0], mx.inputs[6])
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def export(objs, path):
    bpy.context.view_layer.update()
    objs = objs + [c for o in objs for c in o.children]
    for o in bpy.context.view_layer.objects:
        if o: o.select_set(o in objs)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_skins=True, export_def_bones=False, export_apply=False, export_extras=False)
def preview(path, cam, look, size=(1100, 700), samples=24, fov=45, sun=(.9, .25, .5)):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.resolution_x, s.render.resolution_y = size; s.view_settings.view_transform = 'AgX'
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.5, .62, .78, 1); bg.inputs[1].default_value = .8
    out = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    b = lambda p: Vector((p[0], -p[2], p[1])); c = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); l = bpy.data.objects.get('sun') or bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    for o in (c, l):
        if o.name not in bpy.context.collection.objects: bpy.context.collection.objects.link(o)
    c.location = b(cam); c.rotation_euler = (b(look) - b(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(fov); l.data.energy = 4; l.data.angle = .03; l.rotation_euler = (-b(V(*sun) if False else sun)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c; s.render.filepath = path; bpy.ops.render.render(write_still=True)

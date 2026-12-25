"""Realistic people in 17th-century dress. Usage: MPFB=.../mpfb2 python people.py <name> <out dir> [preview]
Anatomy from body.py. Clothes are draped with Blender's cloth simulation, then everything is baked to one picture per person
(colour with contact shadow, and a normal map with the folds), so the game only needs a light mesh."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from body import *
from mathutils.bvhtree import BVHTree
np.seterr(all='ignore'); rng = np.random.default_rng(1)
def hexc(h): f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4; return np.array([f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)])
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * np.asarray(k)[..., None]
gs = lambda P, c, r: np.exp(-(((P - np.array(c)) / np.array(r)) ** 2).sum(-1))
def noise(P, f, seed=0):  # smooth value noise, -1..1
    Q = P * f + seed * 17.13 + 100; I = np.floor(Q).astype(np.int64); F = Q - I; F = F * F * (3 - 2 * F); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = (I[:, 0] + a) * 374761393 + (I[:, 1] + b) * 668265263 + (I[:, 2] + c) * 2147483647 + seed * 1274126177; h = (h ^ (h >> 13)) * 1274126177; h = (h ^ (h >> 16)) & 0xffffff
                o = o + (h / 0xffffff * 2 - 1) * (F[:, 0] if a else 1 - F[:, 0]) * (F[:, 1] if b else 1 - F[:, 1]) * (F[:, 2] if c else 1 - F[:, 2])
    return o
fbm = lambda P, f, s=0, n=4: sum(noise(P, f * 2 ** i, s + i) / 2 ** i for i in range(n)) / 1.6
toB = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
toG = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
def co(ob): a = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', a); return toG(a.reshape(-1, 3).astype(float))
def nor(ob): a = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertex_normals.foreach_get('vector', a); return toG(a.reshape(-1, 3).astype(float))
def setco(ob, P): ob.data.vertices.foreach_set('co', toB(P).astype(np.float32).ravel()); ob.data.update()
def link(me, n): o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); return o
def freeze(ob):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); ob.modifiers.clear(); ob.data = me; return ob
def smooth(ob): ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons)); return ob
def subd(ob, n=1): m = ob.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; return freeze(ob)
def relax(ob, it=4, f=.5): m = ob.modifiers.new('s', 'SMOOTH'); m.iterations = it; m.factor = f; return freeze(ob)
def copy(ob, n): o = ob.copy(); o.data = ob.data.copy(); o.name = n; bpy.context.collection.objects.link(o); return o
def tree(*obs):
    V, F = [], []
    for o in obs: k = len(V); V += [tuple(p) for p in co(o)]; F += [[i + k for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)
def groups(ob, W, names=BN):
    ob.vertex_groups.clear(); g = [ob.vertex_groups.new(name=n) for n in names]
    for i, w in enumerate(W):
        for j in np.nonzero(w > .015)[0]: g[j].add([i], float(w[j]), 'REPLACE')
def from_body(b, faces, name, off=0, N=None):
    """Part of the base mesh as an object with uv and joint weights."""
    fs = [b.f[i] for i in faces]; used = np.unique(np.concatenate(fs)); m = np.full(len(b.V), -1); m[used] = np.arange(len(used)); P = b.V[used] + (0 if N is None else N[used] * (off if np.isscalar(off) else off[used][:, None]))
    me = bpy.data.meshes.new(name); me.from_pydata(toB(P).tolist(), [], [[int(m[i]) for i in f] for f in fs]); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', [c for i in faces for t in b.ft[i] for c in b.uv[t]]); ob = link(me, name); groups(ob, b.w[used]); return smooth(ob)
def normals(b, g):
    N = np.zeros_like(b.V)
    for f, q in zip(b.f, b.grp):
        if q == g: p = b.V[f]; n = np.cross(p[2] - p[0], p[-1] - p[1]); N[f] += n
    return N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
def cut(ob, p, n):  # removes what lies on the side n points to
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(p[0], -p[2], p[1]), plane_no=(n[0], -n[2], n[1]), clear_outer=True); bm.to_mesh(ob.data); bm.free(); return ob
def extend(ob, test, rows, fn):  # lengthens an open edge row by row; fn(row, points) -> points
    bm = bmesh.new(); bm.from_mesh(ob.data); E = [e for e in bm.edges if len(e.link_faces) == 1 and all(test(V(v.co.x, v.co.z, -v.co.y)) for v in e.verts)]
    for r in range(rows):
        g = bmesh.ops.extrude_edge_only(bm, edges=E)['geom']; vs = [q for q in g if isinstance(q, bmesh.types.BMVert)]; E = [q for q in g if isinstance(q, bmesh.types.BMEdge) and len(q.link_faces) == 1]; P = fn(r, np.array([(v.co.x, v.co.z, -v.co.y) for v in vs]))
        for v, p in zip(vs, P): v.co = (p[0], -p[2], p[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return smooth(ob)
def drape(ob, pin, hit, frames=26, grow=.06, stiff=9, bend=.25, mass=.22, press=0, gap=.005):
    """Cloth simulation. pin(points) -> 0..1 says which parts stay put, hit = objects it falls on, grow = extra cloth."""
    P = co(ob); w = np.clip(pin(P), 0, 1); g = ob.vertex_groups.new(name='pin')
    for i, x in enumerate(w): g.add([i], float(x), 'REPLACE')
    for h in hit:
        c = h.modifiers.new('hit', 'COLLISION'); h.collision.thickness_outer = gap; h.collision.cloth_friction = 12
    m = ob.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 5; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.air_damping = 2; s.tension_damping = s.compression_damping = 8; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.shrink_min = s.shrink_max = -grow
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    m.collision_settings.collision_quality = 2; m.collision_settings.distance_min = gap; m.collision_settings.use_self_collision = False; sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    freeze(ob); sc.frame_set(1)
    for h in hit: h.modifiers.clear()
    ob.vertex_groups.remove(ob.vertex_groups['pin']); Q = co(ob)
    if not np.isfinite(Q).all() or np.abs(Q - P).max() > .6: print('WARNING drape', ob.name, np.abs(Q - P).max())
    return smooth(ob)
def paint(ob, C):
    me = ob.data; a = me.color_attributes.get('C') or me.color_attributes.new(name='C', type='FLOAT_COLOR', domain='POINT'); a.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).astype(np.float32).ravel())
def kitobj(K, name, cols, weight, sm=50):
    me = bpy.data.meshes.new(name); me.from_pydata([(p.x, -p.z, p.y) for p in K.v], [], K.f); ob = link(me, name); C = np.ones((len(K.v), 3))
    for f, m, k in zip(K.f, K.m, K.k): C[f] = np.clip(cols[K.mats[m]] * k, 0, 1)
    paint(ob, C); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0003); bm.to_mesh(me); bm.free(); smooth(ob); me.set_sharp_from_angle(angle=math.radians(sm)); P = co(ob); groups(ob, weight(P)); return ob

class Person:
    def __init__(s, name, body, skin='#d9a07c', seed=1, **o):
        s.n, s.o, s.seed = name, o, seed; s.K = Kit(seed); s.parts = []  # (object, triangles, material, texture weight)
        b = s.b = Body(**body).relax(o.get('grip', False)).finish(); J = s.J = b.J; s.tone = hexc(skin); s.NT = normals(b, 'helper-tights'); s.NB = normals(b, 'body')
        s.tights = [i for i, g in enumerate(b.grp) if g == 'helper-tights']; s.man = from_body(b, s.tights, 'man', .003, s.NT); s.man.hide_render = True; s.kd = None
        B = [i for i, g in enumerate(b.grp) if g == 'body']; uvc = np.array([b.uv[b.ft[i]].mean(0) for i in B]); s.B = np.array(B); s.uvc = uvc
        from PIL import Image
        def mk(n): a = np.asarray(Image.open(f'{D}/textures/mpfb_{n}.jpg').convert('L'), float) / 255; return lambda uv: a[np.clip(((1 - uv[:, 1]) * 2048).astype(int), 0, 2047), np.clip((uv[:, 0] * 2048).astype(int), 0, 2047)]
        s.mask = {n: mk(n) for n in ('face', 'lips', 'eyelids', 'ears')}; vu = np.zeros((len(b.V), 2))
        for f, t in zip(b.f, b.ft): vu[f] = b.uv[t]
        s.vu = vu; bv = b.vg['body']; hd = bv[b.w[bv, BN.index('head')] > .4]; s.lip = b.V[hd[s.mask['lips'](vu[hd]) > .5]]; s.mouth = s.lip.mean(0); e = b.V[hd[s.mask['ears'](vu[hd]) > .5]]; s.ear = np.array([np.abs(e[:, 0]).mean(), e[:, 1].mean(), e[:, 2].mean()]) if len(e) else np.array([.078, s.mouth[1] + .045, -.0])
        H = b.V[hd]; s.top = H[:, 1].max(); fr = H[np.abs(H[:, 0]) < .012]; s.nose = fr[fr[:, 2].argmax()]; s.chin = fr[(fr[:, 1] < s.mouth[1] - .02) & (fr[:, 1] > s.mouth[1] - .055)]; s.chin = s.chin[s.chin[:, 2].argmax()]; s.hd = hd
        s.eyes = (b.eyec['L'] + b.eyec['R']) / 2; s.waist = J['spine_02'][1] - .02; s.hip = J['thigh_l'][1]; s.knee = J['calf_l'][1]; s.ank = J['foot_l'][1]; s.neck = J['neck_01'][1]
    def W(s, P, skirt=0, only=None):
        """Joint weights: from the nearest skin, and for skirts a soft share of the thighs."""
        from mathutils.kdtree import KDTree
        if s.kd is None:
            i = np.concatenate([s.b.vg['helper-tights'], s.hd]); s.ki = i; s.kd = KDTree(len(i))
            for k, j in enumerate(i): s.kd.insert(s.b.V[j], k)
            s.kd.balance()
        if only: w = np.zeros((len(P), len(BN))); w[:, BN.index(only)] = 1; return w
        w = np.zeros((len(P), len(BN)))
        for k, p in enumerate(P):
            t = 0
            for _, j, d in s.kd.find_n(p, 5): q = 1 / (d + .004) ** 2; w[k] += s.b.w[s.ki[j]] * q; t += q
            w[k] /= t
        if skirt:
            y = P[:, 1]; k = sst(s.hip + .06, s.hip - .22, y) * skirt; l = sst(-.11, .11, P[:, 0]); T = np.zeros_like(w); T[:, BN.index('hips')] = 1 - k; T[:, BN.index('thighL')] = k * l; T[:, BN.index('thighR')] = k * (1 - l); a = sst(s.hip + .10, s.hip + .02, y); w = w * (1 - a[:, None]) + T * a[:, None]
        return w
    def add(s, ob, tris, mat='folk', uv=1.0): s.parts.append((ob, tris, mat, uv)); return ob
    # ---------- skin ----------
    def head(s, beard=0, stubble=0, hair='#5b3a22', old=0, brow=1, hairline=52, scalp=True):
        b = s.b; s.hair = hexc(hair); keep = [i for i, u in zip(s.B, s.uvc) if (lambda c, w: c[1] > s.neck - .085 and abs(c[0]) < .135 and (w > .06 or abs(c[0]) < .105))(b.V[b.f[i]].mean(0), b.w[b.f[i], BN.index('head')].mean())]
        ob = from_body(b, keep, 'head'); hi = subd(copy(ob, 'head_hi'), 2); P = co(hi); uv = np.zeros((len(P), 2)); lv = np.empty(len(hi.data.loops), np.int32); hi.data.loops.foreach_get('vertex_index', lv); u = np.empty(len(lv) * 2, np.float32); hi.data.uv_layers[0].data.foreach_get('uv', u); uv[lv] = u.reshape(-1, 2)
        E, M = s.eyes, s.mouth; X = np.abs(P[:, 0]); Pm = np.stack([X, P[:, 1], P[:, 2]], 1); C = np.repeat(s.tone[None], len(P), 0); red = s.tone * np.array([1.02, .62, .56]); dk = s.tone * np.array([.62, .50, .46]); front = sst(-.01, .03, P[:, 2] - s.ear[2])
        C = C * (1 + .10 * fbm(P, 28, 1)[:, None] + .05 * noise(P, 190, 5)[:, None]); C = mix(C, red, np.clip(.62 * gs(Pm, (.044, M[1] + .042, M[2] - .012), (.026, .022, .05)) + .55 * gs(P, s.nose + [0, -.002, 0], (.016, .016, .02)) + .5 * s.mask['ears'](uv) + .22 * gs(P, s.chin, (.02, .014, .03)) + .16 * fbm(P, 55, 9), 0, .9))
        C = mix(C, red * [.95, .9, .95], .55 * s.mask['eyelids'](uv)); C = mix(C, dk, .34 * gs(Pm, (abs(b.eyec['L'][0]) - .002, E[1] - .019, b.eyec['L'][2] + .012), (.019, .007, .03)) * front)
        spots = sst(.62, .8, noise(P, 260, 21)) * sst(-.1, .4, noise(P, 22, 4)); C = mix(C, dk, .4 * spots * front); C = mix(C, s.tone * [.70, .32, .28], s.mask['lips'](uv) * .85)
        C = mix(C, dk, (.10 + .35 * old) * sst(.25, .65, np.abs(noise(P * [22, 150, 22], 1, 7))) * gs(P, (0, E[1] + .055, E[2] + .02), (.05, .022, .05)))
        # brows, beard shadow and scalp get the hair colour
        bx = np.clip((X - .013) / .046, -.5, 1.6); by = E[1] + .0215 + .007 * np.sin(np.clip(bx, 0, 1) * 2.3) - .006 * np.clip(bx - .7, 0, 1); br = np.exp(-((P[:, 1] - by) / (.0052 * (1.15 - .5 * np.clip(bx, 0, 1)))) ** 2) * sst(-.12, .08, bx) * sst(1.12, .85, bx) * front; br *= .86 + .22 * noise(P * [300, 130, 130], 1, 3); C = mix(C, s.hair * .55, np.clip(br * .9 * brow, 0, .9))
        r = P - np.array([0, s.ear[1], s.ear[2]]); az = np.degrees(np.arctan2(np.abs(r[:, 0]), r[:, 2])); el = np.degrees(np.arctan2(r[:, 1], np.hypot(r[:, 0], r[:, 2]))); s.lineel = lambda az: np.interp(az, [0, 25, 48, 66, 84, 100, 125, 180], [hairline, hairline, hairline - 6, 26, 6, -4, -34, -40]); sc = sst(-5, 3, el - s.lineel(az) + 3 * noise(P, 90, 6)) * (1 - s.mask['ears'](uv))
        if scalp: C = mix(C, s.hair * .5 * (1 + .3 * noise(P * [300, 60, 300], 1, 8))[:, None], sc * .94)
        t = np.clip((az - 15) / 65, 0, 1); lim = M[1] + .017 + (s.ear[1] - .012 - M[1] - .017) * t ** 1.5; s.bl = lambda Q: (lambda r2: (lambda a2: M[1] + .017 + (s.ear[1] - .012 - M[1] - .017) * np.clip((a2 - 15) / 65, 0, 1) ** 1.5)(np.degrees(np.arctan2(np.abs(r2[:, 0]), r2[:, 2]))))(Q - np.array([0, s.ear[1], s.ear[2]]))
        jaw = sst(.006, -.008, P[:, 1] - lim) * sst(s.chin[1] - .075, s.chin[1] - .035, P[:, 1] + .35 * np.clip(-(P[:, 2] - s.ear[2]), 0, 1)) * sst(82, 70, az) * (1 - np.clip(1.5 * s.mask['lips'](uv), 0, 1)); C = mix(C, s.hair * .42 + s.tone * .10, np.clip(jaw * (beard * .85 + stubble * (.45 + .4 * noise(P, 520, 2))), 0, .92))
        paint(hi, C); N = nor(hi); d = .00035 * fbm(P, 240, 3, 2) + .0006 * noise(P, 60, 8) * front - .0009 * old * sst(.25, .8, np.abs(noise(P * [20, 150, 20], 1, 7))) * front + .0012 * np.clip(br, 0, 1) + .0009 * jaw * beard * noise(P * [300, 120, 300], 1, 2); setco(hi, P + N * d[:, None]); s.headlow, s.headhi = ob, hi; s.add(hi, 4600, 'skin', 2.5); ob.hide_render = True
        for S in 'LR':
            i = [k for k, g in enumerate(b.grp) if g == f'helper-{S.lower()}-eye']; i = [k for k in i if b.V[b.f[k]].mean(0)[2] > b.eyec[S][2] + .002]; e = subd(from_body(b, i, 'eye' + S), 3); Q = co(e); c = b.eyec[S]; a = np.hypot(Q[:, 0] - c[0], Q[:, 1] - c[1]) / b.eyer[S]; iris = hexc(s.o.get('iris', '#5d7f92')); C = np.repeat(np.array([[.68, .62, .56]]), len(Q), 0); C = mix(C, np.array([.62, .30, .24]), sst(.6, 1.0, a) * .5); C = mix(C, iris * .22, sst(.52, .48, a)); C = mix(C, iris * (1 + .4 * noise(Q, 700, 2))[:, None], sst(.47, .41, a)); C = mix(C, np.zeros(3) + .004, sst(.215, .185, a)); C = mix(C, C * .55, .8 * sst(.35, .8, (Q[:, 1] - c[1]) / b.eyer[S])); C[Q[:, 2] < c[2]] = .05; paint(e, C); groups(e, s.W(Q, only='head')); s.add(e, 220, 'eye', 7)
    def hands(s, arm=.035):
        b = s.b
        for q in 'lr':
            S = q.upper(); a, h = s.J['lowerarm_' + q], s.J['hand_' + q]; ax = (h - a) / np.linalg.norm(h - a); f = [i for i in s.B if b.w[b.f[i], BN.index('hand' + S)].mean() + b.w[b.f[i], BN.index('fore' + S)].mean() > .5 and ((b.V[b.f[i]].mean(0) - h) @ ax) > -arm]
            o = subd(from_body(b, f, 'hand' + S), 1); P = co(o); C = np.repeat(s.tone[None] * .93, len(P), 0) * (1 + .12 * fbm(P, 60, 4)[:, None]); d = (P - h) @ ax; C = mix(C, s.tone * [1, .66, .58], .35 * sst(.05, .16, d) + .25 * sst(.2, .7, noise(P, 90, 6))); C = mix(C, s.tone * .5, .3 * sst(.3, .8, noise(P, 40, 11))); paint(o, C); s.add(o, 900, 'skin', 1.3)
    # ---------- clothes ----------
    def sleeve_t(s, P):  # 0 shoulder .. 1 elbow .. 2 wrist, and distance from the arm
        q = np.where(P[:, 0] > 0, 1, 0)[:, None]; J = s.J; A, B_, C = [np.where(q, J[n + '_l'], J[n + '_r']) for n in ('upperarm', 'lowerarm', 'hand')]; u = ((P - A) * (B_ - A)).sum(1) / ((B_ - A) ** 2).sum(1); v = ((P - B_) * (C - B_)).sum(1) / ((C - B_) ** 2).sum(1); return np.where(v > 0, 1 + v, np.minimum(u, 1))
    def armw(s, ob):
        W = np.zeros(len(ob.data.vertices)); ids = [ob.vertex_groups[n].index for n in ('armL', 'armR', 'foreL', 'foreR', 'handL', 'handR')]
        for v in ob.data.vertices: W[v.index] = sum(g.weight for g in v.groups if g.group in ids)
        return W
    def breeches(s, col, loose=.055, length=-.06, gather=True, sag=.08, stain=.25):
        b = s.b; y1, y0 = s.waist + .03, s.knee + length; ob = from_body(b, s.tights, 'breeches', .008, s.NT); cut(ob, (0, y1, 0), (0, 1, 0)); cut(ob, (0, y0, 0), (0, -1, 0)); P = co(ob); arm = s.armw(ob) > .5
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(arm)[0]], context='VERTS'); bm.to_mesh(ob.data); bm.free(); P = co(ob); L = np.where(P[:, 0] > 0, 1, -1); t = np.clip((s.hip - P[:, 1]) / (s.hip - s.knee), 0, 1); ax = np.stack([L * (abs(s.J['thigh_l'][0]) * (1 - t) + abs(s.J['calf_l'][0]) * t), P[:, 1], s.J['thigh_l'][2] * (1 - t) + s.J['calf_l'][2] * t], 1)
        d = P - ax; d[:, 1] = 0; n = np.linalg.norm(d, axis=1, keepdims=True); d /= np.maximum(n, 1e-6); w = (np.sin(np.clip((y1 - P[:, 1]) / (y1 - y0), 0, 1) * math.pi) ** .7 if gather else sst(y1, s.hip - .08, P[:, 1])) * loose; P = P + d * w[:, None]; k = P[:, 1] < s.hip - .10; P[k, 0] = np.where(L[k] > 0, np.maximum(P[k, 0], .006), np.minimum(P[k, 0], -.006)); setco(ob, P); subd(ob, 1)
        drape(ob, lambda P: np.maximum(sst(y1 - .03, y1 - .01, P[:, 1]), sst(y0 + .025, y0 + .008, P[:, 1]) if gather else 0), [s.man], grow=sag, frames=24, bend=.12, press=.5 if gather else 0); s.br = ob; hi = subd(copy(ob, 'br_hi'), 2); P = co(hi); C = s.cloth(P, col, 31); C = mix(C, hexc('#6b6046') * .5, stain * sst(s.knee + .3, y0, P[:, 1]) * (.6 + .6 * noise(P, 14, 3)))
        if gather: C = mix(C, C * .4, sst(.012, .006, np.abs(P[:, 1] - y0 - .012)) * .7)
        N = nor(hi); L = np.where(P[:, 0] > 0, 1, -1); ga = np.arctan2(P[:, 0] - L * abs(s.J['calf_l'][0]), P[:, 2]) * 13 + 2.5 * noise(P, 10, 4); d = .0055 * np.sin(ga) * ((np.exp(-np.abs(P[:, 1] - y0 - .02) / .06) if gather else .5 * sst(s.hip, y0, P[:, 1])) + .8 * np.exp(-np.abs(P[:, 1] - y1) / .07)) + .0035 * fbm(P * [1, .55, 1], 15, 17, 3); setco(hi, P + N * d[:, None]); paint(hi, C); s.add(hi, 1900, 'folk', 1.0); return ob
    def cloth(s, P, col, seed, var=.16):
        c = hexc(col); return c * (1 + var * fbm(P, 7, seed)[:, None] + .07 * noise(P, 160, seed)[:, None] + .05 * noise(P * [400, 60, 400], 1, seed)[:, None]) * (1 + .06 * noise(P, 3, seed + 2)[:, None] * np.array([1, .9, .7]))
    def legs(s, col='#cfc4ad', top=.05, shoe='#3a261a', boots=False):
        b = s.b; ob = from_body(b, s.tights, 'hose', .004, s.NT); cut(ob, (0, s.knee + top, 0), (0, 1, 0)); cut(ob, (0, s.ank - .015, 0), (0, -1, 0)); subd(ob, 2); P = co(ob); N = nor(ob); d = .0032 * noise(P * [14, 75, 14], 1, 12) * sst(s.knee, s.ank, P[:, 1]) + .0015 * noise(P * [30, 120, 30], 1, 4); setco(ob, P + N * d[:, None]); C = s.cloth(P, col, 41); C = mix(C, hexc('#5d5138') * .5, .45 * sst(s.ank + .22, s.ank, P[:, 1]) * (.7 + .5 * noise(P, 20, 9))); paint(ob, C); s.add(ob, 700, 'folk', .8)
        sh = from_body(b, s.tights, 'shoe', .0075, s.NT); cut(sh, (0, (s.knee - .03 if boots else s.ank + .012), 0), (0, 1, 0)); subd(sh, 2); P = co(sh); N = nor(sh)
        lo = P[:, 1].min(); P[:, 1] = np.maximum(P[:, 1], lo + .004) + .018; d = .0016 * fbm(P, 30, 6) + (.004 * noise(P * [16, 60, 16], 1, 3) * sst(s.ank, s.ank + .06, P[:, 1]) + .006 * sst(s.ank + .02, s.ank + .2, P[:, 1]) if boots else 0); P = P + N * (d if np.ndim(d) else np.full(len(P), d))[:, None]; setco(sh, P); C = s.cloth(P, shoe, 51, .3); C = mix(C, hexc('#8a7455') * .6, .35 * sst(.2, .7, noise(P, 45, 5)) * sst(.12, .03, P[:, 1])); paint(sh, C); s.add(sh, 1100, 'folk', .9); K = Kit(3)
        for S in (1, -1):  # sole, heel, latchet with buckle
            q = P[(P[:, 0] * S > 0) & (P[:, 1] < lo + .045)]; h = Vector((0, 0, 0)); pts = [tuple(p) for p in q[:, [0, 2]]]
            from mathutils.geometry import convex_hull_2d
            H = [pts[i] for i in convex_hull_2d(pts)]; c = np.mean(H, 0); H = [(c[0] + (x - c[0]) * 1.03, c[1] + (z - c[1]) * 1.02) for x, z in H]; K.poly([(x, -z) for x, z in H], .014, 'sole', T(0, .011, 0, -math.pi / 2), .003); zz = min(z for _, z in H); xc = np.mean([x for x, z in H if z < zz + .06]); K.box(.062, .022, .07, 'sole', T(xc, .009, zz + .038), .008)
            if not boots: f = q[q[:, 2] > np.percentile(q[:, 2], 55)]; yb = P[(P[:, 0] * S > 0)]; zc = s.J['foot_l'][2] + .062; r = yb[(np.abs(yb[:, 2] - zc) < .012)]; K.box(.040, .012, .034, 'brass', T(r[r[:, 1].argmax()][0], r[:, 1].max() + .003, zc, .55), .004); K.box(.026, .013, .020, 'sole', T(r[r[:, 1].argmax()][0], r[:, 1].max() + .0045, zc, .55), .002)
        o = kitobj(K, 'soles', dict(sole=hexc('#241810'), brass=hexc('#9a7a3a')), lambda P: s.W(P)); s.add(o, 420, 'folk', .5)
    def jacket(s, col, tail=.17, flare=.10, belt=True, loose=.014, sleeve=2.0, placket=True, grow=.075, belly=0, mat='coat', buttons='#b08a42', nb=9, open_=0, bend=.3, trim=None, waistpin=True):
        b = s.b; yh = s.hip + .035 if tail else s.waist - .012; ob = from_body(b, s.tights, 'jacket', loose, s.NT); a = s.armw(ob); P = co(ob); t = s.sleeve_t(P); kill = (a > .5) & (t > sleeve + .12); bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(kill)[0]], context='VERTS'); bm.to_mesh(ob.data); bm.free()
        # level hem on the body only, neck opening, then sleeves
        a = s.armw(ob); P = co(ob); bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); fs = [f for f in bm.faces if all(a[v.index] < .5 for v in f.verts)]; g = list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs; bmesh.ops.bisect_plane(bm, geom=g, dist=1e-5, plane_co=(0, 0, yh), plane_no=(0, 0, -1), clear_outer=True); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(ob.data); bm.free()
        cut(ob, (0, s.neck + .030, s.J['neck_01'][2]), (0, .93, .36)); P = co(ob); a = s.armw(ob); up = sst(s.hip, s.waist + .1, P[:, 1]); r = P - [0, 0, P[(a < .3), 2].mean()]; f = gs(P, (0, s.waist + .04, P[:, 2].max()), (.13, .13, .14)) * belly; P = P + np.stack([r[:, 0] * 0, f * -.01, f], 1) * (a < .5)[:, None]; setco(ob, P)
        if tail:
            c = P[(a < .3) & (P[:, 1] < s.waist)].mean(0); n = 5
            def fn(r, Q): d = Q - c; d[:, 1] = 0; d /= np.linalg.norm(d, axis=1, keepdims=True); g = np.arctan2(d[:, 0], d[:, 2]); return Q + d * (flare / n * (1 + .35 * np.cos(g * 9)))[:, None] - [0, tail / n, 0]
            hx = np.abs(P[(a < .3) & (P[:, 1] < yh + .02), 0]).max() + .012; extend(ob, lambda p: abs(p.y - yh) < .012 and abs(p.x) < hx, n, fn)
        subd(ob, 1); a = s.armw(ob); P = co(ob); tt = s.sleeve_t(P); a0 = a.copy(); hit = [s.man] + ([s.br] if hasattr(s, 'br') else [])
        def pin(P): n = sst(s.neck + .002, s.neck + .018, P[:, 1]) * (np.abs(P[:, 0]) < .12); w = sst(sleeve - .10, sleeve - .03, tt) * (a0 > .5); bl = sst(.026, .012, np.abs(P[:, 1] - s.waist)) * (a0 < .5) * (1 if waistpin else 0); return np.maximum(np.maximum(n, w), bl)
        drape(ob, pin, hit, grow=grow, frames=26, bend=bend); s.jk = ob; hi = subd(copy(ob, 'jk_hi'), 2); P = co(hi); N = nor(hi); a = s.armw(hi); tt = s.sleeve_t(P); C = s.cloth(P, col, 61); fr = sst(0, .4, N[:, 2]) * (a < .5); d = 0 * P[:, 0]
        if placket: x = P[:, 0] - .010; C = mix(C, C * .35, sst(.0035, .0015, np.abs(x)) * fr * .85); d = d + .0022 * sst(0, -.004, x) * sst(-.032, -.028, x) * fr; C = mix(C, C * .75, sst(.002, .001, np.abs(P[:, 0] + .022)) * fr * .6)
        se = np.abs(((P - s.J['upperarm_l']) if True else P)[:, 0] * 0); C = mix(C, C * .55, .35 * sst(.62, .8, tt) * sst(1.3, 1.1, tt) * (a > .5) * sst(0, .5, noise(P, 26, 14)))  # worn elbows
        C = mix(C, C * 1.35 + .02, .35 * sst(s.neck - .13, s.neck - .03, P[:, 1]) * sst(.1, .6, N[:, 1]) * (.6 + .5 * noise(P, 18, 8)))  # faded shoulders
        if trim: tc = hexc(trim); C = mix(C, tc, np.clip(sst(.007, .004, np.abs(P[:, 0] - .022)) * fr + sst(.007, .004, np.abs(P[:, 0] + .004)) * fr + (a > .5) * sst(.05, .04, np.abs(tt - sleeve + .10)), 0, 1))
        ga = np.arctan2(P[:, 0], P[:, 2]) * 17 + 2.2 * noise(P, 9, 3); d = d + .0042 * np.sin(ga) * np.exp(-np.abs(P[:, 1] - s.waist) / .045) * (a < .5) * (1 if belt else .3) + .0030 * noise(P * [16, 46, 16], 1, 15) * (a > .5) + .0014 * fbm(P, 24, 16); paint(hi, C); setco(hi, P + N * d[:, None]); s.add(hi, 3300, mat, 1.25); s.jh = hi; tr = s.tr = tree(ob)
        W = s.W
        if tail:  # tails follow the legs a little
            for o in (hi,):
                P = co(o); w = s.W(P[P[:, 1] < s.hip + .06], .45); 
                ids = np.nonzero(P[:, 1] < s.hip + .06)[0]; a = s.armw(o)
                for k, i in enumerate(ids):
                    if a[i] > .3: continue
                    for g in o.vertex_groups: g.remove([int(i)])
                    for j in np.nonzero(w[k] > .015)[0]: o.vertex_groups[BN[j]].add([int(i)], float(w[k][j]), 'REPLACE')
        K = Kit(5)
        if buttons:
            for i in range(nb):
                y = s.neck - .035 - i * (s.neck - .03 - s.waist - .03) / nb; h = tr.ray_cast(V(-.006, y, .6), V(0, 0, -1))
                if h[0]: K.ball(.0078, 'btn', T(h[0].x, h[0].y, h[0].z + .003, 0, 0, 0, (1, 1, .7)), 8)
        if belt: s.band(K, tr, s.waist - .020, s.waist + .020, .005, 'belt'); h = tr.ray_cast(V(0, s.waist, .6), V(0, 0, -1)); z = h[0].z + .012; K.torus(.026, .0042, 'btn', T(0, s.waist, z, math.pi / 2, 0, 0, (1, 1, 1.05)), 16, 5); K.box(.05, .006, .006, 'btn', T(.004, s.waist, z + .003), .002)
        if K.v: o = kitobj(K, 'fit', dict(btn=hexc(buttons or '#b08a42'), belt=hexc('#3d2616')), s.W); s.add(o, 1000, 'folk', .7)
        return ob
    def band(s, K, tr, y0, y1, off, mat, n=56, zc=None, var=1.0, M=None, arms=True):
        zc = zc if zc is not None else float(np.mean([s.J['spine_01'][2], s.J['spine_02'][2]])); R = np.zeros((2, n)); ys = (y0, y1)
        for j, y in enumerate(ys):
            for i in range(n):
                a = i / n * math.tau; d = V(math.cos(a), 0, math.sin(a)); h = tr.ray_cast(V(0, y, zc), d, .24); R[j, i] = max(.05, (h[0] - V(0, y, zc)).length) if h[0] else np.nan
            k = np.isnan(R[j]); R[j][k] = np.nanmean(R[j]); R[j] = np.maximum.reduce([np.roll(R[j], q) for q in (-1, 0, 1)]); R[j] = sum(np.roll(R[j], q) for q in (-2, -1, 0, 1, 2)) / 5
        r = R.max(0) + off
        def fn(i, j): a = i * math.tau; k = r[int(round(i * n)) % n]; o = [0, .0045, .0045, 0][int(round(j * 3))]; return V(math.cos(a) * (k - .004 + o), lerp(y0, y1, [0, .02, .98, 1][int(round(j * 3))]), zc + math.sin(a) * (k - .004 + o))
        K.grid(fn, n, 3, mat, lambda c: V(c.x, 0, c.z - zc), var)
    def cuffs(s, col='#ded5c2', long=.075, off=.027):
        for q, S in (('l', 1), ('r', -1)):
            a, h = s.J['lowerarm_' + q], s.J['hand_' + q]; ax = (h - a) / np.linalg.norm(h - a); f = [i for i in s.tights if (lambda c: s.b.w[s.b.f[i], BN.index('fore' + q.upper())].mean() > .3 and (c - h) @ ax > -long * 1.4)(s.b.V[s.b.f[i]].mean(0))]
            o = from_body(s.b, f, 'cuff', off, s.NT); cut(o, h - ax * long, -ax); P = co(o); t = (P - h) @ ax; c = h + ax * t[:, None]; d = P - c; P = c + d * (1 + .28 * sst(-.02, -long, t))[:, None]; setco(o, P); subd(o, 2); P = co(o); N = nor(o); setco(o, P + N * (.0022 * noise(P, 70, 5))[:, None]); C = s.cloth(P, col, 71, .08); paint(o, C); s.add(o, 260, 'folk', .7)
    def collar(s, col='#e3dccb', r=.115, drop=.05, points=.03, frames=20, name='collar', stand=True, slit=True):
        """Falling band: a round of linen that drapes over the shoulders."""
        c = np.array([0, s.neck + .036, s.J['neck_01'][2] + .004]); n, m = 60, 8; me = bpy.data.meshes.new(name); V_, F = [], []; tr = tree(s.neckob()); r0 = []
        for i in range(n): a = i / n * math.tau; h = tr.ray_cast(V(c[0], s.neck + .030, c[2]), V(math.sin(a), 0, math.cos(a)), .3); r0.append((h[0] - V(c[0], s.neck + .030, c[2])).length + .005 if h[0] else .065)
        r0 = np.array(r0); r0 = np.minimum(r0, .085); r0 = sum(np.roll(r0, q) for q in range(-3, 4)) / 7
        for j in range(m + 1):
            for i in range(n): a = i / n * math.tau; fr = max(0, math.cos(a)); gap = .05 if abs(math.sin(a)) < 9 else 0; t = j / m; R = r0[i] + t * (r + points * (fr ** 3) - .02 * abs(math.sin(a))); V_.append((c[0] + math.sin(a) * R, c[1] - .30 * t * R * (.35 + .65 * abs(math.sin(a))) - .01 * fr, c[2] + math.cos(a) * R))
        for j in range(m):
            for i in range(n):
                if slit and i == 0 and j > 0: continue  # slit at the front
                F.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i][::-1])
        me.from_pydata(toB(np.array(V_)).tolist(), [], F); o = smooth(link(me, name)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); subd(o, 1); r1 = r0.mean()
        drape(o, lambda P: sst(r1 + .016, r1 + .004, np.hypot(P[:, 0] - c[0], P[:, 2] - c[2])), [s.jk], frames=frames, grow=.0, bend=4, mass=.2, gap=.006, stiff=20); groups(o, s.W(co(o))); W = s.W(co(o)); hi = subd(copy(o, name + '_hi'), 1); P = co(hi); paint(hi, s.cloth(P, col, 81, .07)); s.add(hi, 900, 'folk', 1.0); s.cl = o; K = Kit(6)
        if stand: K.grid(lambda i, j: V(c[0] + math.sin(i * math.tau) * (np.interp(i * n, np.arange(n + 1), np.append(r0, r0[0])) + .002 - .003 * j), c[1] - .012 + j * .020, c[2] + math.cos(i * math.tau) * (np.interp(i * n, np.arange(n + 1), np.append(r0, r0[0])) + .002 - .003 * j)), 48, 2, 'l', lambda q: V(q.x, 0, q.z - c[2])); s.add(kitobj(K, 'stand', dict(l=hexc(col)), s.W), 190, 'folk', .5)
        return o
    def neckob(s):
        if not hasattr(s, 'nk'): s.nk = from_body(s.b, [i for i, u in zip(s.B, s.uvc) if (lambda c: abs(c[1] - s.neck - .03) < .06 and abs(c[0]) < .11)(s.b.V[s.b.f[i]].mean(0))], 'nk')
        return s.nk
    def ruff(s, r=.105):
        c = V(0, s.neck + .046, s.J['neck_01'][2] + .006); K = Kit(8); K.grid(lambda i, j: (lambda a, w: V(c.x + math.sin(a) * w, c.y - .10 * (w - .06) * (1 + .5 * math.cos(a)) + .0125 * math.sin(a * 38) * ss(j * 3), c.z + math.cos(a) * w))(i * math.tau, .058 + r * j), 300, 5, 'l', V(0, 1, 0), 1.0); K.grid(lambda i, j: (lambda a: V(c.x + math.sin(a) * (.062), c.y - .028 + .04 * j, c.z + math.cos(a) * .062))(i * math.tau), 30, 1, 'l', lambda q: V(q.x, 0, q.z - c.z)); s.add(kitobj(K, 'ruff', dict(l=hexc('#e6e0d2')), s.W, 80), 3600, 'folk', 1.0)
    def cloak(s, col, length=.62, open_=70, frames=26):
        c = np.array([0, s.neck + .022, s.J['neck_01'][2] - .012]); n, m = 90, 34; A = np.radians(np.linspace(open_, 360 - open_, n + 1)); V_ = [(c[0] + math.sin(a) * R * 1.12, c[1] - .16 * max(0, t - .22) * 1.2 - .02 * t, c[2] + math.cos(a) * R) for t in np.linspace(0, 1, m + 1) for a in A for R in [.082 + t * length * (1 + .02 * math.cos(a * 16))]]; F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)]
        me = bpy.data.meshes.new('cloak'); me.from_pydata(toB(np.array(V_)).tolist(), [], F); o = smooth(link(me, 'cloak')); drape(o, lambda P: sst(.125, .10, np.hypot(P[:, 0], P[:, 2] - c[2])), [s.jk], frames=frames + 16, grow=0, bend=.5, mass=.35, gap=.012); P = co(o); W = s.W(P); w = np.zeros_like(W); k = sst(s.neck - .10, s.hip, P[:, 1]); w[:, BN.index('chest')] = 1 - k; w[:, BN.index('hips')] = k * .6; w[:, BN.index('spine')] = k * .4; groups(o, w); hi = subd(copy(o, 'cloak_hi'), 2); P = co(hi); paint(hi, s.cloth(P, col, 91, .2)); s.add(hi, 1500, 'folk', .9)
    def skirt(s, col, apron='#d8cfbb', full=.20, length=.035):
        y1 = s.waist + .012; tr = tree(s.man); zc = float(s.J['spine_01'][2]); n, m = 132, 26; r0 = []
        for i in range(n): a = i / n * math.tau; h = tr.ray_cast(V(0, y1, zc), V(math.sin(a), 0, math.cos(a)), .3); r0.append((h[0] - V(0, y1, zc)).length + .012 if h[0] else .14)
        r0 = np.array(r0); r0 = np.minimum(r0, .17); r0 = sum(np.roll(r0, q) for q in range(-4, 5)) / 9; rr = np.random.default_rng(s.seed); ph = rr.uniform(0, 6.28, 3); V_ = []
        for j in range(m + 1):
            t = j / m
            for i in range(n): a = i / n * math.tau; R = r0[i] + (.115 - .035 * max(0, math.cos(a))) * ss(t * 5) + full * t ** .9; R *= 1 + (.032 + .014 * t) * min(1, t * 9) * math.cos(a * 22 + 1.2 * math.sin(a * 3 + ph[0])) + .022 * t * math.cos(a * 7 + ph[1]); V_.append((math.sin(a) * R, lerp(y1, length, t), zc + math.cos(a) * R * (.94 + .06 * t)))
        F = [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m) for i in range(n)]; me = bpy.data.meshes.new('skirt'); me.from_pydata(toB(np.array(V_)).tolist(), [], F); o = smooth(link(me, 'skirt')); drape(o, lambda P: sst(y1 - .02, y1 - .004, P[:, 1]), [s.man], frames=14, grow=.0, bend=2.5, stiff=16, mass=.3); P = co(o); P[:, 1] = np.maximum(P[:, 1], .012); setco(o, P); groups(o, s.W(P, .62)); s.br = o; hi = subd(copy(o, 'skirt_hi'), 2); P = co(hi); C = s.cloth(P, col, 95, .2); C = mix(C, hexc('#5d5138') * .45, .5 * sst(.16, .02, P[:, 1]) * (.7 + .5 * noise(P, 16, 5))); paint(hi, C); s.add(hi, 2600, 'folk', 1.15)
        if apron:
            G_ = co(o)[: n * (m + 1)].reshape(m + 1, n, 3); w = 17; A = np.stack([G_[j][np.arange(-w, w + 1) % n] for j in range(0, m - 4)]); 
            d = A - [0, 0, zc]; d[..., 1] = 0; R0 = np.linalg.norm(d, axis=-1); d = d / R0[..., None]; R = R0.copy(); h, k = A.shape[:2]
            for q in range(14): R[:, 1:-1] = (R[:, :-2] + R[:, 2:] + 2 * R[:, 1:-1]) / 4; R = np.maximum(R, R0 + .006) if q < 11 else R
            A = A + d * (R - R0 + .010 + .006 * np.linspace(0, 1, h)[:, None])[..., None]; me = bpy.data.meshes.new('apron'); me.from_pydata(toB(A.reshape(-1, 3)).tolist(), [], [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(h - 1) for i in range(k - 1)]); a = link(me, 'apron'); groups(a, s.W(co(a), .62)); smooth(a); hi = subd(copy(a, 'ap_hi'), 2); P = co(hi); C = s.cloth(P, apron, 97, .08); C = mix(C, hexc('#8a7a58') * .7, .28 * sst(.1, .7, noise(P, 9, 3))); fold = np.minimum(np.abs(P[:, 1] - .45), np.abs(P[:, 1] - .68)); C = mix(C, C * .8, sst(.004, .001, fold) * .6); paint(hi, C); s.add(hi, 900, 'folk', 1.0); K = Kit(7); tr = tree(o, s.jk) if hasattr(s, 'jk') else tree(o)
    def hatfit(s):  # ring of the skull at brow height
        P = s.b.V[s.hd]; y = s.eyes[1] + .052; k = np.abs(P[:, 1] - y) < .010; q = P[k]; z0, z1 = q[:, 2].min(), q[:, 2].max(); return y, np.abs(q[:, 0]).max(), (z1 - z0) / 2, (z0 + z1) / 2
    def hat(s, col='#241d18', brim=.105, high=.115, band='#5e3b25', feather=None, tilt=-.05, seed=2, slouch=.5):
        y, rx, rz, zc = s.hatfit(); K = Kit(seed); r = np.random.default_rng(seed).uniform(0, 6.28, 6); up = lambda a: slouch * (.013 * math.cos(a * 2 + r[0]) + .015 * math.sin(a * 3 + r[1]) + .006 * math.sin(a * 5 + r[3]) - .010) ; off = .008
        def br(i, j): a = i * math.tau; w = j ** .9; return V(math.sin(a) * (rx + off + brim * w), y + up(a) * w ** 1.6 - .018 * w * max(0, math.cos(a)) + .004 * math.sin(a * 5 + r[2]) * w, zc + math.cos(a) * (rz + off + brim * w * 1.04))
        def crown(i, j): a = i * math.tau; k = [0, .10, .45, .80, .92, .985, 1, 1.0][int(round(j * 7))]; h = [0, .12, .5, .86, .96, 1, 1, .97][int(round(j * 7))]; f = [1, 1, .965, .90, .86, .70, .36, 0][int(round(j * 7))]; q = 1 + .025 * math.sin(a * 3 + r[3]) + .02 * math.sin(a * 2 + r[4]); d = .004 * h; return V(math.sin(a) * (rx + off) * f * q, y + high * h + (.004 * math.sin(a * 2 + r[5]) - (.003 if f < .4 else 0)) * h, zc + math.cos(a) * (rz + off) * f * q - d)
        M = Matrix.Translation((0, y, zc)) @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(.035 * math.sin(seed), 4, 'Z') @ Matrix.Translation((0, -y, -zc)); K.grid(br, 72, 9, 'felt', V(0, 1, 0), 1, M=M); K.grid(lambda i, j: br(i, j) - V(0, .0035, 0), 72, 9, 'under', V(0, -1, 0), 1, M=M); K.grid(lambda i, j: br(i, 1) - V(0, .0035 * j, 0) + V(math.sin(i * math.tau), 0, math.cos(i * math.tau)) * .001 * math.sin(j * math.pi), 72, 1, 'felt', lambda c: V(c.x, 0, c.z), 1, M=M); K.grid(crown, 72, 7, 'felt', lambda c: c - V(0, y, zc), 1, M=M)
        if band: K.grid(lambda i, j: (lambda p, a: V(p.x + math.sin(a) * .004, y + .004 + .026 * j + .002 * math.sin(a * 6), p.z + math.cos(a) * .004))(crown(i, 1 / 7), i * math.tau), 72, 2, 'band', lambda c: V(c.x, 0, c.z - zc), 1, M=M)
        if feather: K.grid(lambda i, j: (lambda q, w: V(-(rx + .02) - .02 * math.sin(q * 3) - abs(w) * .10, y + .05 + math.sin(q * 2.2) * .10 + w * .55, zc + .05 - q * .26 + w * .15))(i, (j - .5) * .10 * math.sin(i * 2.8 + .25)), 30, 6, 'feather', V(-1, .5, 0), 1, M=M)
        o = kitobj(K, 'hat', dict(felt=hexc(col), under=hexc(col) * .7, band=hexc(band or col), feather=hexc(feather or '#b83224')), lambda P: s.W(P, only='head'), 60); relax(subd(o, 1), 2, .4); P = co(o); N = nor(o); C = np.empty(len(P) * 4, np.float32); o.data.color_attributes['C'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3] * (1 + .22 * fbm(P, 16, 5) + .10 * noise(P, 130, 6))[:, None]; C = mix(C, hexc('#8d8268') * .45, .25 * sst(.1, .7, noise(P, 22, 9))); paint(o, C); setco(o, P + N * (.0016 * fbm(P, 24, 4))[:, None]); s.add(o, 2100, 'folk', 1.0); s.hatob = o
    def scalpcap(s, name, up, low, thick, col, seed, fn=None, rib=0, tris=1100):
        """Cap that follows the skull: up/low = angle limits at front and back."""
        n, m = 96, 34; c = V(0, s.ear[1] + .012, (s.ear[2] + s.nose[2]) / 2 - .038); tr = tree(s.headlow); K = Kit(seed); G_ = np.zeros((m + 1, n + 1, 3))
        for i in range(n + 1):
            a = i / n * math.tau; fr = .5 + .5 * math.cos(a); e0 = math.radians(lerp(low, up, fr ** 1.4))
            for j in range(m + 1):
                e = lerp(e0, math.pi / 2, j / m); d = V(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); h = tr.ray_cast(c + d * .4, -d, .4); R = (h[0] - c).length if h[0] else .1; R = min(R, .135); G_[j, i] = (*(d * 1), R)[0:0] or (R, e, a)
        R = G_[:, :, 0]
        for _ in range(10): R[:, :-1] = (np.roll(R[:, :-1], 1, 1) + np.roll(R[:, :-1], -1, 1) + 2 * R[:, :-1]) / 4; R[1:-1] = (R[:-2] + R[2:] + 2 * R[1:-1]) / 4; R[:, -1] = R[:, 0]
        def p(i, j): I, Jq = int(round(i * n)), int(round(j * m)); r, e, a = G_[Jq, I]; q = r + thick + (fn(a, e, j) if fn else 0); return c + V(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)) * q
        K.grid(p, n, m, 'k', lambda q: q - c, 1); o = kitobj(K, name, dict(k=hexc(col)), lambda P: s.W(P, only='head'), 180); return subd(o, 1), c
    def knitcap(s, col='#7a2f26', seed=3):
        o, c = s.scalpcap('knit', 47, -8, .010, col, seed, lambda a, e, j: .011 * ss(1 - abs(j - .06) / .10) + .010 * ss((j - .45) * 2) * (1 + .5 * math.sin(a + 1)) + .003 * ss((j - .84) * 7)); P = co(o); N = nor(o); a = np.arctan2(P[:, 0], P[:, 2] - c.z); rib = np.sin(a * 58); h = P[:, 1]; setco(o, P + N * (.0013 * rib + .0020 * fbm(P, 22, 4) + .0008 * np.sin(h * 900))[:, None]); C = s.cloth(P, col, 101, .25) * (.82 + .22 * rib)[:, None]; paint(o, C); s.add(o, 1300, 'folk', 1.0)
    def coif(s, col='#e4ddcd', seed=4, wing=.018):
        o, c = s.scalpcap('coif', 56, -20, .006, col, seed, lambda a, e, j: .020 * ss((-math.cos(a) + .3) * 1.2) * ss((j - .1) * 4) * ss((1 - j) * 3) + wing * ss(1 - j / .12) * ss((math.cos(a) + .35) * 2) + .0035 * math.sin(a * 24) * ss((-math.cos(a)) * 2) * ss((.9 - j) * 3)); P = co(o); N = nor(o); setco(o, P + N * (.0014 * fbm(P, 34, 4))[:, None]); paint(o, s.cloth(P, col, 111, .07)); s.add(o, 1300, 'folk', 1.0)
    # ---------- hair ----------
    def strands(s, roots, length, width, flow, curl=.25, seg=6, lift=.012, seed=1, col=None, gap=.004, hit=None):
        """Cards with a picture of hair on them, combed from the root and falling over whatever is below."""
        r = np.random.default_rng(seed); tr = hit; c = s.hair if col is None else col; o = s.__dict__.setdefault('cards', dict(v=[], f=[], uv=[], n=[], c=[]))
        for p, n in roots:
            p, n = Vector(p), Vector(n).normalized(); d = (n * .55 + Vector(flow(p, n))).normalized(); L = length(p) * r.uniform(.8, 1.12); st = L / seg; w = width * r.uniform(.75, 1.25); k = len(o['v']); q = p - n * .002; col1 = c * r.uniform(.7, 1.35) * (1 + r.uniform(-.05, .05, 3)); u0 = r.integers(0, 4) / 4; ph = r.uniform(0, 6.28); sd = r.uniform(-.25, .25)
            for j in range(seg + 1):
                t = j / seg; h = tr.find_nearest(q); m = h[1] if h[0] else n
                if h[0]:
                    e = (q - h[0]).dot(m); want = gap + lift * math.sin(min(1, t * 1.3) * math.pi * .8) * .6
                    if e < want: q = q + m * (want - e)
                out = m; side = d.cross(out); side = side.normalized() if side.length > 1e-4 else V(1, 0, 0); side = (side + out * sd).normalized(); ww = w * (1 if t < .7 else 1 - .55 * (t - .7) / .3) * (.8 + .4 * min(1, t * 4))
                for a, u in ((-1, 0), (1, 1)): o['v'].append(q + side * a * ww * .5); o['uv'].append((u0 + (.01 + u * .98) / 4, t)); o['n'].append((out * .8 + (q - s.hc).normalized() * .6).normalized()); o['c'].append(col1 * (.55 + .45 * min(1, t * 3)))
                if j < seg: d = (d * .62 + Vector(flow(q, m)) * .55 + side * curl * math.sin(ph + t * 7) * .5).normalized(); q = q + d * st
            for j in range(seg): a = k + j * 2; o['f'].append([a, a + 1, a + 3, a + 2])
    def roots(s, test, n, seed):
        P = co(s.headhi); N = nor(s.headhi); ok = np.nonzero(test(P, N))[0]; r = np.random.default_rng(seed)
        if len(ok) == 0: return []
        pick = []; Q = P[ok]; sel = r.permutation(len(ok))[:n * 12]
        # spread evenly: keep a point only when no other is close
        area = max(1e-5, len(ok) / len(P)); d = .011; 
        while True:
            pick = []; 
            for i in sel:
                if all((Q[i] - Q[j]) @ (Q[i] - Q[j]) > d * d for j in pick[-400:]): pick.append(i)
                if len(pick) >= n: break
            if len(pick) >= n or d < .002: break
            d *= .8
        return [(P[ok[i]], N[ok[i]]) for i in pick]
    def grow(s, kind, length=.12, n=190, beardlen=.03, beard=0, moustache=0, below=None, width=.017, goat=0):
        s.hc = Vector((0, s.ear[1] + .02, s.ear[2] + .005)); E = np.array([0, s.ear[1], s.ear[2]]); obs = [s.headlow] + ([s.jk] if hasattr(s, 'jk') else []) + ([s.cl] if hasattr(s, 'cl') else []); tr = tree(*obs)
        def ang(P): r = P - E; return np.degrees(np.arctan2(np.abs(r[:, 0]), r[:, 2])), np.degrees(np.arctan2(r[:, 1], np.hypot(r[:, 0], r[:, 2])))
        def scalp(P, N): az, el = ang(P); near = np.hypot(np.abs(P[:, 0]) - s.ear[0], P[:, 1] - s.ear[1]) < .026; return (el > s.lineel(az) - 1) & ~(near & (np.abs(P[:, 2] - s.ear[2]) < .03)) & ((P[:, 1] < below) if below else True)
        def flow(p, n):  # down, away from the face, over the ears
            side = 1 if p.x > 0 else -1; return V(side * (.28 if p.y > s.ear[1] + .05 else .05), -.95, -.42 if p.z > s.ear[2] - .01 and p.y > s.ear[1] - .02 else -.10)
        if kind: R = s.roots(scalp, n, 3); s.strands(R, (lambda p: length * (1 if p[1] < s.ear[1] + .09 else 1.5)), width, flow, seed=5, hit=tr, seg=6 if length > .08 else 4)
        if beard: s.strands(s.roots(lambda P, N: (P[:, 1] < s.bl(P) - .002) & (ang(P)[0] < 76) & (P[:, 1] > s.chin[1] - .034) & (np.hypot(P[:, 0] / .031, (P[:, 1] - s.mouth[1]) / .0135) > 1) & (N[:, 1] > -.96) & ((np.abs(P[:, 0]) < goat) & (P[:, 1] < s.mouth[1] - .010) if goat else True), beard, 7), lambda p: beardlen * (.55 + .75 * math.exp(-((p[0] / .035) ** 2)) * (1 if p[1] < s.mouth[1] else .5)), .011, lambda p, n: V(-p.x * 1.5, -.95, .28 if p.y > s.chin[1] - .01 else .05), .15, 4, .006, 9, s.hair * .95, .0015, tree(s.headlow))
        if moustache: s.strands(s.roots(lambda P, N: (np.abs(P[:, 0]) < .030) & (P[:, 1] > s.mouth[1] + .0085 - np.abs(P[:, 0]) * .10) & (P[:, 1] < s.mouth[1] + .019 - np.abs(P[:, 0]) * .15) & (P[:, 2] > s.mouth[2] - .022), moustache, 8), lambda p: .020 + abs(p[0]) * .3, .007, lambda p, n: V((1 if p.x > 0 else -1) * .85, -.62, .12), .1, 4, .004, 4, s.hair * .9, .0015, tree(s.headlow))

    # ---------- lighter mesh, one picture, export ----------
    def finish(s, out, size=1024, preview_=None):
        t0 = time.time(); lows = []; sc = bpy.context.scene
        for o in bpy.data.objects: o.hide_render = True
        his = [p[0] for p in s.parts]
        for hi in his: hi.hide_render = False
        mats = {}; vc = bpy.data.materials.new('vc'); vc.use_nodes = True; nt = vc.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'C'; B = nt.nodes.get('Principled BSDF'); nt.links.new(a.outputs[0], B.inputs['Base Color']); B.inputs['Roughness'].default_value = .8
        for k, (hi, tris, mat, uvw) in enumerate(s.parts):
            hi.data.materials.clear(); hi.data.materials.append(vc); lo = copy(hi, 'lo'); lo.data.materials.clear(); lo.data.calc_loop_triangles(); n = len(lo.data.loop_triangles)
            if n > tris:
                d = lo.modifiers.new('d', 'DECIMATE'); d.ratio = tris / n
                if hi.name.startswith('head'):
                    P = co(lo); X = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); keep = np.maximum.reduce([gs(X, (abs(s.b.eyec['L'][0]), s.eyes[1], s.b.eyec['L'][2] + .01), (.024, .016, .04)), gs(X, s.mouth, (.034, .016, .05)), gs(X, s.nose, (.022, .022, .05)), .35 * gs(X, s.mouth + [0, .03, -.02], (.07, .08, .06))]); g = lo.vertex_groups.new(name='dec')
                    for q, x in enumerate(1 - .93 * np.clip(keep * 1.3, 0, 1)): g.add([q], float(x), 'REPLACE')
                    d.vertex_group = 'dec'; d.vertex_group_factor = 6
                freeze(lo)
                if lo.vertex_groups.get('dec'): lo.vertex_groups.remove(lo.vertex_groups['dec'])
            if lo.data.color_attributes.get('C'): lo.data.color_attributes.remove(lo.data.color_attributes['C'])
            if not lo.data.uv_layers: lo.data.uv_layers.new(name='UV')
            lo.data.uv_layers[0].name = 'UV'; m = mats.get(mat) or mats.setdefault(mat, bpy.data.materials.new(mat)); lo.data.materials.append(m); at = lo.data.attributes.new('part', 'INT', 'FACE'); at.data.foreach_set('value', [k] * len(lo.data.polygons)); smooth(lo); lows.append(lo)
        sel = lambda obs, act: ([o.select_set(o in obs) for o in bpy.context.view_layer.objects if o], setattr(bpy.context.view_layer.objects, 'active', act))
        sel(lows, lows[0]); bpy.ops.object.join(); L = bpy.context.view_layer.objects.active; L.name = 'L'; me = L.data; sc.tool_settings.use_uv_select_sync = True; pt = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', pt); wrap = np.array([p[0].name[:4] not in ('head', 'hand', 'eyeL', 'eyeR') for p in s.parts])
        me.polygons.foreach_set('select', wrap[pt]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0, correct_aspect=False); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); me = L.data
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', ls); pl = np.repeat(pt, ls); uv *= np.array([p[3] for p in s.parts])[pl][:, None]; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=.0035, margin_method='FRACTION', scale=True); bpy.ops.object.mode_set(mode='OBJECT'); me = L.data
        # bake every part from its own detailed version
        sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = .35; im = {}
        for n, cs in (('col', 'sRGB'), ('ao', 'Non-Color'), ('nor', 'Non-Color')): im[n] = bpy.data.images.new(n, size, size, alpha=False, float_buffer=True); im[n].colorspace_settings.name = 'Non-Color'; im[n].generated_color = (.5, .5, 1, 1) if n == 'nor' else (0, 0, 0, 1)
        bm_ = bpy.data.materials.new('bake'); bm_.use_nodes = True; ti = bm_.node_tree.nodes.new('ShaderNodeTexImage'); bm_.node_tree.nodes.active = ti; bk = sc.render.bake; bk.use_selected_to_active = True; bk.margin = 0; bk.use_clear = False; pt = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', pt); L.hide_render = True
        for k, hi in enumerate(his):
            p = copy(L, 'p'); bm = bmesh.new(); bm.from_mesh(p.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(pt != k)[0]], context='FACES'); bm.to_mesh(p.data); bm.free(); p.data.materials.clear(); p.data.materials.append(bm_); p.hide_render = False; p.data.polygons.foreach_set('material_index', [0] * len(p.data.polygons)); sel([hi, p], p); sk = hi.name[:4] in ('head', 'hand', 'eyeL', 'eyeR'); bk.cage_extrusion = .0022 if sk else .012; bk.max_ray_distance = .006 if sk else .03
            for n, ty, smp in (('col', 'DIFFUSE', 1), ('nor', 'NORMAL', 1), ('ao', 'AO', 20)):
                ti.image = im[n]; sc.cycles.samples = smp; kw = dict(pass_filter={'COLOR'}) if ty == 'DIFFUSE' else {}; bpy.ops.object.bake(type=ty, use_clear=False, margin=0, **kw)
            bpy.data.objects.remove(p)
        A = {n: (lambda a: a.reshape(size, size, 4)[::-1, :, :3])(np.array(i.pixels[:], np.float32)) for n, i in im.items()}; hole = A['ao'].max(-1) <= 0; from PIL import Image
        c = A['col']; ao = A['ao'][..., :1]
        for _ in range(1): b_ = ao.copy(); w = (~hole).astype(np.float32)[..., None]; num = sum(np.roll(ao * w, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)); den = sum(np.roll(w, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)); ao = np.where(w > 0, num / np.maximum(den, 1), ao)
        c = c * (.30 + .70 * np.clip(ao, 0, 1) ** 1.15)
        def fill(a, it=10):
            h = hole.copy()
            for _ in range(it):
                if not h.any(): break
                w = (~h).astype(np.float32)[..., None]; num = sum(np.roll(a * w, d, (0, 1)) for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))); den = sum(np.roll(w, d, (0, 1)) for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))); g = (den[..., 0] > 0) & h; a = a.copy(); a[g] = num[g] / den[g]; h &= ~g
            m = a[~hole].mean(0); a[h] = m; return a
        c = fill(c); srgb = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055); n_ = fill(A['nor']); os.makedirs(out, exist_ok=True); fn = f'{out}/{s.n}'
        Image.fromarray((np.clip(srgb, 0, 1) * 255 + .5).astype(np.uint8)).save(fn + '.webp', quality=88, method=5); Image.fromarray((np.clip(n_, 0, 1) * 255 + .5).astype(np.uint8)).save(fn + '_n.webp', quality=86, method=5)
        col = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); col.data.foreach_set('color', np.ones(len(me.loops) * 4, np.float32))
        if 'cards' in s.__dict__:
            o = s.cards; h = bpy.data.meshes.new('hair'); h.from_pydata([(p.x, -p.z, p.y) for p in o['v']], [], o['f']); u = h.uv_layers.new(name='UV'); u.data.foreach_set('uv', [c for f in o['f'] for i in f for c in o['uv'][i]]); ca = h.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); ca.data.foreach_set('color', np.array([[*np.clip(o['c'][i], 0, 1), 1] for f in o['f'] for i in f], np.float32).ravel()); h.materials.append(bpy.data.materials.new('strand')); H = smooth(link(h, 'H')); h.normals_split_custom_set_from_vertices([(n.x, -n.z, n.y) for n in o['n']]); P = co(H); W = np.zeros((len(P), len(BN))); k = sst(s.chin[1] + .01, s.chin[1] - .07, P[:, 1]) * .55; W[:, BN.index('head')] = 1 - k; W[:, BN.index('chest')] = k; groups(H, W); sel([H, L], L); bpy.ops.object.join(); L = bpy.context.view_layer.objects.active; me = L.data
        me.color_attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = me.color_attributes.find('Col'); [me.color_attributes.remove(me.color_attributes[k]) for k in [a.name for a in me.color_attributes] if k != 'Col']; me.attributes.remove(me.attributes['part']); L.name = s.n + '_mesh'; ar = bpy.data.armatures.new(s.n + '_rig'); rig = bpy.data.objects.new(s.n, ar); bpy.context.collection.objects.link(rig); sel([rig], rig); bpy.ops.object.mode_set(mode='EDIT')
        for n in BN: p = s.b.JJ[n]; e = ar.edit_bones.new(n); e.head = (p[0], -p[2], p[1]); e.tail = (p[0], -p[2], p[1] + .08); e.roll = 0; e.parent = ar.edit_bones.get(PARENT[n]) if PARENT[n] else None
        bpy.ops.object.mode_set(mode='OBJECT'); L.parent = rig; m = L.modifiers.new('rig', 'ARMATURE'); m.object = rig; L.hide_render = False; me.calc_loop_triangles(); export([rig], fn + '.glb'); print('done', s.n, len(me.loop_triangles), 'tris', round(time.time() - t0, 1), 's finish')
        if preview_:
            for hi in his: hi.hide_render = True
            def img(p, non): i = bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name = 'Non-Color' if non else 'sRGB'; return i
            ci, ni = img(fn + '.webp', 0), img(fn + '_n.webp', 1); st = bpy.data.images.load(os.path.abspath(f'{out}/strand.webp')) if os.path.exists(f'{out}/strand.webp') else None
            for m in me.materials:
                m.use_nodes = True; t = m.node_tree; b = t.nodes.get('Principled BSDF'); q = t.nodes.new('ShaderNodeTexImage')
                if m.name.startswith('strand'):
                    v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; q.image = st; t.links.new(v.outputs[0], mx.inputs[6]); t.links.new(q.outputs[0], mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs['Base Color']); t.links.new(q.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5
                else: q.image = ci; t.links.new(q.outputs[0], b.inputs['Base Color']); w = t.nodes.new('ShaderNodeTexImage'); w.image = ni; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(w.outputs[0], nm.inputs[1]); t.links.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = dict(skin=.5, eye=.12).get(m.name.split('.')[0], .85)
            if 'coat' in [m.name for m in me.materials]: pass
            e = s.eyes[1]; preview(os.path.abspath(preview_ + '_a.png'), (.9, 1.25, 2.9), (0, .88, 0), (560, 900), 12, 40, (-.5, .7, .8)); preview(os.path.abspath(preview_ + '_b.png'), (.20, e + .02, .78), (0, e - .045, .02), (760, 900), 16, 32, (-.7, .55, .8))
def strandtex(path):  # four locks next to each other
    from PIL import Image, ImageDraw, ImageFilter
    W_, H_ = 1024, 512; r = random.Random(4); a = Image.new('L', (W_, H_), 0); c = Image.new('L', (W_, H_), 150); da, dc = ImageDraw.Draw(a), ImageDraw.Draw(c)
    for q in range(4):
        x0 = q * 256
        for i in range(210):
            u = r.gauss(.5, .20); L = r.uniform(.35, 1.0) ** .8 * (1 - abs(u - .5) * .9); p = r.uniform(0, 6.28); g = r.randint(95, 255); w = r.choice([1, 1, 2, 2, 3]); pts = [(x0 + min(251, max(5, 256 * (u + .025 * math.sin(p + t * 5) * t + (u - .5) * -.22 * t))), H_ * t * L) for t in [k / 14 for k in range(15)]]; dc.line(pts, fill=g, width=w + 1); da.line(pts, fill=255, width=w)
    c = c.filter(ImageFilter.GaussianBlur(.5)); Image.merge('RGBA', (c, c, c, a)).resize((512, 512), Image.LANCZOS).save(path, quality=88, method=5, exact=True)

def who(n):
    F = lambda **k: {a.replace('__', '/').replace('_', '-'): v for a, v in k.items()}
    if n == 'sailor1':  # young sailor: knitted cap, loose jacket, wide slops, bare throat with neckerchief
        s = Person(n, dict(sex='male', age=.12, muscle=.35, weight=-.25, height=1.74, face=F(head__head_oval=.5, nose__nose_scale_vert_incr=.4, chin__chin_prominent_incr=.3, cheek__l_cheek_bones_incr=.6, cheek__r_cheek_bones_incr=.6)), '#d29a74', 11, iris='#5f8296', grip=True)
        s.breeches('#8d8468', loose=.075, length=-.11, gather=False, sag=.05); s.legs('#b9ad93', shoe='#4a3322'); s.jacket('#e9e4da', tail=.13, flare=.05, belt=True, buttons='#6b4a2a', nb=8, loose=.018, grow=.10); s.collar('#8e2f25', r=.075, points=.035, stand=False); s.head(stubble=.55, hair='#6b4526', old=.05); s.hands(); s.knitcap('#7d2d25'); s.grow(1, length=.085, n=170, width=.016, below=s.ear[1] + .055)
    elif n == 'sailor2':  # older, heavy bosun: brimmed hat, full beard, gathered breeches
        s = Person(n, dict(sex='male', age=.52, muscle=.35, weight=.42, height=1.72, face=F(head__head_square=.5, nose__nose_scale_horiz_incr=.6, nose__nose_volume_incr=.4, head__head_fat_incr=.3)), '#c98d68', 12, iris='#6b6a4c', grip=True)
        s.breeches('#54493a', loose=.07, length=-.05); s.legs('#8f8672', shoe='#38261a'); s.jacket('#e9e4da', tail=.16, flare=.08, belly=.035, buttons='#8a6a3a', nb=10, loose=.018); s.collar('#cfc6b2', r=.085, points=.02); s.head(beard=1, hair='#6e5136', old=.55); s.hands(); s.hat('#3a2d22', brim=.075, high=.095, band=None, slouch=.75, seed=7); s.grow(1, length=.12, n=170, beard=330, moustache=70, beardlen=.055, below=s.ear[1] + .06)
    elif n == 'captain':  # wide hat with feather, doublet with braid, falling band, cloak, boots
        s = Person(n, dict(sex='male', age=.38, muscle=.25, weight=.12, height=1.79, face=F(head__head_rectangular=.5, nose__nose_hump_incr=.5, nose__nose_scale_vert_incr=.4, cheek__l_cheek_bones_incr=.5, cheek__r_cheek_bones_incr=.5)), '#d39c78', 13, iris='#6d7f63', grip=True)  # hands closed: he holds the wheel, and they are your hands too
        s.breeches('#3b3128', loose=.06, length=-.04); s.legs('#c9bfa8', shoe='#33211a', boots=True); s.jacket('#e9e4da', sleeve=1.93, tail=.15, flare=.10, buttons='#c39a45', nb=14, trim='#b98f3e', loose=.014, grow=.05); s.cuffs(long=.075); s.collar('#ece6d8', r=.125, points=.045); s.cloak('#241f1c', .56); s.head(hair='#4a2d1a', old=.35); s.hands(.01); s.hat('#211b17', brim=.115, high=.115, band='#7a2a1e', feather='#a8342a', slouch=.8, seed=5); s.grow(1, length=.21, n=230, beard=90, goat=.020, moustache=90, beardlen=.05, width=.019, below=s.ear[1] + .06)
    elif n == 'guide':  # innkeeper type: grey hair, sleeveless look
        s = Person(n, dict(sex='male', age=.68, muscle=.0, weight=.25, height=1.70, face=F(head__head_round=.5, nose__nose_scale_horiz_incr=.4, nose__nose_point_down=.3)), '#d59f7e', 14, iris='#60798c')
        s.breeches('#4a3d30', loose=.055, length=-.045); s.legs('#bdb29a', shoe='#36251a'); s.jacket('#4f6a52', sleeve=1.93, tail=.17, flare=.09, belly=.03, buttons='#a98540', nb=12, mat='folk'); s.cuffs(long=.05); s.collar('#e6dfd0', r=.105, points=.03); s.head(beard=1, hair='#9c9284', old=.8); s.hands(.01); s.hat('#2b231d', brim=.09, high=.10, band='#4a3626', slouch=.6, seed=9); s.grow(1, length=.14, n=180, beard=260, moustache=80, beardlen=.05, below=s.ear[1] + .06)
    elif n == 'scholar':  # collector: black silk, millstone ruff, cloak, bald with grey sides
        s = Person(n, dict(sex='male', age=.85, muscle=-.3, weight=.05, height=1.73, face=F(head__head_oval=.6, nose__nose_scale_vert_incr=.5, nose__nose_hump_incr=.4)), '#dcab8b', 15, iris='#54718a')
        s.breeches('#211d1b', loose=.05, length=-.04); s.legs('#2b2725', shoe='#1c1512'); s.jacket('#26211f', sleeve=1.93, tail=.15, flare=.08, buttons='#3a332c', nb=18, belt=False, mat='folk', grow=.04); s.cuffs(long=.06); s.ruff(.115); s.cloak('#1d1a19', .66); s.head(beard=1, hair='#bdb3a2', old=1); s.hands(.01); s.grow(0, beard=300, moustache=80, beardlen=.075); s.scholarcap()
    elif n == 'wright':  # shipwright: shirt with rolled sleeves, leather apron, cap
        s = Person(n, dict(sex='male', age=.4, muscle=.75, weight=.22, height=1.76, face=F(head__head_square=.7, chin__chin_width_incr=.5, nose__nose_scale_horiz_incr=.3)), '#cb9069', 16, iris='#5c4a34')
        s.breeches('#6a5a44', loose=.06, length=-.06); s.legs('#a99e86', shoe='#3f2b1d'); s.jacket('#d8cfbb', tail=.10, flare=.03, sleeve=1.12, buttons=None, placket=True, loose=.024, grow=.13, mat='folk', bend=.12); s.collar('#d8cfbb', r=.075, points=.035, stand=False); s.apron_('#6b4a30'); s.head(stubble=1, hair='#3f2a1c', old=.35); s.hands(.26); s.knitcap('#43505a'); s.grow(1, length=.06, n=150, moustache=70, below=s.ear[1] + .055)
    elif n == 'woman1':  # young market woman
        s = Person(n, dict(sex='female', age=.10, muscle=0, weight=.05, height=1.63, face=F(head__head_oval=.6, cheek__l_cheek_volume_incr=.3, cheek__r_cheek_volume_incr=.3)), '#e2b192', 17, iris='#5b84a0')
        s.skirt('#7c3029', full=.20); s.jacket('#3f5870', sleeve=1.93, tail=0, buttons='#a98540', nb=9, belt=False, loose=.010, grow=.035, mat='folk', placket=True); s.cuffs(long=.05); s.collar('#e9e3d5', r=.15, points=.06, stand=False, slit=False); s.shoes(); s.head(hair='#8a5c33', brow=.75, hairline=54); s.hands(.01); s.coif(); s.waistband('#e4ddcd')
    elif n == 'woman2':  # older woman, sturdier
        s = Person(n, dict(sex='female', age=.62, muscle=0, weight=.45, height=1.60, face=F(head__head_round=.6, nose__nose_scale_horiz_incr=.4)), '#d7a283', 18, iris='#66705a')
        s.skirt('#38505f', full=.22, apron='#b9c0c2'); s.jacket('#4b3a33', sleeve=1.93, tail=0, buttons='#7a5f34', nb=10, belt=False, loose=.012, grow=.045, mat='folk'); s.cuffs(long=.045); s.collar('#ddd6c6', r=.155, points=.06, stand=False, slit=False); s.shoes(); s.head(hair='#8d857c', brow=.7, old=.6, hairline=54); s.hands(.01); s.coif(wing=.010); s.waistband('#b9c0c2')
    return s
def _apron(s, col):
    o = copy(s.jk, 'lapr'); P = co(o); tr = tree(s.jk, s.br); n, m = 40, 40; V_ = []; y1, y0 = s.neck - .13, s.knee + .02
    for j in range(m + 1):
        y = lerp(y1, y0, j / m)
        for i in range(n + 1):
            u = i / n * 2 - 1; w = lerp(.105, .19, ss((y1 - y) / .22)); x = u * w; h = tr.ray_cast(V(x, max(y, s.hip - .1), .6), V(0, 0, -1)); V_.append([x, y, (h[0].z if h[0] else .05) + .012 + max(0, s.hip - .1 - y) * .10])
    bpy.data.objects.remove(o); V_ = np.array(V_); Z = V_[:, 2].reshape(m + 1, n + 1)
    for _ in range(6): Z[:, 1:-1] = (Z[:, :-2] + Z[:, 2:] + 2 * Z[:, 1:-1]) / 4; Z[1:-1] = (Z[:-2] + Z[2:] + 2 * Z[1:-1]) / 4
    V_[:, 2] = Z.ravel() + .008; me = bpy.data.meshes.new('lapr'); me.from_pydata(toB(V_).tolist(), [], [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(m) for i in range(n)]); o = smooth(link(me, 'lapr')); drape(o, lambda P: np.maximum(sst(.03, .01, y1 - P[:, 1]), sst(.02, .008, np.abs(P[:, 1] - s.waist))), [s.jk, s.br], frames=18, grow=.01, bend=2, mass=.5); groups(o, s.W(co(o), .5)); hi = subd(copy(o, 'lapr_hi'), 2); P = co(hi); N = nor(hi); C = s.cloth(P, col, 121, .45); C = mix(C, C * 1.6, .5 * sst(.15, .7, noise(P, 13, 4))); C = mix(C, C * .5, .7 * sst(.6, .8, np.abs(noise(P * [60, 25, 60], 1, 6)))); setco(hi, P + N * (.0015 * fbm(P, 40, 5))[:, None]); paint(hi, C); s.add(hi, 700, 'folk', 1.0); tr = tree(s.jk, o); K = Kit(9); s.band(K, tr, s.waist - .010, s.waist + .010, .004, 'b')
    for q in (1, -1): K.tube([V(*[q * lerp(.095, .075, t), 0, 0]) + (lambda h: V(0, 0, 0) if not h[0] else V(0, h[0].y, h[0].z + .005))(tr.ray_cast(V(q * lerp(.095, .075, t), lerp(y1 - .01, s.neck - .028, t), .6), V(0, 0, -1))) for t in [k / 8 for k in range(9)]], .007, 'b', 6, sq=.35)
    s.add(kitobj(K, 'straps', dict(b=hexc('#4a3322')), s.W), 420, 'folk', .6)
def _wband(s, col): K = Kit(12); s.band(K, tree(s.jk, s.br), s.waist - .018, s.waist + .016, .010, 'b'); s.add(kitobj(K, 'wband', dict(b=hexc(col)), s.W), 330, 'folk', .7)
Person.waistband = _wband
def _shoes(s): s.legs('#cfc7b5', shoe='#33241b')
def _scap(s):
    o, c = s.scalpcap('knit', 60, 12, .007, '#1b1817', 6, lambda a, e, j: .004 * ss((j - .4) * 2)); P = co(o); N = nor(o); setco(o, P + N * (.0012 * fbm(P, 30, 4))[:, None]); paint(o, s.cloth(P, '#211d1c', 131, .2)); s.add(o, 1000, 'folk', .9); s.grow(1, length=.075, n=150, width=.015, below=s.ear[1] + .05)
Person.apron_, Person.shoes, Person.scholarcap = _apron, _shoes, _scap
if __name__ == '__main__':
    n, out = sys.argv[1:3]; t = time.time(); os.makedirs(out, exist_ok=True)
    if n == 'strand': strandtex(f'{out}/strand.webp'); sys.exit()
    reset(); s = who(n); print('dressed', n, round(time.time() - t, 1), 's'); s.finish(out, int(os.environ.get('SIZE', 1024)), sys.argv[3] if len(sys.argv) > 3 else None); print('total', n, round(time.time() - t, 1), 's')

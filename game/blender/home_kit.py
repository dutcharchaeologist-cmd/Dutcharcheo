"""Tools for home.py: beams with rounded edges, cloth, casks, jugs and other parts that come back in several models."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
PI = math.pi; MODELS, OUT = {}, []
def model(f): MODELS[f.__name__] = f; return f
def rgb(h): return tuple((lambda c: c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
TINT = {'tinted', 'glazed', 'dyed', 'cabbage'}  # white materials that take their colour from the faces: matt, shiny, woven
PLAIN.discard('stone'); SOFT.update(dyed=.10, cloth=.3, tinted=.12, glazed=.12, carpet=.25, delft=.2, trim=.12)

FLAT = {'iron', 'steel', 'gold', 'rope', 'leather', 'black', 'lamp', 'metal', 'pewter', 'silver', 'brass', 'tinted', 'glazed', 'hide', 'ripple', 'ember', 'flame', 'mirror', 'hairs', 'cabbage'}  # materials without a picture
METAL = dict(brass=rgb('#c98f38'), gold=rgb('#d9a441'), pewter=rgb('#a19c93'), silver=rgb('#e4e4e0'), steel=rgb('#8d9293'))  # one shiny material, the colour lies in the points
FINE = {'waxed': 2, 'ebony': 2, 'birch': 1.4}  # furniture has a finer grain than ships
class H(Kit):
    """Kit with a colour of its own for every face or corner, joined corners, and beams whose rounded edges cost little.
    hue = colour of the next parts, vc = function (point -> colour) instead, tone = colours for the points of the next part only, lod = fewer sides on round things, firm = carving that thin() must leave alone."""
    def __init__(s, seed=1, lod=1.0): super().__init__(seed); s.c = []; s.sf = []; s.hue = (1, 1, 1); s.vc = None; s.lod = lod; s.round = s.firm = False; s.fm = []; s.tone = None
    def raw(s, verts, faces, mat, var=1.0, uvs=None, M=None, smooth=True, jitter=0.0, grain=None):
        metal = METAL.get(mat); mat = 'metal' if metal else mat; v0, f0 = len(s.v), len(s.f); super().raw(verts, faces, mat, var, uvs, M, smooth, jitter, grain); seen, to, keep, F = {}, [], [], []
        for p in s.v[v0:]:
            k = (round(p.x, 5), round(p.y, 5), round(p.z, 5))
            if k not in seen: seen[k] = v0 + len(keep); keep.append(p)
            to.append(seen[k])
        s.v[v0:] = keep; s.wt[v0:] = [None] * len(keep)
        for q in zip(s.f[f0:], s.uv[f0:], s.m[f0:], s.k[f0:], s.smooth[f0:]):
            g = [to[i - v0] for i in q[0]]; pick = [i for i in range(len(g)) if g[i] != g[i - 1]]
            if len(set(g)) == len(pick) > 2: F.append(([g[i] for i in pick], [q[1][i] for i in pick], *q[2:]))
        for n, L in enumerate((s.f, s.uv, s.m, s.k, s.smooth)): L[f0:] = [x[n] for x in F]
        if mat in FLAT: s.uv[f0:] = [[(0, 0)] * len(f[0]) for f in F]
        elif F:
            z = FINE.get(mat, 1); lo = [min(u[i] for f in F for u in f[1]) for i in (0, 1)]; sp = [max(u[i] for f in F for u in f[1]) - lo[i] for i in (0, 1)]
            if z != 1 or min(lo) < 0 or max(lo[0] + sp[0], lo[1] + sp[1]) > 1: k = [min(z, .998 / max(q, 1e-6)) for q in sp]; o = [s.r.random() * max(0, .998 - q * w) for q, w in zip(sp, k)]; s.uv[f0:] = [[tuple((u[i] - lo[i]) * k[i] + o[i] for i in (0, 1)) for u in f[1]] for f in F]
        s.sf += [s.round] * len(F); s.fm += [s.firm] * len(F); tn, s.tone = s.tone, None; tn = tn and dict(zip(to, tn)); s.c += [[tn[i] for i in f[0]] if tn else [s.vc(s.v[i]) for i in f[0]] if s.vc and mat in TINT else metal or (s.hue if mat in TINT else (1, 1, 1)) for f in F]
    def sides(s, n, least=5): return max(least, round(n * s.lod))
    def soft(s, f, *a, **k): s.round = True; f(*a, **k); s.round = False  # round things stay smooth, however few sides they have
    def lathe(s, prof, n, mat, *a, **k): s.soft(super().lathe, prof, s.sides(n), mat, *a, **k)
    def tube(s, pts, r, mat, n=8, *a, **k): s.soft(super().tube, pts, r, mat, s.sides(n, 3 if n < 5 else 4), *a, **k)
    def ball(s, r, mat, M=None, seg=12, *a, **k): s.soft(super().ball, r, mat, M, s.sides(seg, 5), *a, **k)
    def torus(s, R, r, mat, M=None, n=20, k=8, var=1.0, arc=math.tau): s.soft(super().tube, [(math.cos(a) * R, 0, math.sin(a) * R) for a in [i / s.sides(n, 6) * arc for i in range(s.sides(n, 6) + 1)]], r, mat, s.sides(k, 3), var=var, M=M, caps=arc < 6.2)
    def thin(s, tris, more=(), hold=('dyed', 'cloth', 'carpet', 'delft', 'fur', 'hairs', 'wallmap', 'lidpaint', 'mirror', 'plaster', 'cabbage', 'wicker', 'hide')):
        """Leaves points out of round things, the least visible first, until about so many triangles are left. Boards, carving, cloth and pictures stay as they are."""
        hold = (*hold, *more); n = [len(f) - 2 for f in s.f]; sel = [i for i, m in enumerate(s.m) if s.sf[i] and not s.fm[i] and s.mats[m] not in hold]; a = sum(n[i] for i in sel); fixed = sum(n) - a
        if sum(n) <= tris or not sel: return
        used = sorted({v for i in sel for v in s.f[i]}); to = {v: k for k, v in enumerate(used)}; me = bpy.data.meshes.new('thin'); me.from_pydata([tuple(s.v[v]) for v in used], [], [[to[v] for v in s.f[i]] for i in sel]); me.attributes.new('src', 'INT', 'FACE').data.foreach_set('value', sel); me.uv_layers.new(name='UV').data.foreach_set('uv', [c for i in sel for q in s.uv[i] for c in q]); ob = bpy.data.objects.new('thin', me); bpy.context.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = max(.38, (tris - fixed) / a); bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); src = [x.value for x in m2.attributes['src'].data]; uv = m2.uv_layers[0].data; P = [Vector(v.co) for v in m2.vertices]
        gone = set(sel); rest = [i for i in range(len(s.f)) if i not in gone]; u2 = sorted({v for i in rest for v in s.f[i]}); t2 = {v: k for k, v in enumerate(u2)}; o = len(u2); F, U, C, src2 = [[t2[v] for v in s.f[i]] for i in rest], [s.uv[i] for i in rest], [s.c[i] for i in rest], rest + src
        for p, i in zip(m2.polygons, src): F.append([v + o for v in p.vertices]); U.append([tuple(min(1, max(0, c)) for c in uv[l].uv) for l in p.loop_indices]); c = s.c[i]; C.append(c if not isinstance(c, list) else [c[min(range(len(s.f[i])), key=lambda k: (s.v[s.f[i][k]] - P[v]).length)] for v in p.vertices])
        s.v = [s.v[v] for v in u2] + P; s.wt = [None] * len(s.v); s.f, s.uv, s.c = F, U, C; s.m, s.k, s.smooth, s.sf, s.fm = ([L[i] for i in src2] for L in (s.m, s.k, s.smooth, s.sf, s.fm)); bpy.data.objects.remove(ob); bpy.data.meshes.remove(m2)
    def bx(s, w, h, d, mat, M=None, bev=.006, var=1.0, grain=None, n=1, wob=0, jit=.06, ends=None):
        """Beam or board: grain along the longest side, n pieces long, wob = how uneven. ends: 2 = rounded (long planks), 1 = flat, 0 = open (they sit inside something else)."""
        ends = (2 if n > 2 else 1) if ends is None else ends
        D = (w, h, d); g = D.index(max(D)) if grain is None else grain; p, q = ((1, 2), (2, 0), (0, 1))[g]; e = min(bev, min(D) * .3) if min(D) > .022 else 0; a, b, L = D[p] / 2, D[q] / 2, D[g] / 2; r = s.r
        if not e: n = max(1, n)
        ring = [(a, e - b), (a, b - e), (a - e, b), (e - a, b), (-a, b - e), (-a, e - b), (e - a, -b), (a - e, -b), (a, e - b)]; cap = [(a - e, e - b), (a - e, b - e), (e - a, b - e), (e - a, e - b)]; per = [0]
        for i in range(8): per.append(per[-1] + math.dist(ring[i], ring[i + 1]))
        o1, o2 = r.random() * 5, r.random() * 5; P, U, F = [], [], []
        def at(t, c): v = [0, 0, 0]; v[g] = t; v[p], v[q] = c; return V(*v)
        for j in range(n + 1):
            t = lerp(e - L, L - e, j / n); dx, dy = (r.uniform(-wob, wob), r.uniform(-wob, wob)) if wob else (0, 0)
            for i, (x, y) in enumerate(ring): P.append(at(t, (x + dx, y + dy))); U.append((t / 2 + o1, per[i] / 2 + o2))
        for j in range(n): F += [[j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9] for i in range(8)]
        if ends < 2:  # straight ends
            for i in range(9): P[i][g] = -L; P[n * 9 + i][g] = L
            if ends: k = len(P); P += [P[i].copy() for i in range(8)] + [P[n * 9 + i].copy() for i in range(8)]; U += [(c[1] / 2 + o2, c[0] / 2 + o1) for c in ring[:8]] * 2; F += [[k + i for i in range(8)][::-1], [k + 8 + i for i in range(8)]]
        for sg, o in ((-1, 0), (1, n * 9)) if ends > 1 else ():
            u = sg * L / 2 + o1; fl = (lambda f: f) if sg > 0 else (lambda f: f[::-1])
            for i in range(4):
                k = len(P); P += [at(sg * L, cap[i]), at(sg * L, cap[(i + 1) % 4])]; U += [(u, per[2 * i] / 2 + o2), (u, per[2 * i + 1] / 2 + o2)]; i0 = o + 2 * i; F += [fl([i0, i0 + 1, k + 1, k]), fl([i0 + 1, i0 + 2, k + 1])]
            k = len(P); P += [at(sg * L, c) for c in cap]; U += [(c[1] / 2 + o2, c[0] / 2 + o1) for c in cap]; F.append(fl([k, k + 1, k + 2, k + 3]))
        s.raw(P, F, mat, var, None if mat in PLAIN else U, M, True, jit)
    def field(s, w, h, M, mat, e=.035, d=.012, var=1.0):
        """Raised field of a panel: a rectangle with sloping edges, d proud of z = 0."""
        P = [(x * (w / 2 - i), y * (h / 2 - i), z) for i, z in ((0, 0), (e, d)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g = M.to_3x3() @ (V(0, 1, 0) if h > w else V(1, 0, 0))
        s.raw(P, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], mat, var, None, M, False, .05, max(range(3), key=lambda i: abs(g[i])))
    def panel(s, w, h, M, mat='waxed', fr=.07, th=.03, var=.8, e=.035, d=.012, inner=None):
        """Frame with a raised field. Front = +z, origin in the middle."""
        for q in (-1, 1): s.bx(fr, h, th, mat, M @ T(q * (w - fr) / 2, 0, 0), .004, var, 1, ends=0); s.bx(w - 2 * fr, fr, th, mat, M @ T(0, q * (h - fr) / 2, 0), .004, var, 0, ends=0)
        s.field(w - 2 * fr + .004, h - 2 * fr + .004, M @ T(0, 0, -.004), inner or mat, e, d, var * .95)
    def mould(s, w, d, prof, mat, M=None, var=.8, sides=True):
        """Moulding round the front and both sides of a box of w x d. prof = [(how far out, height)] from bottom to top."""
        P, U, F = [], [], []; L = 0
        for j, (o, y) in enumerate(prof):
            if j: L += math.dist(prof[j], prof[j - 1])
            q = [(-w / 2 - o, y, -d / 2), (-w / 2 - o, y, d / 2 + o), (w / 2 + o, y, d / 2 + o), (w / 2 + o, y, -d / 2)]
            for i in range(3): P += [q[i], q[i + 1]]; l = math.dist(q[i], q[i + 1]) / 2; U += [((i * 1.3 - l / 2), L / 2), ((i * 1.3 + l / 2), L / 2)]
        for j in range(len(prof) - 1): F += [[j * 6 + i, j * 6 + i + 1, j * 6 + i + 7, j * 6 + i + 6] for i in ((0, 2, 4) if sides else (2,))]
        s.raw(P, F, mat, var, U, M, True, .04)
    def disc(s, r, th, mat, M=None, n=16, bev=.004, var=1.0, rz=None):
        """Flat round board, lying down, with the grain along x."""
        s.poly([(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * (rz or r)) for i in range(n)], th, mat, (M or T()) @ T(0, 0, 0, -PI / 2), bev, var, 0 if M is None else None)
    def sheet(s, fn, nu, nv, mat, uv=None, thick=.004, var=1.0, back=True):
        """Cloth: a front, and a back that lies thick behind it (or only where back(point) says so). fn(u, v) -> point; front = the side that u x v points to."""
        A = np.array([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float); s.cloth(A, mat, uv, thick, var, back)
    def cloth(s, A, mat, uv=None, thick=.004, var=1.0, back=True):
        nv, nu = A.shape[0] - 1, A.shape[1] - 1; du = np.gradient(A, axis=1); dv = np.gradient(A, axis=0); N = np.cross(du, dv); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
        if uv is None: lu = np.concatenate([np.zeros((nv + 1, 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), 1)], 1).mean(0); lv = np.concatenate([np.zeros((1, nu + 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2), 0)], 0).mean(1); o = s.r.random() * 3; uv = lambda u, v: (lu[round(u * nu)] / 2 + o, lv[round(v * nv)] / 2 + o)
        U = [uv(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; F = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]
        s.raw([V(*p) for p in A.reshape(-1, 3)], F, mat, var, U)
        Q = (A - N * thick).reshape(-1, 3); F = [f[::-1] for f in F if not callable(back) or back(Q[f].mean(0))]
        if back and F: s.raw([V(*p) for p in Q], F, mat, var * .9, U)

CACHE = None
def done(K, name, angle=50, paint=None, tris=0, hold=(), **k):
    """Bake, colour, and let the big faces decide how the light falls, so that a rounded edge needs one step only. paint(points, materials) -> colour factor."""
    if tris: K.thin(tris, hold)
    k.setdefault('dist', .8); k.setdefault('samples', 64); o = K.build(name, angle=angle, **k); me = o.data; n = len(me.loops); c = np.empty(n * 4, np.float32); a = me.color_attributes['Col'].data; a.foreach_get('color', c); c = c.reshape(-1, 4); li = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', li)
    b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); lim = math.radians(angle), math.radians(84)
    for e in b.edges: e.smooth = len(e.link_faces) == 2 and all(f.smooth for f in e.link_faces) and e.calc_face_angle(0) < lim[all(K.sf[f.index] for f in e.link_faces)]
    b.to_mesh(me); b.free(); m = o.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='w'); me = o.data; N = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', N); lens = [len(f) for f in K.f]
    key = np.concatenate([li[:, None], np.round(N.reshape(-1, 3) * 24).astype(int), np.repeat(np.array(K.k) * 1000, lens).astype(int)[:, None]], 1); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); w = np.bincount(inv); c[:, :3] = np.stack([np.bincount(inv, c[:, i]) / w for i in range(3)], 1)[inv]
    c[:, :3] *= np.array([q for x, l in zip(K.c, lens) for q in (x if isinstance(x, list) else [x] * l)], np.float32)
    if paint: mt = np.repeat(np.array(K.m), lens); c[:, :3] *= paint(np.array([tuple(v) for v in K.v], np.float32)[li], np.array(K.mats)[mt])
    me.color_attributes['Col'].data.foreach_set('color', np.clip(c, 0, 1).reshape(-1)); return keep(o)
def keep(o):
    OUT.append(o)
    if CACHE: bpy.data.libraries.write(f'{CACHE}/{o.name}.blend', {o})
    return o

def noise3(P, f, seed=0):
    """Smooth random numbers 0..1 in space."""
    G = np.random.default_rng(seed).random((32, 32, 32)); q = np.asarray(P) * f + 64.5; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); g = lambda a, b, c: G[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]; x, y, z = t[..., 0], t[..., 1], t[..., 2]; L = lambda a, b, k: a + (b - a) * k
    return L(L(L(g(0, 0, 0), g(1, 0, 0), x), L(g(0, 1, 0), g(1, 1, 0), x), y), L(L(g(0, 0, 1), g(1, 0, 1), x), L(g(0, 1, 1), g(1, 1, 1), x), y), z)
def worn(top, amt=.22, seed=1):
    """Wood that was handled for years: pale where hands and jugs rub, darker blotches in between."""
    def f(P, m): n = noise3(P, 5, seed); k = 1 - amt * .6 + amt * 1.3 * n; k = np.where(P[:, 1] > top - .01, k * 1.10, k); return np.repeat(k[:, None], 3, 1)
    return f
def drape(A, lu, lv, hit, steps=260, it=8, bend=.5, pin=None, g=.0009, damp=.965):
    """Lets a sheet of cloth fall. A = points [row][column][xyz], lu / lv = distance between them, hit(points) keeps them outside things."""
    X = A.copy(); O = X.copy(); P0 = X[pin].copy() if pin is not None else None
    def con(a, b, L, k): d = b - a; l = np.linalg.norm(d, axis=2, keepdims=True); c = d * ((l - L) / np.maximum(l, 1e-9) * .5 * k); a += c; b -= c
    ld = math.hypot(lu, lv)
    for _ in range(steps):
        v = (X - O) * damp; O = X.copy(); X = X + v; X[..., 1] -= g
        for _ in range(it):
            for o in (0, 1): n = (X.shape[1] - o) // 2 * 2; con(X[:, o:o + n:2], X[:, o + 1:o + n:2], lu, 1); m = (X.shape[0] - o) // 2 * 2; con(X[o:o + m:2], X[o + 1:o + m:2], lv, 1)
            for o in (0, 1): m = (X.shape[0] - o) // 2 * 2; con(X[o:o + m:2, :-1], X[o + 1:o + m:2, 1:], ld, .5); con(X[o:o + m:2, 1:], X[o + 1:o + m:2, :-1], ld, .5)
            for s in (2, 4):
                for o in range(s): con(X[:, o:-s:2 * s], X[:, o + s::2 * s][:, :X[:, o:-s:2 * s].shape[1]], lu * s, bend); con(X[o:-s:2 * s], X[o + s::2 * s][:X[o:-s:2 * s].shape[0]], lv * s, bend)
            hit(X)
            if pin is not None: X[pin] = P0
    return X

# ---------- parts that come back in several models ----------
def under(K, lx, lz, top, s=.075, ap=.10, st=.105, mat='waxed', var=.7, bulb=.052, n=9):
    """Legs with a turned bulb, rails under the top and stretchers low over the floor. lx, lz = distance between the legs, top = underside of the table top."""
    y0, y1 = .16, top - ap - .015
    for x in (-lx / 2, lx / 2):
        for z in (-lz / 2, lz / 2):
            K.lathe([(s * .30, 0), (s * .48, .008), (s * .50, .028), (s * .36, .052)], n, mat, T(x, 0, z), var); K.bx(s, .11, s, mat, T(x, .105, z), .006, var, 1); K.bx(s, top - y1, s, mat, T(x, (y1 + top) / 2, z), .006, var, 1, ends=1)
            K.lathe([(a * bulb, lerp(y0, y1, b)) for a, b in ((.6, 0), (.86, .035), (.5, .09), (.76, .22), (1, .40), (.88, .56), (.48, .80), (.42, .88), (.8, .93), (.55, 1))], n, mat, T(x, 0, z), var)
    for z in (-lz / 2, lz / 2): K.bx(lx - s, ap, .026, mat, T(0, top - ap / 2, z), .004, var, ends=0); K.bx(lx - s, .05, .042, mat, T(0, st, z), .006, var * 1.12, ends=0)
    for x in (-lx / 2, lx / 2): K.bx(.026, ap, lz - s, mat, T(x, top - ap / 2, 0), .004, var, ends=0); K.bx(.042, .05, lz - s, mat, T(x, st, 0), .006, var * 1.12, ends=0)
def tankard(K, M, n=11, lid=True, mat='pewter'):
    K.lathe([(.050, 0), (.057, .004), (.049, .015), (.0440, .116), (.0468, .123)] + ([(.0475, .129), (.036, .143), (.011, .150), (.011, .163), (0, .169)] if lid else [(.041, .126), (.040, .02), (0, .018)]), n, mat, M)
    K.tube([M @ V(*p) for p in ((.043, .112, 0), (.070, .116, 0), (.089, .096, 0), (.088, .062, 0), (.068, .036, 0), (.046, .030, 0))], .0058, mat, 6, caps=False)
    if lid: K.bx(.014, .026, .016, mat, M @ T(.049, .143, 0, 0, 0, -.3), .004)
def jug(K, M, n=13, hue='#7a5230'):
    K.hue = rgb(hue); K.lathe([(.040, 0), (.044, .005), (.040, .015), (.062, .048), (.0735, .085), (.066, .122), (.044, .150), (.030, .165), (.028, .187), (.034, .201), (.027, .203), (.023, .175)], n, 'glazed', M)
    K.tube([M @ V(*p) for p in ((.030, .192, 0), (.058, .200, 0), (.079, .178, 0), (.077, .146, 0), (.060, .122, 0))], lambda t: .0075 + .002 * t, 'glazed', 6, caps=False)
def plate(K, M, r=.13, n=16, mat='pewter'):
    K.lathe([(r * a, b) for a, b in ((.70, .004), (1.0, .010), (.97, .0155), (.70, .0115), (.61, .003), (0, .003))], n, mat, M)
def cask(K, M, L=.78, R=.30, r=.245, n=16, rows=5, mat='oak', var=.85, hoop='iron', bung=True):
    """Cask lying along y of M: every stave its own shade, hoops near the ends and beside the belly."""
    rad = lambda y: r + (R - r) * math.cos(PI * y / L) ** .9 if abs(y) < L / 2 - 1e-6 else r
    for i in range(n): a0, a1 = i / n * math.tau, (i + 1) / n * math.tau; o = K.r.random() * 4; ys = [lerp(-L / 2, L / 2, j / rows) for j in range(rows + 1)]; K.raw([(math.cos(a) * rad(y), y, -math.sin(a) * rad(y)) for y in ys for a in (a0, a1)], [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(rows)], mat, var * K.r.uniform(.78, 1.12), [(y / 2 + o, q * .055 + i * .055) for y in ys for q in (0, 1)], M)
    for s in (1, -1):
        A = M @ T(0, s * L / 2, 0, 0 if s > 0 else PI); K.lathe([(r, 0), (r - .016, .001), (r - .02, -.028)], n, mat, A, var * .8)
        for i in range(4): w = 2 * (r - .02) / 4; x = -r + .02 + w * (i + .5); q = lambda e: math.sqrt(max(0, (r - .02) ** 2 - e * e)); xs = [x - w / 2 + .001, x, x + w / 2 - .001]; K.raw([(e, -.026, q(e)) for e in xs] + [(e, -.026, -q(e)) for e in xs[::-1]], [[0, 1, 2, 3, 4, 5]], mat, var * K.r.uniform(.7, .95), None, A, True, 0, max(range(3), key=lambda i: abs((A.to_3x3() @ V(0, 0, 1))[i])))
    for y, w in ((-.44, .03), (-.33, .026), (-.17, .026), (.17, .026), (.33, .026), (.44, .03)): y *= L; q0, q1 = rad(y - w / 2), rad(y + w / 2); K.lathe([(q0 - .002, y - w / 2), (q0 + .004, y - w / 2 + .002), (q1 + .004, y + w / 2 - .002), (q1 - .002, y + w / 2)] if n > 13 else [(q0 + .004, y - w / 2), (q1 + .004, y + w / 2)], n, hoop, M, .9)
    if bung: K.lathe([(.026, 0), (.024, .012), (0, .012)], 8, mat, M @ T(R - .002, 0, 0, 0, 0, -PI / 2), .5)
def pillow(K, M, a, b, t, hue='#efe7d6', n=7, mat='dyed', under=False):
    """Stuffed cushion with drawn-in sides; lies flat, a x b x t."""
    K.hue = rgb(hue)
    for s in (1, -1) if under else (1,):
        def f(i, j): u, v = i * 2 - 1, j * 2 - 1; h = ((1 - u ** 4) * (1 - v ** 4)) ** .55; return M @ V(a / 2 * u * (1 - .07 * (1 - v * v)), s * h * t / 2 * (1 + .12 * math.sin(u * 5 + v * 3)), s * b / 2 * v * (1 - .08 * (1 - u * u)) * -1)
        K.grid(f, n, n, mat, None, 1, lambda u, v, p: (u * a / 2, v * b / 2))
def folds(K, x0, x1, y0, y1, z, amp, waves, hue, mat='dyed', nu=26, nv=7, seed=1, gather=None, M=None, thick=.006, back=True):
    """Hanging cloth between x0 and x1 with irregular folds, from y1 down to y0. gather(v) -> (narrower, forward), v = 0 at the top."""
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(5)]; K.hue = rgb(hue); xm = (x0 + x1) / 2
    def f(u, v):
        t = 1 - v; w = u * waves * math.tau; s = math.sin(w + .9 * math.sin(u * 7 + ph[0]) + .25 * t * math.sin(u * 5 + ph[1])); k = (.55 + .45 * min(1, t * 3)) * (1 + .22 * math.sin(u * 9 + ph[2])); x = lerp(x0, x1, u) + .35 * amp * math.cos(w + ph[3]) * k; g = gather(t) if gather else (1, 0)
        p = V(xm + (x - xm) * g[0], lerp(y1, y0, t) + (.004 * math.sin(w * .5 + ph[4]) if t > .9 else 0), z + amp * s * k * (.6 + .4 * g[0]) + g[1]); return M @ p if M else p
    K.sheet(f, nu, nv, mat, None, thick, 1, back)
def log(K, a, b, r, black=.5, n=8, seed=0):
    """Split firewood: rough bark, burnt towards the end b (black = how far)."""
    a, b = V(*a), V(*b); R = random.Random(seed); w = [R.uniform(.82, 1.12) for _ in range(n)]; rows = 4; t = (b - a).normalized(); u = t.orthogonal().normalized(); v = t.cross(u); L = (b - a).length
    P = [a + (b - a) * (j / rows) + (u * math.cos(i / n * math.tau) + v * math.sin(i / n * math.tau)) * r * w[i % n] * (1 + .05 * math.sin(j * 2.1 + i)) for j in range(rows + 1) for i in range(n + 1)]; U = [(j / rows * L / 2 + seed, i / n * r * 3.1) for j in range(rows + 1) for i in range(n + 1)]
    for j in range(rows): K.raw(P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for i in range(n)], 'bark', .75 if j / rows < 1 - black else .16 + .1 * R.random(), U)
    for j, q in ((0, 1), (rows, .14)): f = [j * (n + 1) + i for i in range(n)]; K.raw(P, [f[::-1] if j == 0 else f], 'oak', q, [(p.y, p.z) for p in P])


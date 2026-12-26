"""The archaeological finds. Usage: python finds.py <work folder of finds_tex.py> <out.glb> [names ...]
Everything is built in decimetres (so that the kit can round the edges of small things) and made ten times as small at the end."""
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import geometry
from scipy.interpolate import CubicSpline
from scipy import ndimage as nd
import cv2
from finds_tex import around, outline
A = np.array; OUT = []
def vn(p, f=1., seed=0, o=3):
    """Soft noise in space, about -1..1, for a list of points."""
    p = np.asarray(p, float) * f + seed * 17.3; out, a, tot = 0, 1, 0
    for _ in range(o):
        i = np.floor(p).astype(np.int64); t = p - i; t = t * t * (3 - 2 * t); s = 0
        for c in range(8): d = A([c & 1, c >> 1 & 1, c >> 2 & 1]); h = np.sin((i + d) @ A([127.1, 311.7, 74.7])) * 43758.5453; s = s + np.prod(np.where(d, t, 1 - t), -1) * (h - np.floor(h))
        out = out + a * (s * 2 - 1); tot += a; a *= .5; p = p * 2.03 + 5.1
    return out / tot * 1.6
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
mix = lambda a, b, t: np.asarray(a) * (1 - np.asarray(t)[..., None]) + np.asarray(b) * np.asarray(t)[..., None]
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(p, a, b, r0, r1=None): a, b = A(a, float), A(b, float); ba = b - a; t = np.clip((p - a) @ ba / (ba @ ba), 0, 1); return np.linalg.norm(p - a - t[..., None] * ba, axis=-1) - (r0 + ((r0 if r1 is None else r1) - r0) * t)
def nets(f, lo, hi, res):
    """Skin of a solid that is given as a distance function (below 0 = inside)."""
    lo, hi = A(lo, float), A(hi, float); n = np.maximum(4, np.round((hi - lo) / res).astype(int)); h = (hi - lo) / n; g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i] + 1) * h[i] for i in range(3)], indexing='ij'), -1); D = f(g).astype(np.float32); s = D < 0
    C = [A([a, b, c]) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; cut = lambda q: s[q[0]:n[0] + q[0], q[1]:n[1] + q[1], q[2]:n[2] + q[2]]; k = sum(cut(q).astype(np.int8) for q in C); act = (k > 0) & (k < 8); idx = np.full(act.shape, -1, np.int64); I = np.argwhere(act); idx[act] = np.arange(len(I)); P, N = np.zeros((len(I), 3)), np.zeros(len(I))
    for q in C:
        for a in range(3):
            if q[a]: continue
            e = np.eye(3, dtype=int)[a]; d0, d1 = D[tuple((I + q).T)], D[tuple((I + q + e).T)]; m = (d0 < 0) != (d1 < 0); t = d0 / (d0 - d1 + 1e-12); P[m] += (I + q + e * t[:, None])[m]; N[m] += 1
    P = lo + P / N[:, None] * h; F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3; E = np.eye(3, dtype=int); x = np.take(s, range(n[a]), a); y = np.take(s, range(1, n[a] + 1), a); G = np.argwhere(x != y); G = G[(G[:, b] > 0) & (G[:, c] > 0) & (G[:, b] < n[b]) & (G[:, c] < n[c])]; q = np.stack([idx[tuple((G - v).T)] for v in (0 * E[b], E[b], E[b] + E[c], E[c])], 1); inn = s[tuple(G.T)]; F += [list(r if i else r[::-1]) for r, i in zip(q.tolist(), inn)]
    return P, F
def lighter(V, F, tris, smooth=0):
    me = bpy.data.meshes.new('t'); me.from_pydata([tuple(p) for p in V], [], F); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o)
    if smooth: s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .5
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / sum(len(f) - 2 for f in F)); d.use_collapse_triangulate = True; bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r = A([v.co[:] for v in m.vertices]), [list(p.vertices) for p in m.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(m); return r
def solid(K, f, lo, hi, res, tris, mat, smooth=1, **k): V, F = lighter(*nets(f, lo, hi, res), tris, smooth); put(K, V, F, mat, **k); return V
def put(K, V, F, mat, scale=.6, var=1., M=None):
    """A mesh with the picture laid on from the side that each face looks at. scale = decimetres per picture."""
    V = np.asarray(V, float); o = len(K.v); mi = K.mat(mat); K.v += [(M @ Vector(p)) if M else Vector(p) for p in V]; K.wt += [None] * len(V)
    for f in F: a, b, c = V[f[0]], V[f[1]], V[f[2]]; q = [(2, 1), (0, 2), (0, 1)][int(np.argmax(np.abs(np.cross(b - a, c - a))))]; K.f.append([i + o for i in f]); K.m.append(mi); K.k.append(var); K.smooth.append(True); K.uv.append([(V[i][q[0]] / scale, V[i][q[1]] / scale) for i in f])
def done(K, n, dist=.3, paint=None, s=.1, parent=None, **k):
    """Build, one colour per point (much smaller file), then the stains: paint(points, normals) gives a colour to multiply with. A dict gives one per material."""
    o = K.build(n, dist=dist, **k); me = o.data; nl, nv = len(me.loops), len(me.vertices); li = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', li); at = me.color_attributes.active_color; c = np.empty(nl * 4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); cnt = np.maximum(1, np.bincount(li, minlength=nv)); v = np.stack([np.bincount(li, c[:, i], nv) / cnt for i in range(3)], 1)
    P, N = np.empty(nv * 3, np.float32), np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', P); me.vertices.foreach_get('normal', N); g = lambda q: np.stack([q[0::3], q[2::3], -q[1::3]], 1); P, N = g(P), g(N); mi = np.zeros(nv, int); mi[li] = np.repeat(A(K.m), [len(f) for f in K.f])
    for i, m in enumerate(K.mats):
        f = paint.get(m) if isinstance(paint, dict) else paint
        if f and (mi == i).any(): w = mi == i; v[w] *= f(P[w], N[w])
    c[:, :3] = np.clip(v[li], 0, 1); at.data.foreach_set('color', c.reshape(-1)); me.transform(Matrix.Scale(s, 4)); me.update(); o.location = (0, 0, 0)
    if parent: o.parent = parent
    else: OUT.append(o)
    return o
def plate(K, polys, zf, zb, xy, uf, ub, mf, mb, inner=(), lines=(), ms=None, side=None):
    """A flat thing with holes, made from its outline: zf and zb give the height of front and back, xy, uf and ub the place and the picture for a point of the outline."""
    P, E = [], []
    for q in [p for p, _ in polys] + list(lines): o = len(P); P += [tuple(x) for x in q]; E += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]
    P += [tuple(x) for x in inner]; r = geometry.delaunay_2d_cdt([Vector(p) for p in P], E, [], 4, 1e-4); V = A([v[:] for v in r[0]]); T = [list(t) for t in r[2]]; T = [t if (V[t[1]][0] - V[t[0]][0]) * (V[t[2]][1] - V[t[0]][1]) < (V[t[1]][1] - V[t[0]][1]) * (V[t[2]][0] - V[t[0]][0]) else t[::-1] for t in T]  # y runs down in a picture, so this side looks at the viewer
    a, b = zf(V), zb(V); X = xy(V); n = len(V); K.raw(np.column_stack([X, a]), T, mf, 1, [tuple(q) for q in uf(V)]); K.raw(np.column_stack([X, b]), [t[::-1] for t in T], mb, 1, [tuple(q) for q in ub(V)]); cnt = {}
    for t in T:
        for i in range(3): cnt[(t[i], t[(i + 1) % 3])] = 1
    B = [e for e in cnt if (e[1], e[0]) not in cnt]; W, G, U = [], [], []
    for i, j in B: o = len(W); W += [(*X[j], a[j]), (*X[i], a[i]), (*X[i], b[i]), (*X[j], b[j])]; G.append([o, o + 1, o + 2, o + 3]); u = uf(V[[j, i]]) if side is None else None; U += [tuple(u[0]), tuple(u[1]), tuple(u[1]), tuple(u[0])] if side is None else [(X[j][0] / side + X[j][1] / side, a[j] / side), (X[i][0] / side + X[i][1] / side, a[i] / side), (X[i][0] / side + X[i][1] / side, b[i] / side), (X[j][0] / side + X[j][1] / side, b[j] / side)]
    K.raw(W, G, ms or mf, .8, U)
def pick(h, V, s=1.): return nd.map_coordinates(h, [np.clip(V[:, 1] * s, 0, h.shape[0] - 1), np.clip(V[:, 0] * s, 0, h.shape[1] - 1)], order=1)
def dots(mask, step, seed=1, clear=.6):
    """Points spread evenly inside a shape, not too close to its edge."""
    r = np.random.default_rng(seed); d = nd.distance_transform_edt(mask); H, W = mask.shape; o = []
    for j, y in enumerate(np.arange(step / 2, H, step * .87)):
        for x in np.arange(step / 2 + (j % 2) * step / 2, W, step):
            X, Y = x + r.uniform(-.2, .2) * step, y + r.uniform(-.2, .2) * step
            if d[min(H - 1, int(Y)), min(W - 1, int(X))] > step * clear: o.append((X, Y))
    return o
def foot(o, w, d, h=.07, slot=None):
    """Small dark museum stand under a thing that would not stand by itself."""
    K = Kit(99); K.box(w, h, d, 'find_stand', T(0, h / 2, 0), .012, 1, 0); [K.box(.05, .16, .035, 'find_stand', T(x, h + .06, z), .008, 1, 0) for x in (slot or ()) for z in (-.055, .055)]; return done(K, o.name + '_stand', .3, None, parent=o)
# ----- the finds -----
def pipe():
    K = Kit(1); B, d = A([.02, .115, 0]), A([math.sin(.50), math.cos(.50), 0]); t0, r0 = [-.05, 0, .05, .11, .18, .24, .30, .345], [.02, .050, .068, .087, .098, .098, .088, .080]; t1, r1 = [.03, .06, .11, .18, .24, .30, .345], [.0, .034, .062, .076, .077, .069, .063]
    def f(p):
        q = p - B; t = q @ d; w = np.linalg.norm(q - t[..., None] * d, axis=-1); bowl = np.maximum(w - np.interp(t, t0, r0), np.maximum(t - .345 - .10 * q[..., 0] + .012, -t - .04)); s = A([.02, .100, 0]); e = A([-1.24, .046, 0]); stem = np.maximum(cap(p, s, e - A([.2, 0, 0]), .050, .040), -1.215 - p[..., 0] + vn(p, 26, 3, 2) * .012); heel = np.maximum(np.linalg.norm(p[..., [0, 2]] - A([.035, 0]), axis=-1) - (.036 + .10 * np.clip(.07 - p[..., 1], 0, .07)), np.maximum(-p[..., 1], p[..., 1] - .13))
        o = smin(smin(bowl, stem, .035), heel, .014); hole = np.maximum(w - np.interp(t, t1, r1), .03 - t); return np.maximum(np.maximum(o, -hole), -cap(p, (-.02, .098, 0), (-1.5, .035, 0), .0145)) + vn(p, 9, 5, 2) * .0012
    solid(K, f, (-1.27, -.02, -.12), (.33, .48, .12), .0062, 2300, 'find_clay', 2, scale=.62); R = Vector((d[0], d[1], 0)); M = Matrix.Translation(B + d * .302) @ V(0, 1, 0).rotation_difference(R).to_matrix().to_4x4(); n = 84
    prof = [(.0855, -.008), (.0895, -.005), (.0885, .006), (.084, .010)]; P = [(math.cos(i / n * math.tau) * (r - (.0042 if i % 2 and j in (1, 2) else 0)), y, -math.sin(i / n * math.tau) * (r - (.0042 if i % 2 and j in (1, 2) else 0))) for j, (r, y) in enumerate(prof) for i in range(n)]; F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)]; put(K, A(P), F, 'find_clay', .62, .93, M)
    def paint(p, n):
        q = p - B; t = q @ d; w = np.linalg.norm(q - t[..., None] * d, axis=-1); c = mix((1.08, 1.06, 1.0), (.80, .66, .46), st(vn(p, 5, 1), .05, 1.1) * .8); c = mix(c, (.62, .47, .30), st(vn(p, 17, 2), .55, 1.2) * .55); ins = st(t, .02, .08) * (1 - st(w, np.interp(t, t1, r1) - .001, np.interp(t, t1, r1) + .012)); c = mix(c, (.16, .13, .11), ins * .9); br = 1 - st(p[:, 0], -1.212, -1.185); return mix(c, (.95, .90, .80), br * .6) * (1 - .55 * br * (1 - st(np.linalg.norm(p[:, 1:] - A([.047, 0]), axis=1), .012, .026)))[:, None]
    done(K, 'find_pipe', .12, paint)
def tile():
    K = Kit(2); n = 30; L = 1.3; clay = SH['tile']; g = np.linspace(0, 1, n + 1) ; g = np.sort(np.concatenate([[0, .008, .022], np.linspace(.05, .95, n - 5), [.978, .992, 1]])); n = len(g) - 1; T0 = .052; R = np.random.default_rng(3); P, U = [], []
    for j, v in enumerate(g):
        for i, u in enumerate(g):
            e = min(u, v, 1 - u, 1 - v); c = float(pick(clay, A([[u, v]]) * A([clay.shape[1] - 1, clay.shape[0] - 1]))[0]); nz = float(vn(A([[u, v, .3]]), 14, 4)[0]); cut = (.012 + .010 * nz) * (e < .001) * (.4 + c); dx, dy = (cut if u < .001 else -cut if u > .999 else 0), (cut if v < .001 else -cut if v > .999 else 0)
            P.append(((u - .5) * L + dx, (.5 - v) * L - dy + L / 2, T0 - (.030 * c * (e < .03) + .010 * (e < .004)) * (1 + .5 * nz) + .0035 * float(vn(A([[u, v, 0]]), 2.6, 1)[0]))); U.append((u, v))
    q = lambda i, j: j * (n + 1) + i; K.raw(P, [[q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)] for j in range(n) for i in range(n)], 'find_tile', 1, U)
    ring = [q(i, 0) for i in range(n)] + [q(n, j) for j in range(n)] + [q(i, n) for i in range(n, 0, -1)] + [q(0, j) for j in range(n, 0, -1)]; m = len(ring); V, G = [], []; bk = -.05
    for k, i in enumerate(ring): x, y, z = P[i]; s = .035 + .012 * math.sin(k * 1.7) * math.sin(k * .37); V += [(x, y, z), (lerp(x, 0, s * .2), lerp(y, L / 2, s * .2), .0), (lerp(x, 0, s), lerp(y, L / 2, s), bk + .008 * math.sin(k * 2.3))]
    G = [[k * 3 + r, ((k + 1) % m) * 3 + r, ((k + 1) % m) * 3 + r + 1, k * 3 + r + 1] for k in range(m) for r in (0, 1)]; put(K, V, G, 'find_biscuit', .7, .95); b = 9; W = [(lerp(-.60, .60, i / b), lerp(.05, L - .05, j / b), bk + .006 * math.sin(i * 2.1 + j * 1.3)) for j in range(b + 1) for i in range(b + 1)]; h = lambda i, j: j * (b + 1) + i; put(K, W, [[h(i, j), h(i, j + 1), h(i + 1, j + 1), h(i + 1, j)] for j in range(b) for i in range(b)], 'find_biscuit', .7)
    o = [len(K.v) - 0]; rim = [h(i, 0) for i in range(b)] + [h(b, j) for j in range(b)] + [h(i, b) for i in range(b, 0, -1)] + [h(0, j) for j in range(b, 0, -1)]  # close the gap between back and sides
    A0 = [V[k * 3 + 2] for k in range(m)]; A0 = A0[::-1]; ang = lambda p: math.atan2(p[1] - L / 2, p[0]); a = sorted(A0, key=ang); c = sorted([W[i] for i in rim], key=ang); Q = a + c; F = []; i = j = 0; na, nc = len(a), len(c)
    while i < na or j < nc:
        ai, cj = a[i % na], c[j % nc]; aa, ac = ang(a[(i + 1) % na]) + (math.tau if i + 1 >= na else 0), ang(c[(j + 1) % nc]) + (math.tau if j + 1 >= nc else 0)
        if (aa <= ac and i < na) or j >= nc: F.append([i % na, na + j % nc, (i + 1) % na]); i += 1
        else: F.append([i % na, na + j % nc, na + (j + 1) % nc]); j += 1
    put(K, Q, F, 'find_biscuit', .7)
    clayp = lambda p, n: mix(mix((1.05, .92, .74), (1.0, .72, .50), st(vn(p, 3, 6), -.5, .9)), (.86, .84, .78), st(vn(p, 7, 9), .35, .9) * st(-p[:, 2], .02, .05) * .8); [setattr(v, 'y', v.y + .06) for v in K.v]; o = done(K, 'find_tile', .15, {'find_biscuit': clayp}); foot(o, 1.0, .3, .06, (-.35, .35))
def comb():
    K = Kit(3); polys, h, (H, W) = SH['comb']; s = 1.44 / W; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p.astype(np.int32) for p, a in polys if not a], 1); cv2.fillPoly(m, [p.astype(np.int32) for p, a in polys if a], 0); x = lambda V: V[:, 0] / W; top = lambda V: H * (.42 - .30 * np.sin(np.clip(x(V), 0, 1) * math.pi) ** .8); bar = lambda V: st(x(V), .10, .115) * (1 - st(x(V), .925, .94)) * (1 - st(np.abs(V[:, 1] - top(V) - H * .17), H * .135, H * .165))
    z = lambda V: .016 + .038 * bar(V) + .0022 * np.clip(pick(nd.gaussian_filter(h, 2), V), -3, 3) * (.3 + bar(V)); ln = [[(t * W, float(top(A([[t * W, 0]]))[0]) + H * y) for t, y in [(u, .315) for u in np.linspace(.105, .935, 26)] + [(u, .025) for u in np.linspace(.935, .105, 26)]]]; keep = [p for p in dots(m > 0, 15, 2, .35)]
    uv = lambda V: V / A([W, H]); plate(K, polys, z, lambda V: -z(V), lambda V: np.column_stack([(V[:, 0] - W / 2) * s, (H * .97 - V[:, 1]) * s + .10]), uv, uv, 'find_comb', 'find_comb', keep); o = done(K, 'find_comb', .08); foot(o, .9, .22, .05, (-.3, .3))
def bones(K, xs, w, hb, ht, n, extra, lo, hi, res, tris, mat, **k):
    """Long body along x: half width and lower and upper edge at a few places, then an extra function that cuts and carves."""
    cw, cb, ct = (CubicSpline(xs, a) for a in (w, hb, ht)); a, b = xs[0], xs[-1]
    def f(p): x = np.clip(p[..., 0], a, b); y0, y1 = cb(x), ct(x); c, h, q = (y0 + y1) / 2, np.maximum(.004, (y1 - y0) / 2), np.maximum(.004, cw(x)); r = (np.abs(p[..., 2] / q) ** n + np.abs((p[..., 1] - c) / h) ** n) ** (1 / n); return extra(np.maximum((r - 1) * np.minimum(q, h) * .9, np.maximum(a - p[..., 0], p[..., 0] - b)), p)
    return solid(K, f, lo, hi, res, tris, mat, **k)
def skate():
    K = Kit(4)
    def carve(d, p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = d + .010 * vn(p, 3.2, 1, 3) + .0025 * vn(p, 14, 2, 2); d = np.maximum(d, -(y - .004 - .018 * st(x, .75, 1.2) * 4 * np.clip(x - .75, 0, 1))); d = np.maximum(d, y - .345 + .015 * vn(p, 5, 7)); d = np.maximum(d, -cap(p, (-.95, .19, -.5), (-.95, .175, .5), .048)); d = np.maximum(d, -(cap(p, (-.55, .37, .0), (.55, .36, .01), .030))); return np.maximum(d, -cap(p, (-1.3, .17, 0), (-1.02, .17, 0), .085, .03))
    bones(K, [-1.18, -1.05, -.85, -.5, 0, .45, .75, 1.0, 1.2], [.20, .275, .255, .175, .150, .172, .20, .13, .025], [-.02, -.02, -.02, -.02, -.02, -.02, .0, .07, .15], [.30, .375, .37, .315, .295, .315, .325, .29, .20], 2.35, carve, (-1.25, -.03, -.32), (1.25, .42, .32), .0135, 3000, 'find_bone', smooth=1, scale=1.0)
    def paint(p, n): c = mix((1.0, .86, .62), (.60, .40, .22), st(vn(p, 1.7, 1), -.3, 1.0) * .8); c = mix(c, (.33, .21, .12), st(vn(p, 6, 3), .3, 1.1) * .6); wear = st(-n[:, 1], .5, .95); return mix(c, (.92, .74, .50), wear * .7)
    done(K, 'find_skate', .2, paint)
def clog():
    K = Kit(5)
    def carve(d, p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; hx = x + 1.16; w = np.interp(hx, [0, .12, .4, .8, 1.3, 1.8, 2.1], [.12, .22, .27, .285, .33, .26, .10]); zc = np.interp(hx, [0, .8, 1.6, 2.3], [0, 0, .03, .06]); top = np.interp(hx, [0, .9, 1.4, 2.0, 2.3], [2, 2, .62, .46, .2]); c = np.interp(hx, [0, .5, 1.2, 2.0], [.30, .27, .20, .22]); inn = ((np.abs((z - zc) / w) ** 2.4 + np.abs((y - c - .3) / np.maximum(.05, np.where(hx < 1.18, 2, top - c - .3 + .04) * (y > c + .3) + (.3) * (y <= c + .3))) ** 2.4) ** (1 / 2.4) - 1) * .2; inn = np.maximum(inn, np.maximum(.10 - hx, hx - 2.02)); d = np.maximum(d, -inn); open_ = np.maximum(np.maximum(.03 - hx, hx - 1.22 + .5 * (np.abs(z - zc) / .33) ** 2.2 * .5), -(y - .50 - .10 * np.clip(.35 - hx, 0, 1) * 2)); d = np.maximum(d, -np.maximum(open_, np.abs(z - zc) - w - .02)); d = np.maximum(d, -np.maximum(np.abs(hx - .88) - .22, y - .085 + ((hx - .88) / .22) ** 2 * .085)); cr = np.maximum(np.abs(z - .05 - .035 * np.sin(hx * 7) - .02 * vn(p, 6, 3)) - .013 * st(2.05 - hx, 0, .6), np.maximum(1.05 - hx, .33 - y)); return np.maximum(d, -cr) + .006 * vn(p * A([.5, 1, 1]), 7, 1) + .003 * vn(p * A([.25, 1, 1]), 26, 2)
    bones(K, [-1.16, -1.02, -.7, -.3, .15, .55, .85, 1.05, 1.17], [.23, .33, .37, .365, .43, .40, .28, .15, .035], [.0, .0, .0, .0, .0, .0, .05, .15, .30], [.74, .80, .72, .68, .70, .62, .52, .46, .40], 2.6, carve, (-1.2, -.02, -.48), (1.22, .86, .5), .0145, 4200, 'find_wood', smooth=1, scale=3.2)
    def paint(p, n): c = mix((1.0, .88, .74), (.45, .36, .28), st(vn(p * A([.4, 1, 1]), 5, 1), -.3, .9) * .8); return c * (1 - .35 * st(-n[:, 1], .4, 1))[:, None]
    done(K, 'find_clog', .5, paint)
def badge():
    K = Kit(6); polys, h, (H, W) = SH['badge']; s = .60 / H; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p.astype(np.int32) for p, a in polys if not a], 1); cv2.fillPoly(m, [p.astype(np.int32) for p, a in polys if a], 0); e = nd.distance_transform_edt(m); z = lambda V: .007 + pick(h, V) * s * .9; uv = lambda V: V / A([W, H])
    plate(K, polys, z, lambda V: -.007 + 0 * V[:, 0], lambda V: np.column_stack([(V[:, 0] - W / 2) * s, (H * .99 - V[:, 1]) * s + .06]), uv, lambda V: V * s / .3, 'find_lead', 'find_leadback', dots(m > 0, 17, 3, .3)); o = done(K, 'find_badge', .05, lambda p, n: mix((1.05, 1.05, 1.05), (.75, .72, .66), st(vn(p, 9, 3), 0, 1))); foot(o, .34, .2, .05, ()); 
def coin(name, seed, dia, eA, eB, hA, hB, uA, uB, thick):
    K = Kit(seed); n = 72; rs = [0, .13, .27, .40, .52, .63, .73, .82, .895, .955, 1]; R = dia / 2; px = SH['px']; cy = R * 1.0 + .055; e = lambda E, t: float(np.interp((t / math.tau * 96) % 96, np.arange(97), np.append(E, E[0]))); mean = float(np.mean(eA))
    for side, E, h, (cu, cv) in ((1, eA, hA, uA), (-1, eB, hB, uB)):
        P, U = [], []
        for r in rs:
            for i in range(n):
                t = i / n * math.tau; ro = e(eA, t) / mean * R * r; x, y = math.cos(t) * ro, -math.sin(t) * ro; tb = t if side > 0 else (math.pi - t) % math.tau; q = e(E, tb) * r * .985; u, v = 256 + math.cos(tb) * q, 256 + math.sin(tb) * q; z = float(pick(h, A([[u, v]]), .25)[0]) * .0022 * (r < .99); bend = .010 * math.sin(t + seed) * r ** 3 + .008 * math.sin(2 * t + seed * 2) * r ** 2
                P.append((x, y + cy, side * (thick / 2 * (1 - .22 * (r > .97)) + z) + bend)); U.append((cu + u / 1024, cv + v / 1024))
        F = [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(len(rs) - 1) for i in range(n)]; F = [f[1:] if f[0] < n else f for f in F]; F = [f if side < 0 else f[::-1] for f in F]; F = [f[::-1] for f in F]; K.raw(P, F, 'find_silver', 1, U)
        if side > 0: a = P[-n:]
        else: b = P[-n:]
    K.raw(a + b, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], 'find_silver', .8, [(uA[0] + .25 + math.cos(i / n * math.tau) * .2, uA[1] + .25 + math.sin(i / n * math.tau) * .2) for i in range(n)] * 2); o = done(K, name, .03, lambda p, q: mix((1.05, 1.05, 1.05), (.72, .69, .64), st(vn(p, 7, seed), .1, 1.2) * .7), samples=24); foot(o, .22, .16, .05, ())
def lion(): coin('find_lion', 7, .41, SH['lion0'], SH['lion1'], SH['lionh0'], SH['lionh1'], (0, 0), (.5, 0), .021)
def real():
    t = np.arange(96) / 96 * math.tau; E = 228 + 8 * np.sin(2 * t + 1) + 7 * np.sin(3 * t + 2) + 4 * np.sin(5 * t) + 3 * np.sin(9 * t + 1); E = np.minimum(E, 236 - 46 * np.clip(np.cos(t - 2.2) - .86, 0, 1) / .14 * .5); E = np.minimum(E, 236 - 60 * np.clip(np.cos(t + .5) - .9, 0, 1) / .1 * .4); coin('find_real', 8, .385, E, np.interp((math.pi - t) % math.tau, np.append(t, math.tau), np.append(E, E[0])), SH['realh0'], SH['realh1'], (0, .5), (.5, .5), .026)
def jug():
    K = Kit(9); Ys, R, L, h, (tw, th) = SH['jug']; H = 2.18; nu = 60; yy = np.concatenate([np.linspace(0, .19, 5)[:-1], np.linspace(.19, .59, 13)[:-1], np.linspace(.59, .92, 17)[:-1], np.linspace(.92, 1.008, 9)]); r = lambda y: np.interp(y, Ys, R) * H; P, U = [], []; b = len(yy)
    for y in yy:
        for i in range(nu + 1): u = i / nu; a = float(around(u)); v = 1 - float(np.interp(y, Ys, L)); k = float(pick(h, A([[u * tw, v * th]]))[0]) * .0052; q = float(r(y)) + k; P.append((math.sin(a) * q, y * H, math.cos(a) * q)); U.append((u, v))
    K.raw(P, [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(b - 1) for i in range(nu)], 'find_jug', 1, U); rt = float(r(1.0)); br = float(r(0))
    K.lathe([(rt * .99, H * 1.004), (rt * .93, H * 1.012), (rt * .80, H * 1.0), (rt * .74, H * .96), (rt * .78, H * .85), (rt * .5, H * .7), (0, H * .69)], 28, 'find_glaze', None, .8); K.lathe([(0, .02), (br * .8, .012), (br * .95, 0), (br, .004)], 28, 'find_glaze', None, .75)
    hp = [(0, .935, -.10), (0, .955, -.20), (0, .925, -.31), (0, .84, -.375), (0, .74, -.375), (0, .655, -.33), (0, .60, -.255), (0, .575, -.20)]; C = CubicSpline(range(8), hp); pts = [V(0, y * H, z * H) for _, y, z in C(np.linspace(0, 7, 15))]; m = 14; Q, G, W = [], [], []
    for j, p in enumerate(pts):
        t = (pts[min(j + 1, 14)] - pts[max(j - 1, 0)]).normalized(); s = V(1, 0, 0); n = s.cross(t); w = lerp(.17, .125, j / 14)
        for i in range(m + 1): a = i / m * math.tau; k = 1 - .16 * math.exp(-((math.sin(a) - 1) / .12) ** 2) - .10 * math.exp(-(abs(math.cos(a)) - .62) ** 2 / .02) * (math.sin(a) > 0); Q.append(p + s * math.cos(a) * w * k + n * math.sin(a) * w * .52 * k); W.append((.80 + i / m * .12, .30 - j / 14 * .16))
    K.raw(Q, [[j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i] for j in range(14) for i in range(m)], 'find_jug', .95, W); done(K, 'find_jug', .5)
def astro():
    K = Kit(10); N = 700; Y, X = (np.mgrid[0:N, 0:N] - N / 2 + .5) / (N / 2); r = np.hypot(X, Y); m = (r < .95) & ((r > .70) | (np.abs(X) < .058) | (np.abs(Y) < .058) | (r < .15) | ((Y > .40) & (r < .8))); m |= (np.abs(X) < .10) & (Y < -.88) & (Y > -.995); b = 7; e = nd.distance_transform_edt(m); inn = e > b; s = .92 / (N / 2); po, pi = outline(m, .9, 60), outline(inn, .9, 60); d = lambda V: pick(e, V); tk = lambda V: .075 + .028 * st(V[:, 1] / N, .3, 1)
    z = lambda V: tk(V) - .018 * (1 - st(d(V), 0, b)); uv = lambda V: V / N; cy = 1.18; plate(K, po, z, lambda V: -z(V), lambda V: np.column_stack([(V[:, 0] - N / 2) * s, (N / 2 - V[:, 1]) * s + cy]), uv, uv, 'find_astro', 'find_astro', (), [p for p, _ in pi]); M = T(0, cy, .105, 0, 0, .62)
    K.poly([(-.80, 0), (-.70, .030), (-.16, .034), (-.13, .085), (0, .115), (.13, .085), (.16, .034), (.70, .030), (.80, 0), (.70, -.030), (.16, -.034), (.13, -.085), (0, -.115), (-.13, -.085), (-.16, -.034), (-.70, -.030)], .035, 'find_brass', M, .006)
    for q in (-1, 1): K.box(.024, .19, .15, 'find_brass', M @ T(q * .43, 0, .085), .006); K.lathe([(0, -.0128), (.016, -.0128), (.016, .0128), (0, .0128)], 10, 'black', M @ T(q * .43, .03, .10, 0, 0, math.pi / 2))
    K.lathe([(0, .02), (.055, .02), (.060, .035), (.050, .055), (.030, .060), (.028, .085), (0, .09)], 16, 'find_brass', M @ T(0, 0, 0, math.pi / 2)); K.box(.13, .03, .02, 'find_brass', M @ T(0, 0, .095), .006); K.lathe([(0, -.23), (.045, -.23), (.05, -.20), (.02, -.19)], 12, 'find_brass', M @ T(0, 0, 0, math.pi / 2))
    K.torus(.055, .017, 'find_brass', T(0, cy + .955, 0, math.pi / 2), 14, 7); K.lathe([(.0, -.03), (.024, -.03), (.03, 0), (.024, .03), (0, .03)], 10, 'find_brass', T(0, cy + 1.035, 0)); K.torus(.13, .018, 'find_brass', T(0, cy + 1.185, 0, math.pi / 2, .5), 24, 8)
    o = done(K, 'find_astro', .3, {'find_astro': lambda p, n: mix((1.05, 1.03, 1.0), (.62, .60, .52), st(vn(p, 2.2, 3), .0, 1.1)), 'find_brass': lambda p, n: mix((1.05, 1.0, .95), (.45, .42, .34), st(vn(p, 6, 4), -.1, 1.0))}); K = Kit(98); K.box(1.0, .09, .5, 'find_stand', T(0, .045, -.1), .015, 1, 0); h = cy + 1.31; K.tube([V(0, .08, -.24), V(0, h * .5, -.25), V(0, h - .12, -.24), V(0, h, -.16), V(0, h + .02, -.05), V(0, h - .02, .02), V(0, h - .055, .05)], .022, 'find_stand', 8); done(K, 'find_astro_stand', .4, None, parent=o)
def prints():
    K = Kit(11); w, h = 3.3, 2.52; r = random.Random(5)
    def sheet(y, dx, dz, rot, top, nu, nv, seed, mat='find_print'):
        P, U = [], []; f = lambda q, s=0: float(vn(A([q]), 1, seed + s)[0])
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; e = min(u, v, 1 - u, 1 - v); q = .03 * (f((u * 6, v * 6, 1)) + .5 * f((u * 19, v * 19, 2))) * (1 if e < .001 else .2 if e < .06 else 0); uu, vv = lerp(.035, .965, u) + q, lerp(.05, .95, v) + q * .8; x, z = (uu - .5) * w, (vv - .5) * h; cu = lambda t, k: max(0, t) ** 2 * k; ed = cu(abs(u - .5) * 2 - .72, 1.9 + .9 * f((v * 2, 3, seed))) + cu(abs(v - .5) * 2 - .74, 1.7 + .9 * f((u * 2, 7, seed))); Y = y + (.030 * f((u * 3, v * 3, 5)) + .012 * f((u * 9, v * 9, 6)) + .03) * (.4 + top) + ed * (.35 + .65 * top); c, s = math.cos(rot), math.sin(rot); P.append((x * c - z * s + dx, max(Y, .004), x * s + z * c + dz)); U.append((uu, vv) if top else (1 - uu, 1 - vv))
        q = lambda i, j: j * (nu + 1) + i; F = [[q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)] for j in range(nv) for i in range(nu)]; K.raw(P, F, mat, 1, U); B = [(x, y - .010, z) for x, y, z in P]; K.raw(B, [g[::-1] for g in F], mat, .85, [(lerp(.02, .08, u), v) for u, v in U]); rim = [q(i, 0) for i in range(nu)] + [q(nu, j) for j in range(nv)] + [q(i, nv) for i in range(nu, 0, -1)] + [q(0, j) for j in range(nv, 0, -1)]; m = len(rim); K.raw([P[i] for i in rim] + [B[i] for i in rim], [[k, (k + 1) % m, m + (k + 1) % m, m + k] for k in range(m)], mat, .7, [(.03, k / m) for k in range(m)] * 2)
    for k in range(5): sheet(.012 + k * .034, r.uniform(-.09, .09), r.uniform(-.08, .08), r.uniform(-.07, .07), 0, 12, 10, 20 + k)
    sheet(.20, 0, 0, .02, 1, 26, 20, 31)
    def paint(p, n): t = vn(p, 1.3, 2); ring = np.exp(-((t - .35) / .07) ** 2); e = st(np.maximum(np.abs(p[:, 0]) / 1.6, np.abs(p[:, 2]) / 1.22), .72, 1.02); c = mix((1.08, 1.05, 1.0), (.80, .66, .46), st(t, .1, .9) * .55); c = mix(c, (.50, .34, .19), ring * .35); return mix(c, (.52, .37, .22), e * .55 * st(vn(p, 2.5, 4), -.6, .8))
    done(K, 'find_prints', .4, paint, samples=48)
def dress():
    K = Kit(12); W0 = 10.0; R = lambda v: np.interp(v, [0, .05, .13, .28, .6, 1], [1.22, 1.75, 2.35, 2.85, 3.55, 4.25]); nu, nv = 132, 24
    def skirt(u, v):
        a = u * math.tau; v2 = v ** .9; r = float(R(v2)); ph = a * 21 + 1.6 * math.sin(3 * a + 1) + 1.1 * math.sin(5 * a + 2); p2 = a * 13 + 1.5 * math.sin(2 * a) + .9 * math.sin(7 * a + 1); f = lambda q: abs(math.sin(q / 2)) ** .75 * 2 - 1.2; k = ss(v * 1.6); amp = (.035 + .115 * ss(v * 1.3)) * r * (.8 + .35 * math.sin(2 * a + 1.3)); q = r + amp * lerp(f(ph), f(p2), k); back = 1 + .13 * max(0, -math.sin(a)) * v; return (math.cos(a) * q * 1.05, lerp(W0 + .06 * f(ph) * (1 - v), .10, v2) + .05 * math.sin(3 * a) * v, math.sin(a) * q * .95 * back)
    K.grid(skirt, nu, nv, 'find_silk', lambda c: V(c.x, .2, c.z), 1, lambda u, v, p: (u * 9, v * 4.6))
    def bod(u, v):
        a = u * math.tau; s = math.sin(a); top = 13.55 + .18 * abs(math.cos(a)) ** 3 - .75 * max(0, s) ** 1.5 * (1 - abs(math.cos(a)) ** 4) - .22 * max(0, -s); lo = W0 - .32 * max(0, s) ** 6; y = lerp(lo, top, v); x = float(np.interp(y, [9.6, 10, 11, 12.1, 12.9, 13.5, 13.8], [1.27, 1.25, 1.42, 1.66, 1.68, 1.42, 1.15])); z = float(np.interp(y, [9.6, 10, 11, 12.1, 12.9, 13.5, 13.8], [1.05, 1.0, 1.10, 1.30, 1.16, .86, .70])); k = 1 + .012 * abs(math.sin(a * 9)) ** .5; return (math.cos(a) * x * k, y, math.sin(a) * z * k * (1.04 if s > 0 else .92))
    K.grid(bod, 56, 14, 'find_silk', lambda c: V(c.x, 0, c.z), 1, lambda u, v, p: (u * 5, .3 - v * 1.75)); K.tube([V(*bod(i / 56, 0)) * 1 + V(math.cos(i / 56 * math.tau), 0, math.sin(i / 56 * math.tau)) * .02 for i in range(57)], .06, 'find_silk', 6, caps=False); K.tube([V(*bod(i / 56, 1)) for i in range(57)], .035, 'find_silk', 6, caps=False)
    for q in (1, -1):
        C = CubicSpline(range(6), [(1.30, 13.45, 0, .36), (1.72, 13.15, .02, .66), (2.12, 12.3, .10, .86), (2.32, 11.2, .34, .92), (2.30, 10.35, .66, .86), (2.22, 9.85, .86, .60)]); S = C(np.linspace(0, 5, 21))
        def slv(u, v, k=1):
            j = v * 20; i = min(19, int(j)); x, y, z, r = S[i] + (S[i + 1] - S[i]) * (j - i); t = Vector((C(v * 5, 1)[:3]).tolist()).normalized(); s = t.cross(V(0, 0, 1)).normalized(); n = s.cross(t); a = u * math.tau; f = 1 + (.10 * abs(math.sin(a * 5 + 1.2 * math.sin(v * 5))) ** .7 - .05) * (1.4 - v * .4) + .05 * math.sin(v * 17 + 3 * math.sin(a)) * ss(v * 3); p = V(x, y, z) + (s * math.cos(a) + n * math.sin(a)) * r * f * k; return (p.x * q, p.y, p.z)
        cen = lambda c: Vector(c) - Vector((q * S[min(range(21), key=lambda i: (S[i][1] - c.y) ** 2 + (S[i][0] - q * c.x) ** 2)][0], c.y, S[min(range(21), key=lambda i: (S[i][1] - c.y) ** 2)][2])); K.grid(slv, 30, 20, 'find_silk', cen, 1, lambda u, v, p: (u * 2.6, v * 2.1)); K.grid(lambda u, v: slv(u, .8 + v * .2, .96), 24, 3, 'find_silk', lambda c: -cen(c), .5, lambda u, v, p: (u * 2.6, v * .4)); K.tube([V(*slv(i / 30, 1)) for i in range(31)], .035, 'find_silk', 6, caps=False)
    K.lathe([(1.0, 12.3), (1.12, 12.9), (.95, 13.35), (.56, 13.62), (.46, 13.9), (.47, 14.15), (.44, 14.2), (0, 14.22)], 24, 'find_linen', T(0, 0, 0, 0, 0, 0, (1.25, 1, .86))); K.lathe([(0, 14.2), (.12, 14.2), (.10, 14.28), (.16, 14.38), (.13, 14.48), (0, 14.52)], 14, 'find_stand', None); K.lathe([(0, 0), (3.0, 0), (3.0, .12), (0, .12)], 28, 'find_stand', None)
    def paint(p, n): s = p * A([1, .30, 1]); t = vn(s, .55, 1, 4); c = mix((1.06, .94, .74), (.74, .44, .28), st(t, -.25, .55)); c = mix(c, (.46, .22, .15), st(vn(s, .8, 3, 4), .15, .95) * .75); return mix(c, (.60, .46, .30), st(1.6 - p[:, 1], -.4, 1.6) * .5)
    done(K, 'find_dress', 1.6, {'find_silk': paint}, floor=.10)
def loft(rows, m, n=None):
    """Body along a curve in the plane z = 0: rows of x, y, half height, half width."""
    r = A(rows, float); t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r[:, 0]), np.diff(r[:, 1])) ** .7)]); C = CubicSpline(t, r); s = np.linspace(0, t[-1], n or len(r) * 3); Q = C(s); D = C(s, 1); P = []
    for (x, y, h, w), d in zip(Q, D): l = math.hypot(d[0], d[1]); P += [(x - d[1] / l * math.cos(a) * h, y + d[0] / l * math.cos(a) * h, math.sin(a) * w) for a in [i / m * math.tau for i in range(m + 1)]]
    return A(P), [[j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i] for j in range(len(s) - 1) for i in range(m)], np.concatenate([[0], np.cumsum(np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 1])))])
def heron():
    K = Kit(13); m = 20; body = [(-.98, 1.30, .015, .05), (-.80, 1.40, .07, .11), (-.52, 1.55, .19, .19), (-.18, 1.72, .285, .245), (.12, 1.90, .27, .225), (.34, 2.08, .19, .165), (.47, 2.28, .125, .115), (.44, 2.50, .092, .088), (.31, 2.70, .078, .074), (.24, 2.92, .072, .066), (.31, 3.13, .076, .068), (.45, 3.235, .084, .074), (.58, 3.235, .062, .056), (.68, 3.22, .040, .036)]
    P, F, L = loft(body, m, 46); zig = lambda i: .5 + .5 * abs((i / m * 4) % 2 - 1); K.raw(P, F, 'find_gold', 1, [(zig(k % (m + 1)), -L[k // (m + 1)] * .85) for k in range(len(P))])
    def surf(x, side, a):  # a point on the skin at ring x (0..1), angle a from the back down
        j = x * (len(L) - 1); i = min(len(L) - 2, int(j)); g = lambda jj, aa: A(P[jj * (m + 1)]) * 0 + A([np.interp(aa, [q / m * math.tau for q in range(m + 1)], P[jj * (m + 1):(jj + 1) * (m + 1), c]) for c in range(3)]); p = g(i, a) * (1 - j + i) + g(i + 1, a) * (j - i); p = p * A([1, 1, side]); return p
    def feather(p, d, n, l, w, lift=.1, bend=.0, rows=5, var=1.):
        p, d, n = Vector(p), Vector(d).normalized(), Vector(n).normalized(); s = d.cross(n).normalized(); n = s.cross(d); Q, U = [], []
        for j in range(rows + 1): t = j / rows; k = w * (math.sin(math.pi * min(1, (t * .92 + .08)) ** .62) ** .7 if j < rows else .02); c = p + d * l * t + n * (lift * t * t * l + .012) + V(0, -bend * t * t * l, 0); Q += [c + s * k - n * k * .30, c, c - s * k - n * k * .30]; U += [(0, t * .9), (.25, t * .9), (.5, t * .9)]
        K.raw(Q, [f for j in range(rows) for f in ([j * 3, j * 3 + 1, j * 3 + 4, j * 3 + 3], [j * 3 + 1, j * 3 + 2, j * 3 + 5, j * 3 + 4])], 'find_gold', var, U); K.raw([q - n * .004 for q in Q], [f[::-1] for j in range(rows) for f in ([j * 3, j * 3 + 1, j * 3 + 4, j * 3 + 3], [j * 3 + 1, j * 3 + 2, j * 3 + 5, j * 3 + 4])], 'find_gold', .7, U)
    r = random.Random(4); cen = lambda x: A([np.interp(x, np.linspace(0, 1, len(L)), P[::m + 1, c] * .5 + P[m // 2::m + 1, c][:len(L)] * .5) for c in range(3)])
    for side in (1, -1):
        for row, (x0, x1, cnt, l, w, a0, a1) in enumerate([(.02, .20, 9, .62, .052, 2.05, .75), (.10, .27, 8, .44, .058, 2.0, .7), (.18, .33, 8, .33, .058, 1.95, .62), (.25, .37, 7, .25, .052, 1.85, .6), (.31, .41, 6, .19, .046, 1.7, .6)]):
            for i in range(cnt):
                t = i / (cnt - 1); a = lerp(a0, a1, t); x = lerp(x0, x1, .55 + .45 * math.sin(t * math.pi * .8)); p = surf(x + .10, side, a); n = p - cen(x + .10) * A([1, 1, 0]); d = A([-.88, -.42, -.02 * side]); feather(p + n * .02, d, n, l * r.uniform(.94, 1.06), w, .02, .03, 5, lerp(.86, 1.0, row / 4))
    for i in range(9): t = i / 8; a = lerp(-.9, .9, t); feather((-.05 + .10 * abs(a), 2.0 - .10 * abs(a), a * .16), (-.9, -.42, a * .08), (-.3, 1, a * .9), .74 - .16 * abs(a), .026, .015, .02, 6)  # long plumes over the back
    for i in range(11): t = i / 10 - .5; feather((.44 - .02 * abs(t), 2.13 - (i % 3) * .05, t * .26), (.06 - .10 * abs(t), -1, t * .25), (1, .1, t * 2.2), .46 - .14 * abs(t), .024, .03, 0, 5)  # and hanging from the breast
    for i, (l, z) in enumerate(((.62, .012), (.55, -.014), (.34, .02), (.32, -.02))): K.tube([V(.40, 3.31, z), V(.27, 3.335, z * 1.5), V(.27 - l * .45, 3.27, z * 2), V(.27 - l * .85, 3.10, z * 2.4), V(.27 - l, 2.98, z * 2.6)], .017, 'find_gold', 6, .003)
    for s, y0 in ((1, 0), (-1, 0)):  # bill: two halves with a line between
        K.raw(*(lambda q: (q[0], q[1]))(loft([(.62, 3.226 + s * .012, .034, .034), (.80, 3.205 + s * .010, .024, .024), (1.02, 3.172 + s * .005, .014, .015), (1.22, 3.140, .004, .004)], 10, 9)), 'find_gold', 1, [(.27, .5)] * 990)
    for s in (1, -1): K.ball(.017, 'black', T(.535, 3.262, s * .058), 9); K.torus(.020, .006, 'find_gold', T(.535, 3.262, s * .055, math.pi / 2, 0, 0), 12, 5)
    def leg(pts, rr, z): K.tube([V(x, y, z) for x, y in pts], lambda t: float(np.interp(t, *rr)), 'find_gold', 9)
    leg([(-.06, 1.58), (-.04, 1.40), (-.03, 1.22), (-.015, 1.10)], ([0, .5, 1], [.10, .062, .030]), .07); leg([(-.015, 1.13), (-.012, 1.02), (.0, .95), (.004, .88), (.01, .62), (.012, .37)], ([0, .3, .42, .55, 1], [.026, .024, .038, .023, .025]), .07); leg([(.04, 1.60), (.12, 1.44), (.20, 1.33), (.25, 1.26)], ([0, .5, 1], [.10, .062, .030]), -.075); leg([(.24, 1.28), (.29, 1.21), (.30, 1.15), (.24, 1.05), (.16, .90), (.10, .78)], ([0, .25, .36, .5, 1], [.026, .026, .038, .023, .023]), -.075)
    toes = lambda o, M: [K.tube([M @ V(0, 0, 0), M @ V(math.cos(a) * l * .5, .018, math.sin(a) * l * .5), M @ V(math.cos(a) * l, -.004, math.sin(a) * l), M @ V(math.cos(a) * l * 1.12, -.02, math.sin(a) * l * 1.12)], .021, 'find_gold', 6, .006) for a, l in ((0, .36), (.62, .30), (-.62, .30), (math.pi, .22))]
    toes(0, T(.012, .365, .07)); toes(0, T(.10, .785, -.075, 0, 0, -1.15, .8)); f = lambda p: np.linalg.norm((p - A([0, .12, 0])) / A([.60, .24, .46]), axis=-1) * .3 - .3 + .06 * vn(p, 3.2, 3, 4) + .02 * vn(p, 9, 5); solid(K, lambda p: np.maximum(f(p), np.maximum(-p[..., 1], p[..., 1] - .355 + .02 * vn(p, 4, 9))), (-.8, -.02, -.65), (.8, .5, .65), .022, 700, 'find_rock', 0, scale=1.)
    done(K, 'find_heron', .25, {'find_gold': lambda p, n: mix((1.08, 1.05, 1.0), (.80, .66, .48), st(vn(p, 3, 2), .2, 1.2) * .5), 'find_rock': lambda p, n: mix((.95, .95, .95), (.55, .53, .48), st(vn(p, 4, 2), -.2, .9))}, floor=.12)
def clods():
    for k, (sx, sy, sz, tr) in enumerate(((.62, .40, .52, 1100), (.42, .30, .36, 900), (.27, .20, .30, 700)), 1):
        K = Kit(30 + k); r = random.Random(k); q = A([sx, sy, sz]); f = lambda p: (np.linalg.norm((p - A([0, sy * .82, 0])) / q, axis=-1) - 1) * sy + .16 * sx * vn(p, 2.6 / sx, k, 3) + .035 * vn(p, 11, k + 5, 3); V0 = solid(K, lambda p: np.maximum(f(p), -p[..., 1]), (-sx * 1.4, -.02, -sz * 1.4), (sx * 1.4, sy * 2.3, sz * 1.4), sx / 26, tr, 'find_soil', 0, scale=1.3)
        for _ in range((15, 11, 8)[k - 1]):
            p = Vector(V0[r.randrange(len(V0))]); n = (p - V(0, sy * .8, 0)).normalized(); d = (n * r.uniform(.2, 1) + Vector((r.uniform(-1, 1), r.uniform(-.8, .6), r.uniform(-1, 1)))).normalized(); l = r.uniform(.12, .34) * (sx / .5) ** .5; e = Vector((r.uniform(-1, 1), r.uniform(-1, .3), r.uniform(-1, 1))) * l * .5; pts = [p - n * .04, p + n * .02, p + n * .03 + d * l * .4 + e * .3, p + n * .02 + d * l + e]; [setattr(c, 'y', max(c.y, .006)) for c in pts]; K.tube(pts, r.uniform(.004, .009), 'find_root', 4, .002, r.uniform(.7, 1.1))
        done(K, f'soil_clod{k}', .25, {'find_soil': lambda p, n: mix((1.05, 1.0, .95), (.52, .46, .42), st(vn(p, 3, 8), -.3, .9))}, floor=.05)
ALL = dict(pipe=pipe, tile=tile, comb=comb, skate=skate, clog=clog, badge=badge, jug=jug, lion=lion, real=real, astro=astro, prints=prints, dress=dress, heron=heron, clods=clods)
if __name__ == '__main__':
    SH = pickle.load(open(f'{sys.argv[1]}/shapes.pkl', 'rb')); reset()
    for n in sys.argv[3:] or ALL: ALL[n]()
    export(OUT, sys.argv[2]); print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT + [c for o in OUT for c in o.children]})

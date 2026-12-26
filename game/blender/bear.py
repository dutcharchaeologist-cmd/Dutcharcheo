"""Polar bear and arctic fox with bones, for the winter on Nova Zembla (1596 to 1597).
The bodies are modelled as distances (soft-joined sections, as a sculptor builds up clay), then thinned out, given a skeleton and covered with tufts of hair that follow the lie of the coat.
Usage: python bear.py <out.glb> [--fast] [--only bear|fox]
  gltf-transform quantize out.glb ../assets/bear.glb --quantize-position 14 --quantize-normal 8 --quantize-color 8
  python bear.py --rest out.glb ../assets/bear.glb     adds `bear_rest`, the same skin without bones (shares all its numbers with `bear`)
  python bear_tex.py ../assets/tex                     paints the coat and the tufts
How they move: ../js/mods/bear-moves.js"""
import sys, os, math, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, csr_matrix, identity
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
PI = math.pi; rgb = lambda h: np.array([(lambda c: c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)])
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x) - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * np.clip(np.asarray(k), 0, 1)[..., None]
unit = lambda v: v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def noise(P, f, seed=0):
    """Smooth random numbers 0..1 in space."""
    G = np.random.default_rng(seed).random((32, 32, 32)); return map_coordinates(G, (np.asarray(P) * f + 64.5).T, order=1, mode='grid-wrap')

class Form:
    """A body as distances on a grid, metres; below 0 = inside. Only x >= 0 is worked out, the other side is its mirror image."""
    def __init__(s, xm, y0, y1, z0, z1, h): s.h = h; s.lo = np.array([0, y0, z0], float); s.ax = [np.arange(0, xm + h, h), np.arange(y0, y1 + h, h), np.arange(z0, z1 + h, h)]; s.F = np.full([len(a) for a in s.ax], 9, np.float32); s.part = {}
    def win(s, lo, hi, m):
        sl = []
        for i in range(3): a = int(np.clip(math.floor((lo[i] - m - s.lo[i]) / s.h), 0, len(s.ax[i]) - 2)); b = int(np.clip(math.ceil((hi[i] + m - s.lo[i]) / s.h) + 1, a + 1, len(s.ax[i]))); sl.append(slice(a, b))
        return (tuple(sl), *np.meshgrid(*[s.ax[i][sl[i]].astype(np.float32) for i in range(3)], indexing='ij', sparse=True))
    def spine(s, pts, n=34, m=.2):
        """Body along a line in the plane x = 0. pts = (y, z, half height above, below, half width)."""
        q = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; A = PchipInterpolator(d, q)(np.linspace(0, d[-1], n)); r = q[:, 2:].max(); m *= s.scale; sl, X, Y, Z = s.win((0, A[:, 0].min() - r, A[:, 1].min() - r), (r, A[:, 0].max() + r, A[:, 1].max() + r), m); best = np.full(np.broadcast_shapes(X.shape, Y.shape, Z.shape), 9, np.float32)
        for a, b in zip(A, A[1:]):
            e = b[:2] - a[:2]; l = float(e @ e); u, w = Y - a[0], Z - a[1]; k = np.clip((u * e[0] + w * e[1]) / l, 0, 1); du, dw = u - k * e[0], w - k * e[1]; up = (du * e[1] - dw * e[0]) > 0; dd = np.sqrt(du * du + dw * dw); hh = np.where(up, a[2] + k * (b[2] - a[2]), a[3] + k * (b[3] - a[3])); wd = a[4] + k * (b[4] - a[4]); k0 = np.sqrt((dd / hh) ** 2 + (X / wd) ** 2); k1 = np.sqrt((dd / hh ** 2) ** 2 + (X / wd ** 2) ** 2); np.minimum(best, np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -np.minimum(hh, wd)), out=best)
        return sl, best
    scale = 1
    def post(s, keys, m=.2):
        """Leg as a pile of level slices: (height, inside, outside, back, front)."""
        K = np.array(sorted(keys), float); m *= s.scale; sl, X, Y, Z = s.win((K[:, 1].min(), K[0, 0], K[:, 3].min()), (K[:, 2].max(), K[-1, 0], K[:, 4].max()), m); a = PchipInterpolator(K[:, 0], K[:, 1:])(np.clip(Y.ravel(), K[0, 0], K[-1, 0])).astype(np.float32).T[:, None, :, None]; rx, rz = (a[1] - a[0]) / 2, (a[3] - a[2]) / 2; dx, dz = X - (a[0] + a[1]) / 2, Z - (a[2] + a[3]) / 2
        k0 = np.sqrt((dx / rx) ** 2 + (dz / rz) ** 2); k1 = np.sqrt((dx / rx ** 2) ** 2 + (dz / rz ** 2) ** 2); d = np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -np.minimum(rx, rz)); o = np.maximum(K[0, 0] - Y, Y - K[-1, 0]); return sl, np.where(o > 0, np.hypot(np.maximum(d, 0), o), np.maximum(d, o)).astype(np.float32)
    def ell(s, c, r, rx=0, ry=0, rz=0, m=.12):
        """Ellipsoid at c with radii r, turned."""
        R = np.array((Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(rz, 3, 'Z')).transposed()); R0 = max(r); sl, *D = s.win([q - R0 for q in c], [q + R0 for q in c], m * s.scale); d = [D[i] - c[i] for i in range(3)]; q = [sum(R[i][j] * d[j] for j in range(3)) for i in range(3)]; k0 = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))); return sl, np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -min(r)).astype(np.float32)
    def add(s, p, k=.03, name=None):
        if name: f = s.part.setdefault(name, np.full(s.F.shape, 9, np.float32)); f[p[0]] = smin(f[p[0]], p[1], k)
        s.F[p[0]] = smin(s.F[p[0]], p[1], k); return s
    def cut(s, p, k=.02): s.F[p[0]] = -smin(-s.F[p[0]], p[1], k); return s
    def floor(s, y=0, k=.02): Y = s.ax[1][None, :, None]; s.F = -smin(-s.F, (Y - y).astype(np.float32), k)
    def at(s, P, F=None): P = np.atleast_2d(np.asarray(P, float)).copy(); P[:, 0] = np.abs(P[:, 0]); return map_coordinates(s.F if F is None else F, ((P - s.lo) / s.h).T, order=1, mode='nearest')
    def grad(s, P): e = np.eye(3) * s.h * 1.2; return unit(np.stack([s.at(P + q) - s.at(P - q) for q in e], 1))
    def onto(s, P, D, far=.4, off=0.0):
        """From P along -D until the skin."""
        P = np.atleast_2d(np.asarray(P, float)).copy(); D = np.asarray(D, float)
        for _ in range(60): P -= D * np.clip(s.at(P) - off, -.02, .02)[:, None] * .8
        return P
    def shade(s, P, N, R): return np.mean([np.clip(s.at(P + N * r) / r, 0, 1) for r in R], 0)
    def mesh(s, smooth=3):
        F = np.concatenate([s.F[:0:-1], s.F], 0); lo = s.lo.copy(); lo[0] = -s.h * (s.F.shape[0] - 1); S = F < 0; n = np.array(F.shape); c = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(np.uint8) for i in (0, 1) for j in (0, 1) for k in (0, 1)); act = (c > 0) & (c < 8); I = np.argwhere(act); idx = np.full(act.shape, -1); idx[act] = np.arange(len(I)); P = np.zeros((len(I), 3)); W = np.zeros(len(I))
        for ax in range(3):
            for a in (0, 1):
                for b in (0, 1): o = np.zeros(3, int); o[(ax + 1) % 3], o[(ax + 2) % 3] = a, b; p0 = I + o; p1 = p0.copy(); p1[:, ax] += 1; f0, f1 = F[tuple(p0.T)], F[tuple(p1.T)]; m = (f0 < 0) != (f1 < 0); t = np.where(m, f0 / np.where(m, f0 - f1, 1), 0); P += (o + np.eye(3)[ax] * t[:, None]) * m[:, None]; W += m
        P = (P / W[:, None] + I) * s.h + lo; T_ = []
        for ax in range(3): u, v = (ax + 1) % 3, (ax + 2) % 3; A = np.moveaxis(S, (ax, u, v), (0, 1, 2)); J = np.moveaxis(idx, (ax, u, v), (0, 1, 2)); E = A[:-1, 1:-1, 1:-1] != A[1:, 1:-1, 1:-1]; i, j, k = np.nonzero(E); j += 1; k += 1; q = np.stack([J[i, j - 1, k - 1], J[i, j, k - 1], J[i, j, k], J[i, j - 1, k]], 1); f = ~A[i, j, k]; q[f] = q[f][:, ::-1]; T_.append(q)
        Q = np.concatenate(T_); e = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); G = csr_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(P), len(P))); G.data[:] = 1; s.walk = csr_matrix(G.multiply(1 / np.maximum(1, G.sum(1))))
        for _ in range(smooth): P = .5 * P + .5 * (s.walk @ P)
        return P, Q
    def spread(s, w, d):
        """Lets numbers on the skin run into each other over a distance d."""
        for _ in range(int(d * d / (.3 * s.h * s.h))): w = .4 * w + .6 * (s.walk @ w)
        return w

def thin(P, Q, tris, centre, r0, r1, big):
    """Leaves points out until about so many triangles are left. The surroundings of `centre` (the head) are blown up meanwhile, so that more of the detail stays there."""
    r = np.linspace(0, r1 * 8, 4000); g = np.r_[0, np.cumsum(((lambda q: 1 + (big - 1) * st(r1, r0, q))((r[1:] + r[:-1]) / 2)) * np.diff(r))]; c = np.array(centre); go = lambda P, a, b: (lambda d: c + (P - c) * (np.interp(d, a, b) / np.maximum(d, 1e-9))[:, None])(np.linalg.norm(P - c, axis=1))
    me = bpy.data.meshes.new('t'); me.from_pydata(go(P, r, g).tolist(), [], Q.tolist()); ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / (2 * len(Q))); m.use_symmetry = True; m.symmetry_axis = 'X'; bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); b = bmesh.new(); b.from_mesh(m2); bmesh.ops.triangulate(b, faces=b.faces[:]); bpy.data.meshes.remove(m2); X = go(np.array([tuple(v.co) for v in b.verts]), g, r)
    for v, x in zip(b.verts, X): v.co = tuple(x)
    return b
def lay(P, F, flow, size, chart, cross):
    """Picture coordinates in which the hair of the tile runs along the lie of the coat everywhere: the best fit per piece of skin. flow = direction per face, size = metres per tile, chart = piece per face, cross(a, b) = is there a cut between these faces."""
    n = len(F); A, B, C = (P[F[:, i]] for i in range(3)); Nf = np.cross(B - A, C - A); ar = np.linalg.norm(Nf, axis=1); Nf = Nf / np.maximum(ar, 1e-12)[:, None]; f = unit(flow - Nf * (flow * Nf).sum(1, keepdims=True)); b = np.cross(f, Nf); e = np.concatenate([np.stack([F[:, i], F[:, (i + 1) % 3], np.arange(n), np.full(n, i)], 1) for i in range(3)]); key = np.sort(e[:, :2], 1); o = np.lexsort((key[:, 1], key[:, 0])); e, key = e[o], key[o]; same = np.nonzero((key[1:] == key[:-1]).all(1))[0]; f1, f2 = e[same], e[same + 1]; ok = (chart[f1[:, 2]] == chart[f2[:, 2]]) & ~cross(f1[:, 2], f2[:, 2]); f1, f2 = f1[ok], f2[ok]
    cid = lambda q, v: q[:, 2] * 3 + np.argmax(F[q[:, 2]] == v[:, None], 1); I, J = np.r_[cid(f1, f1[:, 0]), cid(f1, f1[:, 1])], np.r_[cid(f2, f1[:, 0]), cid(f2, f1[:, 1])]; nc, lab = connected_components(coo_matrix((np.ones(len(I)), (I, J)), shape=(3 * n, 3 * n)), directed=False); L = lab.reshape(-1, 3); g = np.stack([np.cross(Nf, C - B), np.cross(Nf, A - C), np.cross(Nf, B - A)], 1) / np.maximum(ar, 1e-9)[:, None, None]; M = coo_matrix((((g[:, :, None] * g[:, None]).sum(3) * ar[:, None, None]).ravel(), (np.repeat(L, 3, 1).ravel(), np.tile(L, (1, 3)).ravel())), shape=(nc, nc)).tocsc() + identity(nc) * 1e-9
    r = lambda t: np.bincount(L.ravel(), ((g * t[:, None]).sum(2) * ar[:, None]).ravel(), nc); u, v = spsolve(M, r(b / size[:, None])), spsolve(M, r(-f / size[:, None])); return np.stack([u, v], 1)[L]

class Coat:
    """Collects the pieces of one animal: points, corners, colours, weights."""
    def __init__(s, bones): s.V, s.F, s.M, s.U, s.C, s.N, s.W = [], [], [], [], [], [], []; s.bones = list(bones); s.n = 0
    def put(s, P, F, mat, U=None, C=(1, 1, 1), N=None, W=None):
        """U, C, N: per point, or per corner [face][corner]."""
        P, F = np.asarray(P, float), np.asarray(F, int); k = lambda q, w: np.broadcast_to(np.zeros(w) if q is None else np.asarray(q, float), (*F.shape, w)) if q is None or np.ndim(q) == 1 else (np.asarray(q, float)[F] if np.ndim(q) == 2 else np.asarray(q, float))
        if N is None: A, B, D = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; fn = np.cross(B - A, D - A); vn = np.zeros_like(P); [np.add.at(vn, F[:, i], fn) for i in range(3)]; N = unit(vn)
        s.V.append(P); s.F.append(F + s.n); s.n += len(P); s.M += [mat] * len(F); s.U.append(k(U, 2)); s.C.append(k(C, 3)); s.N.append(k(N, 3)); W = {W: 1} if isinstance(W, str) else W; s.W.append(np.tile([W.get(b, 0) for b in s.bones], (len(P), 1)) if isinstance(W, dict) else W)
    def build(s, name, joints):
        P, F = np.concatenate(s.V), np.concatenate(s.F); q = np.sort(F, 1); ok = np.zeros(len(F), bool); ok[np.unique(q, axis=0, return_index=True)[1]] = True; ok &= (q[:, 1:] != q[:, :-1]).all(1); F = F[ok]; s.M = [m for m, k in zip(s.M, ok) if k]; s.U, s.C, s.N = ([np.concatenate(a)[ok]] for a in (s.U, s.C, s.N)); names = list(dict.fromkeys(s.M)); me = bpy.data.meshes.new(name); B = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1); me.from_pydata(B(P).tolist(), [], F.tolist())
        for m in names: me.materials.append(bpy.data.materials.get(m) or newmat(m))
        me.polygons.foreach_set('material_index', [names.index(m) for m in s.M]); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.uv_layers.new(name='UV').data.foreach_set('uv', np.concatenate(s.U).ravel()); col = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); me.color_attributes.active_color = col; C = np.clip(np.concatenate(s.C).reshape(-1, 3), 0, 1); col.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); me.normals_split_custom_set(B(np.concatenate(s.N).reshape(-1, 3)).tolist()); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
        W = np.concatenate(s.W); W[W < np.sort(W, 1)[:, -4:-3]] = 0; W = W / W.sum(1, keepdims=True); t = {m: s.M.count(m) for m in names}; print(name, 'triangles', len(F), t, 'size', np.round(np.ptp(P, 0), 3), 'from', np.round(P.min(0), 3), 'to', np.round(P.max(0), 3), flush=True); return skin(ob, [{b: float(w) for b, w in zip(s.bones, r) if w > 0} for r in W], joints)

def scatter(P, F, want, seed=3, tries=40000):
    """Points on the skin, evenly spread: want(points, normals) -> distance to the next one (0 = none here)."""
    r = np.random.default_rng(seed); A, B, C = (P[F[:, i]] for i in range(3)); N = np.cross(B - A, C - A); a = np.linalg.norm(N, axis=1); f = r.choice(len(F), tries, p=a / a.sum()); u, v = r.random(tries), r.random(tries); k = u + v > 1; u[k], v[k] = 1 - u[k], 1 - v[k]; q = A[f] + (B - A)[f] * u[:, None] + (C - A)[f] * v[:, None]; n = (N / np.maximum(a, 1e-12)[:, None])[f]; d = want(q, n); got = np.zeros((0, 3)); keep = []; cell = {}; c = max(d.max(), 1e-3)
    for i in range(tries):
        if d[i] <= 0: continue
        g = tuple(np.floor(q[i] / c).astype(int)); near = [j for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for j in cell.get((g[0] + x, g[1] + y, g[2] + z), ())]
        if all(((q[i] - q[j]) ** 2).sum() > (min(d[i], d[j])) ** 2 for j in near): keep.append(i); cell.setdefault(g, []).append(i)
    return q[keep], f[keep]
def tufts(K, form, root, flow, L, W, lift, droop, col, wt, seed=5, cells=8, sink=.014, fin=.62, long=.1):
    """Tufts of hair: small cards whose root lies in the skin. Half of them stand on edge, which is what makes the outline soft. The light falls on them as on the skin below."""
    r = np.random.default_rng(seed); n = len(root); N = form.grad(root); f = unit(flow - N * (flow * N).sum(1, keepdims=True)); s = np.cross(f, N); turn = r.normal(0, .22, n); f = unit(f * np.cos(turn)[:, None] + s * np.sin(turn)[:, None]); s = np.cross(f, N); roll = np.where(r.random(n) < fin, r.uniform(.75, 1.35, n) * r.choice([-1, 1], n), r.uniform(-.45, .45, n)); L = L * r.uniform(.78, 1.22, n); W = W * r.uniform(.85, 1.2, n); lift = lift * r.uniform(.7, 1.3, n)
    ax = unit(f * np.cos(lift)[:, None] + N * np.sin(lift)[:, None]); w = unit(s * np.cos(roll)[:, None] + np.cross(ax, s) * np.sin(roll)[:, None]) * W[:, None] / 2; p0 = root - N * (sink * r.uniform(.8, 1.4, n))[:, None]; g = np.array([0, -1, 0.]); cell = r.integers(0, cells, n); flip = r.random(n) < .5; br = r.uniform(.94, 1.05, n)
    for two in (False, True):
        i = np.nonzero((L > long) == two)[0]
        if not len(i): continue
        T_ = [0, .5, 1] if two else [0, 1]; m = len(T_); Pt = []; Uv = []; Cl = []; Nr = []
        for t in T_:
            c = p0[i] + ax[i] * (L[i] * t)[:, None] + g * (droop[i] * L[i] * t * t)[:, None]; k = 1 - .15 * t; nr = unit(N[i] * (1 - .25 * t) + ax[i] * .25 * t)
            for sd in (-1, 1): Pt.append(c + w[i] * sd * k); q = (sd * np.where(flip[i], -1, 1) + 1) / 2; Uv.append(np.stack([(cell[i] + .02 + .96 * q) / cells, np.full(len(i), 1 - .985 * t - .005)], 1)); Cl.append(col[i] * (br[i] * (.90 + .15 * t))[:, None]); Nr.append(nr)
        P, U, C, Nn = (np.stack(q, 1).reshape(len(i) * 2 * m, -1) for q in (Pt, Uv, Cl, Nr)); F = np.concatenate([[[2 * j, 2 * j + 1, 2 * j + 3], [2 * j, 2 * j + 3, 2 * j + 2]] for j in range(m - 1)]); F = (F[None] + (np.arange(len(i)) * 2 * m)[:, None, None]).reshape(-1, 3); K.put(P, F, 'bearhair', U, C, Nn, np.repeat(wt[i], 2 * m, 0))
def cone(K, a, b, r, col, W, bend=(0, 0, 0), n=4, rows=2):
    """Claw or tooth: from a to the point b."""
    a, b = np.array(a, float), np.array(b, float); t = unit(b - a); u = unit(np.cross(t, [.31, .95, .1])); v = np.cross(t, u); P = []
    for j in range(rows): k = j / rows; c = a + (b - a) * k + np.array(bend) * math.sin(k * PI); P += [c + (u * math.cos(i / n * 2 * PI) + v * math.sin(i / n * 2 * PI)) * r * (1 - k ** 1.4 * .8) for i in range(n)]
    P.append(b); F = [q for j in range(rows - 1) for i in range(n) for q in ([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n], [j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])] + [[(rows - 1) * n + i, (rows - 1) * n + (i + 1) % n, rows * n] for i in range(n)]; K.put(P, F, 'bearskin', None, col, None, W)
def ball(K, c, r, col, W, n=9, m=6):
    P = [np.array(c) + np.array([math.sin(j / m * PI) * math.cos(i / n * 2 * PI), math.cos(j / m * PI), math.sin(j / m * PI) * math.sin(i / n * 2 * PI)]) * r for j in range(m + 1) for i in range(n)]; F = [q for j in range(m) for i in range(n) for q in ([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n], [j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])]; F = [f for f in F if len({tuple(np.round(P[i], 6)) for i in f}) == 3]; K.put(P, F, 'bearskin', None, col, unit(np.array(P) - np.array(c)), W)

class Head:
    """Axes of the head: d = from the poll along the face, u = up out of the face."""
    def __init__(s, y, z, a): s.o = np.array([y, z]); s.D = np.array([math.sin(a), math.cos(a)]); s.U = np.array([math.cos(a), -math.sin(a)]); s.a = a
    def __call__(s, d, u, x=0): q = s.o + s.D * d + s.U * u; return np.array([x, q[0], q[1]])
    def back(s, P): h = P[..., 1:] - s.o; return h @ s.D, h @ s.U
    def dir(s, d, u, x=0): q = s.D * d + s.U * u; return np.array([x, q[0], q[1]])
def mouth(b, H, d1, u1, d0, u0, near, xw, roof=0):
    """Cuts the lips open from the corner (d0, u0) to the front (d1, u1). Gives points, faces, per point -1 = under lip, 1 = upper lip, 0 = not at the mouth, and the two edges."""
    m = unit(np.array([d1 - d0, u1 - u0])); nrm = H.dir(-m[1], m[0]); co = H(d0, u0)
    zone = lambda q: [f for f in b.faces if all((lambda z: z[0] > d0 - .045 and abs(v.co.x) < xw and v.co.x * q > -1e-5)(H.back(np.array(v.co))) for v in f.verts)]; whole = lambda fs: list({*fs, *(e for f in fs for e in f.edges), *(v for f in fs for v in f.verts)}); bmesh.ops.bisect_plane(b, geom=whole(zone(0)), dist=near * .12, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
    for off in (-near, near, 0):
        for q in (1, -1): bmesh.ops.bisect_plane(b, geom=whole(zone(q)), dist=near * .12, plane_co=tuple(co + nrm * off), plane_no=tuple(unit(nrm + np.array([roof * q, 0, 0]))))
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3]); sd = lambda v: float((np.array(v.co) - co) @ nrm + roof * abs(v.co.x)) / math.hypot(1, roof); on = lambda v: abs(sd(v)) < near * .13; E = [e for e in b.edges if all(on(v) and H.back(np.array(v.co))[0] > d0 and abs(v.co.x) < xw for v in e.verts)]; bmesh.ops.split_edges(b, edges=E); b.verts.index_update(); side_ = np.zeros(len(b.verts), int); rims = {}
    for e in b.edges:
        if e.is_boundary: s = 1 if sd(max(e.link_faces[0].verts, key=lambda v: abs(sd(v)))) > 0 else -1; rims.setdefault(s, []).append((e.verts[0].index, e.verts[1].index))
    for s, L in rims.items():
        for q in L:
            for i in q: side_[i] = s if side_[i] in (0, s) else 0
    P = np.array([tuple(v.co) for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); loops = {}
    for s, L in rims.items():
        nb = {}
        for i, j in L: nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
        end = [i for i, q in nb.items() if len(q) == 1]; cur = max(end or nb, key=lambda i: P[i][0]); way = [cur]
        while True:
            nx = [j for j in nb[way[-1]] if j not in way]
            if not nx: break
            way.append(nx[0])
        loops[s] = way
    return P, F, side_, loops, (lambda Q: ((np.atleast_2d(Q) - co) @ nrm + roof * np.abs(np.atleast_2d(Q)[:, 0])) / math.hypot(1, roof))
def inside(K, P, way, s, jw, col, depth, W):
    """Closes the mouth behind the lips: palate (s = 1) or the floor under the tongue (s = -1)."""
    Q = P[way]; n = len(way); c = Q.mean(0); L = Q * [.74, 1, 1] * [1, .86, .86] + c * [0, .14, .14] + np.array([0, s * depth, -depth * .5]); A = np.concatenate([Q, L]); F = [q for i in range(n - 1) for q in ([i, i + 1, n + i + 1], [i, n + i + 1, n + i])]; k = n // 2
    for i in range(k): j = n - 1 - i; F += [[n + i, n + i + 1, n + j]] if i + 1 < j else []; F += [[n + i + 1, n + j - 1, n + j]] if i + 1 < j - 1 else []
    F = np.array(F); F = np.concatenate([F, F[:, ::-1] + len(A)]); A = np.concatenate([A, A]); W = np.concatenate([W] * 4); c = np.concatenate([np.tile(rgb('#120d0c'), (n, 1)), np.tile(col, (n, 1))]); N = np.tile([0, -s * .5, .85], (len(A), 1)); K.put(A, F, 'bearfur', np.tile([.31, .47], (len(A), 1)), np.concatenate([c, c]), N, W); return [Q[0], Q[-1], L[0], L[-1]]

# ---------- the polar bear: 2.3 m long, 1.35 m at the shoulder ----------
BH = Head(1.095, .775, -.385)
BB = dict(root=((0, 1.00, -.60), None), spine1=((0, 1.04, -.26), 'root'), spine2=((0, 1.03, .11), 'spine1'), neck=((0, 1.06, .46), 'spine2'), head=((0, 1.105, .775), 'neck'), jaw=(tuple(BH(.085, -.030)), 'head'),
          **{k: v for s, q in (('L', 1), ('R', -1)) for k, v in {f'legF{s}1': ((q * .170, .965, .405), 'spine2'), f'legF{s}2': ((q * .182, .635, .255), f'legF{s}1'), f'legF{s}3': ((q * .182, .165, .305), f'legF{s}2'), f'legB{s}1': ((q * .160, .940, -.650), 'root'), f'legB{s}2': ((q * .188, .600, -.455), f'legB{s}1'), f'legB{s}3': ((q * .178, .150, -.775), f'legB{s}2')}.items()})
B_TOE = -.15  # the paws point inwards a little
def bear_form(h):
    c = Form(.44, -.04, 1.52, -1.30, 1.34, h); E = c.ell; H = BH
    c.add(c.spine([(.955, -1.000, .150, .22, .155), (.945, -.920, .295, .31, .235), (.915, -.78, .420, .36, .298), (.885, -.58, .490, .375, .328), (.860, -.35, .500, .385, .343), (.840, -.10, .480, .380, .346), (.840, .10, .468, .362, .330), (.858, .26, .470, .350, .304), (.888, .37, .442, .345, .278), (.930, .455, .372, .325, .240), (.975, .525, .275, .255, .190)]), .01, 'trunk')
    c.add(c.spine([(1.000, .39, .330, .33, .232), (1.036, .51, .262, .262, .198), (1.062, .64, .210, .215, .174), (1.077, .75, .176, .186, .160), (1.082, .84, .148, .158, .148)]), .07, 'trunk')
    c.add(c.spine([(*H(d, 0)[1:], a, b, w) for d, a, b, w in ((0, .088, .112, .138), (.055, .103, .124, .155), (.11, .105, .124, .160), (.165, .097, .116, .145), (.215, .084, .104, .117), (.265, .069, .089, .089), (.315, .061, .081, .077), (.36, .056, .075, .072), (.395, .050, .067, .064), (.412, .041, .052, .052))]), .075)
    c.add(E(H(.115, -.050, .096), (.062, .066, .085), .385), .05)  # cheek
    c.add(E(H(.240, .064, .046), (.026, .016, .040), .385), .022); c.cut(E(H(.270, .056, .069), (.015, .010, .018), .385), .014)  # brow and socket
    M = H(.080, .086, .144); c.add(E(M, (.042, .050, .021), .32, .30, -.50), .018); c.cut(E(M + H.dir(.021, .008, .006), (.026, .033, .016), .32, .30, -.50), .010)  # ear, a cup
    c.add(E((0, 1.045, -1.150), (.040, .085, .036), .15), .03, 'trunk')  # tail
    fl = [(1.14, .06, .250, .24, .53), (1.02, .045, .300, .165, .600), (.87, .036, .316, .118, .602), (.74, .040, .314, .102, .562), (.63, .048, .308, .102, .518), (.52, .055, .302, .126, .484), (.42, .062, .297, .152, .462), (.32, .066, .294, .172, .452), (.22, .068, .293, .184, .448), (.13, .067, .299, .186, .464), (.05, .066, .304, .190, .49), (0, .074, .298, .195, .49)]
    bl = [(1.12, .05, .285, -1.00, -.44), (.99, .036, .338, -1.088, -.362), (.86, .030, .354, -1.110, -.328), (.73, .032, .350, -1.090, -.330), (.62, .040, .334, -1.045, -.356), (.52, .050, .316, -.988, -.408), (.42, .058, .301, -.938, -.466), (.32, .064, .291, -.902, -.520), (.22, .067, .287, -.886, -.552), (.13, .066, .293, -.888, -.545), (.05, .066, .299, -.882, -.51), (0, .074, .293, -.872, -.51)]
    c.add(c.post(fl), .085, 'legF'); c.add(c.post(bl), .095, 'legB')
    c.add(E((.205, 1.02, .37), (.085, .24, .16), .25), .09); c.add(E((.165, 1.205, .355), (.075, .13, .12), .2), .07)  # upper arm, shoulder blade
    c.cut(E((.345, .93, .135), (.030, .24, .055), -.10), .07); c.cut(E((.365, .80, -.215), (.035, .17, .08), .18), .08)  # behind the shoulder, flank
    def paw(x, z, w, l, t, n):
        co, si = math.cos(B_TOE), math.sin(B_TOE); at = lambda a, b: (x + a * co + b * si, z - a * si + b * co); c.add(E((x, .050, z), (w, .072, l), 0, B_TOE), .05, n)
        for i in range(-2, 3): a, b = at(i * w * .40, l * (.86 - .055 * i * i)); c.add(E((a, .040, b), (w * .235, .044, l * .30), 0, B_TOE + i * .10), .018, n)
    paw(.182, .392, .122, .160, 0, 'legF'); paw(.180, -.635, .116, .176, 0, 'legB'); c.floor(0, .02); return c
def b_claws(K, c):
    co, si = math.cos(B_TOE), math.sin(B_TOE)
    for s in (1, -1):
        for x, z, w, l, n in ((.182, .392, .122, .160, 'F'), (.180, -.635, .116, .176, 'B')):
            for i in range(-2, 3):
                a, b = i * w * .40, l * (.86 - .055 * i * i); t = B_TOE + i * .10; p = np.array([x + a * co + b * si, .046, z - a * si + b * co]); f = np.array([math.sin(t), 0, math.cos(t)]); q = c.onto([p + f * .12], f)[0]; L = .029 if n == 'F' else .020; cone(K, (q - f * .014) * [s, 1, 1], (q + f * L + [0, -.026, 0]) * [s, 1, 1], .0080, rgb('#1d1714'), f"leg{n}{'L' if s > 0 else 'R'}3", (0, .008, 0))
def b_leg(P): x, y, z = P.T; return (z > -.12)
def b_flow(P):
    x, y, z = P.T; ax = np.abs(x); d, u = BH.back(P); f = np.stack([np.sign(x) * .10, -1.25 * st(.03, .27, ax) * st(.46, .66, y), -.95 + .30 * st(.06, .28, ax)], 1); fr = st(.10, .22, z) * st(.66, .54, z); bk = st(-.28, -.42, z); leg = np.maximum(fr * st(1.10, .74, y), bk * st(1.16, .72, y)); f = f * (1 - leg)[:, None] + leg[:, None] * np.array([0, -1, -.22]); rump = st(-.80, -1.0, z) * st(.55, .8, y); f = f * (1 - rump)[:, None] + rump[:, None] * np.array([0, -1, -.35])
    foot = st(.17, .07, y); f = f * (1 - foot)[:, None] + foot[:, None] * np.array([0, -.35, 1]); hd = st(-.03, .08, d); h = np.stack([np.sign(x) * .25 * st(.02, .10, ax), np.full(len(P), -BH.D[0]) - .35 * st(.04, -.06, u), np.full(len(P), -BH.D[1])], 1); return unit(f * (1 - hd)[:, None] + h * hd[:, None])
def b_size(P): d, u = BH.back(P); return .46 - .20 * st(-.05, .20, d) - .10 * st(.24, .10, P[:, 1])
def b_colour(P, N, ao):
    x, y, z = P.T; ax = np.abs(x); d, u = BH.back(P); n1, n2 = noise(P, 5, 1), noise(P, 17, 2); cream, warm, deep, grey = rgb('#d6c7a4'), rgb('#bca26f'), rgb('#80643b'), rgb('#675d51'); k = np.repeat(cream[None], len(P), 0); low = st(.80, .35, y); rear = st(-.70, -1.05, z); k = mix(k, warm, .20 + .34 * low + .30 * rear + (n1 - .5) * .55 + (n2 - .5) * .25 + .55 * st(.85, .35, ao)); k = mix(k, deep, .55 * st(.60, .15, ao) + .20 * low * st(.4, .8, n2)); hd = st(.0, .1, d); k = mix(k, cream, hd * .45); k = mix(k, grey, hd * (st(.320, .420, d) * .55 + .35 * st(.030, .012, np.hypot(d - .268, u - .046)) * (ax > .03))); e = np.stack([ax, y, z], 1) - (BH(.080, .086, .144) + BH.dir(.030, .006, .010)); k = mix(k, rgb('#5a4c40'), .8 * st(.036, .016, np.linalg.norm(e * [1, .8, 1.1], axis=1))); pad = st(-.70, -.93, N[:, 1]) * st(.035, .012, y); k = mix(k, rgb('#2b2420'), pad * .8); k = mix(k, rgb('#eceae4'), .55 * st(.80, .97, N[:, 1]) * st(.9, 1.1, y) * st(.35, .65, noise(P, 13, 6) * .6 + n1 * .4)); return k * (.28 + .72 * ao ** 1.25)[:, None]
def b_weights(P, c):
    """How much every bone pulls at every point of the skin."""
    x, y, z = P.T; d, u = BH.back(P); n = len(P); W = {b: np.zeros(n) for b in BB}; ft = c.at(P, c.part['trunk'])
    s1, s2, s3, s4 = st(-.46, -.06, z), st(-.08, .30, z), st(.30, .62, z), st(-.075, .065, d + .25 * (u < 0) * u); T_ = dict(root=1 - s1, spine1=s1 - np.minimum(s1, s2), spine2=np.minimum(s1, s2) * (1 - s3), neck=s3 * (1 - s4), head=s3 * s4); free = np.ones(n)
    for k, top, el, wr in (('legF', 1.00, y - .635, y - .165), ('legB', 1.00, (y - .60) - (z + .455) * .22, y - .155)):
        fl = c.at(P, c.part[k]); m = ((fl < ft + .012) & (fl < .15) & (y < top)).astype(float); m = np.maximum(c.spread(m, .062), st(.60, .50, y) * (fl < ft) * (fl < .15)); lo, pw = st(.085, -.085, el), st(.045, -.030, wr)
        for s, q in (('L', x >= 0), ('R', x < 0)): w = m * q; W[f'{k}{s}1'] = w * (1 - lo); W[f'{k}{s}2'] = w * lo * (1 - pw); W[f'{k}{s}3'] = w * lo * pw
        free = free * (1 - m)
    for b, w in T_.items(): W[b] = w * free
    return np.stack([W[b] for b in BB], 1)
def b_jaw(P, sd, side_, H=BH, d0=.275, back=.085, w=.05):
    """Part of the head that goes along with the lower jaw."""
    d, u = H.back(P); s = sd(P); f = np.where(side_ > 0, 0, np.where(side_ < 0, 1, np.where(s < 0, 1, 0))).astype(float); f = np.where((side_ == 0) & (np.abs(s) < .0004), .5, f); b = st(.012, -w, s); return np.where(d > d0, f, b * st(back - .03, d0, d) + 0 * f) * (d > back - .03)
def bear(h, tris=5600):
    c = bear_form(h); P, Q = c.mesh(); W = b_weights(P, c); b = thin(P, Q, tris, BH(.30, .0), .16, .42, 2.5); p, F, sd_, loops, sd = mouth(b, BH, .420, -.014, .275, -.026, .0055, .12, .22); D = cKDTree(P); near = lambda q: (lambda e, i: (W[i] * (1 / (e + 1e-4))[..., None]).sum(1) / (1 / (e + 1e-4)).sum(1)[:, None])(*D.query(q, k=4)); bi = list(BB); hi, ji = bi.index('head'), bi.index('jaw')
    def weigh(q, s=None): w = near(q); j = b_jaw(q, sd, np.zeros(len(q)) if s is None else s) * w[:, hi]; w[:, ji] += j; w[:, hi] -= j; return w
    K = Coat(BB); N = c.grad(p); ao = c.shade(p, N, (.03, .08, .18, .32)); w = weigh(p, sd_); C = b_colour(p, N, ao); dd, uu = BH.back(p); lip = (dd > .24) * (np.abs(p[:, 0]) < .12); C = mix(C, rgb('#141010'), lip * st(.0065, .0010, np.abs(sd(p))) * .95 * st(.392, .418, dd) + lip * .35 * st(.0045, .0005, np.abs(sd(p))) * st(.31, .38, dd)); pads = nose(K, c, BH, .41, .038, .047, -.004, .040, 10, 8); C = mix(C, rgb('#171210'), st(.012, .005, cKDTree(pads).query(p)[0])); cen = p[F].mean(1); fn = unit(np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]])); ft, f1, f2 = c.at(cen, c.part['trunk']), c.at(cen, c.part['legF']), c.at(cen, c.part['legB']); L = np.where((f1 < ft) & (cen[:, 1] < .82), 1, np.where((f2 < ft) & (cen[:, 1] < .80), 3, 0)); L = np.where(L > 0, L + (cen[:, 0] < 0), 0)
    ang = np.where(L > 0, np.arctan2(cen[:, 2] - np.where(L < 3, .33 - .06 * st(.3, .8, cen[:, 1]), -.70 - .03 * st(.2, .8, cen[:, 1])), np.sign(cen[:, 0]) * -(np.abs(cen[:, 0]) - .18)), 0); cross = lambda a, b: np.where(L[a] > 0, np.abs(ang[a] - ang[b]) > PI, (cen[a, 0] * cen[b, 0] < 0) & (fn[a, 1] < -.1)); U = lay(p, F, b_flow(cen), b_size(cen), L, cross); K.put(p, F, 'bearfur', U, C, N, w)
    (a0, a1, a2, a3), (_, _, b2, b3) = [inside(K, p, loops[s], s, None, rgb('#3d2224') if s < 0 else rgb('#241413'), .010 if s < 0 else .022, w[loops[s]]) for s in (1, -1)]
    # throat: a dark pocket behind the corners of the mouth; tongue (dark, as polar bears have it)
    t0, t1 = [(a + b) / 2 * [.6, 1, 1] - BH.dir(.045, .0) for a, b in ((a2, b2), (a3, b3))]; T_ = np.array([a0, a1, a2, a3, b2, b3, t0, t1]); up, lo = [np.eye(len(BB))[bi.index(q)] for q in ('head', 'jaw')]; f = np.array([[2, 3, 7], [2, 7, 6], [4, 5, 7], [4, 7, 6], [2, 6, 4], [3, 7, 5], [0, 2, 4], [1, 3, 5]]); K.put(np.concatenate([T_, T_]), np.concatenate([f, f[:, ::-1] + 8]), 'bearfur', np.tile([.31, .47], (16, 1)), np.tile([rgb('#120c0b')] * 2 + [rgb('#1b0e0e')] * 4 + [rgb('#050303')] * 2, (2, 1)), np.tile([0, 0, 1.], (16, 1)), np.tile([(up + lo) / 2] * 2 + [up] * 2 + [lo] * 2 + [(up + lo) / 2] * 2, (2, 1)))
    tn = Coat(BB); ball(tn, (0, 0, 0), 1, (1, 1, 1), 'jaw', 8, 6); g = tn.V[0]; N_ = unit(g / [.021, .0075, .062]); H3 = np.stack([[1, 0, 0], BH.dir(0, 1), BH.dir(1, 0)]); K.put(BH(.345, -.0385) + (g * [.021, .0075, .062]) @ H3, tn.F[0], 'bearskin', None, rgb('#4a3036'), N_ @ H3, 'jaw')
    v = np.linspace(-.001, -.0135, 4); g = np.concatenate([c.onto([BH(.50, u, q * .0024) for q in (1, -1)], BH.dir(1, .05), off=.0012) for u in v]); K.put(g, [z for i in range(3) for z in ([2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2])] + [z[::-1] for i in range(3) for z in ([2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2])], 'bearskin', None, rgb('#1b1514'), None, 'head')
    # tongue and teeth, eyes with their rims, nose, claws
    for q in (1, -1): cone(K, BH(.392, -.014, q * .030), BH(.386, -.053, q * .031), .0078, rgb('#cfc3a4'), 'head'); cone(K, BH(.370, -.034, q * .029), BH(.377, .002, q * .031), .0068, rgb('#cfc3a4'), 'jaw')
    skin_ = BVHTree.FromPolygons([V(*x) for x in p], F.tolist())
    for q in (1, -1):
        nn = unit(BH.dir(.50, .42, .76 * q)); h = skin_.ray_cast(V(*(BH(.268, .046, .0565 * q) + nn * .06)), V(*-nn), .15)[0]; e = np.array(h); ball(K, e - nn * .0054, .0094, rgb('#140c07'), 'head', 9, 6); patch(K, c, skin_, e, nn, .027, .0165, b_colour)
    b_claws(K, c)
    def want(q, n):  # how close the tufts stand
        d, u = BH.back(q); y = q[:, 1]; s = np.full(len(q), .057); s = np.where(y < .16, .047, s); s = np.where(d > 0, .041, s); s = np.where((d > .200) | (np.hypot(d - .270, u - .044) < .045) | ((y < .03) & (n[:, 1] < -.4)) | (y < .012), 0, s); return s * HAIR
    r, f = scatter(p, F, want); x, y, z = r.T; Nr = c.grad(r); d, u = BH.back(r); belly = st(-.10, -.55, Nr[:, 1]) * st(.44, .50, y) * (np.abs(z + .12) < .52); backF = st(.0, -.7, Nr[:, 2]) * (z > .02) * (z < .42) * st(.12, .24, y) * st(.86, .66, y); backB = st(-.05, -.7, Nr[:, 2]) * (z < -.6) * st(.12, .26, y) * st(1.15, .85, y); neck = st(.42, .60, z) * st(.02, -.05, d); hd = st(-.02, .05, d); foot = st(.18, .10, y)
    top = st(.55, .85, Nr[:, 1]) * (y > .9); L = .085 + .055 * belly + .066 * backF + .050 * backB + .022 * neck + .014 * top; L = L * (1 - hd) + .046 * hd; L = L * (1 - foot) + .058 * foot; Wd = np.clip(L * .70, .032, .075); lift = .26 + .30 * belly + .30 * backF + .20 * backB + .07 * neck + .10 * top; droop = .30 * belly + .34 * backF + .22 * backB + .10; ao = c.shade(r, Nr, (.03, .08, .18, .32)); print('tufts', len(r)); tufts(K, c, r, b_flow(r), L, Wd, lift, droop, b_colour(r, Nr, ao), weigh(r)); return K.build('bear', BB)
def patch(K, c, skin_, e, nn, rx, ry, colour, n=10, wt='head', mid=(0, .40, .64, 1)):
    """Dark skin round the eye, running out into the colour of the coat."""
    a = unit(np.cross(nn, [0, 1, 0])); v = np.cross(nn, a); q = np.sign(e[0]); P = [e]; k = [0]
    for r in mid[1:]: P += [e + a * math.cos(t) * rx * r + v * math.sin(t) * ry * r for t in [i / n * 2 * PI for i in range(n)]]; k += [r] * n
    P, k = np.array(P), np.array(k); off = np.interp(k, [0, .40, .7, 1], [.0010, .0018, .0016, -.0010]) * rx / .027; hit = lambda p: (lambda h: np.array(h[0]) if h[0] is not None else p)(skin_.ray_cast(V(*(p + nn * .05)), V(*-nn), .12)); P = np.array([hit(p) + nn * o for p, o in zip(P, off)]); N = c.grad(P); m = len(mid) - 1; F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [z for r in range(m - 1) for i in range(n) for z in ([1 + r * n + i, 1 + (r + 1) * n + i, 1 + (r + 1) * n + (i + 1) % n], [1 + r * n + i, 1 + (r + 1) * n + (i + 1) % n, 1 + r * n + (i + 1) % n])]; F = np.array(F); F = F if np.cross(P[1] - P[0], P[2] - P[0]) @ nn > 0 else F[:, ::-1]
    C = mix(np.tile(rgb('#120d0a'), (len(P), 1)), rgb('#4b3f33'), st(.42, .75, k) * .8); C = mix(C, colour(P, N, np.full(len(P), .9)), st(.66, 1.0, k)); K.put(P, F, 'bearfur', np.stack([(P - e) @ a, (P - e) @ v], 1) * 3.5 + .37, C, N, wt)
def nose(K, c, H, d, w, top, low, out, n=8, m=7, wt='head', big=1):
    """Bare black nose with nostrils, laid over the tip of the snout."""
    P, C = [], []; k = w / .040
    for j in range(m + 1):
        v = j / m; wd = w * (.62 + .38 * math.sin(min(1, v * 1.9) * PI / 2)) * (1 - .72 * st(.55, 1.0, v))
        for i in range(n + 1): u = i / n * 2 - 1; e = max(abs(u), abs(v * 2 - 1)); q = H(d + .10 * k, lerp(top, low, v), u * wd); q = c.onto([q], H.dir(1, .12 * (1 - v)), off=(.0042 * (1 - e ** 4) + .0010) * k * big)[0]; hole = math.exp(-(((abs(u) - .50 - .16 * (v - .5)) / .20) ** 2 + ((v - .56) / .17) ** 2)); q = q - H.dir(1, 0) * hole * .0085 * k; P.append(q); C.append(rgb('#332d2b') * (1 - .94 * hole) * (1.15 - .5 * v) * (1 - .5 * math.exp(-(u / .10) ** 2) * st(.45, .9, v)))
    F = [q for j in range(m) for i in range(n) for q in ([j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1], [j * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1])]; K.put(P, F, 'bearskin', None, np.array(C), None, wt); return np.array(P)

# ---------- the arctic fox in its winter coat: 0.55 m without the tail ----------
FH = Head(.284, .168, -.23)
FB = dict(root=((0, .195, -.165), None), spine=((0, .205, -.02), 'root'), neck=((0, .226, .108), 'spine'), head=((0, .276, .166), 'neck'), tail1=((0, .205, -.235), 'root'), tail2=((0, .165, -.36), 'tail1'),
          **{k: v for s, q in (('L', 1), ('R', -1)) for k, v in {f'legF{s}1': ((q * .044, .200, .122), 'spine'), f'legF{s}2': ((q * .046, .106, .086), f'legF{s}1'), f'legB{s}1': ((q * .044, .200, -.150), 'root'), f'legB{s}2': ((q * .048, .098, -.206), f'legB{s}1')}.items()})
def fox_form(h):
    c = Form(.15, -.01, .42, -.60, .36, h); c.scale = .25; E = c.ell; H = FH
    c.add(c.spine([(.196, -.210, .066, .064, .058), (.196, -.165, .104, .100, .092), (.192, -.09, .120, .108, .106), (.187, .0, .121, .108, .107), (.190, .07, .120, .110, .101), (.202, .118, .098, .106, .082), (.214, .146, .068, .082, .060)]), .01, 'trunk')
    c.add(c.spine([(.226, .100, .074, .080, .068), (.250, .135, .058, .066, .058), (.270, .165, .046, .052, .052)]), .02, 'trunk'); c.add(c.spine([(*H(d, 0)[1:], a, b, w) for d, a, b, w in ((0, .042, .050, .055), (.028, .049, .052, .066), (.056, .043, .045, .060), (.080, .029, .034, .041), (.100, .0205, .0240, .0265), (.116, .0165, .0175, .0195), (.121, .012, .011, .0145))]), .016)
    M = H(.018, .051, .043); c.add(E(M, (.0235, .0225, .0125), .10, .34, -.36), .014); c.add(E(M + H.dir(-.002, .017, .007), (.0125, .0185, .0085), .10, .34, -.30), .012); c.cut(E(M + H.dir(.0125, .004, .003), (.0150, .0185, .0065), .10, .34, -.36), .005)
    c.add(c.spine([(.205, -.225, .030, .030, .030), (.200, -.265, .040, .042, .040), (.178, -.335, .050, .052, .050), (.142, -.415, .052, .054, .052), (.110, -.485, .042, .044, .043), (.096, -.525, .022, .022, .022)]), .02, 'tail')
    c.add(c.post([(.20, .012, .076, .075, .160), (.15, .014, .076, .080, .158), (.115, .020, .070, .074, .140), (.08, .026, .066, .078, .128), (.045, .028, .064, .086, .124), (.02, .026, .066, .088, .134), (0, .028, .064, .090, .134)]), .025, 'legF'); c.add(c.post([(.21, .010, .082, -.225, -.10), (.17, .010, .090, -.240, -.095), (.13, .014, .084, -.238, -.11), (.095, .022, .074, -.228, -.145), (.06, .028, .068, -.216, -.166), (.03, .028, .068, -.214, -.160), (0, .030, .066, -.21, -.158)]), .028, 'legB'); c.add(E((.046, .012, .122), (.021, .015, .030)), .01, 'legF'); c.add(E((.048, .012, -.172), (.020, .015, .034)), .01, 'legB'); c.floor(0, .006); return c
def f_flow(P):
    x, y, z = P.T; ax = np.abs(x); d, u = FH.back(P); f = np.stack([np.sign(x) * .08, -.55 * st(.0, .07, ax), -np.ones(len(P))], 1); leg = np.maximum(st(.06, .09, z) * st(.165, .14, z) * st(.17, .08, y), st(-.08, -.12, z) * st(-.26, -.235, z) * st(.17, .08, y)); f = f * (1 - leg)[:, None] + leg[:, None] * np.array([0, -1, -.15]); t = st(-.225, -.26, z); f = f * (1 - t)[:, None] + t[:, None] * np.stack([x * 6, (y - np.interp(z, [-.53, -.42, -.34, -.23], [.096, .142, .178, .205])) * 5 - .42, -np.ones(len(P))], 1); hd = st(-.01, .03, d); h = np.stack([np.sign(x) * .45 * st(.0, .05, ax), np.full(len(P), -FH.D[0]) - .5 * st(.02, -.03, u), np.full(len(P), -FH.D[1])], 1); return unit(f * (1 - hd)[:, None] + h * hd[:, None])
def f_colour(P, N, ao):
    x, y, z = P.T; ax = np.abs(x); d, u = FH.back(P); n1 = noise(P, 22, 1); white, cool, warm, grey = rgb('#dedbd3'), rgb('#bab8b3'), rgb('#c4b697'), rgb('#7d7973'); k = np.repeat(white[None], len(P), 0); k = mix(k, cool, .25 + (n1 - .5) * .5 + .5 * st(.8, .3, ao)); k = mix(k, warm, .30 * st(.10, .02, y) + .22 * st(-.2, -.5, z)); hd = st(.0, .03, d); e = np.stack([ax, y, z], 1) - (FH(.018, .051, .043) + FH.dir(.0125, .003, .003)); k = mix(k, rgb('#8d867f'), .55 * st(.019, .008, np.linalg.norm(e, axis=1))); k = mix(k, grey, hd * (st(.098, .121, d) * .5 + .75 * st(.0165, .0085, np.hypot(d - .070, (u - .0205))) * (ax > .012))); return k * (.38 + .62 * ao ** 1.1)[:, None]
def f_weights(P, c):
    x, y, z = P.T; d, u = FH.back(P); n = len(P); W = {b: np.zeros(n) for b in FB}; ft = c.at(P, c.part['trunk']); s1, s2, s3 = st(-.09, .05, z), st(.08, .155, z), st(-.02, .022, d); t1 = c.spread(((c.at(P, c.part['tail']) < ft) & (z < -.215)).astype(float), .014); t2 = st(-.31, -.41, z); T_ = dict(root=1 - s1, spine=s1 * (1 - s2), neck=s2 * (1 - s3), head=s2 * s3); free = 1 - t1; W['tail1'], W['tail2'] = t1 * (1 - t2), t1 * t2
    for k, el in (('legF', y - .104), ('legB', (y - .098) + (z + .200) * .2)):
        fl = c.at(P, c.part[k]); m = ((fl < ft + .003) & (fl < .04) & (y < .15)).astype(float); m = np.maximum(c.spread(m, .014), st(.085, .07, y) * (fl < ft) * (fl < .04)); lo = st(.022, -.022, el)
        for s, q in (('L', x >= 0), ('R', x < 0)): w = m * q * free; W[f'{k}{s}1'] = w * (1 - lo); W[f'{k}{s}2'] = w * lo
        free = free * (1 - m)
    for b, w in T_.items(): W[b] = w * free
    return np.stack([W[b] for b in FB], 1)
def fox(h, tris=1400):
    c = fox_form(h); P, Q = c.mesh(); W = f_weights(P, c); b = thin(P, Q, tris, FH(.065, .01), .062, .13, 2.0); b.verts.index_update(); p = np.array([tuple(v.co) for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); D = cKDTree(P); near = lambda q: (lambda e, i: (W[i] * (1 / (e + 1e-5))[..., None]).sum(1) / (1 / (e + 1e-5)).sum(1)[:, None])(*D.query(q, k=4)); K = Coat(FB); N = c.grad(p); R = (.008, .02, .045, .08); C = f_colour(p, N, c.shade(p, N, R)); cen = p[F].mean(1); fn = unit(np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]])); ft = c.at(cen, c.part['trunk']); L = np.where((c.at(cen, c.part['legF']) < ft) & (cen[:, 1] < .12), 1, np.where((c.at(cen, c.part['legB']) < ft) & (cen[:, 1] < .12), 3, np.where((c.at(cen, c.part['tail']) < ft) & (cen[:, 2] < -.22), 5, 0))); L = np.where((L > 0) & (L < 5), L + (cen[:, 0] < 0), L)
    ang = np.where((L > 0) & (L < 5), np.arctan2(cen[:, 2] - np.where(L < 3, .108, -.185), np.sign(cen[:, 0]) * -(np.abs(cen[:, 0]) - .047)), 0); cross = lambda a, b: np.where((L[a] > 0) & (L[a] < 5), np.abs(ang[a] - ang[b]) > PI, (cen[a, 0] * cen[b, 0] < 0) & (fn[a, 1] < -.1)); d, u = FH.back(cen); U = lay(p, F, f_flow(cen), .19 - .09 * st(.0, .07, d), L, cross); K.put(p, F, 'bearfur', U, C, N, near(p))
    skin_ = BVHTree.FromPolygons([V(*x) for x in p], F.tolist())
    for q in (1, -1): nn = unit(FH.dir(.52, .34, .74 * q)); e = np.array(skin_.ray_cast(V(*(FH(.072, .0195, .0270 * q) + nn * .03)), V(*-nn), .08)[0]); ball(K, e - nn * .0027, .0049, rgb('#2a1608'), 'head', 8, 5); patch(K, c, skin_, e, nn, .0150, .0098, f_colour, 9)
    nose(K, c, FH, .117, .0112, .0125, -.0050, .01, 6, 5, big=2.6)
    def want(q, n): d, u = FH.back(q); s = np.where(q[:, 1] < .05, .0168, .0189); s = np.where(d > .0, .0130, s); return np.where((d > .056) | (q[:, 1] < .006), 0, s) * HAIR
    r, f = scatter(p, F, want); x, y, z = r.T; Nr = c.grad(r); d, u = FH.back(r); tail = st(-.24, -.29, z); belly = st(-.1, -.6, Nr[:, 1]) * (y > .06) * (1 - tail); hd = st(-.01, .02, d); foot = st(.10, .06, y) * (1 - tail); L = .038 + .014 * belly + .016 * tail; L = L * (1 - hd) + .021 * hd; L = L * (1 - foot) + .018 * foot; ear = st(.036, .026, np.linalg.norm(np.stack([np.abs(x), y, z], 1) - FH(.016, .056, .044), axis=1)); L = L * (1 - .52 * ear); print('tufts', len(r)); tufts(K, c, r, f_flow(r), L, np.clip(L * .56, .011, .026), .26 + .15 * tail + .2 * belly, .12 + .15 * belly, f_colour(r, Nr, c.shade(r, Nr, R)), near(r), sink=.003, long=9); o = K.build('fox', FB)
    for q in o.data.bones: q.name = 'fox_' + q.name  # three.js wants every name in a file only once
    return o

def rest(raw, packed):
    """Adds the nodes `bear_rest` to the packed file: the same numbers once more, without the bones."""
    def read(f): b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
    j, B = read(packed); node = next(i for i, n in enumerate(j['nodes']) if n.get('name') == 'bear_mesh'); m = j['meshes'][j['nodes'][node]['mesh']]; sk = j['skins'][j['nodes'][node]['skin']]; a = j['accessors'][sk['inverseBindMatrices']]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); k = next(i for i, n in enumerate(sk['joints']) if j['nodes'][n]['name'] == 'root'); M = np.frombuffer(B[o + 64 * k:o + 64 * k + 64], '<f4').reshape(4, 4); p = BB['root'][0]; s = [float(M[i][i]) for i in range(3)]; t = [float(M[3][i] + p[i]) for i in range(3)]
    j['meshes'].append(dict(name='bear_rest', primitives=[dict(q, attributes={k: v for k, v in q['attributes'].items() if not k.startswith(('JOINTS', 'WEIGHTS'))}) for q in m['primitives']])); j['nodes'].append(dict(name='bear_rest', mesh=len(j['meshes']) - 1, scale=s, translation=t)); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1); J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); open(packed, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(B)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(B), b'BIN\0') + B); print('bear_rest', s, t, os.path.getsize(packed) // 1024, 'KB')
HAIR = 1
if __name__ == '__main__':
    a = sys.argv
    if a[1] == '--rest': rest(a[2], a[3]); sys.exit()
    fast = '--fast' in a; only = a[a.index('--only') + 1] if '--only' in a else None; reset(); out = []
    if only != 'fox': out.append(bear(.011 if fast else .0068))
    if only != 'bear': out.append(fox(.0036 if fast else .0022))
    export(out, a[1])

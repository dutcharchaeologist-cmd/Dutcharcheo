"""Tools for wreck.py: timbers eaten by shipworm, crusted iron, mussels and other growth, and things that fall in a heap."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
from mathutils.bvhtree import BVHTree
from wreck_tex import REG
PI, TAU, A = math.pi, math.tau, np.array; MODELS, OUT = {}, []
def model(f): MODELS[f.__name__] = f; return f
def rgb(h): return tuple((lambda c: c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
def st(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def unit(v): return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def noise3(P, f, seed=0):
    """Smooth random numbers 0..1 in space."""
    G = np.random.default_rng(abs(int(seed))).random((32, 32, 32)); q = np.asarray(P, float) * f + 64.5; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); g = lambda a, b, c: G[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]; x, y, z = t[..., 0], t[..., 1], t[..., 2]; L = lambda a, b, k: a + (b - a) * k
    return L(L(L(g(0, 0, 0), g(1, 0, 0), x), L(g(0, 1, 0), g(1, 1, 0), x), y), L(L(g(0, 0, 1), g(1, 0, 1), x), L(g(0, 1, 1), g(1, 1, 1), x), y), z)
def rough(P, f, seed=0): return (noise3(P, f, seed) - .5) * 1.2 + (noise3(P, f * 2.3, seed + 1) - .5) * .7 + (noise3(P, f * 5.1, seed + 2) - .5) * .35  # -1..1
SOFT.update(wksea=.22, wkweed=.45, herring=.4, wksand=.35, wkcloth=.35, bellname=.3, slateface=.6, bellwater=1.)
TEX = 1.6  # metres of wood or crust in one picture
SEA = ('wksea', 'herring')
class W(Kit):
    """Kit with a colour of its own for every point: hue = colour of the next parts, tone = one colour per point for the next part only.
    spot = (part of the picture sealife, metres of the model that it covers); without a spot things of that material get plain white."""
    def __init__(s, seed=1): super().__init__(seed); s.vc = []; s.hue = (1, 1, 1); s.tone = None; s.spot = None; s.q = np.random.default_rng(seed)
    def raw(s, verts, faces, mat, var=1.0, uvs=None, M=None, smooth=True, jitter=0.0, grain=None):
        f0 = len(s.f); super().raw(verts, faces, mat, var, uvs, M, smooth, jitter, grain); s.vc += list(s.tone) if s.tone is not None else [s.hue] * len(verts); s.tone = None; assert len(s.vc) == len(s.v)
        if len(s.f) == f0: return
        n = [len(f) for f in s.uv[f0:]]; u = np.array([c for f in s.uv[f0:] for c in f], float); lo, hi = u.min(0), u.max(0); sp = hi - lo
        if mat in SEA:
            a = REG[s.spot[0] if s.spot else 'plain']; b = A([a[0] + 3, a[1] + 3]) / 1024; w = A([a[2] - a[0] - 6, a[3] - a[1] - 6]) / 1024
            if not s.spot: u[:] = b + w / 2
            elif not s.spot[1]: u = b + np.clip(u, 0, 1) * w
            else: k = 2 / s.spot[1] * A([1, w[0] / w[1]]); k = k * min(1, 1 / max(1e-6, (sp * k).max())); u = b + ((u - lo) * k + s.q.random(2) * np.maximum(0, 1 - sp * k)) * w
        elif (sp <= 1.0001).all() and ((lo < 0) | (hi > 1)).any(): u = np.clip(u - lo + s.q.random(2) * np.maximum(0, 1 - sp), 0, 1)
        i = 0
        for k, m in enumerate(n): s.uv[f0 + k] = [tuple(q) for q in u[i:i + m]]; i += m
    def skin(s, P, mat, uv=None, tube=False, flip=False, tone=None, var=1., caps='', size=TEX, M=None, smooth=True, capvar=.8):
        """Surface over rows of points P[row][column]. tube = the columns go round (first point = last point), and it finds its own outside. caps: a and b close the ends."""
        P = np.asarray(P, float); m, n = P.shape[:2]
        if tube: a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; N = np.cross(c - a, d - b); o = (a + c) / 2 - (P[:-1, :-1].mean(1, keepdims=True) + P[1:, :-1].mean(1, keepdims=True)) / 2; flip = (N * o).sum() < 0
        F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]
        if uv is None: lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))]; o = s.q.random(2) * 3; uv = np.stack(np.broadcast_arrays(lu[:, None], lv[None, :]), -1) / size + o
        uv = np.asarray(uv, float); V = [tuple(p) for p in P.reshape(-1, 3)]; U = [tuple(q) for q in uv.reshape(-1, 2)]; C = None if tone is None else [tuple(c) for c in np.broadcast_to(np.asarray(tone, float), (m, n, 3)).reshape(-1, 3)]; keep = []
        for f in F:  # leave out quads that have shrunk to a line, and make triangles where two corners meet
            g = []; [g.append(i) for i in f if not any(math.dist(V[i], V[k]) < 1e-6 for k in g)]
            if len(g) > 2: keep.append(g[::-1] if flip else g)
        s.tone = C; s.raw(V, keep, mat, var, U, M, smooth)
        for ch in caps:
            j = 0 if ch == 'a' else m - 1; k = n - 1; q = P[j, :k]; c = q.mean(0); t = q - c; e1 = unit(t[0]); e2 = unit(np.cross(np.cross(t[0], t[k // 3]), t[0])); f = list(range(k)); f = f[::-1] if (ch == 'a') != flip else f; f = f if ch == 'a' or True else f
            s.tone = None if C is None else C[j * n:j * n + k]; s.raw([tuple(p) for p in q], [f], mat, var * capvar, [(float(p @ e1) / size, float(p @ e2) / size) for p in t], M, smooth)
    def turn(s, prof, n, mat, M=None, bumps=0, freq=9., seed=1, hue=None, size=TEX, var=1., arc=None, spin=0., tone=None, wob=0, uv=None):
        """Lathe round y with an uneven, crusted surface. prof = [(radius, height)]. arc = (from, to) for a part of the round."""
        pr = A(prof, float); a0, a1 = arc or (0, TAU); a = np.linspace(a0, a1, n + 1) + spin; d = np.gradient(pr, axis=0); N = unit(np.stack([d[:, 1], -d[:, 0]], 1)); r = pr[:, 0, None]; X = np.stack([np.cos(a) * r, np.broadcast_to(pr[:, 1, None], (len(pr), n + 1)), -np.sin(a) * r], -1)
        if bumps: b = rough(X, freq, seed) * bumps * np.minimum(1, r / .03); X = X + np.stack([np.cos(a) * N[:, :1] * b, N[:, 1:] * b, -np.sin(a) * N[:, :1] * b], -1); X[:, -1] = X[:, 0] if not arc else X[:, -1]
        if wob: X[..., 0] *= 1 + wob * np.sin(X[..., 1] * 9 + 1); X[..., 2] *= 1 - wob
        if hue is not None: s.hue = hue
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; uv = np.stack(np.broadcast_arrays(L[:, None] / size, ((a - a0 - spin) * pr[:, 0].max() / size)[None, :]), -1) if uv is None else uv
        s.skin(X, mat, uv, flip=True, M=M, var=var, tone=tone)
    def line(s, pts, r, mat, n=6, M=None, bumps=0, freq=12., seed=1, var=1., caps='ab', size=TEX, tone=None, flat=1., up=None):
        """Round bar or rope along points; r = one thickness or one per point; flat = how flat, across `up`."""
        P = A(pts, float); m = len(P); r = np.broadcast_to(A(r, float), (m,)); T_ = unit(np.gradient(P, axis=0)); u = A(up if up is not None else ((0, 1, 0) if abs(T_[0][1]) < .9 else (1, 0, 0)), float); S = []
        for t in T_: u = unit(u - t * (u @ t)); S.append(u)
        S = A(S); B = np.cross(T_, S); a = np.linspace(0, TAU, n + 1); X = P[:, None] + (S[:, None] * np.cos(a)[None, :, None] * flat + B[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]
        if bumps: X = X + unit(X - P[:, None]) * (rough(X, freq, seed) * bumps)[..., None]; X[:, -1] = X[:, 0]
        s.skin(X, mat, None, tube=True, M=M, var=var, caps=caps, size=size, tone=tone)
    def tree(s): return BVHTree.FromPolygons([tuple(p) for p in s.v], s.f, all_triangles=False)
    def ball2(s, c, r, mat, n=7, m=5, bumps=0, freq=10, seed=1, size=TEX, var=1., M=None, tone=None):
        """Uneven lump: c = middle, r = three radii."""
        t = np.linspace(0, PI, m + 1)[:, None]; a = np.linspace(0, TAU, n + 1)[None, :]; D = np.stack([np.sin(t) * np.cos(a), np.cos(t) * np.ones_like(a), np.sin(t) * np.sin(a)], -1); X = D * A(r, float); X = X * (1 + rough(X + A(c), freq, seed) * bumps)[..., None]; X[:, -1] = X[:, 0]; s.skin(X + A(c, float), mat, None, tube=True, var=var, size=size, M=M, tone=tone)

def timber(K, pts, w, h, up, mat='wkwood', ring='beam', gnaw=(1, 1), wob=.13, edge=.24, var=None, taper=None, size=TEX, M=None):
    """Old timber along pts. w = width, h = height along `up` (one vector, or one per point). gnaw per end: 0 = runs on out of sight, .3 = sawn, 1 = eaten to a stump, 2 = splintered.
    ring: beam (rounded edges all round), open (no underside), plank (thin, soft edges)."""
    P = A(pts, float); n = len(P) - 1; q = K.q; T_ = unit(np.gradient(P, axis=0)); U = np.broadcast_to(A(up, float), P.shape); S = unit(np.cross(T_, U)); U = np.cross(S, T_); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); seg = L / n; tp = np.ones(n + 1) if taper is None else np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(taper)), taper)
    rows = [(float(j), 1., 0.) for j in range(n + 1)]; d = min(.42, .16 / seg)
    if gnaw[0]: g = gnaw[0]; rows[0:1] = [(0., max(.35, 1 - .42 * g) if g > .5 else .93, .06 * g), (d if g > .5 else d * .3, .97, .015)]
    if gnaw[1]: g = gnaw[1]; rows[-1:] = [(n - (d if g > .5 else d * .3), .97, .015), (float(n), max(.35, 1 - .42 * g) if g > .5 else .93, .06 * g)]
    R = {'beam': [(1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (1, -1, 1)], 'open': [(1, -1, 2), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 2)], 'plank': [(1, 0, 3), (1, 1, 1), (-1, 1, 1), (-1, 0, 3), (-1, -1, 1), (1, -1, 1)]}[ring]; closed = ring != 'open'
    k = max(1, round(size / seg)); j0 = q.integers(0, 2 * k); tri = lambda x: abs((x % 2) - 1); X, UV = [], []; e0 = edge * min(w, h); per = np.r_[0, np.cumsum([.6 * (w if a[1] == b[1] and a[2] == b[2] == 1 else h if a[0] == b[0] else e0) + .4 * e0 for a, b in zip(R, R[1:] + R[:1])])] / size; v0 = q.random() * max(0, 1 - per[-1])
    for t, sc, jag in rows:
        i = min(n - 1, int(t)); f = t - i; at = lambda Q: Q[i] * (1 - f) + Q[i + 1] * f; p, tt, ss_, uu = at(P), unit(at(T_)), unit(at(S)), unit(at(U)); a, b = w * at(tp) * sc / 2, h * at(tp) * sc / 2; row = []; ds, du = q.normal(0, wob * .16, 2) * min(w, h) * (sc if t in (0, n) else 1)
        for sx, sy, kind in R:
            e = e0 * sc * (.55 + 1.1 * q.random()); x, y = {0: (sx * a, sy * (b - e)), 1: (sx * (a - e), sy * b), 2: (sx * a, sy * b), 3: (sx * a, 0)}[kind]; dent = 1 - abs(q.normal(0, wob * .35)); jt = (q.random() - .5) * 2 * jag * (1.6 if jag > .1 else 1)
            row.append(p + ss_ * (x * dent + ds) + uu * (y * dent + du) + tt * jt)
        X.append(row + row[:1] if closed else row); u = tri((t + j0) / k); UV.append([(u, v0 + z) for z in per[:len(row) + (1 if closed else 0)]])
    var = var or K.r.uniform(.78, 1.10); caps = ('a' if gnaw[0] else '') + ('b' if gnaw[1] else '')
    X = A(X)
    if closed: K.skin(X, mat, UV, tube=True, var=var, caps=caps, M=M, size=size)
    else:  # an open gutter: look which side the top faces
        N = np.cross(X[1, 3] - X[1, 2], X[2, 2] - X[1, 2]); K.skin(X, mat, UV, flip=(N @ U[1]) < 0, var=var, M=M, size=size)
        for ch in caps: j = 0 if ch == 'a' else -1; c = X[j]; N2 = np.cross(c[2] - c[0], c[4] - c[0]); f = [0, 1, 2, 3, 4, 5]; f = f if (N2 @ T_[j]) * (1 if ch == 'b' else -1) > 0 else f[::-1]; K.raw([tuple(p) for p in c], [f], mat, var * .8, [(.1 + .1 * i, .3 + .1 * (i % 3)) for i in range(6)], M)
def lineup(a, b, n, bow=0, dirn=(0, 1, 0), sway=0): a, b = A(a, float), A(b, float); t = np.linspace(0, 1, n + 1)[:, None]; return a + (b - a) * t + A(dirn, float) * bow * 4 * t * (1 - t) + (A((1, 0, 0)) * sway * np.sin(t * PI * 1.5))

# ---------- growth ----------
def frame(n, spin=0.):
    """Two directions square to n."""
    n = unit(A(n, float)); a = unit(np.cross(n, (0, 0, 1) if abs(n[2]) < .8 else (1, 0, 0))); b = np.cross(n, a); return a * math.cos(spin) + b * math.sin(spin), b * math.cos(spin) - a * math.sin(spin), n
_a6 = [i / 6 * TAU for i in range(6)]
MUSSEL_F = [[0, 1 + i, 1 + (i + 1) % 6] for i in range(6)] + [[1 + i, 7 + i, 7 + (i + 1) % 6, 1 + (i + 1) % 6] for i in range(6)] + [[13, 7 + (i + 1) % 6, 7 + i] for i in range(6)]
def shell(K, p, d, L=.055, spin=0., pale=0.):
    """Mussel with its pointed end at p, growing in direction d."""
    a, b, n = frame(d, spin); p = A(p, float); q = K.q; V = [p]; k = .8 + .5 * q.random(); br = q.random() ** 2; body = A((.030, .034, .055)) * k + A((.055, .035, .012)) * br; C = [A((.24, .21, .24)) * k]
    for t, hw, th, cx in ((.30, .20, .15, .03), (.74, .25, .155, -.02)):
        for w in _a6: V.append(p + (a * (cx + hw * math.cos(w)) + b * th * math.sin(w) + n * t) * L); C.append(body * (1.5 if t < .5 else 1.) + pale * .2)
    V.append(p + (n - a * .07) * L); C.append(body * .8 + A((.05, .045, .04))); K.tone = [tuple(np.clip(c, 0, 1)) for c in C]; K.raw([tuple(v) for v in V], [f[::-1] for f in MUSSEL_F], 'wksea', 1.)
def barnacle(K, p, n, r=.012):
    a, b, n = frame(n, K.q.random() * 6); p = A(p, float); k = .75 + .35 * K.q.random(); V = [p - n * r * .3 + (a * math.cos(w) + b * math.sin(w)) * r * (1 + .12 * (i % 2)) for i, w in enumerate(_a6)] + [p + n * r * .75 + (a * math.cos(w) + b * math.sin(w)) * r * .46 for w in _a6] + [p + n * r * .3]
    K.tone = [tuple(A((.52, .49, .42)) * k)] * 6 + [tuple(A((.74, .71, .64)) * k)] * 6 + [(.05, .045, .04)]; K.raw([tuple(v) for v in V], [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6 + i, 6 + (i + 1) % 6, 12] for i in range(6)], 'wksea', 1.)
def anemone(K, p, n, h=.10, hue=(.80, .72, .60), k=9):
    """Plumose anemone, the white or orange one of the North Sea wrecks: a stout foot with a frilly crown."""
    a, b, n = frame(n, K.q.random() * 6); p = A(p, float); lean = (a * (K.q.random() - .5) + b * (K.q.random() - .5)) * .5; hue = A(hue); ang = np.linspace(0, TAU, 7); rows = [(.0, .34, .55), (.22, .24, .7), (.62, .20, .85), (.86, .27, 1)]; X = [[p + n * (t * h - .012) + lean * h * t * t + (a * math.cos(w) + b * math.sin(w)) * r * h for w in ang] for t, r, _ in rows]; K.skin(X, 'wksea', tube=True, tone=[[hue * c] * 7 for _, _, c in rows])
    top = p + n * h * .86 + lean * h * .74
    for s, (r, y, c) in enumerate(((.50, -.02, .92), (.36, .13, 1.08))):
        m = k * 2; w0 = s * .4; V = [top + n * h * (y + .10)] + [top + n * h * (y + (-.07 if i % 2 == 0 else .03) + .05 * K.q.random()) + (a * math.cos(i / m * TAU + w0) + b * math.sin(i / m * TAU + w0)) * h * r * (1 if i % 2 == 0 else .62) for i in range(m)]; col = [tuple(np.clip(hue * c * .8, 0, 1))] + [tuple(np.clip(hue * c * (1.15 if i % 2 == 0 else .72), 0, 1)) for i in range(m)]
        K.tone = col; K.raw([tuple(v) for v in V], [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)], 'wksea', 1.)
        if s == 0: K.tone = [tuple(A(c_) * .55) for c_ in col]; K.raw([tuple(v) for v in V], [[0, 1 + (i + 1) % m, 1 + i] for i in range(m)], 'wksea', 1.)
def fingers(K, p, n, h=.11, hue=(.78, .62, .46), k=4):
    """Dead man's fingers and sponges: a few lobes on one foot."""
    a, b, n = frame(n, K.q.random() * 6); p = A(p, float); hue = A(hue)
    for i in range(k): w = i / k * TAU + K.q.random(); d = unit(n + (a * math.cos(w) + b * math.sin(w)) * (.25 + .55 * K.q.random())); L = h * K.q.uniform(.6, 1.1); K.line([p - d * .02, p + d * L * .5, p + d * L * .85, p + d * L], [L * .20, L * .19, L * .15, L * .05], 'wksea', 5, caps='', tone=[[hue * .6] * 6, [hue * .85] * 6, [hue] * 6, [hue * 1.1] * 6])
def tuft(K, p, n, h=.16, k=8, hue=(.24, .22, .09), w=.006, spread=.8):
    """Weed: thin blades that taper to a point. Picture coordinate v = height in metres, so that the game can wave it."""
    a, b, n = frame(n, K.q.random() * 6); p = A(p, float); hue = A(hue)
    for i in range(k):
        t = K.q.random() * TAU; o = a * math.cos(t) + b * math.sin(t); s = np.cross(n, o); L = h * K.q.uniform(.55, 1.15); bend = spread * K.q.uniform(.3, 1.1); X = []; C = []; U = []; c = hue * K.q.uniform(.7, 1.3)
        for f, wd in ((0, .8), (.4, 1), (.75, .75), (1, .08)): m = p + o * .01 + n * L * f * (1 - .22 * bend * f) + o * L * bend * f * f * .8 + s * L * .12 * math.sin(f * 4 + t); X.append([m - s * w * wd, m + s * w * wd]); C.append([c * (.55 + .6 * f)] * 2); U.append([(0, f * L), (1, f * L)])
        K.skin(X, 'wkweed', U, tone=C)
def cast(tr, p, d, far=3.): h = tr.ray_cast(Vector(p), Vector(d), far); return None if h[0] is None else (A(h[0]), A(h[1]) if h[1].dot(Vector(d)) < 0 else -A(h[1]))
def patch(K, tr, p, n, R, k, fn, stretch=(1, 1), reach=.45):
    """Spreads k things over the surface round p: fn(place, direction of the surface, 0..1 from the middle)."""
    a, b, n = frame(n); done_ = 0
    for i in range(k * 3):
        if done_ >= k: break
        t = K.q.random() * TAU; r = math.sqrt(K.q.random()); o = A(p) + (a * math.cos(t) * stretch[0] + b * math.sin(t) * stretch[1]) * r * R; h = cast(tr, o + n * reach * .6, -n, reach)
        if h: fn(h[0], h[1], r); done_ += 1
def mussels_on(K, tr, p, n, R=.18, k=12, L=.055):
    def f(q, m, r): d = unit(m * (.75 + .5 * K.q.random()) + (K.q.random(3) - .5) * 1.6); shell(K, q - m * .008, d, L * K.q.uniform(.65, 1.2), K.q.random() * 6)
    patch(K, tr, p, n, R, k, f)
def barnacles_on(K, tr, p, n, R=.2, k=14, r=.011): patch(K, tr, p, n, R, k, lambda q, m, _: barnacle(K, q, m, r * K.q.uniform(.6, 1.5)))

# ---------- colours ----------
def seawood(seed=1, algae=.75, silt=.5, low=0., pale=1.):
    """Colour of wood that lay in the sea for 370 years: green-brown film on top, sand in the lee, dark where it was gnawed last."""
    def f(P, N):
        a, b, c = noise3(P, .8, seed), noise3(P, 3.3, seed + 1), noise3(P, 11, seed + 2); up = np.clip(N[:, 1], 0, 1); C = mix((.62, .56, .50), (1.02, .98, .92), st(a * .6 + b * .4, .25, .75)) * pale; C = mix(C, C * (.62, .60, .60), st(b + .4 * c, .75, 1.1)); C = mix(C, C * (.66, .84, .42) * 1.05, algae * st(up * .55 + b * .55 + a * .25, .55, 1.0)); C = mix(C, (1.05, .98, .82), silt * st(up * .7 + c * .5 - .35 * np.clip(P[:, 1] - low, 0, 2), .72, 1.15) * .6); return C
    return f
def seairon(seed=1, algae=.5):
    def f(P, N): a, b = noise3(P, 2.2, seed), noise3(P, 9, seed + 1); up = np.clip(N[:, 1], 0, 1); C = mix((.62, .60, .60), (1.05, 1., .95), st(a * .6 + b * .4, .25, .75)); return mix(C, C * (.72, .92, .55), algae * st(up * .6 + a * .6, .6, 1.1))
    return f
def seastuff(seed=1, algae=.4, f1=6.):
    def f(P, N): a, b = noise3(P, f1, seed), noise3(P, f1 * 4, seed + 1); up = np.clip(N[:, 1], 0, 1); C = mix((.70, .69, .67), (1.04, 1.02, 1.), st(a * .6 + b * .4, .22, .78)); return mix(C, C * (.74, .88, .55), algae * st(up * .55 + a * .7, .62, 1.1))
    return f
CACHE = None
def done(K, name, paint=None, ground=0., dist=.9, angle=55, samples=48, sand=(.05, .42), parent=None, tris=None):
    """Bakes the shade, keeps one colour per point, lays the stains on (paint = {material: f(points, directions)}) and lets everything fade into the sand at y = 0."""
    o = K.build(name, dist=dist, ground=None if ground is None else ground - .02, samples=samples, angle=angle, floor=.14, power=1.0); me = o.data; nl, nv = len(me.loops), len(me.vertices); li = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', li); at = me.color_attributes['Col']; c = np.empty(nl * 4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); cnt = np.maximum(1, np.bincount(li, minlength=nv)); v = np.stack([np.bincount(li, c[:, i], nv) / cnt for i in range(3)], 1)
    P, N = np.empty(nv * 3, np.float32), np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', P); me.vertices.foreach_get('normal', N); g = lambda q: np.stack([q[0::3], q[2::3], -q[1::3]], 1); P, N = g(P), g(N); mi = np.zeros(nv, int); mi[li] = np.repeat(A(K.m), [len(f) for f in K.f]); mats = np.array(K.mats)[mi] if len(K.mats) else []
    if ground is not None: k = st(P[:, 1] - ground, -.02, .10); v = np.where((P[:, 1] < ground)[:, None], np.maximum(v, .50), v); v = v * (.35 + .65 * k)[:, None] + (.65 - .65 * k)[:, None] * .55
    v = v * np.array(K.vc, np.float32)
    for m, f in (paint or {}).items():
        w = mats == m
        if w.any(): v[w] *= f(P[w], N[w])
    if ground is not None and sand: w = ~np.isin(mats, ['wksea', 'wkweed', 'herring', 'wksand', 'bellwater']); v[w] = mix(v[w], (.50, .43, .33), ((1 - st(P[:, 1] - ground, -.01, sand[0] * 2)) * sand[1])[w])
    c[:, :3] = np.clip(v[li], 0, 1); at.data.foreach_set('color', c.reshape(-1)); uv = np.empty(nl * 2, np.float32); d = me.uv_layers[0].data; d.foreach_get('uv', uv); uv[1::2] = 1 - uv[1::2]; d.foreach_set('uv', uv); me.update(); o['tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
    if parent: o.parent = parent
    else: OUT.append(o)
    if CACHE and not parent: bpy.data.libraries.write(f'{CACHE}/{o.name}.blend', {o})
    return o

def settle(parts, steps=140, walls=(), floor=0., friction=.8):
    """Lets loose things fall in a heap. parts = [(points, Matrix, kilos)], walls = [(size, Matrix)]. Gives their matrices when they lie still."""
    sc = bpy.context.scene; sc.gravity = (0, -9.81, 0); sc.frame_set(1)
    if not sc.rigidbody_world: bpy.ops.rigidbody.world_add()
    rw = sc.rigidbody_world; rw.substeps_per_frame = 12; rw.solver_iterations = 24; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = steps; made = []
    def body(pts, M, kind, kg, shape):
        b = bmesh.new(); [b.verts.new(p) for p in pts]; bmesh.ops.convex_hull(b, input=b.verts); [b.verts.remove(v) for v in list(b.verts) if not v.link_faces]; me = bpy.data.meshes.new('sim'); b.to_mesh(me); b.free(); o = bpy.data.objects.new('sim', me); bpy.context.collection.objects.link(o); o.matrix_world = M; [q.select_set(False) for q in bpy.context.view_layer.objects if q]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = kg; r.friction = friction; r.restitution = 0; r.use_margin = True; r.collision_margin = .001; r.linear_damping = .1; r.angular_damping = .3; made.append(o); return o
    cube = lambda w, h, d: [(x * w / 2, y * h / 2, z * d / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; body(cube(30, 1, 30), T(0, floor - .5, 0), 'PASSIVE', 1, 'BOX')
    for s, M in walls: body(cube(*s), M, 'PASSIVE', 1, 'CONVEX_HULL')
    obs = [body(p, M, 'ACTIVE', kg, 'CONVEX_HULL') for p, M, kg in parts]
    for f in range(1, steps + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); out = [o.evaluated_get(dg).matrix_world.copy() for o in obs]
    for o in made: bpy.data.objects.remove(o)
    sc.frame_set(1); return out

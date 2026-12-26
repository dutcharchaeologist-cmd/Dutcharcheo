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
def fold(du, start=0.):
    """Steps along a picture that turn back at its edges, so that long things keep their picture coordinates between 0 and 1."""
    u, d = [float(np.clip(start, 0, 1))], 1
    for x in du:
        x = min(x, .98)
        if not 0 <= u[-1] + d * x <= 1: d = -d
        if not 0 <= u[-1] + d * x <= 1: u[-1] = min(max(u[-1], x), 1 - x) if x <= .5 else u[-1]
        u.append(min(1, max(0, u[-1] + d * x)))
    return A(u)
class W(Kit):
    """Kit with a colour of its own for every point: hue = colour of the next parts, tone = one colour per point for the next part only.
    spot = (part of the picture sealife, metres of the model that it covers); without a spot things of that material get plain white."""
    def __init__(s, seed=1): super().__init__(seed); s.vc = []; s.hue = (1, 1, 1); s.tone = None; s.spot = None; s.hold = (); s.live = False; s.lf = []; s.pins = []; s.q = np.random.default_rng(seed)
    def raw(s, verts, faces, mat, var=1.0, uvs=None, M=None, smooth=True, jitter=0.0, grain=None):
        f0 = len(s.f); super().raw(verts, faces, mat, var, uvs, M, smooth, jitter, grain); s.vc += list(s.tone) if s.tone is not None else [s.hue] * len(verts); s.tone = None; assert len(s.vc) == len(s.v)
        if len(s.f) == f0: return
        s.lf += [s.live] * (len(s.f) - f0); n = [len(f) for f in s.uv[f0:]]; u = np.array([c for f in s.uv[f0:] for c in f], float); lo, hi = u.min(0), u.max(0); sp = hi - lo
        if mat in SEA:
            a = REG[s.spot[0] if s.spot else 'plain']; b = A([a[0] + 3, a[1] + 3]) / 1024; w = A([a[2] - a[0] - 6, a[3] - a[1] - 6]) / 1024
            if not s.spot: u[:] = b + w / 2
            elif not s.spot[1]: u = b + np.clip(u, 0, 1) * w
            else: k = 2 / s.spot[1] * A([1, w[0] / w[1]]); k = k * min(1, 1 / max(1e-6, (sp * k).max())); u = b + ((u - lo) * k + s.q.random(2) * np.maximum(0, 1 - sp * k)) * w
        elif mat not in ('wkweed', 'wkcloth') and ((lo < 0) | (hi > 1)).any(): z = 1 / max(1, sp.max()); u = np.clip((u - lo) * z + s.q.random(2) * np.maximum(0, 1 - sp * z), 0, 1)
        i = 0
        for k, m in enumerate(n): s.uv[f0 + k] = [tuple(q) for q in u[i:i + m]]; i += m
    def skin(s, P, mat, uv=None, tube=False, flip=False, solid=False, tone=None, var=1., caps='', size=TEX, M=None, smooth=True, capvar=.8, own=False):
        """Surface over rows of points P[row][column]. tube = the columns go round (first point = last point); tube and solid find their own outside. caps: a and b close the ends.
        Round things get their picture mirrored left and right, so that they have no seam and need fewer points (not when they bring their own picture coordinates, unless own = one per column without the last)."""
        P = np.asarray(P, float); m, n = P.shape[:2]
        if tube or solid: a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; flip = (np.cross(c - a, d - b) * ((a + c) / 2 - P[:, :-1].mean((0, 1)) if solid else (a + c) / 2 - (P[:-1, :-1].mean(1, keepdims=True) + P[1:, :-1].mean(1, keepdims=True)) / 2)).sum() < 0
        wrap = own or (uv is None and n > 3 and np.abs(P[:, 0] - P[:, -1]).max() < 1e-6)
        if uv is None:
            lu = fold(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1) / size, s.q.random()); lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))] / size; lv = np.minimum(lv, lv[-1] - lv)[:-1] if wrap else lv; uv = np.stack(np.broadcast_arrays(lu[:, None], lv[None, :]), -1)
        if wrap: P = P[:, :-1]; tone = None if tone is None else np.broadcast_to(np.asarray(tone, float), (m, n, 3))[:, :-1]; F = [[j * (n - 1) + i, j * (n - 1) + (i + 1) % (n - 1), (j + 1) * (n - 1) + (i + 1) % (n - 1), (j + 1) * (n - 1) + i] for j in range(m - 1) for i in range(n - 1)]; w = n - 1
        else: F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]; w = n
        uv = np.asarray(uv, float); V = [tuple(p) for p in P.reshape(-1, 3)]; U = [tuple(q) for q in uv.reshape(-1, 2)]; C = None if tone is None else [tuple(c) for c in np.broadcast_to(np.asarray(tone, float), (m, w, 3)).reshape(-1, 3)]; keep = []
        for f in F:  # leave out quads that have shrunk to a line, and make triangles where two corners meet
            g = []; [g.append(i) for i in f if not any(i == k or math.dist(V[i], V[k]) < 1e-6 for k in g)]
            if len(g) > 2: keep.append(g[::-1] if flip else g)
        k = n - 1
        if wrap:  # the ends use the points of the last ring
            for ch in caps: j = 0 if ch == 'a' else m - 1; f = [j * w + i for i in range(k)]; keep.append(f[::-1] if (ch == 'a') != flip else f)
        g = np.diff(uv.reshape(m, w, 2)[:, 0, 0]); s.pins += [len(s.v) + j * w + i for j in range(1, m - 1) if g[j - 1] * g[j] < 0 for i in range(w)]  # where the picture turns back, the points have to stay
        s.tone = C; s.raw(V, keep, mat, var, U, M, smooth)
        for ch in () if wrap else caps:
            j = 0 if ch == 'a' else m - 1; q = P[j, :k]; c = q.mean(0); t = q - c; e1 = unit(t[0]); e2 = unit(np.cross(np.cross(t[0], t[k // 3]), t[0])); f = list(range(k)); f = f[::-1] if (ch == 'a') != flip else f
            s.tone = None if C is None else C[j * n:j * n + k]; s.raw([tuple(p) for p in q], [f], mat, var * capvar, [(float(p @ e1) / size, float(p @ e2) / size) for p in t], M, smooth)
    def turn(s, prof, n, mat, M=None, bumps=0, freq=9., seed=1, hue=None, size=TEX, var=1., spin=0., tone=None, flat=False, inside=False, dent=None, pin=False, flip=None):
        """Lathe round y with an uneven, crusted surface. prof = [(radius, height)]. flat = picture laid on from above (plates, discs). tone = colour, or f(points) -> colours. dent(points) -> points."""
        v0 = len(s.v); pr = A(prof, float); a = np.linspace(0, TAU, n + 1) + spin; d = np.gradient(pr, axis=0); N = unit(np.stack([d[:, 1], -d[:, 0]], 1)); r = pr[:, 0, None]; X = np.stack([np.cos(a) * r, np.broadcast_to(pr[:, 1, None], (len(pr), n + 1)), -np.sin(a) * r], -1)
        if bumps: b = rough(X, freq, seed) * bumps * np.minimum(1, r / .03); X = X + np.stack([np.cos(a) * N[:, :1] * b, N[:, 1:] * b, -np.sin(a) * N[:, :1] * b], -1)
        if dent: X = dent(X)
        X[:, -1] = X[:, 0]
        if hue is not None: s.hue = tuple(hue)
        L = np.linalg.norm(np.diff(pr, axis=0), axis=1) / size; uv = X[..., (0, 2)] / size if flat else np.stack(np.broadcast_arrays((np.r_[0, np.cumsum(L)] if mat in SEA else fold(L, s.q.random()))[:, None], (np.minimum(a - spin, TAU - a + spin) * pr[:, 0].max() / size)[None, :]), -1)
        c = X.mean((0, 1)); q0, q1, q2, q3 = X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]; vol = (np.cross(q2 - q0, q3 - q1) * ((q0 + q2) / 2 - c)).sum(); s.skin(X, mat, uv[:, :-1], own=True, flip=(vol < 0) != inside if flip is None else flip, M=M, var=var, tone=tone(X) if callable(tone) else tone); s.pins += list(range(v0, len(s.v))) if pin else []; return X
    def rope(s, pts, r, M=None, hue=(.62, .55, .42), n=6, caps='', up=None, tight=2.3):
        """Laid rope: every piece shows a whole number of turns of the strands, so that the pattern runs on."""
        P = A(pts, float); T_ = unit(np.gradient(P, axis=0)); u = A(up if up is not None else ((0, 1, 0) if abs(T_[0][1]) < .9 else (1, 0, 0)), float); a = np.linspace(0, TAU, n + 1); X = []
        for p, t in zip(P, T_): u = unit(u - t * (u @ t)); b = np.cross(t, u); X.append([p + (u * math.cos(w) + b * math.sin(w)) * r for w in a])
        X = A(X); s.hue = tuple(hue); s.spot = ('rope', 0); V, F, U = [], [], []; c = X[0, :-1].mean(0); sg = np.cross(X[0, 1] - X[0, 0], X[1, 0] - X[0, 0]) @ (X[0, 0] - c) > 0
        at = 2
        for j in range(len(P) - 1):
            k = min(15, max(1, round(math.dist(P[j], P[j + 1]) / (r * tight)))) / 16
            if at + k > 1: at = 0; V += [tuple(x) for x in X[j]]; U += [(0, i / n) for i in range(n + 1)]
            at += k; o = len(V) - n - 1; V += [tuple(x) for x in X[j + 1]]; U += [(at, i / n) for i in range(n + 1)]; F += [[o + i, o + i + 1, o + n + 2 + i, o + n + 1 + i][::1 if sg else -1] for i in range(n)]
        s.raw(V, F, 'wksea', 1., U, M)
        for ch in caps: j = 0 if ch == 'a' else -1; f = list(range(n)); s.raw([tuple(x) for x in X[j, :-1]], [f if (ch == 'a') != sg else f[::-1]], 'wksea', .7, [(.02 + .02 * (i % 3), i / n) for i in range(n)], M)
        s.spot = None; s.hue = (1, 1, 1)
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
    """Old timber along pts. w = width, h = height along `up` (one vector, or one per point). gnaw per end: 0 = runs on out of sight, .3 = sawn, 1 = eaten away, 2 = splintered.
    ring: beam (rounded edges all round), open (no underside), plank (thin, soft edges)."""
    P = A(pts, float); n = len(P) - 1; q = K.q; T_ = unit(np.gradient(P, axis=0)); U = np.broadcast_to(A(up, float), P.shape); S = unit(np.cross(T_, U)); U = np.cross(S, T_); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); seg = L / n; tp = np.ones(n + 1) if taper is None else np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(taper)), taper)
    rows = [(float(j), 0, 0) for j in range(n + 1)]; plank = ring == 'plank'  # row = place along the points, which end it belongs to, how far the worm has come there
    for e in (0, 1):
        g = gnaw[e]
        if g: d = min(.45, (.05 if g < .5 else q.uniform(.10, .24)) / seg); j = 0 if e == 0 else len(rows) - 1; rows[j:j + 1] = [(0., -1, g), (d, -1, g * .22)] if e == 0 else [(n - d, 1, g * .22), (float(n), 1, g)]
    R = {'beam': [(1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (1, -1, 1)], 'open': [(1, -1, 2), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 2)], 'plank': [(1, 0, 3), (1, 1, 1), (-1, 1, 1), (-1, 0, 3), (-1, -1, 1), (1, -1, 1)]}[ring]; closed = ring != 'open'
    X, UV = [], []; e0 = edge * min(w, h); per = np.r_[0, np.cumsum([.6 * (w if a[1] == b[1] and a[2] == b[2] == 1 else h if a[0] == b[0] else e0) + .4 * e0 for a, b in zip(R, R[1:] + R[:1])])] / size; per = np.minimum(per, per[-1] - per + (per[1] - per[0]) * .5) if closed else per; v0 = q.random() * max(0, 1 - per.max()); us = fold(np.diff([r[0] for r in rows]) * seg / size, q.random()); th = np.array([math.atan2(sy * (.5 if kd == 3 else 1), sx) for sx, sy, kd in R]); slant = {-1: q.random() * TAU, 1: q.random() * TAU}
    for (t, end, g), u_ in zip(rows, us):
        i = min(n - 1, int(t)); f = t - i; at = lambda Q: Q[i] * (1 - f) + Q[i + 1] * f; p, tt, ss_, uu = at(P), unit(at(T_)), unit(at(S)), unit(at(U)); a, b = w * at(tp) / 2, h * at(tp) / 2; row = []; ds, du = q.normal(0, wob * .16, 2) * min(w, h)
        for k, (sx, sy, kind) in enumerate(R):
            e = e0 * (.55 + 1.1 * q.random()); x, y = {0: (sx * a, sy * (b - e)), 1: (sx * (a - e), sy * b), 2: (sx * a, sy * b), 3: (sx * a, 0)}[kind]; dent = 1 - abs(q.normal(0, wob * .35)); jt = 0
            if end:  # one side is eaten further than the other, so that no end is a neat point
                side = .5 + .5 * math.cos(th[k] - slant[end]); eat = min(1.3, g) * (.16 + .42 * side * q.uniform(.6, 1.3)) if g > .5 else g * .25; dent *= 1 - min(.72, eat) * (.55 if plank and kind == 3 else 1); jt = -end * (.55 * side + .45 * q.random()) * (.30 if g > 1.25 and plank else .17 if g > .5 else .02) * g * (0 if abs(t - round(t)) > 1e-6 else 1) * min(1, seg / .3)
            row.append(p + ss_ * (x * dent + ds) + uu * (y * (dent if kind != 2 or sy > 0 else 1) + du) + tt * jt)
        X.append(row + row[:1] if closed else row); UV.append([(u_, v0 + z) for z in per[:len(row)]])
    var = var or K.r.uniform(.78, 1.10); caps = ('a' if gnaw[0] else '') + ('b' if gnaw[1] else ''); X = A(X)
    if closed: K.skin(X, mat, UV, tube=True, own=True, var=var, caps=caps, M=M, size=size)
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
def shell(K, p, d, L=.055, spin=0., fine=False):
    """Mussel with its pointed end at p, growing in direction d. fine = rounder, for close by."""
    m = 6 if fine else 4; a, b, n = frame(d, spin); p = A(p, float); q = K.q; V = [p]; k = .8 + .5 * q.random(); br = q.random() ** 2; body = A((.040, .037, .040)) * k + A((.060, .038, .014)) * br; C = [A((.24, .22, .23)) * k]
    for t, hw, th, cx in ((.30, .20, .15, .03), (.74, .25, .155, -.02)):
        for i in range(m): w = i / m * TAU; V.append(p + (a * (cx + hw * math.cos(w)) + b * th * math.sin(w) + n * t) * L); C.append(body * (1.7 if t < .5 else 1.))
    V.append(p + (n - a * .07) * L); C.append(body * .8 + A((.05, .045, .04))); K.tone = [tuple(np.clip(c, 0, 1)) for c in C]; F = [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)] + [[1 + i, 1 + m + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m] for i in range(m)] + [[1 + 2 * m, 1 + m + (i + 1) % m, 1 + m + i] for i in range(m)]; K.raw([tuple(v) for v in V], [f[::-1] for f in F], 'wksea', 1.)
def barnacle(K, p, n, r=.012):
    a, b, n = frame(n, K.q.random() * 6); p = A(p, float); k = .66 + .34 * K.q.random(); w5 = [i / 5 * TAU for i in range(5)]; V = [p - n * r * .3 + (a * math.cos(w) + b * math.sin(w)) * r * (.9 + .25 * K.q.random()) for w in w5] + [p + n * r * .72 + (a * math.cos(w + .3) + b * math.sin(w + .3)) * r * .46 for w in w5] + [p + n * r * .25]
    K.tone = [tuple(A((.44, .41, .35)) * k)] * 5 + [tuple(A((.70, .67, .60)) * k)] * 5 + [(.05, .045, .04)]; K.raw([tuple(v) for v in V], [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)] + [[5 + i, 5 + (i + 1) % 5, 10] for i in range(5)], 'wksea', 1.)
def anemone(K, p, n, h=.10, hue=(.62, .55, .45), k=10):
    """Plumose anemone, the white or orange one of the North Sea wrecks: a stout foot with a frilly crown."""
    a, b, n = frame(n, K.q.random() * 6); p = A(p, float); lean = (a * (K.q.random() - .5) + b * (K.q.random() - .5)) * .7; hue = A(hue); ang = np.linspace(0, TAU, 7); rows = [(.0, .36, .50), (.20, .27, .62), (.58, .25, .74), (.80, .36, .86)]; at = lambda t, r, w: p + n * (t * h - .012) + lean * h * t * t + (a * math.cos(w) + b * math.sin(w)) * r * h; K.skin([[at(t, r, w) for w in ang] for t, r, _ in rows], 'wksea', tube=True, tone=[[hue * c] * 7 for _, _, c in rows]); m = k * 2
    V = [at(.98, 0, 0)] + [at((.95 if i % 2 else .84) + .07 * K.q.random(), .40, i / m * TAU) for i in range(m)] + [at((.78 if i % 2 else .66) + .10 * K.q.random(), .62 if i % 2 else .50, (i + .5) / m * TAU) for i in range(m)]; C = [hue * .70] + [hue * (1.12 if i % 2 else .74) for i in range(m)] + [hue * (1.35 if i % 2 else 1.0) for i in range(m)]
    K.tone = [tuple(np.clip(c, 0, 1)) for c in C]; K.raw([tuple(v) for v in V], [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)] + [[1 + i, 1 + m + i, 1 + (i + 1) % m] for i in range(m)] + [[1 + (i + 1) % m, 1 + m + i, 1 + m + (i + 1) % m] for i in range(m)], 'wksea', 1.)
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
def lump(K, p, n, R, h, seed=1, sides=9, spot='bed', axis=None, el=1.):
    """Dome of mussels or other growth, its picture laid on from above. axis, el = longer in that direction."""
    a, b, n = frame(n, K.q.random() * 6); ra = rb = R
    if axis is not None: b = unit(np.cross(n, A(axis, float))); a = np.cross(b, n); ra, rb = R * el, R / el
    p = A(p, float); ang = np.linspace(0, TAU, sides + 1); wv = 1 + .20 * np.sin(ang * 2 + seed) + .13 * np.sin(ang * 3 + seed * 2); wv[-1] = wv[0]; X, U = [], []
    for s, y in ((.02, 1.), (.44, .90), (.80, .50), (1.02, -.35)): X.append([p + (a * math.cos(w) * ra + b * math.sin(w) * rb) * s * wv[i] + n * h * (y + (.18 * math.sin(w * 3 + seed) if .1 < s < .9 else 0)) for i, w in enumerate(ang)]); U.append([(.5 + math.cos(w) * s * wv[i] * ra / .34, .5 + math.sin(w) * s * wv[i] * rb / .255) for i, w in enumerate(ang)])
    X = A(X); X[:, -1] = X[:, 0]; U = A(U); o = np.maximum(0, .5 - np.abs(U - .5).max((0, 1))); U = np.clip(U + (K.q.random(2) - .5) * 2 * o, 0, 1); f = np.cross(X[1, 1] - X[1, 0], X[2, 0] - X[1, 0]) @ n > 0; K.spot = (spot, 0); K.hue = (.86,) * 3; K.skin(X, 'wksea', U[:, :-1], own=True, flip=not f); K.spot = None; K.hue = (1, 1, 1); return X
def near(tr, p, n, far=.35):
    """The spot on the surface that belongs to p, looking along -n; else simply the nearest one."""
    n = unit(A(n, float)); h = cast(tr, A(p) + n * far * .6, -n, far)
    if h: return h
    q = tr.find_nearest(Vector(p)); return (A(q[0]), A(q[1]) if q[1].dot(Vector(n)) > 0 else -A(q[1])) if q[0] is not None else (A(p), n)
def mussels_on(K, tr, p, n, R=.18, k=12, L=.06, axis=None, el=1.):
    """A clump: one or two domes with the picture of a mussel bed, and loose shells that stick out of them. axis = the way the timber runs, for a clump that stays on it."""
    p, m = near(tr, p, n); n = unit(m + unit(A(n, float)) * .6); a, b, _ = frame(n, K.q.random() * 6); ra = rb = 1.
    if axis is not None: b = unit(np.cross(n, A(axis, float))); a = np.cross(b, n); ra, rb = el, 1 / el
    D = [(p, R * .80, R * .36)]
    if k > 8:
        h = cast(tr, p + a * R * .95 * ra + n * .3, -n, .7)
        if h and abs((h[0] - p) @ n) < R * .4 and h[1] @ n > .5: D.append((h[0], R * .52, R * .24))
    for i, (c, r, y) in enumerate(D): lump(K, c, n, r, y, int(K.q.integers(1, 90)), 9 if i == 0 else 7, 'bed', axis, el)
    for i in range(max(4, round(k * .7))):
        c, r, y = D[int(K.q.random() * len(D))]; w = K.q.random() * TAU; s = K.q.uniform(.25, 1.0); o = a * math.cos(w) * ra + b * math.sin(w) * rb; q = c + o * r * s + n * y * (.95 - 1.0 * s * s)
        if tr.find_nearest(Vector(q))[3] > y * .45 + .008: continue  # beside the timber
        shell(K, q - n * .015, unit(n * (1.05 - .55 * s) + o * s + (K.q.random(3) - .5) * .9), L * K.q.uniform(.75, 1.25), K.q.random() * 6)
def barnacles_on(K, tr, p, n, R=.2, k=14, r=.011): patch(K, tr, p, n, R, k, lambda q, m, _: barnacle(K, q, m, r * K.q.uniform(.6, 1.5)))

# ---------- colours ----------
def seawood(seed=1, algae=.75, silt=.5, low=0., pale=1.):
    """Colour of wood that lay in the sea for 370 years: green-brown film on top, sand in the lee, dark where it was gnawed last."""
    def f(P, N):
        a, b, c = noise3(P, .8, seed), noise3(P, 3.3, seed + 1), noise3(P, 11, seed + 2); up = np.clip(N[:, 1], 0, 1); C = mix((.60, .58, .56), (1.06, 1.05, 1.03), st(a * .55 + b * .45, .25, .72)) * pale; C = mix(C, C * (.56, .54, .54), st(b + .4 * c, .75, 1.1)); C = mix(C, C * (.72, .86, .50) * 1.05, algae * st(up * .55 + b * .55 + a * .25, .55, 1.0)); C = mix(C, (1.05, .99, .86), silt * st(up * .7 + c * .5 - .35 * np.clip(P[:, 1] - low, 0, 2), .72, 1.15) * .6); return C * (.86 + .22 * up)[:, None]
    return f
def seairon(seed=1, algae=.5):
    def f(P, N): a, b = noise3(P, 2.2, seed), noise3(P, 9, seed + 1); up = np.clip(N[:, 1], 0, 1); C = mix((.62, .60, .60), (1.05, 1., .95), st(a * .6 + b * .4, .25, .75)); return mix(C, C * (.72, .92, .55), algae * st(up * .6 + a * .6, .6, 1.1))
    return f
def seastuff(seed=1, algae=.4, f1=6.):
    def f(P, N): a, b = noise3(P, f1, seed), noise3(P, f1 * 4, seed + 1); up = np.clip(N[:, 1], 0, 1); C = mix((.70, .69, .67), (1.04, 1.02, 1.), st(a * .6 + b * .4, .22, .78)); return mix(C, C * (.74, .88, .55), algae * st(up * .55 + a * .7, .62, 1.1))
    return f
def unseen(K, low=-.35):
    """Leaves out the faces that a diver can never see: from none of the spots on such a face does a line run free into the water.
    low = how steeply upward he may look (-1 = from right below)."""
    V_ = np.array([tuple(p) for p in K.v]); T3 = [(f[0], f[q], f[q + 1]) for f in K.f for q in range(1, len(f) - 1)]; own = [j for j, f in enumerate(K.f) for q in range(1, len(f) - 1)]; tr = BVHTree.FromPolygons([tuple(p) for p in V_], T3, all_triangles=True)
    i = np.arange(90) + .5; y = 1 - 2 * i / 90; a = i * 2.39996; D = np.stack([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], 1); D = D[D[:, 1] > low]; hold = set(K.hold); seen = np.zeros(len(K.f), bool); P = V_[np.array(T3)]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); size = np.linalg.norm(N, axis=1); N = unit(N)
    for t, j in enumerate(own):
        if seen[j]: continue
        if T3[t][0] in hold or size[t] < 1e-9: seen[j] = T3[t][0] in hold; continue
        n = N[t]; W_ = [Vector(d) for d in D[D @ n > .04]]; c = P[t].mean(0)
        for s in (c, *(c + (P[t] - c) * .8), *(c + (P[t] - c) * .4), *(c - (P[t] - c) * .4)):
            p = Vector(s + n * .0008)
            if any(tr.ray_cast(p, d, 4.)[0] is None for d in W_): seen[j] = True; break
    keep = np.nonzero(seen)[0]; K.f, K.m, K.k, K.uv, K.smooth, K.lf = ([L[j] for j in keep] for L in (K.f, K.m, K.k, K.uv, K.smooth, K.lf))
def alive(f):
    def g(K, *a, **b): was = K.live; K.live = True; r = f(K, *a, **b); K.live = was; return r
    return g
shell, barnacle, anemone, fingers, tuft, lump = map(alive, (shell, barnacle, anemone, fingers, tuft, lump))
TRIS = dict(wreck_big=14700, wreck_small=9000, wreck_stern=2100, wreck_ribs=1350, wk_gun=1750, wk_guns=2850, wk_anchor=1950, wk_logs=2250, wk_chest=2300, wk_jars=2650, wk_barrels=2450, wk_bricks=2050, wk_blocks=2250, wk_shoes=1500, wk_plates=1500, wk_bell=1500, wk_millstone=1150, wk_sword=950, wk_line=800, div_bell=1850, crab=1250, seastone=1150, weed_a=1150, starfish=520, flounder=600)  # what each model may weigh
def slim(o, target, keep):
    """Leaves out the points that are missed least until `target` triangles are left. keep = points that must stay."""
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n <= target: return
    g = o.vertex_groups.new(name='keep'); g.add([int(i) for i in np.nonzero(keep)[0]], 1., 'REPLACE'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = target / n; d.use_collapse_triangulate = True; d.vertex_group = 'keep'; d.invert_vertex_group = True; d.vertex_group_factor = 1000; bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); o.modifiers.clear(); old = o.data; o.data = m; bpy.data.meshes.remove(old); o.vertex_groups.clear()
    # one colour and one place in the picture per point again, or the file would keep every corner apart
    nl = len(m.loops); li = np.empty(nl, np.int32); m.loops.foreach_get('vertex_index', li); at = m.color_attributes['Col']; c = np.empty(nl * 4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); cnt = np.maximum(1, np.bincount(li, minlength=len(m.vertices))); v = np.stack([np.bincount(li, c[:, i], len(m.vertices)) / cnt for i in range(4)], 1); at.data.foreach_set('color', v[li].reshape(-1)); d = m.uv_layers[0].data; uv = np.empty(nl * 2, np.float32); d.foreach_get('uv', uv); uv = uv.reshape(-1, 2); mt = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get('material_index', mt); key = np.concatenate([li[:, None], np.repeat(mt, 3)[:, None], np.round(uv * 40 + .013).astype(int)], 1); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); w = np.bincount(inv); uv = np.stack([np.bincount(inv, uv[:, i]) / w for i in (0, 1)], 1)[inv]; cl = [i for i, q in enumerate(m.materials) if q.name.startswith('wkcloth')]; uv = np.where(np.isin(np.repeat(mt, 3), cl)[:, None], uv, np.clip(uv, 0, 1)); d.foreach_set('uv', uv.astype(np.float32).reshape(-1)); m.update()
CACHE = None
def done(K, name, paint=None, ground=0., dist=.9, angle=80, samples=48, sand=(.05, .42), parent=None, low=-.35):
    """Bakes the shade, keeps one colour per point, lays the stains on (paint = {material: f(points, directions)}) and lets everything fade into the sand at y = 0."""
    unseen(K, -1.1 if ground is None else low)
    o = K.build(name, dist=dist, ground=None if ground is None else ground - .02, samples=samples, angle=179, floor=.14, power=1.0); me = o.data; b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); worn = [K.mats[m] in ('wkwood', 'wkcrust') for m in K.m]  # old wood and rust have no sharp edges left
    for e in b.edges: e.smooth = len(e.link_faces) == 2 and (all(K.lf[f.index] for f in e.link_faces) or e.calc_face_angle(0) < math.radians(128 if all(worn[f.index] for f in e.link_faces) else angle))
    b.to_mesh(me); b.free(); nl, nv = len(me.loops), len(me.vertices); li = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', li); at = me.color_attributes['Col']; c = np.empty(nl * 4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); cnt = np.maximum(1, np.bincount(li, minlength=nv)); v = np.stack([np.bincount(li, c[:, i], nv) / cnt for i in range(3)], 1)
    P, N = np.empty(nv * 3, np.float32), np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', P); me.vertices.foreach_get('normal', N); g = lambda q: np.stack([q[0::3], q[2::3], -q[1::3]], 1); P, N = g(P), g(N); mi = np.zeros(nv, int); mi[li] = np.repeat(A(K.m), [len(f) for f in K.f]); mats = np.array(K.mats)[mi] if len(K.mats) else []
    if ground is not None: k = st(P[:, 1] - ground, -.02, .10); v = np.where((P[:, 1] < ground)[:, None], np.maximum(v, .50), v); v = v * (.35 + .65 * k)[:, None] + (.65 - .65 * k)[:, None] * .55
    w = mats == 'wksand'; v[w] = np.minimum(1, v[w] / .86) if ground is None else mix(np.ones(3), np.minimum(1, v[w] / .84), st(P[w][:, 1] - ground, .0, .06))  # sand is as light as the sea floor where it meets it
    v[np.isin(mats, ['bellname', 'slateface', 'bellwater'])] = .95  # these get their picture or light from the game
    v = v * np.array(K.vc, np.float32)
    for m, f in (paint or {}).items():
        w = mats == m
        if w.any(): v[w] *= f(P[w], N[w])
    if ground is not None and sand: w = ~np.isin(mats, ['wksea', 'wkweed', 'herring', 'wksand', 'bellwater']); v[w] = mix(v[w], (.50, .43, .33), ((1 - st(P[:, 1] - ground, -.01, sand[0] * 2)) * sand[1])[w])
    c[:, :3] = np.clip(v[li], 0, 1); at.data.foreach_set('color', c.reshape(-1)); uv = np.empty(nl * 2, np.float32); d = me.uv_layers[0].data; d.foreach_get('uv', uv); uv[1::2] = 1 - uv[1::2]; d.foreach_set('uv', uv); me.update(); alive_ = np.zeros(nv, bool); alive_[li] = np.repeat(np.array(K.lf, bool), [len(f) for f in K.f]); alive_[K.pins] = True; slim(o, TRIS.get(name, 1e9), alive_); w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='w'); me = o.data; o['tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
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

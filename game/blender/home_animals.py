"""Horse, dog, cat and pigeon. The bodies are modelled as distances (soft-joined sections, as a sculptor builds up clay), turned into a mesh and thinned out."""
from home_kit import *
TINT.update({'fur', 'hairs'})
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
class Clay:
    """Distances on a grid, metres; below 0 = inside. half = only x >= 0 is computed, the other side is its mirror image."""
    def __init__(s, lo, hi, h, half=True):
        s.h, s.half = h, half; lo = [0 if half else lo[0], *lo[1:]]; s.lo = np.array(lo, float); n = [int(math.ceil((hi[i] - lo[i]) / h)) + 1 for i in range(3)]; s.X, s.Y, s.Z = np.meshgrid(*[(lo[i] + h * np.arange(n[i])).astype(np.float32) for i in range(3)], indexing='ij'); s.F = np.full(n, 9, np.float32)
    def spine(s, pts, x0=0, n=44, x1=None):
        """Body along a line in the plane x = x0 (to x1 at the end). pts = [(y, z, half height above, below, half width)]."""
        from scipy.interpolate import PchipInterpolator; q = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; t = np.linspace(0, d[-1], n); A = PchipInterpolator(d, q)(t); best = np.full(s.F.shape, 9, np.float32); xs = np.linspace(x0, x0 if x1 is None else x1, n)
        for a, b, xa, xb in zip(A, A[1:], xs, xs[1:]):
            e = b[:2] - a[:2]; l = float(e @ e)
            if l < 1e-12: continue
            u, w = s.Y - a[0], s.Z - a[1]; k = np.clip((u * e[0] + w * e[1]) / l, 0, 1); du, dw = u - k * e[0], w - k * e[1]; up = (du * e[1] - dw * e[0]) > 0; dd = np.sqrt(du * du + dw * dw); hh = np.where(up, a[2] + k * (b[2] - a[2]), a[3] + k * (b[3] - a[3])); wd = a[4] + k * (b[4] - a[4]); X = np.abs(s.X - (xa + k * (xb - xa))); k0 = np.sqrt((dd / hh) ** 2 + (X / wd) ** 2); k1 = np.sqrt((dd / hh ** 2) ** 2 + (X / wd ** 2) ** 2); np.minimum(best, np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -np.minimum(hh, wd)), out=best)
        return best
    def ell(s, c, r, rx=0, ry=0, rz=0):
        """Ellipsoid at c with radii r, turned."""
        R = np.array((Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(rz, 3, 'Z')).transposed()); d = [s.X - c[0], s.Y - c[1], s.Z - c[2]]; q = [sum(R[i][j] * d[j] for j in range(3)) for i in range(3)]; k0 = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))); return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -min(r)).astype(np.float32)
    def add(s, f, k=.03): s.F = smin(s.F, f, k); return s
    def cut(s, f, k=.02): s.F = -smin(-s.F, f, k); return s
    def mesh(s, tris, smooth=2):
        """Surface with about so many triangles, as (points, triangles)."""
        F, lo = s.F, s.lo.copy()
        if s.half: F = np.concatenate([F[:0:-1], F], 0); lo[0] = -s.h * (s.F.shape[0] - 1)
        S = F < 0; n = np.array(F.shape); c = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(np.uint8) for i in (0, 1) for j in (0, 1) for k in (0, 1)); act = (c > 0) & (c < 8); I = np.argwhere(act); idx = np.full(act.shape, -1); idx[act] = np.arange(len(I)); P = np.zeros((len(I), 3)); W = np.zeros(len(I))
        for ax in range(3):
            for a in (0, 1):
                for b in (0, 1):
                    o = np.zeros(3, int); o[(ax + 1) % 3], o[(ax + 2) % 3] = a, b; p0 = I + o; p1 = p0.copy(); p1[:, ax] += 1; f0, f1 = F[tuple(p0.T)], F[tuple(p1.T)]; m = (f0 < 0) != (f1 < 0); t = np.where(m, f0 / np.where(m, f0 - f1, 1), 0); q = o + np.eye(3)[ax] * t[:, None]; P += q * m[:, None]; W += m
        P = (P / W[:, None] + I) * s.h + lo; T_ = []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3; A = np.moveaxis(S, (ax, u, v), (0, 1, 2)); J = np.moveaxis(idx, (ax, u, v), (0, 1, 2)); E = A[:-1, 1:-1, 1:-1] != A[1:, 1:-1, 1:-1]; i, j, k = np.nonzero(E); j += 1; k += 1; q = np.stack([J[i, j - 1, k - 1], J[i, j, k - 1], J[i, j, k], J[i, j - 1, k]], 1); f = ~A[i, j, k]; q[f] = q[f][:, ::-1]; T_.append(q)
        Q = np.concatenate(T_); me = bpy.data.meshes.new('clay'); me.from_pydata([tuple(p) for p in P], [], Q.tolist()); ob = bpy.data.objects.new('clay', me); bpy.context.collection.objects.link(ob)
        if smooth: m = ob.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / (2 * len(Q))); m.use_symmetry = s.half; m.symmetry_axis = 'X'; bpy.context.view_layer.update(); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = bpy.data.meshes.new_from_object(e); out = [tuple(v.co) for v in m2.vertices], [list(p.vertices) for p in m2.polygons]; bpy.data.objects.remove(ob); bpy.data.meshes.remove(m2); return out
def lock(K, pts, nrm, w, th=.35, hue='#1a120d', mat='hairs', tip=.12):
    """Lock of hair along pts, flat side towards nrm, widest in the middle, pointed at the end."""
    pts = [V(*p) for p in pts]; n = len(pts); P, F = [], []; K.hue = rgb(hue) if isinstance(hue, str) else hue
    for j, p in enumerate(pts):
        t = (pts[min(j + 1, n - 1)] - pts[max(j - 1, 0)]).normalized(); N = nrm(p) if callable(nrm) else V(*nrm); N = (N - t * N.dot(t)).normalized(); s = t.cross(N); k = j / (n - 1); q = w * (.55 + .75 * math.sin(min(1, k * 1.25 + .1) * PI) ** .8) * (1 if k < .7 else lerp(1, tip, (k - .7) / .3)); P += [p + s * q, p + N * q * th, p - s * q, p - N * q * th * .5]
    for j in range(n - 1): F += [[j * 4 + i, j * 4 + 4 + i, j * 4 + 4 + (i + 1) % 4, j * 4 + (i + 1) % 4] for i in range(4)]
    F += [[n * 4 - 1 - i for i in range(4)]]; K.raw(P, F, mat, K.r.uniform(.8, 1.15))
def lean(K, out, mat='fur', M=None): K.hue = (1, 1, 1); K.raw(out[0], out[1], mat, 1, [(0, 0)] * len(out[0]), M)
mixc = lambda a, b, t: np.asarray(a) + (np.asarray(b) - np.asarray(a)) * np.clip(t, 0, 1)[..., None]
def coat(fn):
    """Colour of the fur by place, as paint for done()."""
    def f(P, m): c = np.ones((len(P), 3), np.float32); k = m == 'fur'; c[k] = fn(P[k]); return c
    return f

# ---------- horse: 1.55 m at the withers ----------
SHO, HIP, KNEE, HOCK = (.165, 1.02, .50), (.150, 1.16, -.52), .56, .60  # where the legs turn: shoulder, hip; length of the upper leg in front and behind
BAY, BAYL, BLK = rgb('#5e331a'), rgb('#8c5930'), rgb('#17100c')
def ear(K, M, L, w, hue, inner, n=7, m=5, mat='fur'):
    """Ear: a leaf rolled into a cup, open towards +z of M."""
    for side, c in ((1, hue), (-1, inner)):
        K.hue = c if not isinstance(c, str) else rgb(c); K.grid(lambda u, v: (lambda a, r: M @ V(math.sin(a) * r, v * L, -math.cos(a) * r * .8 + .10 * L * v * v + (.0 if side > 0 else .0035)))(lerp(-2.2, 2.2, u), w * (math.sin(min(1, .30 + v * .75) * PI) ** .75 * (1 - v ** 6) + .02)), n, m, mat, None if side > 0 else None, 1, lambda u, v, p: (0, 0)) if side < 0 else K.grid(lambda u, v: (lambda a, r: M @ V(math.sin(a) * r, v * L, -math.cos(a) * r * .8 + .10 * L * v * v))(lerp(2.2, -2.2, u), w * (math.sin(min(1, .30 + v * .75) * PI) ** .75 * (1 - v ** 6) + .02)), n, m, mat, None, 1, lambda u, v, p: (0, 0))
@model
def horse():
    c = Clay((0, .66, -1.08), (.42, 2.02, 1.62), .0125); c.F = c.spine([(1.20, -.86, .10, .13, .08), (1.215, -.78, .205, .22, .17), (1.20, -.62, .33, .27, .255), (1.19, -.46, .362, .29, .285), (1.16, -.25, .35, .31, .285), (1.11, 0, .352, .33, .300), (1.11, .20, .365, .335, .290), (1.14, .38, .40, .335, .245), (1.16, .55, .335, .30, .215), (1.14, .70, .22, .22, .165), (1.12, .79, .11, .13, .09)])
    c.add(c.spine([(1.24, .46, .24, .26, .150), (1.46, .72, .195, .20, .108), (1.65, .92, .150, .155, .085), (1.79, 1.06, .115, .13, .078)]), .09)
    c.add(c.spine([(1.79, 1.115, .090, .10, .070), (1.70, 1.195, .098, .155, .098), (1.61, 1.27, .088, .155, .088), (1.51, 1.355, .070, .100, .062), (1.42, 1.43, .060, .072, .054), (1.375, 1.468, .056, .060, .052)]), .05)
    c.add(c.ell((.16, 1.10, .60), (.085, .17, .13), .25), .07); c.add(c.ell((.075, 1.02, .76), (.085, .12, .085)), .05)  # shoulder and chest
    c.add(c.ell((.155, 1.24, -.62), (.12, .22, .20)), .08); c.add(c.ell((.10, 1.12, -.80), (.08, .18, .09)), .05); c.add(c.ell((.20, 1.27, .36), (.075, .21, .12), .35), .08)  # rump, shoulder blade
    c.add(c.ell((.066, 1.635, 1.235), (.028, .075, .065), -.9), .025); c.cut(c.ell((.094, 1.722, 1.232), (.018, .020, .024)), .015); c.add(c.ell((.074, 1.752, 1.225), (.024, .013, .036), .7), .015)  # cheek, eye socket, brow
    c.cut(c.ell((.050, 1.408, 1.492), (.013, .020, .013), .5), .010); c.cut(c.ell((.03, 1.362, 1.452), (.05, .004, .05), .85), .008)  # nostril, mouth
    K = H(61); lean(K, c.mesh(4200)); r = K.r
    for s in (1, -1):
        K.hue = rgb('#0d0806'); K.ball(.0205, 'glazed', T(s * .0875, 1.722, 1.232, 0, 0, 0, (.8, 1, 1.05)), 12); ear(K, T(s * .052, 1.868, 1.075, .10, s * .35, -s * .22), .135, .032, BAY, '#2e1c12')
    crest = [(1.545, .40), (1.60, .56), (1.685, .70), (1.775, .83), (1.862, .945), (1.905, 1.035), (1.895, 1.085)]
    def along(t): k = min(len(crest) - 2, int(t * (len(crest) - 1))); q = t * (len(crest) - 1) - k; a, b = crest[k], crest[k + 1]; return lerp(a[0], b[0], q), lerp(a[1], b[1], q)
    for i in range(30):  # mane, falling to the left; and a few locks to the other side
        t = (i + .5) / 30; y, z = along(t); L = (.20 + .16 * math.sin(t * PI) + r.uniform(-.03, .04)); s = 1 if i % 9 else -1; d = r.uniform(-.05, .05); K_ = [(s * -.012, y + .004, z), (s * .030, y + .024, z + .012), (s * .078, y - .035, z + .030 + d * .2), (s * (.108 + .02 * (1 - t)), y - L * .45, z + .055 + d * .5), (s * (.122 + .03 * (1 - t)), y - L * .8, z + .075 + d), (s * (.120 + .035 * (1 - t)), y - L * 1.05, z + .085 + d * 1.4)]; lock(K, K_, (s, .35, .1), .030, .30, ('#17100c', '#20150f', '#0f0a08')[i % 3])
    for i in range(6): a = (i - 2.5) * .017; lock(K, [(a * .6, 1.905, 1.075), (a, 1.90, 1.135), (a * 1.3, 1.845, 1.195), (a * 1.5 + .006, 1.77, 1.250), (a * 1.6 + .010, 1.70 - .02 * (i % 3), 1.297)], (0, .6, 1), .019, .35, ('#17100c', '#20150f')[i % 2])
    for i in range(17):  # tail
        a = i / 17 * math.tau; q = .034 + .030 * (i % 3) / 2; x, z = math.cos(a) * q, math.sin(a) * q; e = r.uniform(-.05, .05); lock(K, [(x * .3, 1.435, -.905 + z * .3), (x * .8, 1.425, -.975 + z * .6), (x * 1.3, 1.31, -1.03 + z), (x * 1.8, 1.08, -1.045 + z * 1.4), (x * 2.0 + e * .3, .84, -1.03 + z * 1.5), (x * 1.6 + e * .6, .64 + abs(e), -1.01 + z * 1.2 + e * .4), (x * .8 + e, .50 + abs(e), -.995 + e * .6)], (math.cos(a), 0, math.sin(a)), .038, .5, ('#17100c', '#1f140e', '#0e0907')[i % 3])
    def fn(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise3(P, 6, 1) * .6 + noise3(P, 17, 2) * .4; k = mixc(BAY, BAYL, np.clip((1.18 - y) / .5, 0, 1) * .55 * (z < .9) + (n - .5) * .7 + .12); k = mixc(k, np.array(BAY) * .55, np.clip((y - 1.38) / .16, 0, 1) * (z < .5) * .55); hd = z > 1.0; k = mixc(k, np.array(BLK) * 1.5, np.clip((z - 1.40) / .06, 0, 1) * hd * .9); st = np.exp(-((x / .026) ** 2 + ((y - 1.755) / .055) ** 2)) * (z > 1.2) * 1.6; return mixc(k, rgb('#cfc6b8'), np.where(st > .5, 1, st * .4))
    done(K, 'horse', dist=.45, floor=.30, paint=coat(fn))
def legcoat(top, bottom, shift=0):
    def fn(P): n = noise3(P, 9, 1) * .6 + noise3(P, 23, 2) * .4; k = mixc(BAY, BAYL, (n - .5) * .7 + .15); return mixc(k, np.array(BLK), (top - P[:, 1] + (n - .5) * .08) / (top - bottom))
    return coat(fn)
@model
def horse_leg_f():
    c = Clay((-.16, -.66, -.20), (.18, .20, .20), .0085, False); c.F = c.spine([(.04, -.005, .10, .10, .050), (-.08, -.010, .105, .115, .062), (-.20, -.005, .088, .090, .060), (-.34, .003, .062, .060, .050), (-.46, .008, .050, .046, .044), (-.56, .010, .050, .046, .046)], 0, 30); c.add(c.ell((.022, -.14, .045), (.040, .13, .045)), .03); c.add(c.ell((0, -.10, -.09), (.035, .055, .040)), .03); K = H(62); lean(K, c.mesh(620)); done(K, 'horse_leg_f', dist=.4, floor=.4, paint=legcoat(-.30, -.55))
@model
def horse_leg_b():
    c = Clay((-.16, -.70, -.40), (.18, .22, .24), .0095, False); c.F = c.spine([(.04, .01, .16, .17, .062), (-.10, .025, .175, .175, .082), (-.24, .030, .140, .135, .074), (-.36, -.030, .092, .090, .056), (-.48, -.125, .058, .062, .043), (-.60, -.215, .050, .056, .042)], 0, 34); c.add(c.ell((.02, -.255, .115), (.045, .065, .050)), .04); c.add(c.ell((0, -.555, -.262), (.026, .055, .026), .5), .025); K = H(63); lean(K, c.mesh(720)); done(K, 'horse_leg_b', dist=.4, floor=.4, paint=legcoat(-.36, -.60))
def shin(name, seed, back, y1):
    """Lower leg: knee or hock at the origin, ground at y1."""
    c = Clay((-.09, y1 + .07, -.12), (.09, .08, .15), .0065, False); L = -y1; c.F = c.spine([(.035, 0, .050, .052, .044), (-.035, .002, .050, .050, .046), (-.10, 0, .036, .046, .034), (-.22 * L / .46, 0, .031, .044, .029), (y1 + .175, 0, .034, .045, .031), (y1 + .150, .002, .041, .050, .038), (y1 + .115, .022, .035, .037, .035), (y1 + .080, .044, .044, .046, .046)], 0, 30)
    if back: c.add(c.ell((0, .02, -.045), (.022, .06, .026), -.2), .02)
    else: c.add(c.ell((0, 0, .030), (.038, .045, .026)), .02)
    K = H(seed); lean(K, c.mesh(520)); K.hue = rgb('#3b3029'); A = T(0, y1, 0); n = 14; ring = lambda y, r, zc: [A @ V(math.sin(a) * r, y, zc + math.cos(a) * r * (1.08 if math.cos(a) > 0 else .92)) for a in [i / n * math.tau for i in range(n + 1)]]
    P = ring(0, .066, .064) + ring(.012, .066, .062) + ring(.050, .056, .052) + ring(.084, .049, .044) + ring(.092, .044, .042); K.raw(P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(4) for i in range(n)] + [list(range(n))[::-1]], 'glazed')
    r = K.r
    for i in range(9): a = PI + (i - 4) * .42; x, z = math.sin(a), math.cos(a); lock(K, [A @ V(x * .036, .185, z * .044), A @ V(x * .058, .150, .004 + z * .066), A @ V(x * .068, .095, .012 + z * .080), A @ V(x * .070 + r.uniform(-.01, .01), .040 + r.uniform(0, .02), .020 + z * .084)], (x, .2, z), .0135, .35, ('#17100c', '#231710', '#0f0a08')[i % 3])
    done(K, name, dist=.25, floor=.35, paint=coat(lambda P: np.array(BLK) * (1 + (noise3(P, 40, 3)[:, None] - .5) * .8)))
@model
def horse_shin_f(): shin('horse_shin_f', 64, False, -.46)
@model
def horse_shin_b(): shin('horse_shin_b', 65, True, -.56)

# ---------- dog: 40 cm at the shoulder ----------
RED, WHT = rgb('#a04e1c'), rgb('#ece5d8')
@model
def dog():
    c = Clay((0, .14, -.30), (.14, .60, .46), .0052); c.F = c.spine([(.325, -.225, .050, .062, .045), (.318, -.16, .080, .088, .074), (.305, -.05, .083, .088, .074), (.300, .06, .092, .108, .084), (.305, .15, .095, .112, .078), (.315, .215, .062, .090, .058)])
    c.add(c.spine([(.34, .15, .070, .085, .062), (.415, .215, .060, .062, .054), (.468, .250, .052, .052, .050)]), .035); c.add(c.ell((0, .502, .268), (.052, .049, .062)), .025); c.add(c.spine([(.492, .305, .036, .032, .034), (.478, .360, .024, .023, .025), (.474, .384, .019, .018, .020)]), .018)
    c.add(c.ell((.052, .275, -.175), (.036, .080, .065)), .03); c.add(c.ell((.055, .265, .145), (.030, .080, .050)), .03); c.cut(c.ell((.0285, .512, .318), (.010, .0095, .009)), .006); c.cut(c.ell((.012, .461, .385), (.020, .0022, .032), .2), .003)
    K = H(66); lean(K, c.mesh(2100)); r = K.r; K.hue = rgb('#120c0a'); K.ball(.0125, 'glazed', T(0, .4835, .4015, 0, 0, 0, (1.05, .85, .8)), 9)
    for s in (1, -1):
        K.hue = rgb('#1d0f08'); K.ball(.0092, 'glazed', T(s * .0275, .512, .3165), 9)
        for i in range(9): a = (i - 4) / 4; lock(K, [(s * .040, .530 - .004 * abs(a), .258 + a * .020), (s * .062, .522, .256 + a * .026), (s * .071, .485, .254 + a * .034), (s * .070, .445, .256 + a * .038), (s * (.064 + r.uniform(-.004, .004)), .405 + .022 * abs(a) + r.uniform(-.012, .012), .260 + a * .036)], (s, .1, 0), .0135, .4, tuple(x * r.uniform(.8, 1.1) for x in RED)); lock(K, [(s * .069, .450, .257 + a * .036), (s * .070, .420, .258 + a * .036), (s * .062, .385 + .022 * abs(a) + r.uniform(-.01, .01), .262 + a * .034)], (s, .1, 0), .0115, .4, '#1a100b')
    for i in range(24): a = r.uniform(-1.2, 1.2); y = r.uniform(.24, .40); z = .235 + (.02 if y < .34 else -.0) - .030 * abs(a) - max(0, y - .33) * .25; lock(K, [(math.sin(a) * .050, y, z - .01), (math.sin(a) * .062, y - .025, z + .016), (math.sin(a) * .060, y - .065, z + .006), (math.sin(a) * .050, y - .095, z - .012)], (math.sin(a), .2, 1), .012, .4, tuple(x * r.uniform(.85, 1.05) for x in WHT))
    for i in range(22):  # plume of a tail, carried high
        t = i / 21; a = i * 2.4; bx = [(.372, -.245), (.420, -.300), (.485, -.325), (.545, -.312)]; k = min(2, int(t * 3)); q = t * 3 - k; y, z = lerp(bx[k][0], bx[k + 1][0], q), lerp(bx[k][1], bx[k + 1][1], q); d = V(math.cos(a) * .5, -.35 + .8 * t, -math.sin(abs(a)) * .55 - .5).normalized(); L = .10 + .04 * math.sin(t * PI); lock(K, [V(0, y, z), V(0, y, z) + d * L * .4, V(0, y - .012, z) + d * L * .75, V(0, y - .034, z) + d * L], (math.cos(a), .5, math.sin(a)), .017, .45, tuple(x * r.uniform(.85, 1.05) for x in WHT))
    for s in (1, -1):
        for i in range(9): y = .30 - .013 * i; lock(K, [(s * .040, y, -.232), (s * .048, y - .015, -.258), (s * .046, y - .045, -.270 + .004 * i), (s * .042, y - .070, -.262 + .006 * i)], (s * .5, 0, -1), .012, .4, tuple(x * r.uniform(.85, 1.05) for x in WHT))
    def fn(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise3(P, 13, 3) * .7 + noise3(P, 40, 4) * .3; side = P[:, 0]; w = np.zeros(len(P)); blob = lambda c, r: np.sum(((np.stack([side, y, z], 1) - c) / r) ** 2, 1); w = np.maximum(w, 1.6 - blob((.03, .37, -.10), (.13, .085, .115)) + (n - .5) * 1.6); w = np.maximum(w, 1.4 - blob((-.05, .36, .08), (.085, .075, .075)) + (n - .5) * 1.6); w = np.maximum(w, 1.5 - blob((.02, .36, -.215), (.08, .07, .05)) + (n - .5)); hd = (z > .20) & (y > .455); w = np.where(hd, np.clip((x - .013 - .010 * np.clip((z - .30) / .06, 0, 1) - .012 * (z > .345)) * 90 + (n - .5) * 1.2, 0, 1), w); k = mixc(np.array(WHT) * (.92 + .16 * n[:, None]), np.array(RED) * (.75 + .5 * n[:, None]), np.clip(w * 3 - .8, 0, 1)); return k
    done(K, 'dog', dist=.14, floor=.42, paint=coat(fn))
@model
def dog_leg():
    c = Clay((-.05, -.262, -.06), (.05, .05, .075), .0036, False); c.F = c.spine([(.022, 0, .036, .040, .022), (-.03, -.002, .036, .040, .025), (-.085, -.004, .023, .025, .018), (-.14, -.002, .0165, .018, .0145), (-.19, 0, .0145, .0155, .0130), (-.222, .002, .0165, .0165, .0150)], 0, 26); c.add(c.ell((0, -.247, .013), (.0185, .0135, .027)), .012); [c.cut(c.ell((q, -.247, .036), (.0016, .012, .014)), .003) for q in (-.0065, .0065)]
    K = H(67); lean(K, c.mesh(420)); r = K.r; K.hue = rgb('#1c1411'); [K.ball(.0042, 'glazed', T(q, -.254, .0385, 0, 0, 0, (.7, .8, 1.4)), 5) for q in (-.011, 0, .011)]
    for i in range(6): y = -.03 - .020 * i; lock(K, [(0, y, -.024 + .002 * i), (.002, y - .010, -.042 + .003 * i), (0, y - .032, -.047 + .004 * i), (0, y - .048, -.038 + .004 * i)], (0, 0, -1), .010, .45, tuple(x * r.uniform(.85, 1.05) for x in WHT))
    done(K, 'dog_leg', dist=.08, floor=.45, paint=coat(lambda P: np.array(WHT) * (.86 + .26 * noise3(P, 45, 5)[:, None])))
@model
def cat():
    S = 1.12; c = Clay((-.14, -.004, -.17), (.14, .335, .145), .0036, False); c.F = c.spine([(.052, -.055, .078, .080, .074), (.095, -.045, .082, .082, .077), (.145, -.020, .070, .074, .066), (.190, .004, .056, .062, .054), (.225, .024, .043, .049, .043)])
    for s in (1, -1): c.add(c.ell((s * .060, .062, -.012), (.034, .062, .074), .15), .022); c.add(c.spine([(.013, .010, .013, .012, .016), (.013, .060, .013, .011, .017), (.012, .086, .011, .010, .017)], s * .058), .010); c.add(c.spine([(.160, .040, .024, .026, .021), (.100, .062, .018, .019, .0165), (.045, .070, .0145, .0155, .0135), (.018, .072, .0135, .0145, .0135)], s * .0245), .012); c.add(c.ell((s * .0245, .0125, .083), (.0165, .0125, .022)), .008)
    c.add(c.ell((0, .272, .046), (.046, .040, .044)), .016); [c.add(c.ell((s * .0105, .2585, .085), (.0135, .0105, .0125)), .007) for s in (1, -1)]; c.add(c.ell((0, .249, .082), (.010, .007, .010)), .006); c.add(c.ell((0, .272, .084), (.0085, .014, .010)), .010); [c.cut(c.ell((s * .0205, .279, .0835), (.0095, .0085, .008)), .004) for s in (1, -1)]; [c.add(c.ell((s * .027, .262, .062), (.020, .017, .020)), .010) for s in (1, -1)]
    n = 26; tl = [(-.02, .018, -.125), (-.075, .016, -.110), (-.108, .015, -.055), (-.112, .014, .010), (-.090, .014, .065), (-.045, .015, .108), (.000, .016, .122)]; from scipy.interpolate import CubicSpline; q = CubicSpline(np.linspace(0, 1, len(tl)), tl)(np.linspace(0, 1, n)); best = np.full(c.F.shape, 9, np.float32)
    for i in range(n - 1): a, b = q[i], q[i + 1]; e = b - a; k = np.clip(((c.X - a[0]) * e[0] + (c.Y - a[1]) * e[1] + (c.Z - a[2]) * e[2]) / (e @ e), 0, 1); np.minimum(best, np.sqrt((c.X - a[0] - k * e[0]) ** 2 + (c.Y - a[1] - k * e[1]) ** 2 + (c.Z - a[2] - k * e[2]) ** 2) - lerp(.0165, .0125, i / n), out=best)
    c.add(best, .010); K = H(68); p, f = c.mesh(3000); lean(K, ([tuple(x * S for x in v) for v in p], f))
    for s in (1, -1): ear(K, T(s * .0275 * S, .300 * S, .034 * S, -.05, s * .25, -s * .26, S), .040, .0185, rgb('#6b5138'), '#c79a86', 7, 4); K.hue = rgb('#b7a23c'); K.ball(.0088 * S, 'glazed', T(s * .0203 * S, .2790 * S, .0800 * S), 10); K.hue = (.004, .004, .003); K.ball(.0062 * S, 'glazed', T(s * .0212 * S, .2790 * S, .0842 * S, 0, s * .2, 0, (.42, 1.05, .8)), 8)
    K.hue = rgb('#b06a5c'); K.poly([(-.0052, .003), (.0052, .003), (0, -.0045)], .004, 'glazed', T(0, .2655 * S, .0975 * S, -.3), .0008); K.hue = rgb('#efeae0'); r = K.r
    for s in (1, -1):
        for i in range(5): K.tube([V(s * .014 * S, (.2585 + .003 * (i - 2)) * S, .094 * S), V(s * .045 * S, (.262 + .007 * (i - 2)) * S, .097 * S), V(s * .078 * S, (.256 + .012 * (i - 2)) * S, .083 * S)], .00035, 'glazed', 3, .0001, caps=False)
    def fn(P):
        P = P / S; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise3(P, 40, 6) * .6 + noise3(P, 110, 7) * .4; base = mixc(rgb('#7a6247'), rgb('#a48a68'), n); band = np.sin((y * 150 + z * 70 + 1.6 * np.sin(x * 60 + z * 25) + (n - .5) * 5)); st = np.clip(band * 1.8 - .35, 0, 1) * (y > .03); hd = y > .235; st = np.where(hd, np.clip(np.sin(x * 420 + (n - .5) * 3) * 1.6 - .2, 0, 1) * (z < .075) * (y > .272) + np.clip(np.sin((z + y * .6) * 330) * 1.5 - .5, 0, 1) * (x > .034) * (y < .272), st); k = mixc(base, rgb('#2a1e15'), st * .85); wh = np.clip((z - .080) * 140 * (y > .235) * (y < .268) + 1.2 * (y > .235) * (y < .249) * (z > .06), 0, 1); k = mixc(k, rgb('#e6dccb'), wh); k = mixc(k, rgb('#d9ccb6'), np.clip((z - .062 - .4 * np.abs(y - .17)) * 60, 0, 1) * (y > .11) * (y < .235) * .75); return mixc(k, rgb('#cbb999'), np.clip((.028 - y) * 90, 0, 1) * (z > .06) * .7)
    done(K, 'cat', dist=.10, floor=.42, paint=coat(fn), ground=0)
@model
def pigeon():
    c = Clay((0, .03, -.24), (.09, .27, .16), .0032); c.F = c.spine([(.118, -.115, .016, .016, .026), (.126, -.075, .030, .032, .038), (.135, -.030, .042, .046, .050), (.143, .015, .048, .052, .054), (.156, .055, .044, .048, .048), (.182, .080, .031, .033, .031), (.210, .092, .0205, .0215, .0205), (.232, .098, .0175, .0165, .0165)]); c.add(c.ell((0, .236, .102), (.0165, .0170, .0195)), .008)
    c.add(c.spine([(.158, .045, .024, .026, .010), (.146, -.02, .028, .034, .012), (.130, -.09, .018, .028, .010), (.114, -.165, .008, .012, .006)], .049, 30, .020), .006); K = H(69); lean(K, c.mesh(1050)); r = K.r
    for i in range(7): a = (i - 3) / 3; K.hue = rgb('#77838f' if abs(a) < .9 else '#c9cfd4'); K.raw([V(x, y, z) for x, y, z in ((a * .012 - .007, .116 + .001 * i % 2, -.10), (a * .012 + .007, .116, -.10), (a * .026 + .0095, .100, -.205), (a * .026 - .0095, .100, -.205))] + [V(x, y, z) for x, y, z in ((a * .026 + .0098, .0985, -.217), (a * .026 - .0098, .0985, -.217))], [[0, 1, 2, 3]], 'fur') if False else None
    for i in range(7): a = (i - 3) / 3; q = .1165 + .0012 * (3 - abs(i - 3)); P = [(a * .010 - .008, q, -.09), (a * .010 + .008, q, -.09), (a * .024 + .0105, q - .015, -.190), (a * .024 - .0105, q - .015, -.190), (a * .026 + .0100, q - .018, -.214), (a * .026 - .0100, q - .018, -.214)]; F = [[0, 1, 2, 3], [3, 2, 4, 5]]; K.hue = rgb('#8b97a3'); K.raw(P[:4], [[0, 3, 2, 1]], 'fur'); K.raw([(x, y - .0015, z) for x, y, z in P[:4]], [[0, 1, 2, 3]], 'fur'); K.hue = rgb('#23272c'); K.raw(P[2:], [[0, 1, 3, 2][::1]], 'fur') if False else K.raw([P[3], P[2], P[4], P[5]], [[0, 3, 2, 1]], 'fur'); K.raw([(x, y - .0015, z) for x, y, z in (P[3], P[2], P[4], P[5])], [[0, 1, 2, 3]], 'fur')
    K.hue = rgb('#2b2a2c'); K.lathe([(.0052, 0), (.0040, .008), (.0024, .017), (.0008, .022), (0, .023)], 8, 'glazed', T(0, .2325, .1165, PI / 2 + .28)); K.hue = rgb('#e4e2de'); [K.ball(.0036, 'tinted', T(s * .0022, .2365, .1205, 0, 0, 0, (.9, .8, 1.3)), 6) for s in (1, -1)]
    for s in (1, -1): K.hue = rgb('#d0641c'); K.ball(.0042, 'glazed', T(s * .0142, .2400, .1070), 8); K.hue = (.004, .003, .003); K.ball(.0025, 'glazed', T(s * .0168, .2400, .1076), 6)
    for s in (1, -1):
        K.hue = rgb('#a2423c'); K.tube([V(s * .020, .098, -.004), V(s * .021, .060, -.012), V(s * .022, .030, .000), V(s * .022, .008, .006)], lambda t: .0062 - .0034 * min(1, t * 2), 'tinted', 7)
        for a, L in ((-.45, .032), (0, .036), (.45, .032), (PI, .020)): x, z = s * .022 + math.sin(a) * L, .006 + math.cos(a) * L; K.tube([V(s * .022, .008, .006), V(lerp(s * .022, x, .55), .0065, lerp(.006, z, .55)), V(x, .0030, z)], .0027, 'tinted', 5, .0014); K.hue = rgb('#2b2a2c'); K.rod(V(x, .003, z), V(x + math.sin(a) * .006, .0015, z + math.cos(a) * .006), .0012, 'tinted', .0003, 4); K.hue = rgb('#a2423c')
    def fn(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise3(P, 90, 8); k = np.array(rgb('#8b97a3')) * (.88 + .24 * n[:, None]); nk = np.clip((y - .165) / .02, 0, 1) * np.clip((.222 - y) / .02, 0, 1) * (z > .02); sheen = np.sin(y * 210 + z * 90) * .5 + .5; k = mixc(k, mixc(rgb('#2f5d4a'), rgb('#6a4470'), sheen), nk * .9); k = mixc(k, rgb('#4d5763'), np.clip((y - .213) / .012, 0, 1) * (z > .05)); wing = x > .038 + np.clip((-.03 - z) * .10, 0, .02) * -1; s = z - (y - .13) * .9; bar = (np.abs(s + .062) < .0085) | (np.abs(s + .092) < .0080); return mixc(k, rgb('#1f2226'), (bar & (x > .030) & (y > .092) & (y < .160)) * 1.0 + (z < -.125) * (x > .012) * .8)
    done(K, 'pigeon', dist=.05, floor=.45, paint=coat(fn), ground=0)
@model
def pigeon_wing():
    """Spread wing to +x, front edge to +z; the other side is the same with scale.x = -1."""
    K = H(70); top, und = rgb('#8b97a3'), rgb('#dfe3e6'); dk = rgb('#4a5158'); r = K.r
    def feather(x, z, a, L, w, c, y): ca, sa = math.cos(a), math.sin(a); f = lambda t, s: (x + sa * t * L + ca * s * w, y + .004 * math.sin(t * PI) - .006 * t * t, z - ca * t * L + sa * s * w); P = [f(0, -.5), f(0, .5), f(.7, .62), f(.94, .40), f(1, 0), f(.94, -.40), f(.7, -.62)]; K.hue = c; K.raw(P, [[0, 1, 2, 3, 4, 5, 6][::1]], 'fur', r.uniform(.9, 1.08)); K.hue = tuple(q * .85 for q in und); K.raw([(p[0], p[1] - .0012, p[2]) for p in P], [[6, 5, 4, 3, 2, 1, 0]], 'fur')
    for i in range(10): t = i / 9; feather(.165 + .095 * t, .012 - .010 * t * t, lerp(.10, 1.28, t ** .9), lerp(.105, .150, math.sin(t * 2.4)), .024, tuple(lerp(p, q, .75) for p, q in zip(top, dk)), .0015 * i)
    for i in range(10): t = i / 9; feather(.012 + .150 * t, .004 + .010 * t, lerp(-.12, .08, t), lerp(.085, .105, t), .024, top if i < 9 else top, -.002 + .0010 * i)
    for j, (dz, L, c) in enumerate(((0, .062, rgb('#22252a')), (.004, .050, top), (.010, .034, rgb('#22252a')), (.014, .024, top))):
        for i in range(9): t = i / 8; feather(.012 + .160 * t, .012 + .012 * math.sin(t * 2.2) + dz * .3, lerp(-.10, .20, t), L, .023, c, .004 + .0016 * j)
    K.hue = top; K.tube([V(0, .002, .010), V(.06, .006, .030), V(.13, .006, .034), V(.20, .004, .024), V(.262, .001, .004)], lambda t: .0115 - .008 * t, 'fur', 7, sq=.7); done(K, 'pigeon_wing', dist=.05, floor=.5)

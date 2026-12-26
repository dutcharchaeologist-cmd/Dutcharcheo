"""Things to record on the wrecks, the tools for that, and the diving bell. Origin on the sand (y = 0); what lies in the sand runs on below it."""
from wreck_kit import *
from wreck_hulls import brick, drift, loose, nails
from home_kit import drape
UP = A((0., 1., 0.)); WHITE, ORANGE = (.44, .38, .30), (.55, .25, .09)
WOOD = {'wkwood': seawood(4), 'wkcrust': seairon(3)}
def sand(K, P, **k): K.skin(P, 'wksand', np.asarray(P, float)[..., (2, 0)] / 2, **k)
def ring_(r, y, n, wv=0.): return [(math.cos(t) * r, y + wv * math.sin(t * 2 + 1), -math.sin(t) * r) for t in np.linspace(0, TAU, n + 1)]
def down(tr, x, z, y=3.): return cast(tr, (x, y, z), (0, -1, 0), y + 1)
def dress(K, tr, mus=(), bar=(), ane=(), tuf=()):
    """Growth on what lies there, seen from above: (x, z, spread, how many), (x, z, spread, how many, size), (x, z, height, colour), (x, z, height)."""
    for x, z, R, k in mus: h = down(tr, x, z); h and mussels_on(K, tr, h[0], unit(h[1] + UP * .5), R, k)
    for x, z, R, k, r in bar: h = down(tr, x, z); h and barnacles_on(K, tr, h[0], h[1], R * .9, max(5, round(k * .75)), r * 1.12)
    for x, z, s, c in ane: h = down(tr, x, z); h and anemone(K, h[0], unit(h[1] + UP), s, c)
    for x, z, s in tuf: h = down(tr, x, z); h and tuft(K, h[0], unit(h[1] + UP), s, 6)

# ---------- iron ----------
GUN = [(0, 0), (.054, .010), (.070, .045), (.048, .092), (.064, .112), (.165, .130), (.202, .150), (.202, .200), (.170, .222), (.163, .45), (.157, .77), (.182, .795), (.182, .845), (.150, .872), (.139, 1.25), (.162, 1.268), (.162, 1.31), (.128, 1.33), (.112, 1.78), (.102, 2.11), (.124, 2.135), (.122, 2.175), (.104, 2.20), (.122, 2.29), (.146, 2.36), (.134, 2.40), (.060, 2.392), (.052, 2.20)]
def gun(K, M, seed=1, n=14):
    """Iron gun along z of M, breech at z = -1.2: base ring, two reinforcing rings and the swell of the muzzle still show through the crust."""
    R = M @ T(0, 0, -1.2, PI / 2); K.turn([(r + (.006 if .02 < r and y < 2.395 else 0), y) for r, y in GUN], n, 'wkcrust', R, bumps=.013, freq=8, seed=seed, pin=True, tone=lambda X: np.where((np.hypot(X[..., 0], X[..., 2]) < .078)[..., None] & (X[..., 1:2] > 2.1), .08, 1.) * np.ones(3))
    for s in (-1, 1): K.line([M @ V(s * .10, -.02, -.12), M @ V(s * .235, -.02, -.12), M @ V(s * .268, -.02, -.12)], [.062, .062, .046], 'wkcrust', 7, bumps=.010, freq=11, seed=seed + s, caps='b')
    for z, a in ((-.62, .9), (.35, 2.1)): K.ball2(M @ V(math.cos(a) * .13, math.sin(a) * .13, z), (.075, .05, .13), 'wkcrust', 7, 4, .35, 9, seed + int(a * 9))
@model
def wk_gun():
    K = W(41); M = T(0, .075, 0, -.055, .0, .35); gun(K, M, 3, 15); drift(K, (.0, -.95), .62, .55, .17, n=7, seed=3); drift(K, (.30, .10), .35, .8, .07, n=6, seed=4); at = lambda x, z: tuple(M @ V(x, 0, z))[::2]
    dress(K, K.tree(), [(*at(.03, -.30), .17, 12), (*at(-.03, .66), .13, 8), (*at(-.04, -.88), .13, 7)], [(*at(0, .15), .16, 11, .014), (*at(.02, .96), .12, 9, .012), (*at(-.05, -.58), .13, 8, .013)], [(*at(.02, .40), .11, WHITE), (*at(-.03, -.02), .10, ORANGE)], [(*at(.02, 1.02), .20)]); done(K, 'wk_gun', WOOD, dist=.6)
@model
def wk_guns():
    K = W(42); Ms = (T(-.10, .12, .05, .03, .30, .5), T(.12, .335, .0, .175, -.95, 2.), T(.42, .40, -.28, -.20, 1.28, 1.)); [gun(K, m, 5 + i, 12) for i, m in enumerate(Ms)]; drift(K, (-.2, -.6), 1.0, .9, .15, n=8, seed=4); drift(K, (.6, .6), .9, .8, .13, n=7, seed=8)
    dress(K, K.tree(), [(-.05, .1, .20, 12), (.75, -.45, .15, 9), (-.6, .5, .14, 7), (.35, -.1, .14, 7)], [(.45, -.3, .2, 11, .014), (-.35, .30, .2, 10, .013), (.2, .9, .15, 8, .013)], [(.2, -.12, .11, WHITE), (-.12, .30, .12, WHITE), (.95, -.33, .10, ORANGE)], [(-.4, .4, .2), (.6, -.35, .2)]); done(K, 'wk_guns', WOOD, dist=.7)
@model
def wk_anchor():
    """Lies as an anchor does: stock flat on the sand, one arm dug in and the other up."""
    K = W(43); M = T(0, .07, 0, -.035); L = lambda *p: M @ V(*p); D = M.to_3x3(); k = dict(freq=9)
    K.line([L(.012 * math.sin(t * 7), .02 + .02 * math.sin(t * 5), lerp(-1.50, 1.62, t)) for t in np.linspace(0, 1, 10)], np.linspace(.108, .066, 10), 'wkcrust', 7, bumps=.018, seed=1, **k)
    for s in (1, -1):
        r = 1.12; arc = lambda t: L(0, s * math.sin(t) * r * .98, -1.50 + (1 - math.cos(t)) * r); K.line([arc(t) for t in np.linspace(0, 1.04, 7)], np.linspace(.128, .052, 7), 'wkcrust', 7, bumps=.016, seed=2 + s, **k); t = .80; c = A(arc(t)); d = unit(A(D @ V(0, s * math.cos(t), math.sin(t)))); u = unit(A(D @ V(0, -s * math.sin(t), math.cos(t)))); x = A((1., 0, 0)); rows = []  # the fluke: a spade, face to the ring
        for v, w in ((-.33, .05), (-.26, .185), (-.08, .235), (.10, .19), (.24, .10), (.33, .02)): rows.append([c + d * v + x * w * q_ + u * (.055 + .035 * (1 - q_ * q_) + e) for q_, e in ((-1, 0), (-.5, .012), (0, .02), (.5, .012), (1, 0), (.5, -.045), (0, -.055), (-.5, -.045), (-1, 0))])
        X = A(rows); X = X + unit(X - X.mean(1, keepdims=True)) * (rough(X, 11, 5) * .018)[..., None]; X[:, -1] = X[:, 0]; K.skin(X, 'wkcrust', tube=True, caps='ab')
    K.line([L(.02 * math.sin(t * 2) + .19 * math.sin(t), .02 + .06 * math.sin(t) - .02, 1.70 + .185 * math.cos(t)) for t in np.linspace(0, TAU, 14)], .030, 'wkcrust', 5, caps='', bumps=.012, seed=7, freq=16)
    y = .06  # stock of two oak halves, one end rotted away
    timber(K, [L(x_, y + .10, 1.34 + .01 * x_) for x_ in np.linspace(-1.42, .10, 6)], .135, .20, (0, 1, 0), gnaw=(1., .3), taper=[.62, .85, 1.05], wob=.12); timber(K, [L(x_, y - .06, 1.34 + .02 * x_) for x_ in np.linspace(-1.30, .62, 6)], .15, .13, (0, 1, 0), gnaw=(1.2, 2), taper=[.7, 1, .9], wob=.16); timber(K, [L(x_, y + .06, 1.34) for x_ in np.linspace(.05, .74, 4)], .15, .13, (0, 1, 0), gnaw=(.3, 2.), taper=[1, .8, .5], wob=.2)
    for x_ in (-1.0, -.42, .36): s_ = .75 if x_ < -.9 else 1; K.line([L(x_, y + .02 + .135 * s_ * a_, 1.34 + .10 * s_ * b_) for a_, b_ in ((1, -.7), (1, .7), (0, 1.1), (-1, .7), (-1, -.7), (0, -1.1), (1, -.7))], .026, 'wkcrust', 5, caps='', bumps=.012, freq=20, seed=int(x_ * 9))
    drift(K, (0, -1.72), .70, .42, .11, n=8, seed=6); drift(K, (.32, -.75), .45, .7, .07, n=7, seed=9); drift(K, (.75, 1.35), .7, .45, .13, n=7, seed=2); tr = K.tree()
    dress(K, tr, [(0, -.35, .15, 10), (-.7, 1.34, .14, 8)], [(0, .62, .14, 9, .013)], [(.02, -.72, .11, WHITE), (.02, .15, .10, ORANGE)], [(0, .35, .2), (.3, 1.34, .18)])
    mussels_on(K, tr, A(L(0, .45, -1.40)), A((.6, .1, -.6)), .12, 9, axis=UP, el=1.4)
    for p, u in ((L(0, .7, -1.2), (1, .2, .3)), (L(0, .85, -.9), (0, -.1, 1))): barnacles_on(K, tr, A(p), unit(A(u, float)), .2, 10, .014)
    done(K, 'wk_anchor', WOOD, dist=.6)

# ---------- cargo and stores ----------
def bole(K, M, L, r, seed):
    """Log of boxwood: grey bark, pale ends."""
    q = np.random.default_rng(seed); n = 6 + seed % 2; a = np.linspace(0, TAU, n + 1); w = 1 + q.uniform(-.09, .09, n + 1); w[-1] = w[0]; bx, by = q.normal(0, .016, 2); rows = []
    for t in (0, .035, .5, .965, 1) if seed % 4 == 1 else (0, .04, .96, 1): s = .92 if t in (0, 1) else 1; b = 4 * t * (1 - t); rows.append([(math.cos(z) * r * w[i] * s + bx * b, math.sin(z) * r * w[i] * s * .95 + by * b, (t - .5) * L) for i, z in enumerate(a)])
    v = q.uniform(.78, 1.12); K.hue = (v, v * q.uniform(.95, 1), v * q.uniform(.88, .98)); K.skin(rows, 'wkwood', tube=True, M=M, size=1.1); c = q.uniform(.50, .85); K.hue = (c, c * .93, c * .82)
    for j in (0, -1): P = [rows[j][i] for i in range(n)]; f = list(range(n)); K.spot = ('rings', 0); o = q.uniform(-.06, .06, 2); K.raw(P, [f if j == -1 else f[::-1]], 'wksea', 1, [(.5 + o[0] + p[0] / r * .44, .5 + o[1] + p[1] / r * .44) for p in P], M)
    K.spot = None; K.hue = (1, 1, 1)
@model
def wk_logs():
    K = W(51); q = np.random.default_rng(3); parts, dims = [], []
    for row, n in enumerate((9, 8, 8, 6)):
        for i in range(n): L, r = q.uniform(.8, 1.2), q.uniform(.045, .070); dims.append((L, r)); parts.append((row, i, n))
    for i in range(9): dims.append((q.uniform(.75, 1.15), q.uniform(.04, .068)))
    Ms = [T((i - (n - 1) / 2) * .150 + q.uniform(-.01, .01), -.02 + .08 + row * .16, q.uniform(-.10, .10), 0, q.uniform(-.10, .10) * (1 + row * .5), 0) for row, i, n in parts] + [T(x, .32 + .1 * k, z, 0, t) for k, (x, z, t) in enumerate(((-1.05, .3, .5), (1.0, -.2, .3), (1.25, .45, 1.1), (-1.15, -.6, 1.9), (.4, .95, 1.4), (-.35, .85, 1.9), (.95, .8, .5), (.2, 1.15, 1.2), (-1.35, .1, .2)))]
    pts = lambda L, r: [(math.cos(i / 8 * TAU) * r, math.sin(i / 8 * TAU) * r, s * L / 2) for i in range(8) for s in (-1, 1)]; out = settle([(pts(L, r), M, r * r * L * 900) for (L, r), M in zip(dims, Ms)], 150, [((.12, .5, 1.6), T(-.82, .1, 0, 0, 0, .15)), ((.12, .5, 1.6), T(.82, .1, 0, 0, 0, -.15))], floor=-.035, friction=.9)
    for i, ((L, r), M) in enumerate(zip(dims, out)): bole(K, M, L, r, i)
    for s in (-1, 1): timber(K, [(s * (.80 + .16 * t * t), -.35 + .95 * t, .25) for t in np.linspace(0, 1, 5)], .17, .15, (s, .1, 0), gnaw=(0, 1.4 if s > 0 else 1.1), taper=[1, 1, .8], wob=.16); timber(K, [(s * (.80 + .14 * t * t), -.35 + .62 * t, -.42) for t in np.linspace(0, 1, 4)], .17, .15, (s, .1, 0), gnaw=(0, 1.3), taper=[1, 1, .8], wob=.16)
    drift(K, (-.35, -.55), .8, .35, .16, n=7, seed=4); drift(K, (.75, .35), .5, .6, .10, n=6, seed=7)
    dress(K, K.tree(), [(.12, .1, .17, 10), (-.55, -.2, .13, 7)], [(.35, -.25, .16, 9, .011), (-.2, .3, .15, 8, .010)], [(-.15, -.2, .10, WHITE)], [(.5, .2, .17)]); done(K, 'wk_logs', {'wkwood': seawood(14, .5, .35, pale=1.1)}, dist=.5, samples=64)
@model
def wk_chest():
    K = W(52); ru = K.r.uniform; w, h, d = 1.04, .46, .50; M = T(0, -.10, 0, .05, .0, -.055); at = lambda *p: M @ V(*p); D = M.to_3x3()
    def board(a, b, wd, th, up, **k): timber(K, [at(*(lerp(p, q_, t) for p, q_ in zip(a, b))) for t in (0, .5, 1)], wd, th, D @ V(*up), ring='plank', **{'gnaw': (.35, .35), 'wob': .07, **k})
    for i, y in enumerate((.08, .235, .39)):
        board((-w / 2, y, d / 2), (w / 2, y, d / 2), .152, .032, (0, 0, 1), gnaw=(.35, 1.2) if i == 2 else (.35, .35)); board((-w / 2, y, -d / 2), (w / 2, y, -d / 2), .152, .032, (0, 0, -1))
        for s in (-1, 1): board((s * w / 2, y, -d / 2 + .02), (s * w / 2, y, d / 2 - .02), .150, .030, (s, 0, 0))
    X = [[at(x * (w / 2 - .02), .27 + .06 * x - .10 * z + .03 * math.sin(x * 5 + z * 3), z * (d / 2 - .02)) for x in np.linspace(-1, 1, 7)] for z in np.linspace(-1, 1, 5)]; sand(K, X, flip=True)
    R = M @ T(0, h + .02, -d / 2 - .01, -1.92)  # lid, thrown back on its hinges
    n = 6; a = np.linspace(-.02, PI + .02, n + 1); arc = [(.16 * max(0, math.sin(t)) ** .8, d / 2 - (d / 2 + .02) * math.cos(t)) for t in a]
    for i in range(n): (y0, z0), (y1, z1) = arc[i], arc[i + 1]; ny, nz = z1 - z0, -(y1 - y0); timber(K, [R @ V(x, (y0 + y1) / 2, (z0 + z1) / 2) for x in np.linspace(-w / 2 - .02, w / 2 + .02, 3)], math.hypot(y1 - y0, z1 - z0) * 1.02, .026, R.to_3x3() @ V(0, abs(ny), nz if ny > 0 else -nz), ring='plank', gnaw=(.35, .35 if i != 2 else 1.6), wob=.05)
    for s in (-1, 1): K.raw([tuple(R @ V(s * (w / 2 - .01), y, z)) for y, z in arc], [list(range(n + 1)), list(range(n + 1))[::-1]], 'wkwood', .6, [(z / TEX + .2, y / TEX + .2) for y, z in arc])
    for x in (-.36, .36):  # iron straps
        K.line([R @ V(x, y + .018, z) for y, z in [arc[0], *[(q0 * 1.04, q1) for q0, q1 in arc[1:-1]], arc[-1]]], .034, 'wkcrust', 5, bumps=.010, freq=18, flat=.32, seed=int(x * 9), up=R.to_3x3() @ V(0, .1, -1)); K.line([at(x, h - .02, d / 2 + .02), at(x, .26, d / 2 + .024), at(x, .12, d / 2 + .02)], .030, 'wkcrust', 5, bumps=.009, freq=18, flat=.35, seed=int(x * 7), up=D @ V(0, 0, 1))
    K.ball2(at(.42, .36, d / 2 + .02), (.055, .075, .020), 'wkcrust', 7, 4, .22, 16, 4)
    for s in (-1, 1): K.line([at(s * (w / 2 + .02), .28 + .05 * math.cos(t), .10 * math.sin(t)) + V(s * .045 * math.cos(t / 2) ** 2, 0, 0) for t in np.linspace(-PI * .8, PI * .8, 8)], .013, 'wkcrust', 5, bumps=.006, freq=25)
    # silk that was folded in the chest and slid over the front edge: really dropped there
    def hit(X):
        y, z = X[..., 1], X[..., 2]; bed = .285 + .06 * X[..., 0] - .10 * z; w = z < d / 2 - .02; y[w] = np.maximum(y[w], bed[w]); w = z > d / 2 + .02; y[w] = np.maximum(y[w], .13); dz, dy = z - d / 2, y - .435; q = np.hypot(dz, np.maximum(dy, 0)); in_ = (q < .040) & (y > .10); up = in_ & (dy > 0); s = np.maximum(q, 1e-4); z[up] = d / 2 + (dz / s * .040)[up]; y[up] = .435 + (dy / s * .040)[up]; sd = in_ & (dy <= 0); z[sd] = d / 2 + np.where(dz[sd] >= 0, .040, -.040)
    def silk(x0, x1, col, seed, back, rows, nu, waves, lu=.040, lv=.040):
        """rows = (from the sand up to the edge, hanging outside). The first row lies under the sand, the row on the edge is held there."""
        r = np.random.default_rng(seed); a, b = rows; nv = a + b; u = np.linspace(0, 1, nu + 1); amp = .30 * (x1 - x0) / waves * math.sqrt(max(.05, (lu * nu / (x1 - x0)) ** 2 - 1)); X = np.zeros((nv + 1, nu + 1, 3)); w = lambda j: np.sin(u * waves * TAU + .5 * math.sin(j * .35 + seed)) + .35 * np.sin(u * waves * 2.3 * TAU + seed + j * .1)
        for j in range(nv + 1):
            x = lerp(x0, x1, u) + .012 * math.sin(j * .5 + seed) + r.uniform(-.003, .003, nu + 1)
            if j <= a: t_ = j / a; X[j] = np.stack([x, lerp(.292, .484, t_) + .05 * math.sin(t_ * PI) + amp * w(j) * (.4 + .6 * math.sin(t_ * PI)), np.full(nu + 1, lerp(back, d / 2, t_))], -1)
            else: X[j] = np.stack([x + (x - (x0 + x1) / 2) * .012 * (j - a), np.full(nu + 1, .484 - (j - a) * lv * .92), d / 2 + .055 + amp * w(j) * .9 + r.uniform(-.003, .003, nu + 1)], -1)
        X = drape(X, lu, lv, hit, steps=150, it=7, bend=.04, pin=np.s_[[0, a]]); n = noise3(X, 9, seed)[..., None]; C = A(rgb(col)) * (.70 + .5 * n) * (1 - .30 * np.linspace(0, 1, nv + 1)[:, None, None] ** 2); K.skin([[at(*p) for p in q] for q in X], 'wkcloth', [[(i * lu / .30, j * lv / .30) for i in range(nu + 1)] for j in range(nv + 1)], tone=C, flip=True)
    v0 = len(K.v); silk(-.36, .02, '#8b7754', 1, -.10, (10, 9), 17, 4.2); silk(.09, .28, '#6d4d42', 3, -.02, (9, 5), 10, 2.6); K.pins += list(range(v0, len(K.v)))
    drift(K, (.05, .42), .75, .35, .12, n=7, seed=3); drift(K, (-.55, .0), .35, .5, .16, n=6, seed=5)
    dress(K, K.tree(), [(.42, -.20, .10, 7), (-.50, .1, .09, 6)], [(.50, .16, .08, 8, .009)], [(.44, .02, .07, WHITE)]); done(K, 'wk_chest', WOOD, dist=.4, samples=64, sand=(.03, .4))

def handle(K, M, pts, r, hue, spot=('grit', .42)): K.spot = spot; K.hue = tuple(hue); K.line([M @ V(*p) for p in pts], r, 'wksea', 6, caps='', size=2); K.spot = None; K.hue = (1, 1, 1)
JUG = [(0, .004), (.050, 0), (.058, .004), (.054, .014), (.066, .035), (.088, .075), (.0955, .110), (.088, .145), (.066, .175), (.043, .196), (.036, .212), (.0355, .232), (.042, .243), (.041, .251), (.034, .254), (.028, .240), (.027, .20), (0, .19)]
def bartmann(K, M, s=1., n=18, hue=rgb('#80573a'), hue2=rgb('#b09a80')):
    """Brown Rhineland jug with a bearded face on the neck and a shield on the belly (front = +z)."""
    def face(X):
        X = X.copy(); x, y, z = X[..., 0] / s, X[..., 1] / s, X[..., 2]; X[..., 2] += (z > 0) * (np.hypot(x, z / s) > .03) * s * (.012 * np.exp(-((y - .184) / .013) ** 2 - (x / .024) ** 2) + .009 * np.exp(-((y - .214) / .010) ** 2 - (x / .010) ** 2) + .006 * np.exp(-((y - .105) / .024) ** 2 - (x / .026) ** 2)); return X
    def col(X): t = noise3(X, 30 / s, 3)[..., None]; return mix(A(hue) * (.72 + .5 * t), A(hue2), st(noise3(X, 9 / s, 8), .62, .85) * .7)
    K.spot = ('grit', .42 * s); K.turn([(r * s, y * s) for r, y in JUG], 18, 'wksea', M, spin=-PI / 2, tone=dark(col, 15), dent=face, size=2); handle(K, M, [(0, .236 * s, -.036 * s), (0, .240 * s, -.066 * s), (0, .215 * s, -.088 * s), (0, .180 * s, -.086 * s), (0, .150 * s, -.082 * s)], .010 * s, hue)
def dark(f, frm): return lambda X: np.where(np.arange(len(X))[:, None, None] >= frm, .22, 1.) * f(X)
def potcol(h, f=1.): h = A(rgb(h)); return lambda X: h * (.68 + .55 * noise3(X, 26 * f, 5) * .6 + .55 * noise3(X, 8 * f, 6) * .4)[..., None]
@model
def wk_jars():
    K = W(53); bartmann(K, T(-.13, -.035, .10, .10, .25, -.16), 1.12); g = ('grit', .42)
    M = T(.22, .015, -.08, .0, -.6, 0) @ T(0, .055, 0, 1.30, 0, 0)  # grey jug with blue, on its side
    blue = lambda X: mix(rgb('#8f8f88'), rgb('#2f4569'), np.maximum(st(-np.abs(X[..., 1] - .094), -.026, -.016) * (np.sin(np.arctan2(X[..., 2], X[..., 0]) * 4) > -.3), st(-np.abs(X[..., 1] - .204), -.014, -.008))) * (.78 + .4 * noise3(X, 22, 5))[..., None]; K.spot = g; K.turn([(r * 1.1, y * 1.1) for r, y in ((0, .004), (.044, 0), (.050, .006), (.045, .016), (.075, .050), (.088, .085), (.082, .118), (.058, .148), (.047, .165), (.046, .200), (.051, .212), (.045, .218), (.038, .200), (.036, .165), (0, .155))], 17, 'wksea', M, tone=dark(blue, 12), size=2); handle(K, M, [(0, .215, -.045), (0, .220, -.080), (0, .190, -.100), (0, .150, -.092), (0, .125, -.085)], .010, rgb('#85857f'))
    M2 = T(.02, -.09, -.24, -.12, 0, .14); K.spot = g; K.turn([(0, .004), (.072, 0), (.116, .075), (.126, .14), (.118, .20), (.094, .245), (.084, .262), (.095, .276), (.097, .288), (.086, .290), (.078, .268), (.09, .22)], 18, 'wksea', M2, bumps=.003, freq=14, tone=potcol('#7a6048'), size=2)
    for t in (0, PI): R = M2 @ T(0, 0, 0, 0, t); handle(K, R, [(.088, .255, -.02), (.118, .262, -.012), (.134, .24, 0), (.124, .20, .008)], .010, rgb('#6f563e'))
    sand(K, [[M2 @ V(*p) for p in ring_(r, .245, 8, .01)] for r in (.001, .05, .083)])
    M3 = T(-.36, .015, -.10, .35, .8, .55); K.spot = g; K.turn([(0, .025), (.045, .028), (.082, .052), (.097, .088), (.090, .122), (.074, .142), (.078, .158), (.086, .164), (.080, .168), (.070, .15), (.082, .115), (.085, .08), (.06, .045), (0, .038)], 17, 'wksea', M3, bumps=.002, tone=potcol('#7f5140'), size=2)  # red cooking pot on three feet, tipped over
    for t in (0, TAU / 3, TAU * 2 / 3): K.spot = g; K.hue = rgb('#76493a'); K.line([M3 @ V(math.cos(t) * .06, .05, math.sin(t) * .06), M3 @ V(math.cos(t) * .085, -.012, math.sin(t) * .085)], [.018, .010], 'wksea', 6, size=2)
    handle(K, M3, [(.085, .150, 0), (.120, .160, 0), (.128, .125, 0), (.092, .10, 0)], .010, rgb('#76493a'))
    # the broken one, with its sherds
    M4 = T(.10, -.05, .33, -.35, .5, .3); n = 16; a = np.linspace(0, TAU, n + 1); pr = A(JUG[1:10]) * 1.15; top = .13 + .045 * np.sin(a * 2 + .5) + .018 * np.sin(a * 7) + .012 * np.sin(a * 11 + 2); top[-1] = top[0]; O, I = [], []
    for t in np.linspace(0, 1, 6): yy = t * top; r = np.interp(yy, pr[:, 1], pr[:, 0]); O.append(np.stack([np.cos(a) * r, yy, -np.sin(a) * r], -1)); I.append(np.stack([np.cos(a) * (r - .007), np.maximum(yy, .012), -np.sin(a) * (r - .007)], -1))
    P = A(O + I[::-1]); C = potcol('#8f6a48')(P); C[6:] = A(rgb('#a89a86')) * .8; C[5] = C[6] = A(rgb('#c4b8a4')); K.spot = g; K.skin(P, 'wksea', [[(i / n * .62 / 2, j * .03 / 2) for i in range(n + 1)] for j in range(12)], solid=True, M=M4, tone=C)
    sand(K, [[M4 @ V(*p) for p in ring_(r, .055, 9, .006)] for r in (.001, .05, .072)])
    for i, (x, z, t, sz) in enumerate(((.30, .30, .4, .055), (.24, .44, 2., .042), (-.05, .46, 1.2, .05), (.36, .16, 3., .038), (-.26, .34, 4., .036))):
        m = 6; S_ = T(x, .012, z, K.r.uniform(-.3, .3), t, K.r.uniform(-.3, .3)); ang = np.sort(K.q.uniform(0, TAU, m) * .35 + np.arange(m) / m * TAU * .9); rr = sz * K.q.uniform(.75, 1.2, m); top_ = [(math.cos(g_) * r_, .012 - r_ * r_ * 4, math.sin(g_) * r_) for g_, r_ in zip(ang, rr)]; bot = [(p[0] * .96, p[1] - .008, p[2] * .96) for p in top_]; K.spot = g; K.hue = rgb('#8f6a48'); K.raw([(0, .016, 0)] + top_, [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)], 'wksea', 1, [(p[0] / 2, p[2] / 2) for p in [(0, 0, 0)] + top_], S_); K.hue = rgb('#b7a992'); K.raw(top_ + bot, [[j, (j + 1) % m, m + (j + 1) % m, m + j] for j in range(m)], 'wksea', 1, [(p[0] / 2, p[2] / 2) for p in top_ + bot], S_)
    K.spot = None; K.hue = (1, 1, 1); drift(K, (.0, -.05), .55, .45, .055, n=9, seed=3)
    dress(K, K.tree(), [(-.12, .02, .055, 6), (.05, -.27, .05, 5)], [(-.36, -.1, .07, 8, .006), (.22, -.05, .07, 7, .006), (-.10, .16, .05, 6, .005)]); done(K, 'wk_jars', {'wksea': seastuff(3, .3, 9)}, dist=.3, samples=64, sand=None)

def staves(K, M, L, R, r, n=16, top=None, rows=3, skip=(), th=.018, inner=False):
    """Standing cask of separate staves. top(i) = how much of stave i is left (0..1); inner = the inside can be seen."""
    for i in range(n):
        if i in skip: continue
        a0, a1 = (i + .04) / n * TAU, (i + .96) / n * TAU; hi = top(i) if top else 1; ys = np.linspace(0, L * hi, rows + 1); jig = K.q.normal(0, .004); rad = lambda y: r + (R - r) * math.sin(PI * min(1, max(0, y / L))) ** .9 + jig; X = []; U = []; o = K.q.random() * .5; u0 = K.q.random() * .3; v = K.r.uniform(.72, 1.12); jag = K.q.uniform(-.05, .03, 5)
        for j, y in enumerate(ys):
            q = rad(y); b = .8 if j in (0, rows) else 1; am = (a0 + a1) / 2; ha = (a1 - a0) / 2 * b; X.append([(math.cos(am + e * ha) * (q + d), y + (jag[k] if j == rows and hi < 1 else 0), -math.sin(am + e * ha) * (q + d)) for k, (e, d) in enumerate(((-1, -th), (-1, 0), (1, 0), (1, -th), (-1, -th)))][:5 if inner else 4]); U.append([(u0 + y / TEX, o + g) for g in (0, .012, .08, .092, .16)][:5 if inner else 4])
        X = A(X); f = np.cross(X[1, 2] - X[1, 1], X[2, 1] - X[1, 1]) @ A((math.cos(am), 0, -math.sin(am))) < 0; K.skin(X, 'wkwood', U, flip=f, M=M, var=v)
        if hi < 1: q = [tuple(p) for p in X[-1][:4]]; fc = [0, 1, 2, 3]; K.raw(q, [fc if np.cross(A(q[1]) - q[0], A(q[2]) - q[0])[1] > 0 else fc[::-1]], 'wkwood', v * .8, [(.2, .2), (.2, .22), (.26, .22), (.26, .2)], M)
def head(K, M, r, y, gone=(), n=4):
    w = 2 * r / n
    for i in range(n):
        if i in gone: continue
        x = -r + w * (i + .5); q = lambda e: math.sqrt(max(0, r * r - e * e)); xs = [x - w / 2 + .003, x, x + w / 2 - .003]; P = [(e, 0, q(e)) for e in xs] + [(e, 0, -q(e)) for e in xs[::-1]]; o = K.q.random(2) * .5; uv = [(p[2] / TEX + .3 + o[0] * .2, p[0] / TEX + .3 + o[1] * .2) for p in P]; f = [0, 1, 2, 3, 4, 5]; K.raw([(p[0], y + .010, p[2]) for p in P] + [(p[0], y - .010, p[2]) for p in P], [f, [11 - k for k in f]] + [[k, 6 + k, 6 + (k + 1) % 6, (k + 1) % 6] for k in f], 'wkwood', K.r.uniform(.7, 1.), uv * 2, M)
def hoop(K, M, r, y, n=11, w=.022, arc=(0, TAU), seed=1): K.line([M @ V(math.cos(a) * r, y + .006 * math.sin(a * 3 + seed), -math.sin(a) * r) for a in np.linspace(*arc, n + 1)], w, 'wkcrust', 4, bumps=.008, freq=22, flat=.45, seed=seed, caps='' if arc == (0, TAU) else 'ab', up=M.to_3x3() @ V(math.cos(arc[0]), 0, -math.sin(arc[0])))
@model
def wk_barrels():
    K = W(54); ru = K.r.uniform; M1 = T(-.62, -.24, -.30, .10, .3, -.09); tops = [ru(.72, .97) for i in range(16)]; tops[4] = .50; tops[5] = .56; tops[12] = .60; staves(K, M1, .80, .305, .255, top=lambda i: tops[i], inner=True); hoop(K, M1, .305, .36, seed=3); hoop(K, M1, .300, .50, arc=(.6, 4.9), seed=5); sand(K, [[M1 @ V(*p) for p in ring_(r_, .42, 11, .02)] for r_ in (.001, .15, .285)])
    M2 = T(.45, .15, -.42, 0, .5) @ T(0, 0, 0, PI / 2 + .06) @ T(0, -.40, 0); staves(K, M2, .80, .30, .25); head(K, M2, .245, .765); hoop(K, M2, .268, .70, seed=7); hoop(K, M2, .298, .50, seed=8, arc=(-.6, 3.6)); hoop(K, M2, .268, .09, seed=9)
    M3 = T(-.38, .10, .62, 0, -.75) @ T(0, 0, 0, PI / 2 - .10) @ T(0, -.27, 0); staves(K, M3, .54, .205, .170, n=13, rows=3, skip=(3, 4), inner=True); hoop(K, M3, .182, .46, n=11, seed=4, w=.018); hoop(K, M3, .182, .07, n=11, seed=6, w=.018); head(K, M3, .162, .51, gone=(1,))
    c = (.56, .60); head(K, T(c[0] - .20, .035, c[1] - .06, .10, .5, .05), .23, .0, gone=(2,))  # the burst one, its staves slid down in a fan
    for i in range(13):
        L = .74
        if i < 10: t = (i - 4.5) / 4.5; R = T(c[0] + .30 + t * .10, .03 + .022 * (i % 2), c[1] + t * .43 + .05, ru(-.02, .05), PI / 2 - t * .55 + ru(-.06, .06), ru(-.12, .12))
        else: x, z, a = ((-.02, .46, .2), (.12, -.38, 1.1), (.62, .12, .1), (-.45, .25, .9))[i - 10]; R = T(c[0] + x, .045 + (.05 if i in (10, 12) else 0), c[1] + z, ru(-.05, .08), a, ru(-.3, .3))
        timber(K, [R @ V(0, .05 * (1 - (2 * t - 1) ** 2) * (1 if i % 3 else -1) + (.0 if i % 3 else .035), (t - .5) * L) for t in np.linspace(0, 1, 4)], .098, .020, R.to_3x3() @ V(0, 1, 0), ring='plank', gnaw=(.35, 1.2 if i % 4 == 1 else .35), wob=.12)
    hoop(K, T(c[0] - .22, .075, c[1] + .02, .10, 0, .08), .29, .0, seed=11, w=.018); hoop(K, T(c[0] - .32, .025, c[1] + .30, -.05, 1, .05), .26, 0, arc=(0, 4.2), seed=12, w=.018)
    drift(K, (-.60, -.15), .55, .5, .10, n=7, seed=1); drift(K, (.35, -.70), .7, .5, .16, n=7, seed=2); drift(K, (1.02, .85), .5, .5, .09, n=6, seed=5)
    dress(K, K.tree(), [(.35, -.35, .14, 10), (-.38, .62, .10, 7)], [(.6, -.5, .15, 9, .011), (-.85, -.40, .10, 6, .010)], [(.52, -.28, .09, WHITE)], [(.25, -.55, .18), (.8, .65, .14)]); done(K, 'wk_barrels', WOOD, dist=.5, samples=64)
POT = [(.0, -.155), (.075, -.145), (.140, -.100), (.180, -.020), (.186, .060), (.186, .085), (.205, .098), (.204, .108), (.180, .100), (.176, .055), (.168, -.020), (.128, -.092), (.07, -.13), (0, -.138)]
def patina(a='#788a7e', b='#a0ad9e', dark='#51483b', f=1., k=.85): return lambda X: mix(mix(rgb(a), rgb(b), st(noise3(X, 15 * f, 4) * .6 + noise3(X, 45 * f, 5) * .4, .35, .70)), rgb(dark), st(noise3(X, 9 * f, 9) * .65 + noise3(X, 40 * f, 7) * .35, .42, .27) * k)
@model
def wk_bricks():
    K = W(55); q = np.random.default_rng(5); w, h, d = .178, .042, .083; pts = [(x * w / 2, y * h / 2, z * d / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; Ms = []
    for i in range(36): r = i // 12; c = i % 12; Ms.append(T(-.30 + (c % 4) * .20 + (.07 if r % 2 else 0) + q.uniform(-.03, .03), .03 + r * .085 + q.uniform(0, .02), -.20 + (c // 4) * .12 + q.uniform(-.02, .02), q.uniform(-.25, .25), q.uniform(-.5, .5), q.uniform(-.25, .25)))
    Ms += [T(q.uniform(-.55, .40), .50 + .05 * i, q.uniform(-.35, .15), q.uniform(-1, 1), q.uniform(0, 3), q.uniform(-1, 1)) for i in range(26)]; C = T(.33, .115, .27, .42, .3, -.50); hull = [(math.cos(t) * r, y, math.sin(t) * r) for r, y in POT[1:8] for t in np.linspace(0, TAU, 12)[:-1]]
    for M in settle([(pts, M, 1.2) for M in Ms], 190, floor=-.03, friction=.85): brick(K, M, hue=(.60, .44, .24) if q.random() < .78 else (.36, .21, .12))
    drift(K, (-.1, -.1), .8, .6, .07, n=9, seed=4)
    def dent(X): X = X.copy(); k = .026 * np.exp(-((X[..., 0] - .15) ** 2 + X[..., 1] ** 2 + (X[..., 2] - .08) ** 2) / .004); X[..., 0] -= k; X[..., 2] -= k * .5; return X
    K.spot = ('grit', .6); K.turn(POT, 17, 'wksea', C, tone=patina(), dent=dent, size=2); K.hue = rgb('#879486')
    for s in (-1, 1): K.ball2(C @ V(s * .190, .075, 0), (.022, .03, .025), 'wksea', 6, 4, size=2)
    K.spot = None; K.hue = (1, 1, 1); K.line([C @ V(.20 * math.cos(t), .085 + .02 * math.sin(t * 2) + .05 * math.sin(t), .20 * math.sin(t)) for t in np.linspace(0, PI, 11)], .011, 'wkcrust', 5, bumps=.007, freq=26); sand(K, [[C @ V(*p) for p in ring_(r, -.03, 9, .012)] for r in (.001, .10, .166)])
    dress(K, K.tree(), [(-.25, -.1, .09, 8), (.12, -.22, .07, 6)], [(-.1, .1, .10, 7, .008)], [(-.05, .0, .07, ORANGE)], [(-.4, .05, .13)]); done(K, 'wk_bricks', {'wkcrust': seairon(3), 'wksea': seastuff(2, .3)}, dist=.35, samples=64, sand=None, angle=128)

def oval(w, h, n=12, k=2.4): return [(math.copysign(abs(math.cos(t)) ** (2 / k), math.cos(t)) * w / 2, math.copysign(abs(math.sin(t)) ** (2 / k), math.sin(t)) * h / 2) for t in np.linspace(0, TAU, n + 1)[:-1]]
def block(K, M, L=.27, w=.17, t=.13, sheaves=1):
    """Rigging block lying on its side: elm shell in slabs, a wheel in every slot, rope in the groove."""
    O = oval(w, L); slab = .030; gap = (t - slab * (sheaves + 1)) / sheaves; pl = lambda X: [[(p[1] / .8, p[0] / .8 + (.0 if i in (1, 2) else .02)) for p in r] for i, r in enumerate(X)]
    for i in range(sheaves + 1):
        z0 = -t / 2 + i * (slab + gap); o0, o1 = i == 0, i == sheaves; rings = [(.80 if o0 else .97, z0), (1, z0 + (.012 if o0 else .003)), (1, z0 + slab - (.012 if o1 else .003)), (.80 if o1 else .97, z0 + slab)]; X = [[(x * s, y * s, z) for x, y in O + O[:1]] for s, z in rings]; K.skin(X, 'wkwood', pl(X), tube=True, M=M, var=K.r.uniform(.8, 1.))
        for r, f in ((X[0], -1), (X[-1], 1)): K.raw(r[:-1], [list(range(len(O)))[::f]], 'wkwood', .9, [(p[1] / .8 + .3, p[0] / .8 + .3) for p in r[:-1]], M)
    for i in range(sheaves):
        z0 = -t / 2 + slab + i * (slab + gap); K.hue = (.62, .58, .52); K.line([M @ V(0, 0, z0 + .003), M @ V(0, 0, z0 + gap / 2), M @ V(0, 0, z0 + gap - .003)], [.066, .061, .066], 'wkwood', 12, caps='', size=.8); K.hue = (.8, .78, .74)
        for s in (-1, 1): K.box(w * .5, .045, gap + .004, 'wkwood', M @ T(0, s * (L / 2 - .030), z0 + gap / 2), .0, .7)
    K.hue = (1, 1, 1); K.ball2(M @ V(0, 0, t / 2 + .004), (.022, .022, .012), 'wkcrust', 7, 4, .2, 30); P = [(x * 1.06, y * 1.05) for x, y in oval(w, L, 18)]; K.rope([M @ V(x, y, 0) for x, y in P[2:17]], .014, n=5, up=M.to_3x3() @ V(0, 0, 1), caps='ab')
@model
def wk_blocks():
    K = W(56); block(K, T(-.28, .055, .10, -PI / 2 + .12, .5, 0), .28, .175, .135); block(K, T(.02, .09, -.22, -PI / 2 + .35, -.7, .1), .33, .20, .20, 2)
    M = T(.30, .035, .20, -PI / 2 + .10, .3, 0); O = oval(.19, .215, 16, 2.2); X = [[(x * s, y * s, z) for x, y in O + O[:1]] for s, z in ((.70, -.045), (.93, -.032), (1, -.012), (1, .012), (.93, .032), (.70, .045))]; K.skin(X, 'wkwood', [[(p[1] / .8, p[0] / .8) for p in r] for r in X], tube=True, M=M); K.raw(X[-1][:-1], [list(range(16))], 'wkwood', 1, [(p[1] / .8, p[0] / .8) for p in X[-1][:-1]], M)
    for a in (PI / 2 + PI, PI / 6, PI * 5 / 6):  # three eyes of the deadeye
        c = (math.cos(a) * .046, math.sin(a) * .046); K.hue = (.09, .07, .06); K.raw([(c[0] + math.cos(t) * .019, c[1] + math.sin(t) * .019, .0455) for t in np.linspace(0, TAU, 11)[:-1]], [list(range(10))], 'wkwood', 1, [(.5 + .01 * i, .5) for i in range(10)], M); K.hue = (.85, .82, .78); K.torus(.0195, .004, 'wkwood', M @ T(c[0], c[1], .0445, PI / 2), 10, 4)
    K.hue = (1, 1, 1); K.line([M @ V(x * 1.02, y * 1.02, 0) for x, y in oval(.20, .225, 20, 2.2)] + [M @ V(.102, 0, 0)], .017, 'wkcrust', 5, bumps=.007, freq=26, caps='', flat=.6); K.line([M @ V(0, -.115, 0), M @ V(.01, -.19, .0), M @ V(-.015, -.31, -.01)], [.02, .018, .014], 'wkcrust', 6, bumps=.008, freq=22)
    q = K.q  # rope gone stiff
    for k, (R, y, n) in enumerate(((.20, .018, 17), (.165, .020, 14), (.20, .052, 17), (.186, .086, 16))): K.rope(n=5, pts=[T(.02, 0, .52) @ V(math.cos(t) * R * (1.08 + .02 * math.sin(3 * t + k)), y + .006 * math.sin(t * 2 + k), math.sin(t) * R * (.95 + .02 * math.sin(2 * t + k))) for t in np.linspace(0, TAU, n + 1)], r=.0185, hue=tuple(A((.60, .53, .41)) * q.uniform(.75, 1.1)), up=(0, 1, 0))
    K.rope([(.02 + .22 * math.cos(t), .088 * (1 - t * .9) + .012, .52 + .19 * math.sin(t)) for t in np.linspace(0, .9, 5)] + [(.10, .012, .74), (.04, .010, .80), (-.05, .010, .845), (-.14, .010, .865), (-.24, .010, .85), (-.33, .006, .80)], .0185, None, n=5, caps='ab', up=(0, 1, 0)); K.spot = None; K.hue = (1, 1, 1)
    drift(K, (.0, .05), .55, .55, .045, n=9, seed=9); dress(K, K.tree(), [(.02, -.25, .06, 7), (-.12, .50, .05, 5)], [(-.30, .12, .08, 8, .007), (.31, .22, .06, 6, .006)]); done(K, 'wk_blocks', {'wkwood': seawood(18, .45, .4), 'wkcrust': seairon(5), 'wksea': seastuff(5, .4)}, dist=.3, samples=64, sand=(.02, .4), angle=128)

def shoe(K, M, seed=1, left=1):
    """Low leather shoe with open sides, straps and a stacked heel; toe = +z."""
    L = .262; rows = 14; cols = 13; X = []
    for i, t in enumerate(np.linspace(0, 1, rows)):
        z = (t - .5) * L; w = float(np.interp(t, (0, .04, .15, .35, .5, .68, .84, .94, 1), (.012, .024, .031, .028, .032, .044, .042, .031, .010))); cx = left * .008 * math.sin(t * PI) + left * .006 * t; top = float(np.interp(t, (0, .04, .12, .3, .42, .55, .7, .85, .95, 1), (.052, .068, .072, .050, .046, .066, .050, .036, .026, .014))); y0 = .024 - .016 * float(st(t, .20, .42)) + .010 * float(st(t, .85, 1)); op = 1 - float(st(t, .46, .60)); row = []
        for j, u in enumerate(np.linspace(-1, 1, cols)):
            a = abs(u); s = 1 if u > 0 else -1; cl = (s * w * min(1.04, math.sin(a * PI / 2) ** .75), y0 + (top - y0) * max(0, math.cos(a * PI / 2)) ** .62); k = [(0, .008), (.55, .010), (.80, .022), (.90, .70), (.97, 1.), (1.03, .55), (1.0, 0)]; q = a * 6; m = min(5, int(q)); f = q - m; ox = lerp(k[m][0], k[m + 1][0], f) * w * s; oy = lerp(k[m][1], k[m + 1][1], f); ho = y0 + (oy if a > .4 else 0) * (top - y0) + (.006 if a <= .4 else 0); row.append((cx + lerp(cl[0], ox, op), lerp(cl[1], ho, op), z))
        X.append(row)
    X = A(X); X = X + (rough(X, 26, seed) * .0035)[..., None] * A((1, .8, 0)); K.spot = ('hide', .30); h = A(rgb('#54402f')); t = noise3(X, 30, seed)[..., None]; K.skin(X, 'wksea', M=M, flip=True, tone=h * (.7 + .7 * t), size=2); K.hue = tuple(h * .55)
    so = [(p[0][0] * 1.03, p[0][2]) for p in X] + [(p[-1][0] * 1.03, p[-1][2]) for p in X[::-1]]; hy = [(.026 if i < 4 else .010 if i > 6 else .016) for i in range(rows)]; hy = hy + hy[::-1]; n = len(so); K.raw([(x, y + .002, z) for (x, z), y in zip(so, hy)] + [(x, y - .008, z) for (x, z), y in zip(so, hy)], [[i, (i + 1) % n, n + (i + 1) % n, n + i][::-1] for i in range(n)] + [list(range(n, 2 * n))], 'wksea', 1, [(z / 2, y / 2) for (x, z), y in zip(so * 2, hy * 2)], M); K.box(.048, .024, .058, 'wksea', M @ T(left * .003, .008, -L / 2 + .036), .004, .8)
    for s in (-1, 1): K.line([M @ V(s * .027, .048, -.045), M @ V(s * .026, .062, -.012), M @ V(s * .008, .073, .014), M @ V(-s * .016 + .004, .070, .026 + .006 * s)], [.010, .0085, .0075, .006], 'wksea', 5, flat=.26, up=M.to_3x3() @ V(s, .6, 0), size=2)
    K.spot = None; K.hue = (1, 1, 1)
@model
def wk_shoes():
    K = W(57); shoe(K, T(-.12, -.004, .06, .03, .35, -.06), 1, 1); shoe(K, T(.09, .030, .02, .06, -.55, 1.22), 2, -1); K.hue = (.95, .90, .84)
    K.turn([(0, -.005), (.068, -.004), (.108, .014), (.124, .024), (.124, .030), (.112, .026), (.070, .010), (.060, .006), (0, .006)], 24, 'wkwood', T(.02, .024, -.24, .16, .2, .10), size=.9, bumps=.002, flat=True); M = T(.26, .012, -.10, .03, -.35, .0); K.hue = tuple(A(rgb('#8c8a84'))); K.spot = ('grit', .3)  # pewter spoon with a fig-shaped bowl
    rows = []
    for t in np.linspace(0, 1, 7): z = lerp(.040, .092, t); w = .0215 * math.sin(PI * min(.98, max(.04, t * .90 + .06))) ** .7; rows.append([(x * w, .0095 * (x * x) - .0035 + (.004 if t > .9 else 0) + (.004 if t < .1 else 0), z) for x in np.linspace(-1, 1, 6)])
    K.skin(rows, 'wksea', M=M, flip=True, size=2); K.skin(A(rows) - A((0, .0018, 0)), 'wksea', M=M, size=2); K.line([M @ V(0, .003, .044), M @ V(0, .005, .02), M @ V(0, .006, -.05), M @ V(0, .006, -.075), M @ V(0, .007, -.082), M @ V(0, .007, -.092)], [.0035, .0036, .0034, .0036, .0062, .003], 'wksea', 6, size=2); K.spot = None; K.hue = (1, 1, 1)
    drift(K, (.02, -.06), .36, .33, .022, n=9, seed=4); dress(K, K.tree(), [(-.07, -.28, .035, 5)], [(.07, -.30, .05, 8, .006)]); done(K, 'wk_shoes', {'wkwood': seawood(20, .35, .5), 'wksea': seastuff(7, .3, 14)}, dist=.2, samples=64, sand=(.01, .35))
@model
def wk_plates():
    K = W(58); q = np.random.default_rng(8); x = z = 0
    def tin(i): c = A(rgb('#83817a')); return lambda X: mix(c * .42, c * 1.15, st(noise3(X + A((0, i * .3, 0)), 34, i) * .6 + noise3(X, 9, i + 3) * .4, .30, .66))
    for i in range(8):
        r = .118 + q.uniform(-.004, .004); x += q.uniform(-.006, .010); z += q.uniform(-.008, .006); M = T(x, -.012 + i * .0088, z, q.uniform(-.03, .03) + .10, q.uniform(0, 6), q.uniform(-.03, .03) + .07); full = i == 7; warp = lambda X: X + np.stack([X[..., 0] * 0, .0022 * np.sin(np.arctan2(X[..., 2], X[..., 0]) * 2 + i) * np.hypot(X[..., 0], X[..., 2]) / r, X[..., 0] * 0], -1); K.spot = ('grit', .30); rim = [(.080, .004), (r - .003, .0135), (r, .016), (r - .001, .0185), (r - .006, .0178), (.080, .0095)]; K.turn(rim + [(.066, .0035), (0, .003)] if full else [(r, .0140), (r - .001, .0185), (.078, .0095)], 22 if full else 15, 'wksea', M, tone=tin(i), dent=warp, size=2, flat=full, pin=True, flip=None if full else False)
    K.hue = (.05, .05, .05); K.line([(x * .3, -.02, z * .3), (x * .8, .048, z * .8)], .083, 'wksea', 12, caps='b'); K.hue = (1, 1, 1); K.spot = ('grit', .30); K.turn([(.060, -.001), (.080, .004), (.112, .0135), (.114, .0165), (.108, .0165), (.078, .0095), (.060, .003), (0, .003)], 22, 'wksea', T(.17, .008, .13, .12, .3, -.25), tone=tin(11), size=2, flat=True); K.spot = None; K.hue = (1, 1, 1); drift(K, (.02, .02), .30, .26, .020, n=8, seed=4); K.ball2((-.085, .055, -.03), (.035, .016, .045), 'wkcrust', 8, 4, .4, 30, 2)
    dress(K, K.tree(), [(-.09, .035, .035, 5)], [(-.05, -.07, .06, 9, .006), (.16, .15, .05, 6, .005)]); done(K, 'wk_plates', {'wksea': seastuff(8, .2, 12), 'wkcrust': seairon(5)}, dist=.15, samples=64, sand=None)
@model
def wk_bell():
    """Ship's bell on its side: crown away from you (-z), mouth towards you, the band for the name on top."""
    K = W(59); M = T(.04, .128, .13, 0, .28) @ T(0, 0, 0, -PI / 2 + .06); pr = [(0, .300), (.045, .298), (.078, .285), (.092, .262), (.097, .235), (.1015, .214), (.1015, .150), (.110, .128), (.120, .090), (.136, .048), (.154, .018), (.160, .004), (.156, 0), (.142, .004), (.126, .030), (.110, .075), (.098, .14), (.09, .22), (.06, .27), (0, .28)]; pat = patina('#6f8276', '#96a696', '#473f33', 1.5, .8); K.spot = ('grit', .7); K.turn(pr, 24, 'wksea', M, tone=lambda X: np.where(np.arange(len(pr))[:, None, None] > 13, .5, 1) * pat(X), size=2)
    for r, y, t in ((.1035, .222, .0035), (.1035, .144, .0040), (.128, .066, .003)): K.hue = rgb('#7c8c80'); K.torus(r, t, 'wksea', M @ T(0, y, 0), 24, 3)
    for t in (0, PI / 2): K.line([M @ T(0, .292, 0, 0, t) @ V(math.cos(g) * .038, math.sin(g) * .052, 0) for g in np.linspace(0, PI, 8)], .011, 'wksea', 6)  # crown: two loops across each other
    K.spot = None; K.hue = (1, 1, 1); K.line([M @ V(.0, .27, .0), M @ V(-.02, .12, .05), M @ V(-.035, .02, .085)], [.010, .011, .012], 'wkcrust', 6, bumps=.006, freq=30); K.ball2(M @ V(-.037, .005, .092), (.030, .034, .030), 'wkcrust', 8, 5, .25, 24)
    # flat band for the name, 130 degrees round, readable from the front: u to the right, v = 0 at the crown side
    X = A([[M @ V(-math.cos(t) * .1032, y, -math.sin(t) * .1032 * -1) for t in np.linspace(PI / 2 - 1.13, PI / 2 + 1.13, 19)] for y in (.206, .158)]); 
    if X[0, 0, 0] > X[0, -1, 0]: X = X[:, ::-1]
    if X[:, :, 1].mean() < .118: X = A([[M @ V(-math.cos(t) * .1032, y, -math.sin(t) * .1032) for t in np.linspace(PI / 2 - 1.13, PI / 2 + 1.13, 19)] for y in (.206, .158)])
    K.hue = (.95, .95, .95); K.hold += tuple(range(len(K.v), len(K.v) + 38)); K.skin(X, 'bellname', [[(i / 18, v) for i in range(19)] for v in (0., 1.)], flip=bool(np.cross(X[0, 10] - X[0, 9], X[1, 9] - X[0, 9])[1] < 0)); K.hue = (1, 1, 1); drift(K, (.0, -.02), .34, .30, .040, n=9, seed=4); tr = K.tree()
    dress(K, tr, [(-.12, .07, .035, 5)], [(.13, .10, .04, 6, .006)]); done(K, 'wk_bell', {'wksea': seastuff(9, .2, 12), 'wkcrust': seairon(5)}, dist=.25, samples=64, sand=None)
@model
def wk_millstone():
    K = W(60); M = T(0, .055, 0, .13, .3, .06); n = 48; a = np.linspace(0, TAU, n + 1); R = .55; h = .10; c = A(rgb('#77736d')); rows = []; tone = []; odd = np.arange(n + 1) % 2
    for r, y in ((R - .02, -h), (R, -h + .02), (R, h - .025), (R - .02, h), (.44, h + .002), (.17, h + .004), (.13, h - .010), (.125, -h)): g = .15 < r < .5; rows.append([(math.cos(t) * r * (1 + .006 * math.sin(t * 7)), y - (.012 if g and odd[i] else 0), -math.sin(t) * r) for i, t in enumerate(a)]); tone.append([c * (.62 if g and odd[i] else 1.) * (.4 if r < .134 else 1) for i in range(n + 1)])
    X = A(rows); X[..., 1] += rough(X, 6, 3) * .010; chip = np.exp(-((X[..., 0] - .50) ** 2 + (X[..., 2] - .22) ** 2) / .012); X[..., 1] -= chip * .06 * (X[..., 1] > 0); X[:, -1] = X[:, 0]; K.spot = ('grit', 1.2); K.skin(X, 'wksea', np.stack([X[..., 0] + X[..., 1] * 1.3, X[..., 2] + X[..., 1] * .9], -1) / 2, solid=True, M=M, tone=A(tone) * (.8 + .4 * noise3(X, 7, 3))[..., None]); K.spot = None
    sand(K, [[M @ V(*p) for p in ring_(r, .03, 8, .015)] for r in (.001, .13)]); drift(K, (-.1, -.42), .7, .45, .15, n=8, seed=2)
    dress(K, K.tree(), [(.32, .28, .14, 11), (-.38, .12, .11, 7)], [(.0, .35, .14, 9, .011), (.30, -.18, .13, 8, .010)], [(-.25, .33, .10, WHITE)], [(.42, .02, .16)]); done(K, 'wk_millstone', {'wksea': seastuff(6, .5, 4)}, dist=.4, sand=None)
@model
def wk_sword():
    """Rapier: the hilt still good, the blade one bar of rust and pebbles."""
    K = W(61); M = T(0, .055, .10, .05, .0, .5); at = lambda *p: M @ V(*p); steel = tuple(A(rgb('#55524f'))); K.spot = ('grit', .25); K.hue = steel  # blade towards -z, pommel at +z
    K.turn([(0, -.030), (.010, -.029), (.021, -.018), (.024, 0), (.020, .017), (.010, .026), (.0, .030)], 10, 'wksea', M @ T(0, 0, .175, PI / 2), size=2); K.hue = tuple(A(rgb('#5a4632'))); g = np.linspace(0, 1, 13); K.line([at(0, 0, lerp(.055, .150, t)) for t in g], [.0125 + .0022 * (i % 2) + .002 * math.sin(t * PI) for i, t in enumerate(g)], 'wksea', 7, size=2); K.hue = steel
    K.line([at(x, .018 * math.copysign(abs(x) ** 1.5, x) * 12, .040) for x in np.linspace(-.105, .105, 9)], [.0085, .0055, .0055, .006, .0085, .006, .0055, .0055, .0085], 'wksea', 6, bumps=.003, freq=60, size=2)  # cross-guard
    for P, r in (([(.0, .012, .175), (.030, .010, .170), (.055, .0, .135), (.062, -.006, .09), (.050, -.004, .055), (.030, 0, .040)], .0050), ([(.012, 0, .035), (.045, .028, .020), (.058, .034, -.010), (.040, .026, -.036), (.010, .006, -.048)], .0048), ([(-.012, 0, .035), (-.045, -.028, .020), (-.058, -.034, -.010), (-.040, -.026, -.036), (-.010, -.006, -.048)], .0048), ([(.030, 0, .040), (.040, -.030, .015), (.022, -.046, -.018), (-.012, -.036, -.040)], .0045)): K.line([at(*p) for p in P], r, 'wksea', 6, bumps=.003, freq=60, size=2)
    K.spot = None; K.hue = (1, 1, 1); z = np.linspace(-.02, -.62, 12); K.line([at(.004 * math.sin(i), .003 * math.cos(i * 2), q) for i, q in enumerate(z)], [.012, .024, .030, .026, .021, .018, .021, .025, .019, .017, .015, .009], 'wkcrust', 7, bumps=.018, freq=22, flat=.7); K.ball2(at(.03, -.02, -.05), (.05, .032, .055), 'wkcrust', 9, 5, .45, 24, 3); K.ball2(at(-.015, .0, -.36), (.045, .026, .05), 'wkcrust', 8, 5, .45, 24, 6)
    drift(K, (0, -.10), .26, .46, .045, n=8, seed=3); dress(K, K.tree(), [(-.01, -.27, .04, 5)], [(.0, -.10, .05, 8, .006)]); done(K, 'wk_sword', {'wksea': seastuff(11, .15, 16), 'wkcrust': seairon(7)}, dist=.2, samples=64, sand=None)

# ---------- tools ----------
@model
def wk_line():
    """Measuring line along z between two iron pins, a knot every half metre and a red rag at every metre."""
    K = W(62)
    for s in (-1, 1): M = T(0, 0, s * 2, s * .05, 0, .03); K.hue = (.34, .33, .33); K.spot = ('grit', .4); K.line([M @ V(0, y, 0) for y in (-.35, 0, .47)], [.006, .010, .0105], 'wksea', 6, size=2); K.torus(.026, .0065, 'wksea', M @ T(0, .495, 0, 0, 0, PI / 2), 11, 5)
    y = lambda z: .43 - .075 * (1 - (z / 2) ** 2); K.rope([(0, y(z), z) for z in np.linspace(-2, 2, 21)], .0044, None, (.80, .72, .56), 4, tight=3)
    for s in (-1, 1): K.rope([(math.cos(t) * .0145, .43 + .010 * (t / TAU - 1), s * 2 + math.sin(t) * .0145) for t in np.linspace(0, TAU * 2.4, 15)], .0044, None, (.80, .72, .56), 4)
    for i in range(-3, 4):
        z = i * .5; K.hue = (.84, .76, .60); K.ball2((0, y(z), z), (.0105, .0105, .012), 'wksea', 6, 4, .2, 90, i + 9); K.line([(.002, y(z), z), (.012, y(z) - .025, z + .006), (.010, y(z) - .055, z + .002)], [.004, .0036, .003], 'wksea', 4, size=2)
        if i % 2 == 0: C = A(rgb('#8f3426')); K.skin([[(u * .020 * (1 - .15 * v) + .006 * math.sin(v * 4 + i), y(z) - .006 - v * .085, z + .008 * math.sin(u * 3 + v * 3 + i)) for u in (-1, 0, 1)] for v in np.linspace(0, 1, 4)], 'wkcloth', tone=[[C * (1 - .2 * abs(u)) for u in (-1, 0, 1)]] * 4, size=1)
    done(K, 'wk_line', {}, dist=.2, sand=None)
@model
def wk_slate():
    """Slate in a wooden frame, held in the hand: front = +z, origin in the middle of the bottom edge. The pencil hangs from a string on the right."""
    K = W(63); w, h, f, t = .30, .22, .024, .012; K.hue = (.62, .68, .74)
    for s in (-1, 1): K.box(w, f, t, 'oak', T(0, h / 2 + s * (h - f) / 2, 0), .0032, .9); K.box(f, h - 2 * f + .002, t * .92, 'oak', T(s * (w - f) / 2, h / 2, 0), .0032, .85)
    K.hue = (1, 1, 1); x, y = w / 2 - f + .001, h / 2 - f + .001
    for z, m in ((.0022, 'slateface'), (-.0022, 'wksea')): P = [(-x, h / 2 - y, z), (x, h / 2 - y, z), (x, h / 2 + y, z), (-x, h / 2 + y, z)]; K.hue = (.96, .96, .96) if z > 0 else (.12, .13, .14); K.hold += tuple(range(len(K.v), len(K.v) + 4)); K.raw(P, [[0, 1, 2, 3] if z > 0 else [3, 2, 1, 0]], m, 1., [(0, 1), (1, 1), (1, 0), (0, 0)])
    K.hue = (.62, .54, .40); c = (w / 2 - .012, h - .012); K.line([(c[0], c[1], .008), (c[0] + .014, c[1] + .004, .012), (c[0] + .022, c[1] - .05, .012), (c[0] + .014, c[1] - .12, .013), (c[0] + .017, c[1] - .150, .014)], .0013, 'wksea', 4, size=2); K.torus(.0045, .0015, 'wksea', T(c[0], c[1], .0065, PI / 2), 9, 4); K.hue = (.30, .30, .31); q = A((c[0] + .017, c[1] - .148, .014)); K.line([q, q + A((-.001, -.004, 0)), q + A((-.006, -.088, .001)), q + A((-.0068, -.100, .001))], [.0036, .0040, .0038, .0008], 'wksea', 7); K.hue = (.62, .54, .40); K.line([q + A((.0, -.004 - .0022 * i, 0)) + A((math.cos(i * 1.6) * .0045, 0, math.sin(i * 1.6) * .0045)) for i in range(9)], .0012, 'wksea', 4, size=2); K.hue = (1, 1, 1); done(K, 'wk_slate', {}, ground=None, dist=.05, samples=64, angle=40)
@model
def div_bell():
    """Diving bell after Treileben, 1664. Origin = underside of the lead platform; mouth at 0.62 m, crown at 1.95 m, rope to 10 m. Material bellwater = the water surface inside."""
    K = W(64); y0 = .62; H = 1.30; R = .625; M = T(0, y0, 0); out = [(R - .012, 0), (R + .006, .002), (R + .010, .05), (R - .020, .085), (.568, .28), (.536, .50), (.546, .515), (.545, .548), (.530, .562), (.490, .88), (.497, .897), (.495, .928), (.482, .94), (.455, 1.07), (.405, 1.155), (.30, 1.235), (.13, 1.275), (.10, 1.30), (0, 1.305)]
    def lead(X): g = noise3(X, 4, 4) * .6 + noise3(X, 15, 5) * .4; run = noise3(X * A((1, .16, 1)), 9, 6); c = mix(rgb('#73787a'), rgb('#8f918e'), st(g, .25, .78)); c = mix(c, rgb('#a9a9a2'), st(run, .58, .86) * .45); return mix(c, rgb('#5f6956'), st(X[..., 1] + .3 * g, .40, .0) * .45)
    inn = [(R - .036, .03), (.572, .13), (.525, .40), (.496, .66), (.468, .87), (.42, 1.06), (.30, 1.19), (0, 1.24)]; m = len(out); v0 = len(K.v); K.spot = ('grit', 3.4); K.turn(out[::-1] + inn, 24, 'wksea', M, bumps=.006, freq=3, tone=lambda X: np.where(np.arange(len(X))[:, None, None] < m, lead(X), A((.20, .215, .22)) * (.8 + .4 * noise3(X, 7, 3))[..., None]), size=2); K.hold += tuple(range(v0, len(K.v)))  # outside and inside in one piece
    K.spot = None; w = H / 3; r = .525; K.hue = (1, 1, 1); a16 = np.linspace(0, TAU, 23)[:-1]; K.hold += (len(K.v),); K.raw([(math.cos(t) * r, y0 + w, -math.sin(t) * r) for t in a16], [list(range(22))], 'bellwater', 1., [(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in a16])
    for s in (0, PI / 2): K.spot = ('grit', .6); K.hue = tuple(A(rgb('#6f7476'))); K.line([M @ T(0, 1.29, 0, 0, s) @ V(math.cos(g_) * .075, math.sin(g_) * .115, 0) for g_ in np.linspace(0, PI, 9)], .020, 'wksea', 6, size=2)
    for i in range(3):  # lugs and ropes for the platform
        t = i / 3 * TAU + PI / 2; c, s_ = math.cos(t), -math.sin(t); K.spot = ('grit', .6); K.hue = tuple(A(rgb('#6f7476'))); K.line([M @ V(c * (R + .004), .10 - .035 * math.cos(q), s_ * (R + .004)) + V(c * .040 * math.sin(q), 0, s_ * .040 * math.sin(q)) for q in np.linspace(0, PI, 6)], .012, 'wksea', 5, size=2); K.rope([(c * lerp(.40, R + .045, q), lerp(.055, y0 + .085, q), s_ * lerp(.40, R + .045, q)) for q in np.linspace(0, 1, 4)], .013, None, (.66, .58, .45), 5); K.hue = (.50, .43, .32); K.ball2((c * (R + .04), y0 + .05, s_ * (R + .04)), (.024, .028, .024), 'wksea', 6, 4, .15, 40, size=2); K.ball2((c * .395, .068, s_ * .395), (.026, .022, .026), 'wksea', 6, 4, .15, 40, size=2)
    K.spot = ('grit', 1.2); K.turn([(0, 0), (.44, 0), (.455, .010), (.455, .042), (.445, .052), (.415, .054), (.405, .046), (0, .044)], 22, 'wksea', None, bumps=.006, freq=5, tone=lead, flat=True, size=2); K.rope([(.012 * math.sin(y * 2.2), y, .010 * math.cos(y * 1.7)) for y in np.r_[y0 + 1.36, np.linspace(y0 + 1.55, y0 + 9.36, 15)]], .024, None, (.66, .58, .45), 6, up=(1, 0, 0)); K.rope([(math.cos(q) * .045, y0 + 1.40 + .004 * q, math.sin(q) * .032) for q in np.linspace(0, TAU * 2.5, 16)], .020, None, (.60, .52, .40), 5, up=(0, 1, 0)); K.spot = None; K.hue = (1, 1, 1); done(K, 'div_bell', {'wksea': seastuff(13, .2, 2)}, ground=None, dist=.8, samples=64)

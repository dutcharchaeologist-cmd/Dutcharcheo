"""Things to record on the wrecks, the tools for that, and the diving bell. Origin on the sand (y = 0); what lies in the sand runs on below it."""
from wreck_kit import *
from wreck_hulls import brick, drift, loose, nails
UP = A((0., 1., 0.))
IRON = {'wkcrust': seairon(3)}; WOOD = {'wkwood': seawood(4), 'wkcrust': seairon(3)}; ALL = {'wkwood': seawood(4), 'wkcrust': seairon(3), 'wksea': seastuff(2)}
def sand(K, P, **k): K.skin(P, 'wksand', np.asarray(P, float)[..., (2, 0)] / 2, **k)

# ---------- iron ----------
GUN = [(0, 0), (.045, .008), (.066, .045), (.045, .088), (.050, .108), (.135, .130), (.186, .150), (.192, .200), (.172, .220), (.166, .40), (.160, .60), (.156, .80), (.172, .815), (.172, .850), (.150, .865), (.145, 1.05), (.139, 1.25), (.153, 1.265), (.153, 1.295), (.130, 1.31), (.120, 1.60), (.110, 1.90), (.103, 2.14), (.116, 2.155), (.116, 2.18), (.104, 2.20), (.118, 2.30), (.134, 2.37), (.128, 2.40)]
def gun(K, M, seed=1, n=18, holes=True):
    """Iron gun along z of M, breech at z = -1.2: the shape blurred by two fingers of rust and sand."""
    R = M @ T(0, 0, -1.2, PI / 2); K.turn([(r * 1.03 + (.012 if r > .02 else 0), y) for r, y in GUN], n, 'wkcrust', R, bumps=.030, freq=7, seed=seed); K.hue = (.10, .09, .08); K.turn([(.128, 2.40), (.058, 2.395), (.050, 2.20), (0, 2.19)], 12, 'wkcrust', R); K.hue = (1, 1, 1)
    for s in (-1, 1): K.line([M @ V(s * .10, -.02, -.12), M @ V(s * .235, -.02, -.12), M @ V(s * .262, -.02, -.12)], [.066, .064, .045], 'wkcrust', 8, bumps=.02, freq=11, seed=seed + s)
    for z, a in ((-.62, .9), (.35, 2.1), (-.05, 1.4)): K.ball2(M @ V(math.cos(a) * .13, math.sin(a) * .13, z), (.075, .05, .11), 'wkcrust', 8, 5, .35, 9, seed + int(a * 9))
@model
def wk_gun():
    K = W(41); M = T(0, .075, 0, -.055, .0, .35); gun(K, M, 3, 20); drift(K, (.0, -.95), .62, .55, .17, n=7, seed=3); tr = K.tree(); f = lambda z, a: (M @ V(math.cos(a) * .16, math.sin(a) * .16, z), unit(A(M.to_3x3() @ V(math.cos(a), math.sin(a), 0))))
    for z, a, R, k in ((-.30, 1.0, .20, 17), (.62, 1.3, .15, 11), (-.85, 1.5, .14, 8)): p, u = f(z, a); mussels_on(K, tr, A(p), u, R, k)
    for z, a in ((.15, 1.6), (.95, .9), (-.55, 1.9)): p, u = f(z, a); barnacles_on(K, tr, A(p), u, .16, 14)
    for z, a, c in ((.38, 1.35, (.80, .74, .64)), (-.02, 1.75, (.78, .40, .16))): h = cast(tr, tuple(f(z, a)[0] + V(0, .5, 0)), (0, -1, 0), 1); h and anemone(K, h[0], unit(h[1] + UP), .10, c)
    h = cast(tr, tuple(M @ V(.02, .6, .98)), (0, -1, 0), 1); h and tuft(K, h[0], h[1], .20, 8); done(K, 'wk_gun', IRON, dist=.6)
@model
def wk_guns():
    K = W(42); Ms = (T(-.10, .12, .05, .03, .30, .5), T(.12, .335, .0, .175, -.95, 2.), T(.42, .40, -.28, -.20, 1.28, 1.)); [gun(K, m, 5 + i, 15) for i, m in enumerate(Ms)]; drift(K, (-.2, -.6), 1.0, .9, .15, n=8, seed=4); drift(K, (.6, .6), .9, .8, .13, n=7, seed=8); tr = K.tree()
    for x, z, R, k in ((-.05, .1, .22, 18), (.75, -.45, .15, 9), (-.6, .5, .14, 9), (.35, -.1, .15, 9)): h = cast(tr, (x, 2, z), (0, -1, 0), 3); h and mussels_on(K, tr, h[0], h[1], R, k)
    for x, z in ((.45, -.3), (-.35, .30), (.2, .9)): h = cast(tr, (x, 2, z), (0, -1, 0), 3); h and barnacles_on(K, tr, h[0], h[1], .2, 14)
    for x, z, c in ((.2, -.12, (.80, .74, .64)), (-.12, .28, (.80, .74, .64)), (.95, -.33, (.78, .40, .16))): h = cast(tr, (x, 2, z), (0, -1, 0), 3); h and anemone(K, h[0], unit(h[1] + UP), .11, c)
    for x, z in ((-.4, .4), (.6, -.35)): h = cast(tr, (x, 2, z), (0, -1, 0), 3); h and tuft(K, h[0], h[1], .2, 7)
    done(K, 'wk_guns', IRON, dist=.7)
@model
def wk_anchor():
    """Lies as an anchor does: stock flat on the sand, one arm dug in and the other up."""
    K = W(43); M = T(0, .02, 0, -.05); L = lambda *p: M @ V(*p); k = dict(freq=9)
    K.line([L(0, .02 + .02 * math.sin(t * 5), lerp(-1.50, 1.62, t)) for t in np.linspace(0, 1, 12)], np.linspace(.098, .066, 12), 'wkcrust', 8, bumps=.022, seed=1, **k)
    for s in (1, -1):
        a = np.linspace(0, 1.02, 8); r = 1.12; P = [L(0, s * math.sin(t) * r * .98, -1.50 + (1 - math.cos(t)) * r) for t in a]; K.line(P, np.linspace(.115, .055, 8), 'wkcrust', 8, bumps=.022, seed=2 + s, **k); t = .80; c = A(L(0, s * math.sin(t) * r * .98, -1.50 + (1 - math.cos(t)) * r)); d = unit(A(M.to_3x3() @ V(0, s * math.cos(t), math.sin(t)))); u = unit(A(M.to_3x3() @ V(0, -s * math.sin(t), math.cos(t)))); x = A((1., 0, 0)); rows = []  # the fluke: a spade, face to the ring
        for v, w in ((-.27, .06), (-.20, .17), (-.06, .205), (.10, .165), (.22, .09), (.30, .02)): rows.append([c + d * v + x * w * q_ + u * (.055 + .03 * (1 - q_ * q_) + e) for q_, e in ((-1, 0), (-.5, .012), (0, .02), (.5, .012), (1, 0), (.5, -.045), (0, -.055), (-.5, -.045), (-1, 0))])
        X = A(rows); X = X + unit(X - X.mean(1, keepdims=True)) * (rough(X, 11, 5) * .016)[..., None]; X[:, -1] = X[:, 0]; K.skin(X, 'wkcrust', tube=True, caps='ab')
    a = np.linspace(0, TAU, 19); K.line([L(.02 * math.sin(t * 2), .02 + .03 + .17 * math.sin(t) * .35 - .05, 1.70 + .185 * math.cos(t)) + V(.19 * math.sin(t), 0, 0) for t in a], .030, 'wkcrust', 6, caps='', bumps=.012, seed=7, freq=16)
    y = .06  # stock of two oak halves, one end rotted away
    timber(K, [L(x_, y + .10, 1.34 + .01 * x_) for x_ in np.linspace(-1.42, .10, 6)], .135, .20, (0, 1, 0), gnaw=(1., .3), taper=[.62, .85, 1.05], wob=.12); timber(K, [L(x_, y - .06, 1.34 + .02 * x_) for x_ in np.linspace(-1.30, .62, 6)], .15, .13, (0, 1, 0), gnaw=(1.2, 2), taper=[.7, 1, .9], wob=.16); timber(K, [L(x_, y + .06, 1.34) for x_ in np.linspace(.05, .74, 4)], .15, .13, (0, 1, 0), gnaw=(.3, 2.), taper=[1, .8, .5], wob=.2)
    for x_ in (-1.0, -.42, .36): s_ = .75 if x_ < -.9 else 1; K.line([L(x_, y + .02 + .135 * s_ * a_, 1.34 + .10 * s_ * b_) for a_, b_ in ((1, -.7), (1, .7), (.8, 1), (-.8, 1), (-1, .7), (-1, -.7), (-.8, -1), (.8, -1), (1, -.7))], .026, 'wkcrust', 5, caps='', bumps=.012, freq=20, seed=int(x_ * 9))
    drift(K, (0, -1.35), .75, .6, .16, n=8, seed=6); drift(K, (.75, 1.35), .7, .45, .13, n=7, seed=2); tr = K.tree()
    for p, u, R, n in ((L(0, .1, -.4), UP, .20, 13), (L(0, .92, -.92), UP, .15, 11), (L(-.7, .3, 1.34), UP, .16, 9), (L(0, .45, -1.45), (0, .3, -1), .14, 8)): mussels_on(K, tr, A(p), unit(A(u, float)), R, n)
    for p, u in ((L(0, .7, -1.0), (1, .2, .3)), (L(0, .1, .6), (0, 1, 0)), (L(0, .85, -.9), (0, .3, 1))): barnacles_on(K, tr, A(p), unit(A(u, float)), .2, 14)
    for z, c in ((-.95, (.80, .74, .64)), (.15, (.78, .40, .16)), (-1.42, (.80, .74, .64))): h = cast(tr, tuple(L(0, 2, z)), (0, -1, 0), 3); h and anemone(K, h[0], unit(h[1] + UP), .11, c)
    for z in (.3, 1.0): h = cast(tr, tuple(L(0, 2, z)), (0, -1, 0), 3); h and tuft(K, h[0], h[1], .20, 7)
    done(K, 'wk_anchor', WOOD, dist=.6)

# ---------- cargo and stores ----------
def bole(K, M, L, r, seed):
    """Log of boxwood: grey bark, pale ends."""
    q = np.random.default_rng(abs(int(seed))); n = 8; a = np.linspace(0, TAU, n + 1); w = 1 + q.uniform(-.09, .09, n + 1); w[-1] = w[0]; bx, by = q.normal(0, .012, 2); rows = []
    for t in (0, .035, .5, .965, 1): s = .93 if t in (0, 1) else 1; b = 4 * t * (1 - t); rows.append([(math.cos(z) * r * w[i] * s + bx * b, math.sin(z) * r * w[i] * s * .95 + by * b, (t - .5) * L) for i, z in enumerate(a)])
    v = q.uniform(.75, 1.1); K.hue = (v, v * q.uniform(.94, 1), v * q.uniform(.86, .98)); K.skin(rows, 'wkwood', tube=True, M=M, size=1.1); c = q.uniform(.55, .85); K.hue = (c, c * .92, c * .78)
    for j in (0, -1): P = [rows[j][i] for i in range(n)]; f = list(range(n)); K.spot = ('rings', 0); K.raw(P, [f if j == -1 else f[::-1]], 'wksea', 1, [(.5 + p[0] / r * .47, .5 + p[1] / r * .47) for p in P], M)
    K.spot = None; K.hue = (1, 1, 1)
@model
def wk_logs():
    K = W(51); q = np.random.default_rng(3); parts, dims = [], []
    for row, n in enumerate((9, 8, 8, 6)):
        for i in range(n): L, r = q.uniform(.8, 1.2), q.uniform(.045, .070); dims.append((L, r)); parts.append((row, i, n))
    for i in range(9): dims.append((q.uniform(.75, 1.15), q.uniform(.04, .068)))
    Ms = [T((i - (n - 1) / 2) * .150 + q.uniform(-.01, .01), -.02 + .08 + row * .16, q.uniform(-.08, .08), 0, q.uniform(-.06, .06), 0) for row, i, n in parts] + [T(x, .32 + .1 * k, z, 0, t) for k, (x, z, t) in enumerate(((-1.05, .3, .5), (1.0, -.2, .3), (1.25, .45, 1.1), (-1.15, -.6, 1.9), (.4, .95, 1.4), (-.35, .85, 1.9), (.95, .8, .5), (.2, 1.15, 1.2), (-1.35, .1, .2)))]
    pts = lambda L, r: [(math.cos(i / 8 * TAU) * r, math.sin(i / 8 * TAU) * r, s * L / 2) for i in range(8) for s in (-1, 1)]; out = settle([(pts(L, r), M, r * r * L * 900) for (L, r), M in zip(dims, Ms)], 150, [((.12, .5, 1.6), T(-.82, .1, 0, 0, 0, .15)), ((.12, .5, 1.6), T(.82, .1, 0, 0, 0, -.15))], floor=-.03, friction=.9)
    for i, ((L, r), M) in enumerate(zip(dims, out)): bole(K, M, L, r, i)
    for s in (-1, 1): timber(K, [(s * (.80 + .16 * t * t), -.35 + .95 * t, .25) for t in np.linspace(0, 1, 5)], .17, .15, (s, .1, 0), gnaw=(0, 1.4 if s > 0 else 1.1), taper=[1, 1, .7], wob=.16); timber(K, [(s * (.80 + .14 * t * t), -.35 + .62 * t, -.42) for t in np.linspace(0, 1, 4)], .17, .15, (s, .1, 0), gnaw=(0, 1.3), taper=[1, 1, .7], wob=.16)
    tr = K.tree()
    for x, z, k in ((.1, .1, 12), (-.55, -.2, 8)): h = cast(tr, (x, 3, z), (0, -1, 0), 4); h and mussels_on(K, tr, h[0], UP, .15, k)
    for x, z in ((.35, -.25), (-.2, .3)): h = cast(tr, (x, 3, z), (0, -1, 0), 4); h and barnacles_on(K, tr, h[0], UP, .16, 11)
    h = cast(tr, (-.15, 3, -.2), (0, -1, 0), 4); h and anemone(K, h[0], UP, .10); h = cast(tr, (.5, 3, .2), (0, -1, 0), 4); h and tuft(K, h[0], UP, .17, 7)
    done(K, 'wk_logs', {'wkwood': seawood(14, .55, .35, pale=1.1)}, dist=.5, samples=64)
@model
def wk_chest():
    K = W(52); ru = K.r.uniform; w, h, d = 1.04, .46, .50; M = T(0, -.10, 0, .05, .0, -.055); at = lambda *p: M @ V(*p); D = M.to_3x3()
    def board(a, b, wd, th, up, **k): timber(K, [at(*(lerp(p, q_, t) for p, q_ in zip(a, b))) for t in (0, .33, .67, 1)], wd, th, D @ V(*up), ring='plank', **{'gnaw': (.35, .35), 'wob': .07, **k})
    for i, y in enumerate((.08, .235, .39)):
        board((-w / 2, y, d / 2), (w / 2, y, d / 2), .152, .032, (0, 0, 1), gnaw=(.35, 1.2) if i == 2 else (.35, .35)); board((-w / 2, y, -d / 2), (w / 2, y, -d / 2), .152, .032, (0, 0, -1))
        for s in (-1, 1): board((s * w / 2, y, -d / 2 + .02), (s * w / 2, y, d / 2 - .02), .150, .030, (s, 0, 0))
    X = [[at(x * (w / 2 - .02), .27 + .06 * x - .10 * z + .03 * math.sin(x * 5 + z * 3), z * (d / 2 - .02)) for x in np.linspace(-1, 1, 7)] for z in np.linspace(-1, 1, 5)]; sand(K, X, flip=True)
    R = M @ T(0, h + .02, -d / 2 - .01, -1.92)  # lid, thrown back on its hinges
    n = 6; a = np.linspace(-.02, PI + .02, n + 1); arc = [(.16 * max(0, math.sin(t)) ** .8, d / 2 - (d / 2 + .02) * math.cos(t)) for t in a]
    for i in range(n): (y0, z0), (y1, z1) = arc[i], arc[i + 1]; ny, nz = z1 - z0, -(y1 - y0); timber(K, [R @ V(x, (y0 + y1) / 2, (z0 + z1) / 2) for x in np.linspace(-w / 2 - .02, w / 2 + .02, 4)], math.hypot(y1 - y0, z1 - z0) * 1.02, .026, R.to_3x3() @ V(0, abs(ny), nz if ny > 0 else -nz), ring='plank', gnaw=(.35, .35 if i != 2 else 1.6), wob=.05)
    for s in (-1, 1): K.raw([tuple(R @ V(s * (w / 2 - .01), y, z)) for y, z in arc], [list(range(n + 1)), list(range(n + 1))[::-1]], 'wkwood', .6, [(z / TEX + .2, y / TEX + .2) for y, z in arc])
    for x in (-.36, .36):  # iron straps
        K.line([R @ V(x, y + .018, z) for y, z in [arc[0], *[(q0 * 1.04, q1) for q0, q1 in arc[1:-1]], arc[-1]]], .034, 'wkcrust', 5, bumps=.010, freq=18, flat=.32, seed=int(x * 9), up=R.to_3x3() @ V(0, .1, -1)); K.line([at(x, h - .02, d / 2 + .02), at(x, .26, d / 2 + .024), at(x, .12, d / 2 + .02)], .030, 'wkcrust', 5, bumps=.009, freq=18, flat=.35, seed=int(x * 7), up=D @ V(0, 0, 1))
    K.ball2(at(0, .36, d / 2 + .02), (.075, .085, .022), 'wkcrust', 8, 5, .22, 16, 4); K.hue = (.1, .09, .08); K.ball2(at(0, .35, d / 2 + .040), (.010, .020, .006), 'wkcrust', 6, 4); K.hue = (1, 1, 1)
    for s in (-1, 1): K.line([at(s * (w / 2 + .02), .28 + .05 * math.cos(t), .10 * math.sin(t)) + V(s * .045 * math.cos(t / 2) ** 2, 0, 0) for t in np.linspace(-PI * .8, PI * .8, 8)], .013, 'wkcrust', 5, bumps=.006, freq=25)
    # silk that hangs over the front edge
    def silk(x0, x1, col, seed, back, fall, nu=13):
        r = np.random.default_rng(seed); ph = r.uniform(0, 6, 4); P, C = [], []; path = [(back, .30), (.02, .345), (d / 2 - .06, .475), (d / 2 + .015, .502), (d / 2 + .055, .44), (d / 2 + .066, .32), (d / 2 + .075, lerp(.32, fall, .6)), (d / 2 + .085, fall)]
        for j, (z, y) in enumerate(path): t = j / (len(path) - 1); P.append([tuple(at(lerp(x0, x1, u) + .02 * math.sin(t * 5 + ph[0]) * t, y + .013 * math.sin(u * 21 + ph[1] + t) * (1 - abs(t - .45)) + (.05 * r.uniform(-1, .2) if j == len(path) - 1 else 0), z + .016 * math.sin(u * 24 + ph[2]) * st(t, .35, .7) + .004 * math.sin(u * 50 + t * 9))) for u in np.linspace(0, 1, nu)]); C.append([A(rgb(col)) * (.75 + .35 * (.5 + .5 * math.sin(u * 24 + ph[2]))) * (1 - .25 * t) for u in np.linspace(0, 1, nu)])
        K.skin(P, 'wkcloth', tone=C, size=1., flip=True); K.skin(A(P) - A((0, .004, .005)), 'wkcloth', tone=A(C) * .7, size=1.)
    silk(-.30, .06, '#a8763c', 1, -.10, .10); silk(.10, .33, '#8a3a2c', 3, -.06, .20)
    drift(K, (.05, .42), .75, .35, .12, n=7, seed=3); drift(K, (-.55, .0), .35, .5, .16, n=6, seed=5); tr = K.tree()
    for x, z, k in ((.45, -.22, 9), (-.50, .1, 7)): h_ = cast(tr, (x, 2, z), (0, -1, 0), 3); h_ and mussels_on(K, tr, h_[0], UP, .10, k, .045)
    h_ = cast(tr, (.50, 2, .15), (0, -1, 0), 3); h_ and anemone(K, h_[0], UP, .07); done(K, 'wk_chest', WOOD, dist=.4, samples=64, sand=(.03, .4))

def handle(K, M, pts, r, hue, mat='wksea'): K.hue = hue; K.line([M @ V(*p) for p in pts], r, mat, 6, caps='', size=.6)
JUG = [(.050, 0), (.058, .004), (.053, .014), (.066, .035), (.088, .075), (.0955, .110), (.088, .145), (.066, .175), (.043, .196), (.036, .212), (.0355, .232), (.041, .242), (.041, .250), (.034, .254), (.029, .245), (.028, .20)]
def bartmann(K, M, s=1., n=18, hue=rgb('#8a5f3c'), hue2=rgb('#b9a48a')):
    """Brown Rhineland jug with a bearded face on the neck and a shield on the belly (front = +z)."""
    pr = A(JUG) * s; a = np.linspace(0, TAU, n + 1) - PI / 2 + TAU / n / 2; X = np.stack([np.cos(a) * pr[:, :1], np.broadcast_to(pr[:, 1:], (len(pr), n + 1)), -np.sin(a) * pr[:, :1]], -1); f = np.maximum(0, -np.sin(a + 0)); X = X.astype(float); y = X[..., 1] / s; x = X[..., 0] / s; front = X[..., 2] > 0; bump = (.010 * np.exp(-((y - .186) / .012) ** 2 - (x / .024) ** 2) + .008 * np.exp(-((y - .214) / .010) ** 2 - (x / .010) ** 2) + .005 * np.exp(-((y - .105) / .022) ** 2 - (x / .026) ** 2)) * front * s
    X[..., 2] += bump; t = noise3(X, 26 / s, 3)[..., None]; col = A(hue) * (.75 + .5 * t); col = mix(col, A(hue2) * 1., st(noise3(X, 9 / s, 8), .62, .85) * .7); K.spot = ('grit', .42 * s); K.skin(X, 'wksea', flip=True, M=M, tone=col); handle(K, M, [(0, .236 * s, -.036 * s), (0, .240 * s, -.066 * s), (0, .215 * s, -.088 * s), (0, .180 * s, -.086 * s), (0, .150 * s, -.082 * s)], .010 * s, tuple(hue)); K.spot = None; K.hue = (1, 1, 1)
@model
def wk_jars():
    K = W(53); K.spot = ('grit', .42); s = lambda p, k: [(r * k, y * k) for r, y in p]
    bartmann(K, T(-.12, -.035, .10, .10, .25, -.16), 1.12)
    M = T(.22, .015, -.10, .0, -.6, 0) @ T(0, .055, 0, 1.30, 0, 0)  # grey jug with blue, on its side
    pr = A([(.044, 0), (.050, .006), (.045, .016), (.075, .050), (.088, .085), (.082, .118), (.058, .148), (.047, .165), (.046, .200), (.051, .212), (.046, .218), (.040, .205), (.038, .16)]) * 1.1; X = np.stack([np.cos(np.linspace(0, TAU, 17)) * pr[:, :1], np.broadcast_to(pr[:, 1:], (len(pr), 17)), -np.sin(np.linspace(0, TAU, 17)) * pr[:, :1]], -1); y = X[..., 1] / 1.1; C = mix(rgb('#9a9a94'), rgb('#2c4270'), np.maximum(st(-np.abs(y - .085), -.022, -.014) * (np.sin(np.arange(17) * TAU / 4) > -.2), st(-np.abs(y - .185), -.012, -.008))) * (.8 + .4 * noise3(X, 22, 5))[..., None]; K.skin(X, 'wksea', flip=True, M=M, tone=C); handle(K, M, [(0, .215, -.045), (0, .220, -.080), (0, .190, -.100), (0, .150, -.092), (0, .125, -.085)], .010, rgb('#8c8c88'))
    K.hue = rgb('#7c6248'); M2 = T(.02, -.09, -.24, -.12, 0, .14); K.turn([(.072, 0), (.090, .02), (.116, .075), (.126, .14), (.118, .20), (.094, .245), (.084, .262), (.094, .275), (.097, .288), (.086, .290), (.078, .268), (.09, .22)], 18, 'wksea', M2, bumps=.003, freq=14, hue=rgb('#7c6248'))
    for t in (0, PI): R = M2 @ T(0, 0, 0, 0, t); handle(K, R, [(.088, .255, -.02), (.118, .262, -.012), (.134, .24, 0), (.124, .20, .008)], .010, rgb('#6f563e'))
    a = np.linspace(0, TAU, 9)[:-1]; sand(K, [[M2 @ V(math.cos(t) * r, .245 + .01 * math.sin(t * 2), -math.sin(t) * r) for t in np.r_[a, a[0]]] for r in (.001, .05, .083)])
    # red cooking pot on three feet, tipped over
    M3 = T(-.34, .015, -.10, .35, .8, .55); K.turn([(0, .025), (.045, .028), (.082, .052), (.097, .088), (.090, .122), (.074, .142), (.078, .158), (.086, .164), (.080, .168), (.070, .15), (.082, .115), (.085, .08), (.06, .045), (0, .038)], 16, 'wksea', M3, hue=rgb('#9a4a2a'), bumps=.002)
    for t in (0, TAU / 3, TAU * 2 / 3): K.line([M3 @ V(math.cos(t) * .06, .05, math.sin(t) * .06), M3 @ V(math.cos(t) * .085, -.012, math.sin(t) * .085)], [.018, .010], 'wksea', 6, size=.6)
    handle(K, M3, [(.085, .150, 0), (.120, .160, 0), (.128, .125, 0), (.092, .10, 0)], .010, rgb('#8c4226'))
    # the broken one, with its sherds
    M4 = T(.10, -.06, .32, -.35, .5, .3); n = 18; a = np.linspace(0, TAU, n + 1); pr = A(JUG[:9]) * 1.15; top = .13 + .045 * np.sin(a * 2 + .5) + .018 * np.sin(a * 7) + .012 * np.sin(a * 11 + 2); top[-1] = top[0]; O, I = [], []
    for t in np.linspace(0, 1, 9): yy = t * top; r = np.interp(yy, pr[:, 1], pr[:, 0]); O.append(np.stack([np.cos(a) * r, yy, -np.sin(a) * r], -1)); I.append(np.stack([np.cos(a) * (r - .007), np.maximum(yy, .012), -np.sin(a) * (r - .007)], -1))
    K.spot = ('grit', .42); K.skin(O, 'wksea', flip=True, M=M4, tone=A(rgb('#8f6a48')) * (.75 + .5 * noise3(A(O), 24, 9))[..., None]); K.hue = rgb('#a89a86'); K.skin(I[::-1], 'wksea', flip=True, M=M4, var=.8); K.hue = rgb('#c4b8a4'); K.skin([O[-1], I[-1]], 'wksea', flip=True, M=M4)
    for i, (x, z, t, sz) in enumerate(((.30, .30, .4, .055), (.24, .44, 2., .042), (-.05, .46, 1.2, .05), (.36, .16, 3., .038), (-.26, .34, 4., .036))):
        K.hue = rgb('#8f6a48'); m = 6; S_ = T(x, .012, z, K.r.uniform(-.3, .3), t, K.r.uniform(-.3, .3)); ang = np.sort(K.q.uniform(0, TAU, m) * .35 + np.arange(m) / m * TAU * .9); rr = sz * K.q.uniform(.75, 1.2, m); top_ = [(math.cos(g) * r_, .012 - r_ * r_ * 4, math.sin(g) * r_) for g, r_ in zip(ang, rr)]; bot = [(p[0] * .96, p[1] - .008, p[2] * .96) for p in top_]; K.raw([(0, .016, 0)] + top_, [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)], 'wksea', 1, [(p[0] / 2, p[2] / 2) for p in [(0, 0, 0)] + top_], S_); K.hue = rgb('#b7a992'); K.raw(top_ + bot, [[j, (j + 1) % m, m + (j + 1) % m, m + j] for j in range(m)], 'wksea', 1, [(p[0] / 2, p[2] / 2) for p in top_ + bot], S_)
    K.spot = None; K.hue = (1, 1, 1); drift(K, (.0, -.05), .55, .45, .055, n=9, seed=3); tr = K.tree()
    for p, k in (((-.12, 2, .02), 6), ((.04, 2, -.24), 5)): h = cast(tr, p, (0, -1, 0), 3); h and mussels_on(K, tr, h[0], h[1], .07, k, .04)
    for p in ((-.36, 2, -.1), (.22, 2, -.05), (-.10, 2, .16)): h = cast(tr, p, (0, -1, 0), 3); h and barnacles_on(K, tr, h[0], h[1], .07, 11, .007)
    done(K, 'wk_jars', {'wksea': seastuff(3, .35, 9)}, dist=.3, samples=64, sand=None)

def staves(K, M, L, R, r, n=16, top=None, hue=1., rows=5, skip=(), mat='wkwood', th=.018):
    """Standing cask of separate staves, open at the top. top(i) = how long stave i still is (0..1)."""
    for i in range(n):
        if i in skip: continue
        a0, a1 = (i + .04) / n * TAU, (i + .96) / n * TAU; hi = top(i) if top else 1; ys = np.linspace(0, L * hi, rows + 1); jig = K.q.normal(0, .004); rad = lambda y: r + (R - r) * math.sin(PI * min(1, max(0, y / L))) ** .9 + jig; X = []; U = []; o = K.q.random() * .5; u0 = K.q.random() * .3; v = K.r.uniform(.72, 1.12) * hue
        for j, y in enumerate(ys):
            q = rad(y); b = .8 if j in (0, rows) else 1; am = (a0 + a1) / 2; ha = (a1 - a0) / 2 * b; X.append([(math.cos(am + e * ha) * (q + d), y + (K.q.uniform(-.02, .02) if j == rows and hi < 1 else 0), -math.sin(am + e * ha) * (q + d)) for e, d in ((-1, 0), (1, 0), (1, -th), (-1, -th), (-1, 0))]); U.append([(u0 + y / TEX, o + g) for g in (0, .07, .08, .15, .16)])
        K.skin(X, mat, U, tube=True, caps='b', M=M, var=v)
def head(K, M, r, y, gone=(), n=4):
    w = 2 * r / n
    for i in range(n):
        if i in gone: continue
        x = -r + w * (i + .5); q = lambda e: math.sqrt(max(0, r * r - e * e)); xs = [x - w / 2 + .003, x, x + w / 2 - .003]; P = [(e, 0, q(e)) for e in xs] + [(e, 0, -q(e)) for e in xs[::-1]]; o = K.q.random(2) * .5; uv = [(p[2] / TEX + .3 + o[0] * .2, p[0] / TEX + .3 + o[1] * .2) for p in P]; f = [0, 1, 2, 3, 4, 5]; K.raw([(p[0], y + .010, p[2]) for p in P] + [(p[0], y - .010, p[2]) for p in P], [f, [11 - k for k in f]] + [[k, 6 + k, 6 + (k + 1) % 6, (k + 1) % 6] for k in f], 'wkwood', K.r.uniform(.7, 1.), uv * 2, M)
def hoop(K, M, r, y, n=16, w=.022, arc=(0, TAU), seed=1, mat='wkcrust'): K.line([M @ V(math.cos(a) * r, y + .004 * math.sin(a * 3 + seed), -math.sin(a) * r) for a in np.linspace(*arc, n + 1)], w, mat, 5, bumps=.008, freq=22, flat=.45, seed=seed, caps='' if arc == (0, TAU) else 'ab', up=M.to_3x3() @ V(math.cos(arc[0]), 0, -math.sin(arc[0])))
@model
def wk_barrels():
    K = W(54); ru = K.r.uniform; M1 = T(-.62, -.24, -.30, .10, .3, -.09); tops = [.62 + .30 * abs(math.sin(i * 1.7)) for i in range(16)]; staves(K, M1, .80, .305, .255, top=lambda i: tops[i]); hoop(K, M1, .305, .36, seed=3); hoop(K, M1, .300, .50, arc=(.6, 4.9), seed=5); sand(K, [[M1 @ V(math.cos(t) * r, .42 + .03 * math.sin(t + 1) * r / .27, -math.sin(t) * r) for t in np.linspace(0, TAU, 11)] for r in (.001, .15, .285)])
    M2 = T(.45, .15, -.42, 0, .5) @ T(0, 0, 0, PI / 2 + .06) @ T(0, -.40, 0); staves(K, M2, .80, .30, .25); head(K, M2, .245, .765); hoop(K, M2, .268, .70, seed=7); hoop(K, M2, .298, .50, seed=8); hoop(K, M2, .268, .09, seed=9)
    M3 = T(-.38, .10, .62, 0, -.75) @ T(0, 0, 0, PI / 2 - .10) @ T(0, -.27, 0); staves(K, M3, .54, .205, .170, n=13, rows=4, skip=(3, 4)); hoop(K, M3, .182, .46, n=13, seed=4, w=.018); hoop(K, M3, .182, .07, n=13, seed=6, w=.018); head(K, M3, .162, .51, gone=(1,))
    c = (.62, .62); M4 = T(c[0], .02, c[1], .05, .2, .04); head(K, M4, .23, .02, gone=(2,))  # the burst one: staves fallen out like a flower
    for i in range(13):
        a = i / 13 * TAU + ru(-.12, .12); L = .74; q0 = .22 + ru(-.03, .08); R = T(c[0], .0, c[1], 0, a) @ T(0, .035 + (.05 if i % 3 == 0 else 0), q0 + L / 2, ru(-.03, .10), ru(-.30, .30), ru(-.35, .35)); timber(K, [R @ V(0, -.11 * (2 * t - 1) ** 2 + .035, (t - .5) * L) for t in np.linspace(0, 1, 5)], .098, .020, R.to_3x3() @ V(0, 1, 0), ring='plank', gnaw=(.35, 1.2 if i % 4 == 1 else .35), wob=.12)
    hoop(K, T(c[0] + .06, .045, c[1] - .02, .12, 0, .06), .29, .0, seed=11, w=.018); hoop(K, T(c[0] - .30, .02, c[1] + .22, -.05, 1, .05), .26, 0, arc=(0, 4.2), seed=12, w=.018)
    drift(K, (-.60, -.15), .55, .5, .10, n=7, seed=1); drift(K, (.35, -.70), .7, .5, .16, n=7, seed=2); tr = K.tree()
    for x, z, k in ((.35, -.35, 12), (-.88, -.38, 8), (-.38, .62, 8)): h = cast(tr, (x, 2, z), (0, -1, 0), 3); h and mussels_on(K, tr, h[0], h[1], .13, k, .05)
    for x, z in ((.6, -.5), (-.3, .5)): h = cast(tr, (x, 2, z), (0, -1, 0), 3); h and barnacles_on(K, tr, h[0], h[1], .15, 11)
    h = cast(tr, (.52, 2, -.28), (0, -1, 0), 3); h and anemone(K, h[0], UP, .09); h = cast(tr, (.25, 2, -.55), (0, -1, 0), 3); h and tuft(K, h[0], UP, .18, 7); done(K, 'wk_barrels', WOOD, dist=.5, samples=64)
@model
def wk_bricks():
    K = W(55); q = np.random.default_rng(5); w, h, d = .178, .042, .083; pts = [(x * w / 2, y * h / 2, z * d / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; Ms = []
    for i in range(60): r = i // 12; c = i % 12; Ms.append(T(-.30 + (c % 4) * .20 + (.07 if r % 2 else 0) + q.uniform(-.03, .03), .03 + r * .085 + q.uniform(0, .02), -.20 + (c // 4) * .12 + q.uniform(-.02, .02), q.uniform(-.25, .25), q.uniform(-.5, .5), q.uniform(-.25, .25)))
    C = T(.33, .115, .27, .42, .3, -.50); pot = [(.0, -.155), (.075, -.145), (.140, -.100), (.180, -.020), (.186, .060), (.186, .085), (.205, .098), (.204, .108), (.180, .100), (.176, .055), (.168, -.020), (.128, -.092), (.07, -.13), (0, -.138)]; hull = [(math.cos(t) * r, y, math.sin(t) * r) for r, y in pot[1:8] for t in np.linspace(0, TAU, 12)[:-1]]; b = [A(C @ V(*p)) for p in hull]
    Ms = Ms[:36] + [T(q.uniform(-.55, .40), .50 + .05 * i, q.uniform(-.35, .15), q.uniform(-1, 1), q.uniform(0, 3), q.uniform(-1, 1)) for i in range(24)]
    for M in settle([(pts, M, 1.2) for M in Ms] + [(hull, C, 6)], 190, floor=-.03, friction=.85): 
        if M is not None and len(K.v) < 60 * 24: brick(K, M, hue=(.80, .62, .36) if q.random() < .8 else (.55, .36, .22)); last = M
    drift(K, (-.1, -.1), .8, .6, .07, n=9, seed=4)
    a = np.linspace(0, TAU, 21); pr = A(pot); X = np.stack([np.cos(a) * pr[:, :1], np.broadcast_to(pr[:, 1:], (len(pr), 21)), -np.sin(a) * pr[:, :1]], -1); dent = .022 * np.exp(-((X[..., 0] - .15) ** 2 + (X[..., 1] - .0) ** 2 + (X[..., 2] - .08) ** 2) / .004); X[..., 0] -= dent; X[..., 2] -= dent * .5; g = noise3(X, 15, 4) * .6 + noise3(X, 45, 5) * .4; col = mix(rgb('#5f9a80'), rgb('#8fc4a8'), st(g, .35, .7)); col = mix(col, rgb('#5a3a24'), st(g, .38, .22) * .85); K.spot = ('grit', .5); K.skin(X, 'wksea', flip=True, M=C, tone=col); K.hue = rgb('#6fa88c')
    for s in (-1, 1): K.ball2(C @ V(s * .190, .075, 0), (.022, .03, .025), 'wksea', 6, 4, size=.5)
    K.spot = None; K.hue = (1, 1, 1); K.line([C @ V(.20 * math.cos(t), .085 + .02 * math.sin(t * 2) + .05 * math.sin(t), .20 * math.sin(t)) for t in np.linspace(0, PI, 12)], .011, 'wkcrust', 5, bumps=.007, freq=26); tr = K.tree()
    for x, z, k in ((-.25, -.1, 9), (.1, -.2, 7)): h_ = cast(tr, (x, 2, z), (0, -1, 0), 3); h_ and mussels_on(K, tr, h_[0], UP, .12, k, .045)
    h_ = cast(tr, (-.05, 2, .0), (0, -1, 0), 3); h_ and anemone(K, h_[0], UP, .07, (.78, .40, .16)); h_ = cast(tr, (-.4, 2, .05), (0, -1, 0), 3); h_ and tuft(K, h_[0], UP, .13, 6); done(K, 'wk_bricks', ALL, dist=.35, samples=64, sand=None)

def oval(w, h, n=16, k=2.4): return [(math.copysign(abs(math.cos(t)) ** (2 / k), math.cos(t)) * w / 2, math.copysign(abs(math.sin(t)) ** (2 / k), math.sin(t)) * h / 2) for t in np.linspace(0, TAU, n + 1)[:-1]]
def block(K, M, L=.27, w=.17, t=.13, sheaves=1):
    """Rigging block lying on its side: elm shell in slabs, a wheel in every slot, a groove for the strop."""
    O = oval(w, L); m = len(O); slab = .030; gap = (t - slab * (sheaves + 1)) / sheaves
    for i in range(sheaves + 1):
        z0 = -t / 2 + i * (slab + gap); outer0, outer1 = i == 0, i == sheaves; rings = [(.80 if outer0 else .97, z0), (1, z0 + (.012 if outer0 else .003)), (1, z0 + slab - (.012 if outer1 else .003)), (.80 if outer1 else .97, z0 + slab)]; X = [[(x * s, y * s * (.985 if s < .9 else 1), z) for x, y in O + O[:1]] for s, z in rings]; K.skin(X, 'wkwood', None, tube=True, caps='ab', M=M, size=.8, var=K.r.uniform(.8, 1.))
    for i in range(sheaves):
        z0 = -t / 2 + slab + i * (slab + gap); K.hue = (.62, .58, .52); K.turn([(0, .003), (.062, .003), (.066, gap / 2), (.062, gap - .003), (0, gap - .003)], 14, 'wkwood', M @ T(0, 0, z0, PI / 2), size=.8); K.hue = (.8, .78, .74)
        for s in (-1, 1): K.box(w * .5, .045, gap + .004, 'wkwood', M @ T(0, s * (L / 2 - .030), z0 + gap / 2), .004, .7)
    K.hue = (1, 1, 1); K.ball2(M @ V(0, 0, t / 2 + .004), (.020, .020, .012), 'wkcrust', 7, 4, .2, 30)
    K.spot = ('rope', .5); K.hue = (.62, .55, .42); P = [(x * 1.06, y * 1.05) for x, y in oval(w, L, 18)]; K.line([M @ V(x, y, 0) for x, y in P[3:16]], .014, 'wksea', 6, size=2); K.spot = None; K.hue = (1, 1, 1)
@model
def wk_blocks():
    K = W(56); block(K, T(-.28, .055, .10, -PI / 2 + .12, .5, 0), .28, .175, .135); block(K, T(.02, .09, -.22, -PI / 2 + .35, -.7, .1), .33, .20, .20, 2)
    M = T(.30, .035, .20, -PI / 2 + .10, .3, 0); O = oval(.19, .215, 16, 2.2); X = [[(x * s, y * s, z) for x, y in O + O[:1]] for s, z in ((.70, -.045), (.93, -.032), (1, -.012), (.97, 0), (1, .012), (.93, .032), (.70, .045))]; K.skin(X, 'wkwood', None, tube=True, caps='ab', M=M, size=.8)
    for a in (PI / 2 + PI, PI / 6, PI * 5 / 6):  # three eyes of the deadeye
        c = (math.cos(a) * .046, math.sin(a) * .046); K.hue = (.10, .08, .07); K.turn([(.019, .0452), (0, .0455)], 10, 'wkwood', M @ T(c[0], c[1], 0, PI / 2)); K.hue = (.85, .82, .78); K.torus(.0195, .004, 'wkwood', M @ T(c[0], c[1], .0445, PI / 2), 10, 5)
    K.hue = (1, 1, 1); K.line([M @ V(x * 1.02, y * 1.02, 0) for x, y in oval(.20, .225, 20, 2.2)] + [M @ V(.102, 0, 0)], .017, 'wkcrust', 5, bumps=.007, freq=26, caps='', flat=.6); K.line([M @ V(0, -.115, 0), M @ V(.01, -.19, .0), M @ V(-.015, -.31, -.01)], [.02, .018, .014], 'wkcrust', 6, bumps=.008, freq=22)
    K.spot = ('rope', .5); q = K.q  # rope gone stiff
    for k, (R, y, n) in enumerate(((.20, .018, 22), (.165, .020, 20), (.20, .052, 22), (.172, .056, 20), (.186, .088, 20))): K.hue = tuple(A((.60, .53, .41)) * q.uniform(.75, 1.1)); K.line([T(.02, 0, .52) @ V(math.cos(t) * R * (1.08 + .02 * math.sin(3 * t + k)), y + .006 * math.sin(t * 2 + k), math.sin(t) * R * (.95 + .02 * math.sin(2 * t + k))) for t in np.linspace(0, TAU, n + 1)], .0175, 'wksea', 6, caps='', size=2)
    K.line([(.02 + .22 * math.cos(t), .088 * (1 - t * .9) + .012, .52 + .19 * math.sin(t)) for t in np.linspace(0, .9, 5)] + [(.10, .012, .74), (-.02, .010, .84), (-.20, .012, .86), (-.34, .006, .78)], .0175, 'wksea', 6, caps='ab', size=2); K.spot = None; K.hue = (1, 1, 1)
    drift(K, (.0, .05), .55, .55, .045, n=9, seed=9); tr = K.tree()
    for p, k in (((.02, 2, -.25), 8), ((-.12, 2, .50), 6)): h = cast(tr, p, (0, -1, 0), 3); h and mussels_on(K, tr, h[0], UP, .07, k, .04)
    h = cast(tr, (-.30, 2, .12), (0, -1, 0), 3); h and barnacles_on(K, tr, h[0], UP, .08, 11, .008); done(K, 'wk_blocks', {'wkwood': seawood(18, .5, .4), 'wkcrust': seairon(5), 'wksea': seastuff(5, .4)}, dist=.3, samples=64, sand=(.02, .4))

def shoe(K, M, seed=1, left=1):
    """Low leather shoe with open sides, straps and a stacked heel; toe = +z."""
    L = .262; rows = 15; cols = 13; X = []
    for i, t in enumerate(np.linspace(0, 1, rows)):
        z = (t - .5) * L; w = float(np.interp(t, (0, .04, .15, .35, .5, .68, .84, .94, 1), (.012, .024, .031, .028, .032, .044, .042, .031, .010))); cx = left * .008 * math.sin(t * PI) + left * .006 * t; top = float(np.interp(t, (0, .04, .12, .3, .42, .55, .7, .85, .95, 1), (.052, .068, .072, .050, .046, .066, .050, .036, .026, .014))); y0 = .024 - .016 * float(st(t, .20, .42)) + .010 * float(st(t, .85, 1)); op = 1 - float(st(t, .46, .60)); row = []
        for j, u in enumerate(np.linspace(-1, 1, cols)):
            a = abs(u); s = 1 if u > 0 else -1; cl = (s * w * min(1.04, math.sin((1 - a) * 0 + a * PI / 2) ** .75), y0 + (top - y0) * max(0, math.cos(a * PI / 2)) ** .62); k = [(0, .008), (.55, .010), (.80, .022), (.90, .70), (.97, 1.), (1.03, .55), (1.0, 0)]; q = a * 6; m = min(5, int(q)); f = q - m; ox = lerp(k[m][0], k[m + 1][0], f) * w * s; oy = lerp(k[m][1], k[m + 1][1], f); ho = y0 + (oy if a > .4 else 0) * (top - y0) + (.006 if a <= .4 else 0); row.append((cx + lerp(cl[0], ox, op), lerp(cl[1], ho, op), z))
        X.append(row)
    X = A(X); X = X + (rough(X, 26, seed) * .0035)[..., None] * A((1, .8, 0)); K.spot = ('hide', .30); h = A(rgb('#4a3020')); t = noise3(X, 30, seed)[..., None]; K.skin(X, 'wksea', M=M, flip=True, tone=h * (.7 + .7 * t)); K.hue = tuple(h * .55)
    so = [(p[0][0] * 1.03, p[0][2]) for p in X] + [(p[-1][0] * 1.03, p[-1][2]) for p in X[::-1]]; hy = [(.026 if i < 4 else .010 if i > 6 else .016) for i in range(rows)]; hy = hy + hy[::-1]; n = len(so); K.raw([(x, y + .002, z) for (x, z), y in zip(so, hy)] + [(x, y - .008, z) for (x, z), y in zip(so, hy)], [[i, (i + 1) % n, n + (i + 1) % n, n + i][::-1] for i in range(n)], 'wksea', 1, [(z / 2, y / 2) for (x, z), y in zip(so * 2, hy * 2)], M); K.box(.048, .024, .058, 'wksea', M @ T(left * .003, .008, -L / 2 + .036), .004, .8)
    for s in (-1, 1): K.line([M @ V(s * .027, .048, -.045), M @ V(s * .026, .062, -.012), M @ V(s * .008, .073, .014), M @ V(-s * .016 + .004, .070, .026 + .006 * s)], [.010, .0085, .0075, .006], 'wksea', 5, flat=.26, up=M.to_3x3() @ V(s, .6, 0))
    K.spot = None; K.hue = (1, 1, 1)
@model
def wk_shoes():
    K = W(57); shoe(K, T(-.12, -.004, .06, .03, .35, -.06), 1, 1); shoe(K, T(.09, .030, .02, .06, -.55, 1.22), 2, -1); K.hue = (.95, .88, .80)
    K.turn([(0, .006), (.060, .006), (.070, .010), (.112, .026), (.124, .030), (.124, .024), (.108, .014), (.068, -.004), (0, -.005)], 24, 'wkwood', T(.02, .024, -.24, .16, .2, .10), size=.9, bumps=.002); M = T(.26, .012, -.10, .03, -.35, .0); K.hue = tuple(A(rgb('#8c8a84'))); K.spot = ('grit', .3)  # pewter spoon with a fig-shaped bowl
    rows = []
    for t in np.linspace(0, 1, 7): z = lerp(.040, .092, t); w = .0215 * math.sin(PI * min(.98, max(.04, t * .90 + .06))) ** .7; rows.append([(x * w, .0095 * (x * x) - .0035 + (.004 if t > .9 else 0) + (.004 if t < .1 else 0), z) for x in np.linspace(-1, 1, 7)])
    K.skin(rows, 'wksea', M=M, flip=True); K.skin(A(rows) - A((0, .0018, 0)), 'wksea', M=M); K.line([M @ V(0, .003, .044), M @ V(0, .005, .02), M @ V(0, .006, -.05), M @ V(0, .006, -.075), M @ V(0, .007, -.082), M @ V(0, .007, -.092)], [.0035, .0036, .0034, .0036, .0062, .003], 'wksea', 6); K.spot = None; K.hue = (1, 1, 1)
    drift(K, (.02, -.06), .36, .33, .022, n=9, seed=4); tr = K.tree(); h = cast(tr, (.06, 2, -.30), (0, -1, 0), 3); h and barnacles_on(K, tr, h[0], UP, .05, 9, .006); h = cast(tr, (-.06, 2, -.27), (0, -1, 0), 3); h and mussels_on(K, tr, h[0], UP, .04, 4, .035); done(K, 'wk_shoes', {'wkwood': seawood(20, .4, .5), 'wksea': seastuff(7, .3, 14)}, dist=.2, samples=64, sand=(.01, .35))
@model
def wk_plates():
    K = W(58); q = np.random.default_rng(8); x = z = 0; K.spot = ('grit', .30)
    for i in range(8):
        r = .118 + q.uniform(-.004, .004); x += q.uniform(-.006, .010); z += q.uniform(-.008, .006); M = T(x, -.012 + i * .0088, z, q.uniform(-.03, .03) + .10, q.uniform(0, 6), q.uniform(-.03, .03) + .07); full = i == 7; c = A(rgb('#77766f')) * q.uniform(.75, 1.1); rim = [(.082, .006), (.118 / .118 * r - .002, .014), (r, .0165), (r - .001, .0185), (r - .006, .0175), (.080, .0095)]; pr = ([(.066, .0)] + rim + [(.066, .0035), (0, .003)]) if full else rim[1:5]; n = 28; a = np.linspace(0, TAU, n + 1); X = A([[(math.cos(t) * r_, y + .0022 * math.sin(t * 2 + i) * r_ / r, -math.sin(t) * r_) for t in a] for r_, y in pr]); g = noise3(X + A((0, i * .3, 0)), 38, i)[..., None]; K.skin(X, 'wksea', flip=True, M=M, tone=mix(c * .55, c * 1.25, st(g[..., 0], .3, .7)))
    K.spot = None; M = T(.17, .008, .13, .12, .3, -.25); K.spot = ('grit', .30); K.turn([(0, .003), (.060, .003), (.078, .0095), (.108, .0165), (.113, .0165), (.112, .013), (.080, .004), (.060, -.001)][::-1], 24, 'wksea', M, hue=rgb('#6c6b64')); K.spot = None; K.hue = (1, 1, 1); drift(K, (.02, .02), .30, .26, .020, n=8, seed=4); K.ball2((-.085, .055, -.03), (.035, .016, .045), 'wkcrust', 8, 5, .4, 30, 2); tr = K.tree(); h = cast(tr, (-.07, 1, -.05), (0, -1, 0), 2); h and barnacles_on(K, tr, h[0], UP, .06, 12, .006); h = cast(tr, (-.09, 1, .03), (0, -1, 0), 2); h and mussels_on(K, tr, h[0], UP, .045, 5, .035); done(K, 'wk_plates', {'wksea': seastuff(8, .25, 12), 'wkcrust': seairon(5)}, dist=.15, samples=64, sand=None)
PATINA = lambda X, s=1: mix(mix(rgb('#4f8a74'), rgb('#86bfa2'), st(noise3(X, 14 / s, 4) * .6 + noise3(X, 47 / s, 6) * .4, .35, .68)), rgb('#4a3826'), st(noise3(X, 11 / s, 9) * .7 + noise3(X, 50 / s, 7) * .3, .40, .24) * .9)
@model
def wk_bell():
    """Ship's bell on its side: crown away from you (-z), mouth towards you, the band for the name on top."""
    K = W(59); M = T(0, .118, .13, -PI / 2 - .10); pr = [(.0, .300), (.045, .298), (.078, .285), (.092, .262), (.097, .235), (.102, .218), (.1015, .214), (.1015, .150), (.105, .146), (.110, .128), (.120, .090), (.136, .048), (.154, .018), (.160, .004), (.156, 0), (.142, .004), (.126, .030), (.110, .075), (.098, .14), (.09, .22), (.06, .27), (0, .28)]; n = 28; a = np.linspace(0, TAU, n + 1); P = A(pr); X = np.stack([np.cos(a) * P[:, :1], np.broadcast_to(P[:, 1:], (len(P), n + 1)), -np.sin(a) * P[:, :1]], -1); C = PATINA(X); C[14:] *= .55; K.spot = ('grit', .45); K.skin(X, 'wksea', M=M, tone=C)
    for r, y, t in ((.1035, .222, .0035), (.1035, .144, .0040), (.128, .066, .003)): K.hue = rgb('#5f9880'); K.torus(r, t, 'wksea', M @ T(0, y, 0), 28, 5)
    K.hue = rgb('#5f9880')  # crown: two loops across each other
    for t in (0, PI / 2): K.line([M @ T(0, .292, 0, 0, t) @ V(math.cos(g) * .038, math.sin(g) * .052, 0) for g in np.linspace(0, PI, 9)], .011, 'wksea', 6)
    K.spot = None; K.hue = (1, 1, 1); K.line([M @ V(.0, .27, .0), M @ V(-.02, .12, .05), M @ V(-.035, .02, .085)], [.010, .011, .012], 'wkcrust', 6, bumps=.006, freq=30); K.ball2(M @ V(-.037, .005, .092), (.030, .034, .030), 'wkcrust', 8, 5, .25, 24)
    # flat band for the name, 130 degrees round, readable from the front: u to the right, v = 0 at the crown side
    g = np.linspace(PI / 2 + 1.13, PI / 2 - 1.13, 19); up = lambda t, y: M @ V(math.cos(t) * .1030, y, -math.sin(t) * .1030); hit = [[up(-t, y) for t in g] for y in (.206, .158)]; K.hue = (.95, .95, .95); X2 = A(hit); K.skin(X2, 'bellname', [[(i / 18, v) for i in range(19)] for v in (0., 1.)], flip=bool(np.cross(X2[1, 9] - X2[0, 9], X2[0, 10] - X2[0, 9])[1] < 0)); K.hue = (1, 1, 1)
    drift(K, (.0, .03), .34, .32, .055, n=8, seed=4); tr = K.tree(); h = cast(tr, (.075, 1, .06), (0, -1, 0), 2); h and barnacles_on(K, tr, h[0], h[1], .05, 9, .006); h = cast(tr, (-.09, 1, .09), (0, -1, 0), 2); h and mussels_on(K, tr, h[0], h[1], .05, 5, .038); done(K, 'wk_bell', {'wksea': seastuff(9, .2, 12), 'wkcrust': seairon(5)}, dist=.25, samples=64, sand=None)
@model
def wk_millstone():
    K = W(60); M = T(0, .055, 0, .13, .3, .06); n = 60; a = np.linspace(0, TAU, n + 1); R = .55; h = .10; lines = lambda t: ((t / TAU * 60) % 2 < 1); K.spot = ('grit', .8); c = A(rgb('#6d6a66')); rows = []; tone = []
    for r, y in ((R - .012, -h), (R, -h + .02), (R, h - .025), (R - .02, h), (.44, h + .002), (.17, h + .004), (.135, h - .004), (.13, h - .02), (.125, -h)): rows.append([(math.cos(t) * r * (1 + .006 * math.sin(t * 7)), y - (.010 if .15 < r < .5 and i % 2 else 0), -math.sin(t) * r) for i, t in enumerate(a)]); tone.append([c * (.72 if .15 < r < .5 and i % 2 else 1.) * (.4 if r < .134 else 1) for i in range(n + 1)])
    X = A(rows); X[..., 1] += rough(X, 6, 3) * .010; chip = np.exp(-((X[..., 0] - .50) ** 2 + (X[..., 2] - .22) ** 2) / .012); X[..., 1] -= chip * .06 * (X[..., 1] > 0); X[:, -1] = X[:, 0]; K.skin(X, 'wksea', flip=True, M=M, tone=A(tone) * (.8 + .4 * noise3(X, 7, 3))[..., None]); K.spot = None
    sand(K, [[M @ V(math.cos(t) * r, .03 + .02 * math.sin(t), -math.sin(t) * r) for t in np.linspace(0, TAU, 9)] for r in (.001, .13)]); drift(K, (-.1, -.42), .7, .45, .15, n=8, seed=2); tr = K.tree(); f = lambda x, z: cast(tr, (x, 2, z), (0, -1, 0), 3)
    for x, z, k in ((.32, .28, 12), (-.38, .12, 9)): q = f(x, z); mussels_on(K, tr, q[0], q[1], .13, k, .05)
    for x, z in ((.0, .35), (.30, -.18), (-.2, -.1)): q = f(x, z); barnacles_on(K, tr, q[0], q[1], .14, 14, .010)
    q = f(-.25, .33); anemone(K, q[0], UP, .10); q = f(.42, .02); tuft(K, q[0], UP, .16, 7); done(K, 'wk_millstone', {'wksea': seastuff(6, .55, 4)}, dist=.4, sand=None)
@model
def wk_sword():
    """Rapier: the hilt still good, the blade one bar of rust and pebbles."""
    K = W(61); M = T(0, .055, .10, .05, .0, .5); at = lambda *p: M @ V(*p); steel = tuple(A(rgb('#4c4a48'))); K.spot = ('grit', .25); K.hue = steel  # blade towards -z, pommel at +z
    K.turn([(0, -.030), (.010, -.029), (.021, -.018), (.024, 0), (.020, .017), (.010, .026), (.0, .030)], 10, 'wksea', M @ T(0, 0, .175, PI / 2)); K.hue = tuple(A(rgb('#5a4632'))); g = np.linspace(0, 1, 13); K.line([at(0, 0, lerp(.055, .150, t)) for t in g], [.0125 + .0022 * (i % 2) + .002 * math.sin(t * PI) for i, t in enumerate(g)], 'wksea', 8, size=.3); K.hue = steel
    K.line([at(x, .018 * math.copysign(abs(x) ** 1.5, x) * 12, .040) for x in np.linspace(-.105, .105, 9)], [.0085, .0055, .0055, .006, .0085, .006, .0055, .0055, .0085], 'wksea', 6, bumps=.003, freq=60)  # cross-guard
    for P, r in (([(.0, .012, .175), (.030, .010, .170), (.055, .0, .135), (.062, -.006, .09), (.050, -.004, .055), (.030, 0, .040)], .0050), ([(.012, 0, .035), (.045, .028, .020), (.058, .034, -.010), (.040, .026, -.036), (.010, .006, -.048)], .0048), ([(-.012, 0, .035), (-.045, -.028, .020), (-.058, -.034, -.010), (-.040, -.026, -.036), (-.010, -.006, -.048)], .0048), ([(.030, 0, .040), (.040, -.030, .015), (.022, -.046, -.018), (-.012, -.036, -.040)], .0045)): K.line([at(*p) for p in P], r, 'wksea', 6, bumps=.003, freq=60, size=.4)
    K.spot = None; K.hue = (1, 1, 1); z = np.linspace(-.02, -.62, 12); K.line([at(.004 * math.sin(i), .003 * math.cos(i * 2), q) for i, q in enumerate(z)], [.012, .024, .030, .026, .021, .018, .021, .025, .019, .017, .015, .009], 'wkcrust', 8, bumps=.018, freq=22, flat=.7); K.ball2(at(.03, -.02, -.05), (.05, .032, .055), 'wkcrust', 10, 6, .45, 24, 3); K.ball2(at(-.015, .0, -.36), (.045, .026, .05), 'wkcrust', 8, 5, .45, 24, 6)
    drift(K, (0, -.10), .26, .46, .045, n=8, seed=3); tr = K.tree(); f = lambda x, z_: cast(tr, (x, 1, z_), (0, -1, 0), 2); q = f(.0, -.10); q and barnacles_on(K, tr, q[0], q[1], .05, 10, .006); q = f(-.01, -.27); q and mussels_on(K, tr, q[0], q[1], .05, 6, .035); done(K, 'wk_sword', {'wksea': seastuff(11, .15, 16), 'wkcrust': seairon(7)}, dist=.2, samples=64, sand=None)

# ---------- tools ----------
@model
def wk_line():
    """Measuring line along z between two iron pins, a knot every half metre and a red rag at every metre."""
    K = W(62)
    for s in (-1, 1): M = T(0, 0, s * 2, s * .05, 0, .03); K.hue = (.34, .33, .33); K.spot = ('grit', .4); K.line([M @ V(0, y, 0) for y in (-.35, 0, .2, .47)], [.006, .010, .010, .0105], 'wksea', 7); K.torus(.026, .0065, 'wksea', M @ T(0, .495, 0, 0, 0, PI / 2), 12, 6)
    y = lambda z: .43 - .075 * (1 - (z / 2) ** 2); K.spot = ('rope', .5); K.hue = (.86, .78, .62); K.line([(0, y(z), z) for z in np.linspace(-2, 2, 25)], .0042, 'wksea', 5, size=2)
    for s in (-1, 1): K.line([(math.cos(t) * .0145, .43 + .010 * (t / TAU - 1), s * 2 + math.sin(t) * .0145) for t in np.linspace(0, TAU * 2.4, 20)], .0042, 'wksea', 5, size=2)
    for i in range(-3, 4):
        z = i * .5; K.hue = (.90, .82, .66); K.ball2((0, y(z), z), (.0105, .0105, .012), 'wksea', 7, 5, .2, 90, i + 9); K.line([(.002, y(z), z), (.012, y(z) - .025, z + .006), (.010, y(z) - .055, z + .002)], [.004, .0036, .003], 'wksea', 5, size=2)
        if i % 2 == 0: C = A(rgb('#a8301f')); X = [[(u * .020 * (1 - .15 * v) + .006 * math.sin(v * 4 + i), y(z) - .006 - v * .085, z + .008 * math.sin(u * 3 + v * 3 + i)) for u in (-1, 0, 1)] for v in np.linspace(0, 1, 4)]; K.skin(X, 'wkcloth', tone=[[C] * 3] * 4, size=1); K.skin(A(X) + A((0, 0, -.0012)), 'wkcloth', tone=[[C * .8] * 3] * 4, size=1, flip=True)
    done(K, 'wk_line', {}, dist=.2, sand=None)
@model
def wk_slate():
    """Slate in a wooden frame, held in the hand: front = +z, origin in the middle of the bottom edge. The pencil hangs from a string on the right."""
    K = W(63); w, h, f, t = .30, .22, .024, .012; K.hue = (1.25, 1.05, .80)
    for s in (-1, 1): K.box(w, f, t, 'oak', T(0, h / 2 + s * (h - f) / 2, 0), .0032, .9); K.box(f, h - 2 * f + .002, t * .92, 'oak', T(s * (w - f) / 2, h / 2, 0), .0032, .85)
    K.hue = (1, 1, 1); x, y = w / 2 - f + .001, h / 2 - f + .001
    for z, m in ((.0022, 'slateface'), (-.0022, 'wksea')): P = [(-x, h / 2 - y, z), (x, h / 2 - y, z), (x, h / 2 + y, z), (-x, h / 2 + y, z)]; K.hue = (.96, .96, .96) if z > 0 else (.12, .13, .14); K.raw(P, [[0, 1, 2, 3] if z > 0 else [3, 2, 1, 0]], m, 1., [(0, 1), (1, 1), (1, 0), (0, 0)])
    K.hue = (.88, .80, .64); K.spot = ('rope', .5); c = (w / 2 - .012, h - .012); K.line([(c[0], c[1], .008), (c[0] + .014, c[1] + .004, .012), (c[0] + .022, c[1] - .05, .012), (c[0] + .014, c[1] - .12, .013), (c[0] + .017, c[1] - .150, .014)], .0013, 'wksea', 4, size=2); K.torus(.0045, .0015, 'wksea', T(c[0], c[1], .0065, PI / 2), 9, 4); K.spot = ('grit', .3); K.hue = (.62, .62, .64); q = A((c[0] + .017, c[1] - .148, .014)); K.line([q, q + A((-.001, -.004, 0)), q + A((-.006, -.088, .001)), q + A((-.0068, -.100, .001))], [.0036, .0040, .0038, .0008], 'wksea', 7); K.hue = (.88, .80, .64); K.spot = ('rope', .5); K.line([q + A((.0, -.004 - .0022 * i, 0)) + A((math.cos(i * 1.6) * .0045, 0, math.sin(i * 1.6) * .0045)) for i in range(9)], .0012, 'wksea', 4, size=2); K.spot = None; K.hue = (1, 1, 1); done(K, 'wk_slate', {}, ground=None, dist=.05, samples=64)
@model
def div_bell():
    """Diving bell after Treileben, 1664. Origin = underside of the lead platform; mouth at 0.62 m, crown at 1.95 m, rope to 10 m. Material bellwater = the water surface inside."""
    K = W(64); y0 = .62; H = 1.30; R = .625; out = [(R - .012, 0), (R + .004, .0), (R + .010, .03), (R + .006, .07), (R - .022, .085), (.585, .18), (.560, .34), (.538, .50), (.545, .515), (.545, .545), (.532, .56), (.512, .72), (.490, .88), (.496, .895), (.496, .925), (.484, .94), (.462, 1.05), (.418, 1.14), (.345, 1.21), (.24, 1.255), (.13, 1.275), (.10, 1.30), (.0, 1.305)]; n = 32; M = T(0, y0, 0); P = A(out); a = np.linspace(0, TAU, n + 1); X = np.stack([np.cos(a) * P[:, :1], np.broadcast_to(P[:, 1:], (len(P), n + 1)), -np.sin(a) * P[:, :1]], -1); X = X + rough(X, 3, 2)[..., None] * .006; X[:, -1] = X[:, 0]; g = noise3(X, 4, 4) * .6 + noise3(X, 15, 5) * .4; st_ = noise3(X * A((1, .18, 1)), 9, 6); lead = mix(rgb('#5d6266'), rgb('#9a9c98'), st(g, .3, .72)); lead = mix(lead, rgb('#c9c8bf'), st(st_, .64, .84) * .55); lead = mix(lead, rgb('#4f5a4c'), st(P[:, 1:2] * 1. + .3 * g, .35, .0) * .5); K.spot = ('grit', .9); K.skin(X, 'wksea', flip=True, M=M, tone=lead)
    inn = [(R - .012, 0), (R - .040, .04), (.555, .20), (.525, .40), (.500, .60), (.470, .85), (.44, 1.03), (.33, 1.17), (.12, 1.235), (0, 1.24)]; K.hue = (.085, .095, .10); K.turn(inn, 24, 'wksea', M @ T(0, 0, 0, 0, 0, 0), bumps=.004); f0 = len(K.f) - 24 * (len(inn) - 1)
    for i in range(f0, len(K.f)): K.f[i] = K.f[i][::-1]; K.uv[i] = K.uv[i][::-1]
    K.spot = None; w = H / 3; r = .52; K.hue = (1, 1, 1); a16 = np.linspace(0, TAU, 25)[:-1]; K.raw([(math.cos(t) * r, y0 + w, -math.sin(t) * r) for t in a16], [list(range(24))], 'bellwater', 1., [(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in a16]); K.spot = ('grit', .6)
    for s in (0, PI / 2): K.hue = tuple(A(rgb('#5a5d5e'))); K.line([M @ T(0, 1.29, 0, 0, s) @ V(math.cos(g_) * .075, math.sin(g_) * .115, 0) for g_ in np.linspace(0, PI, 11)], .020, 'wksea', 7)
    for i in range(3):  # lugs and ropes for the platform
        t = i / 3 * TAU + PI / 2; c, s_ = math.cos(t), -math.sin(t); K.spot = ('grit', .6); K.hue = tuple(A(rgb('#5a5d5e'))); K.line([M @ V(c * (R + .004), .10 - .035 * math.cos(q), s_ * (R + .004)) + V(c * .040 * math.sin(q), 0, s_ * .040 * math.sin(q)) for q in np.linspace(0, PI, 7)], .012, 'wksea', 6); K.spot = ('rope', .7); K.hue = (.72, .64, .50); K.line([(c * lerp(.40, R + .045, q), lerp(.055, y0 + .085, q), s_ * lerp(.40, R + .045, q)) for q in np.linspace(0, 1, 4)], .013, 'wksea', 6, size=2); K.ball2((c * (R + .04), y0 + .05, s_ * (R + .04)), (.024, .028, .024), 'wksea', 7, 5, .15, 40, size=2); K.ball2((c * .395, .068, s_ * .395), (.026, .022, .026), 'wksea', 7, 5, .15, 40, size=2)
    K.spot = ('grit', .8); K.turn([(0, 0), (.44, 0), (.455, .010), (.455, .042), (.445, .052), (.415, .054), (.405, .046), (0, .044)], 24, 'wksea', None, bumps=.006, freq=5, hue=rgb('#6a6f72')); K.spot = ('rope', .7); K.hue = (.72, .64, .50); K.line([(.012 * math.sin(y * 2.2), y, .010 * math.cos(y * 1.7)) for y in np.r_[y0 + 1.36, np.linspace(y0 + 1.55, y0 + 9.36, 16)]], .024, 'wksea', 7, size=2, up=(1, 0, 0)); K.line([(math.cos(q) * .045, y0 + 1.40 + .004 * q, math.sin(q) * .032) for q in np.linspace(0, TAU * 3, 26)], .020, 'wksea', 6, size=2, up=(0, 1, 0)); K.spot = None; K.hue = (1, 1, 1); done(K, 'div_bell', {'wksea': seastuff(13, .25, 2)}, ground=None, dist=.8, samples=64)

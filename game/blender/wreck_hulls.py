"""The hulls on the sea floor. Built from sections like a real ship: keel, floor timbers, futtocks, planking inside and out, and then most of it is taken away again."""
from wreck_kit import *

WH = (.46, .40, .32)
class Hull:
    """Outside of the frames: at length z, s metres from the keel along the hull (port = plus). shape(z, side) -> half breadth of the floor, slope of the floor, turning circle of the bilge, slope of the side, height of the keel."""
    def __init__(s, shape, x0=0.): s.shape, s.x0, s.mem = shape, x0, {}
    def sec(s, z, side):
        k = (round(z, 2), side)
        if k not in s.mem: B, d, R, th, y0 = s.shape(z, side); q = np.arange(0, 7, .05); ph = d + (th - d) * np.clip((q - B) / (R * max(.2, abs(th - d))), 0, 1); s.mem[k] = np.r_[0, np.cumsum(np.cos(ph) * .05)][:-1], y0 + np.r_[0, np.cumsum(np.sin(ph) * .05)][:-1], ph
        return s.mem[k]
    def at(s, z, g):
        side = 1 if g > 0 else -1; x, y, ph = s.sec(z, side); q = abs(g) / .05; f = lambda a: float(np.interp(q, np.arange(len(a)), a)); a = f(ph); return A((s.x0 + side * f(x), f(y), z)), A((-side * math.sin(a), math.cos(a), 0.))
    def reach(s, z, y, side): Y = s.sec(z, side)[1]; i = np.argmax(Y > y); return i * .05 if Y.max() > y else 6.9
    def frame(s, z, g0, g1, h, n, off=0., lean=0.):
        """Points for the heart of a frame between g0 and g1, h thick, off = further inwards."""
        P, U = [], []
        for g in np.linspace(g0, g1, n + 1): p, u = s.at(z, g); P.append(p + u * (h / 2 + off) + A((0, 0, lean * abs(g)))); U.append(u)
        return A(P), A(U)
    def strake(s, g, z0, z1, off, n, lift=(0, 0), follow=0.):
        P, U = [], []
        for i in range(n + 1): t = i / n; z = lerp(z0, z1, t); p, u = s.at(z, g * (1 - follow * (z / 13) ** 2)); P.append(p + u * (off + lift[0] * (1 - t) ** 3 + lift[1] * t ** 3)); U.append(u)
        return A(P), A(U)
def nails(K, p, u, n, r=.017, h=.05):
    """Wooden pegs that stayed behind when the plank was gone."""
    a, b, u = frame(u)
    for i in range(n): q = A(p[i]); L = h * K.q.uniform(.4, 1.6); d = unit(u + (K.q.random(3) - .5) * .25); K.line([q - u * .02, q + d * L], [r, r * .8], 'wkwood', 4, caps='b', var=K.r.uniform(.6, .9))
def loose(K, c, L, w, th, turn, pitch=0., roll=0., bow=.05, gnaw=(1, 1), n=4, y=.02):
    """Plank lying about: c = (x, z)."""
    M = T(c[0], y, c[1], pitch, turn, roll); P = lineup((0, 0, -L / 2), (0, 0, L / 2), n, bow, sway=K.r.uniform(-.06, .06)); timber(K, [M @ V(*p) for p in P], w, th, M.to_3x3() @ V(0, 1, 0), ring='plank', gnaw=gnaw, wob=.3)
def drift(K, c, rx, rz, h, turn=0., n=9, seed=1):
    """Low hill of sand whose edges run down below the floor."""
    n = max(6, round(n * .85)); M = T(c[0], 0, c[1], 0, turn); u = np.linspace(-1, 1, n + 1); u = np.sign(u) * np.abs(u) ** .9; X = np.stack(np.broadcast_arrays(u[None, :] * rx, 0., u[:, None] * rz), -1).astype(float); r = np.hypot(u[None, :], u[:, None]); X[..., 1] = h * np.clip(1 - r, 0, 1) ** 1.3 * (1 + .22 * rough(X * A((1, 0, 1)) + A((c[0], 0, c[1])), .8, seed)) + h * .10 * np.sin(X[..., 0] * 5 + seed) * (r < .8) - .05 * st(r, .75, 1.1) - .012
    keep = X.copy(); K.skin([[M @ V(*p) for p in row] for row in keep], 'wksand', [[((M @ V(*p)).z / 2, (M @ V(*p)).x / 2) for p in row] for row in X], flip=True)
@model
def wreck_big():
    K = W(3); q = K.q; ru = K.r.uniform
    def shape(z, side):
        t = z / 13; full = max(.02, 1 - abs(t) ** (3.4 if z > 0 else 2.3)) ** .62; B = 2.15 * full + .12; rise = .02 + (.55 * abs(t) ** 5 if z > 0 else .75 * abs(t) ** 3.2); y0 = -.10 - .42 * abs(t) ** 3.5
        return (B, rise, 1.55, 1.10 + .07 * math.sin(z * .55 + 1), y0) if side < 0 else (B, rise * .8 - .004, 2.6, -.26 + .05 * math.sin(z * 1.3), y0)
    H = Hull(shape, -.15); tops = []; env = lambda z: 2.42 * math.exp(-abs((z - 1.3) / 7.6) ** 3.2)
    zs = [-11.6 + i * .92 + ru(-.04, .04) for i in range(26)]; H0 = .25
    for i, z in enumerate(zs):
        t = abs(z / 13); B = shape(z, -1)[0]; hy = env(z) * (1 if i % 5 == 2 else ru(.42, .97)); w = ru(.20, .245); lean = ru(-.02, .02)
        sb, pb = B + .75 + ru(-.1, .2), B + (.9 if i % 4 else .25) + ru(-.5, .35)
        P, U = H.frame(z, -sb, max(.5, pb), H0, 7 if t < .8 else 5, 0, lean); timber(K, P, w, H0, U, ring='open', gnaw=(.6, 1.3), wob=.14, taper=[.72, .9, 1, 1.06, 1, .9, .75])
        top = max(B + .9, H.reach(z, max(.3, hy), -1)); z2 = z + .30 + ru(-.03, .03); P, U = H.frame(z2, -(B * .55), -top, .22, 5 if hy > 1 else 4, ru(-.015, .015), lean); timber(K, P, w * .95, .22, U, gnaw=(.3, 1.15), wob=.15, taper=[1.05, 1.05, 1, .92, .8]); tops.append((P[-1], U[-1], hy))
        if hy > 1.15: hz = min(2.42, hy * ru(.8, 1.12)); P, U = H.frame(z + ru(.0, .05), -(sb + .06), -max(sb + .5, H.reach(z, hz, -1)), .20, 3, .0, lean * 1.5); timber(K, P, w * .9, .19, U, gnaw=(.4, 1.3), wob=.17, taper=[1, 1, .95, .78]); tops.append((P[-1], U[-1], hz))
        if i % 3 != 1 and 2 < i < 24: P, U = H.frame(z2 + .02, B * .6, B + 1.4 + ru(-.8, .6), .2, 5, .0, ru(-.10, .10)); timber(K, P, w * .9, .2, U, ring='open', gnaw=(.4, 1.5), taper=[1, 1, .7])
    # planking inside: a few long runs, bare frames in between
    for g, runs in {-.52: [(-9.3, -3.2), (3.4, 9.0)], .52: [(-8.6, -.9), (4.9, 9.4)], -.88: [(-8.4, -4.4), (-1.2, 3.8)], .88: [(-7.4, -3.6), (2.4, 7.6)], -1.24: [(-7.2, 1.7)], 1.24: [(-6.5, -4.2)], -1.60: [(-5.4, -1.5), (4.0, 7.5)], 1.62: [(-2.0, 2.6)], -1.98: [(1.5, 7.3)], -2.36: [(-4.4, 1.2)], -2.80: [(-3.4, 5.2)], -3.16: [(-1.9, 2.2)]}.items():
        for z0, z1 in runs: n = max(3, round((z1 - z0) / 1.25)); thick = .11 if abs(g) == 2.8 else .06; P, U = H.strake(g, z0, z1, H0 + thick / 2 + .005, n, (ru(0, .22) if K.r.random() < .45 else 0, ru(0, .28) if K.r.random() < .45 else 0), .25); timber(K, P, .335, thick, U, ring='plank', gnaw=(1.4, 1.4), wob=.22)
    # planking outside, still up on starboard
    for j, (z0, z1) in enumerate([(-9.5, 9.6), (-8.0, 8.8), (-6.6, 8.2), (-5.2, 7.4), (-3.6, 6.9), (-2.6, 5.6), (-.7, 4.6), (.6, 3.4)]):
        cut = lerp(z0, z1, ru(.35, .65))
        for a, b in ((z0, cut - .02), (cut + .02, z1)): n = max(2, round((b - a) / 1.4)); P, U = H.strake(-(2.62 + j * .335), a, b, -.05, n, (0, -ru(0, .12)), .30); timber(K, P, .325, .085, U, ring='plank', gnaw=(1.3, 1.3), wob=.14)
    # keel, keelson and the step of the main mast
    timber(K, [(-.15, -.10 - .42 * abs(z / 13) ** 3.5 + .02, z) for z in np.linspace(-13, -9.4, 6)], .36, .34, (0, 1, 0), gnaw=(1, .3)); timber(K, [(-.15, y, z) for z, y in ((9.2, -.10), (10.4, -.13), (11.5, -.06), (12.3, .16), (12.85, .52), (13.05, .86))], .34, .34, (0, .8, -.6), gnaw=(.3, 1.3))
    yk = lambda z: H0 - .10 - .42 * abs(z / 13) ** 3.5; timber(K, [(-.15 + .02 * math.sin(z), yk(z) + .15, z) for z in np.linspace(-9.7, .15, 8)], .40, .31, (0, 1, 0), gnaw=(1.4, .3), wob=.10); timber(K, [(-.15, yk(z) + .15, z) for z in np.linspace(2.25, 8.7, 6)], .39, .30, (0, 1, 0), gnaw=(.3, 1.4), wob=.10)
    y = yk(1.2)
    for sx in (-1, 1): timber(K, [(-.15 + sx * .235, y + .20, z) for z in np.linspace(.05, 2.4, 4)], .17, .41, (0, 1, 0), gnaw=(.8, .8), wob=.12)
    for a, b in ((.02, .72), (1.36, 2.42)): timber(K, [(-.15, y + .20, z) for z in np.linspace(a, b, 3)], .32, .40, (0, 1, 0), gnaw=(.3, .3), wob=.08)
    K.box(.32, .02, .7, 'wkwood', T(-.15, y + .07, 1.04), 0, .30)
    for i, z in enumerate((-7.9, -5.6, -3.4, -1.3, 3.1, 5.2, 7.3)): K.ball2((-.15 + ru(-.08, .08), yk(z) + .31, z), (.055, .035, .055), 'wkcrust', 7, 4, .3, 14, i)
    tr = K.tree(); P, U = [], []
    for z in zs[3:23]:
        for g in (-2.2, -1.75, -1.05, 1.1, 1.45, 1.9, 2.3):
            if K.r.random() < .55:
                p, u = H.at(z + ru(-.05, .05), g + ru(-.08, .08)); h = cast(tr, p + u * .8, -u, 1.)
                if h and h[1] @ u > .75: P.append(h[0]); U.append(u)
    for p, u in zip(P, U): nails(K, [p], u, 1)
    # what lies about
    for c in [((3.35, -6.8), 4.6, .33, .07, .28), ((4.0, -2.2), 5.4, .32, .08, -.22), ((3.75, 1.9), 3.6, .30, .07, .55), ((4.15, 5.6), 4.4, .34, .08, -.42), ((3.05, 8.6), 3.0, .3, .06, 1.1), ((-4.05, -7.4), 3.9, .32, .07, .12), ((-4.35, -1.5), 3.2, .30, .06, -.3), ((-4.1, 7.9), 3.7, .33, .08, .35), ((1.9, -10.6), 3.4, .30, .07, .8)]: loose(K, c[0], *c[1:], ru(-.05, .05), ru(-.18, .18), ru(-.03, .10), y=ru(-.01, .05))
    loose(K, (1.0, -1.7), 3.6, .32, .07, 1.05, -.06, .1, .06, y=.34); loose(K, (-1.3, 5.7), 3.1, .30, .06, .75, .10, -.2, .05, y=.52); loose(K, (-3.62, 2.3), 3.8, .3, .06, .06, .03, -1.0, .1, y=.38)
    for c, L, a in (((3.55, -4.6), 2.0, 1.2), ((3.8, 3.9), 2.3, 1.75), ((-4.3, 3.6), 1.9, .5), ((2.7, 10.7), 2.1, .6)): M = T(c[0], .04, c[1], 0, a, 0); timber(K, [M @ V((x / L) ** 2 * .5 - .1, 0, x) for x in np.linspace(-L / 2, L / 2, 6)], .22, .21, M.to_3x3() @ V(0, 1, 0), gnaw=(1.2, 1.4), wob=.16)
    for c in [((2.55, -3.6), .95, 2.9, .17), ((2.75, 5.6), .95, 2.4, .15), ((3.0, .9), .8, 1.6, .12), ((-1.9, -6.3), 1.6, 2.3, .20), ((-2.35, 6.4), 1.2, 1.9, .26), ((1.9, 3.4), 1.3, 1.9, .14), ((-1.0, 10.6), 1.5, 1.7, .22), ((.4, -11.4), 1.7, 1.6, .2)]: drift(K, *c, turn=ru(0, 3), seed=int(q.integers(99)))
    # growth
    tr = K.tree(); hi = sorted(tops, key=lambda t: -t[2]); up = A((0, 1, 0))
    for i in (0, 2, 4, 5, 8, 12, 15, 19, 23): p, u, y = hi[i]; ax = np.cross(u, (0, 0, 1)); ax = ax * np.sign(ax[1]); mussels_on(K, tr, p - ax * ru(.27, .38), unit(u + up * .2), ru(.12, .16), 11, axis=ax, el=1.35)
    for (x, z), k in (((-.15, -2.4), 12), ((-1.6, .8), 12), ((.88, -5.2), 9), ((-2.75, 3.2), 12), ((-.2, 6.3), 11), ((.88, 4.4), 8)): h = cast(tr, (x, 3, z), (0, -1, 0), 5); h and mussels_on(K, tr, h[0], h[1], ru(.14, .18), k, axis=(0, 0, 1), el=1.35)
    for i in (1, 3, 6, 9, 13): p, u, y = hi[i]; h = near(tr, p - A((0, .05, 0)), up); h and (anemone if i % 3 else fingers)(K, h[0], unit(h[1] + up), ru(.09, .15), ((.46, .40, .32), (.60, .27, .09))[i % 2])
    for x, z in ((-.15, 3.4), (-.2, -6.7), (1.9, .4), (-2.6, -2.9)): h = cast(tr, (x, 3, z), (0, -1, 0), 5); h and anemone(K, h[0], unit(h[1] + up), ru(.08, .13), (.46, .40, .32))
    for i in range(5): p, u, y = hi[3 * i + 4]; barnacles_on(K, tr, p - A((0, .25, 0)), u, .20, 8, .016)
    for i in range(4): p, u, y = hi[4 * i + 7]; h = cast(tr, p + u * .4 - A((0, .3, 0)), -u, 1); h and [K.ball2(h[0] + A((ru(-.01, .01), ru(-.05, .05), ru(-.03, .03))), (.035, ru(.035, .055), ru(.03, .05)), 'wksea', 7, 4, .5, 22, i * 3 + j, tone=[[A(rgb('#83764c')) * c for _ in range(8)] for c in (1.1, 1, .9, .7, .5)]) for j in range(2)]
    for i in range(16):
        h = cast(tr, (ru(-2.8, 3), 3, ru(-10, 10)), (0, -1, 0), 5)
        if h and h[0][1] > .12: tuft(K, h[0], unit(h[1] + up), ru(.12, .24), 6, ((.20, .19, .08), (.30, .15, .07))[i % 3 == 0])
    done(K, 'wreck_big', {'wkwood': seawood(1), 'wkcrust': seairon(1)}, dist=1.1, samples=64)

def brick(K, M, w=.178, h=.042, d=.083, hue=(.62, .47, .27)):
    """Small yellow brick; its long edges are worn round."""
    r = K.q; e = .009; j = lambda: r.uniform(-.0035, .0035); O = [(h / 2, d / 2 - e), (h / 2 - e, d / 2), (-h / 2 + e, d / 2), (-h / 2, d / 2 - e), (-h / 2, -d / 2 + e), (-h / 2 + e, -d / 2), (h / 2 - e, -d / 2), (h / 2, -d / 2 + e)]; X = [[(s * w / 2 + j(), y + j(), z + j()) for y, z in O] for s in (-1, 1)]; X = [q + q[:1] for q in X]
    K.hue = tuple(A(hue) * r.uniform(.70, 1.15) * (1, r.uniform(.90, 1.04), r.uniform(.75, 1.1))); K.spot = ('grit', .5); K.skin(X, 'wksea', tube=True, caps='ab', M=M, size=2, capvar=.95); K.hue = (1, 1, 1); K.spot = None
@model
def wreck_small():
    """Flat-bottomed freight sailer: bottom, one side still up, the other fallen outwards, a hearth of bricks near the stern."""
    K = W(8); q = K.q; ru = K.r.uniform; x0 = -.62; half = lambda z: 1.62 * max(.02, 1 - abs(z / 7.35) ** 3.0) ** .55; low = lambda z: -.02 - .10 * abs(z / 7) ** 4; tops = []
    for j, x in enumerate(np.linspace(-1.42, 1.42, 8)):  # bottom planks
        zz = [z for z in np.linspace(-7.2, 7.2, 60) if half(z) > abs(x) + .10]; a, b = zz[0], zz[-1]; cut = lerp(a, b, ru(.3, .7)); runs = [(a, cut - .03), (cut + .03, b)] if j not in (2, 6) else [(a, cut - 1.1), (cut + .5, b)]
        for a, b in runs: n = max(3, round((b - a) / 1.6)); timber(K, [(x0 + x + .015 * math.sin(z * 2 + j), low(z) + ru(-.012, .012) + .035, z) for z in np.linspace(a, b, n + 1)], .385, .06, (0, 1, 0), ring='plank', gnaw=(1., 1.), wob=.16)
    zs = np.arange(-6.3, 6.5, .53)
    for i, z in enumerate(zs):  # cross timbers with standing knees
        z = z + ru(-.05, .05); W_ = half(z); y = low(z) + .13; a, b = -W_ + .02, W_ - .02
        if i in (6, 15): a = -W_ * .1
        if i in (10, 19): b = W_ * .25
        if i != 12: timber(K, [(x0 + x, y + ru(-.006, .006), z + .02 * math.sin(x * 3 + i)) for x in np.linspace(a, b, 5)], ru(.15, .18), .125, (0, 1, 0), ring='open', gnaw=(.5, 1. if i % 4 else 1.6), wob=.16)
        if i % 2 == 0 or i in (5, 11, 17):  # starboard still stands
            h = (.35 + .95 * math.exp(-((z + .6) / 4.0) ** 4)) * ru(.55, 1.0); xb = x0 - W_; P = [(xb + .62, y + .01, z + .19), (xb + .20, y + .02, z + .19), (xb + .03, y + .10, z + .19), (xb - .07, y + .10 + h * .5, z + .20), (xb - .14, y + .02 + h, z + .20)]; U = [(0, 1, 0), (.2, 1, 0), (.8, .6, 0), (1, .15, 0), (1, .1, 0)]; timber(K, P, .13, .125, U, gnaw=(.6, 1.2), wob=.16, taper=[.8, 1, 1.1, .95, .75]); tops.append((A(P[-1]), h))
        if i % 2 == 1 and 1 < i < 23: ang = -.03; xb = x0 + W_ + .20; timber(K, [(xb + s, .05 + .06 * s + ru(-.01, .01) + .05, z + .1 * s * math.sin(i)) for s in np.linspace(0, 1.25 + ru(-.35, .2), 4)], .13, .12, (0, 1, 0), ring='open', gnaw=(1, 1.4), wob=.17)
    for j, (z0, z1) in enumerate([(-5.9, 5.8), (-4.9, 4.4), (-3.7, 2.9), (-2.2, 1.3)]):  # strakes that still stand on starboard
        cut = lerp(z0, z1, ru(.35, .65))
        for a, b in ((z0, cut - .02), (cut + .02, z1)): n = max(3, round((b - a) / 1.2)); zz = np.linspace(a, b, n + 1); timber(K, [(x0 - half(z) - .06 - .05 * j, low(z) + .15 + j * .285, z) for z in zz], .29, .05, (1, .16, 0), ring='plank', gnaw=(1.3, 1.3), wob=.14)
    for j, (z0, z1) in enumerate([(-5.6, 5.4), (-5.0, 5.6), (-4.4, 4.2), (-2.4, 3.1)]):  # port side, flat on the sand
        cut = lerp(z0, z1, ru(.3, .7))
        for a, b in ((z0, cut - .06), (cut + .06, z1)): n = max(3, round((b - a) / 1.3)); zz = np.linspace(a, b, n + 1); timber(K, [(x0 + half(z) * (1 - .04 * j) + .36 + j * .325 + .03 * math.sin(z + j), .015 + .022 * j + ru(-.01, .01), z) for z in zz], .315, .05, (0, 1, 0), ring='plank', gnaw=(1.2, 1.5), wob=.2)
    # mast step on a heavy floor, stem and stern posts
    for sx in (-1, 1): timber(K, [(x0 + sx * .16, .24, z) for z in np.linspace(1.35, 3.35, 4)], .13, .17, (0, 1, 0), gnaw=(.9, .9), wob=.12)
    for a, b in ((1.3, 2.05), (2.42, 3.4)): timber(K, [(x0, .24, z) for z in np.linspace(a, b, 3)], .20, .165, (0, 1, 0), gnaw=(.5, .5), wob=.1)
    K.box(.2, .02, .4, 'wkwood', T(x0, .175, 2.24), 0, .35)
    timber(K, [(x0, y, z) for z, y in ((5.9, .02), (6.7, .02), (7.15, .16), (7.38, .48), (7.5, .86))], .19, .2, (0, .7, -.7), gnaw=(.4, 1.3)); timber(K, [(x0, y, z) for z, y in ((-6.0, .03), (-6.9, .04), (-7.2, .25), (-7.34, .62))], .18, .2, (0, .7, .7), gnaw=(.4, 1.3))
    # the hearth
    hx, hz = x0 + .05, -4.75; timber(K, [(hx, .20, hz + z) for z in (-.52, 0, .52)], 1.12, .05, (0, 1, 0), ring='plank', gnaw=(.4, .4), wob=.05)
    for r_ in range(9):
        for c in range(5):
            if (r_, c) in ((0, 4), (1, 4), (8, 0), (8, 1), (0, 3)): continue
            brick(K, T(hx - .39 + c * .192 + (.09 if r_ % 2 else 0) + ru(-.006, .006), .245 + ru(-.004, .004), hz - .39 + r_ * .096, ru(-.03, .03), ru(-.05, .05), ru(-.03, .03)))
    for i in range(7): brick(K, T(hx - .42 + (i % 5) * .19 + ru(-.01, .01), .288 + .043 * (i > 4), hz - .41 + ru(-.01, .01), 0, ru(-.07, .07), 0), hue=(.40, .22, .13))
    for i in range(9): brick(K, T(hx + ru(-.2, 1.1), .19 if i % 2 else .06, hz + ru(.45, 1.1), ru(-.3, .3), ru(0, 3), ru(-.3, .3)))
    # a leeboard on the sand, and loose planks
    M = T(2.45, .06, 4.3, .03, .45, .05); K.hue = (.9, .85, .8)
    for j, (x, a, b) in enumerate(((-.36, -1.0, .75), (-.12, -1.22, 1.0), (.12, -1.22, 1.02), (.36, -1.05, .8))): timber(K, [M @ V(x * (1 + .10 * z), 0, z) for z in np.linspace(a, b, 5)], .245, .065, M.to_3x3() @ V(0, 1, 0), ring='plank', gnaw=(1, .8), wob=.16)
    K.hue = (1, 1, 1)
    for z in (-.7, .55): timber(K, [M @ V(x, .055, z) for x in np.linspace(-.5, .5, 4)], .10, .05, M.to_3x3() @ V(0, 1, 0), ring='plank', gnaw=(.7, .7), wob=.2)
    for c in [((2.15, -4.9), 2.6, .28, .05, .5), ((-2.75, -3.9), 2.9, .27, .05, .15), ((-2.55, 3.2), 2.4, .28, .05, -.25), ((1.0, 6.7), 2.0, .26, .05, 1.2), ((-.2, -.6), 2.2, .26, .05, .9)]: loose(K, *c, ru(-.05, .05), ru(-.2, .2), ru(0, .08), n=4, y=.03 if abs(c[0][0]) > 1 else .23)
    for c in [((-1.35, -2.5), .8, 1.5, .16), ((.35, 3.9), .9, 1.3, .15), ((-.4, -6.9), 1.1, .9, .16)]: drift(K, *c, turn=ru(0, 3), seed=int(q.integers(99)), n=7)
    tr = K.tree(); up = A((0, 1, 0)); hi = sorted(tops, key=lambda t: -t[1])
    for i in (0, 2, 5): p, h = hi[i]; mussels_on(K, tr, p - up * .20, A((1., .2, 0)), .10, 8, .05, axis=up, el=1.3)
    for x, z in ((x0 + .1, 1.6), (x0 + .7, -2.4)): h = cast(tr, (x, 3, z), (0, -1, 0), 5); h and mussels_on(K, tr, h[0], h[1], .18, 10, .05)
    for i in (1, 3, 6): p, h = hi[i]; q_ = near(tr, p - up * .04, up); anemone(K, q_[0], unit(q_[1] + up), ru(.07, .11), ((.46, .40, .32), (.60, .27, .09))[i % 2])
    for x, z in ((x0 - .8, 4.2), (x0 + 2.6, -1.6)): h = cast(tr, (x, 3, z), (0, -1, 0), 5); h and barnacles_on(K, tr, h[0], h[1], .20, 8, .014)
    for i in range(12):
        h = cast(tr, (ru(-2.2, 2.2), 3, ru(-6, 6)), (0, -1, 0), 5)
        if h and h[0][1] > .05: tuft(K, h[0], unit(h[1] + up), ru(.10, .22), 6, ((.18, .20, .07), (.30, .15, .07))[i % 4 == 0])
    done(K, 'wreck_small', {'wkwood': seawood(5, .8, .6), 'wkcrust': seairon(2), 'wksea': None or (lambda P, N: np.ones((len(P), 3)))}, dist=.8, samples=64)

@model
def wreck_stern():
    """Sternpost with its rudder still hanging in the gudgeons, leaning over."""
    K = W(21); ru = K.r.uniform; M = T(0, -.45, -.1, -.16, .0, .20); up = lambda *v: M.to_3x3() @ V(*v); at = lambda *p: M @ V(*p)
    timber(K, [at(0, y, 0) for y in np.linspace(-.1, 3.92, 7)], .34, .36, up(0, 0, 1), gnaw=(0, 1.4), wob=.12, taper=[1.1, 1, 1, .95, .85])
    timber(K, [at(0, y, .30) for y in np.linspace(-.1, 2.3, 6)], .30, .26, up(0, 0, 1), gnaw=(0, 1.6), wob=.14)
    for s in (-1, 1):  # ends of the outer planking in the rabbet
        for j, (y, L) in enumerate(((.62, 1.9), (.96, 1.5), (1.30, 1.75), (1.64, .9), (1.98, 1.2)) if s < 0 else ((.62, 1.2), (.96, .7), (1.30, .45))): timber(K, [at(s * (.17 + .24 * t * L + .06 * t * t), y + .03 * t, .10 + t * L) for t in np.linspace(0, 1, 4)], .32, .07, up(s, 0, -.25), ring='plank', gnaw=(.3, 1.6), wob=.15)
    timber(K, [at(0, .16, z) for z in np.linspace(-1.05, 1.9, 6)], .34, .30, up(0, 1, 0), gnaw=(.8, 1.5))
    R = M @ T(0, 0, -.30, 0, -.34, 0)  # the rudder turned a little to one side
    for j, (z, y0, y1, w) in enumerate(((-.05, .30, 4.02, .27), (-.33, .34, 3.35, .29), (-.62, .40, 2.65, .30), (-.90, .48, 1.75, .27))): timber(K, [R @ V(0, y, z * (1 - .10 * (y / 4))) for y in np.linspace(y0, y1, 5)], w, .17 - .02 * j, R.to_3x3() @ V(1, 0, 0), ring='beam', gnaw=(.6, 1.5 if j else 1.), wob=.12, edge=.2)
    for y in (.80, 1.95, 3.1):  # gudgeons and pintles, one lump of rust
        for s in (-1, 1):
            K.line([at(s * .19, y, .42 - .1 * (y > 2.4)), at(s * .20, y, .1), at(s * .19, y, -.16)], [.05, .055, .06], 'wkcrust', 6, bumps=.022, freq=14, seed=int(y * 9), flat=.55, up=up(1, 0, 0)); L = min(.86, .92 - .22 * (y - .7))
            K.line([R @ V(s * .10, y + .10, .10), R @ V(s * .115, y + .10, -L * .5), R @ V(s * .10, y + .10, -L)], [.06, .05, .035], 'wkcrust', 6, bumps=.02, freq=14, seed=int(y * 7) + s, flat=.5, up=R.to_3x3() @ V(1, 0, 0))
        K.line([at(0, y - .10, -.25), at(0, y + .20, -.25)], [.075, .07], 'wkcrust', 7, bumps=.02, freq=12, seed=int(y * 5))
    drift(K, (.1, .2), 1.2, 1.5, .24, n=7, seed=5); tr = K.tree(); y_ = A((0, 1, 0))
    for p, n, k in ((at(.17, 3.45, 0), (1, .1, 0), 11), (R @ V(-.09, 2.2, -.55), (-1, .2, 0), 10), (at(-.25, 1.3, .7), (-1, .3, 0), 7)): mussels_on(K, tr, A(p), unit(A(n, float)), .15, k, axis=y_, el=1.3)
    for p, n in ((at(.15, 2.0, .1), (1, .2, 0)), (R @ V(-.09, 1.5, -.3), (-1, .1, 0))): barnacles_on(K, tr, A(p), unit(A(n, float)), .20, 8, .015)
    for p, n in ((at(.02, 3.8, -.02), y_), (R @ V(-.10, 1.0, -.62), (-1, .3, 0)), (at(-.42, 1.80, .75), (-.4, 1, 0))): h = near(tr, A(p), n); anemone(K, h[0], unit(h[1] + A(n, float)), .12, WH)
    for i in range(3): h = cast(tr, (ru(-.5, .6), 4.6, ru(-1, 1.2)), (0, -1, 0), 6); h and h[0][1] > .2 and tuft(K, h[0], unit(h[1] + y_), .2, 7)
    done(K, 'wreck_stern', {'wkwood': seawood(9, .6, .3), 'wkcrust': seairon(4)}, dist=.8, samples=64)
@model
def wreck_ribs():
    K = W(33); ru = K.r.uniform; tops, tang = [], []
    for i, (z, h, l, tw) in enumerate(((-1.72, 1.25, -.10, .10), (-.88, 1.86, .06, -.08), (-.02, 1.52, -.16, .05), (.92, 2.02, .10, .12), (1.70, .92, .22, -.2))):
        M = T(-.35 + ru(-.1, .1), -.45, z, l, tw, ru(-.05, .1)); n = 8; P, U = [], []
        for t in np.linspace(0, 1, n + 1): a = .18 + 1.12 * t; r = 1.75; P.append(M @ V(.95 - math.sin(a) * r * .95 + .55, (1 - math.cos(a)) * r * (h + .45) / 1.32, 0)); U.append(M.to_3x3() @ V(math.sin(a) * .7 + .3, math.cos(a), 0))
        P = [M @ V(1.05 - 1.75 * math.sin(.15 + 1.2 * t), .05 + (h + .42) * (1 - math.cos(.15 + 1.2 * t)) / (1 - math.cos(1.35)), 0) for t in np.linspace(0, 1, n + 1)]; T_ = np.gradient(A(P), axis=0); U = [np.cross(t, M.to_3x3() @ V(0, 0, 1)) for t in T_]; timber(K, P, .21, .20, U, gnaw=(1, 1.3), wob=.16, taper=[1, 1.05, 1, .9, .74]); tops.append(A(P[-1])); tang.append(unit(A(P[-1]) - A(P[-2])))
    timber(K, [(-.62 + .03 * z, .74 + .03 * z, z) for z in np.linspace(-1.35, 1.25, 5)], .30, .06, (-.9, .42, 0), ring='plank', gnaw=(1.5, 1.5)); loose(K, (.95, .4), 2.4, .28, .06, .4, .04, .1, .04, n=4); tr = K.tree(); up = A((0, 1, 0))
    for i in (1, 3): mussels_on(K, tr, tops[i] - tang[i] * .25, A((1., .3, 0)), .12, 10, axis=tang[i], el=1.35)
    barnacles_on(K, tr, tops[2] - up * .3, unit(A((-1, .4, 0))), .18, 8, .015); h = near(tr, tops[0] - up * .04, up); anemone(K, h[0], unit(h[1] + up), .11, (.60, .27, .09)); h = near(tr, tops[2] - up * .04, up); anemone(K, h[0], unit(h[1] + up), .10); drift(K, (.3, -1.2), .8, .9, .12, n=8, seed=4); drift(K, (.45, 1.2), .9, .9, .14, n=8, seed=7)
    for i in range(3): h = cast(tr, (ru(-.6, .9), 3, ru(-1.5, 1.6)), (0, -1, 0), 4); h and tuft(K, h[0], unit(h[1] + up), .16, 6)
    done(K, 'wreck_ribs', {'wkwood': seawood(12, .7, .4)}, dist=.7, samples=64)

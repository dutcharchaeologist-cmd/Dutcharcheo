"""Outside on Nova Zembla: driftwood, sledge, pack ice, floes, iceberg, stones, grave, torch, fur hat and the open boat."""
from nova_kit import *
def stub(K, p, d, r, L, seed): p, d = V(*p), V(*d).normalized(); trunk(K, p, p + d * L, r, r * .55, 6, 2, bend=.03, ends=(0, 3), seed=seed, var=.9)
@model
def drift_log1():
    K = N(40); trunk(K, (-1.0, .115, .03), (1.0, .10, -.05), .118, .095, 12, 6, bend=.02, ends=(1, 2), seed=1); stub(K, (.35, .16, -.02), (.5, .8, -.5), .028, .13, 3); stub(K, (-.45, .12, .08), (-.3, .25, 1), .024, .10, 4)
    snow_on(K, .042, .042, slope=.60, bare=.22, tris=260, seed=3, step=.07, wide=.07, corner=.03); fin(K, 'drift_log1', dist=.4, ground=0, angle=50)
@model
def drift_log2():
    K = N(41); trunk(K, (-1.6, .15, -.05), (1.6, .125, .08), .152, .118, 12, 8, bend=.025, ends=(3, 1), seed=12); stub(K, (.6, .2, .08), (.35, .9, .5), .036, .20, 5); stub(K, (-.7, .2, -.08), (-.5, .5, -.8), .030, .13, 6)
    snow_on(K, .052, .052, slope=.58, bare=.20, tris=360, seed=6, step=.09, wide=.09, corner=.04); fin(K, 'drift_log2', dist=.4, ground=0, angle=50)
@model
def drift_log3():
    """Whole tree with its root plate, washed clean by the sea."""
    K = N(42); r = K.r; trunk(K, (2.2, .13, .10), (-1.75, .30, 0), .125, .205, 13, 9, bend=.018, ends=(3, 0), seed=22, flare=.55); c = V(-1.80, .33, 0)
    K.raw([c + V(-.06 - .05 * r.random(), math.sin(i / 11 * math.tau) * .27, math.cos(i / 11 * math.tau) * .27) for i in range(11)], [list(range(11))], 'greywood', .5)
    for i in range(11):
        a = i / 11 * math.tau + r.uniform(-.2, .2); L = r.uniform(.38, .78) * (1 if math.sin(a) > -.35 else .42); d = V(-.35 + r.uniform(-.25, .2), math.sin(a), math.cos(a)); q = r.uniform(.050, .085); p0 = c + V(.10, math.sin(a) * .13, math.cos(a) * .13); w = V(r.uniform(-.3, .3), r.uniform(-.2, .3), r.uniform(-.3, .3)); pts = [p0 + d * L * t + w * L * t * t for t in (0, .35, .7, 1)]
        for p in pts: p.y = max(.025, p.y)
        K.tube(pts, lambda t, q=q: q * (1 - .78 * t) * (1 + .12 * math.sin(t * 9)), 'greywood', 7, var=r.uniform(.75, .98), jitter=0)
        if L > .5: e = pts[2]; K.tube([e, e + V(r.uniform(-.2, 0), r.uniform(.05, .2), r.uniform(-.2, .2))], q * .36, 'greywood', 5, q * .12, var=.85)
    stub(K, (.8, .28, .04), (.4, .9, .3), .035, .22, 8); stub(K, (.1, .3, -.1), (.2, .5, -.8), .034, .15, 9)
    snow_on(K, .062, .066, slope=.56, bare=.18, tris=560, seed=8, step=.12, wide=.10, corner=.05); fin(K, 'drift_log3', dist=.5, ground=0, angle=50)
@model
def drift_pile():
    K = N(43); r = K.r
    for i in range(6): z = -.78 + i * .31; q = r.uniform(.12, .165); L = r.uniform(1.2, 1.7); a = r.uniform(-.10, .10); c = r.uniform(-.2, .2); trunk(K, (c - L, q, z - a * L), (c + L, q * .95, z + a * L), q, q * .82, 9, 5, bend=.012, ends=(r.choice((1, 3)), r.choice((1, 2))), seed=50 + i)
    for i in range(4): z = -.56 + i * .36; q = r.uniform(.10, .14); L = r.uniform(1.0, 1.6); a = r.uniform(-.2, .2); c = r.uniform(-.25, .25); trunk(K, (c - L, .37 + q * .3, z - a * L), (c + L, .36 + q * .3, z + a * L), q, q * .85, 9, 5, bend=.015, ends=(r.choice((1, 2)), 1), seed=60 + i)
    for i in range(2): z = -.22 + i * .34; q = r.uniform(.09, .12); trunk(K, (-1.3 + i * .3, .60, z + .22), (1.1 + i * .2, .61, z - .16), q, q * .8, 9, 5, bend=.02, ends=(1, 3), seed=70 + i)
    bar(K, (-1.2, .06, 1.02), (.9, .74, .42), .19, .036, 'oak', .7, 3, .006, .004); bar(K, (.25, .05, 1.12), (1.75, .52, .30), .17, .034, 'timber', 1, 3, .006, .004); trunk(K, (-1.72, .05, .62), (-.7, .95, -.1), .06, .045, 7, 3, ends=(1, 2), seed=81)
    snow_on(K, .10, .085, slope=.50, bare=.16, tris=900, seed=9, step=.13, wide=.13, corner=.07); fin(K, 'drift_pile', dist=.6, ground=0, angle=50)
@model
def hand_sled():
    """Hauling sledge, 2 m, front = +z, with its rope lying in front."""
    K = N(44); r = K.r
    for s in (1, -1):
        x = s * .30; top = [(-1.0, .19), (-.6, .205), (.35, .205), (.66, .215), (.84, .27), (.95, .37), (1.0, .47)]; low = [(1.045, .44), (.985, .29), (.86, .13), (.66, .030), (.35, .0), (-.9, .0), (-1.0, .03)]; K.poly(top + low, .052, 'oak', T(x, 0, 0, 0, -PI / 2) @ T(0, 0, 0), .007, .72, 2); K.tube([V(x, .0, -.98), V(x, -.002, .35), V(x, .022, .66), V(x, .12, .865), V(x, .28, .995), V(x, .43, 1.053)], .009, 'iron', 4, sq=2.2, var=.9)
    for z in (-.84, -.32, .22, .66): K.bx(.78, .058, .085, 'greywood', T(0, .232, z, 0, r.uniform(-.02, .02)), .008, r.uniform(.85, 1.05), 0, 2, .003, ends=1); [K.torus(.050, .0085, 'rope', T(s * .30, .222, z, 0, 0, 0) @ T(0, 0, 0, PI / 2, 0), 9, 4) for s in (1, -1)]
    trunk(K, (-.36, .445, .985), (.36, .445, .985), .026, .024, 7, 2, ends=(1, 1), seed=90, bend=0)
    for i in range(5): K.bx(.112, .022, 1.86, ('oak', 'greywood', 'oak', 'timber', 'oak')[i], T(-.27 + i * .135, .274, -.10 + r.uniform(-.03, .03), 0, r.uniform(-.012, .012)), .005, (.70, .92, .60, 1.05, .76)[i], 2, 4, .002, ends=1)
    K.tube([V(-.30, .46, 1.0), V(-.30, .30, 1.09), V(-.27, .06, 1.24), V(-.22, .016, 1.5), V(-.10, .014, 1.86), V(.05, .014, 2.02), V(.20, .014, 1.88), V(.25, .014, 1.55), V(.28, .06, 1.24), V(.30, .30, 1.09), V(.30, .46, 1.0)], .013, 'rope', 7, caps=False)
    [K.torus(.034, .012, 'rope', T(s * .30, .445, .985, 0, 0, PI / 2), 9, 5) for s in (1, -1)]
    snow_on(K, .022, .05, slope=.7, bare=.50, tris=260, seed=5, step=.04, box=(-.4, .4, -1.02, .8)); fin(K, 'hand_sled', dist=.3, ground=0, angle=44)
@model
def sled_load():
    """Load of driftwood for hand_sled, same origin."""
    K = N(45); r = K.r
    for i, (x, y, q, L, z) in enumerate(((-.22, .375, .088, .95, -.14), (-.03, .370, .084, 1.05, -.06), (.17, .380, .094, .90, -.20), (-.13, .520, .078, 1.0, -.10), (.07, .525, .082, .86, -.02), (-.02, .655, .066, .92, -.16), (.29, .345, .055, .70, 0))): a = r.uniform(-.03, .03); trunk(K, (x - a, y, z - L), (x + a, y, z + L), q, q * r.uniform(.8, .95), 9, 3, bend=.012, ends=(1, r.choice((1, 2, 3))), seed=100 + i)
    for z in (-.55, .38): K.tube([V(-.37, .26, z), V(-.335, .40, z + .01), V(-.225, .56, z), V(-.09, .715, z), V(.05, .72, z), V(.17, .58, z - .01), V(.30, .43, z), V(.36, .33, z), V(.355, .26, z)], .012, 'rope', 7, caps=False)
    snow_on(K, .045, .05, slope=.58, bare=.24, tris=420, seed=4, step=.09, wide=.08, corner=.04, skip=('rope',)); fin(K, 'sled_load', dist=.3, ground=.26, angle=50)
DEEP = lambda y0, y1, k=1.0: (lambda p: tuple(lerp(a, b, ss((p.y - y0) / (y1 - y0))) * k for a, b in zip((.34, .70, .80), (.90, .98, 1.0))))
def ridge(name, seed, W, D, Hh):
    K = N(seed); r = K.r; n = 21
    for i in range(n):
        x = lerp(-W / 2 + .5, W / 2 - .5, (i + .5) / n) + r.uniform(-.25, .25); env = math.sin(clamp((x + W / 2) / W, .04, .96) * PI) ** .6; w, d = r.uniform(1.0, 2.1), r.uniform(.9, 1.9) * (.6 + .5 * env); th = r.uniform(.16, .40); tilt = r.choice((-1, 1)) * r.uniform(.5, 1.32); z = r.uniform(-.55, .55) * D * .42 * (1 - .3 * env); y = r.uniform(.12, .62) * Hh * env * (1.05 - abs(z) / D); shard(K, T(x, y + .05, z, tilt, r.uniform(-.7, .7), r.uniform(-.35, .35)), w, d, th, seed * 100 + i, r.randint(6, 9), 1.0 if abs(tilt) < 1.0 else .85, r.uniform(.92, 1.06))
    for i in range(16): x, z = r.uniform(-W / 2 + .1, W / 2 - .1), r.choice((-1, 1)) * r.uniform(.22, .50) * D; q = r.uniform(.12, .36); cut(K, T(x, q * .35, z, r.uniform(-.4, .4), r.random() * 6, r.uniform(-.4, .4)), (q * 1.3, q * .7, q), seed * 100 + 50 + i, 'ice', 6, r.uniform(.9, 1.05), DEEP(-q * .7, q * .6))
    P = []; nx, nz = 18, 8  # snow blown against the foot
    for j in range(nz + 1):
        for i in range(nx + 1): u, v = i / nx * 2 - 1, j / nz * 2 - 1; e = max(0, 1 - (abs(u) ** 2.4 + abs(v) ** 2.2)); x, z = u * W * .53, v * D * .56; P.append(V(x + (n1(x, 0, z, 1.1, seed) - .5) * .5, -.05 + (Hh * .30 * e ** .7) * (.5 + 1.0 * n1(x, 1, z, .8, seed + 2)), z + (n1(x, 2, z, 1.1, seed) - .5) * .4))
    mesh_in(K, P, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i][::-1] for j in range(nz) for i in range(nx)], 'snow')
    snow_on(K, .09, .16, slope=.66, bare=.24, tris=420, seed=seed, step=.2, wide=.2, corner=.10, keep=lambda x, y, z: 1 if y > .25 else 0); fin(K, name, dist=1.0, ground=-.05, angle=30)
@model
def ice_ridge1(): ridge('ice_ridge1', 46, 7.0, 3.0, 2.2)
@model
def ice_ridge2(): ridge('ice_ridge2', 47, 7.0, 3.0, 2.0)
def floe(name, seed, w, d, th, n, bits=0):
    """Drifting floe: surface at y = .30, raised rim of snow, breaks blue-green, under water a pale foot that runs on a little."""
    K = N(seed); r = K.r; ph = r.random() * 6; E = []; cor = sorted(r.uniform(0, math.tau) for _ in range(7))
    for i in range(n): a = i / n * math.tau; q = .90 + .16 * (n1(math.cos(a) * 1.3 + seed, 0, math.sin(a) * 1.3, 1, seed) - .5) * 2 + .05 * (n1(math.cos(a) * 5, 3, math.sin(a) * 5, 1, seed + 1) - .5) * 2 + r.uniform(-.018, .018); E.append(V(math.cos(a) * w / 2 * q, 0, math.sin(a) * d / 2 * q))
    m = min(w, d) / 2; Y = .30; e = lambda x: 1 - x / m
    top = [(0.0, .0, 0), (.34, .0, .02), (.66, .0, .02), (e(.42), .0, .02), (e(.20), .055, .03), (e(.085), .070, .03), (e(.02), .035, .02)]; P, F = [], []
    for j, (k, h, a) in enumerate(top): P += [V(p.x * k, Y + h * (.6 + .8 * n1(p.x * 1.7, j * .3, p.z * 1.7, 1, seed + 5)) + (n1(p.x * k, 0, p.z * k, .7, seed + 3) - .5) * a * 2, p.z * k) for p in E]
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(top) - 1) for i in range(n)]; K.round = True; K.raw(P, F, 'snow', .98, [(p.x / 2, p.z / 2) for p in P]); K.round = False; edge = P[-n:]
    lv = [(e(.02), .0, (.90, .98, 1)), (1.0, -.09, (.66, .92, .95)), (e(.03), -.26, (.44, .80, .86)), (e(.07), -.34, (.38, .76, .82)), (e(-.10), -.42, (.52, .88, .92)), (e(.10), -.30 - th * .55, (.34, .72, .80)), (e(.55), -th, (.22, .52, .62))]; Q, C = [], []
    for j, (k, y, c) in enumerate(lv):
        for i, p in enumerate(E): g = r.uniform(.90, 1.08); jx = r.uniform(-.045, .045) if 0 < j < 6 else 0; Q.append(edge[i].copy() if j == 0 else V(p.x * k + jx, Y + y * (1 if j < 2 else r.uniform(.9, 1.1)), p.z * k + r.uniform(-.045, .045))); C.append(tuple(x * g for x in c))
    K.tone = C; K.raw(Q, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(lv) - 1) for i in range(n)], 'ice')
    for i in range(bits): a = r.random() * 6.28; q = r.uniform(.45, .80); x, z = math.cos(a) * w / 2 * q, math.sin(a) * d / 2 * q; s = r.uniform(.35, .8); shard(K, T(x, Y + .10 * s, z, r.uniform(-.5, .5), r.random() * 6, r.uniform(-.5, .5)), s * 1.5, s * 1.1, s * .35, seed * 10 + i, 7)
    fin(K, name, dist=.7, angle=32)
@model
def floe1(): floe('floe1', 48, 3.2, 2.8, .60, 22)
@model
def floe2(): floe('floe2', 49, 5.4, 4.2, .75, 28)
@model
def floe3(): floe('floe3', 51, 8.0, 6.4, .90, 34, 2)
@model
def floe4(): floe('floe4', 53, 12.0, 9.0, 1.10, 42, 4)
@model
def berg():
    """Small iceberg, 14 x 10 x 7 m, water line at y = 0."""
    K = N(54); deep = lambda p: tuple(lerp(a, b, ss((p.y + 1.2) / 3.4)) for a, b in zip((.30, .66, .78), (.86, .97, 1.0)))
    for i, (x, y, z, a, b, c, rx, ry, rz, s) in enumerate(((-1.2, 1.1, .2, 4.6, 5.4, 3.9, .10, .3, -.16, 3), (3.4, .2, -.4, 3.8, 3.3, 3.6, -.12, .8, .20, 5), (-4.4, -.2, -.6, 2.9, 2.4, 3.1, .16, 1.9, .10, 8), (.8, -1.4, 1.6, 5.8, 1.9, 3.5, .04, .1, .05, 11), (4.9, -1.1, 1.6, 2.2, 1.7, 2.0, .2, .4, -.1, 14))):
        M = T(x, y, z, rx, ry, rz); cut(K, M, (a, b, c), 540 + s, 'ice', 13, 1, lambda p, M=M: deep(M @ p), (.52, .86))
    snow_on(K, .30, .45, slope=.70, bare=.10, tris=520, seed=12, step=.42, wide=.5, corner=.35, keep=lambda x, y, z: 1 if y > .25 else 0, ragged=.08); fin(K, 'berg', dist=3.0, angle=30)
def hull26(z):
    """Half width of the hole for the ship: 26 m long, bow at +z."""
    t = z / 13.0; return 3.75 * (1 - max(0, t) ** 3.2) ** .75 * (1 - .42 * max(0, -t) ** 3) if abs(t) < 1 else 0
@model
def ice_ship():
    K = N(55); r = K.r; zs = [i / 60 * 26.8 - 13.4 for i in range(61)]; side = [(hull26(z * .97) + .15, z) for z in zs if abs(z) < 12.6]; loop = [(x, z) for x, z in side] + [(-x, z) for x, z in side[::-1]]; L = [0]
    for i in range(len(loop)): a, b = loop[i], loop[(i + 1) % len(loop)]; L.append(L[-1] + math.dist(a, b))
    def at(s, out):
        s %= L[-1]; i = max(j for j in range(len(loop)) if L[j] <= s); a, b = loop[i], loop[(i + 1) % len(loop)]; t = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); d = V(b[0] - a[0], 0, b[1] - a[1]).normalized(); nn = V(d.z, 0, -d.x); return V(lerp(a[0], b[0], t), 0, lerp(a[1], b[1], t)) + nn * out, math.atan2(nn.x, nn.z)
    n = 34
    for i in range(n):  # slabs leaning against the hull
        p, a = at((i + r.uniform(.1, .9)) / n * L[-1], r.uniform(.15, .55)); w = r.uniform(1.5, 3.0); h = r.uniform(1.3, 2.9); tilt = r.uniform(.75, 1.28); shard(K, T(p.x, h * .30, p.z, 0, a) @ T(0, 0, .35, -tilt + PI if False else tilt - PI / 2 + PI / 2, r.uniform(-.25, .25), r.uniform(-.3, .3)), w, h, r.uniform(.22, .46), 5500 + i, r.randint(6, 9), 1, r.uniform(.92, 1.05))
    for i in range(20): p, a = at((i + r.uniform(0, 1)) / 20 * L[-1], r.uniform(1.4, 2.8)); w = r.uniform(1.2, 2.6); shard(K, T(p.x, r.uniform(.10, .34), p.z, r.uniform(-.5, .5), r.random() * 6, r.uniform(-.45, .45)), w, w * r.uniform(.6, .9), r.uniform(.25, .45), 5600 + i, r.randint(6, 8))
    for i in range(26): p, a = at(r.uniform(0, L[-1]), r.uniform(.6, 3.2)); q = r.uniform(.14, .42); cut(K, T(p.x, q * .4, p.z, r.random(), r.random() * 6), (q * 1.3, q * .8, q), 5700 + i, 'ice', 6, 1, DEEP(-q * .8, q * .7))
    m = 64; rows = [(.05, .50, 0), (.55, .62, .3), (1.3, .52, .5), (2.3, .26, .6), (3.3, .04, .5), (4.2, -.10, 0)]; P = []
    for o, h, k in rows: P += [(lambda p: V(p.x, h * (.55 + .9 * n1(p.x, 0, p.z, .6, 21)) + (n1(p.x, 3, p.z, 1.4, 22) - .5) * k * .5 if h > 0 else h, p.z))(at(i / m * L[-1], o + (n1(i * .7, o, 0, 1, 23) - .5) * .5 * (o > .1))[0]) for i in range(m)]
    mesh_in(K, P, [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(len(rows) - 1) for i in range(m)], 'snow'); fin(K, 'ice_ship', dist=1.2, ground=-.06, angle=30)
GREY = lambda k: (lambda p: tuple(k * c for c in (1, .985, .96)))
def rock_snow(name, seed, parts, tris):
    K = N(seed); r = K.r
    for i, (x, z, a, b, c) in enumerate(parts): chunk(K, T(x, b * .62, z, r.uniform(-.15, .15), r.random() * 6, r.uniform(-.15, .15)), (a, b, c), seed + i * 3, 'rock', 11, 2 if a > .32 else 1, .12, r.uniform(.8, 1.05))
    snow_on(K, .085, .075, slope=.62, bare=.12, corner=.10, tris=tris, seed=seed, step=.10, wide=.14); fin(K, name, dist=.6, ground=0, angle=38)
@model
def rock_snow1(): rock_snow('rock_snow1', 56, ((0, 0, .72, .52, .56), (.78, .25, .34, .26, .30), (-.55, .50, .26, .18, .22), (.40, -.52, .22, .15, .20)), 330)
@model
def rock_snow2(): rock_snow('rock_snow2', 57, ((0, 0, .46, .78, .42), (.50, .15, .40, .34, .34), (-.46, .10, .30, .28, .32), (.1, .52, .24, .16, .2)), 330)
@model
def cairn():
    K = N(58); r = K.r
    for j, (R, n, y, q) in enumerate(((.66, 11, .13, .20), (.47, 9, .33, .18), (.31, 6, .52, .165), (.17, 4, .69, .15), (.03, 1, .84, .14))):
        for i in range(n): a = i / n * math.tau + j * .4 + r.uniform(-.1, .1); k = r.uniform(.8, 1.2); chunk(K, T(math.cos(a) * R, y + r.uniform(-.02, .03), math.sin(a) * R, r.uniform(-.25, .25), r.random() * 6, r.uniform(-.25, .25)), (q * k * 1.15, q * .66 * r.uniform(.85, 1.2), q * k), 580 + j * 20 + i, 'rock', 9, 1, .14, r.uniform(.72, 1.08))
    chunk(K, T(0, .3, 0), (.5, .42, .5), 600, 'rock', 6, 1, .1, .5); trunk(K, (.02, .4, 0), (-.06, 2.70, .05), .040, .028, 8, 5, bend=.008, ends=(0, 1), seed=7); bar(K, (-.34, 2.36, .055), (.28, 2.40, .055), .026, .10, 'oak', .72, 1); K.torus(.050, .010, 'rope', T(-.045, 2.38, .045, .1), 9, 5); K.torus(.050, .010, 'rope', T(-.045, 2.36, .045, -.2), 9, 5)
    snow_on(K, .065, .06, slope=.58, bare=.16, corner=.06, tris=480, seed=5, step=.09, wide=.09); fin(K, 'cairn', dist=.4, ground=0, angle=40)
@model
def grave():
    """Low heap of stones, 2.1 m long, with a plain board at the head (-z)."""
    K = N(59); r = K.r; pts = []
    for i in range(46):
        z = r.uniform(-.92, .92); x = r.uniform(-.40, .40) * math.sqrt(1 - (z / 1.02) ** 2); h = .23 * (1 - (x / .48) ** 2) * (1 - (z / 1.08) ** 4); q = r.uniform(.10, .16)
        if all((x - a) ** 2 + (z - b) ** 2 > .165 ** 2 for a, b in pts): pts.append((x, z)); chunk(K, T(x, max(.05, h), z, r.uniform(-.2, .2), r.random() * 6, r.uniform(-.2, .2)), (q * 1.2, q * .62, q), 700 + i, 'rock', 9, 1, .14, r.uniform(.72, 1.05))
    for i in range(20): a = i / 20 * math.tau + r.uniform(-.06, .06); q = r.uniform(.09, .14); chunk(K, T(math.cos(a) * .46, .05, math.sin(a) * 1.0, r.uniform(-.2, .2), r.random() * 6), (q * 1.2, q * .7, q), 760 + i, 'rock', 9, 1, .14, r.uniform(.7, 1.0))
    P = [(-.155, 0), (.155, 0), (.150, .78), (.105, .86), (.0, .90), (-.105, .86), (-.150, .78)]; K.poly(P, .036, 'greywood', T(0, .06, -1.02, -.05, 0, .02), .008, .95, 1)
    K.grid(lambda u, v: V((u - .5) * .8, .10 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 4), (v - .5) * 1.9), 6, 10, 'snow', (0, 1, 0)); snow_on(K, .055, .06, slope=.60, bare=.20, corner=.05, tris=620, seed=8, step=.09, wide=.09); fin(K, 'grave', dist=.4, ground=0, angle=40)
@model
def torch():
    """Burning stick, 62 cm; flame3 stands at 0, .56, 0."""
    K = N(60); trunk(K, (0, 0, 0), (.006, .50, 0), .017, .019, 8, 4, bend=.012, ends=(1, 0), seed=4); K.hue = rgb('#2c231c'); K.lathe([(.018, .40), (.030, .41), (.034, .45), (.031, .49), (.036, .53), (.030, .57), (.016, .59), (0, .592)], 10, 'dyed', None, .8, jitter=0); K.torus(.033, .0045, 'rope', T(0, .425, 0, .15), 10, 4, .5); K.torus(.034, .0045, 'rope', T(0, .505, 0, -.2), 10, 4, .35)
    for i in range(7): a = i * 2.4; chunk(K, T(math.cos(a) * .026, .46 + i * .02, math.sin(a) * .026), (.010, .013, .010), 800 + i, 'ember', 5, 1, .2)
    fin(K, 'torch', dist=.15, angle=50)
@model
def flame3():
    from nova_inside import fire
    fire('flame3', .30, .055, 10, .10, 5)
@model
def hat_fox():
    """Hat of white fox fur; origin = middle of the head at the band. The opening is 19 x 21 cm."""
    K = N(61); r = K.r; n = 22; a, b = .097, .112
    lv = [(.93, -.020), (1.0, -.030), (1.22, -.026), (1.34, .010), (1.34, .050), (1.20, .078), (1.08, .082), (1.06, .115), (.92, .150), (.62, .172), (.28, .182), (.0, .184)]; P = []
    for j, (k, y) in enumerate(lv): P += [V(math.sin(i / n * math.tau) * a * k * (1 + (.045 if 2 <= j <= 5 else .02) * r.uniform(-1, 1)), y + (.010 if 1 <= j <= 6 else .004) * r.uniform(-1, 1) - (.012 * math.cos(i / n * math.tau * 2) if j < 6 else 0), math.cos(i / n * math.tau) * b * k * (1 + (.045 if 2 <= j <= 5 else .02) * r.uniform(-1, 1))) for i in range(n)]
    K.round = True; K.raw(P, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(lv) - 1) for i in range(n)], 'pelt', 1, [(.52 + .46 * ((i % n) / n), .52 + .46 * j / 12) for j in range(len(lv)) for i in range(n)], None, True)
    for i in range(150):  # tufts that stand out
        j = r.choice((2, 3, 3, 4, 4, 5, 7, 8, 8, 9)); q = r.uniform(0, n); i0 = int(q) % n; p = P[j * n + i0].lerp(P[j * n + (i0 + 1) % n], q % 1); c = V(0, .05, 0); d = (p - c).normalized(); t = V(d.z, 0, -d.x).normalized(); d = (d + V(0, r.uniform(-.75, .1), 0) + t * r.uniform(-.6, .6)).normalized(); l = r.uniform(.016, .034); w = r.uniform(.006, .011); K.raw([p - t * w - d * .006, p + t * w - d * .006, p + d * l], [[0, 1, 2]], 'pelt', r.uniform(.95, 1.12), [(.60, .62), (.70, .62), (.65, .74)], None, True)
    K.round = False; K.lathe([(.090, -.018), (.088, .05), (.06, .10), (0, .12)][::-1], 14, 'leather', T(0, 0, 0, 0, 0, 0, (1, 1, 1.12)), .5); fin(K, 'hat_fox', dist=.05, angle=80)
# ---------- the open boat ----------
BL = 3.75
def bw(z): t = abs(z) / BL; return max(.035, 1.08 * (1 - t ** (2.5 if z > 0 else 2.9)) ** .72)
def sheer(z): t = z / BL; return .50 + (.40 * max(0, t) ** 2.1 + .30 * max(0, -t) ** 2.1)
def keel(z): t = abs(z) / BL; return -.36 + .30 * max(0, t - .55) ** 2 / .2
def sec(z, q):
    """Point on the hull: q = 0 at the keel, 1 at the gunwale."""
    b, y0, y1 = bw(z), keel(z), sheer(z); f = 1 - (abs(z) / BL) ** 3; e = lerp(1.0, .62, f); a = q * PI / 2; return b * math.sin(a) ** e, y0 + (y1 - y0) * (lerp(q, 1 - math.cos(a) ** .95, f * .85))
@model
def boat_open():
    """Open boat ("schuit") of 7.5 m. Origin on the water line in the middle, bow = +z."""
    K = N(62); r = K.r; nu = 18; S = 7; zz = [-BL + 2 * BL * (.5 - .5 * math.cos(i / nu * PI) * .55 + (i / nu - .5) * .45) for i in range(nu + 1)]; qs = [0, .17, .33, .48, .62, .75, .88, 1.0]
    zz = [-BL + 2 * BL * (i / nu + .055 * math.sin(i / nu * math.tau) * -1) for i in range(nu + 1)]
    for s in (1, -1):
        for k in range(S):  # planks that overlap like roof tiles
            P, U = [], []; o = r.random() * 3; v = r.choice((.62, .72, .80, .68)) * r.uniform(.92, 1.08); m = 'timber' if k < 2 else 'oak'
            for i, z in enumerate(zz):
                x0, y0 = sec(z, max(0, qs[k] - .025)); x1, y1 = sec(z, qs[k + 1]); xa, ya = sec(z, qs[k]); d = V(x1 - x0, y1 - y0, 0); nn = V(d.y, -d.x, 0).normalized(); P += [V(s * x1, y1, z), V(s * (x0 + nn.x * .021), y0 + nn.y * .021, z), V(s * xa, ya + .004, z)]; U += [(z / 2 + o, 0), (z / 2 + o, d.length / 2), (z / 2 + o, d.length / 2 + .02)]
            F = [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(nu) for j in (0, 1)]; K.raw(P, F if s > 0 else [f[::-1] for f in F], m, v * (1.2 if m == 'timber' else 1), U)
        P, U = [], []; o = r.random()
        for i, z in enumerate(zz):
            for j in range(6): x, y = sec(z, j / 5); P.append(V(s * max(0, x - .030), y + (.03 if j == 0 else 0), z)); U.append((z / 2 + o, j * .16))
        F = [[6 * i + j, 6 * i + j + 1, 6 * i + 7 + j, 6 * i + 6 + j] for i in range(nu) for j in range(5)]; K.raw(P, F if s > 0 else [f[::-1] for f in F], 'oak', .50, U)
        P = [V(s * (bw(z) + dx), sheer(z) + dy, z) for z in zz for dx, dy in ((.028, -.055), (.034, .012), (.020, .028), (-.050, .028), (-.052, -.040))]; n = 5; F = [[n * i + j, n * i + n + j, n * i + n + j + 1, n * i + j + 1] for i in range(nu) for j in range(4)]; K.raw(P, F if s > 0 else [f[::-1] for f in F], 'oak', .86, [(z / 2, j * .05) for z in zz for j in range(5)])
        for z in [-2.9 + i * .72 for i in range(9)]:  # ribs
            P = []
            for j in range(7): x, y = sec(z, .04 + j / 6 * .95); P += [V(s * max(.0, x - q), y + (.02 if j < 3 else 0) + (.015 if q > .04 else 0), z + w) for q, w in ((.026, .026), (.074, .022), (.074, -.022), (.026, -.026))]
            F = [[4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4] for j in range(6) for i in range(3)]; K.raw(P, F if s < 0 else [f[::-1] for f in F], 'oak', r.uniform(.6, .78))
    st = lambda z, y, dz: V(0, y, z + dz)
    K.tube([st(BL - .62, -.40, 0), st(BL - .16, -.20, .02), st(BL, .12, .05), st(BL, .55, .08), st(BL, 1.00, .10)], .040, 'oak', 6, .034, var=.72); K.tube([st(-BL + .60, -.40, 0), st(-BL + .12, -.20, -.02), st(-BL, .15, -.04), st(-BL, .50, -.06), st(-BL, .88, -.07)], .040, 'oak', 6, .034, var=.72); K.bx(.075, .10, 2 * BL - 1.1, 'timber', T(0, -.40, 0), .008, .9, 2, 4)
    K.box(1.05, .028, 5.2, 'oak', T(0, -.225, 0), .004, .60, cut=5)  # floor
    for z, w in ((2.05, .24), (1.02, .22), (-.12, .22), (-1.26, .22), (-2.42, .46)): b = bw(z) - .055; K.bx(2 * b, .040, w, 'oak', T(0, .215 + max(0, abs(z) - 1.5) * .06, z), .007, r.uniform(.74, .92), 0, 2, .002, ends=1)
    # rudder with tiller
    K.poly([(0, -.36), (.34, -.34), (.30, .05), (.13, .30), (.10, .86), (0, .86)], .045, 'oak', T(0, 0, -BL - .07, 0, PI / 2), .008, .66, 1); bar(K, (0, .84, -BL - .10), (0, .90, -BL + .95), .045, .045, 'oak', .82, 1)
    # mast, spritsail rolled round its spar, shrouds
    trunk(K, (0, -.2, 2.05), (0, 3.95, 1.93), .052, .034, 9, 5, 'oak', .002, .02, .95, (0, 1), 5); P = []; A, B = V(.02, .75, 1.86), V(.10, 3.75, 1.82); sp = V(.07, 0, -.05)
    trunk(K, (.12, .62, 1.80), (.16, 4.15, 1.70), .026, .019, 7, 3, 'oak', .004, .02, .85, (1, 1), 6); n = 12; m = 13; U = []
    for j in range(m):
        t = j / (m - 1); c = A.lerp(B, t); q = .085 * (.55 + .45 * math.sin(clamp(t, .02, .98) * PI) ** .5) * (1 - .30 * (abs(math.sin(t * PI * 4)) < .22))
        for i in range(n): a = i / n * math.tau; k = q * (1 + .20 * math.sin(a * 4 + t * 5) + .08 * math.sin(a * 7 - t * 11)); P.append(c + sp + V(math.cos(a) * k, 0, math.sin(a) * k * .9)); U.append((t * 1.5, i / n * .35))
    K.soft(K.raw, P, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m - 1) for i in range(n)] + [list(range(n)), [(m - 1) * n + i for i in range(n)][::-1]], 'sail', .85, U)
    for t in (.12, .37, .62, .87): c = A.lerp(B, t) + sp * .6; K.torus(.082, .009, 'rope', T(c.x, c.y, c.z, .1), 10, 4)
    for s in (1, -1): K.rod(V(0, 3.72, 1.94), V(s * (bw(1.35) - .01), sheer(1.35), 1.35), .009, 'rope', n=5)
    K.rod(V(0, 3.75, 1.95), V(0, sheer(BL) + .05, BL + .02), .009, 'rope', n=5)
    for i, (x, z0, y) in enumerate(((-.62, -2.2, .33), (-.70, -1.9, .345), (.64, -2.25, .33), (.73, -2.0, .345))):  # oars on the thwarts
        s = 1 if x > 0 else -1; K.rod(V(x, y, z0 + 1.0), V(x - s * .10, y + .015, z0 + 3.7), .021, 'oak', .017, 7, var=.95); K.poly([(-.030, 0), (.030, 0), (.075, .55), (.070, .92), (-.070, .92), (-.075, .55)], .020, 'oak', T(x, y, z0 + 1.02, -PI / 2 - .003, 0, 0), .004, .98, 2)
    # provisions under canvas, amidships and in the bow
    from home_kit import cask
    cask(K, T(-.16, .02, .45, PI / 2, 0, 0) @ T(0, 0, 0), .56, .20, .165, 11, 3, 'oak', .7, bung=False); cask(K, T(.27, .0, -.72, PI / 2, .1, 0), .52, .19, .16, 11, 3, 'oak', .75, bung=False); K.bx(.62, .32, .42, 'oak', T(-.12, -.04, -.72, 0, .08), .008, .7, 0, 1, ends=1)
    def tarp(u, v): x = (u - .5) * 1.25; z = 2.50 + v * .82; b = bw(z) - .05; x = clamp(x, -b, b); h = .52 + .16 * n1(u * 3, 0, v * 3, 1, 4) * 2 - .55 * abs(2 * u - 1) ** 3 * .8 + .03 * math.sin(u * 19 + v * 8); return V(x, h + .10 * v, z)
    K.sheet(tarp, 14, 7, 'sail', None, .01, .74, False)
    def tarp2(u, v): a = (u - .5) * 2; z = .12 + v * .72; h = .30 - .50 * abs(a) ** 2.6 + .025 * math.sin(v * 13 + a * 6) - .10 * (2 * v - 1) ** 4; return V(-.12 + a * .46, h, z)
    K.sheet(tarp2, 12, 7, 'sail', None, .01, .66, False); K.tube([tarp2(u / 8, .45) + V(0, .012, 0) for u in range(9)], .009, 'rope', 5); K.tube([tarp(u / 8, .5) + V(0, .014, 0) for u in range(9)], .009, 'rope', 5)
    snow_on(K, .03, .09, slope=.72, bare=.50, tris=300, seed=14, step=.07, box=(-1.1, 1.1, -3.9, 3.9), top=.95, keep=lambda x, y, z: 1 if y > .18 else 0); fin(K, 'boat_open', dist=.6, angle=44)

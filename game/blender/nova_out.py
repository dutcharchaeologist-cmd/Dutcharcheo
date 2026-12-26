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
    for i in range(6): z = -.78 + i * .31; q = r.uniform(.12, .165); L = r.uniform(1.2, 1.7); a = r.uniform(-.10, .10); c = r.uniform(-.2, .2); trunk(K, (c - L, q, z - a * L), (c + L, q * .95, z + a * L), q, q * .82, 8, 3, bend=.012, ends=(r.choice((1, 3)), r.choice((1, 2))), seed=50 + i)
    for i in range(4): z = -.56 + i * .36; q = r.uniform(.10, .14); L = r.uniform(1.0, 1.6); a = r.uniform(-.2, .2); c = r.uniform(-.25, .25); trunk(K, (c - L, .37 + q * .3, z - a * L), (c + L, .36 + q * .3, z + a * L), q, q * .85, 8, 3, bend=.015, ends=(r.choice((1, 2)), 1), seed=60 + i)
    for i in range(2): z = -.22 + i * .34; q = r.uniform(.09, .12); trunk(K, (-1.3 + i * .3, .60, z + .22), (1.1 + i * .2, .61, z - .16), q, q * .8, 8, 3, bend=.02, ends=(1, 3), seed=70 + i)
    bar(K, (-1.2, .06, 1.02), (.9, .74, .42), .19, .036, 'oldwood', .7, 3, .006, .004); bar(K, (.25, .05, 1.12), (1.75, .52, .30), .17, .034, 'oldwood', 1, 3, .006, .004); trunk(K, (-1.72, .05, .62), (-.7, .95, -.1), .06, .045, 7, 3, ends=(1, 2), seed=81)
    snow_on(K, .10, .085, slope=.50, bare=.16, tris=660, seed=9, step=.13, wide=.13, corner=.07); fin(K, 'drift_pile', dist=.6, ground=0, angle=50)
@model
def hand_sled():
    """Hauling sledge, 2 m, front = +z, with its rope lying in front."""
    K = N(44); r = K.r
    for s in (1, -1):
        x = s * .30; top = [(-1.0, .19), (-.6, .205), (.35, .205), (.66, .215), (.84, .27), (.95, .37), (1.0, .47)]; low = [(1.045, .44), (.985, .29), (.86, .13), (.66, .030), (.35, .0), (-.9, .0), (-1.0, .03)]; K.poly(top + low, .052, 'oldwood', T(x, 0, 0, 0, -PI / 2) @ T(0, 0, 0), .007, .72, 2); K.tube([V(x, .0, -.98), V(x, -.002, .35), V(x, .022, .66), V(x, .12, .865), V(x, .28, .995), V(x, .43, 1.053)], .009, 'iron', 4, sq=2.2, var=.9)
    for z in (-.84, -.32, .22, .66): K.bx(.78, .058, .085, 'greywood', T(0, .232, z, 0, r.uniform(-.02, .02)), .008, r.uniform(.85, 1.05), 0, 2, .003, ends=1); [K.torus(.052, .010, 'rope', T(s * .30, .222, z, 0, 0, 0) @ T(0, 0, 0, PI / 2, 0), 7, 3) for s in (1, -1)]
    trunk(K, (-.36, .445, .985), (.36, .445, .985), .026, .024, 7, 2, ends=(1, 1), seed=90, bend=0)
    for i in range(5): K.bx(.112, .022, 1.86, ('oldwood', 'greywood', 'oldwood', 'oldwood', 'oldwood')[i], T(-.27 + i * .135, .274, -.10 + r.uniform(-.03, .03), 0, r.uniform(-.012, .012)), .005, (.80, .98, .70, 1.05, .86)[i], 2, 2, .002, ends=1)
    K.tube([V(-.30, .46, 1.0), V(-.30, .30, 1.09), V(-.27, .06, 1.24), V(-.22, .016, 1.5), V(-.10, .014, 1.86), V(.05, .014, 2.02), V(.20, .014, 1.88), V(.25, .014, 1.55), V(.28, .06, 1.24), V(.30, .30, 1.09), V(.30, .46, 1.0)], .013, 'rope', 7, caps=False)
    [K.torus(.034, .012, 'rope', T(s * .30, .445, .985, 0, 0, PI / 2), 9, 5) for s in (1, -1)]
    snow_on(K, .022, .05, slope=.7, bare=.50, tris=260, seed=5, step=.04, box=(-.4, .4, -1.02, .8)); fin(K, 'hand_sled', dist=.3, ground=0, angle=44)
@model
def sled_load():
    """Load of driftwood for hand_sled, same origin."""
    K = N(45); r = K.r
    for i, (x, y, q, L, z) in enumerate(((-.22, .375, .088, .95, -.14), (-.03, .370, .084, 1.05, -.06), (.17, .380, .094, .90, -.20), (-.13, .520, .078, 1.0, -.10), (.07, .525, .082, .86, -.02), (-.02, .655, .066, .92, -.16), (.29, .345, .055, .70, 0))): a = r.uniform(-.03, .03); trunk(K, (x - a, y, z - L), (x + a, y, z + L), q, q * r.uniform(.8, .95), 9, 3, bend=.012, ends=(1, r.choice((1, 2, 3))), seed=100 + i)
    for z in (-.55, .38): K.tube([V(-.37, .26, z), V(-.335, .40, z + .01), V(-.225, .56, z), V(-.09, .715, z), V(.05, .72, z), V(.17, .58, z - .01), V(.30, .43, z), V(.36, .33, z), V(.355, .26, z)], .012, 'rope', 5, caps=False)
    snow_on(K, .045, .05, slope=.58, bare=.24, tris=420, seed=4, step=.09, wide=.08, corner=.04, skip=('rope',)); fin(K, 'sled_load', dist=.3, ground=.26, angle=50)
DEEP = lambda y0, y1, k=1.0: (lambda p: tuple(lerp(a, b, ss((p.y - y0) / (y1 - y0))) * k for a, b in zip((.62, .82, .87), (1.0, 1.0, 1.0))))
def ridge(name, seed, W, D, Hh, up):
    """Pressure ridge: slabs pushed over and under each other, some on end, rubble and blown snow in between."""
    K = N(seed); r = K.r; n = 17
    for i in range(n):
        x = lerp(-W / 2 + .7, W / 2 - .7, (i * 7 % n + .5) / n) + r.uniform(-.25, .25); env = math.sin(clamp((x + W / 2) / W, .04, .96) * PI) ** .6; w, d = r.uniform(1.3, 2.5), r.uniform(1.2, 2.2) * (.6 + .5 * env); th = r.uniform(.20, .46); end = i in up; sg = r.choice((-1, 1)); tilt = sg * (r.uniform(1.02, 1.36) if end else r.uniform(.35, .95)); d = Hh * r.uniform(.86, 1.12) if end else d; z = r.uniform(-.5, .5) * D * (.25 if end else .5) * (1 - .3 * env); y = d * .47 * math.sin(abs(tilt)) - .02 if end else r.uniform(.12, .48) * Hh * env * (1.05 - abs(z) / D); shard(K, T(x, y + .05, z, tilt, r.uniform(-.8, .8), r.uniform(-.38, .38)), w, d, th, seed * 100 + i, r.randint(5, 8), 1.0, r.uniform(.94, 1.06), 1, 3 if end else 2, abs(tilt) > .5)
    for i in range(12): x, z = r.uniform(-W / 2 + .1, W / 2 - .1), r.choice((-1, 1)) * r.uniform(.24, .48) * D; q = r.uniform(.16, .38); shard(K, T(x, q * .75, z, r.uniform(-.6, .6), r.random() * 6, r.uniform(-.5, .5)), q * 2.5, q * 2.0, q * .9, seed * 100 + 50 + i, r.randint(5, 6), 1, r.uniform(.95, 1.06), 1, 1, False)
    P = []; nx, nz = 14, 6  # snow blown against the foot
    for j in range(nz + 1):
        for i in range(nx + 1): u, v = i / nx * 2 - 1, j / nz * 2 - 1; e = max(0, 1 - (abs(u) ** 2.4 + abs(v) ** 2.2)); x, z = u * W * .53, v * D * .56; P.append(V(x + (n1(x, 0, z, 1.1, seed) - .5) * .5, -.05 + (Hh * .30 * e ** .7) * (.4 + 1.2 * n1(x, 1, z, .8, seed + 2)), z + (n1(x, 2, z, 1.1, seed) - .5) * .4))
    mesh_in(K, P, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i][::-1] for j in range(nz) for i in range(nx)], 'snow')
    snow_on(K, .10, .17, slope=.60, bare=.16, tris=340, seed=seed, step=.22, wide=.2, corner=.12, keep=lambda x, y, z: 1 if y > .22 else 0); fin(K, name, dist=1.0, ground=-.05, angle=30)
@model
def ice_ridge1(): ridge('ice_ridge1', 46, 7.0, 3.0, 2.3, (1, 4, 7, 9, 12, 15))
@model
def ice_ridge2(): ridge('ice_ridge2', 47, 7.0, 3.0, 2.2, (2, 4, 6, 11, 13))
def floe(name, seed, w, d, th, n, bits=0):
    """Drifting floe: surface at y = .30, raised rim of snow, breaks blue-green, under water a pale foot that runs on a little."""
    K = N(seed); r = K.r; E = rim(n, w, d, r, seed, 7 + (w > 6) * 2); m = min(w, d) / 2; Y = .30; e = lambda x: 1 - x / m
    top = [(0.0, .0, 0), (.40, .0, .02), (e(.62), .0, .02), (e(.30), .045, .03), (e(.10), .062, .03), (e(.025), .030, .02)]; P, C = [], []
    for j, (k, h, a) in enumerate(top):
        for p in E: q = p * k; P.append(V(q.x, Y + h * (.5 + 1.0 * n1(p.x * 1.7, j * .3, p.z * 1.7, 1, seed + 5)) + (n1(q.x, 0, q.z, .7, seed + 3) - .5) * a * 2, q.z)); b = ss((n1(q.x, 7, q.z, .55, seed + 9) - .56) * 7) * (.5 if j > 3 else 1); C.append((1 - .24 * b, 1 - .12 * b, 1 - .04 * b))
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(top) - 1) for i in range(n)]; K.round = True; K.tone = C; K.raw(P, F, 'snow', .98, [(p.x / 2, p.z / 2) for p in P]); K.round = False; edge = P[-n:]
    lv = [(e(.025), .0, (1, 1, 1)), (1.0, -.07, (.93, .98, .99)), (e(-.02), -.25, (.72, .89, .92)), (e(.05), -.33, (.60, .81, .86)), (e(-.16), -.45, (.74, .92, .94)), (e(.55), -th, (.34, .58, .66))]; Q, C = [], []
    for j, (k, y, c) in enumerate(lv):
        for i, p in enumerate(E): g = r.uniform(.92, 1.06); s = r.uniform(-.055, .055) if 0 < j < 5 else 0; l = max(.1, p.length); Q.append(edge[i].copy() if j == 0 else V(p.x * (k + s / l), Y + y * r.uniform(.85, 1.15), p.z * (k + s / l))); C.append(tuple(x * g for x in c))
    K.tone = C; K.raw(Q, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(lv) - 1) for i in range(n)], 'ice')
    for i in range(bits): a = r.random() * 6.28; q = r.uniform(.40, .74); x, z = math.cos(a) * w / 2 * q, math.sin(a) * d / 2 * q; s = r.uniform(.5, .95); shard(K, T(x, Y + .16 * s, z, r.choice((-1, 1)) * r.uniform(.25, .6), r.random() * 6, r.uniform(-.4, .4)), s * 1.6, s * 1.2, s * .34, seed * 10 + i, 7, rows=2)
    if bits: snow_on(K, .05, .13, slope=.72, bare=.1, corner=.12, tris=60 * bits, seed=seed, step=.10, wide=.16, box=(-w * .4, w * .4, -d * .4, d * .4), keep=lambda x, y, z: 1 if y > Y + .10 else 0)
    fin(K, name, dist=.7, angle=32)
@model
def floe1(): floe('floe1', 48, 3.2, 2.9, .60, 24)
@model
def floe2(): floe('floe2', 49, 5.4, 4.4, .75, 30)
@model
def floe3(): floe('floe3', 51, 8.2, 6.6, .90, 36, 3)
@model
def floe4(): floe('floe4', 53, 13.0, 9.6, 1.10, 41, 5)
@model
def berg():
    """Small iceberg, 14 x 10 x 7 m, water line at y = 0."""
    K = N(54)
    for x, y, z, a, b, c, rx, ry, rz, s, t in ((-1.6, 1.6, .3, 4.9, 6.6, 4.0, .08, .3, -.20, 7, 860), (3.5, .3, -.5, 4.1, 4.2, 4.1, -.12, .8, .22, 12, 540), (-4.9, -.3, -.4, 2.5, 2.4, 3.2, .16, 1.9, .10, 8, 230), (1.4, -1.2, 1.9, 6.1, 1.6, 3.9, .04, .1, .04, 11, 330)):
        M = T(x, y, z, rx, ry, rz); R = random.Random(s); b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=5, radius=1); A = np.array([tuple(v.co) for v in b_.verts]); n1_, n2_, n3_ = noise3(A + s, 1.3, s), noise3(A + s, 3.4, s + 1), noise3(A * np.array([1, .35, 1]) + s, 5.0, s + 2); pl = [(V(R.gauss(0, 1), R.gauss(.15, .8), R.gauss(0, 1)).normalized(), R.uniform(.50, .84)) for _ in range(9)]; P = []
        for v, q, w, u in zip(b_.verts, n1_, n2_, n3_):
            p = v.co * (1 + (q - .5) * .34)
            for n, d in pl:
                e_ = p.dot(n) - d
                if e_ > 0: p -= n * e_ * .96
            p = p * (1 + (w - .5) * .085 + (u - .5) * .075); P.append(M @ V(p.x * a, p.y * b, p.z * c))
        F = [[v.index for v in f.verts] for f in b_.faces]; b_.free(); F = [f for f in F if max(P[i].y for i in f) > -2.6]
        def tone(p): h = ss((p.y - .1) / 2.4); w = ss((p.y + 1.3) / 1.2); g = .94 + .12 * n1(p.x, p.y * 2.2, p.z, .9, 31); return tuple(g * lerp(lerp(a0, a1, w), a2, h) for a0, a1, a2 in zip((.40, .64, .71), (.68, .86, .90), (.93, .98, 1.0)))
        mesh_in(K, P, F, 'ice', t, 1, 2.0, tone)
        f0 = len(K.f) - 1
    sn = K.mat('snow')  # above the waves the ice is white and dull like old snow, only the worn foot is clear
    for k, f in enumerate(K.f):
        c = sum((K.v[i] for i in f), V(0, 0, 0)) / len(f); n = (K.v[f[1]] - K.v[f[0]]).cross(K.v[f[2]] - K.v[f[0]]).normalized(); w = c.y > .75 + 1.3 * (n1(c.x, 0, c.z, .35, 41) - .5) + (1.4 if n1(c.x, c.y * .6, c.z, .28, 43) > .63 else 0); q = .135 if w else .10
        if w: K.m[k] = sn
        K.uv[k] = [((K.v[i].x * q + K.v[i].z * .35 * q) if abs(n.x) < .75 else K.v[i].z * q, (.95 if w else .60) + K.v[i].y * q + K.v[i].z * .3 * q * (abs(n.x) < .75)) for i in f]
    K.sf = [False] * len(K.sf)
    snow_on(K, .34, .42, slope=.70, bare=.06, tris=400, seed=12, step=.42, wide=.5, corner=.3, keep=lambda x, y, z: 1 if y > .3 else 0, ragged=.08); fin(K, 'berg', dist=3.0, angle=33)
def hull26(z):
    """Half width of the hole for the ship: 26 m long, bow at +z."""
    t = z / 13.0; return 3.75 * (1 - max(0, t) ** 3.2) ** .75 * (1 - .42 * max(0, -t) ** 3) if abs(t) < 1 else 0
@model
def ice_ship():
    """Slabs pushed up round a ship of 26 m; the hole follows hull26, bow = +z, y = 0 is the level of the ice."""
    K = N(55); r = K.r; zs = [i / 60 * 26.8 - 13.4 for i in range(61)]; side = [(hull26(z * .97) + .15, z) for z in zs if abs(z) < 12.6]; loop = [(x, z) for x, z in side] + [(-x, z) for x, z in side[::-1]]; L = [0]
    for i in range(len(loop)): L.append(L[-1] + math.dist(loop[i], loop[(i + 1) % len(loop)]))
    def at(s, out):
        s %= L[-1]; i = max(j for j in range(len(loop)) if L[j] <= s); a, b = loop[i], loop[(i + 1) % len(loop)]; t = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); d = V(b[0] - a[0], 0, b[1] - a[1]).normalized(); nn = V(d.z, 0, -d.x); return V(lerp(a[0], b[0], t), 0, lerp(a[1], b[1], t)) + nn * out, math.atan2(nn.x, nn.z)
    n = 31; high = lambda s: .72 + .56 * n1(s * .10, 0, 0, 1.6, 77)
    for i in range(n):  # slabs pushed up against the hull, one over the other
        s = (i + r.uniform(.25, .75)) / n * L[-1]; w = r.uniform(1.9, 3.3); h = r.uniform(2.1, 3.3) * high(s); tilt = r.uniform(.62, 1.12); p, a = at(s, h * .5 * math.cos(tilt) + r.uniform(.05, .22)); shard(K, T(p.x, h * .5 * math.sin(tilt) - r.uniform(-.05, .30), p.z, 0, a) @ T(0, 0, 0, tilt, 0, 0) @ T(0, 0, 0, 0, r.uniform(-.4, .4), r.uniform(-.16, .16)), w, h, r.uniform(.24, .52), 5500 + i, r.randint(5, 6), 1, r.uniform(.95, 1.05), 1, 2, False)
    for i in range(26):  # second row, broken and lying across the first
        s = (i + r.random()) / 26 * L[-1]; k = high(s); o = r.uniform(1.1, 2.6); p, a = at(s, o); w = r.uniform(1.2, 2.6); shard(K, T(p.x, max(.18, (1.05 - .34 * o) * k + r.uniform(-.1, .35)), p.z, 0, a + r.uniform(-.6, .6)) @ T(0, 0, 0, r.uniform(-.25, .75), 0, r.uniform(-.45, .45)), w, w * r.uniform(.6, .95), r.uniform(.22, .46), 5600 + i, r.randint(5, 6), 1, r.uniform(.95, 1.06), 1, 2, False)
    for i in range(16): p, a = at(r.uniform(0, L[-1]), r.uniform(1.6, 3.4)); q = r.uniform(.22, .46); shard(K, T(p.x, q * .8 + .08, p.z, r.uniform(-.6, .6), r.random() * 6, r.uniform(-.5, .5)), q * 2.5, q * 2.0, q * .95, 5700 + i, r.randint(5, 6), 1, r.uniform(.95, 1.06), 1, 1, False)
    m = 50; rows = [(.05, .42, 0), (.8, .52, .5), (1.9, .30, .7), (3.0, .12, .5), (4.0, -.10, 0)]; P = []
    for o, h, k in rows: P += [(lambda p: V(p.x, h * (.3 + 1.4 * n1(p.x, 0, p.z, .6, 21)) + (n1(p.x, 3, p.z, 1.4, 22) - .5) * k * .5 if h > 0 else h, p.z))(at(i / m * L[-1], o + (n1(i * .7, o, 0, 1, 23) - .5) * .9 * (o > .1))[0]) for i in range(m)]
    mesh_in(K, P, [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(len(rows) - 1) for i in range(m)], 'snow'); fin(K, 'ice_ship', dist=1.2, ground=-.06, angle=30)
GREY = lambda k: (lambda p: tuple(k * c for c in (1, .985, .96)))
def rock_snow(name, seed, parts, tris):
    K = N(seed); r = K.r
    for i, (x, z, a, b, c) in enumerate(parts): chunk(K, T(x, b * .62, z, r.uniform(-.15, .15), r.random() * 6, r.uniform(-.15, .15)), (a, b, c), seed + i * 3, 'rock', 11, 3 if a > .32 else 2, .16, r.uniform(.8, 1.05), low=-.6)
    snow_on(K, .085, .075, slope=.62, bare=.12, corner=.10, tris=tris, seed=seed, step=.10, wide=.14); fin(K, name, dist=.6, ground=0, angle=62)
@model
def rock_snow1(): rock_snow('rock_snow1', 56, ((0, 0, .72, .52, .56), (.78, .25, .34, .26, .30), (-.55, .50, .26, .18, .22), (.40, -.52, .22, .15, .20)), 330)
@model
def rock_snow2(): rock_snow('rock_snow2', 57, ((0, 0, .46, .78, .42), (.50, .15, .40, .34, .34), (-.46, .10, .30, .28, .32), (.1, .52, .24, .16, .2)), 330)
@model
def cairn():
    """Heap of stones round a pole of 2.7 m with a rag tied to it."""
    K = N(58); r = K.r
    for j, (R, n, y, q) in enumerate(((.66, 10, .14, .22), (.46, 8, .35, .20), (.29, 5, .55, .185), (.12, 3, .74, .165))):
        for i in range(n): a = i / n * math.tau + j * .4 + r.uniform(-.1, .1); k = r.uniform(.8, 1.2); chunk(K, T(math.cos(a) * R, y + r.uniform(-.02, .03), math.sin(a) * R, r.uniform(-.25, .25), r.random() * 6, r.uniform(-.25, .25)), (q * k * 1.15, q * .66 * r.uniform(.85, 1.2), q * k), 580 + j * 20 + i, 'rock', 9, 2, .16, r.uniform(.72, 1.1), low=-.08)
    chunk(K, T(0, .3, 0), (.5, .42, .5), 600, 'rock', 6, 2, .1, .5, low=0); trunk(K, (.02, .4, 0), (-.06, 2.70, .05), .040, .028, 8, 4, bend=.010, ends=(0, 1), seed=7)
    for i in range(3): K.torus(.044, .009, 'rope', T(-.045, 2.44 + i * .017, .044, .06 * i), 9, 4)
    K.sheet(lambda u, v: V(-.045 + .035 + u * .46 + .02 * math.sin(v * 5), 2.50 - v * .13 * (1 - .35 * u) - .16 * u ** 1.6 + .02 * math.sin(u * 9), .046 + .05 * math.sin(u * 7.5 + v) * u), 9, 2, 'canvas', None, .004, .62, True)
    snow_on(K, .065, .06, slope=.58, bare=.14, corner=.06, tris=370, seed=5, step=.09, wide=.09); fin(K, 'cairn', dist=.4, ground=0, angle=62)
@model
def grave():
    """Low heap of stones, 2.1 m long, with a plain board at the head (-z)."""
    K = N(59); r = K.r; pts = []
    for i in range(60):
        z = r.uniform(-.92, .92); x = r.uniform(-.38, .38) * math.sqrt(1 - (z / 1.02) ** 2); h = .23 * (1 - (x / .48) ** 2) * (1 - (z / 1.08) ** 4); q = r.uniform(.12, .175)
        if all((x - a) ** 2 + (z - b) ** 2 > .20 ** 2 for a, b in pts): pts.append((x, z)); chunk(K, T(x, max(.05, h), z, r.uniform(-.2, .2), r.random() * 6, r.uniform(-.2, .2)), (q * 1.2, q * .60, q), 700 + i, 'rock', 9, 2, .16, r.uniform(.72, 1.08), low=.05)
    for i in range(16): a = i / 16 * math.tau + r.uniform(-.06, .06); q = r.uniform(.11, .16); chunk(K, T(math.cos(a) * .46, .05, math.sin(a) * 1.0, r.uniform(-.2, .2), r.random() * 6), (q * 1.2, q * .7, q), 760 + i, 'rock', 9, 2, .16, r.uniform(.7, 1.02), low=.0)
    K.poly([(-.155, 0), (.155, 0), (.150, .78), (.105, .86), (.0, .90), (-.105, .86), (-.150, .78)], .036, 'greywood', T(0, .06, -1.02, -.05, 0, .02), .008, .95, 1)
    K.grid(lambda u, v: V((u - .5) * .8, .10 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 4), (v - .5) * 1.9), 4, 6, 'snow', (0, 1, 0)); snow_on(K, .055, .065, slope=.60, bare=.16, corner=.05, tris=390, seed=8, step=.09, wide=.09); fin(K, 'grave', dist=.4, ground=0, angle=62)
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
    """Hat of white fox fur with a thick turned-up edge; origin = middle of the head at the band. The opening is 19 x 22 cm."""
    K = N(61); r = K.r; n = 24; a, b = .097, .112
    lv = [(.93, -.012), (1.03, -.034), (1.26, -.036), (1.44, -.012), (1.49, .022), (1.40, .056), (1.20, .073), (1.06, .070), (1.08, .100), (1.02, .134), (.82, .164), (.50, .183), (.0, .190)]; P = []
    for j, (k, y) in enumerate(lv): f = .05 if 2 <= j <= 5 else .025; P += [V(math.sin(i / n * math.tau) * a * k * (1 + f * r.uniform(-1, 1)), y + (.008 if 1 <= j <= 6 else .004) * r.uniform(-1, 1) - (.010 * math.cos(i / n * math.tau * 2) if j < 7 else 0), math.cos(i / n * math.tau) * b * k * (1 + f * r.uniform(-1, 1))) for i in range(n)]
    K.round = True; K.raw(P, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(lv) - 1) for i in range(n)], 'nova', 1, [(.52 + .46 * abs(2 * i / n - 1), .52 + .46 * (1 - j / 12)) for j in range(len(lv)) for i in range(n)], None, True)
    for q in range(176):  # locks of hair, lying one over the other like tiles, all combed down and a little sideways
        j = r.choice((1, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6, 8, 8, 9, 9, 10)); u = r.uniform(0, n); i0 = int(u) % n; i1 = (i0 + 1) % n; t = r.random(); A, B_, C, D_ = P[j * n + i0], P[j * n + i1], P[(j + 1) * n + i0], P[(j + 1) * n + i1]; p = A.lerp(B_, u % 1).lerp(C.lerp(D_, u % 1), t); side = (B_ - A).normalized(); dn = (A.lerp(B_, u % 1) - C.lerp(D_, u % 1)).normalized(); nn = side.cross(dn).normalized(); nn = nn if nn.dot(p - V(0, .06, 0)) > 0 else -nn
        d = (dn + side * r.uniform(-.55, .55) + nn * r.uniform(.12, .42)).normalized(); l = r.uniform(.022, .042); w = r.uniform(.0062, .0105); g = r.uniform(.90, 1.10); x0 = r.uniform(.56, .90); e = p + d * l * .55 + nn * .003; f = [[0, 1, 3, 2], [2, 3, 4]]; Q = [p - side * w, p + side * w, e - side * w * .9, e + side * w * .9, p + d * l - nn * l * .15]; ok = (Q[1] - Q[0]).cross(Q[3] - Q[0]).dot(nn) > 0; K.raw(Q, f if ok else [h[::-1] for h in f], 'nova', g, [(x0, .56), (x0 + .05, .56), (x0, .68), (x0 + .05, .68), (x0 + .025, .82)], None, True)
    K.round = False; K.lathe([(.090, -.012), (.088, .05), (.06, .10), (0, .12)][::-1], 12, 'leather', T(0, 0, 0, 0, 0, 0, (1, 1, 1.14)), .5); fin(K, 'hat_fox', dist=.05, angle=80, floor=.45)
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
    K = N(62); r = K.r; nu = 14; S = 7; qs = [0, .17, .33, .48, .62, .75, .88, 1.0]; zz = [-BL + 2 * BL * (i / nu - .055 * math.sin(i / nu * math.tau)) for i in range(nu + 1)]
    for s in (1, -1):
        for k in range(S):  # planks that overlap like roof tiles
            P, U = [], []; o = r.random() * 3; v = r.choice((.78, .92, .86, .70)) * r.uniform(.92, 1.08); m = 'oldwood'
            for i, z in enumerate(zz):
                x0, y0 = sec(z, max(0, qs[k] - .025)); x1, y1 = sec(z, qs[k + 1]); xa, ya = sec(z, qs[k]); d = V(x1 - x0, y1 - y0, 0); nn = V(d.y, -d.x, 0).normalized(); P += [V(s * x1, y1, z), V(s * (x0 + nn.x * .021), y0 + nn.y * .021, z), V(s * xa, ya + .004, z)]; U += [(z / 2 + o, 0), (z / 2 + o, d.length / 2), (z / 2 + o, d.length / 2 + .02)]
            F = [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(nu) for j in (0, 1)]; K.raw(P, F if s > 0 else [f[::-1] for f in F], m, v * (.62 if k < 2 else 1), U)
        P, U = [], []; o = r.random()
        for i, z in enumerate(zz):
            for j in range(5): x, y = sec(z, j / 4); P.append(V(s * max(0, x - .034), y + (.03 if j == 0 else 0), z)); U.append((z / 2 + o, j * .2))
        F = [[5 * i + j, 5 * i + j + 1, 5 * i + 6 + j, 5 * i + 5 + j] for i in range(nu) for j in range(4)]; K.raw(P, F if s < 0 else [f[::-1] for f in F], 'oldwood', .82, U)
        P = [V(s * (bw(z) + dx), sheer(z) + dy, z) for z in zz for dx, dy in ((.028, -.055), (.034, .012), (.020, .028), (-.050, .028), (-.052, -.040))]; n = 5; F = [[n * i + j, n * i + n + j, n * i + n + j + 1, n * i + j + 1] for i in range(nu) for j in range(4)]; K.raw(P, F if s > 0 else [f[::-1] for f in F], 'oldwood', 1.02, [(z / 2, j * .05) for z in zz for j in range(5)])
        for z in [-2.9 + i * .82 for i in range(8)]:  # ribs
            P = []
            for j in range(6): x, y = sec(z, .04 + j / 5 * .94); P += [V(s * max(.0, x - q), y + (.02 if j < 3 else 0) + (.015 if q > .04 else 0), z + w) for q, w in ((.026, .026), (.074, .022), (.074, -.022), (.026, -.026))]
            F = [[4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4] for j in range(5) for i in range(3)]; K.soft(K.raw, P, F if s < 0 else [f[::-1] for f in F], 'oldwood', r.uniform(.85, 1.02))
    for s, top in ((1, 1.02), (-1, .90)):  # stem and stern post grow out of the keel
        P = [V(0, keel(z) - .030, s * z) for z in (0, 1.6, 2.6, 3.1, 3.45, 3.68)] + [V(0, y, s * (BL + dz)) for y, dz in ((.04, .025), (.25, .035), (.55, .055), (top, .080))]; K.tube(P, .046, 'oldwood', 4, .040, var=.80, sq=1.0)
    K.box(1.05, .028, 5.2, 'oldwood', T(0, -.225, 0), .004, .80, cut=3)  # floor
    for z, w in ((2.05, .24), (1.02, .22), (-.12, .22), (-1.26, .22), (-2.42, .46)): b = bw(z) - .055; K.bx(2 * b, .040, w, 'oldwood', T(0, .215 + max(0, abs(z) - 1.5) * .06, z), .007, r.uniform(.95, 1.12), 0, 1, ends=1)
    K.poly([(0, -.28), (.34, -.26), (.30, .08), (.13, .32), (.10, .88), (0, .88)], .045, 'oldwood', T(0, 0, -BL - .10, 0, PI / 2), .008, .80, 1); bar(K, (0, .86, -BL - .13), (0, .92, -BL + .95), .045, .045, 'oldwood', 1.0, 1)  # rudder with tiller
    trunk(K, (0, -.2, 2.05), (0, 3.95, 1.93), .052, .034, 9, 4, 'oldwood', .002, .02, 1.15, (0, 1), 5); P = []; A, B = V(.09, .75, 1.81), V(.17, 3.75, 1.77); trunk(K, (.12, .55, 1.80), (.16, 4.25, 1.70), .026, .019, 6, 2, 'oldwood', .004, .02, 1.05, (1, 1), 6); n = 11; m = 13; U = []
    for j in range(m):  # sail rolled round its spar
        t = j / (m - 1); c = A.lerp(B, t); q = .092 * (.50 + .50 * math.sin(clamp(t, .02, .98) * PI) ** .5) * (.70 if j in (2, 5, 8, 11) else 1 + .10 * math.sin(j * 2.1))
        for i in range(n): a = i / n * math.tau; k = q * (1 + .20 * math.sin(a * 4 + t * 5) + .08 * math.sin(a * 7 - t * 11)); P.append(c + V(math.cos(a) * k, 0, math.sin(a) * k * .9)); U.append((t * 1.5, i / n * .35))
    K.soft(K.raw, P, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m - 1) for i in range(n)] + [list(range(n)), [(m - 1) * n + i for i in range(n)][::-1]], 'canvas', .80, U)
    for j in (2, 5, 8, 11): c = A.lerp(B, j / (m - 1)); K.torus(.067, .013, 'rope', T(c.x, c.y, c.z, .1), 8, 4)
    for s in (1, -1): K.rod(V(0, 3.72, 1.94), V(s * (bw(1.35) - .01), sheer(1.35), 1.35), .009, 'rope', n=5)
    K.rod(V(0, 3.75, 1.95), V(0, sheer(BL) + .05, BL + .04), .009, 'rope', n=5)
    for i, (x, z0, y) in enumerate(((-.79, -2.2, .285), (-.87, -1.9, .30), (.80, -2.25, .285), (.88, -2.0, .30))):  # oars on the thwarts
        s = 1 if x > 0 else -1; K.rod(V(x, y, z0 + 1.0), V(x - s * .10, y + .015, z0 + 3.7), .021, 'greywood', .017, 6, var=1.0); K.poly([(-.030, 0), (.030, 0), (.075, .55), (.070, .92), (-.070, .92), (-.075, .55)], .020, 'greywood', T(x, y, z0 + 1.02, -PI / 2 - .003, 0, 0), 0, 1.05, 2)
    staves(K, T(.27, .0, -.72, PI / 2, .1, 0), .52, .19, .16, 11, 2, 'oldwood', 1.0, (-.40, -.2, .2, .40), inside=False); [K.lathe([(.14, 0), (0, 0)] if e > 0 else [(0, 0), (.14, 0)], 11, 'oldwood', T(.27, .0, -.72, PI / 2, .1, 0) @ T(0, e * .24, 0), .8) for e in (1, -1)]; K.bx(.62, .32, .42, 'plank', T(-.12, -.04, -.72, 0, .08), .008, .9, 0, 1, ends=1)  # provisions
    def tarp(u, v):  # canvas lashed over the bow
        a = 1 - 2 * u; z = lerp(2.42, 3.50, v); b = bw(z) + .036; k = abs(a); return V(clamp(a * 1.10, -1, 1) * b, sheer(z) + .035 + .15 * (1 - a * a) * (.55 + .6 * n1(u * 3, 0, v * 3, 1, 4)) - (max(0, k - .90) * 1.6) + .012 * math.sin(v * 17 + a * 9) - .10 * (v < .01) * (1 - k), z)
    K.sheet(tarp, 12, 5, 'canvas', None, .01, .72, False); K.tube([tarp(u / 8, .30) + V(0, .012, 0) for u in range(9)], .009, 'rope', 4); K.tube([tarp(u / 8, .75) + V(0, .012, 0) for u in range(9)], .009, 'rope', 4)
    def tarp2(u, v): a = 1 - 2 * u; z = .10 + v * .76; return V(-.12 + a * .48, .31 - .50 * abs(a) ** 2.6 + .025 * math.sin(v * 13 + a * 6) - .12 * (2 * v - 1) ** 4, z)
    K.sheet(tarp2, 10, 5, 'canvas', None, .01, .66, False); K.tube([tarp2(u / 8, .45) + V(0, .012, 0) for u in range(9)], .009, 'rope', 5)
    snow_on(K, .028, .09, slope=.72, bare=.46, tris=200, seed=14, step=.07, box=(-1.1, 1.1, -3.9, 3.9), top=.95, keep=lambda x, y, z: 1 if y > .18 else 0); fin(K, 'boat_open', dist=.6, angle=44)
def rim(n, w, d, r, seed, m=8):
    """Outline of a floe: broken along more or less straight lines, with chips out of it."""
    A = [(i + r.uniform(-.30, .30)) / m * math.tau for i in range(m)]; C = [V(math.cos(a) * w / 2 * (q := r.uniform(.84, 1.03)), 0, math.sin(a) * d / 2 * q) for a in A]; L = [(C[(i + 1) % m] - C[i]).length for i in range(m)]; T0 = sum(L); E = []
    for i in range(n):
        s = i / n * T0; k = 0
        while s > L[k]: s -= L[k]; k += 1
        p = C[k].lerp(C[(k + 1) % m], s / L[k]); E.append(p * (1 + .035 * (n1(p.x * 1.6, 3, p.z * 1.6, 1, seed) - .5) * 2 + r.uniform(-.012, .012) * 3 / max(3, w) * 2))
    return E

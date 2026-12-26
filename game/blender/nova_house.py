"""The Behouden Huys in stages: frame, walls, roof, deep snow. Long side along x, door in the front (+z)."""
from nova_kit import *
X, Z, WALL, SL, DOOR = 5.0, 3.0, 2.10, .36, 1.5  # half length, half width, height of the walls, slope of the roof, middle of the door
RB = lambda z: 3.10 - SL * abs(z)  # top of the roof timbers
def course(K, c, seed=0, gap=True):
    """One round of logs, laid crosswise over each other at the corners."""
    r = random.Random(c * 31 + seed); y = .14 + .255 * c
    for s in (1, -1):
        z = s * Z
        if s > 0 and c and gap: parts = [(-X - r.uniform(.22, .36), DOOR - .56), (DOOR + .56, X + r.uniform(.22, .36))]
        else: m = r.uniform(-1.6, 1.4) if s < 0 else r.uniform(-2.5, -.6); parts = [(-X - r.uniform(.22, .36), m), (m, X + r.uniform(.22, .36))]
        for i, (a, b) in enumerate(parts): q = r.uniform(.125, .15); q2 = r.uniform(.125, .15); trunk(K, (a, y, z), (b, y, z), q, q2, 8, max(2, round((b - a) / 1.1)), seed=c * 40 + i * 7 + (s > 0) * 3 + seed, bend=.003, var=r.uniform(.82, 1.05))
        y2 = y + .13; trunk(K, (s * X, y2, -Z - r.uniform(.22, .36)), (s * X, y2, Z + r.uniform(.22, .36)), r.uniform(.125, .15), r.uniform(.12, .14), 8, 5, seed=c * 40 + 20 + (s > 0) + seed, bend=.003, var=r.uniform(.82, 1.05))
@model
def bh_frame():
    K = N(1); r = K.r
    for c in range(2): course(K, c)
    for x in (-4.82, -2.5, 0, 2.62, 4.82):  # posts along the long walls
        for z in (-2.84, 2.84): K.bx(.15, WALL - .06, .15, 'greywood', T(x, WALL / 2 - .03, z, 0, r.uniform(-.06, .06)), .014, r.uniform(.8, 1), 1, 2, .005, ends=1)
        K.bx(.14, .16, 6.0, 'greywood', T(x, WALL + .02, 0), .014, r.uniform(.8, 1), 2, 3, .006, ends=1)  # tie beams
    for s in (1, -1): K.bx(.13, 1.95, .13, 'greywood', T(DOOR + s * .53, .27 + .90, Z - .06), .012, .9, 1, 2, .004, ends=1)
    K.bx(1.24, .13, .14, 'greywood', T(DOOR, 1.99, Z - .06), .012, .88, 0, 1, ends=1)
    for z in (-2.92, 2.92): bar(K, (-5.15, WALL - .02, z), (5.15, WALL - .02, z), .15, .14, var=.92, n=4, wob=.006)
    for s in (1, -1): K.bx(.14, 1.02, .14, 'greywood', T(s * 4.82, WALL + .55, 0), .012, .9, 1, 1, ends=1); K.bx(.14, 2.05, .14, 'greywood', T(s * 4.82, 1.05, 0), .012, .86, 1, 1, ends=1)
    trunk(K, (-5.35, 3.02, 0), (5.35, 3.02, 0), .085, .075, 8, 7, seed=70, bend=.002)
    for i, x in enumerate((-5.02, -3.4, -1.7, 0.02, 1.72, 3.4, 5.02)):
        for s in (1, -1): q = r.uniform(.055, .068); trunk(K, (x + s * .07, RB(3.5) - q, s * 3.5), (x + s * .07, RB(-.10) + .035 - q, -s * .10), q, q * .86, 7, 3, seed=80 + i * 2 + (s > 0), bend=.006)
    for s in (1, -1):
        for z in (-2.84, 2.84): bar(K, (s * 4.82, 1.32, z), (s * 4.05, 2.06, z), .10, .09, var=.85)
        for t in (1, -1): bar(K, (s * 4.82, 2.16, t * 1.05), (s * 4.82, 2.62, t * .05), .09, .09, var=.85)
    snow_on(K, .035, .10, bare=.42, tris=620, seed=3, keep=lambda x, y, z: 1 if y < 1.2 or y > 3 else .55)
    fin(K, 'bh_frame', dist=.7, ground=0, angle=40)
def plank(K, a, b, h, th, mat, var, tilt=0, n=2, wob=.003, ends=1, bev=.007): bar(K, a, b, th, h, mat, var, n, bev, wob, tilt, ends)
def shade(r): return r.choice((('oak', .62), ('oak', .74), ('oak', .54), ('timber', 1.05), ('timber', .85), ('greywood', .78), ('oak', .82)))
@model
def bh_walls():
    K = N(2); r = K.r
    for c in (2, 3): course(K, c)
    def run(p, q, y, out, h=.245):
        """A row of ship's planks between two points, in random lengths, each overlapping the one below."""
        p, q = V(*p), V(*q); L = (q - p).length; t = 0; d = (q - p) / L
        while t < L - .01:
            l = r.uniform(1.7, 3.1); e = L if L - t - l < .9 else t + l; m, v = shade(r); a, b = p + d * (t + .004), p + d * (e - .004); o = V(*out) * r.uniform(.0, .012); w = r.uniform(-.006, .006); plank(K, a + V(0, y + w, 0) + o, b + V(0, y + r.uniform(-.006, .006), 0) + o, h + r.uniform(0, .02), .036, m, v * r.uniform(.88, 1.1), .085 * (1 if (V(*out).cross(V(0, 1, 0))).dot(d) > 0 else -1)); t = e
    for i in range(5):
        y = 1.115 + .212 * i
        run((-5.10, 0, -3.05), (5.10, 0, -3.05), y, (0, 0, -1)); run((-5.10, 0, 3.05), (DOOR - .58, 0, 3.05), y, (0, 0, 1)); run((DOOR + .58, 0, 3.05), (5.10, 0, 3.05), y, (0, 0, 1))
        if i:
            for s in (1, -1): run((s * 5.05, 0, -3.02), (s * 5.05, 0, 3.02), y + .06, (s, 0, 0))
    for s in (1, -1):  # gables
        for i in range(5):
            y = 2.10 + .205 * i; a, b = min(3.05, (3.12 - y) / SL), max(.04, min(3.05, (3.12 - y - .235) / SL)); m, v = shade(r); K.poly([(-a, y), (a, y), (b, y + .235), (-b, y + .235)], .034, m, T(s * (5.055 + .004 * (i % 2)), 0, 0, 0, PI / 2 * s), .005, v * r.uniform(.9, 1.1), 2)
        for z in (-3.07, 3.07): K.bx(.16, 1.14, .05, 'greywood', T(s * 5.03, 1.60, z), .008, .9, 1)
        for z in (-3.0, 3.0): K.bx(.05, 1.0, .16, 'greywood', T(s * 5.10, 1.72, z * .985), .008, .84, 1)
    for s in (1, -1):  # porch: two walls of upright planks
        for i in range(4): m, v = shade(r); h = 1.80 - .02 * i; K.bx(.036, h, .262, m, T(DOOR + s * (.74 + r.uniform(-.006, .006)), h / 2 + .02, 3.24 + i * .268, 0, r.uniform(-.02, .02)), .007, v * r.uniform(.9, 1.1), 1, 2, .003, ends=1)
        K.bx(.11, 1.82, .11, 'greywood', T(DOOR + s * .70, .91, 4.20), .012, .92, 1, 2, .004, ends=1)
    K.bx(1.62, .12, .12, 'greywood', T(DOOR, 1.86, 4.20), .012, .9, 0, 2, .004, ends=1); K.bx(1.05, .05, .30, 'oak', T(DOOR, .30, 3.02), .01, .6, 0)
    snow_on(K, .05, .09, bare=.18, tris=800, seed=5, step=.10, box=(-5.6, 5.6, -3.5, 4.4), keep=lambda x, y, z: 1 if y < 1.9 else .5)
    fin(K, 'bh_walls', dist=.7, ground=0, angle=40)
def icicles(K, a, b, y, seed, every=.11, long=.34):
    r = random.Random(seed); a, b = V(*a), V(*b); L = (b - a).length; t = 0
    while t < L:
        if r.random() < .72:
            l = long * r.random() ** 2.2 + .035; q = .008 + l * .036; p = a + (b - a) * (t / L); p.y = y(p) if callable(y) else y; k = r.uniform(-.01, .01); K.tone = None; P = []
            for f, h in ((0, 1.35), (.12, .95), (.55, .55)): P += [p + V(math.cos(i / 5 * math.tau) * q * h + k * f, .03 - f * l, math.sin(i / 5 * math.tau) * q * h) for i in range(5)]
            P.append(p + V(k, -l, 0)); F = [[j * 5 + i, j * 5 + (i + 1) % 5, (j + 1) * 5 + (i + 1) % 5, (j + 1) * 5 + i] for j in range(2) for i in range(5)] + [[10 + i, 10 + (i + 1) % 5, 15] for i in range(5)]
            K.tone = [(.92, .98, 1)] * len(P); K.soft(K.raw, P, F, 'ice')
        t += every * r.uniform(.45, 1.7)
def cloth_roof(K, zz, y, x0, x1, nx, hem, mat='sail', seed=0, uvk=2.0):
    """Sail cloth across the ridge: zz = steps across, y(x, z) = height, hanging loose at the hem."""
    r = random.Random(seed); P = []; R = len(zz)
    for i, z in enumerate(zz):
        for j in range(nx + 1): x = lerp(x0, x1, j / nx) + (r.uniform(-.03, .03) if j in (0, nx) else 0); P.append((x, *hem(x, z, i, R) , ) if False else (x, y(x, z), z))
    return P
@model
def bh_roof():
    K = N(3); r = K.r; lay = lambda z: RB(z) + .016
    for s in (1, -1):  # roof boards: the lowest rows are seen from below
        tl = -s * math.atan(SL)
        for k in range(8):
            d = .24 + .455 * k; z = s * d; ps = [(-5.42, -1.9), (-1.9, 1.7), (1.7, 5.42)] if k > 5 else [(-5.42, 5.42)]
            for a, b in ps:
                m, v = shade(r); a += r.uniform(-.05, .05) if a < -5 else 0; b += r.uniform(-.06, .05) if b > 5 else 0
                if k > 5: K.bx(b - a - .008, .030, .46, m, T((a + b) / 2, lay(z), z, -tl), .006, v * r.uniform(.85, 1.1), 0, 2, .002, ends=1)
                else: K.box(b - a, .028, .46, m, T((a + b) / 2, lay(z), z, -tl), 0, v)
    # sail cloth over the boards, laid double over the ridge, hanging loose along the eaves
    zs = [-3.86, -3.84, -3.80, -3.68, -3.3, -2.6, -1.8, -1.0, -.4, 0, .4, 1.0, 1.8, 2.6, 3.3, 3.68, 3.80, 3.84, 3.86]; nx = 34; P, U = [], []; l = 0
    for i, z in enumerate(zs):
        a = abs(z); s = 1 if z > 0 else -1
        if i: l += abs(z - zs[i - 1]) * 1.06 + (.07 if a > 3.75 else 0)
        for j in range(nx + 1):
            x = lerp(-5.34, 5.34, j / nx); e = (.05 * n1(x, z, 0, 1.5, 4) if j in (0, nx) else 0); w = (n1(x * 1.0, 0, z * .35, 1.6, 5) - .5) * .09; sag = -.030 * abs(math.sin(x / 1.7 * PI)); y = lay(z) + .034 + (w + sag) * min(1, .3 + a / 2); zz = z
            if a > 3.7: q = {3.80: .05, 3.84: .14, 3.86: .24}[a]; q *= .72 + .75 * n1(x, s, 0, 1.3, 9); y = lay(3.68) + .02 - q; zz = s * (3.735 + .035 * math.sin(x * 7 + 2 * math.sin(x * 2.3)) * (q / .2))
            P.append((x + e * (1 if x > 0 else -1), y, zz)); U.append((x / 2 + 3, l / 2))
    F = [[j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1] for j in range(len(zs) - 1) for i in range(nx)]; K.raw(P, F, 'sail', .78, U)
    for i, x in enumerate((-4.6, -2.9, -1.35, 1.25, 2.95, 4.55)):  # poles that hold the cloth down
        for s in (1, -1): d = r.uniform(-.12, .12); trunk(K, (x + d, lay(3.55) + .085, s * 3.55), (x - d, lay(.12) + .09, s * .12), .036, .028, 6, 3, seed=200 + i * 2 + (s > 0), bend=.008)
    for s in (1, -1): trunk(K, (-5.2, lay(2.75) + .15, s * 2.75), (5.25, lay(2.75) + .15, s * 2.75), .045, .036, 6, 8, seed=230 + s, bend=.004)
    # chimney: a barrel without heads on the ridge
    M = T(0, 3.50, 0, .03, 0, .02); staves(K, M, .86, .335, .285, 14, 3, 'oak', .62, (-.42, -.28, .28, .43)); K.lathe([(.262, .12), (.0, .10)], 14, 'black', M); K.lathe([(.265, -.43), (.262, .40)][::-1], 14, 'black', M); K.lathe([(.44, -.32), (.36, -.24), (.33, -.20)], 14, 'iron', M, .6)
    # door in the wall, boards with two battens and iron hinges
    for i in range(4): K.bx(.232, 1.58, .034, 'oak', T(DOOR - .351 + i * .234, 1.115, 3.035), .006, (.62, .74, .56, .68)[i], 1, 1, ends=1)
    for y in (.62, 1.60): K.bx(.86, .11, .03, 'oak', T(DOOR, y, 3.064), .006, .52, 0, 1, ends=1); K.bx(.62, .042, .008, 'iron', T(DOOR - .14, y, 3.084), .002, .9, 0, 1, ends=1); K.rod(V(DOOR - .46, y - .05, 3.080), V(DOOR - .46, y + .05, 3.080), .014, 'iron', n=6)
    K.torus(.045, .007, 'iron', T(DOOR + .34, 1.10, 3.072, PI / 2 - .12), 12, 5); K.lathe([(.022, 0), (.018, .012), (0, .014)], 7, 'iron', T(DOOR + .34, 1.146, 3.052, PI / 2))
    # roof of the porch
    py = lambda z: 2.075 - (z - 3.05) * .22
    for i in range(3): z = 3.30 + i * .46; m, v = shade(r); K.bx(1.86, .03, .47, m, T(DOOR + r.uniform(-.02, .02), py(z), z, math.atan(.22)), .006, v, 0, 2, .003, ends=1)
    K.sheet(lambda u, v: V(DOOR + (u - .5) * 1.98, (py(lerp(3.0, 4.52, v / .86)) + .03 + .02 * math.sin(u * 17 + v * 3)) if v < .87 else py(4.52) + .02 - (v - .86) * .9 * (.8 + .5 * math.sin(u * 5 + 1)), lerp(3.0, 4.52, v / .86) if v < .87 else 4.545 + .02 * math.sin(u * 23)), 12, 7, 'sail', None, .006, .74, False)
    snow_on(K, .13, .15, slope=.55, bare=.20, corner=.07, tris=1500, seed=11, step=.16, box=(-5.5, 5.5, -3.8, 4.6), wide=.26, lumps=.8, f=.8, ragged=.10, keep=lambda x, y, z: min(1, max(0, (math.hypot(x, z) - .42) / .8)) if y > 2.6 else 1)
    hem = lambda p: lay(3.68) - .10
    icicles(K, (-5.2, 0, 3.735), (DOOR - .9, 0, 3.735), hem, 5); icicles(K, (DOOR + .95, 0, 3.735), (5.2, 0, 3.735), hem, 6); icicles(K, (DOOR - .9, 0, 4.55), (DOOR + .9, 0, 4.55), lambda p: py(4.52) - .07, 7, .13, .26)
    fin(K, 'bh_roof', dist=.6, ground=0, angle=42)
@model
def bh_drift():
    """Deep winter: snow up to the eaves at the back and on the left side, a dug-out path to the door, a thick blanket on the roof."""
    K = N(4); per = []; A, B = X + .16, Z + .16; n = 72
    for i in range(n):  # walk round the house
        a = i / n * math.tau; c, s = math.cos(a), math.sin(a); k = 1 / max(abs(c) / A, abs(s) / B); per.append((V(c * k, 0, s * k), V(c * .75 + (c * k / A) ** 5 * .6, 0, s * .75 + (s * k / B) ** 5 * .6).normalized()))
    rows = [(0, 1.0), (.05, 1.0), (.16, .93), (.30, .80), (.47, .60), (.66, .36), (.84, .14), (1.0, -.05)]; P = []
    for j, (t, h) in enumerate(rows):
        for i in range(n + 1):
            p, d = per[i % n]; wind = ss((-p.x * .72 - p.z * 1.15) / 5 + .55); front = p.z > B - .05 and abs(p.x - DOOR) < 1.75; H = lerp(.46, 1.92, wind) * (.86 + .28 * n1(p.x, 0, p.z, .45, 3)); w = lerp(1.7, 4.4, wind) * (.85 + .3 * n1(p.x, 5, p.z, .5, 4))
            if front: H *= .22 + .78 * ss((abs(p.x - DOOR) - .85) / .9)
            q = p + d * (t * w - .12); P.append(V(q.x, max(-.06, H * h + (n1(q.x, 0, q.z, .9, 6) - .5) * .34 * min(1, 4 * t) * (1 - t) if h > 0 else -.06), q.z))
    F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::-1] for j in range(len(rows) - 1) for i in range(n)]; mesh_in(K, P, F, 'snow')
    # blanket on the roof, hanging over the eaves like a rounded lip
    zs = [-3.72, -3.98, -4.02, -3.86, -3.5, -2.9, -2.1, -1.3, -.6, 0, .6, 1.3, 2.1, 2.9, 3.4, 3.66, 3.74, 3.70, 3.55]; lip = {0: -.20, 1: -.10, 2: .06, 3: .20, 15: .16, 16: .05, 17: -.06, 18: -.14}; nx = 30; P = []
    for i, z in enumerate(zs):
        for j in range(nx + 1):
            t = j / nx; x = lerp(-5.62, 5.58, t); e = min(1, min(t, 1 - t) * 9); th = (.30 + .20 * n1(x, 0, z, .7, 12) + .07 * n1(x, 0, z, 2.2, 13)) * (.35 + .65 * math.sqrt(e)); th *= .12 + .88 * ss((math.hypot(x, z) - .34) / .75); y = RB(z) + .05 + th
            if i in lip: y = RB(3.55) + .05 + lip[i] * (.8 + .5 * n1(x, z, 0, 1.0, 14)) * (.5 + .5 * e) * 1.25
            P.append(V(x, y, z + (n1(x, i, 0, .8, 15) - .5) * .12 * (1 if i in lip else 0)))
    F = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i][::-1] for j in range(len(zs) - 1) for i in range(nx)]; mesh_in(K, P, F, 'snow')
    for t, sg in ((0, -1), (nx, 1)):  # closed ends of the blanket at the gables
        ring = [P[j * (nx + 1) + t] for j in range(len(zs))]; low = [V(p.x - sg * .05, RB(p.z if abs(p.z) < 3.6 else 3.6) + .0, p.z * .97) for p in ring]; Q = ring + low; m = len(zs); f = [[j, j + 1, m + j + 1, m + j] for j in range(m - 1)]; mesh_in(K, Q, f if sg < 0 else [g[::-1] for g in f], 'snow')
    fin(K, 'bh_drift', dist=1.6, ground=-.3, angle=60)

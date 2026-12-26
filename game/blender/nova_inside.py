"""Inside the Behouden Huys: bunks, fire, smoke hood, bath in a wine barrel, clock, lamp, table, chest and what lay about."""
from nova_kit import *
def lump(fn, amp, f, seed):
    return lambda u, v: fn(u, v) + V(0, (n1(u * 7, v * 5, 0, f, seed) - .5) * amp, 0)
def straw(K, n, box, y, seed, long=.26):
    """Loose stalks: narrow strips, seen from above and from the front."""
    r = random.Random(seed); x0, x1, z0, z1 = box
    for _ in range(n): p = V(r.uniform(x0, x1), y + r.uniform(-.02, .02), r.uniform(z0, z1)); a, l = r.uniform(0, 6.28), long * r.uniform(.5, 1.2); d = V(math.cos(a), r.uniform(-.25, .30), math.sin(a) * .8 + .2) * l; w = V(-d.z, 0, d.x).normalized() * .0032; K.hue = rgb(r.choice(('#d2b26a', '#bd9c55', '#e0c685', '#ab8b41'))); K.raw([p - w, p + w, p + d + w * .6, p + d - w * .6], [[0, 1, 2, 3]], 'tinted', r.uniform(.8, 1.1), None, None, False); K.raw([p - w, p + w, p + d + w * .6, p + d - w * .6], [[3, 2, 1, 0]], 'tinted', r.uniform(.8, 1.1), None, None, False)
def blanket(K, x0, x1, z0, z1, y, hue, seed, over=0.0, nu=16, nv=9, amp=.10, stripe=None):
    """Rumpled woollen blanket; over = how far it hangs down in front."""
    K.hue = rgb(hue)
    def f(u, v):
        x = lerp(x0, x1, u); z = lerp(z0, z1, min(1, v / .78) if over else v); h = (n1(u * 6, v * 4, seed, 1.0, seed) - .5) * amp + .055 * math.sin(u * PI) * math.sin(min(1, v) * PI) + .02 * math.sin(u * 21 + v * 7 + seed)
        yy = y(u, v) + h if callable(y) else y + h
        if over and v > .78: k = (v - .78) / .22; yy = (y(u, .78) if callable(y) else y) + h * (1 - k) + .02 - over * k * (.8 + .4 * n1(u * 5, 0, 0, 1, seed + 3)); z = z1 + .035 + .022 * math.sin(u * 26 + seed) * k
        return V(x + .03 * math.sin(v * 9 + seed), yy, z)
    K.sheet(lambda u, v: f(u, 1 - v), nu, nv, 'dyed', None, .012, 1, False)
@model
def bh_bunks():
    K = N(20); r = K.r; W = 2.1; D = 1.0; xs = [-3.15, -1.05, 1.05, 3.15]
    for x in xs:
        for z in (.07, D - .05): K.bx(.095, 1.78 if z > .5 else 1.70, .095, 'greywood', T(x, .89 if z > .5 else .85, z, 0, r.uniform(-.05, .05)), .010, r.uniform(.85, 1.05), 1, 1, ends=1)
        for i in range(3): m = (('plank', .80), ('greywood', .9), ('plank', .95))[(i + xs.index(x)) % 3]; K.bx(.028, .235, D - .16, m[0], T(x, .46 + i * .243, D / 2), .005, m[1], 2, 1, ends=1)
        K.bx(.07, .08, D - .10, 'greywood', T(x, 1.70, D / 2), .008, .9, 2, 1, ends=0)
    hump = lambda x, z: .115 * math.exp(-((z - .50) / .27) ** 2)  # somebody has slept here
    for i in range(3):
        xm = xs[i] + W / 2
        for k in range(2): m = (('plank', 1.0), ('plank', .82), ('greywood', .95), ('plank', .92), ('oldwood', .8))[(i * 2 + k) % 5]; K.bx(W - .02, .185, .032, m[0], T(xm, .345 + k * .19, D + .005, 0, 0, r.uniform(-.006, .006)), .007, m[1], 0, 2, .003, ends=1)
        K.box(W - .05, .03, D - .1, 'plank', T(xm, .30, D / 2), 0, .5); K.bx(W, .085, .05, 'greywood', T(xm, 1.735, D - .02), .008, .98, 0, 2, .004, ends=0)
        for k in range(3): K.bx(W - .02, .23, .026, 'plank', T(xm, .60 + k * .25, .02), 0, (.66, .8, .58)[k], 0, 1, ends=0)
        K.grid(lambda u, v: V(xm + (u - .5) * (W - .04), .47 + .10 * (n1(u * 9 + i * 7, v * 5, 0, 1.2, 3 + i)) + .05 * math.sin(v * PI), .04 + v * (D - .06)), 11, 5, 'thatch', (0, 1, 0), 1.0, lambda u, v, p: (p.x / 1.1, p.z / 1.1)); straw(K, 34, (xm - .98, xm + .90, .62, .96), .575, 40 + i)
    pillow(K, T(-2.80, .625, .50, 0, .12), .44, .66, .19, '#a89c82', 7); pillow(K, T(-.74, .625, .48, 0, -.18), .42, .60, .20, '#94876b', 7); pillow(K, T(2.84, .625, .5, 0, .16), .44, .64, .18, '#aea38a', 7)
    def cover(x0, x1, z0, z1, hue, seed, over, nu=20, nv=11, y0=.60, amp=.12, turn=0):
        """Blanket over the straw, with folds that fan out from where it was thrown back; over = how far it hangs down in front."""
        K.hue = rgb(hue); ph = seed * 1.7
        def f(u, v):
            v = 1 - v; k = max(0, (v - .74) / .26) if over else 0; w = min(1, v / .74) if over else v; x = lerp(x0, x1, u) + turn * (w - .5) * .3 + .05 * (n1(u * 4, w * 4, seed, 1, 5) - .5); z = lerp(z0, z1, w); rid = abs(math.sin((u * 2.6 + w * 1.1 + .5 * n1(u * 3, w * 3, 1, 1, seed)) * PI + ph)); h = hump(x, z) + (1 - rid ** .55) * .075 + (n1(u * 8, w * 5, seed, 1, seed) - .5) * amp + .045 * math.exp(-min(u, 1 - u) * 26) * math.sin(w * 16 + ph) * .5
            y = y0 + h * (.45 if w > .96 and over else 1) - .05 * (abs(2 * u - 1) ** 6)
            if k: y = lerp(y0 + .035, .62, min(1, k * 3)) - over * max(0, k - .30) / .70 * (.72 + .55 * n1(u * 5, 0, 0, 1, seed + 3)); z = D + .052 + .020 * math.sin(u * 24 + ph + 2 * math.sin(u * 7)) * min(1, k * 1.5) - .014 * (k < .35)
            return V(x, y, z)
        K.sheet(f, nu, nv, 'dyed', None, .014, 1, False)
    cover(-2.50, -1.12, .08, .955, '#6d3529', 1, .20); cover(-.34, .98, .16, .90, '#545b62', 2, 0, 20, 9, .61, .17, .5); cover(1.10, 2.58, .08, .955, '#74633f', 3, .30); cover(-.86, .30, .30, .88, '#a59b84', 6, 0, 12, 7, .60, .10, -.4)
    fin(K, 'bh_bunks', dist=.6, ground=0, angle=46, floor=.22)
def ring_of_stones(K, R, n, seed, size=(.13, .10, .12)):
    r = random.Random(seed)
    for i in range(n): a = i / n * math.tau + r.uniform(-.08, .08); k = r.uniform(.8, 1.2); chunk(K, T(math.cos(a) * R, size[1] * .62, math.sin(a) * R, r.uniform(-.2, .2), -a + r.uniform(-.4, .4), r.uniform(-.2, .2)), (size[0] * k, size[1] * r.uniform(.8, 1.15), size[2] * k * 1.25), seed * 50 + i, 'rock', 9, 1, .12, r.uniform(.55, .85), tone=lambda p: (.62, .58, .55) if p.x < 0 else (1, 1, 1))
@model
def bh_fire():
    K = N(21); r = K.r; ring_of_stones(K, .66, 14, 3); K.lathe([(0, .035), (.30, .04), (.55, .025), (.66, .0)], 14, 'rock', None, .34)
    for x in (-.30, .30):  # fire dogs that carry the grate
        K.rod(V(x, 0, .36), V(x, .30, .33), .013, 'iron', n=6); K.rod(V(x, 0, -.36), V(x, .26, -.33), .013, 'iron', n=6); K.rod(V(x, .20, -.42), V(x, .20, .42), .013, 'iron', n=6); K.ball(.024, 'iron', T(x, .315, .33), 7)
    for i in range(7): z = -.36 + i * .12; K.bx(.70, .012, .022, 'iron', T(0, .222, z), .002, .85, 0, 1, ends=1)
    for i, (a, b, q, k) in enumerate((((-.52, .27, .16), (.40, .26, .10), .055, .6), ((.50, .28, -.12), (-.42, .265, -.16), .060, .7), ((-.36, .275, -.02), (.44, .27, .02), .048, .55), ((-.30, .37, -.22), (.34, .36, .16), .050, .6), ((.36, .37, -.18), (-.34, .38, .20), .045, .5))):
        t0, u, v = trunk(K, a, b, q, q * .85, 8, 4, 'greywood', .02, .14, .30 + .1 * (i % 2), (1, 3), 300 + i)
    for i in range(20): a = r.uniform(0, 6.28); d = r.uniform(0, .36); chunk(K, T(math.cos(a) * d, r.choice((.05, .24)), math.sin(a) * d, r.random(), r.random() * 6), (r.uniform(.03, .06), .025, .035), 400 + i, 'ember' if i % 3 else 'black', 6, 1, .2, low=-.2)
    # kettle on a ratchet hanger
    K.bx(.034, .62, .010, 'iron', T(-.008, 1.62, 0), .002, .9, 1, 1, ends=1); K.bx(.030, .60, .010, 'iron', T(.012, 1.30, .012), .002, .8, 1, 1, ends=1)
    for i in range(8): K.bx(.016, .018, .010, 'iron', T(.033, 1.10 + i * .062, .012, 0, 0, .5), 0, .8, 0, 1, ends=1)
    K.tube([V(.012, 1.01, .012), V(.012, .96, .012), V(-.01, .925, .012), V(-.036, .945, .012), V(-.036, .965, .012)], .008, 'iron', 6); K.torus(.03, .007, 'iron', T(-.008, 1.945, 0, PI / 2), 10, 5)
    M = T(-.012, .56, .010); K.lathe([(0, 0), (.10, .008), (.165, .045), (.190, .11), (.185, .18), (.165, .225), (.170, .238), (.176, .240), (.172, .232), (.152, .215), (.150, .15), (0, .14)], 14, 'iron', M, .62)
    K.tube([M @ V(math.cos(a) * .172, .232 + math.sin(a) * .155, 0) for a in [i / 10 * PI for i in range(11)]], .007, 'iron', 6)
    for i in range(3): a = i / 3 * math.tau + .5; K.rod(M @ V(math.cos(a) * .12, .015, math.sin(a) * .12), M @ V(math.cos(a) * .15, -.05, math.sin(a) * .15), .012, 'iron', .008, 5)
    fin(K, 'bh_fire', dist=.35, ground=0, angle=44)
@model
def bh_hood():
    K = N(22); r = K.r; y0, y1, y2 = 1.58, 2.72, 3.22; a, b = 1.02, .36
    for q in range(4):
        M = T(0, 0, 0, 0, q * PI / 2); n = 5
        for i in range(n):  # tapering boards
            u0, u1 = i / n * 2 - 1, (i + 1) / n * 2 - 1; m, v = (('plank', .66), ('plank', .52), ('timber', 1.0), ('greywood', .74), ('plank', .60), ('plank', .72))[(i * 5 + q * 3) % 6]; o = r.uniform(0, .008); g = .006
            def P(y, h, u, d): t = (y - y0) / (y1 - y0); w = lerp(a, b, t); return V(u * w, y, w + d + o)
            low = y0 - r.uniform(0, .03); V8 = [P(low, 0, u0 + g, 0), P(low, 0, u1 - g, 0), P(y1, 0, u1 - g * 3, 0), P(y1, 0, u0 + g * 3, 0)]; I = [p - V(0, .010, .026) for p in V8]; K.raw(V8 + I, [[0, 1, 2, 3], [7, 6, 5, 4], [4, 5, 1, 0], [5, 6, 2, 1], [7, 4, 0, 3], [6, 7, 3, 2]], m, v * r.uniform(.9, 1.1), None, M, False, .04, 1)
            if i < 3: w = 2 * b / 3; K.bx(w - .006, y2 - y1 + .06, .026, m, M @ T(-b + w * (i + .5), (y1 + y2) / 2 + .01, b + .002), .004, v * .9, 1, 1, ends=1)
        bar(K, M @ V(-a - .05, y0 - .02, a + .02), M @ V(a + .05, y0 - .02, a + .02), .075, .11, 'greywood', .86, 2); bar(K, M @ V(-b - .03, y1, b + .025), M @ V(b + .03, y1, b + .025), .04, .06, 'greywood', .8, 1)
        bar(K, M @ V(a - .0, y0 + .02, a + .0), M @ V(b, y1, b), .045, .045, 'greywood', .8, 1); K.rod(M @ V(a, y0 + .02, a), M @ V(a, 2.70, a), .010, 'iron', n=5)
    fin(K, 'bh_hood', dist=.6, angle=40)
@model
def bh_tub():
    K = N(23); n = 22; L, R, r0 = 1.52, .54, .435; M = T(0, L / 2, 0); hole = lambda i, j: i in (15, 16, 17, 18) and j in (2, 3, 4); rad = staves(K, M, L, R, r0, n, 8, 'plank', .82, (-.46, -.38, -.27, .13, .30, .38, .46), hole)
    for y, s in ((L - .035, 1), (.04, -1)):
        for i in range(5): w = 2 * (r0 - .02) / 5; x = -r0 + .02 + w * (i + .5); q = lambda e: math.sqrt(max(0, (r0 - .02) ** 2 - e * e)); e = [x - w / 2 + .001, x, x + w / 2 - .001]; f = [(k, y, q(k)) for k in e] + [(k, y, -q(k)) for k in e[::-1]]; K.raw(f, [[0, 1, 2, 3, 4, 5]], 'plank', K.r.uniform(.55, .8), None, None, True, 0, 2); K.raw(f, [[5, 4, 3, 2, 1, 0]], 'plank', .25, None, None, True, 0, 2)
    ang = lambda i: i / n * math.tau; a0, a1 = ang(15), ang(19); yl, yh = -L / 2 + L * 2 / 8, -L / 2 + L * 5 / 8  # opening with a thick edge
    P = lambda a, y, d: M @ V(math.cos(a) * (rad(y) + d), y, -math.sin(a) * (rad(y) + d))
    for a in (a0, a1): K.raw([P(a, lerp(yl, yh, j / 3), d) for j in range(4) for d in (0, -.024)], [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] if a == a1 else [2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j] for j in range(3)], 'plank', .9)
    for y in (yl, yh): K.raw([P(lerp(a0, a1, j / 4), y, d) for j in range(5) for d in (0, -.024)], [[2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1] if y == yh else [2 * j + 1, 2 * j + 3, 2 * j + 2, 2 * j] for j in range(4)], 'plank', .9)
    # the piece that was cut out hangs open on two leather hinges
    H0 = P(a1, 0, .012); D = Matrix.Translation(H0) @ Matrix.Rotation(-1.9, 4, 'Y') @ Matrix.Translation(-H0)
    for i in range(4): b0, b1 = lerp(a0, a1, (i + .03) / 4), lerp(a0, a1, (i + .97) / 4); q = [D @ P(b, lerp(yl + .01, yh - .01, j / 2), d) for d in (0, -.024) for j in range(3) for b in (b0, b1)]; K.raw(q, [[0, 1, 3, 2], [2, 3, 5, 4], [8, 9, 7, 6], [10, 11, 9, 8], [6, 7, 1, 0], [4, 5, 11, 10], [2, 4, 10, 8], [0, 2, 8, 6], [7, 9, 3, 1], [9, 11, 5, 3]], 'plank', K.r.uniform(.68, .95), None, None, False, 0, 1)
    for y in (lerp(yl, yh, .22), lerp(yl, yh, .8)): bar(K, D @ P(lerp(a0, a1, .06), y, .012), D @ P(lerp(a0, a1, .5), y, .014), .014, .045, 'leather', .7, 1); K.bx(.05, .05, .02, 'leather', T(*P(a1 + .05, y, .008), 0, a1 + PI / 2), .004, .7)
    K.disc(.40, .03, 'plank', T(0, .42, 0), 14, .004, .35); K.hue = rgb('#a79c86')  # towel over the edge
    def towel(u, v): q = (v - .42) * .74; a = -PI / 2 - .42 + u * .50; up = q < 0; R0 = .435; rr = R0 + .012 + (q * .10 if not up else q * 1.0) + (.012 + .010 * math.sin(u * 17 + 1)) * (0 if up else min(1, q * 6)); return V(math.cos(a) * rr, L + .012 - (0 if up else max(0, q - .015) * (1 + .12 * math.sin(u * 9))) + (0.006 if abs(q) < .03 else 0) - (.05 * (-q) if up else 0), -math.sin(a) * rr)
    K.sheet(lambda u, v: towel(1 - u, v), 9, 10, 'dyed', None, .006, 1, False)
    fin(K, 'bh_tub', dist=.45, ground=0, angle=44)
def gear(K, M, r, teeth, th=.006, mat='iron', spokes=4, var=.9, rim=.16):
    """Toothed wheel lying in the plane y = 0 of M."""
    n = teeth * 2; q = lambda i: r * (1 if i % 2 else .88); P = [(math.cos((i + (.28 if i % 2 else -.28)) / n * math.tau) * a, y, math.sin((i + (.28 if i % 2 else -.28)) / n * math.tau) * a) for y in (th / 2, -th / 2) for a, i in [(q(i), i) for i in range(n)]] + [(math.cos(i / teeth * math.tau) * r * (1 - rim), y, math.sin(i / teeth * math.tau) * r * (1 - rim)) for y in (th / 2, -th / 2) for i in range(teeth)]; F = []
    for i in range(n): j = (i + 1) % n; F.append([j, i, n + i, n + j])
    for i in range(teeth): a, b, c = 2 * i, 2 * i + 1, (2 * i + 2) % n; j = (i + 1) % teeth; F += [[a, b, c, 2 * n + j, 2 * n + i], [n + c, n + b, n + a, 2 * n + teeth + i, 2 * n + teeth + j], [2 * n + i, 2 * n + j, 2 * n + teeth + j, 2 * n + teeth + i]]
    K.raw(P, F, mat, var, None, M, False)
    for i in range(spokes): K.bx(r * .86, th * .9, r * .10, mat, M @ T(0, 0, 0, 0, i / spokes * math.tau) @ T(r * .43, 0, 0), 0, var, 0, 1, ends=0)
    K.rod(M @ V(0, -.016, 0), M @ V(0, .016, 0), r * .16, mat, n=6)
@model
def bh_clock():
    """Striking clock of wrought iron, as open as a cage. Hangs on the wall (z = 0); the balance swings on top (bh_foliot at 0, .333, .115)."""
    K = N(24); c = .115; w, h = .078, .300
    for x in (-1, 1):
        for z in (-1, 1):  # corner posts, set diagonally, with feet and finials
            M = T(x * w, 0, c + z * w, 0, PI / 4); K.bx(.015, h + .02, .015, 'iron', M @ T(0, h / 2, 0), .002, 1, 1, 1, ends=1); K.lathe([(0, -.030), (.011, -.022), (.007, -.008)], 5, 'iron', M); K.lathe([(.007, .0), (.011, .010), (.007, .022), (0, .052)], 5, 'iron', M @ T(0, h + .008, 0))
    for y in (.012, h - .006):
        for q in range(4): K.bx(2 * w, .014, .005, 'iron', T(0, y, c, 0, q * PI / 2) @ T(0, 0, w), .001, .9, 0, 1, ends=0)
    for z in (-w, -.018, .022, w): K.bx(.020, h, .005, 'iron', T(0, h / 2, c + z), .001, .85, 1, 1, ends=0)
    A = lambda x, y, z: T(x, y, c + z, PI / 2)
    gear(K, A(0, .085, .050), .070, 20, .006, var=1.05); K.rod(V(0, .085, c + .012), V(0, .085, c + .046), .030, 'timber', n=9, var=.9); gear(K, A(.012, .195, .044), .045, 14, .005); gear(K, A(-.008, .262, .036), .026, 9, .010, spokes=0, rim=.4)
    gear(K, A(0, .085, -.048), .066, 18, .006, var=.95); K.rod(V(0, .085, c - .046), V(0, .085, c - .014), .028, 'timber', n=9, var=.8); gear(K, A(-.010, .190, -.044), .042, 12, .005); K.bx(.11, .010, .003, 'iron', T(.0, .262, c - .044, 0, 0, .5), .001, .9); gear(K, A(0, .15, -.092), .062, 9, .003, var=.8, rim=.3)  # striking train, fly, count wheel
    K.lathe([(.040, .0045), (.094, .005), (.0955, 0), (.092, -.003), (.040, -.003), (.040, .0045)], 18, 'iron', T(0, .190, c + w + .012, PI / 2), .5); Q = T(0, .190, c + w + .0175); n = 20; K.raw([(math.cos(i / n * math.tau) * a, math.sin(i / n * math.tau) * a, 0) for a in (.042, .092) for i in range(n)], [[i, (i + 1) % n, n + (i + 1) % n, n + i][::-1] for i in range(n)], 'nova', 1.05, [(.25 + math.cos(i / n * math.tau) * a / .092 * .24, .75 - math.sin(i / n * math.tau) * a / .092 * .24) for a in (.042, .092) for i in range(n)], Q)
    K.bx(.007, .098, .003, 'iron', T(.016, .222, c + w + .021, 0, 0, -.45), 0, 1.25, 1); K.poly([(-.009, 0), (0, .022), (.009, 0), (0, -.008)], .003, 'iron', T(.037, .264, c + w + .021, 0, 0, -.45), 0, 1.25); K.lathe([(0, .008), (.007, .006), (.008, 0)], 7, 'iron', T(0, .190, c + w + .020, PI / 2))
    for q in range(4):  # straps that carry the bell
        a = q * PI / 2 + PI / 4; K.tube([V(math.cos(a) * w * 1.41, h + .02, c + math.sin(a) * w * 1.41), V(math.cos(a) * w * 1.30, h + .062, c + math.sin(a) * w * 1.30), V(math.cos(a) * w * .62, h + .128, c + math.sin(a) * w * .62), V(0, h + .146, c)], .0042, 'iron', 5, caps=False)
    K.lathe([(.062, 0), (.0635, .004), (.056, .014), (.050, .030), (.042, .046), (.020, .056), (0, .058)], 14, 'iron', T(0, h + .075, c), 1.15); K.lathe([(.060, .001), (.045, .030), (0, .048)][::-1], 10, 'black', T(0, h + .073, c)); K.lathe([(0, .0), (.008, .003), (.005, .012), (.008, .020), (0, .034)], 7, 'iron', T(0, h + .143, c))
    K.tube([V(.05, .27, c - .05), V(.074, .33, c - .045), V(.076, .372, c - .02)], .003, 'iron', 5); K.ball(.009, 'iron', T(.074, .378, c - .016), 7)
    for x in (-w, w): K.rod(V(x, .03, c - w), V(x, .03, .002), .005, 'iron', .003, 5); K.bx(.012, .012, c - w, 'iron', T(x, h - .01, (c - w) / 2), .002, .8, 2)
    K.tube([V(-.04, h - .01, .03), V(-.035, h + .04, .010), V(0, h + .055, .006), V(.035, h + .04, .010), V(.04, h - .01, .03)], .004, 'iron', 5)
    for x, y, z, g in ((.028, -.62, .03, 1), (-.029, -.93, -.03, .92), (-.030, -.30, .03, .30), (.029, -.42, -.03, .28)):  # ropes with weights
        K.tube([V(x, .085, c + z), V(x, y * .5, c + z + .002), V(x, y, c + z)], .0034, 'rope', 4, caps=False); K.lathe([(0, .012), (.006, .008), (.010, 0), (.030 * g + .004, -.012), (.034 * g + .003, -.030 * g - .01), (.034 * g + .003, -.125 * g), (.026 * g, -.135 * g), (0, -.137 * g)], 9, 'lead', T(x, y, c + z), .9)
    fin(K, 'bh_clock', dist=.12, angle=40)
@model
def bh_foliot():
    K = N(25); K.rod(V(0, -.030, 0), V(0, .022, 0), .0035, 'iron', n=6); K.bx(.236, .008, .007, 'iron', T(0, .004, 0), .001, 1.05, 0, 1, ends=1)
    for s in (1, -1):
        for i in range(5): K.bx(.0035, .010, .009, 'iron', T(s * (.062 + i * .012), .0055, 0), 0, .8, 1, 1, ends=1)
        K.rod(V(s * .098, .004, 0), V(s * .098, -.012, 0), .0018, 'iron', n=4); K.lathe([(0, .004), (.007, .001), (.0095, -.008), (.0095, -.024), (.006, -.030), (0, -.031)], 9, 'lead', T(s * .098, -.012, 0), 1)
    fin(K, 'bh_foliot', dist=.05, angle=40)
@model
def bh_lamp():
    """Oil lamp on a hook. Origin = where it hangs; flame2 sits at 0, -.475, .112."""
    K = N(26); K.tube([V(0, 0, 0), V(0, .018, .014), V(0, .030, .006), V(0, .022, -.012), V(0, 0, -.012), V(0, -.05, -.008)], .005, 'iron', 6); K.rod(V(0, -.05, -.008), V(0, -.30, -.008), .0045, 'iron', n=5)
    for i in range(3): K.tube([V(0, -.10 - i * .05 + math.cos(a) * .006, math.sin(a) * .006 - .008) for a in (0, 2, 4)], .003, 'iron', 4)
    K.tube([V(0, -.30, -.008), V(0, -.33, .004), V(0, -.345, -.012), V(0, -.36, -.060), V(0, -.42, -.080), V(0, -.515, -.066)], .006, 'iron', 6)
    def pan(y, k, z0=0, var=.75):
        n = 18; P = []
        for r, h in ((0, 0), (.050, .001), (.066, .010), (.072, .030), (.074, .034), (.069, .032), (.060, .014), (0, .009)):
            for i in range(n): a = i / n * math.tau; e = 1 + .62 * max(0, math.cos(a)) ** 7 * min(1, r / .05); P.append(V(math.sin(a) * r * k, y + h * k + (.004 if e > 1.3 and h > .02 else 0), math.cos(a) * r * e * k + z0))
        K.soft(K.raw, P, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(7) for i in range(n)], 'iron', var)
    pan(-.508, 1.0); pan(-.575, .92, -.004, .6); K.lathe([(0, .021), (.063, .021)][::-1], 14, 'glazed', T(0, -.508, 0)); K.rod(V(0, -.505, -.068), V(0, -.565, -.064), .004, 'iron', n=5)
    K.hue = rgb('#cbb47c'); K.tube([V(0, -.488, .03), V(0, -.480, .085), V(0, -.472, .112)], .005, 'tinted', 5); K.rod(V(0, -.476, .104), V(0, -.468, .115), .0055, 'black', n=5)
    fin(K, 'bh_lamp', dist=.12, angle=46)
def fire(name, h, r, n=9, lean=.0, seed=1):
    K = N(27); R = random.Random(seed); pr = ((.0, .0), (.55, .06), (.92, .17), (1.0, .28), (.86, .42), (.56, .60), (.26, .80), (.0, 1.0)); P = []
    for j, (a, y) in enumerate(pr): P += [V(math.cos(i / n * math.tau) * a * r * R.uniform(.88, 1.12) + lean * h * y * y + .10 * r * math.sin(y * 7 + seed), y * h, math.sin(i / n * math.tau) * a * r * R.uniform(.88, 1.12)) for i in range(n)]
    K.soft(K.raw, P, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(len(pr) - 1) for i in range(n)], 'flame'); fin(K, name, ao=False)
@model
def flame2(): fire('flame2', .040, .0066, 8)
def book(K, M, w, d, t, hue, open_=False):
    """Book bound in leather or parchment: rounded back, pale pages."""
    K.hue = rgb(hue); K.bx(w, .004, d, 'glazed', M @ T(0, .002, 0), .001, .9, 2, 1, ends=1); K.bx(w, .004, d, 'glazed', M @ T(0, t - .002, 0), .001, 1, 2, 1, ends=1); K.lathe([(t / 2, -d / 2), (t / 2, d / 2)], 10, 'glazed', M @ T(-w / 2 + .004, t / 2, 0, PI / 2), .85); K.hue = rgb('#e6d9b8'); K.bx(w - .012, t - .008, d - .014, 'tinted', M @ T(-.001, t / 2, 0), 0, .85, 2, 1, ends=1)
    K.hue = rgb('#9c7a3c')
    for z in (-.28, .28): K.bx(.014, .006, .012, 'glazed', M @ T(w / 2 - .004, t / 2, z * d), 0, 1, 1); 
@model
def bh_table():
    K = N(28); r = K.r; top = .76
    for i in range(3): m = (('plank', .74), ('greywood', .92), ('plank', .64))[i]; K.bx(1.62 + r.uniform(-.03, .03), .042, .232, m[0], T(r.uniform(-.012, .012), top - .021, -.236 + i * .236, 0, r.uniform(-.006, .006)), .008, m[1], 0, 4, .002)
    for s in (1, -1):  # trestles
        x = s * .56; bar(K, (x, .69, -.33), (x, .69, .33), .07, .075, 'greywood', .85, 1)
        for z in (1, -1): bar(K, (x + s * .10, 0, z * .30), (x - s * .01, .69, z * .20), .058, .062, 'greywood', .9, 2, .008, .003); bar(K, (x - s * .09, 0, z * .27), (x, .62, z * .16), .04, .045, 'greywood', .8, 1)
        bar(K, (x + s * .055, .26, -.27), (x + s * .055, .26, .27), .03, .055, 'plank', .66, 1)
    bar(K, (-.56, .30, 0), (.56, .30, 0), .045, .06, 'plank', .7, 1)
    book(K, T(-.52, top, -.10, 0, .22), .19, .27, .062, '#6b4630'); book(K, T(-.505, top + .062, -.085, 0, -.16), .15, .21, .040, '#d9c9a0'); book(K, T(-.60, top, .20, 0, 1.25), .105, .16, .032, '#7a5a3a')
    for s in (1, -1):  # open book, with print
        K.hue = rgb('#e9dcbc'); K.sheet(lambda u, v: V(-.02 + s * (.004 + u * .145), top + .006 + .024 * math.sin(min(1, u * 1.35) * PI * .62 + .35) * (1 - .55 * u), .10 + (v - .5) * -.215) if s > 0 else V(-.02 - .149 + u * .145, top + .006 + .024 * math.sin(min(1, (1 - u) * 1.35) * PI * .62 + .35) * (1 - .55 * (1 - u)), .10 + (v - .5) * -.215), 7, 2, 'tinted', None, .012, 1, True)
        K.hue = rgb('#5b5144')
        for i in range(13): z = .10 - .088 + i * .0138; x = -.02 + s * .076; w = (.112, .108, .112, .110, .058)[i % 5 if i % 5 < 4 or i % 2 else 4]; x0 = x - .056; h = lambda q: top + .0072 + .024 * math.sin(min(1, abs(q + .02) / .145 * 1.35) * PI * .62 + .35) * (1 - .55 * abs(q + .02) / .145); K.raw([(x0 + w * t, h(x0 + w * t), z + e) for e in (0, .0034) for t in (0, .5, 1)], [[0, 3, 4, 1], [1, 4, 5, 2]], 'tinted', .8, None, None, False)
    M = T(.30, top, -.12); K.lathe([(0, 0), (.066, 0), (.070, .004), (.066, .010), (.040, .022), (.018, .034), (.012, .046), (.016, .056), (.010, .070), (.012, .098), (.030, .108), (.032, .113), (.016, .114), (.0135, .130), (.0175, .150), (.0185, .158), (.0125, .158)], 12, 'brass', M); K.hue = rgb('#e9dab0'); K.lathe([(.0110, .152), (.0112, .20), (.0104, .232), (.006, .236), (0, .235)], 11, 'glazed', M); K.rod(M @ V(0, .234, 0), M @ V(.001, .246, 0), .0011, 'black', n=4); [K.tube([M @ V(math.cos(a) * .0108, .234 - t * l, math.sin(a) * .0108) for t in (0, .5, 1)], lambda t: .0018 + .0014 * t, 'glazed', 5) for a, l in ((.6, .05), (2.9, .07), (4.6, .03))]
    J = T(.56, top, .06, 0, -.5); K.lathe([(0, 0), (.056, 0), (.060, .005), (.052, .014), (.066, .055), (.071, .090), (.060, .135), (.040, .170), (.037, .205), (.044, .222), (.046, .226), (.040, .234), (.012, .246), (.010, .254), (.014, .262), (0, .268)], 14, 'pewter', J, .95); K.tube([J @ V(*p) for p in ((.040, .212, 0), (.074, .220, 0), (.098, .190, 0), (.098, .130, 0), (.080, .085, 0), (.066, .072, 0))], .0068, 'pewter', 6, caps=False); K.bx(.020, .026, .014, 'pewter', J @ T(.046, .240, 0, 0, 0, -.3), .003)
    tankard(K, T(.44, top, .23, 0, 2.2), 11, False); plate(K, T(.10, top, .24, 0, 0), .105, 14); K.hue = rgb('#7d5b34'); chunk(K, T(.105, top + .030, .235, 0, .4), (.052, .026, .036), 7, 'tinted', 5, 1, .1)
    K.hue = rgb('#2e2a28'); K.lathe([(0, 0), (.024, 0), (.026, .004), (.022, .034), (.012, .040), (.012, .046), (.008, .046)], 11, 'glazed', T(-.24, top, -.17)); K.hue = rgb('#eee8da'); K.tube([V(-.24, top + .03, -.17), V(-.20, top + .12, -.19), V(-.13, top + .20, -.23)], lambda t: .0016 + .010 * max(0, t - .35) * (1.05 - t) * 2.6, 'tinted', 4, sq=.25)
    fin(K, 'bh_table', dist=.3, ground=0, angle=44)
@model
def bh_chest():
    K = N(29); W, D, H = 1.12, .50, .46; r = K.r
    for i in range(3): h = .125; y = .07 + h * (i + .5); [K.bx(W - .01 * i, h - .003, .026, 'plank', T(0, y, s * (D / 2 - .013 - .010 * i), s * -.08), .005, (.66, .58, .70)[i] * (1 if s > 0 else .9), 0, 2, .001, ends=1) for s in (1, -1)]
    for s in (1, -1): K.poly([(-D / 2 + .012, .05), (D / 2 - .012, .05), (D / 2 - .045, .445), (-D / 2 + .045, .445)], .028, 'plank', T(s * (W / 2 - .022), 0, 0, 0, PI / 2), .004, .62, 2); K.bx(.06, .05, D + .01, 'timber', T(s * (W / 2 - .10), .025, 0), .007, .8, 2, 1, ends=1)
    K.bx(W + .05, .034, D - .02, 'plank', T(0, H + .010, 0), .010, .78, 0, 3, .001)
    for s in (1, -1): K.bx(.03, .05, D - .03, 'plank', T(s * (W / 2 + .012), H - .024, 0), .006, .6, 2, 1, ends=1)
    for x in (-.36, .36): K.bx(.046, .006, D - .015, 'iron', T(x, H + .029, 0), .001, .9, 2, 1, ends=1); K.bx(.044, .30, .006, 'iron', T(x, .27, D / 2 - .008, -.08), .001, .85, 1, 1, ends=1); K.bx(.050, .07, .006, 'iron', T(x, H - .015, D / 2 - .008), .001, .9, 1, 1, ends=1)
    K.bx(.15, .13, .008, 'iron', T(0, .33, D / 2 - .012, -.08), .002, .95, 1, 1, ends=1); K.bx(.040, .15, .010, 'iron', T(0, .39, D / 2 - .003, -.05), .003, 1.15, 1, 1, ends=1); K.lathe([(.008, 0), (.012, .004), (.008, .006)], 8, 'black', T(.03, .31, D / 2 - .002, PI / 2))
    for x in (-.36, 0, .36):
        for y in (.17, .27, .37): K.ball(.0075, 'iron', T(x + (.012 if x else .055), y, D / 2 - .004 - (y - .2) * .08), 5)
    for s in (1, -1): K.bx(.03, .055, .13, 'timber', T(s * (W / 2 + .006), .31, 0), .006, .8, 2, 1, ends=1); K.tube([V(s * (W / 2 + .014), .31, .055), V(s * (W / 2 + .045), .28, .075), V(s * (W / 2 + .052), .19, .04), V(s * (W / 2 + .052), .19, -.04), V(s * (W / 2 + .045), .28, -.075), V(s * (W / 2 + .014), .31, -.055)], .012, 'rope', 7)
    fin(K, 'bh_chest', dist=.25, ground=0, angle=44)
@model
def bh_flute():
    """Flute of boxwood, 34 cm, lying on its side along x."""
    K = N(30); K.hue = rgb('#b98a4c'); M = T(0, .0135, 0, 0, 0, -PI / 2); K.lathe([(.0045, -.170), (.0095, -.170), (.0110, -.166), (.0118, -.150), (.0100, -.140), (.0092, -.10), (.0098, .02), (.0104, .072), (.0128, .078), (.0135, .086), (.0120, .096), (.0118, .118), (.0122, .152), (.0108, .160), (.0098, .170), (.0045, .170)], 10, 'glazed', M)
    for i, x in enumerate((-.118, -.090, -.062, -.026, .000, .026)): K.disc(.0032, .0006, 'black', T(x, .0232 if x < .0 else .0236, .0), 8, 0)
    K.bx(.012, .0006, .009, 'black', T(.112, .0252, 0), 0, 1, 0, 1, ends=1); K.hue = rgb('#8a6030'); [K.torus(.0124, .0011, 'glazed', T(x, .0135, 0, 0, 0, PI / 2), 14, 4) for x in (.079, -.160)]
    fin(K, 'bh_flute', dist=.05, angle=46)
@model
def bh_musket():
    """Matchlock with its forked rest, leaning against the wall (z = 0), butt on the floor."""
    K = N(31); A = T(0, .012, .235, -.150, 0, 0)  # local y = along the barrel, z = away from the wall (lock side = +x)
    S = [(.0, .036, .050, -.030), (.05, .044, .066, -.030), (.16, .038, .058, -.022), (.27, .028, .042, -.010), (.36, .025, .034, -.002), (.44, .027, .036, 0), (.60, .026, .034, 0), (.90, .021, .028, .002), (1.38, .017, .020, .006)]; n = 10; P, U = [], []
    for y, a, b, z in S: P += [A @ V(math.cos(i / n * math.tau) * a, y, z + math.sin(i / n * math.tau) * b * (1 if math.sin(i / n * math.tau) < 0 else .72)) for i in range(n + 1)]; U += [(y / 2, i / n * .2) for i in range(n + 1)]
    K.soft(K.raw, P, [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(len(S) - 1) for i in range(n)] + [list(range(n)), [(len(S) - 1) * (n + 1) + i for i in range(n)][::-1]], 'plank', .58, U)
    K.lathe([(.0185, .40), (.0185, .62), (.0150, .70), (.0135, 1.50), (.0155, 1.505), (.0155, 1.53), (.0095, 1.53), (.0095, 1.48)], 12, 'steel', A @ T(0, 0, .024), .8); K.rod(A @ V(0, .72, -.014), A @ V(0, 1.44, -.010), .0045, 'timber', n=6); K.bx(.005, .008, .012, 'steel', A @ T(0, 1.50, .044), .001)
    for y in (.80, 1.10, 1.36): K.torus(.0205, .0024, 'iron', A @ T(0, y, .012), 12, 4)
    K.bx(.007, .19, .034, 'steel', A @ T(.029, .47, .004), .002, .8, 1, 1, ends=1); K.tube([A @ V(.036, .42, .004), A @ V(.044, .47, .030), A @ V(.044, .52, .044), A @ V(.042, .555, .036)], .0045, 'steel', 6); K.bx(.022, .030, .014, 'steel', A @ T(.040, .565, .026), .002, .7); K.tube([A @ V(.0, .36, -.036), A @ V(0, .30, -.070), A @ V(0, .19, -.062)], .0045, 'iron', 6)
    K.tube([A @ V(*p) for p in ((.042, .555, .042), (.060, .50, .070), (.066, .38, .060), (.054, .26, .055), (.060, .16, .075), (.052, .05, .060))], .0042, 'rope', 6)
    B = T(.20, 0, .20, -.135, 0, .035); K.tube([B @ V(0, y, 0) for y in (.05, .6, 1.20)], .0125, 'plank', 8, .010, var=.7); K.lathe([(0, .0), (.006, .02), (.013, .06), (.0135, .075)], 7, 'iron', B); K.lathe([(.013, 0), (.014, .05), (.012, .06)], 8, 'iron', B @ T(0, 1.16, 0)); K.tube([B @ V(*p) for p in ((-.055, 1.345, 0), (-.052, 1.29, 0), (-.030, 1.245, 0), (0, 1.225, 0), (.030, 1.245, 0), (.052, 1.29, 0), (.055, 1.345, 0))], .0065, 'iron', 6)
    fin(K, 'bh_musket', dist=.15, ground=0, angle=46)
@model
def bh_shoes():
    """Two wooden clogs with a lining of fur; toes to +z."""
    K = N(32); n = 16; st = [(-.142, .016, .034, .068), (-.134, .032, .012, .083), (-.108, .041, .0, .091), (-.064, .042, .0, .088), (-.050, .041, .010, .086), (.0, .043, .014, .086), (.034, .048, .004, .096), (.070, .050, .0, .096), (.102, .046, .002, .085), (.128, .035, .010, .072), (.148, .019, .026, .064), (.162, .006, .046, .066)]
    for s, a, z in ((1, .10, .0), (-1, -.16, .035)):
        M = T(s * .074, 0, z, 0, a); P, U = [], []
        for zz, w, lo, hi in st:
            for i in range(n + 1): q = i / n * math.tau; c, e = math.cos(q), math.sin(q); P.append(V(s * .005 * math.sin(zz * 14) + abs(c) ** .8 * (1 if c > 0 else -1) * w, (lo + hi) / 2 + abs(e) ** .85 * (1 if e > 0 else -1) * (hi - lo) / 2, zz)); U.append((zz / 2, i / n * .16))
        K.soft(K.raw, P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::-1] for j in range(len(st) - 1) for i in range(n) if not (1 <= j <= 5 and 2 <= i <= 5)] + [list(range(n)), [(len(st) - 1) * (n + 1) + i for i in range(n)][::-1]], 'birch', .84, U, M)
        ring = [V(math.cos(q) * .034, .091 + .006 * math.cos(q * 2) + (.004 if math.sin(q) > .3 else 0), -.050 + math.sin(q) * .080) for q in [i / 16 * math.tau for i in range(17)]]; R = K.r; m = 5; P = []; U = []  # collar of fur round the opening
        for i, p in enumerate(ring):
            c = V(0, .09, -.05); d = (p - c).normalized()
            for j in range(m + 1): q = j / m * PI * 1.25 - .7; k = .0135 * (1 + .30 * (n1(i % 16 * 1.7, j, s, 1, 3) - .5) * 2); P.append(p + d * math.cos(q) * k + V(0, math.sin(q) * k, 0)); U.append((.54 + .42 * i / 16, .54 + .30 * j / m))
        K.soft(K.raw, P, [[i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j] for i in range(16) for j in range(m)], 'nova', 1.0, U, M)
        for i in range(26): q = R.random() * math.tau; p = V(math.cos(q) * .036, .098, -.050 + math.sin(q) * .083); d = V(math.cos(q) * R.uniform(.2, 1), R.uniform(-.2, .9), math.sin(q) * R.uniform(.2, 1)).normalized(); t = V(-math.sin(q), 0, math.cos(q)) * .0035; K.raw([p - t, p + t, p + d * R.uniform(.010, .018)], [[0, 1, 2]], 'nova', 1.05, [(.62, .62), (.70, .62), (.66, .72)], M, True)
        K.raw([p + V(0, -.014, 0) for p in ring[:16]], [list(range(16))[::-1]], 'black', 1, None, M)
    fin(K, 'bh_shoes', dist=.1, ground=0, angle=50)
@model
def bh_prints():
    """Bundle of prints, frozen into one block, tied with cord."""
    K = N(33); r = K.r; w, d, h = .235, .325, .085
    for i in range(9): y = h * i / 9; K.hue = rgb(r.choice(('#d8c8a0', '#cbb88c', '#e2d4b0', '#bfa878'))); K.bx(w + r.uniform(-.008, .006), h / 9 - .0008, d + r.uniform(-.008, .006), 'tinted', T(r.uniform(-.004, .004), y + h / 18, r.uniform(-.004, .004), 0, r.uniform(-.02, .02)), 0, r.uniform(.72, 1), 0, 1, ends=1)
    K.grid(lambda u, v: V((u - .5) * w * .985, h + .0015 + .006 * max(0, u + v - 1.55) ** 2 * 20 + .0015 * math.sin(u * 7 + v * 5), (v - .5) * d * .985), 6, 6, 'find_print', (0, 1, 0), 1, None)
    n = 7; U = K.uv[-36:]
    for f in range(36): i, j = f % 6, f // 6; K.uv[len(K.uv) - 36 + f] = [((a + i) / 6 * .5, (b + j) / 6) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] if len(K.f[len(K.f) - 36 + f]) == 4 else K.uv[len(K.uv) - 36 + f]
    for x in (0,): K.tube([V(x, .001, d / 2 + .003), V(x, h + .003, d / 2 + .002), V(x, h + .006, 0), V(x, h + .003, -d / 2 - .002), V(x, .001, -d / 2 - .003)], .0028, 'rope', 5)
    K.tube([V(w / 2 + .003, .001, .01), V(w / 2 + .002, h + .003, .01), V(0, h + .007, .006), V(-w / 2 - .002, h + .003, .01), V(-w / 2 - .003, .001, .01)], .0028, 'rope', 5); K.ball(.007, 'rope', T(0, h + .009, .006), 6); K.tube([V(0, h + .009, .006), V(.03, h + .008, .04), V(.055, h + .005, .045)], .0024, 'rope', 5)
    for i in range(7): z = r.uniform(-.5, .5) * d * .8; x = r.choice((-1, 1)) * w * .5; cut(K, T(x, .006 + r.random() * .05, z, 0, 0, 0), (.004, r.uniform(.010, .028), r.uniform(.02, .05)), 60 + i, 'ice', 4, 1.1)  # skin of ice on the sides
    fin(K, 'bh_prints', dist=.08, ground=0, angle=40)
@model
def bh_pancakes():
    """Iron pan with a long handle and three pancakes."""
    K = N(34); r = K.r; K.lathe([(0, 0), (.118, .001), (.150, .032), (.153, .034), (.150, .036), (.118, .006), (0, .005)], 22, 'iron', None, .6); K.tube([V(0, .030, .148), V(0, .046, .22), V(0, .058, .40), V(0, .060, .60)], .0075, 'iron', 7, .006); K.torus(.014, .004, 'iron', T(0, .060, .612, 0, 0, PI / 2), 9, 5)
    for i, (x, z, q, y) in enumerate(((-.012, .008, .104, .007), (.014, -.010, .099, .0125), (-.004, .012, .101, .018))):
        n = 20; P = [V(x, y + .0065, z)]; C = [(.80, .60, .33)]
        for a, h, c in ((.40, .0062, 1), (.74, .0060, .92), (.93, .0052, .70), (1, .002, 1.12), (.98, -.0005, .9)):
            for k in range(n): t = k / n * math.tau; e = a * q * (1 + .035 * math.sin(3 * t + i * 2) + .02 * math.sin(7 * t + i)); p = V(x + math.cos(t) * e, y + h + .0022 * math.sin(3 * t + i) * a, z + math.sin(t) * e); P.append(p); m = n1(p.x * 60, i * 3, p.z * 60, 1, 5); g = c * lerp(.55, 1.15, m); C.append((.80 * g, .58 * g * lerp(.82, 1.06, m), .32 * g * lerp(.7, 1.1, m)))
        F = [[0, 1 + (k + 1) % n, 1 + k] for k in range(n)] + [[1 + j * n + k, 1 + j * n + (k + 1) % n, 1 + (j + 1) * n + (k + 1) % n, 1 + (j + 1) * n + k] for j in range(4) for k in range(n)]; K.tone = [rgb('#%02x%02x%02x' % tuple(int(clamp(v, 0, 1) * 255) for v in c)) for c in C]; K.soft(K.raw, P, F, 'tinted')
    fin(K, 'bh_pancakes', dist=.06, ground=-.002, angle=50)

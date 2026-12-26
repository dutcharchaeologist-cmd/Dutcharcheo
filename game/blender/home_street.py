"""Things in the street: sledge, barrow, baskets, yoke, fiddle, lantern."""
from home_kit import *

def wlathe(K, prof, n, M=None, mat='wicker', var=1.0, tile=.17):
    """Woven basket wall; the picture `wicker` repeats every 17 cm."""
    L = [0]; [L.append(L[-1] + math.dist(prof[j], prof[j - 1])) for j in range(1, len(prof))]; rep = max(1, round(max(r for r, y in prof) * math.tau / tile)); P, U = [], []
    for (r, y), l in zip(prof, L):
        for i in range(n + 1): a = i / n * math.tau; P.append((math.cos(a) * r, y, -math.sin(a) * r)); U.append((i / n * rep, l / tile))
    K.raw(P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(len(prof) - 1) for i in range(n)], mat, var, U, M)
def braid(K, R, y, r, n=30, M=None, hue='#b08a55'):
    """Twisted rim of a basket."""
    K.hue = rgb(hue)
    for q in (0, PI): K.tube([(lambda a, b: V(math.cos(a) * (R + math.cos(b) * r * .62), y + math.sin(b) * r * .62, math.sin(a) * (R + math.cos(b) * r * .62)))(i / n * math.tau, i / n * math.tau * round(R * 60) + q) for i in range(n + 1)], r * .62, 'tinted', 5, M=M, caps=False)
def basket(K, R, h, M=None, n=20):
    wlathe(K, [(0, .012), (R * .74, .008), (R * .80, .004), (R * .86, h * .25), (R * .95, h * .65), (R, h)], n, M); wlathe(K, [(R - .012, h), (R * .93, h * .6), (R * .84, h * .25), (R * .76, .018), (0, .016)], n, M, var=.7); braid(K, R - .004, h, .012, 34, M); braid(K, R * .80, .010, .010, 26, M)
def handles(K, R, h, M=T()):
    K.hue = rgb('#a57f4b')
    for s in (1, -1): K.tube([M @ V(s * (R + .012 * math.sin(a)), h - .01 + .055 * math.sin(a), -math.cos(a) * .055) for a in [i / 8 * PI for i in range(9)]], .0075, 'tinted', 6, caps=False)

@model
def sledge():
    K = H(51); G = -.30; zf = 0
    # runners, turned up in front where the iron ring sits
    for s in (1, -1):
        A = T(s * .40, 0, 0, 0, -PI / 2); K.poly([(-2.36, G + .055), (-2.30, G + .012), (-2.20, G), (-.42, G), (-.24, G + .025), (-.10, G + .10), (-.02, G + .22), (.0, G + .30), (-.06, G + .32), (-.11, G + .22), (-.20, G + .165), (-.36, G + .145), (-2.36, G + .145)], .085, 'oak', A, .010, .72, 2)
        K.bx(.05, .012, 1.92, 'iron', T(s * .40, G + .002, -1.28), .003, .7)
    K.bx(.90, .075, .075, 'oak', T(0, G + .285, -.055), .010, .74, n=3)
    for z in (-.42, -.98, -1.58, -2.20): K.bx(.90, .075, .10, 'oak', T(0, G + .18, z), .008, K.r.uniform(.62, .78), n=2)
    for x in (-.30, 0, .30): K.bx(.17, .032, 1.92, 'oak', T(x, G + .234, -1.31), .006, K.r.uniform(.7, .9), n=5, wob=.002)
    K.torus(.055, .009, 'iron', T(0, 0, .0, PI / 2, 0, 0), 16, 6); K.torus(.026, .008, 'iron', T(0, G + .285, -.012, 0, 0, PI / 2), 10, 5)
    for s in (1, -1): K.rod(V(s * .39, G + .165, -2.22), V(s * .39, G + .62, -2.30), .020, 'oak', .016, 7, var=.7)
    R, L = .285, .74; y = G + .25 + R
    for i, z in enumerate((-.66, -1.245, -1.83)): cask(K, T(K.r.uniform(-.02, .02), y, z, 0, 0, PI / 2) @ Matrix.Rotation(i * 1.3, 4, 'Y'), L, R, .235, 13, 3, 'oak', (.85, .72, .8)[i], bung=i != 1)
    for i, z in enumerate((-.952, -1.538)): cask(K, T(.02 * (1 - 2 * i), y + math.sqrt((2 * R) ** 2 - .293 ** 2), z, 0, 0, PI / 2) @ Matrix.Rotation(2 + i, 4, 'Y'), L, R, .235, 13, 3, 'oak', (.78, .9)[i])
    for z in (-.37, -2.12): K.bx(.80, .06, .06, 'oak', T(0, G + .28, z), .006, .6)
    # rope over the load, tight along the casks
    yt = y + math.sqrt((2 * R) ** 2 - .293 ** 2); q = R + .015; tn = (.858 * q, .513 * q); half = [(G + .20, -.395), (y - .10, -.66 + q * .97), (y + tn[1], -.66 + tn[0]), (yt + tn[1], -.952 + tn[0]), (yt + q * .87, -.952 + q * .48), (yt + q, -.952)]; path = half + [(yt + q, -1.245)] + [(a, -2.49 - b) for a, b in half[::-1]]
    for s in (.19, -.17): K.tube([V(s + .010 * math.sin(i * 1.7), a, b) for i, (a, b) in enumerate(path)], .0105, 'rope', 6); K.torus(.020, .010, 'rope', T(s, G + .235, -.385, 0, 0, PI / 2), 9, 5); K.tube([V(s, G + .235, -.375), V(s + .02, G + .14, -.36), V(s + .035, G + .07, -.375)], .009, 'rope', 5)
    done(K, 'sledge', tris=1900, ground=G, dist=.6, paint=worn(9, .3, 51))
@model
def hoop():
    K = H(52); n = 40; R = .4
    for a0, a1, q in ((0, 6.33, 0),): K.raw([(math.cos(a) * r, R + math.sin(a) * r, z) for i in range(n + 1) for a in [i / n * math.tau] for r, z in ((R, -.012), (R, .012), (R - .010, .014), (R - .010, -.014))], [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k][::-1] for i in range(n) for k in range(4)], 'oak', 1.0, [(i / n * R * 3.14, k * .012) for i in range(n + 1) for k in range(4)])
    K.bx(.07, .013, .030, 'oak', T(0, R + R * 1.0 - .004, 0), .003, .8); [K.lathe([(.003, 0), (.002, .002), (0, .002)], 5, 'iron', T(x, 2 * R + .002, 0)) for x in (-.022, .022)]; done(K, 'hoop', tris=330, dist=.1)
def fish(K, M, L, back, belly, seed, flat=.52):
    """Fish of length L with its head to +x, lying on its side: dark back, silver belly, forked tail."""
    r = random.Random(seed); n = 8; prof = [(0, .012), (.045, .048), (.13, .086), (.30, .112), (.50, .100), (.70, .062), (.86, .026), (.93, .022), (1.0, .030)]; bk, bl = rgb(back), rgb(belly); bend = r.uniform(-.10, .10); I = M.inverted(); q = lambda t, a, h: M @ V((.5 - t) * L, math.sin(a) * h * flat * (1 if t < .9 else .35) * L, math.cos(a) * h * L + bend * math.sin(t * 3) * L)
    K.vc = lambda p: (lambda l: tuple(lerp(x, y, ss(clamp(.52 + (l.z - bend * math.sin((.5 - l.x / L) * 3) * L) / L * 7, 0, 1))) * (.9 + .2 * noise3(np.array([[p.x, p.y, p.z]]), 90, seed)[0]) for x, y in zip(bl, bk)))(I @ p)
    K.soft(K.raw, [q(t, k / n * math.tau, h) for t, h in prof for k in range(n)], [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(prof) - 1) for k in range(n)], 'glazed')
    for s in (1, -1): f = [q(.985, 0, .03), q(.985, PI, .03), q(1.10, PI, .115), q(1.045, PI, .004), q(1.10, 0, .115)]; K.raw(f, [[0, 1, 3], [1, 2, 3], [0, 3, 4]] if s > 0 else [[3, 1, 0], [3, 2, 1], [4, 3, 0]], 'glazed', .8)
    K.vc = None; K.hue = rgb('#e2dcc4'); e = lambda u: M @ T((.5 - .105) * L, u * L, .012 * L + bend * .3 * L); K.lathe([(.0150 * L, 0), (.012 * L, .004 * L), (0, .005 * L)], 7, 'glazed', e(.038)); K.hue = (.008, .008, .01); K.lathe([(.0085 * L, 0), (0, .0025 * L)], 6, 'glazed', e(.0425))
@model
def basket_fish():
    K = H(53); R, h = .27, .24; basket(K, R, h); handles(K, R, h); r = K.r; K.hue = rgb('#7d8a86'); K.lathe([(R - .02, h * .72), (.12, h * .80), (0, h * .82)], 12, 'glazed')
    for i in range(10): a = i * 2.4 + r.uniform(-.2, .2); q = (.13 if i < 7 else .05) * r.uniform(.6, 1); L = r.uniform(.31, .37); fish(K, T(math.cos(a) * q, h * .86 + (.020 if i > 6 else 0) + .008 * (i % 3), math.sin(a) * q, r.uniform(-.15, .15), r.uniform(0, 6.28), r.uniform(-.10, .20)), L, ('#22404f', '#34494e', '#1f3643')[i % 3], ('#aeb8b8', '#bcbdb2')[i % 2], i)
    done(K, 'basket_fish', tris=2100, hold=('glazed',), ground=0, dist=.25)
def roll(K, M, s, hue):
    """Small round loaf with a cross cut into it."""
    c, dk, f = rgb(hue), tuple(x * .55 for x in rgb(hue)), rgb('#dcc08e'); I = M.inverted(); cr = lambda a, b: max(0, 1 - 4.2 * abs(math.sin(a * 2)) * math.cos(b)) if b > .42 else 0
    def col(p): l = I @ p; a, b = math.atan2(-l.z, l.x), math.asin(clamp(l.y / (s * .62), -1, 1)); q = noise3(np.array([[l.x, l.y, l.z]]), 90, 3)[0]; return tuple(lerp(lerp(x, y, clamp(l.y / s * 3 + .5, 0, 1)), z, cr(a, b) * .75) * (.85 + .3 * q) for x, y, z in zip(dk, c, f))
    K.vc = col; K.soft(K.grid, lambda u, v: (lambda a, b: M @ V(math.cos(a) * math.cos(b) * s, max(-.18, math.sin(b)) * s * .62 - .10 * s * cr(a, b), -math.sin(a) * math.cos(b) * s))(u * math.tau, lerp(-.35, PI / 2, v ** .85)), 13, 5, 'tinted', lambda q: q - M.translation); K.vc = None
@model
def basket_bread():
    from home_inn import loaf
    K = H(54); R, h = .26, .20; basket(K, R, h); r = K.r; K.hue = rgb('#e8dfca'); K.sheet(lambda u, v: (lambda a, q: V(math.cos(-a) * q, h * .60 + (.45 * h * max(0, (q / R - .55) / .45) if q < R * .98 else h * .45 - (q - R * .98) * 1.2) + .008 * math.sin(a * 9 + q * 20), -math.sin(-a) * q * 1.0))(u * math.tau, lerp(.02, R * 1.14, v)), 26, 6, 'dyed', None, .004, 1, False)
    for tube in (0,): K.hue = rgb('#a57f4b'); [K.tube([V(math.cos(a) * (R - .01), h - .01 + math.sin(a) * .24, d + .008 * math.sin(a * 9 + p)) for a in [i / 16 * PI for i in range(17)]], .0065, 'tinted', 6, caps=False) for d, p in ((-.008, 0), (.008, 3.1))]
    for i in range(6): a = i / 6 * math.tau + .3; roll(K, T(math.cos(a) * .135, h * .80, math.sin(a) * .135, r.uniform(-.15, .15), r.uniform(0, 6), r.uniform(-.15, .15)), r.uniform(.066, .076), ('#9a5c28', '#a96a30', '#84491f')[i % 3])
    roll(K, T(0, h * .85, 0), .072, '#8f5324'); roll(K, T(.055, h * 1.22, .02, .1, 1), .070, '#a5662d'); roll(K, T(-.060, h * 1.20, -.045, -.1, 2), .068, '#95592a'); loaf(K, T(-.02, h * 1.12, .075, .25, 1.45, .10), .115, .055, .066, 1); done(K, 'basket_bread', tris=1500, hold=('tinted',), ground=0, dist=.25)
@model
def yoke():
    K = H(55); n = 22; P = []; xs = [lerp(-.47, .47, i / n) for i in range(n + 1)]
    for x in xs:
        t = abs(x) / .47; y = .045 - .050 * t ** 2.2 + .012 * math.sin(t * 5); w = lerp(.085, .026, ss(t * 1.35)); hh = lerp(.020, .020, t); cut = .075 * max(0, 1 - (x / .115) ** 2) ** .8; zc = -.030 * (1 - t) - cut * .35; a, b = w - cut * .55, -w - 0; e = .008
        for z, q in ((a, -hh + e), (a, hh - e), (a - e, hh), (b + e, hh), (b, hh - e), (b, -hh + e), (b + e, -hh), (a - e, -hh)): P.append((x, y + q + .010 * (1 - t) * (1 if q > 0 else 1), zc + z))
    F = [[j * 8 + k, j * 8 + (k + 1) % 8, j * 8 + 8 + (k + 1) % 8, j * 8 + 8 + k] for j in range(n) for k in range(8)]; F += [list(range(8))[::-1], [n * 8 + k for k in range(8)]]; K.raw(P, [f[::-1] for f in F], 'oak', .95, [(P[i][0] / 2, i % 8 * .02) for i in range(len(P))])
    for s in (1, -1):
        x = s * .45; K.torus(.034, .0035, 'iron', T(x, -.014, 0, 0, 0, PI / 2), 12, 5); y = -.052
        for i in range(9): K.torus(.015, .0030, 'iron', T(x, y, 0, 0, i % 2 * PI / 2, 0) @ T(0, 0, 0, PI / 2) @ T(0, 0, 0, 0, 0, 0, (.62, 1, 1.15)), 6, 3); y -= .0268
        K.tube([V(x, y + .010, 0), V(x, y - .012, .008), V(x, y - .026, 0), V(x, y - .014, -.010)], .0038, 'iron', 5); y -= .022; top = y - .155; B = T(x, top - .27, 0)
        K.tube([V(x, top - .01 + math.sin(a) * .165, math.cos(a) * .146) for a in [i / 12 * PI for i in range(13)]], .0048, 'iron', 6)
        for i in range(14): a0, a1 = i / 14 * math.tau, (i + 1) / 14 * math.tau; K.raw([B @ V(math.cos(a) * r, h, -math.sin(a) * r) for r, h in ((.122, 0), (.146, .27), (.134, .27), (.128, .19)) for a in (a0, a1)], [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(3)], 'oak', K.r.uniform(.85, 1.15), [(h * .5 + i, q * .03 + i * .06) for h in (0, .135, .14, .17) for q in (0, 1)])
        for h, r in ((.045, .1265), (.205, .1405)): K.lathe([(r, h - .014), (r + .004, h - .013), (r + .0065, h + .013), (r + .002, h + .014)], 18, 'iron', B, .9)
        for a in (0, PI): K.bx(.030, .05, .012, 'iron', B @ T(0, .245, .146 * math.cos(a)), .003)
        K.lathe([(.122, .012), (0, .012)][::-1], 14, 'oak', B, .5); K.hue = rgb('#f2ecd8'); K.lathe([(.1292, .198), (.06, .1995), (0, .1995)], 16, 'glazed', B)
    done(K, 'yoke', tris=1250, dist=.2)
@model
def fiddle():
    K = H(56); half = [(0, 0), (.040, .001), (.078, .012), (.099, .038), (.1025, .070), (.092, .102), (.077, .122), (.0735, .130), (.063, .138), (.056, .158), (.0545, .180), (.058, .202), (.066, .218), (.0745, .226), (.0735, .234), (.0800, .250), (.0835, .280), (.076, .315), (.055, .342), (.028, .354), (0, .356)]; out = half + [(-x, y) for x, y in half[-2:0:-1]]; n = len(out); hue = rgb('#93481a')
    def plate_(z, up, m):
        P = []; F = []; R = ((1.0, 0), (.955, .0004), (.82, .005), (.55, .0105), (.25, .013))
        for q, h in R: P += [(x * q, .178 + (y - .178) * (1 - (1 - q) * .93), z + up * h) for x, y in out]
        P.append((0, .178, z + up * .0135))
        for j in range(len(R) - 1): F += [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for i in range(n)]
        F += [[(len(R) - 1) * n + i, (len(R) - 1) * n + (i + 1) % n, len(P) - 1] for i in range(n)]; K.hue = m; K.raw(P, F if up > 0 else [f[::-1] for f in F], 'glazed')
    plate_(.018, 1, tuple(x * 1.25 for x in hue)); plate_(-.018, -1, hue); K.hue = tuple(x * .8 for x in hue); ins = [(x * .965, .178 + (y - .178) * .982) for x, y in out]; K.raw([(x, y, z) for z in (-.0182, .0182) for x, y in ins], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'glazed')
    K.hue = rgb('#1c110a'); [K.raw([(x, y, z) for z in (.0178, .0186) for x, y in out], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'glazed')]
    zt = lambda x, y: .018 + .0135 * max(0, 1 - (x / .09) ** 2) * max(0, 1 - ((y - .178) / .19) ** 2) ** .7 + .0006
    for s in (1, -1): c = [(s * (.040 - .010 * math.sin((t - .5) * 5.4)), .150 + t * .062) for t in [i / 10 for i in range(11)]]; K.hue = (.006, .004, .003); K.tube([V(x, y, zt(x, y) - .0006) for x, y in c], lambda t: .0016 + .0008 * math.sin(t * PI) , 'glazed', 5); K.ball(.0034, 'glazed', T(c[0][0] + s * .003, c[0][1], zt(*c[0]) - .001), 6); K.ball(.0028, 'glazed', T(c[-1][0] - s * .003, c[-1][1], zt(*c[-1]) - .001), 6)
    K.hue = hue; K.tube([V(0, .345, -.004), V(0, .40, .006), V(0, .48, .007), V(0, .492, .006)], lambda t: .0135 - .002 * t, 'glazed', 9, sq=.8); K.bx(.022, .062, .020, 'glazed', T(0, .518, .000, -.12), .004); K.hue = rgb('#17100c'); K.poly([(-.0195, .245), (.0195, .245), (.0125, .490), (-.0125, .490)], .005, 'glazed', T(0, 0, .036, 0) @ T(0, 0, 0, .040), .0015); K.poly([(-.008, .008), (.008, .008), (.0185, .085), (.014, .098), (-.014, .098), (-.0185, .085)], .005, 'glazed', T(0, 0, .034), .0015)
    K.hue = rgb('#c79a5a'); K.poly([(-.021, 0), (-.012, 0), (-.007, .010), (.007, .010), (.012, 0), (.021, 0), (.019, .020), (.012, .026), (-.012, .026), (-.019, .020)], .004, 'glazed', T(0, .172, .0305, PI / 2), .0008); K.hue = rgb('#d8cba8')
    for i in range(4): x = -.0090 + i * .006; K.tube([V(x * 1.4, .092, .0375), V(x * 1.25, .172, .0585), V(x * .75, .492, .0275), V(x * .6, .515, .012)], .00055, 'glazed', 4)
    K.hue = hue; K.lathe([(0, -.012), (.012, -.012), (.0125, -.007), (.0085, -.005), (.0085, .005), (.0125, .007), (.012, .012), (0, .012)], 14, 'glazed', T(0, .563, -.004, 0, 0, PI / 2)); K.bx(.014, .03, .014, 'glazed', T(0, .548, -.009, .4), .004); K.hue = rgb('#17100c')
    for i, y in enumerate((.500, .513, .526, .539)): s = 1 if i % 2 else -1; K.rod(V(-s * .013, y, .002), V(s * .024, y, .002), .0028, 'glazed', n=6); K.lathe([(.003, 0), (.0085, .004), (.009, .010), (.004, .015), (0, .016)], 7, 'glazed', T(s * .024, y, .002, 0, 0, -s * PI / 2) @ T(0, 0, 0, 0, 0, 0, (1, 1, .55)))
    K.lathe([(.004, -.006), (.006, -.003), (.004, .002)], 8, 'glazed', T(0, 0, .0)); done(K, 'fiddle', tris=1200, dist=.10)
@model
def bow():
    K = H(57); K.hue = rgb('#5a2a14'); K.tube([V(0, .0, -.006), V(0, .10, -.012), V(0, .30, -.020), V(0, .50, -.018), V(0, .64, -.008), V(0, .69, .004)], lambda t: .0042 - .0013 * t, 'glazed', 8); K.poly([(.0, 0), (.022, -.002), (.026, .012), (.018, .045), (.0, .050)], .010, 'glazed', T(0, .035, -.008, 0, -PI / 2), .002); K.poly([(0, 0), (.020, -.012), (.022, -.004), (.004, .016)], .007, 'glazed', T(0, .680, .0, 0, -PI / 2), .001)
    K.hue = rgb('#ece3cc'); K.bx(.0075, .625, .0008, 'glazed', T(0, .370, .0135, .008), 0, grain=1); K.hue = rgb('#d9cfae'); K.lathe([(.0052, -.008), (.0056, 0), (.0045, .006), (0, .008)][::1], 8, 'glazed', T(0, -.006, -.006)); done(K, 'bow', tris=200, dist=.05)
@model
def rattle():
    K = H(58); K.lathe([(0, 0), (.013, .001), (.0155, .008), (.012, .020), (.0125, .06), (.0145, .10), (.012, .128), (.016, .134), (.016, .142), (.009, .146), (.009, .250), (.013, .254), (.010, .262), (0, .264)], 12, 'oak', None, .95)
    pts = [(lambda a, r: (math.cos(a) * r, math.sin(a) * r))(i / 24 * math.tau, .030 if i % 3 == 0 else .021 if i % 3 == 1 else .025) for i in range(24)]; K.poly(pts, .030, 'oak', T(0, .20, 0, -PI / 2), .001, .7)
    for y in (.166, .234): K.bx(.205, .014, .040, 'oak', T(.068, y, 0), .003, .95, 0, 2)
    K.bx(.030, .082, .040, 'oak', T(.156, .20, 0), .003, .85, 1); K.bx(.132, .034, .0045, 'oak', T(.082, .20, .0215, 0, .06), .001, 1.15, 0); [K.lathe([(.004, 0), (.003, .002), (0, .002)], 6, 'iron', T(x, .242, z)) for x in (.15, .162) for z in (-.01, .01)]; done(K, 'rattle', tris=400, dist=.08)
@model
def lantern_hand():
    K = H(59); n = 6; R = .066; y0, y1 = .032, .205; m = 'iron'
    K.lathe([(0, .002), (.074, 0), (.080, .005), (.080, .012), (.072, .018), (.072, .032), (.066, .034), (0, .034)], 18, m, None, 1.1); K.lathe([(.066, .203), (.076, .205), (.080, .212), (.080, .218), (.056, .246), (.036, .266), (.034, .286), (.040, .289), (.034, .300), (.014, .308), (0, .309)], 18, m, None, 1.1)
    for i in range(n): a = (i + .5) / n * math.tau; K.rod(V(math.cos(a) * .070, y0, math.sin(a) * .070), V(math.cos(a) * .070, y1, math.sin(a) * .070), .0040, m, n=5, var=1.1); K.hue = (.02, .015, .01); [K.lathe([(.005, 0), (.004, .0008), (0, .0008)], 6, 'tinted', T(math.cos(a + k * .5) * .046, .258, math.sin(a + k * .5) * .046, 0, 0, 0) @ T(0, 0, 0, 0, 0, 0)) for k in (0, 1)]
    K.lathe([(R, y0), (R + .0008, (y0 + y1) / 2), (R, y1)], 18, 'lamp'); K.torus(.0705, .0026, m, T(0, .118, 0), 18, 4, 1.1); K.torus(.030, .0032, m, T(0, .336, 0, PI / 2), 16, 6, 1.1); done(K, 'lantern_hand', tris=620, dist=.12)
def cabbage(K, M, r, seed):
    """Savoy cabbage: crinkled head with pale ribs, a few loose leaves around it."""
    R = random.Random(seed); I = M.inverted(); a0 = R.random() * 6; lo, hi, rib = rgb('#3b5a33'), rgb('#6c8f4d'), rgb('#a8bf85'); n, m = 13, 7
    def pt(u, v): a, b = u * math.tau, lerp(-.9, PI / 2, v); k = r * (.90 + .05 * math.sin(a * 3 + a0 + v * 5) + .035 * math.sin(a * 11 + v * 9) * math.cos(b)); return M @ V(math.cos(a) * math.cos(b) * k, r * .74 + math.sin(b) * k * .92, -math.sin(a) * math.cos(b) * k)
    def col(p): l = I @ p; a = math.atan2(-l.z, l.x); h = l.y / r / 1.6; q = noise3(np.array([[l.x, l.y, l.z]]), 70, seed)[0]; w = max(0, 1 - 5 * abs(math.sin(a * 2.5 + a0 + l.y * 9))) * .8 + .5 * max(0, q - .62) * 2.6; c = [lerp(x, y, clamp(h * 1.1 - .1 + (q - .5) * .9, 0, 1)) for x, y in zip(lo, hi)]; return tuple(lerp(x, y, clamp(w, 0, .75)) for x, y in zip(c, rib))
    K.vc = col; K.soft(K.grid, pt, n, m, 'tinted', lambda p: p - M @ V(0, r * .74, 0)); K.vc = None
    for i in range(4):
        a = i * math.tau / 4 + R.uniform(-.25, .25); top = R.uniform(1.35, 1.6); w = .92
        def leaf(u, v): b = lerp(.25, top, v); s = (u - .5) * 2 * w * math.sin(clamp(.25 + v * .85, 0, 1) * PI * .72) ** .8; q = r * (.98 + .40 * v ** 2 + .07 * math.sin(u * 15 + i) * v); p = math.sin(b) * q * (1 - .06 * s * s); return M @ V(math.cos(a + s) * p, max(.004, r * .78 - math.cos(b) * q), math.sin(a + s) * p)
        q = R.uniform(.8, 1); K.tone = [(lambda e: (min(1, (.50 + .42 * e) * q), min(1, (.60 + .36 * e) * q), min(1, (.46 + .40 * e) * q)))(max(math.exp(-((u - .5) / .10) ** 2) * (1.1 - v), .6 * v ** 6)) for v in (0, .333, .667, 1) for u in (0, .167, .333, .5, .667, .833, 1)]; K.sheet(leaf, 6, 3, 'cabbage', None, 0, 1.3, False)
def carrots(K, M, n, seed, hue='#c4611c'):
    R = random.Random(seed)
    for i in range(n): x, y = (i % 5 - 2) * .030 + R.uniform(-.006, .006), .018 + (i // 5) * .028; K.hue = tuple(q * R.uniform(.85, 1.1) for q in rgb(hue)); L = R.uniform(.17, .22); K.lathe([(.004, L), (.007, L * .7), (.013, L * .3), (.0165, .02), (.012, .003), (0, 0)][::-1], 6, 'tinted', M @ T(x, y, 0, PI / 2 + R.uniform(-.06, .06), R.uniform(-.12, .12))); K.hue = rgb('#4e6e2c'); [K.rod(M @ V(x, y, .004), M @ V(x + R.uniform(-.03, .03), y + R.uniform(-.005, .03), -R.uniform(.09, .15)), .0022, 'tinted', .0010, 4) for _ in range(3)]
@model
def barrow():
    K = H(60); yb = .36
    for s in (1, -1): K.tube([V(s * .12, .27, .78), V(s * .20, .30, .40), V(s * .27, .335, -.10), V(s * .30, .37, -.55), V(s * .30, .42, -.80), V(s * .30, .43, -.92)], lambda t: .026 - .007 * max(0, t - .75) * 4, 'oak', 8, var=.8); K.bx(.045, .37, .045, 'oak', T(s * .285, .185, -.40, .06), .006, .75, 1); K.bx(.03, .03, .30, 'oak', T(s * .28, .22, -.27, -.62), .004, .7)
    for i in range(4): K.bx(.125, .02, .78, 'oak', T(-.195 + i * .13, yb, -.10), .004, K.r.uniform(.7, .95), n=2)
    for s in (1, -1): [K.bx(.018, .115, .80, 'oak', T(s * (.275 + .040 * j), yb + .065 + j * .118, -.10, 0, 0, -s * .30), .004, K.r.uniform(.7, .95), n=2) for j in (0, 1)]; [K.bx(.022, .25, .035, 'oak', T(s * .318, yb + .115, z, 0, 0, -s * .30), .004, .7, 1) for z in (-.36, .16)]
    K.poly([(-.26, 0), (.26, 0), (.335, .24), (-.335, .24)], .018, 'oak', T(0, yb, -.50, .12), .004, .8, 0); K.poly([(-.26, 0), (.26, 0), (.335, .30), (-.335, .30)], .018, 'oak', T(0, yb, .30, -.18), .004, .8, 0)
    # wheel
    W = T(0, .235, .74, 0, 0, PI / 2); K.lathe([(.198, -.021), (.231, -.021), (.231, .021), (.198, .021), (.198, -.021)], 24, 'oak', W, .75); K.lathe([(.231, -.018), (.2355, -.017), (.2355, .017), (.231, .018)], 24, 'iron', W); K.lathe([(0, -.075), (.026, -.075), (.030, -.05), (.040, -.03), (.040, .03), (.030, .05), (.026, .075), (0, .075)], 12, 'oak', W, .7); K.rod(V(-.15, .235, .74), V(.15, .235, .74), .011, 'iron', n=7)
    for i in range(8): a = i / 8 * math.tau; K.tube([V(0, .235 + math.sin(a) * r, .74 + math.cos(a) * r) for r in (.03, .12, .20)], lambda t: .0125 - .004 * math.sin(t * PI), 'oak', 7, var=.85)
    for i, (x, y, z, r) in enumerate(((-.17, .02, .12, .105), (.05, .02, .15, .110), (.20, .03, -.04, .098), (-.05, .02, -.08, .108), (.02, .16, .05, .100))): cabbage(K, T(x, yb + y, z, K.r.uniform(-.25, .25), i * 1.3, K.r.uniform(-.25, .25)), r, i)
    carrots(K, T(.12, yb + .03, -.42, -.12, .25), 9, 4); K.hue = rgb('#d9cfc4')
    for i in range(6): x, z = -.05 + (i % 3) * -.07, -.30 - (i // 3) * .07; K.hue = rgb(('#e0d6cf', '#cfa9ae', '#d8c4c0')[i % 3]); K.lathe([(0, -.040), (.006, -.034), (.026, -.020), (.034, 0), (.030, .018), (.014, .028), (0, .029)], 10, 'tinted', T(x, yb + .065, z, K.r.uniform(-.6, .6), 0, K.r.uniform(-.6, .6))); K.hue = rgb('#5d7a35'); [K.rod(V(x, yb + .09, z), V(x + K.r.uniform(-.05, .05), yb + .16, z + K.r.uniform(-.05, .05)), .003, 'tinted', .0012, 4) for _ in range(2)]
    done(K, 'barrow', tris=3300, hold=('tinted',), ground=0, dist=.35, paint=worn(9, .3, 60))

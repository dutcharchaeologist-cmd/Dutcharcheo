"""The canal house, after Vermeer and De Hooch."""
from home_kit import *

def frame(K, w, h, prof, M, mat, var=1.0):
    """Picture-frame moulding round a rectangle of w x h (outside). prof = [(how far in from the edge, height)]."""
    c = ((-1, -1), (1, -1), (1, 1), (-1, 1)); P, U, F = [], [], []; L = 0
    for j, (i, z) in enumerate(prof):
        if j: L += math.dist(prof[j], prof[j - 1])
        for q in range(4):
            for x, y in (c[q], c[(q + 1) % 4]): P.append((x * (w / 2 - i), y * (h / 2 - i), z)); U.append(((x * (w / 2 - i) if q % 2 == 0 else y * (h / 2 - i)) / 2 + q * 1.7, L / 2 + q * .31))
    for j in range(len(prof) - 1): F += [[j * 8 + 2 * q, j * 8 + 2 * q + 1, j * 8 + 2 * q + 9, j * 8 + 2 * q + 8] for q in range(4)]
    K.raw(P, F, mat, var, U, M)
def twisted(K, M, y0, y1, r, turns, mat, n=9, rows=20):
    K.firm = True; K.soft(K.grid, lambda u, v: M @ V(*(lambda a, R: (math.cos(a) * R, lerp(y0, y1, v), -math.sin(a) * R))(u * math.tau, r * (1 + .26 * math.cos(2 * u * math.tau - turns * math.tau * v)))), n, rows, mat, None, 1, lambda u, v, p: (v * (y1 - y0) / 2, u * .1)); K.firm = False
def lion(K, M, s=1, mat='waxed', var=.8, tris=260):
    """Small carved lion's head, looking to +z."""
    b = [(0, .003, 0, .024), (0, -.010, .021, .0145), (0, -.001, .031, .0065), (0, -.022, .018, .0085), (.0135, -.007, .013, .0095), (-.0135, -.007, .013, .0095), (.0105, .0125, .0185, .0075), (-.0105, .0125, .0185, .0075), (.021, .026, .002, .0070), (-.021, .026, .002, .0070)] + [(math.cos(a) * .0285, .001 + math.sin(a) * .0305, -.007 + .006 * (i % 2), .0125) for i, a in enumerate([k / 12 * math.tau for k in range(12)])]
    K.firm = True; K.soft(K.blob, [(x * s, y * s, z * s, q * s) for x, y, z, q in b], mat, M, .0054 * s, tris, var); [K.ball(.0030 * s, 'dark', M @ T(q * .0100 * s, .0062 * s, .0262 * s), 5, .4) for q in (-1, 1)]; K.ball(.0042 * s, 'dark', M @ T(0, -.0165 * s, .0325 * s, 0, 0, 0, (1.5, .35, .8)), 5, .4); K.firm = False
def vase(K, M, prof, n=18, rep=1, var=1.0):
    """Delftware: the painted band is the lowest third of the picture `delft`."""
    L = [0]; [L.append(L[-1] + math.dist(prof[j], prof[j - 1])) for j in range(1, len(prof))]; P, U = [], []
    for (r, y), l in zip(prof, L):
        for i in range(n + 1): a = i / n * math.tau; P.append((math.cos(a) * r, y, -math.sin(a) * r)); U.append((i / n * rep, .006 + .321 * l / L[-1]))
    K.soft(K.raw, P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(len(prof) - 1) for i in range(n)], 'delft', var, U, M)
JAR = [(.054, 0), (.054, .02), (.078, .07), (.104, .135), (.108, .175), (.092, .22), (.056, .252), (.055, .27)]
LID = [(.068, .266), (.058, .295), (.030, .315), (.012, .322), (.018, .343), (0, .356)]
def lidded(K, M, n=12): vase(K, M, JAR, n); vase(K, M, LID, n)
def beaker(K, M, n=11): vase(K, M, [(.054, 0), (.042, .05), (.040, .11), (.050, .125), (.050, .15), (.040, .165), (.046, .22), (.074, .282), (.064, .28), (.038, .22)], n)

@model
def box_bed():
    K = H(31); z = .565; F = .042; oak = lambda *a, **k: K.bx(*a, **k)
    for x in (-1.06, 1.06): K.bx(.08, 2.30, F, 'waxed', T(x, 1.15, z), .005, .72, 1)
    for x in (-.60, .60): K.bx(.08, 1.50, F, 'waxed', T(x, 1.30, z), .005, .74, 1)
    for y, h in ((.055, .11), (.60, .08), (2.0, .08), (2.27, .06)): K.bx(2.04, h, F, 'waxed', T(0, y, z), .005, .72, 0, 2)
    for x in (-.60, 0, .60): K.bx(.07, .46, F, 'waxed', T(x, .335, z), .005, .7, 1); K.bx(.07, .20, F, 'waxed', T(x, 2.14, z), .005, .7, 1)
    for s in (1, -1): K.bx(.38, .06, F, 'waxed', T(s * .83, 1.31, z), .005, .72, 0); K.field(.38, .64, T(s * .83, .96, z), 'waxed', .05, .017, .64); K.field(.38, .62, T(s * .83, 1.65, z), 'waxed', .05, .017, .66)
    for x, w in ((-.83, .39), (-.30, .53), (.30, .53), (.83, .39)): K.field(w, .46, T(x, .335, z), 'waxed', .05, .017, .64); K.field(w, .20, T(x, 2.14, z), 'waxed', .035, .014, .66)
    K.mould(2.10, 1.16, [(0, 2.29), (.012, 2.30), (.016, 2.325), (.04, 2.35), (.05, 2.375), (.05, 2.40)], 'waxed', T(0, 0, -.01), .66); K.bx(2.18, .02, 1.17, 'waxed', T(0, 2.392, -.01), .003, .5); K.mould(2.13, 1.13, [(.02, 0), (.02, .07), (.008, .095), (0, .10)], 'waxed', None, .58)
    for s in (1, -1): K.bx(.024, 2.36, 1.13, 'waxed', T(s * 1.086, 1.19, -.03), .003, .62, 1)
    for i in range(5): K.bx(.425, 1.44, .02, 'waxed', T(-.85 + i * .425, 1.32, -.585), .003, K.r.uniform(.45, .6), 1)
    K.bx(2.15, .02, 1.1, 'waxed', T(0, 2.03, -.02), .003, .5); K.bx(2.15, .03, 1.1, 'waxed', T(0, .585, -.02), .003, .5)
    # doors, turned back against the front
    for s in (1, -1):
        A = T(s * .56, 1.30, z + .022) @ Matrix.Rotation(PI + 2.62 if s > 0 else -2.62, 4, 'Y'); w, h = .555, 1.31
        for x in (.035, w - .035): K.bx(.07, h, .028, 'waxed', A @ T(x, 0, 0), .004, .76, 1, 2)
        for y in (-h / 2 + .04, 0, h / 2 - .04): K.bx(w - .14, .08, .028, 'waxed', A @ T(w / 2, y, 0), .004, .74, 0)
        for y in (-.33, .33): K.field(w - .13, .55, A @ T(w / 2, y, .001), 'waxed', .05, .015, .68); K.field(w - .13, .55, A @ T(w / 2, y, -.001, 0, PI), 'waxed', .05, .015, .68)
        for y in (-.45, .45): K.bx(.22, .028, .036, 'iron', A @ T(.10, y, 0), .003, .7)
        K.lathe([(.006, 0), (.007, .012), (.015, .020), (.013, .030), (0, .033)], 8, 'brass', A @ T(w - .035, -.05, -.014 if s > 0 else .014, -PI / 2 if s > 0 else PI / 2))
    # bedding
    K.hue = rgb('#e9e0cc'); K.bx(2.08, .20, 1.03, 'dyed', T(0, .70, -.045), .06, .95, n=8, wob=.006)
    wr = lambda x, q: .010 * math.sin(x * 9 + 2.1 * math.sin(q * 5)) + .007 * math.sin(q * 14 + x * 4) + .005 * math.sin(x * 23 + q * 8)
    def blanket(u, v, x0=-.30, x1=1.03, up=0):
        x = lerp(x0, x1, u); s = lerp(0, 1.34, v); top = 1.02; q = s - top; ang = clamp(q / .10, 0, 1) * PI / 2; zz = -.55 + min(s, top) + .064 * math.sin(ang); yy = .835 + up + wr(x, s) * (1 if q < 0 else .4) - .064 * (1 - math.cos(ang)) - max(0, q - .10); return V(x + .012 * math.sin(s * 7 + u * 9), yy, zz + (0 if q < .1 else .010 * math.sin(x * 16 + s * 3)))
    K.hue = rgb('#7a2a20'); K.sheet(lambda u, v: blanket(1 - u, v), 18, 13, 'dyed', None, .012, 1, False); K.hue = rgb('#f3ecdd'); K.sheet(lambda u, v: blanket(1 - u, v, -.46, -.20, .014), 5, 15, 'dyed', None, .014, 1, False); K.hue = rgb('#d8cdb6'); K.sheet(lambda u, v: blanket(lerp(1.0, .955, 1 - u), v, -.46, -.20, .002) if False else blanket(.0 + .02 * u, v, -.202, -.199, lerp(.014, -.004, u)), 1, 15, 'dyed', None, .01, 1, False)
    K.lathe([(0, -.45), (.06, -.445), (.092, -.42), (.098, -.2), (.095, .1), (.097, .35), (.075, .44), (0, .45)], 11, 'dyed', T(-.86, .885, -.05, PI / 2), .95)
    pillow(K, T(-.70, .985, -.27, 0, .06, .62), .46, .56, .20); pillow(K, T(-.69, .985, .22, 0, -.09, .56), .46, .54, .20)
    K.rod(V(-.60, 1.935, z - .06), V(.60, 1.935, z - .06), .009, 'iron', n=6); wide = lambda t: (1 - .30 * ss(t / .55) + .16 * ss((t - .55) / .45), 0)
    for s in (1, -1): folds(K, min(s * .585, s * .30), max(s * .585, s * .30), .885, 1.945, z - .06, .026, 4.6, '#35523a', nu=24, nv=6, seed=3 + s, gather=wide, back=False)
    done(K, 'box_bed', tris=3000, ground=0, dist=.9, paint=worn(9, .24, 31))

def scroll(K, w, h, M, mat, var, nu=36, nv=7, d=.014):
    """Carved band: a waving stem with a curl and three leaves in every bend."""
    n = max(2, round(w / h / 1.5)); L = w / n; S = []
    for i in range(n * 2 + 1): S += [((i / 2) * L - w / 2 + t * L / 2, math.sin((i + t) * PI) * h * .20 * (1 if i % 2 == 0 else 1), h * .060) for t in np.linspace(0, 1, 7)]
    for i in range(n * 2):
        x, s = (i + .5) / 2 * L - w / 2, 1 if i % 2 else -1
        S += [(x + math.cos(a) * h * .25 * (1 - a / 9), s * h * .13 + math.sin(a) * s * h * .22 * (1 - a / 9), h * .055) for a in np.linspace(0, 5.2, 11)] + [(x, s * h * .13, h * .085)]
        S += [(x + dx * h + q * dx * h * .55, -s * h * (.16 + .20 * q), h * (.085 - .035 * q)) for dx in (-.30, 0, .30) for q in (0, .5, 1)]
    S = np.array(S)
    def f(u, v): x, y = (u - .5) * w, (v - .5) * h; q = float(np.max(np.exp(-((x - S[:, 0]) ** 2 + (y - S[:, 1]) ** 2) / (S[:, 2] ** 2) * .9))); e = min(1, min(u, 1 - u) * nu, min(v, 1 - v) * nv); return M @ V(x, y, d * q * e)
    K.firm = True; K.soft(K.grid, f, nu, nv, mat, M.to_3x3() @ V(0, 0, 1), var, lambda u, v, p: (u * w / 2, v * h / 2)); K.firm = False
@model
def kast():
    K = H(32); W, D, z0 = 1.57, .625, -.0625; f = z0 + D / 2; M0 = T(0, 0, z0)
    for x, z in ((-.70, .205), (0, .205), (.70, .205), (-.70, -.27), (.70, -.27)): K.lathe([(.035, 0), (.072, .010), (.098, .055), (.101, .088), (.088, .135), (.055, .162), (.045, .175), (.062, .192)], 12 if z > 0 else 7, 'ebony', T(x, 0, z))
    K.bx(W, 1.80, D, 'waxed', T(0, 1.10, z0), .004, .62, 1, 2)
    K.mould(W, D, [(0, .19), (.05, .192), (.055, .215), (.045, .235), (.022, .255), (.020, .265)], 'waxed', M0, .66); K.mould(W, D, [(.012, .262), (.012, .405)], 'waxed', M0, .74); K.mould(W, D, [(.012, .402), (.030, .412), (.05, .432), (.046, .452), (.025, .462), (0, .468)], 'ebony', M0, 1.1)
    for s in (1, -1):
        frame(K, .70, .115, [(0, 0), (0, .008), (.010, .012), (.016, .004)], T(s * .385, .334, f + .012), 'ebony'); K.field(.668, .083, T(s * .385, .334, f + .014), 'waxed', .018, .012, .82); [K.lathe([(.005, 0), (.006, .010), (.014, .018), (.012, .028), (0, .031)], 9, 'brass', T(s * .385 + q, .334, f + .026, PI / 2)) for q in (-.17, .17)]
        # door: frame with two cushions edged in ebony
        A = T(s * .385, 1.115, f + .012); w, h = .615, 1.27
        for x in (-1, 1): K.bx(.066, h, .028, 'waxed', A @ T(x * (w - .066) / 2, 0, 0), .004, .84, 1)
        for y in (-h / 2 + .034, 0, h / 2 - .034): K.bx(w - .132, .068, .028, 'waxed', A @ T(0, y, 0), .004, .82, 0)
        for y in (-.315, .315):
            B = A @ T(0, y, .006); frame(K, .487, .567, [(0, 0), (.002, .016), (.010, .022), (.020, .015), (.030, .024), (.040, .020), (.046, .008)], B, 'ebony', 1.15); K.field(.40, .48, B @ T(0, 0, .006), 'waxed', .075, .040, .92); frame(K, .20, .27, [(0, 0), (.001, .007), (.008, .011), (.016, .006)], B @ T(0, 0, .046), 'ebony', 1.15); K.field(.17, .24, B @ T(0, 0, .046), 'ebony', .02, .008, 1.3)
        C = Matrix.Translation((s * W / 2, 1.115, z0)) @ Matrix.Rotation(s * PI / 2, 4, 'Y')
        for y in (-.32, .32): frame(K, .50, .56, [(0, 0), (.002, .010), (.012, .014), (.022, .004)], C @ T(0, y, 0), 'waxed', .7); K.field(.456, .516, C @ T(0, y, .002), 'waxed', .05, .018, .72)
    for x in (-.735, 0, .735):
        z = f + .048; B = T(x, 0, z); K.bx(.105, .13, .085, 'waxed', T(x, .533, z - .012), .005, .8, 1); K.bx(.118, .016, .096, 'ebony', T(x, .604, z - .012), .003, 1.1, 0)
        K.lathe([(.040, .612), (.044, .625), (.034, .640), (.030, .652)], 12, 'ebony', B, 1.1); twisted(K, B, .652, 1.60, .0325, 3.4, 'ebony', 9, 24); K.lathe([(.030, 1.60), (.038, 1.612), (.030, 1.622), (.034, 1.64), (.050, 1.675), (.052, 1.69)], 12, 'waxed', B, .9); K.bx(.112, .022, .094, 'ebony', T(x, 1.70, z - .012), .003, 1.1, 0)
        K.bx(.105, .036, .06, 'waxed', T(x, 1.729, z - .022), .004, .8, 0)
    K.mould(W, D, [(0, 1.745), (.035, 1.750), (.05, 1.765), (.05, 1.785), (.025, 1.800), (.014, 1.806)], 'ebony', M0, 1.1); K.mould(W, D, [(.012, 1.80), (.012, 1.975)], 'waxed', M0, .74)
    for s in (1, -1): scroll(K, .60, .125, T(s * .372, 1.888, f + .013) @ T(0, 0, 0, 0, 0, 0, (s, 1, 1)), 'waxed', .92)
    for x in (-.735, 0, .735): K.bx(.12, .165, .05, 'waxed', T(x, 1.888, f + .030), .005, .78, 1); lion(K, T(x, 1.895, f + .060), 1.55, 'waxed', .98, 250)
    K.mould(W, D, [(.012, 1.970), (.028, 1.976), (.030, 1.995), (.022, 2.004), (.034, 2.030), (.055, 2.065), (.060, 2.095), (.060, 2.125), (.0645, 2.13), (.0645, 2.172), (.052, 2.2)], 'waxed', M0, .74); K.bx(W + .10, .012, D + .05, 'waxed', T(0, 2.194, z0 + .025), .002, .7)
    K.bx(.022, .045, .004, 'brass', T(.055, 1.12, f + .031), .002); K.torus(.012, .003, 'brass', T(.055, 1.105, f + .038, PI / 2), 9, 4)
    lidded(K, T(0, 2.2, .03, 0, 0, 0, 1.12)); [(beaker(K, T(s * .36, 2.2, .04, 0, s)), lidded(K, T(s * .66, 2.2, .03, 0, s * 2, 0, .88))) for s in (1, -1)]
    done(K, 'kast', tris=5000, ground=0, dist=.45, paint=worn(9, .22, 32))

@model
def table_carpet():
    K = H(33); hx, hz, y = .66, .42, .765
    for x in (-.53, .53):
        for z in (-.29, .29): K.lathe([(.030, 0), (.044, .01), (.044, .035), (.030, .05)], 9, 'waxed', T(x, 0, z), .7); K.bx(.075, .12, .075, 'waxed', T(x, .11, z), .006, .7, 1); K.lathe([(.032, .17), (.046, .185), (.028, .21), (.045, .27), (.062, .35), (.055, .43), (.028, .55), (.04, .60)], 10, 'waxed', T(x, 0, z), .7)
        K.bx(.042, .05, .52, 'waxed', T(x, .11, 0), .006, .75)
    K.bx(1.0, .05, .042, 'waxed', T(0, .11, 0), .006, .75); K.bx(2 * hx, .03, 2 * hz, 'waxed', T(0, y - .017, 0), .004, .5)
    # the carpet falls over the table
    nu, nv, w, d = 66, 50, 2.02, 1.52; r = np.random.default_rng(4); A = np.zeros((nv + 1, nu + 1, 3)); u, v = np.meshgrid(np.linspace(-w / 2, w / 2, nu + 1), np.linspace(d / 2, -d / 2, nv + 1)); A[..., 0] = u + .015; A[..., 2] = v + .01; A[..., 1] = y + .012 + .004 * r.random(u.shape)
    def hit(X):
        x, q, z = X[..., 0], X[..., 1], X[..., 2]; a, b = hx + .006, hz + .006; ins = (np.abs(x) < a) & (np.abs(z) < b) & (q < y + .004); up = np.where(ins, y + .004 - q, 9); sx = np.where(ins, a - np.abs(x), 9); sz = np.where(ins, b - np.abs(z), 9); m = np.minimum(np.minimum(up, sx), sz)
        k = ins & (m == up); q[k] = y + .004; k = ins & (m == sx) & (m < up); x[k] = np.sign(x[k]) * a; k = ins & (m == sz) & (m < up) & (m < sx); z[k] = np.sign(z[k]) * b
    X = drape(A, w / nu, d / nv, hit, 300, 7, .55); pick = lambda n, half, full, a, b: np.unique(np.r_[np.linspace(0, (full - 2 * half) / 2 / full * n, a), np.linspace((full - 2 * half) / 2 / full * n, n - (full - 2 * half) / 2 / full * n, b), np.linspace(n - (full - 2 * half) / 2 / full * n, n, a)].round(3))
    from scipy.ndimage import map_coordinates; ci, ri = pick(nu, hx, w, 7, 22), pick(nv, hz, d, 7, 6); g = np.meshgrid(ri, ci, indexing='ij'); Y = np.stack([map_coordinates(X[..., c], g, order=1) for c in range(3)], 2); n1, n2 = len(ci) - 1, len(ri) - 1
    K.cloth(Y, 'carpet', lambda a, b: (ci[round(a * n1)] / nu, ri[round(b * n2)] / nv), .007, 1, lambda p: p[1] < y - .02)
    # silver ewer, dish with fruit
    M = T(-.34, y + .006, -.05, 0, .5); K.lathe([(0, .003), (.044, 0), (.046, .006), (.030, .014), (.013, .024), (.016, .034), (.012, .044), (.028, .058), (.050, .090), (.054, .125), (.044, .160), (.026, .190), (.024, .215), (.034, .245), (.036, .250), (.030, .246), (.018, .212)], 20, 'silver', M); K.tube([M @ V(*p) for p in ((.031, .240, 0), (.066, .252, 0), (.090, .220, 0), (.084, .165, 0), (.056, .120, 0))], .0052, 'silver', 7, caps=False); K.poly([(0, 0), (.026, .016), (.030, .022), (0, .020)], .020, 'silver', M @ T(-.030, .228, 0, 0, PI), .004); K.lathe([(.035, .249), (.030, .262), (.012, .272), (.008, .284), (0, .288)], 16, 'silver', M)
    M = T(.20, y + .006, .04); vase(K, M, [(.055, 0), (.060, .006), (.056, .014), (.10, .034), (.155, .052), (.160, .056), (.152, .055), (.10, .040), (.05, .022), (0, .020)], 22, 2); fruit(K, M)
    M = T(-.02, y + .006, .24, 0, .4); lemon(K, M @ T(0, .024, 0, 0, 0, .2), True); K.poly([(-.085, -.006), (.03, -.008), (.055, 0), (.03, .007), (-.085, .006)], .002, 'steel', M @ T(.12, .006, .06, -PI / 2, .6), 0, 1.2); K.rod(M @ V(.052, .009, .108), M @ V(-.012, .010, .150), .0055, 'ebony', n=7)
    done(K, 'table_carpet', tris=2600, ground=0, dist=.5)
def lemon(K, M, peeled=False):
    K.hue = rgb('#e0b020'); K.lathe([(0, -.036), (.005, -.034), (.009, -.030), (.020, -.021), (.0245, 0), (.020, .020), (.009, .029), (.004, .034), (0, .035)], 11, 'glazed', M @ T(0, 0, 0, 0, 0, PI / 2))
    if peeled: K.hue = rgb('#d9a51c'); K.tube([M @ V(.030 + .030 * math.cos(t * 5.2) * (1 - t * .3) + t * .02, -.018 - .003 * t, .034 + .026 * math.sin(t * 5.2) + t * .02) for t in [i / 16 for i in range(17)]], .0065, 'glazed', 5, sq=.3)
def fruit(K, M):
    r = random.Random(8)
    for x, y, z, q, c in ((-.045, .066, .035, .036, '#a63a1e'), (.030, .068, .055, .034, '#b8772a'), (.070, .064, -.005, .035, '#96301c'), (-.020, .068, -.045, .036, '#b9892f'), (.010, .112, .008, .034, '#a8491f')): K.hue = rgb(c); K.lathe([(0, -.92 * q), (.45 * q, -.88 * q), (.88 * q, -.45 * q), (q, .05 * q), (.86 * q, .55 * q), (.45 * q, .84 * q), (.14 * q, .80 * q), (0, .68 * q)], 11, 'glazed', M @ T(x, y, z, r.uniform(-.5, .5), r.uniform(0, 6), r.uniform(-.5, .5))); K.rod(M @ V(x, y + q * .65, z), M @ V(x + .004, y + q * 1.15, z), .0014, 'dark', n=4)
    lemon(K, M @ T(-.085, .066, -.015, 0, 1.2, .3)); K.hue = rgb('#3b2140')
    for i in range(18): t = i / 18; a = r.uniform(0, 6.28); q = .026 * (1 - t * .6); K.ball(.0105, 'glazed', M @ T(.085 + t * .085 + math.cos(a) * q * .5, .083 - t * t * .055 + math.sin(a) * q * .7, .050 + math.sin(a * 1.7) * q), 5)
    for a, x, z in ((.3, .06, .09), (2.2, -.05, .095), (4.0, -.10, .03)): K.hue = rgb('#4a5f2c'); K.grid(lambda u, v: M @ T(x, .076, z, 0, a) @ V((u - .5) * .040 * math.sin(max(.02, v) * PI) ** .7, .010 * math.sin(v * 3) + .006 * abs(u - .5), v * .07), 2, 4, 'tinted', V(0, 1, 0))

@model
def chair_spanish():
    K = H(34); x, zf, zb = .212, .195, -.195
    lath = lambda M, h, n=9: K.lathe([(a * .021, b * h) for a, b in ((.7, 0), (1, .05), (.6, .11), (.95, .28), (1, .42), (.6, .80), (.55, .88), (1, .95), (.7, 1))], n, 'waxed', M, .6)
    for s in (1, -1):
        K.lathe([(.014, 0), (.022, .008), (.023, .024), (.016, .038)], 9, 'waxed', T(s * x, 0, zf), .6); K.bx(.042, .10, .042, 'waxed', T(s * x, .088, zf), .004, .6, 1); lath(T(s * x, .138, zf), .17); K.bx(.042, .15, .042, 'waxed', T(s * x, .383, zf), .004, .6, 1)
        K.bx(.042, .46, .042, 'waxed', T(s * x, .23, zb), .004, .58, 1); P = [(zb, .45), (zb - .012, .62), (zb - .040, .84), (zb - .070, 1.02)]
        for (z0, y0), (z1, y1) in zip(P, P[1:]): K.bx(.040, math.hypot(z1 - z0, y1 - y0) + .004, .038, 'waxed', T(s * x, (y0 + y1) / 2, (z0 + z1) / 2, math.atan2(z1 - z0, y1 - y0)), .004, .6, 1)
        K.bx(.046, .018, .046, 'waxed', T(s * x, 1.026, zb - .071), .004, .6, 0); K.ball(.020, 'waxed', T(s * x, 1.044, zb - .070, 0, 0, 0, (1, .9, 1)), 8, .6); lion(K, T(s * x, 1.075, zb - .064), 1.0, 'waxed', .80, 190)
        for y in (.09, .27): K.bx(.022, .030, .35, 'waxed', T(s * x, y, 0), .004, .6)
    K.bx(.385, .055, .020, 'waxed', T(0, .27, zf), .004, .62); scroll(K, .36, .046, T(0, .27, zf + .0095), 'waxed', .78, nu=26, nv=5, d=.007); K.bx(.385, .032, .020, 'waxed', T(0, .18, zb), .004, .58); K.bx(.385, .03, .022, 'waxed', T(0, .09, zf - .08), .004, .6)
    for z in (zf, zb): K.bx(.385, .055, .026, 'waxed', T(0, .43, z), .004, .58)
    for s in (1, -1): K.bx(.026, .055, .35, 'waxed', T(s * x, .43, 0), .004, .58)
    # leather over the seat and the back, brass nails along the edges
    def seat(u, v): a, b = u * 2 - 1, 1 - v * 2; e = max(abs(a), abs(b)); k = min(1, e / .86); f = (e - .86) / .14 if e > .86 else 0; X, Z = a / max(e, 1e-6) * k * .238, b / max(e, 1e-6) * k * .222; return V(X, .462 + .030 * (1 - (a * k / max(e, 1e-6)) ** 4) * (1 - (b * k / max(e, 1e-6)) ** 4) + .004 * math.sin(a * 5 + 1) * math.cos(b * 4) - .058 * f ** 1.2, Z)
    K.grid(seat, 14, 14, 'hide', None, 1.0, lambda u, v, p: (u * .24, v * .24))
    def back(u, v): a, b = u * 2 - 1, v * 2 - 1; y = .80 + b * .175; return V(a * .198, y, zb - .012 - .17 * (y - .62) / .4 * .33 + .020 + .010 * (1 - a ** 4) * (1 - b ** 4))
    K.grid(back, 8, 8, 'hide', None, 1.05, lambda u, v, p: (u * .2, v * .18)); K.grid(lambda u, v: back(1 - u, v) - V(0, 0, .026), 3, 5, 'hide', None, .8, lambda u, v, p: (u * .2, v * .18))
    for y in (.622, .978): K.bx(.385, .034, .024, 'waxed', T(0, y, zb - .012 - .14 * (y - .62) / .4 * .4), .004, .6)
    nail = lambda p: K.lathe([(.0060, 0), (0, .0042)], 5, 'brass', p)
    for i in range(13): a = -.224 + i * .0373; nail(T(a, .428, .2255, PI / 2)); [nail(T(s * .2415, .428, a * .93, 0, 0, -s * PI / 2)) for s in (1, -1)]
    for i in range(12): t = i / 11; p = back(0, 0); [nail(Matrix.Translation(back(a, b) + V(0, 0, .0004)) @ Matrix.Rotation(PI / 2 - .13, 4, 'X')) for a, b in ((lerp(.03, .97, t), .035), (lerp(.03, .97, t), .965), (.03, lerp(.035, .965, t)), (.97, lerp(.035, .965, t)))]
    done(K, 'chair_spanish', tris=1700, ground=0, dist=.35, paint=worn(9, .24, 34))

@model
def virginal():
    K = H(35); W, D, y0, h = 1.36, .46, .70, .205; g = rgb('#27352a')
    K.hue = g
    for z, l in ((-D / 2 + .008, W),): K.bx(l, h, .014, 'tinted', T(0, y0 + h / 2, z), .002)
    for s in (1, -1): K.bx(.014, h, D - .014, 'tinted', T(s * (W / 2 - .007), y0 + h / 2, 0), .002, grain=2)
    kx, kw = -.13, .72  # the keyboard sticks out of the front, left of the middle
    for a, b in ((-W / 2, kx - kw / 2), (kx + kw / 2, W / 2)): K.bx(b - a, h, .014, 'tinted', T((a + b) / 2, y0 + h / 2, D / 2 - .008), .002)
    K.bx(W, .016, D, 'waxed', T(0, y0 + .008, 0), .003, .7); K.bx(kw + .03, .016, .10, 'waxed', T(kx, y0 + .008, D / 2 + .04), .003, .7); [K.bx(.014, .085, .10, 'tinted', T(kx + s * (kw / 2 + .007), y0 + .045, D / 2 + .04), .002, grain=2) for s in (1, -1)]
    # keys: 27 white ones, dark ones in twos and threes
    n = 27; w = kw / n; zk = D / 2 - .02
    for i in range(n): x = kx - kw / 2 + (i + .5) * w; K.hue = rgb(('#e8dcc0', '#dfd2b4', '#ebe1c8')[i % 3]); e = .0007; K.raw([(x - w / 2 + e, y0 + .050, zk - .015), (x + w / 2 - e, y0 + .050, zk - .015), (x + w / 2 - e, y0 + .050, zk + .095), (x - w / 2 + e, y0 + .050, zk + .095), (x + w / 2 - e, y0 + .030, zk + .095), (x - w / 2 + e, y0 + .030, zk + .095)], [[0, 3, 2, 1], [3, 5, 4, 2]], 'glazed', 1, None, None, False)
    K.hue = rgb('#1c1512'); [K.bx(.0125, .013, .060, 'glazed', T(kx - kw / 2 + (i + 1) * w, y0 + .055, zk + .016), .002) for i in range(n - 1) if i % 7 in (0, 1, 3, 4, 5)]
    K.uvq = lambda P, r, var=1, M=None: K.raw(P, [[0, 1, 2, 3]], 'lidpaint', var, [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], M, False)
    PAP = (.005, .01, .995, .235); K.uvq([(kx - kw / 2, y0 + .045, zk - .016), (kx + kw / 2, y0 + .045, zk - .016), (kx + kw / 2, y0 + h - .012, zk - .018), (kx - kw / 2, y0 + h - .012, zk - .018)], (.0, .01, .62, .235))
    yb = y0 + .125; K.uvq([(-W / 2 + .012, yb, D / 2 - .035), (W / 2 - .012, yb, D / 2 - .035), (W / 2 - .012, yb, -D / 2 + .014), (-W / 2 + .012, yb, -D / 2 + .014)], (0, .245, 1, .49)); q = W / 2 - .0145
    K.uvq([(-q, yb, -D / 2 + .0155), (q, yb, -D / 2 + .0155), (q, y0 + h, -D / 2 + .0155), (-q, y0 + h, -D / 2 + .0155)], PAP); [K.uvq([(s * q, yb, s * D * .47), (s * q, yb, -s * D * .47), (s * q, y0 + h, -s * D * .47), (s * q, y0 + h, s * D * .47)], (.0, .01, .35, .235)) for s in (1, -1)]
    K.hue = rgb('#8f2a1c'); K.bx(W + .004, .012, D + .004, 'tinted', T(0, y0 + h - .003, 0), .003) if False else [K.bx(W, .010, .016, 'tinted', T(0, y0 + h, s * (D / 2 - .008)), .002) for s in (1, -1)] + [K.bx(.016, .010, D, 'tinted', T(s * (W / 2 - .008), y0 + h, 0), .002) for s in (1, -1)]
    K.bx(W - .10, .022, .040, 'waxed', T(.02, yb + .030, .03, 0, .10), .003, .6); [K.rod(V(-W / 2 + .06, yb + .014 + 0 * i, .12 - i * .021), V(W / 2 - .05, yb + .014, .06 - i * .016), .0007, 'brass', n=3, caps=False) for i in range(12)]
    # lid, open: painting inside
    A = T(0, y0 + h + .004, -D / 2 + .004, -.20); K.hue = g; K.bx(W + .02, D + .02, .012, 'tinted', A @ T(0, D / 2 + .01, -.007), .003, 1, 0); K.uvq([(-W / 2 + .02, .026, 0), (W / 2 - .02, .026, 0), (W / 2 - .02, D - .004, 0), (-W / 2 + .02, D - .004, 0)], (.004, .504, .996, .996), 1.0, A); frame(K, W + .016, D + .016, [(0, 0), (.001, .003), (.012, .005), (.020, .001)], A @ T(0, D / 2 + .01, -.001), 'ebony', 1.2)
    # stand with turned legs
    for x in (-W / 2 + .07, 0, W / 2 - .07):
        for z in (-.17, .17):
            if x or z > 0: K.lathe([(.026, 0), (.036, .008), (.036, .03), (.024, .05)], 9, 'waxed', T(x, 0, z), .55); K.bx(.052, .08, .052, 'waxed', T(x, .088, z), .005, .55, 1); K.lathe([(a * .030, lerp(.128, .60, b)) for a, b in ((.7, 0), (1, .04), (.6, .09), (.72, .2), (1.05, .36), (.95, .5), (.55, .8), (.5, .88), (.95, .94), (.7, 1))], 9, 'waxed', T(x, 0, z), .55); K.bx(.052, .06, .052, 'waxed', T(x, .625, z), .005, .55, 1)
    for z in (-.17, .17): K.bx(W - .10, .05, .024, 'waxed', T(0, .665, z), .004, .55, n=2)
    for x in (-W / 2 + .07, W / 2 - .07): K.bx(.024, .05, .34, 'waxed', T(x, .665, 0), .004, .55); K.bx(.032, .034, .30, 'waxed', T(x, .088, 0), .005, .6)
    K.bx(W - .18, .034, .032, 'waxed', T(0, .088, .17), .005, .6, n=2); done(K, 'virginal', tris=1700, ground=0, dist=.4)

@model
def mirror():
    K = H(36); frame(K, .60, .75, [(0, 0), (0, .022), (.006, .028), (.014, .024), (.020, .030), (.028, .027), (.038, .040), (.054, .046), (.068, .038), (.074, .028), (.082, .031), (.088, .024), (.096, .027), (.102, .012)], T(0, .375, 0), 'ripple', 1.0); K.raw([(-.20, .10, .013), (.20, .10, .013), (.20, .65, .013), (-.20, .65, .013)], [[0, 1, 2, 3]], 'mirror', 1.15, [(0, 0), (1, 0), (1, 1), (0, 1)], None, False)
    done(K, 'mirror', dist=.06)
@model
def map_wall():
    K = H(37); w, h = 1.45, 1.03; f = lambda u, v: V((u - .5) * w, .035 + v * h, .016 + .006 * math.sin(v * 5 + u * 3) * math.sin(v * PI) + .010 * (abs(u * 2 - 1) ** 6) * math.sin(v * PI)); K.raw([f(i / 12, j / 8) for j in range(9) for i in range(13)], [[j * 13 + i, j * 13 + i + 1, j * 13 + i + 14, j * 13 + i + 13] for j in range(8) for i in range(12)], 'wallmap', 1.12, [(i / 12, j / 8) for j in range(9) for i in range(13)])
    for y in (.026, 1.074):
        K.rod(V(-.727, y, .016), V(.727, y, .016), .0135, 'ebony', n=10)
        for s in (1, -1): K.lathe([(.0135, 0), (.020, .003), (.020, .007), (.010, .010), (.015, .017), (.010, .023), (0, .024)], 10, 'ebony', T(s * .726, y, .016, 0, 0, -s * PI / 2))
    for s in (1, -1): K.rod(V(s * .45, 1.085, .016), V(0, 1.10 + .10, .006), .0022, 'rope', n=4) if False else None
    done(K, 'map_wall', tris=330, dist=.10)
@model
def skirt_tiles():
    K = H(38); s = .13; K.box(1.04, .1295, .0088, 'plaster', T(0, .065, .0044), .0004, .8)
    for i in range(8): c, q, e = i % 4, i // 4, .004; a = .0007; x0, x1 = -.52 + i * s, -.39 + i * s; K.raw([(x0, 0, .0088), (x1, 0, .0088), (x1, s, .0088), (x0, s, .0088), (x0 + a, a, .010), (x1 - a, a, .010), (x1 - a, s - a, .010), (x0 + a, s - a, .010)], [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'delft', K.r.uniform(1.02, 1.12), [((c + (e if k in (0, 3) else 1 - e)) / 4, 1 - (q + (1 - e if k in (0, 1) else e)) / 3) for k in (0, 1, 2, 3, 0, 1, 2, 3)], None, False)
    done(K, 'skirt_tiles', dist=.05)
@model
def curtain_green():
    K = H(39); folds(K, -.29, .29, 0, 2.055, 0, .050, 5.4, '#2c4632', nu=42, nv=5, seed=9, thick=.007); K.rod(V(-.31, 2.085, 0), V(.31, 2.085, 0), .0075, 'iron', n=7)
    for i in range(7): K.torus(.0145, .0022, 'brass', T(-.27 + i * .09, 2.0745, 0, PI / 2, 0, 0) @ T(0, 0, 0, 0, 0, PI / 2 - .2), 10, 4)
    done(K, 'curtain_green', tris=820, dist=.12)
@model
def broom():
    K = H(40); r = K.r; K.tube([V(.004, .30, 0), V(0, .7, .004), V(-.004, 1.1, 0), V(0, 1.45, 0)], .0125, 'timber', 8, .0115, var=1.3)
    for i in range(44): a, q = r.uniform(0, 6.28), math.sqrt(r.random()); x, z = math.cos(a) * q, math.sin(a) * q; e = r.uniform(.0, .05) + .02 * q; K.hue = rgb(('#6b4a2c', '#583a22', '#7d5a36')[i % 3]); K.tube([V(x * .020, .56 - .04 * q, z * .020), V(x * .030, .40, z * .030), V(x * .070, .18, z * .060), V(x * .115 + r.uniform(-.01, .01), e, z * .085)], .0042, 'tinted', 4, .0016, caps=False)
    K.hue = rgb('#6b4a2c'); K.lathe([(.012, .575), (.022, .55), (.034, .40), (.052, .22), (.058, .10), (0, .09)][::-1], 9, 'tinted', None, .6); [K.torus(q, .0035, 'rope', T(0, y, 0, .06), 14, 4) for y, q in ((.50, .031), (.488, .032), (.40, .040), (.388, .041))]; done(K, 'broom', tris=520, dist=.15)
@model
def letter():
    K = H(41); K.hue = rgb('#e6d9ba'); w, h = .132, .086; K.sheet(lambda u, v: V((u - .5) * w, .0035 + .0025 * math.sin(u * PI) * math.sin(v * 2.4), (.5 - v) * h), 6, 4, 'tinted', None, .0030)
    K.sheet(lambda u, v: V((u - .5) * w * (1 - .02 * v), .0058 + .0042 * v * (1 + .5 * math.sin(u * 3)), (-.5 + v * .56) * h * 1), 6, 3, 'tinted', None, .0006, .97) if False else K.sheet(lambda u, v: V((.5 - u) * w * (1 - .03 * v), .0062 + .0030 * v ** 2 * (1 + .6 * math.sin(u * 3)), (-.498 + v * .58) * h), 6, 3, 'tinted', None, .0006, .98)
    r = K.r; K.hue = rgb('#8c1a14'); K.lathe([(.0095, 0), (.0100, .0012), (.0080, .0024), (.0062, .0017), (0, .0019)], 12, 'glazed', T(.002, .0088, .008, .05)); K.hue = rgb('#4a3726')
    for i, l in enumerate((.055, .070, .038)): x0 = -.045; K.raw([(x0, .0071, .0225 + i * .0068), (x0 + l, .0071, .0225 + i * .0068), (x0 + l, .0071, .0213 + i * .0068), (x0, .0071, .0213 + i * .0068)], [[0, 1, 2, 3]], 'tinted')
    done(K, 'letter', tris=150, dist=.02)
@model
def cradle():
    K = H(42); L = .92
    side = lambda s: Matrix.Translation((0, .37, s * .205)) @ Matrix.Rotation(s * .20, 4, 'X')
    for s in (1, -1):
        A = side(s)
        for y in (-.155, .155): K.bx(L - .06, .05, .024, 'waxed', A @ T(0, y, 0), .004, .78, 0, 2)
        for i in range(3): x = -.27 + i * .27; K.field(.225, .26, A @ T(x, 0, 0, 0, 0 if s > 0 else PI), 'waxed', .035, .010, .74); K.field(.225, .26, A @ T(x, 0, 0, 0, PI if s > 0 else 0), 'waxed', .035, .006, .66)
        for x in (-.135, .135): K.bx(.045, .26, .024, 'waxed', A @ T(x, 0, 0), .004, .76, 1)
        for x in (-L / 2 + .02, L / 2 - .02):
            h = .56 if x > 0 else .78; B = Matrix.Translation((x, .16, s * .165)) @ Matrix.Rotation(s * .20, 4, 'X'); K.bx(.042, h - .16, .042, 'waxed', B @ T(0, (h - .16) / 2, 0), .004, .72, 1, 2); K.lathe([(.012, 0), (.020, .008), (.012, .016), (.021, .032), (.018, .046), (0, .054)], 9, 'waxed', B @ T(0, h - .16, 0), .8)
    for x, h in ((L / 2 - .02, .34), (-L / 2 + .02, .34)): K.poly([(-.165, 0), (.165, 0), (.232, h), (-.232, h)], .022, 'waxed', T(x, .205, 0, 0, PI / 2), .004, .72, 1)
    # hood over the head end
    a = [(.262, .60), (.262, .69), (.235, .74), (.18, .785), (.09, .812), (-.09, .812), (-.18, .785), (-.235, .74), (-.262, .69), (-.262, .60)]; q = [(z * .935, y - (.016 if y > .7 else .008 if y > .65 else 0)) for z, y in a]; x0, x1 = -.445, -.135; m = len(a); per = [0]; [per.append(per[-1] + math.dist(a[i], a[i + 1])) for i in range(m - 1)]
    K.raw([(x, y, z) for z, y in a for x in (x0, x1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::-1] for i in range(m - 1)], 'waxed', .82, [(x / 2, p / 2) for p in per for x in (x0, x1)]); K.raw([(x, y, z) for z, y in q for x in (x0, x1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(m - 1)], 'waxed', .6, [(x / 2, p / 2) for p in per for x in (x0, x1)]); K.raw([(x1, y, z) for z, y in a] + [(x1, y, z) for z, y in q], [[i, i + 1, m + i + 1, m + i][::-1] for i in range(m - 1)], 'waxed', .95, [(p / 2, w) for w in (0, .01) for p in per])
    K.poly([(z, y) for z, y in a] , .018, 'waxed', T(-L / 2 + .022, 0, 0, 0, PI / 2), .003, .68, 0)
    for x in (-.30, .30): K.poly([(-.30, .075), (-.24, .030), (-.12, .006), (0, 0), (.12, .006), (.24, .030), (.30, .075), (.285, .10), (.20, .085), (.19, .20), (-.19, .20), (-.20, .085), (-.285, .10)], .034, 'waxed', T(x, 0, 0, 0, PI / 2), .005, .7, 0)
    K.bx(.86, .018, .33, 'waxed', T(0, .20, 0), .003, .6); K.hue = rgb('#e9e0cc'); K.bx(.82, .10, .34, 'dyed', T(0, .30, 0), .03, .95); pillow(K, T(-.26, .40, 0, 0, 0, .30), .24, .32, .12)
    K.hue = rgb('#8c3022'); K.sheet(lambda u, v: V(lerp(.40, -.14, 1 - u), .425 + .045 * math.sin(clamp(v, 0, 1) * PI) ** .5 + .008 * math.sin(u * 11 + v * 6) - .10 * max(0, abs(v * 2 - 1) - .8), (v - .5) * .43), 12, 10, 'dyed', None, .012, 1, False); K.hue = rgb('#f1ead9'); K.sheet(lambda u, v: V(lerp(-.08, -.17, 1 - u), .434 + .046 * math.sin(clamp(v, 0, 1) * PI) ** .5 - .10 * max(0, abs(v * 2 - 1) - .8), (v - .5) * .435), 3, 10, 'dyed', None, .012, 1, False)
    done(K, 'cradle', tris=1500, ground=0, dist=.4, paint=worn(9, .24, 42))
@model
def foot_warmer():
    K = H(43); w, h = .215, .185
    for s in (1, -1): K.bx(.014, h - .02, w, 'waxed', T(s * (w / 2 - .007), h / 2, 0), .003, .82, 2); K.bx(w - .03, .03, .012, 'waxed', T(0, .025, s * (w / 2 - .007)), .003, .8)
    K.bx(w - .03, h - .02, .012, 'waxed', T(0, h / 2, -w / 2 + .007), .003, .76, 0); K.bx(w - .03, .022, .012, 'waxed', T(0, h - .024, w / 2 - .007), .003, .8); K.bx(w + .012, .015, w + .012, 'waxed', T(0, h - .006, 0), .005, .95, 0); K.bx(w - .02, .010, w - .02, 'waxed', T(0, .012, 0), .002, .5)
    [K.bx(.020, .016, .020, 'waxed', T(x, .006, z), .004, .6) for x in (-.09, .09) for z in (-.09, .09)]
    for a, b, q in [(0, 0, .017)] + [(math.cos(i / 6 * math.tau) * .058, math.sin(i / 6 * math.tau) * .058, .012) for i in range(6)]: K.hue = rgb('#120b07'); K.lathe([(q, 0), (0, .0001)], 10, 'tinted', T(a, h + .0018, b), .5); K.torus(q + .0015, .0018, 'waxed', T(a, h + .0018, b), 10, 4, .8)
    K.hue = rgb('#8f4a26'); K.lathe([(.035, .020), (.044, .030), (.064, .080), (.068, .086), (.062, .084), (.045, .045)], 14, 'glazed'); K.lathe([(.061, .078), (.03, .088), (0, .090)], 10, 'ember', None, 1.0); K.tube([V(-.05, h + .001, 0), V(-.045, h + .045, 0), V(0, h + .062, 0), V(.045, h + .045, 0), V(.05, h + .001, 0)], .0035, 'brass', 6); done(K, 'foot_warmer', tris=560, ground=0, dist=.12, paint=worn(h - .004, .3, 43))

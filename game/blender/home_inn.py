"""The inn, after Jan Steen."""
from home_kit import *

@model
def inn_table():
    K = H(1)
    for z, w in ((-.265, .262), (.002, .266), (.268, .258)): K.bx(1.66, .045, w, 'waxed', T(0, .7375, z, 0, K.r.uniform(-.002, .002)), .008, .95, n=7, wob=.0012)
    for s in (1, -1):
        K.bx(.068, .047, .80, 'waxed', T(s * .866, .7365, 0), .008, .82, n=3); [K.lathe([(.007, 0), (.006, .002), (0, .002)], 6, 'dark', T(s * .866, .76, z), 1.4) for z in (-.3, -.1, .1, .3)]
    under(K, 1.46, .56, .715); done(K, 'inn_table', tris=950, ground=0, paint=worn(.76, .3))
@model
def inn_bench():
    K = H(2); K.bx(1.6, .042, .27, 'waxed', T(0, .459, 0), .010, .92, n=7, wob=.0015)
    for s in (1, -1): K.poly([(-.128, 0), (-.075, 0), (-.05, .055), (0, .08), (.05, .055), (.075, 0), (.128, 0), (.104, .2), (.118, .438), (-.118, .438), (-.104, .2)], .038, 'waxed', T(s * .62, 0, 0, 0, PI / 2), .005, .72, 1); K.bx(.05, .045, .022, 'waxed', T(s * .665, .20, 0), .004, .6)
    K.bx(1.34, .06, .024, 'waxed', T(0, .20, 0), .005, .66, n=2)
    for z in (.105, -.105): K.bx(1.5, .055, .02, 'waxed', T(0, .41, z), .004, .7, n=2)
    done(K, 'inn_bench', tris=330, ground=0, paint=worn(.48, .3, 2))
@model
def inn_stool():
    K = H(3); K.disc(.168, .036, 'waxed', T(0, .432, 0), 18, .007, .9)
    for i in range(3): a = i / 3 * math.tau + .5; c, s = math.cos(a), math.sin(a); K.tube([V(c * lerp(.105, .185, t), lerp(.43, 0, t), s * lerp(.105, .185, t)) for t in (0, .12, .3, .5, .75, 1)], lambda t: .0165 + .0075 * math.sin(min(1, t * 1.25) * PI), 'waxed', 8, var=.72)
    done(K, 'inn_stool', tris=260, ground=0, paint=worn(.45, .3, 3))
@model
def inn_bar():
    K = H(4); W, D, y = 2.6, .62, 1.05
    for z, w in ((-.158, .30), (.152, .315)): K.bx(W, .046, w, 'waxed', T(0, y - .023, z), .009, .95, n=8, wob=.001)
    K.mould(2.44, .50, [(.045, .905), (.045, .93), (.02, .95), (.045, .985), (.05, 1.004)], 'waxed', None, .62); K.mould(2.44, .50, [(.03, 0), (.03, .085), (.018, .105), (0, .115)], 'waxed', None, .55)
    for i in range(5): K.panel(.488, .80, T(-.976 + i * .488, .51, .235), 'waxed', .066, .034, .68, .045, .016)
    for s in (1, -1): K.panel(.50, .80, T(s * 1.205, .51, 0, 0, s * PI / 2), 'waxed', .07, .03, .66, .05, .016)
    for h, z, w in ((.12, -.02, .42), (.55, -.02, .42)): K.bx(2.36, .026, w, 'waxed', T(0, h, z), .004, .55, n=3)
    for x in (-.4, .4): K.bx(.03, .86, .40, 'waxed', T(x, .53, -.02), .004, .5, 1)
    # the cask, on a cradle, with a brass tap above a mug
    x = -.80; [K.poly([(-.17, 0), (.17, 0), (.17, .10), (.13, .115), (.09, .055), (0, .03), (-.09, .055), (-.13, .115), (-.17, .10)], .045, 'waxed', T(x + q, y, -.02, 0, PI / 2), .005, .55) for q in (-.14, .14)]
    cask(K, T(x, y + .235, -.02, 0, 0, -PI / 2), .50, .205, .17, 13, 3, 'oak', .8); tap(K, T(x + .24, y + .125, -.02)); tankard(K, T(x + .335, y, -.02, 0, .8), lid=False)
    for a, z, q, l in ((.02, -.06, 2.2, 1), (.17, -.13, 1, 1), (.29, -.03, 3.6, 0), (.92, .10, 5, 1)): tankard(K, T(a, y, z, 0, q), lid=bool(l))
    jug(K, T(.62, y, -.10, 0, 2.6, 0, 1.25)); jug(K, T(1.10, y, -.12, 0, .7), hue='#8d8478')
    for i in range(4): plate(K, T(-.30, y + i * .009, -.10), .115 - i * .003, 14)
    for a, h, f in ((-1.0, .565, 0), (-.78, .565, 1), (-.58, .565, 0), (-.1, .565, 1), (.12, .565, 1), (.62, .565, 0), (.9, .565, 0), (.7, .135, 0)):
        (tankard(K, T(a, h, -.08, 0, a * 9), 7) if f else jug(K, T(a, h, -.06, 0, a * 7, 0, 1.2), 8, ('#6d4527', '#83786a')[int(a * 10) % 2]))
    cask(K, T(-.1, .29, -.02, 0, 0, PI / 2), .40, .16, .13, 10, 2, 'oak', .7, bung=False)
    done(K, 'inn_bar', tris=2700, ground=0, dist=.5, paint=worn(1.05, .3, 4))
def tap(K, M):
    """Brass tap pointing to +x, turned key on top."""
    K.tube([M @ V(*p) for p in ((0, 0, 0), (.05, 0, 0), (.075, -.006, 0), (.086, -.03, 0))], lambda t: .0115 - .003 * t, 'brass', 8); K.lathe([(.011, -.016), (.013, 0), (.011, .016), (.006, .02), (.006, .034), (0, .036)], 8, 'brass', M @ T(.045, 0, 0)); K.bx(.006, .013, .034, 'brass', M @ T(.045, .038, 0), .002)
@model
def inn_shelf():
    K = H(5); W = 1.5
    for y, d in ((.20, .19), (.60, .17)): K.bx(W, .026, d, 'waxed', T(0, y, d / 2), .005, .78, n=4); K.bx(W - .04, .016, .012, 'waxed', T(0, y + .06, d - .02), .003, .7)
    for s in (1, -1): K.poly([(0, .04), (.05, 0), (.10, .03), (.19, .16), (.195, .24), (.12, .34), (.13, .46), (.175, .56), (.175, .64), (.10, .74), (.09, .84), (.03, .92), (0, .92)], .026, 'waxed', T(s * (W / 2 - .013), 0, 0, 0, -PI / 2), .004, .72, 1)
    K.bx(W - .05, .07, .02, 'waxed', T(0, .115, .012), .004, .66); K.bx(W - .05, .09, .02, 'waxed', T(0, .85, .012), .004, .66); K.mould(W, .02, [(0, .90), (.02, .93), (.03, .95), (0, .952)], 'waxed', T(0, 0, .02), .7)
    K.firm = True; [plate(K, T(-.56 + i * .275, .612 + r, .055, PI / 2 - .20), r, 16) for i, r in enumerate((.135, .125, .14, .13, .12))]; K.firm = False
    for i, (x, k) in enumerate(((-.60, 0), (-.40, 1), (-.20, 0), (.02, 2), (.22, 1), (.42, 0), (.60, 1))):
        if k == 0: jug(K, T(x, .213, .09, 0, 1 + i, 0, .98), 11, ('#75492a', '#8b8276', '#5f3d26')[i % 3])
        elif k == 1: tankard(K, T(x, .213, .09, 0, 2.2 + i), 10)
        else: K.hue = rgb('#93431f'); K.lathe([(0, .002), (.04, 0), (.05, .012), (.082, .06), (.086, .075), (.078, .072), (.045, .02), (0, .016)], 13, 'glazed', T(x, .213, .09))
    for i in range(6): x = -.55 + i * .22; K.tube([V(x, .115, .02), V(x, .112, .070), V(x, .096, .086), V(x, .088, .076)], .003, 'iron', 5); K.r.random() < .75 and tankard(K, T(x, .030, .088, 0, PI / 2 + .15, 0, .82), 9, False)
    done(K, 'inn_shelf', tris=1800, dist=.4, paint=worn(9, .3, 5))
def tilewall(K, M, nx, ny, s=.13, seed=1, plain=.0):
    """Tiles of 13 cm. The picture `delft` holds 4 x 2 tiles in its upper two thirds."""
    r = random.Random(seed)
    for j in range(ny):
        for i in range(nx):
            c, q = r.randrange(4), r.randrange(2); e = .004; u0, u1, v0, v1 = (c + e) / 4, (c + 1 - e) / 4, 1 - (q + 1 - e) / 3, 1 - (q + e) / 3; K.raw([(0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0)], [[0, 1, 2, 3]], 'delft', r.uniform(.93, 1.05), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], M @ T(i * s, j * s, r.uniform(0, .0012), r.uniform(-.008, .008), r.uniform(-.008, .008)), False)
@model
def hearth():
    K = H(6); W = 2.2
    K.box(1.9, 1.78, .09, 'brick', T(0, .89, -.305), 0, .8, cut=6); K.bx(2.2, .035, .70, 'stone', T(0, .0175, 0), .006, .62, n=4)
    for s in (1, -1):
        K.box(.18, 1.60, .50, 'brick', T(s * 1.0, .80, -.10), .004, .85); tilewall(K, T(s * .908, .036, .262 if s < 0 else -.258, 0, PI / 2 * -s), 4, 12, seed=3 + s); tilewall(K, T(-.905 if s < 0 else .515, .036, -.257), 3, 12, seed=8 + s)
        K.bx(.17, .16, .15, 'waxed', T(s * 1.0, .115, .245), .008, .6, 1); K.lathe([(.062, .19), (.070, .205), (.060, .225), (.052, .245), (.056, .7), (.050, 1.34), (.058, 1.355), (.052, 1.375), (.060, 1.40), (.074, 1.425)], 14, 'waxed', T(s * 1.0, 0, .245), .72); K.bx(.17, .045, .15, 'waxed', T(s * 1.0, 1.4475, .245), .006, .6, 0)
        K.bx(.10, .20, .52, 'waxed', T(s * 1.03, 1.57, .0), .006, .6, 2)
    K.bx(W, .20, .10, 'waxed', T(0, 1.57, .275), .007, .72, n=4); K.mould(2.10, .60, [(0, 1.665), (.015, 1.672), (.018, 1.70), (.04, 1.725), (.05, 1.75)], 'waxed', T(0, 0, 0), .66); K.bx(W, .032, .70, 'waxed', T(0, 1.766, 0), .007, .85, n=4)
    # frill: a gathered strip on the edge of the mantel, with a braid
    folds(K, -1.08, 1.08, 1.535, 1.745, .338, .0085, 25, '#6e2420', nu=76, nv=3, seed=6, thick=.004, back=False); K.hue = rgb('#c79a4a'); K.bx(2.17, .012, .008, 'dyed', T(0, 1.742, .349), .002)
    # hood
    a, b, f0, f1 = 1.02, .84, .13, .02; g = lambda p, q, r, s: K.grid(lambda u, v: V(*p).lerp(V(*q), u).lerp(V(*s).lerp(V(*r), u), v), 4, 3, 'plaster', None, .95, lambda u, v, w: ((w.x + w.z) / 2, w.y / 2)); g((-a, 1.78, f0), (a, 1.78, f0), (b, 2.6, f1), (-b, 2.6, f1))
    for s in (1, -1): (lambda l: g(*(l if s > 0 else [l[1], l[0], l[3], l[2]])))([(s * a, 1.78, f0), (s * a, 1.78, -.35), (s * b, 2.6, -.35), (s * b, 2.6, f1)])
    K.mould(1.66, .37, [(.01, 2.52), (.03, 2.545), (.05, 2.58), (.05, 2.6)], 'waxed', T(0, 0, -.165), .7)
    # iron fireback, firedogs with brass knobs, logs, embers
    K.poly([(-.31, 0), (.31, 0), (.31, .50), (.24, .55), (.16, .56), (.10, .64), (0, .67), (-.10, .64), (-.16, .56), (-.24, .55), (-.31, .50)], .025, 'iron', T(0, .036, -.243), .006, .5); K.torus(.15, .012, 'iron', T(0, .36, -.228, PI / 2), 18, 5, .55); K.bx(.50, .02, .014, 'iron', T(0, .12, -.228), .003, .5)
    for s in (1, -1): K.bx(.022, .024, .46, 'iron', T(s * .27, .135, -.02), .004, .8); K.tube([V(s * .27 + q * .10, .036, .20) for q in (-1, 1)], .012, 'iron', 6); K.tube([V(s * .27 - .10 * math.cos(a), .036 + .09 * math.sin(a), .20) for a in [i / 6 * PI for i in range(7)]], .011, 'iron', 6); K.lathe([(.011, .11), (.010, .24), (.018, .25), (.010, .262), (.011, .31), (.020, .318)], 8, 'iron', T(s * .27, 0, .20)); K.lathe([(.010, .318), (.026, .335), (.032, .355), (.024, .378), (.008, .386), (.009, .396), (0, .402)], 11, 'brass', T(s * .27, 0, .20)); K.rod(V(s * .27, .036, -.22), V(s * .27, .13, -.22), .01, 'iron', n=6)
    for i, (p, q, r) in enumerate((((-.40, .185, .07), (.38, .19, .04), .046), ((.42, .195, -.06), (-.36, .185, -.09), .050), ((-.30, .27, -.03), (.33, .265, .02), .040))): log(K, p, q, r, .55, 8, i)
    embers(K, T(0, .036, -.02), .36, .16, .055, 3)
    # pot on a ratchet hanger, beside the flames
    x = .665; K.rod(V(-.90, 1.60, -.02), V(.90, 1.60, -.02), .012, 'iron', n=6); K.bx(.028, .50, .008, 'iron', T(x, 1.34, -.02), .002); K.tube([V(x, 1.62, -.02), V(x + .02, 1.60, -.02), V(x, 1.585, -.02)], .006, 'iron', 5); K.rod(V(x + .022, 1.32, -.02), V(x + .022, .985, -.02), .006, 'iron', n=6); K.tube([V(x + .022, .985, -.02), V(x + .012, .955, -.02), V(x - .012, .955, -.02), V(x - .016, .975, -.02)], .006, 'iron', 6)
    K.lathe([(0, .56), (.075, .566), (.115, .60), (.130, .66), (.122, .72), (.104, .755), (.118, .775), (.114, .780), (.10, .768)], 15, 'iron', T(x, 0, -.02), .75); K.lathe([(.106, .772), (.07, .795), (.014, .805), (.016, .82), (0, .826)], 13, 'iron', T(x, 0, -.02), .9); K.tube([V(x + math.cos(a) * .118, .765 + math.sin(a) * .19, -.02) for a in [i / 10 * PI for i in range(11)]], .0055, 'iron', 6); [K.rod(V(x + math.cos(a) * .085, .585, -.02 + math.sin(a) * .085), V(x + math.cos(a) * .10, .515, -.02 + math.sin(a) * .10), .010, 'iron', .008, 6) for a in (.5, 2.6, 4.7)]
    for i, (x, r) in enumerate(((-.80, .125), (-.32, .14), (.32, .14), (.80, .125))): K.firm = True; plate(K, T(x, 1.783 + r * .985, .175, PI / 2 - .20), r, 15, 'pewter'); K.firm = False
    jug(K, T(-.56, 1.782, .235, 0, .4, 0, 1.0), 9); jug(K, T(0, 1.782, .225, 0, 2, 0, 1.15), 12, '#8d8478'); jug(K, T(.56, 1.782, .235, 0, 3, 0, 1.0), 9, '#6d4527')
    def soot(P, m): d = np.hypot(P[:, 0] / .62, np.maximum(0, P[:, 1] - .35) / 1.5); k = np.clip(1.15 - d, 0, 1) * (P[:, 2] < .02) * (P[:, 1] < 1.79) * (np.abs(P[:, 0]) < .9) * np.isin(m, ('brick', 'delft', 'stone')); return np.repeat((1 - .80 * k ** .8 * np.where(m == 'delft', .55, 1))[:, None], 3, 1)
    done(K, 'hearth', tris=3000, dist=.7, ground=0, paint=soot)
def embers(K, M, a, b, h, seed):
    """Low heap of glowing coals with an uneven edge, ash and black lumps on and around it."""
    r = random.Random(seed); n, m = 15, 4; e = [r.uniform(.78, 1.10) for _ in range(n)]; z = [[r.uniform(.75, 1.25) for _ in range(n)] for _ in range(m + 1)]
    pt = lambda k, j: M @ V(math.cos(k / n * math.tau) * a * e[k % n] * (1 - j / m), h * (1 - (1 - j / m) ** 2) ** .7 * (z[j][k % n] if j < m else 1), -math.sin(k / n * math.tau) * b * e[k % n] * (1 - j / m))
    K.raw([pt(k, j) for j in range(m + 1) for k in range(n + 1)], [[j * (n + 1) + k, j * (n + 1) + k + 1, (j + 1) * (n + 1) + k + 1, (j + 1) * (n + 1) + k] for j in range(m) for k in range(n)], 'ember', 1.1)
    for i in range(26): t, q = r.uniform(0, 6.28), math.sqrt(r.random()) * 1.08; x, w = math.cos(t) * q * a, math.sin(t) * q * b; s = r.uniform(.012, .030); K.hue = rgb(('#241f1d', '#8d857b', '#322825', '#5a524b')[i % 4]); K.bx(s * 1.5, s, s * 1.1, 'ember' if i % 6 == 0 else 'tinted', M @ T(x, h * max(0, 1 - q * q) ** .7 + s * .15, w, r.uniform(-.5, .5), r.uniform(0, 3), r.uniform(-.5, .5)), s * .3)
@model
def logs():
    K = H(7); K.hue = rgb('#8a8278')
    for i, (p, q, r) in enumerate((((-.36, .075, .10), (.34, .07, .13), .055), ((.37, .08, -.09), (-.33, .075, -.12), .058), ((-.30, .165, .06), (.32, .155, -.10), .050), ((.30, .17, .11), (-.26, .20, -.02), .045), ((-.16, .245, -.10), (.24, .235, .07), .040))): log(K, p, q, r, .5, 9, i + 10)
    embers(K, T(0, 0, 0), .33, .20, .075, 5); done(K, 'logs', tris=620, ground=0, dist=.35)
@model
def mug(): K = H(8); tankard(K, T(), 24); K.torus(.0475, .0014, 'pewter', T(0, .045), 24, 4); K.torus(.0462, .0014, 'pewter', T(0, .098), 24, 4); done(K, 'mug', tris=700, dist=.1)
@model
def jug_small():
    K = H(9); jug(K, T(), 24, '#8a5a30'); K.torus(.0305, .0022, 'glazed', T(0, .170), 24, 4); K.torus(.0288, .0018, 'glazed', T(0, .181), 24, 4)
    def tiger(P, m): n = noise3(P, 170, 3) * .6 + noise3(P, 70, 4) * .4; k = np.clip((n - .38) * 3.2, 0, 1)[:, None]; low = np.clip((.022 - P[:, 1]) / .015, 0, 1)[:, None]; return (np.array([.42, .36, .30]) * (1 - k) + np.array([1.35, 1.25, 1.1]) * k) * (1 - low) + np.array([1.2, 1.3, 1.5]) * low
    done(K, 'jug_small', tris=420, dist=.12, paint=tiger)
@model
def bowl_soup():
    K = H(10); K.hue = rgb('#96421f'); K.lathe([(0, .004), (.036, 0), (.040, .003), (.038, .009), (.066, .030), (.083, .054), (.086, .062), (.083, .064), (.077, .058), (.071, .044)], 24, 'glazed')
    for s in (1, -1): K.tube([V(s * (.080 + .020 * math.sin(a)), .054, math.cos(a) * .020) for a in [i / 6 * PI for i in range(7)]], .0045, 'glazed', 6, caps=False)
    K.hue = rgb('#a8782e'); r = K.r; K.lathe([(.0735, .0475), (.070, .0485), (.03, .049), (0, .0485)], 24, 'glazed');
    for i in range(20): a, q = r.uniform(0, 6.28), r.uniform(.008, .062); K.hue = rgb(('#c8641e', '#5d6f2a', '#d9c48a', '#b8452a', '#7e8a35')[i % 5]); (K.lathe([(.0065, 0), (.0065, .003), (0, .003)], 7, 'glazed', T(math.cos(a) * q, .0475, math.sin(a) * q, r.uniform(-.3, .3))) if i % 5 in (0, 3) else K.ball(.0038, 'glazed', T(math.cos(a) * q, .0485, math.sin(a) * q), 5))
    K.tube([V(.005, .046, .01), V(.045, .064, .022), V(.095, .092, .040), V(.128, .100, .050)], lambda t: .0040 - .0005 * t, 'pewter', 6, sq=.6); K.ball(.007, 'pewter', T(.130, .1005, .0507), 7); K.ball(.018, 'pewter', T(-.006, .047, .006, 0, 0, .3, (1.3, .32, .95)), 9); done(K, 'bowl_soup', tris=640, dist=.08)
@model
def bread():
    K = H(11); K.poly([(-.19, -.11), (.17, -.115), (.195, -.09), (.20, -.028), (.27, -.022), (.285, 0), (.27, .022), (.20, .028), (.195, .09), (.17, .115), (-.19, .11), (-.205, .08), (-.205, -.08)], .018, 'waxed', T(0, .009, 0, -PI / 2), .004, .95, 0)
    loaf(K, T(-.045, .018, -.015, 0, .12), .125, .078, .082, .55); K.hue = rgb('#e2c795'); loaf(K, T(.108, .018, .005, 0, .4, 0), .012, .070, .076, 1, True)
    K.poly([(-.10, -.010), (.05, -.012), (.075, -.004), (.08, .006), (-.10, .008)], .0022, 'steel', T(.03, .0195, .088, -PI / 2, .25), 0, 1.2); K.tube([V(-.068, .024, .113), V(-.115, .026, .125), V(-.165, .025, .138)], lambda t: .0075 + .0015 * math.sin(t * PI), 'dark', 8, sq=.8, var=1.6); done(K, 'bread', dist=.12, ground=0)
def loaf(K, M, a, b, h, cut=1, slice=False):
    """Farmhouse loaf: dark crust, floury scores on top. cut < 1 = the +x end was cut off and shows the crumb."""
    x1 = a * cut if not slice else a; crust, dark, fl = rgb('#93562a'), rgb('#5c3015'), rgb('#dcc195'); n, m = 17, 14; I = M.inverted(); sc = lambda x: max(0, math.sin((x / a) * 9.4 + .8)) ** .7
    def pt(u, w): x = lerp(-a, x1, u); k = math.sqrt(max(0, 1 - (x / a) ** 2)) ** .8 if not slice else 1; t = w * math.tau; y, z = math.sin(t), math.cos(t); y = max(y, -.28) if y < 0 else y; s = .009 * sc(x) * max(0, y) if not slice else 0; return M @ V(x, (h * .22 + h * .78 * y) * (.25 + .75 * k) - s if y > -.27 else 0, z * b * k * (1 + .03 * math.sin(x * 40)))
    def col(p): l = I @ p; q = noise3(np.array([[l.x, l.y, l.z]]), 60, 2)[0]; t = clamp((l.y / h - .35) * 2.2, 0, 1); c = [lerp(x, y, t) for x, y in zip(dark, crust)]; k = clamp(sc(l.x) * t * 1.0 - .38 + (q - .5) * .8, 0, .55) if not slice else 0; return tuple(lerp(x, y, k) * (.82 + .36 * q) for x, y in zip(c, fl))
    K.vc = col; K.soft(K.grid, lambda u, v: pt(u, v), n if not slice else 1, m, 'tinted', lambda c: c - M @ V(clamp((I @ c).x, -a * .6, a * .6), h * .4, 0))
    K.vc = lambda p: tuple(x * (.80 + .4 * noise3(np.array([[p.x, p.y, p.z]]), 160, 4)[0]) for x in rgb('#e4cb9c')); e = [pt(1, j / m) for j in range(m)]; K.raw(e, [list(range(m))], 'tinted', 1, None, None, False)
    if slice: e = [pt(0, j / m) for j in range(m)]; K.raw(e, [list(range(m))[::-1]], 'tinted', 1, None, None, False)
    K.vc = None
@model
def candle():
    K = H(12); K.lathe([(0, 0), (.066, 0), (.070, .004), (.066, .010), (.040, .022), (.020, .034), (.012, .044), (.015, .050), (.010, .058), (.010, .072), (.030, .078), (.050, .080), (.052, .084), (.048, .083), (.016, .083), (.010, .092), (.012, .102), (.009, .112), (.0135, .130), (.0175, .150), (.0185, .160), (.0135, .160), (.0125, .150)], 24, 'brass')
    K.hue = rgb('#efe0b8'); K.lathe([(.0110, .152), (.0112, .20), (.0108, .262), (.0112, .270), (.0095, .272), (.006, .268), (0, .267)], 14, 'glazed'); r = K.r
    for a, l in ((.6, .06), (2.4, .03), (3.6, .085), (5.1, .04)): K.tube([V(math.cos(a) * .0108, .270 - t * l, math.sin(a) * .0108) for t in (0, .5, 1)], lambda t: .0018 + .0016 * t, 'glazed', 6)
    K.tube([V(0, .266, 0), V(.0004, .276, 0), V(.0022, .283, 0)], .0011, 'black', 5); done(K, 'candle', tris=460, dist=.10)
@model
def flame():
    K = H(13); K.lathe([(0, 0), (.0042, .004), (.0066, .010), (.0070, .016), (.0055, .025), (.0030, .036), (.0010, .045), (0, .049)], 10, 'flame'); o = done(K, 'flame', ao=False)
@model
def chandelier():
    K = H(14); y = -.86; n = 24; K.lathe([(.395, y - .026), (.425, y - .026), (.428, y + .026), (.395, y + .026), (.392, y - .026)], n, 'waxed', None, .75)
    for a in (0, PI / 2): K.bx(.80, .05, .045, 'waxed', T(0, y, 0, 0, a), .006, .7, 0)
    K.lathe([(0, y - .09), (.02, y - .08), (.035, y - .055), (.028, y - .03), (.04, y - .02), (.04, y + .03), (.03, y + .05), (.022, y + .2), (.03, y + .22), (.0, y + .235)], 10, 'waxed', None, .75); K.torus(.022, .005, 'iron', T(0, y + .25, 0, PI / 2), 10, 5); K.rod(V(0, y + .27, 0), V(0, -.03, 0), .008, 'rope', n=6); K.lathe([(.03, -.004), (.02, -.02), (.008, -.03)], 8, 'iron')
    for i in range(3): a = i / 3 * math.tau + .3; K.rod(V(math.cos(a) * .41, y + .026, math.sin(a) * .41), V(0, y + .255, 0), .0035, 'iron', n=5)
    for i in range(6):
        a = i / 6 * math.tau; M = T(math.cos(a) * .41, y + .026, math.sin(a) * .41); K.lathe([(.008, 0), (.010, .012), (.036, .018), (.038, .022), (.014, .022), (.013, .042), (.011, .042)], 10, 'iron', M); K.hue = rgb('#efe0b8'); h = .13 + .012 * math.sin(i * 2.4); K.lathe([(.0112, .03), (.0110, h), (.007, h + .001), (0, h - .002)], 8, 'glazed', M); K.rod(M @ V(0, h, 0), M @ V(.001, h + .012, 0), .0011, 'black', n=4)
    done(K, 'chandelier', tris=760, dist=.3)
@model
def shuffle():
    K = H(15); L, W, y = 4.2, .70, .82
    for i in range(3): K.bx(L, .036, .215, 'birch', T(0, y - .018, (i - 1) * .2153), .0012, (.97, 1.0, .95)[i], n=2, jit=.02)
    for s in (1, -1): K.bx(L, .082, .027, 'waxed', T(0, y - .001, s * (W / 2 - .0135)), .006, .42, n=3)
    for i, x in enumerate((.14, .28, .42, .56, .80)): K.hue = rgb('#3a2417'); K.raw([(2.1 - x + a, y + .0004, b * .322) for a, b in ((-.0025, 1), (.0025, 1), (.0025, -1), (-.0025, -1))], [[0, 1, 2, 3]], 'tinted')
    for i in range(4):  # scores 4, 3, 2, 1 as notches
        for j in range(4 - i): K.raw([(2.1 - (.14 * i) - .07 + a, y + .0004, (j - (3 - i) / 2) * .03 + b) for a, b in ((-.02, .003), (.02, .003), (.02, -.003), (-.02, -.003))], [[0, 1, 2, 3]], 'tinted')
    for s in (1, -1): K.bx(L - .08, .09, .024, 'waxed', T(0, y - .085, s * .285), .004, .55, n=4)
    for i in range(5):
        x = -1.86 + i * .93; K.bx(.07, .075, .62, 'waxed', T(x, y - .073, 0), .006, .5)
        for s in (1, -1): K.bx(.075, .10, .075, 'waxed', T(x, .05, s * .24), .006, .5, 1); K.lathe([(.024, .10), (.036, .115), (.022, .15), (.034, .28), (.040, .40), (.030, .54), (.020, .64), (.033, .665), (.026, .71)], 7, 'waxed', T(x, 0, s * .24), .58)
        K.bx(.045, .05, .42, 'waxed', T(x, .06, 0), .005, .5)
    K.bx(3.72, .05, .045, 'waxed', T(0, .065, 0), .005, .5, n=4); done(K, 'shuffle', tris=1300, ground=0, dist=.5)
def disc(name, mat, seed):
    K = H(seed); K.lathe([(0, .0012), (.030, 0), (.0335, .0012), (.035, .0045), (.035, .0175), (.0335, .0208), (.031, .022), (.0285, .0215), (.0275, .0195), (.0255, .0195), (.0245, .0212), (.014, .0205), (.0125, .0188), (.0105, .0188), (.0095, .0205), (0, .0200)], 30, mat); done(K, name, tris=330, dist=.05)
@model
def disc_a(): disc('disc_a', 'brass', 16)
@model
def disc_b(): disc('disc_b', 'iron', 17)
@model
def inn_barrels():
    K = H(18); R, L = .30, .80; h = R + math.sqrt((2 * R) ** 2 - .305 ** 2) + .012
    for i, (x, y, a) in enumerate(((-.305, R, .3), (.305, R, 1.9), (.0, h, 4.0))): cask(K, T(x, y, 0, PI / 2, 0, 0) @ Matrix.Rotation(a, 4, 'Y'), L, R, .245, 15, 4, 'oak', (.82, .7, .78)[i]); tap(K, T(x, y - .13, L / 2 - .03, 0, -PI / 2)) if i == 2 else K.lathe([(.013, 0), (.011, .03), (0, .03)], 7, 'waxed', T(x, y - .13, L / 2 - .03, PI / 2), .5)
    for z in (-.26, .26): K.bx(1.20, .05, .07, 'waxed', T(0, .025, z), .006, .5); [K.poly([(0, 0), (.13, 0), (.13, .02), (0, .10)], .06, 'waxed', T(s * .60, .05, z, 0, 0 if s < 0 else PI) @ T(-.02 if s < 0 else -.02, 0, 0), .004, .6) for s in (-1, 1)]
    done(K, 'inn_barrels', tris=1350, ground=0, dist=.6)


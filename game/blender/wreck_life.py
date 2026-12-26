"""Life on the North Sea floor, measured from photographs. Fish swim towards +z; in the game a fish has its origin in the middle of its body."""
from wreck_kit import *
UP = A((0., 1., 0.))
def fish(K, rows, n=10, spot=None, mat='wksea', tone=None, z0=0., L=1.):
    """Body from sections: rows = [(z, middle, up, down, half width)], nose first. Picture: u from nose to tail, v from back to belly, the same on both sides."""
    a = np.linspace(0, TAU, n + 1); X = [[(w * math.sin(t) * (1 - .10 * math.cos(t) ** 2), c + (u if math.cos(t) > 0 else d) * math.cos(t), z) for t in a] for z, c, u, d, w in rows]; U = [[((z0 - z) / L, t / PI if t <= PI + 1e-6 else 2 - t / PI) for t in a] for z, *_ in rows]; K.spot = (spot, 0) if spot else None; K.skin(X, mat, U, tube=True, caps='', tone=tone); K.spot = None
def fin(K, base, tip, spot='fin', mat='wksea', hue=(1, 1, 1), th=.0006, uv=None):
    """Thin fin between two lines of points, seen from both sides."""
    b, t = A(base, float), A(tip, float); n = len(b); X = A([b, (b + t) / 2 + (t - b) * .02, t]); u = np.linspace(0, 1, n); U = [[(q, v) for q in u] for v in (.02, .5, .98)] if uv is None else uv; K.spot = (spot, 0) if spot else None; K.hue = hue; nrm = unit(np.cross(t[n // 2] - b[n // 2], b[-1] - b[0])); C = np.stack([np.tile(A(hue) * k, (n, 1)) for k in (.85, 1., 1.)]); K.skin(X + nrm * th, mat, U, tone=C); K.skin(X - nrm * th, mat, U, tone=C, flip=True); K.spot = None; K.hue = (1, 1, 1)
def eye(K, p, n, r, iris=(.55, .46, .24), k=8):
    a, b, n = frame(n); p = A(p, float); w = [i / k * TAU for i in range(k)]; ring = lambda q, h: [p + n * r * h + (a * math.cos(t) + b * math.sin(t)) * r * q for t in w]; V = [p + n * r * .50] + ring(.55, .42) + ring(1, .05); K.tone = [(.01, .01, .012)] + [(.012, .012, .014)] * k + [tuple(iris)] * k; F = [[0, 1 + i, 1 + (i + 1) % k] for i in range(k)] + [[1 + i, 1 + k + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k] for i in range(k)]; K.raw([tuple(v) for v in V], F, 'wksea', 1.)
def strip(K, X, tone, mat='wkweed', U=None): K.skin(X, mat, U, tone=tone)

@model
def eel():
    """0.70 m, eleven rings along z (z = -0.35 .. 0.35), origin in the middle of the body: bend it along z."""
    K = W(71); z = [.35, .342, .325, .30, .265, .20, .12, .03, -.06, -.15, -.235, -.31, -.35]; h = [.004, .0095, .014, .0175, .020, .0225, .024, .024, .0225, .019, .014, .008, .002]; w = [.005, .0095, .0125, .0145, .0165, .019, .020, .0195, .0175, .0135, .0085, .004, .001]; cy = [-.003, -.002, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; n = 10; a = np.linspace(0, TAU, n + 1); back, belly = A(rgb('#3a3a20')), A(rgb('#c9bf98')); T_ = []
    for zz in z: v = .5 - .5 * np.cos(a) ; k = noise3(np.stack([np.cos(a) * .02, np.sin(a) * .02, np.full(n + 1, zz)], -1), 60, 3)[:, None]; T_.append(mix(back, belly, st(v, .55, .82)) * (.8 + .4 * k))
    fish(K, [(zz, c, hh, hh * .95, ww) for zz, c, hh, ww in zip(z, cy, h, w)], n, tone=T_)
    zf = [.12, .03, -.06, -.15, -.235, -.31, -.352]; hh = np.interp(zf, z[::-1], h[::-1]); lf = [.002, .010, .013, .014, .015, .015, .004]; fc = (.085, .080, .035); fin(K, [(0, b - .002, q) for q, b in zip(zf, hh)], [(0, b + l, q - .010) for q, b, l in zip(zf, hh, lf)], None, hue=fc); zf2 = zf[2:]; hh2 = hh[2:]; fin(K, [(0, -b + .002, q) for q, b in zip(zf2, hh2)], [(0, -b - l, q - .010) for q, b, l in zip(zf2, hh2, (.002, .009, .012, .012, .004))], None, hue=(.20, .17, .09))
    for s in (-1, 1): eye(K, (s * .0112, .0058, .329), (s, .35, .25), .0042, (.42, .34, .12)); fin(K, [(s * .0150, -.002, .272), (s * .0155, -.009, .270)], [(s * .036, .002, .240), (s * .030, -.014, .238)], None, hue=(.10, .095, .045)); K.hue = (.03, .03, .02); K.line([(s * .0075, -.0035, .343), (s * .0122, -.0045, .326), (s * .0142, -.0035, .312)], .0009, 'wksea', 3, caps=''); K.hue = (1, 1, 1)
    done(K, 'eel', ground=None, dist=.05, sand=None)
@model
def cod():
    """0.60 m with tail; three fins on the back, two below, a barbel on the chin."""
    K = W(72); L = .52; S = [(0, -.012, .010, .010, .009), (.03, -.010, .021, .020, .020), (.08, -.006, .032, .031, .030), (.15, -.002, .044, .044, .039), (.23, 0, .053, .054, .045), (.32, 0, .058, .063, .046), (.43, 0, .055, .062, .042), (.55, 0, .045, .049, .034), (.68, .001, .033, .035, .024), (.80, .002, .023, .024, .015), (.91, .002, .0165, .017, .009), (1, .002, .0175, .018, .005)]; zf = lambda t: .30 - t * L; fish(K, [(zf(t), c, u, d, w) for t, c, u, d, w in S], 12, 'cod', z0=.30, L=L)
    K.spot = None; top = lambda t: float(np.interp(t, [s[0] for s in S], [s[1] + s[2] for s in S])); bot = lambda t: float(np.interp(t, [s[0] for s in S], [s[1] - s[3] for s in S])); hue = (.78, .74, .62)
    def back(t0, t1, h, sg=1, lean=.05, k=5, prof=(.55, 1, .86, .6, .25)): t = np.linspace(t0, t1, k); b = [(0, (top(q) - .004 if sg > 0 else bot(q) + .004), zf(q)) for q in t]; fin(K, b, [(0, p[1] + sg * h * e, p[2] - lean * e * .7) for p, e in zip(b, prof)], hue=hue)
    back(.28, .42, .062, prof=(.35, 1, .85, .55, .2)); back(.445, .67, .055, prof=(.8, 1, .75, .5, .25)); back(.695, .89, .042, prof=(.8, 1, .8, .55, .3)); back(.50, .70, .045, -1, prof=(.75, 1, .75, .5, .25)); back(.72, .89, .038, -1, prof=(.8, 1, .8, .55, .3))
    b = [(0, y, zf(1) + .004) for y in (.019, .010, .002, -.007, -.016)]; fin(K, b, [(0, .064, zf(1) - .070), (0, .034, zf(1) - .074), (0, .002, zf(1) - .072), (0, -.031, zf(1) - .074), (0, -.061, zf(1) - .070)], hue=(.66, .62, .50))
    for s in (-1, 1):
        fin(K, [(s * .0445, .012, zf(.255)), (s * .0455, .002, zf(.262)), (s * .0445, -.008, zf(.258))], [(s * .066, .016, zf(.255) - .070), (s * .072, -.006, zf(.26) - .078), (s * .066, -.022, zf(.255) - .058)], hue=(.80, .75, .60)); fin(K, [(s * .020, -.052, zf(.21)), (s * .026, -.050, zf(.235))], [(s * .030, -.084, zf(.24) - .022), (s * .034, -.070, zf(.25) - .030)], hue=(.95, .92, .82)); eye(K, (s * .0292, .0085, zf(.088)), (s, .28, .16), .0108, (.62, .54, .30))
    K.hue = (.75, .70, .56); K.line([(0, -.030, zf(.055)), (0, -.043, zf(.052)), (0, -.052, zf(.062))], [.0022, .0014, .0005], 'wksea', 4, caps='', up=(1, 0, 0)); K.hue = (1, 1, 1); done(K, 'cod', ground=None, dist=.10, sand=None)
@model
def herring_fish():
    K = W(73); L = .205; S = [(0, 0, .003, .004, .003), (.09, .001, .012, .014, .0085), (.24, .001, .0205, .024, .0125), (.45, .001, .0215, .026, .0125), (.70, .001, .014, .016, .008), (.92, .001, .0065, .007, .003), (1, .001, .0065, .007, .0012)]; zf = lambda t: .115 - t * L; fish(K, [(zf(t), c, u, d, w) for t, c, u, d, w in S], 6, 'herring', 'herring', z0=.115, L=L); g = (.36, .42, .44); uv = [[(.3 + .1 * i, .08) for i in range(3)]] * 2
    def flat(P, hue): K.spot = ('herring', 0); K.hue = hue; m = len(P); K.raw(P, [list(range(m))], 'herring', 1, [(.5, .06)] * m); K.raw([(p[0] + .0004, p[1], p[2]) for p in P], [list(range(m))[::-1]], 'herring', 1, [(.5, .06)] * m); K.spot = None; K.hue = (1, 1, 1)
    e = zf(1) + .003; flat([(0, .006, e), (0, .001, e), (0, .001, e - .014), (0, .026, e - .036)], (1.4, 1.35, 1.2)); flat([(0, .001, e), (0, -.005, e), (0, -.024, e - .036), (0, .001, e - .014)], (1.4, 1.35, 1.2)); flat([(0, .021, zf(.44)), (0, .036, zf(.50)), (0, .018, zf(.58))], (1.4, 1.35, 1.2)); flat([(0, -.013, zf(.74)), (0, -.020, zf(.78)), (0, -.008, zf(.88))], (1.6, 1.55, 1.4)); done(K, 'herring_fish', ground=None, dist=.05, sand=None)
@model
def flounder():
    """0.35 m, right side up as it lies on the sand: origin under the body, nose to +z. The rim is thin, so that it can ripple."""
    K = W(74); zs = np.linspace(.150, -.128, 15); half = lambda z: .092 * max(0, 1 - abs((z - .012) / .142) ** 2.3) ** .62 + .004; hs = lambda z: .030 * max(0, 1 - abs((z - .045) / .185) ** 2.2) ** .8 + .003; uvs = np.linspace(-1, 1, 13); X, U = [], []
    for z in zs:
        w = half(z); row = []
        for u in uvs: a = abs(u); body = max(0, 1 - (a / .80) ** 2.2) ** .75; y = .004 + hs(z) * body + (.0045 * math.sin(z * 190 + (3 if u > 0 else 0)) * st(a, .82, 1) if a > .8 else 0); row.append((u * w, y, z))
        X.append(row); U.append([((.150 - z) / .345 * .985 + .005, .5 + u * w / .205) for u in uvs])
    K.spot = ('flounder', 0); X = A(X); K.skin(X, 'wksea', U, flip=True); K.spot = None; K.hue = (.62, .60, .55); K.skin(X * A((1, 0, 1)) + A((0, .001, 0)), 'wksea', None, flip=False); K.hue = (1, 1, 1)
    K.spot = ('flounder', 0); b = [(x, .007, -.124) for x in (-.017, -.008, 0, .008, .017)]; t = [(-.036, .004, -.178), (-.018, .007, -.186), (0, .006, -.188), (.018, .008, -.186), (.036, .004, -.178)]; K.skin([b, [tuple((A(p) + A(q)) / 2 + A((0, .003, 0))) for p, q in zip(b, t)], t], 'wksea', [[(.79 + .1 * v, .30 + .1 * i) for i in range(5)] for v in (0, 1, 2)], flip=True)
    K.skin([[(.030, .030, .052), (.036, .028, .040)], [(.050, .026, .040), (.052, .024, .022)], [(.066, .021, .030), (.064, .020, .012)]], 'wksea', [[(.8, .1), (.8, .2)], [(.86, .1), (.86, .2)], [(.92, .1), (.92, .2)]], flip=True); K.spot = None
    for x, z in ((.020, .112), (-.010, .118)): y = .004 + hs(z) * .93; K.ball2((x, y, z), (.0105, .0085, .0115), 'wksea', 8, 4, tone=[[A((.20, .165, .09))] * 9] * 5); eye(K, (x + .001, y + .0066, z + .001), (.25 if x > 0 else -.15, 1, .1), .0056, (.62, .50, .20))
    K.hue = (.06, .05, .03); K.line([(.012, .0085, .150), (.022, .0110, .143), (.027, .0125, .132)], .0016, 'wksea', 4); K.hue = (1, 1, 1); done(K, 'flounder', ground=0, dist=.08, sand=None)

@model
def crab():
    """Shore crab, shell 8 cm wide, walking pose, eyes to +z, feet on y = 0."""
    K = W(75); y0 = .028; pts = [(0, .0290), (.0045, .0300), (.0090, .0282), (.0120, .0288), (.0165, .0262), (.0205, .0268), (.0235, .0245), (.0275, .0240), (.0290, .0200), (.0335, .0185), (.0345, .0140), (.0385, .0115), (.0380, .0065), (.0405, .0030), (.0370, -.0030), (.0330, -.0110), (.0270, -.0190), (.0190, -.0245), (.0100, -.0265), (0, -.0270)]; O = pts + [(-x, z) for x, z in pts[-2:0:-1]]; m = len(O); X, U = [], []
    for s, h in ((.02, .0162), (.35, .0156), (.66, .0128), (.88, .0070), (1., .0)): X.append([(x * s, y0 + h + (.0012 * math.sin(x * 260) * math.sin(z * 260 + 1) if .2 < s < .9 else 0), z * s) for x, z in O + O[:1]]); U.append([(.5 + x * s / .084, .5 - (z * s - .0015) / .062) for x, z in O + O[:1]])
    K.spot = ('crab', 0); K.skin(X, 'wksea', U); K.spot = None; K.hue = A((.42, .36, .20)) * .8; K.hue = tuple(K.hue); K.skin([[(x * s, y0 + h, z * s) for x, z in O + O[:1]] for s, h in ((1, 0), (.80, -.0095), (.45, -.0125), (.02, -.0125))], 'wksea'); g0, g1, tip = A((.17, .18, .095)), A((.26, .23, .11)), A((.16, .10, .05))
    X = A(X); K.f and None
    def leg(P, r, tn): K.line(P, r, 'wksea', 5, caps='b', tone=[[t_] * 6 for t_ in tn])
    for s in (-1, 1):
        for i, (ang, reach, lift, fwd) in enumerate(((.52, .056, .020, .012), (.12, .062, .023, .004), (-.30, .060, .021, -.006), (-.78, .050, .016, -.012))):
            c, q = math.cos(ang), math.sin(ang); wob = K.q.uniform(-.004, .004); b = A((s * .0285 * (c * .5 + .5), y0 - .006, .010 - i * .0095)); k1 = b + A((s * c * reach * .46, lift * .55 + wob, q * reach * .46)); k2 = b + A((s * c * reach * .80, -.004, q * reach * .80 + fwd * .4)); e = b + A((s * c * reach * 1.02, 0, q * reach * 1.02 + fwd)); e[1] = .0; leg([b, (b + k1) / 2 + A((0, .001, 0)), k1, (k1 + k2) / 2, k2, (k2 + e) / 2 + A((0, -.001, 0)), e], [.0034, .0042, .0031, .0032, .0024, .0017, .0004], [g0, g1, g0, g1, g0, tip * 1.5, tip])
        big = 1.12 if s > 0 else .98; b = A((s * .026, y0 - .004, .016)); k1 = A((s * .046, y0 + .002, .027)); k2 = A((s * .043, y0 - .004, .043)); leg([b, (b + k1) / 2, k1], [.0050, .0066, .0050], [g0, g1, g0]); K.ball2((k1 + k2) / 2, (.0072, .0068, .0090), 'wksea', 8, 5, tone=[[g1] * 9] * 6)
        d = unit(A((-s * .75, -.10, .66))); sd = unit(np.cross(d, UP)); up = np.cross(sd, d); o = k2 + A((s * .001, 0, .002)); Lc = .030 * big; rows, tn = [], []
        for t, w, h in ((0, .30, .30), (.18, .62, .58), (.42, .80, .70), (.62, .72, .56), (.80, .34, .30), (.93, .22, .20), (1.05, .05, .05)): cen = o + d * t * Lc - up * (.0022 * st(t, .5, .9)); rows.append([cen + (sd * math.cos(a) * w * .55 + up * math.sin(a) * h) * .0088 * big for a in np.linspace(0, TAU, 9)]); tn.append([mix(g1 * 1.15, (.52, .46, .28), .35 + .3 * (math.sin(a) < 0)) * (1 if t < .7 else 1.15) if t < 1 else tip for a in np.linspace(0, TAU, 9)])
        K.skin(rows, 'wksea', tube=True, tone=tn, caps='a'); K.line([o + d * Lc * .56 + up * .0050, o + d * Lc * .74 + up * .0072, o + d * Lc * .92 + up * .0050, o + d * Lc * 1.05 + up * .0012], [.0027, .0026, .0018, .0004], 'wksea', 5, tone=[[g1 * 1.1] * 6, [g1] * 6, [tip * 1.6] * 6, [tip] * 6], caps='')
        K.line([(s * .0105, y0 + .003, .0270), (s * .0112, y0 + .0052, .0302)], [.0019, .0021], 'wksea', 6, caps='', tone=[[g1] * 7] * 2); K.ball2((s * .0113, y0 + .0062, .0308), (.0024, .0024, .0022), 'wksea', 7, 5, tone=[[(.012, .012, .014)] * 8] * 6); K.line([(s * .0045, y0 + .001, .029), (s * .0075, y0 + .004, .037), (s * .012, y0 + .006, .044)], [.0007, .0005, .0002], 'wksea', 3, caps='', tone=[[g1] * 4] * 3)
    done(K, 'crab', ground=0, dist=.03, sand=None, samples=64)
@model
def starfish():
    K = W(76); R = .115; m = 40; rows = [.0, .16, .34, .56, .78, .93, 1.]; rad = lambda a: float(np.interp(abs(((a / TAU * 5 + .5) % 1) - .5) * 2, (0, .10, .22, .40, .65, 1), (1, .86, .60, .42, .325, .29))); X, U = [], []
    for s in rows:
        r_, u_ = [], []
        for i in range(m + 1):
            a = i / m * TAU; r = rad(a) * R * s; off = abs(((a / TAU * 5 + .5) % 1) - .5) * 2; arm = round(a / TAU * 5) % 5; k = max(0, r / R - .3); bend = (.35, -.25, .18, .42, -.38)[arm] * k * k; aa = a + bend; h = .021 * (1 - s ** 2.6) * (1 - .45 * r / R) + (.012 * max(0, r / R - .80) * 5 * (.6 if arm in (1, 3) else 0)); wv = .003 * math.sin(arm * 2 + r * 60) * (r / R); r_.append((math.sin(aa) * r, .001 + h + max(0, wv), math.cos(aa) * r)); u_.append((.5 + math.sin(a) * r / R * .49, .5 - math.cos(a) * r / R * .49))
        X.append(r_); U.append(u_)
    K.spot = ('star', 0); K.skin(X, 'wksea', U); K.spot = None; K.hue = (.60, .42, .22); K.skin([X[-1], [(x * .92, .0005, z * .92) for x, _, z in X[-1]], [(x * .02, .0005, z * .02) for x, _, z in X[-1]]], 'wksea'); K.hue = (1, 1, 1); done(K, 'starfish', ground=0, dist=.04, sand=None)
@model
def eelgrass():
    """Fourteen blades. Picture coordinate v = height in metres above the sand (0 .. 0.8): move a point by v squared."""
    K = W(77); q = K.q
    for i in range(14):
        a = i / 14 * TAU + q.uniform(-.2, .2); r = .02 + .06 * q.random(); L = .42 + .40 * q.random(); o = A((math.cos(a), 0, math.sin(a))); s = np.cross(o, UP) * math.cos(q.uniform(-.8, .8)) + o * .3; s = unit(s); lean = q.uniform(.06, .22); c = A(rgb('#4d6a26')) * q.uniform(.75, 1.25); w = q.uniform(.0040, .0058); X, C, U = [], [], []
        for t in np.linspace(0, 1, 7): y = L * t * (1 - .10 * t * t) - (.03 if t == 0 else 0); p = o * (r + lean * t ** 1.8) + UP * y + s * .02 * math.sin(t * 4 + i); wd = w * (1 if t < .8 else (.75 if t < .95 else .15)) * (.8 if t == 0 else 1); col = mix(mix(c * .55, c, st(t, 0, .3)), A((.30, .22, .09)), st(t, .75, 1) * q.uniform(.1, .7)); X.append([p - s * wd, p + s * wd]); C.append([col, col * .85]); U.append([(0, max(0, y)), (1, max(0, y))])
        K.skin(X, 'wkweed', U, tone=C)
    done(K, 'eelgrass', ground=0, dist=.2, sand=None)
@model
def weed_a():
    """Bladder wrack: flat forked fronds with a rib and air bladders in pairs. v = height in metres."""
    K = W(78); q = K.q; n = [0]
    def frond(p, d, s, w, L, depth, c):
        """One piece, then a fork."""
        k = 3; P = []; dd = unit(d); 
        for t in np.linspace(0, 1, k): P.append(p + dd * L * t + UP * (-.10 * L * t * t))
        nrm = unit(np.cross(s, dd)); C = [[c * .85, c * 1.12, c * .85]] * k; X = [[m - s * w * (1 if i else .75), m + nrm * w * .12, m + s * w * (1 if i else .75)] for i, m in enumerate(P)]; K.skin(X, 'wkweed', [[(u, max(0, m[1])) for u in (0, .5, 1)] for m in P], tone=C); e = P[-1]
        if depth and q.random() < .62:
            for sg in (-1, 1): m = P[1] + s * sg * w * .62 + nrm * .001; K.skin(np.array([[m + (dd * math.cos(t) * .0085 + (s * math.cos(a) + nrm * math.sin(a)) * math.sin(t) * .0055) for a in np.linspace(0, TAU, 6)] for t in np.linspace(.15, PI - .15, 4)]), 'wkweed', [[(.5, max(0, m[1]))] * 6] * 4, tube=True, tone=[[c * 1.35] * 6] * 4)
        if depth == 0 or n[0] > 62:
            if q.random() < .5: K.skin(np.array([[e + (dd * (.010 + math.cos(PI - t) * .013) + (s * math.cos(a) + nrm * math.sin(a) * .7) * math.sin(t) * .0085) for a in np.linspace(0, TAU, 7)] for t in np.linspace(.1, PI - .1, 4)]), 'wkweed', [[(.5, max(0, e[1]))] * 7] * 4, tube=True, tone=[[A((.42, .33, .10))] * 7] * 4)
            return
        n[0] += 1; f = q.uniform(.28, .46); tw = q.uniform(-.35, .35)
        for sg in (-1, 1): d2 = unit(dd + s * sg * f + nrm * q.uniform(-.25, .25) + UP * q.uniform(-.05, .12)); s2 = unit(np.cross(d2, nrm) * -1 * (1 if np.cross(d2, nrm) @ s < 0 else -1) + nrm * tw); frond(e, d2, s2, w * .86, L * q.uniform(.74, .98), depth - 1, c * q.uniform(.9, 1.1))
    for i in range(6): a = i / 6 * TAU + q.uniform(-.3, .3); o = A((math.cos(a), 0, math.sin(a))); d = unit(o * q.uniform(.5, 1.1) + UP * q.uniform(.7, 1.1)); s = unit(np.cross(d, UP)); frond(o * .012 + UP * -.015, d, s, .0085, .085 * q.uniform(.85, 1.2), 4 if i % 2 else 3, A((.23, .185, .055)) * q.uniform(.8, 1.2))
    K.ball2((0, -.005, 0), (.035, .022, .035), 'wkcrust', 8, 4, .3, 25); done(K, 'weed_a', ground=0, dist=.12, sand=None)
@model
def mussels():
    """Clump of about 0.4 m, some shells gaping."""
    K = W(79); q = K.q; K.ball2((0, -.015, 0), (.165, .062, .145), 'wkcrust', 12, 5, .35, 9, 3, var=.45); tr = K.tree()
    for i in range(62):
        a, r = q.random() * TAU, math.sqrt(q.random()); h = cast(tr, (math.cos(a) * r * .185, .5, math.sin(a) * r * .165), (0, -1, 0), .7); p, n = h if h else (A((math.cos(a) * r * .185, -.002, math.sin(a) * r * .165)), UP); p = p + (0 if h is None or p[1] > 0 else 1) * A((0, -.002, 0)); p[1] = max(p[1], -.006); shell(K, p - n * .008, unit(n * .7 + A((math.cos(a), 0, math.sin(a))) * r * .7 + (q.random(3) - .5) * 1.1), .058 * q.uniform(.65, 1.2), q.random() * 6)
    t2 = K.tree(); barnacles_on(K, t2, A((.05, .07, .02)), UP, .12, 13, .006); barnacles_on(K, t2, A((-.08, .05, -.04)), UP, .08, 8, .006); h = cast(t2, (-.10, .5, .07), (0, -1, 0), .7); h and tuft(K, h[0], UP, .09, 6); done(K, 'mussels', {'wkcrust': seairon(3)}, ground=0, dist=.09, sand=None, samples=64)
@model
def seastone():
    K = W(80); q = K.q
    for i, (c, r, k) in enumerate((((-.07, .055, .0), (.175, .120, .150), .62), ((.165, .030, .085), (.105, .075, .088), .85), ((.09, .022, -.150), (.072, .055, .080), 1.05))):
        n, m = 14 - i * 2, 9 - i; t = np.linspace(0, PI, m + 1)[:, None]; a = np.linspace(0, TAU, n + 1)[None, :]; D = np.stack([np.sin(t) * np.cos(a), np.cos(t) * np.ones_like(a), np.sin(t) * np.sin(a)], -1); X = D * A(r); X = X * (1 + rough(X + i * 3, 4.5 / max(r) * .15, i + 2) * .16)[..., None]; X[:, -1] = X[:, 0]; X[0], X[-1] = X[0].mean(0), X[-1].mean(0); col = mix(A((.36, .33, .29)) * k, A((.52, .46, .38)) * k, noise3(X + i, 14, i)); K.spot = ('grit', .45); K.skin(X + A(c), 'wksea', tube=True, tone=col); K.spot = None
    tr = K.tree(); f = lambda x, z: cast(tr, (x, 1, z), (0, -1, 0), 2)
    for x, z, R, k, r in ((-.05, .02, .10, 24, .0085), (.17, .09, .06, 11, .0075), (-.14, -.04, .06, 9, .007), (.09, -.15, .04, 6, .006)): h = f(x, z); barnacles_on(K, tr, h[0], h[1], R, k, r)
    h = f(-.18, .02); mussels_on(K, tr, h[0], h[1], .05, 5, .035); h = f(-.02, -.07); tuft(K, h[0], h[1], .10, 8, (.16, .22, .06)); done(K, 'seastone', {'wksea': seastuff(15, .5, 5)}, ground=0, dist=.2, sand=None)

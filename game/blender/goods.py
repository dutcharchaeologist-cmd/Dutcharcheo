"""Trade goods, weapons and museum furniture.
Usage: python goods.py <out.glb> [name,name]     builds the models (all, or only the ones named)
       python goods.py tex <assets/tex>          draws the picture that the small things share: tex/goods.webp and tex/hd/goods.webp, _n (relief), _r (shade, roughness)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

# ----- one picture for everything small: fish, cheese, salt, spices, sacking, rope -----
S = 1024
REG = dict(fishA=(0, 0, 512, 128), fishB=(0, 128, 512, 128), rind=(512, 0, 256, 256), paste=(768, 0, 256, 256), salt=(0, 256, 256, 256), grain=(256, 256, 256, 256), pepper=(512, 256, 256, 256), clove=(768, 256, 256, 256),
           nutmeg=(0, 512, 128, 128), cinna=(0, 640, 128, 128), brine=(128, 512, 128, 128), lead=(128, 640, 128, 128), end=(256, 512, 256, 256), weave=(512, 512, 256, 256), cast=(768, 512, 256, 256), rope=(0, 768, 1024, 64), hoop=(0, 832, 1024, 128), carve=(0, 960, 1024, 64))
def pads(n): x, y, w, h = REG[n]; return (0 if w == S else 8 if w == h == 256 else 4), (8 if h == 256 else 4)
def at(n, s, t):
    """Place s, t (0..1, t upwards) in part n of the picture. Strips as wide as the picture repeat along s."""
    x, y, w, h = REG[n]; px, py = pads(n); return ((x + px + s * (w - 2 * px)) / S, 1 - (y + py + (1 - t) * (h - 2 * py)) / S)

def textures(out):
    from PIL import Image
    from scipy import ndimage as nd
    hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    C = np.zeros((S, S, 3)); NX, NY, R, A = np.zeros((S, S)), np.zeros((S, S)), np.full((S, S), .8), np.ones((S, S))
    def noise(h, w, s, seed, o=4, g=.5):
        r = np.random.default_rng(seed); t = 0; a = 1
        for i in range(o):
            q = [max(.5, x / 2 ** i) for x in (s if hasattr(s, '__len__') else (s, s))]; n = nd.gaussian_filter(r.standard_normal((h, w)), q, mode='wrap'); t = t + a * n / n.std(); a *= g
        return t / np.std(t)
    def put(n, c, h, r, wy='wrap', wx='wrap', ns=1.0, cav=.25, sg=3, dirt=.5):
        """Everything is drawn at twice the size, made smaller here, and continued a little past its edges."""
        x, y, w, H = REG[n]; px, py = pads(n); iw, ih = w - 2 * px, H - 2 * py; r = np.broadcast_to(r, h.shape)
        d = lambda a: a.reshape(ih, 2, iw, 2, -1).mean((1, 3)).reshape((ih, iw, 3) if a.ndim == 3 else (ih, iw)); z = lambda a: ((0, 0),) * (a.ndim - 2)
        pad = lambda a, v, u: np.pad(np.pad(a, ((v, v), (0, 0)) + z(a), mode=wy), ((0, 0), (u, u)) + z(a), mode=wx)
        c, h, r = d(np.clip(c, 0, 1)), d(h) / 2, d(r); b = pad(h, 16, 16); gy, gx = np.gradient(b); ao = np.clip(1 + (b - nd.gaussian_filter(b, sg)) * cav, .25, 1); cut = lambda a: pad(a[16:-16, 16:-16], py, px); q = np.s_[y:y + H, x:x + w]
        C[q] = pad(c * (1 - dirt + dirt * ao[16:-16, 16:-16])[..., None], py, px); NX[q] = cut(-gx * ns); NY[q] = cut(gy * ns); A[q] = cut(ao); R[q] = pad(r, py, px)
    def scatter(n, cnt, a, b, lift, seed, prof, tilt=0, lo=.85, hi=1.15):
        """Many small things thrown on a heap; the highest one wins. Gives height, number, and place on the thing itself."""
        r = np.random.default_rng(seed); H, I, L, W = np.full((n, n), -9.), np.full((n, n), cnt), np.zeros((n, n)), np.zeros((n, n))
        for i in range(cnt):
            cx, cy = r.uniform(0, n, 2); an = r.uniform(0, math.tau); s = r.uniform(lo, hi); aa, bb = a * s, b * s; q = int(max(aa, bb)) + 2; ix, iy = np.arange(int(cx) - q, int(cx) + q + 1), np.arange(int(cy) - q, int(cy) + q + 1)
            X, Y = np.meshgrid(ix - cx, iy - cy); ca, sa = math.cos(an), math.sin(an); u, v = (X * ca + Y * sa) / aa, (Y * ca - X * sa) / bb; h = prof(u, v); k = r.uniform(-tilt, tilt, 2); z = h * min(aa, bb) + r.uniform(0, lift) + u * k[0] + v * k[1]
            g = np.ix_(iy % n, ix % n); m = (h > 0) & (z > H[g])
            for D, q2 in ((H, z), (I, np.full_like(z, i)), (L, u), (W, v)): t = D[g]; t[m] = q2[m]; D[g] = t
        return H, I, L, W, np.random.default_rng(seed + 1).random(cnt + 1)[I]
    dome = lambda u, v: np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    # herring, seen from the side: snout left, back up
    for n, seed, back, tone in (('fishA', 3, '#26444f', 1.0), ('fishB', 9, '#2f4140', .92)):
        h, w = 240, 1008; X, B = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, -1, h)); f = noise(h, w, (10, 40), seed); sx, sy = X * w / 15, (B + 1) * 9.5; row = np.floor(sy); sx = sx + .5 * (row % 2); q, p = sx % 1, sy % 1
        rn = np.random.default_rng(seed).random((40, 120))[row.astype(int) % 40, np.floor(sx).astype(int) % 120]; sc = np.clip(1 - ((q * 2 - 1) ** 2 + (p * 2 - 1) ** 2) * .62, 0, 1); on = sm(.20, .27, X) * (1 - sm(.80, .88, X)) * sm(-1, -.6, B)
        c = mix(hx('#efece4'), hx('#c3ccd0'), sm(-.95, -.1, B + f * .05)); c = mix(c, hx('#8fa5ad'), sm(.02, .40, B + f * .05)); c = mix(c, hx(back), sm(.30, .72, B + f * .07)); c = c * (1 + (.20 * (rn - .5) + .16 * (sc - .5)) * on)[..., None]; c = mix(c, hx('#e9c9a4'), sm(.1, .0, np.abs(B - .12)) * .28 * on)
        hd = 1 - sm(.185, .20, X + .035 * B * B); c = mix(c, hx('#9aa3a0'), hd * .45 * sm(-.7, .1, B)); g = np.exp(-((X + .035 * B * B - .193) / .0045) ** 2); c = mix(c, hx('#4a3a36'), g * .85); c = mix(c, hx('#8f3b30'), sm(.10, .16, X) * (1 - sm(.19, .235, X)) * sm(-.35, -.8, B) * .75)
        e = np.hypot((X - .066) * w / 17, (B - .24) * h / 2 / 50); c = mix(c, hx('#d8c98f'), 1 - sm(.92, 1.05, e)); c = mix(c, hx('#0c0c0e'), 1 - sm(.55, .64, e)); c = mix(c, hx('#ffffff'), 1 - sm(.10, .18, np.hypot((X - .062) * w / 17, (B - .36) * h / 2 / 50))); c = mix(c, hx('#3b3330'), np.exp(-((B + .18 + X * 3) / .05) ** 2) * (X < .045) * .8)
        t = sm(.86, .90, X); ray = .5 + .5 * np.sin(B * (30 - 20 * (X - .87) / .13) * 1.6); c = mix(c, hx('#5c6a6c') * (1), t); c = c * (1 + (ray - .5) * .35 * t)[..., None]
        H = sc * 3.2 * on - g * 5 + f * .8 + (1 - sm(.8, 1.1, e)) * 5 + ray * t * 2; put(n, c * tone, H, .30 + .12 * (1 - on) - .2 * (e < .9), 'edge', 'edge', ns=.6, cav=.12, dirt=.35)
    # cheese: waxy rind with the print of the cloth, and the inside
    n = 480; big, fine = noise(n, n, 60, 11), noise(n, n, 9, 12); Y, X = np.mgrid[0:n, 0:n]; pr = np.sin(X * math.tau / 10) * np.sin(Y * math.tau / 10); H, I, L, W, rn = scatter(n, 70, 7, 6, 0, 13, dome, lo=.3)
    pit = np.where(H > -8, H, 0); c = mix(hx('#c98a2a'), hx('#e8b54c'), .5 + big * .22 + fine * .10); c = mix(c, hx('#f1cf83'), sm(1.0, 2.2, fine) * .55); c = mix(c, hx('#7d4f1a'), np.clip(pit / 7, 0, 1) * .6 + sm(1.5, 2.6, -big) * .35); put('rind', c * (1 + pr * .03)[..., None], fine * 1.1 + big * 1.2 + pr * .35 - pit * .7, .46 + .06 * fine, cav=.2)
    H, I, L, W, rn = scatter(n, 34, 17, 14, 0, 15, dome, lo=.25, hi=1.2); hole = np.where(H > -8, H, 0); f = noise(n, n, 14, 16); c = mix(hx('#ecc967'), hx('#f7e2a0'), .5 + f * .2); c = mix(c, hx('#a87a2c'), np.clip(hole / 12, 0, 1) * .75); put('paste', c, f * .5 - hole * 1.1, .42, cav=.1)
    # heaps
    block = lambda u, v: np.clip(1 - np.maximum(np.abs(u), np.abs(v)) ** 5, 0, 1) * (np.maximum(np.abs(u), np.abs(v)) < 1)
    H, I, L, W, rn = scatter(n, 4600, 8.5, 7, 9, 21, block, tilt=4.5, lo=.45, hi=1.25); c = mix(hx('#cfccc3'), hx('#fbfaf6'), .35 + rn * .75); c = mix(c, hx('#a9987c'), (rn > .985) * .8); put('salt', c, H + noise(n, n, 26, 22) * 2, .34 + rn * .2, cav=.09, dirt=.42)
    H, I, L, W, rn = scatter(n, 1700, 22, 10, 15, 24, lambda u, v: dome(u, v) * (1 - .30 * np.exp(-(v / .15) ** 2) * (np.abs(u) < .85))); c = mix(hx('#a9752b'), hx('#e6bd6c'), rn); c = mix(c, hx('#7d4e1e'), sm(.62, 1, L) * .6 + np.exp(-(W / .10) ** 2) * .3); put('grain', np.where((H < -8)[..., None], .1, c), np.maximum(H, -4), .55, cav=.11, dirt=.8)
    H, I, L, W, rn = scatter(n, 1000, 14, 13.4, 16, 27, dome); w = np.abs(noise(n, n, 3.2, 28, 2)); c = mix(hx('#1d1714'), hx('#5d4b3d'), rn * .55 + sm(.2, 1.4, w) * .45); put('pepper', np.where((H < -8)[..., None], .04, c), np.maximum(H, -4) + np.minimum(w, 1.4) * 1.6, .62, cav=.11, dirt=.8)
    nail = lambda u, v: np.maximum(np.where((u > -1) & (u < .55), np.sqrt(np.clip(1 - (v / .30) ** 2, 0, 1)) * .32, 0), np.sqrt(np.clip(1 - ((u - .68) / .32) ** 2 - (v / .62) ** 2, 0, 1)) * .62)
    H, I, L, W, rn = scatter(n, 1100, 30, 14, 15, 31, nail); c = mix(hx('#3a1c11'), hx('#8a5232'), rn * .6 + sm(.45, .75, L) * .45); put('clove', np.where((H < -8)[..., None], .05, c), np.maximum(H, -4) + noise(n, n, 2.5, 32, 2) * .5, .6, cav=.11, dirt=.8)
    m = 240; a, b = np.abs(noise(m, m, 9, 41, 2)), noise(m, m, 30, 42); c = mix(hx('#b58f63'), hx('#7a4f31'), sm(.02, .35, a)); put('nutmeg', c * (1 + b * .07)[..., None], sm(.35, 0, a) * 3 + b, .6, cav=.2)
    a, b = noise(m, m, (2.2, 60), 44, 3), noise(m, m, 20, 45); c = mix(hx('#8a4a24'), hx('#c98a55'), .45 + a * .20 + b * .10); put('cinna', c, a * 1.6, .7, cav=.2)
    a = noise(m, m, 12, 47); c = mix(hx('#20261c'), hx('#3d4331'), .5 + a * .25); c = mix(c, hx('#a6a488'), sm(1.5, 2.4, a) * .7); put('brine', c, a * .4, .07 + .3 * sm(1.5, 2.2, a), cav=0)
    Y, X = np.mgrid[0:m, 0:m]; d = np.hypot(X - 120, Y - 120) / 108; a = noise(m, m, 7, 48); H = sm(1, .93, d) * 3 + np.exp(-((d - .84) / .035) ** 2) * 5 + ((np.abs(X - Y) < 11) | (np.abs(X + Y - 240) < 11)) * (d < .62) * 6 + (np.abs(X - 120) < 7) * (np.abs(Y - 120) < 66) * 5; H = nd.gaussian_filter(H * 1.0, 2.2) + a * .5; c = mix(hx('#6b6e72'), hx('#a3a6a8'), .3 + H * .07 + a * .06); put('lead', c, H, .5, 'edge', 'edge', cav=.12)
    # sawn end of a plank: year rings, cracks, saw marks
    Y, X = np.mgrid[0:n, 0:n]; f = noise(n, n, 40, 51); d = np.hypot(X - 170, Y - 640) + f * 7; q = (d / 21 + .3 * np.sin(d / 55)) % 1; late = sm(.45, .93, q) * (1 - sm(.93, 1, q)); an = np.arctan2(Y - 640, X - 170); saw = noise(n, n, (1.4, 90), 53, 2); c = mix(hx('#c29a66'), hx('#8b6038'), late * .8); c = c * (1 + saw * .05 + f * .04)[..., None]; H = late * 1.2 + saw * .8
    for i, (a0, l0, l1) in enumerate(((-1.95, 250, 470), (-1.62, 170, 330), (-1.30, 300, 640), (-1.05, 200, 420), (-1.75, 420, 640))): k = np.exp(-((an - a0 - .02 * np.sin(d / 30)) * d / 2.6) ** 2) * sm(l0, l0 + 40, d) * (1 - sm(l1 - 60, l1, d)); c = mix(c, hx('#3a2616'), k * .9); H = H - k * 6
    put('end', c, H, .85, 'edge', 'edge', cav=.2)
    # sacking: plain weave with thick and thin threads
    p = 10; r = np.random.default_rng(61); i, j = X // p, Y // p; a, b = np.abs(np.sin(math.pi * X / p)), np.abs(np.sin(math.pi * Y / p)); ti, tj = r.uniform(.72, 1.12, 60)[i], r.uniform(.72, 1.12, 60)[j]; sl = noise(n, n, (24, 3), 62, 2) * .08, noise(n, n, (3, 24), 63, 2) * .08
    zw, zf = a * (.9 + sl[0]) + .55 * (-1.) ** i * np.sin(math.pi * Y / p), b * (.9 + sl[1]) - .55 * (-1.) ** j * np.sin(math.pi * X / p); H = np.maximum(zw, zf); f = noise(n, n, 70, 64); c = hx('#c4a877') * np.where(zw > zf, ti + sl[0], tj + sl[1])[..., None] * (1 + f * .05)[..., None]; c = mix(hx('#4b3820') * np.ones_like(c), c, sm(.25, .95, H)); put('weave', c, H * 2.6, .92, cav=.3, dirt=.55)
    # cast iron: pitted, with rust
    a, b = noise(n, n, 34, 71), noise(n, n, 3, 72, 2); H, I, L, W, rn = scatter(n, 170, 8, 7, 0, 73, dome, lo=.3, hi=1.3); pit = np.where(H > -8, H, 0); c = mix(hx('#38383a'), hx('#5b5754'), .45 + b * .16 + a * .1); c = mix(c, hx('#7d4c2d'), sm(.5, 1.9, a + b * .35) * .75); c = mix(c, hx('#2b1c14'), np.clip(pit / 7, 0, 1) * .6); put('cast', c, a * 1.2 + b * .8 - pit * .9, .52 + .22 * sm(.4, 1.6, a), cav=.2)
    # rope of three strands
    h, w = 112, 2048; Y, X = np.mgrid[0:h, 0:w]; v = Y / h; q = (3 * (v - X / 128)) % 1; f = noise(h, w, (1.1, 12), 81, 2); g = noise(h, w, (30, 90), 82); H = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); c = mix(hx('#6f5530'), hx('#c8ab77'), .25 + H * .6 + f * .13 + g * .05); put('rope', c, H * 11 + f * .8, .9, cav=.10, dirt=.6)
    # four split willow hoops next to each other, bark outside
    h, w = 240, 2048; Y, X = np.mgrid[0:h, 0:w]; i = Y // 60; q = (Y % 60) / 60; f, g = noise(h, w, (3, 60), 85), noise(h, w, (16, 50), 86); H = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); tone = np.stack([hx(s) for s in ('#7b5b3d', '#8d6c4b', '#664a32', '#80603f')])[i]; c = tone * (1 + f * .10 + g * .09)[..., None]; r = np.random.default_rng(87)
    for k in range(26): x0, y0 = r.uniform(0, w), r.integers(0, 4) * 60 + 30; e = np.hypot(((X - x0 + w / 2) % w - w / 2) / 26, (Y - y0) / 24); c = mix(c, hx('#4a3423'), np.exp(-e ** 2) * .7); H = H + np.exp(-e ** 2) * .35
    for k in range(420): x0, y0 = r.uniform(0, w), r.uniform(0, h); xs = np.s_[max(0, int(y0) - 5):int(y0) + 6, max(0, int(x0) - 14):int(x0) + 15]; c[xs] = mix(c[xs], hx('#b39a78'), np.exp(-((X[xs] - x0) / 5) ** 2 - ((Y[xs] - y0) / 1.6) ** 2) * .6)
    c = mix(c, hx('#c9a878'), sm(.90, .97, q) * .7); c = mix(c, hx('#20150d'), sm(.10, .0, q) * .9 + sm(.985, 1, q) * .9); put('hoop', c, H * 11 + f * .9, .8, 'edge', cav=.10, dirt=.55)
    # carved leaves in a row, for gilded work: pale, so that the material gives the colour; reddish ground in the depths. The lowest fifth is plain
    h, w = 112, 256; Y, X = np.mgrid[0:h, 0:w]; x, y = (X + .5) / 128 - 1, 1 - (Y + .5) / h; H = np.zeros((h, w))
    for k in range(-4, 5):
        a = k * .30; l = .74 * math.cos(k * .22); u, v = (x * .95 * math.cos(a) - (y - .22) * math.sin(a)), (x * .95 * math.sin(a) + (y - .22) * math.cos(a)); e = 1 - ((v - l / 2) / (l / 2)) ** 2 - (u / (.105 + .02 * abs(k))) ** 2; H = np.maximum(H, np.sqrt(np.clip(e, 0, 1)) * (1 - .06 * abs(k)) * (1 - .35 * np.exp(-(u / .02) ** 2)))
    for s in (-1, 1): u = (x - s) ; e = 1 - ((y - .62) / .36) ** 2 - (u / .10) ** 2; H = np.maximum(H, np.sqrt(np.clip(e, 0, 1)) * .8)
    H = np.where(y < .19, .55, H); H = np.tile(H, (1, 8)); f = noise(112, 2048, 6, 91); c = mix(hx('#7a3f28'), hx('#fff3d6'), sm(.0, .55, H + f * .05)); c = mix(c, hx('#c98a62'), sm(1.5, 2.6, f) * .5); put('carve', c, H * 13 + f * .5, .50 - .10 * H + .05 * f, 'edge', cav=.12, dirt=.6)
    N = np.stack([NX, NY, np.ones((S, S))], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); os.makedirs(out + '/hd', exist_ok=True)
    im(C).save(out + '/hd/goods.webp', quality=84, method=6); im(N * .5 + .5).save(out + '/hd/goods_n.webp', quality=84, method=6); im(np.stack([.35 + .65 * A, R, np.zeros((S, S))], 2)).resize((512, 512), Image.LANCZOS).save(out + '/hd/goods_r.webp', quality=78, method=6); im(C).resize((512, 512), Image.LANCZOS).save(out + '/goods.webp', quality=82, method=6)
    print({f: os.path.getsize(f'{out}/{f}') // 1024 for f in ('hd/goods.webp', 'hd/goods_n.webp', 'hd/goods_r.webp', 'goods.webp')}, 'KB')

# ----- building blocks -----
SIDE = lambda x=0: Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # a flat outline (a, b) stands in the plane x = constant, with a along y and b along z
def spline(P, n):
    """Smooth line through points (any number of values each), n steps between two points."""
    P = [tuple(p) for p in P]; Q = [P[0]] + P + [P[-1]]; o = []
    for i in range(1, len(Q) - 2):
        for j in range(n): t = j / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3) for a, b, c, d in zip(*Q[i - 1:i + 3])))
    return o + [P[-1]]
def even(P, n):
    """n + 1 points at equal distances along a line."""
    P = [Vector(p) for p in P]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    o = []
    for i in range(n + 1): s = L[-1] * i / n; k = next((q for q in range(len(P) - 1) if L[q + 1] >= s - 1e-9), len(P) - 2); o.append(P[k].lerp(P[k + 1], clamp((s - L[k]) / max(1e-9, L[k + 1] - L[k]), 0, 1)))
    return o
def curl(cx, cy, r0, r1, a0, a1, n): return [(cx + math.cos(lerp(a0, a1, i / n)) * lerp(r0, r1, i / n), cy + math.sin(lerp(a0, a1, i / n)) * lerp(r0, r1, i / n)) for i in range(n + 1)]
class G(Kit):
    """The kit with seams that do not show, finer pictures for small things (k = how much finer) and the shared picture above."""
    def __init__(s, seed): super().__init__(seed); s.crisp = set()
    def put(s, P, F, U, mat, var=1.0, M=None, jit=.0):
        n0 = len(s.f); fl = M is not None and M.to_3x3().determinant() < 0; s.raw(P, F, mat, var, [(0, 0)] * len(P), M, True, jit); s.uv[n0:] = [u[::-1] if fl else list(u) for u in U]; return n0
    def sheet(s, fn, nu, nv, mat, R=None, cu=1, cv=1, out=None, var=1.0, M=None, k=1.0, grain='v', rep=None, tu=None, tv=None, skip=None):
        """Bent surface fn(u, v). R = part of the picture, repeated every cu by cv squares; rep = metres per repeat for a strip; tu, tv = own places in the picture."""
        W = nu + 1; P = [Vector(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(W)]; key, ix, Q = {}, [], []
        for p in P:
            q = tuple(round(c, 6) + 0. for c in p)
            if q not in key: key[q] = len(Q); Q.append(p)
            ix.append(key[q])
        su, sv = [0], [0]; off = (s.r.random() * 7, s.r.random() * 7)
        for i in range(nu): su.append(su[-1] + max((P[j * W + i + 1] - P[j * W + i]).length for j in range(nv + 1)))
        for j in range(nv): sv.append(sv[-1] + max((P[j * W + W + i] - P[j * W + i]).length for i in range(W)))
        F, U = [], []
        for j in range(nv):
            a = cu(j) if callable(cu) else cu
            for i in range(nu):
                if skip and skip(i, j): continue
                f, u = [], []
                for I, J in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    q = ix[J * W + I]
                    if q in f: continue
                    f.append(q)
                    if R: u.append(at(R, su[I] / rep + off[0] if rep else tu[I] if tu else (I - i // a * a) / a, tv[J] if tv else J / nv if rep else (J - j // cv * cv) / cv))
                    else: x, y = su[I] / 2 * k + off[0], sv[J] / 2 * k + off[1]; u.append((y, x) if grain == 'v' else (x, y))
                if len(f) > 2: F.append(f); U.append(u)
        if out is not None:
            t = 0
            for f in F: a, b, c = Q[f[0]], Q[f[1]], Q[f[2]]; m = (a + b + c) / 3; t += (b - a).cross(c - a).dot(out(m) if callable(out) else Vector(out))
            if t < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        return s.put(Q, F, U, mat, var, M)
    def turn(s, prof, n, mat, M=None, a0=0, arc=math.tau, sx=1, sz=1, **o):
        """Turned on a lathe: (radius, height) from the bottom, outside first."""
        m = len(prof) - 1; return s.sheet(lambda u, v: (lambda p, a: (math.cos(a) * p[0] * sx, p[1], -math.sin(a) * p[0] * sz))(prof[round(v * m)], a0 + u * arc), n, m, mat, M=M, **o)
    def pipe(s, pts, r, mat, n=8, M=None, var=1.0, k=1.0, closed=False, caps=True, sq=1.0, r1=None, up=None, lay=1.0):
        """Tube along points. mat 'rope' or a name with + in front: laid rope from the picture, in material goods or that name."""
        rope = mat == 'rope' or mat[0] == '+'; mat = 'goods' if mat == 'rope' else mat.lstrip('+'); p = [Vector(q) for q in pts]; N = len(p); rr = r if callable(r) else (lambda t: lerp(r, r if r1 is None else r1, t)); A, Ls, prev = [], [0], None
        for j in range(N):
            t = (p[(j + 1) % N] - p[j - 1] if closed else p[min(j + 1, N - 1)] - p[max(j - 1, 0)]).normalized()
            if prev is None: a = (Vector(up) - t * t.dot(Vector(up))).normalized() if up else t.orthogonal().normalized() if abs(t.y) > .95 else t.cross(V(0, 1, 0)).normalized()
            else: a = (prev - t * prev.dot(t)).normalized()
            prev = a; A.append((t, a))
        tw = 0
        if closed: t, a = A[0]; e = (prev - t * prev.dot(t)).normalized(); tw = math.atan2(e.cross(a).dot(t), e.dot(a))
        P, F, U = [], [], []; R0 = rr(.5); rep = math.tau * R0 * S / 56 * lay
        for j in range(N):
            (t, a), q = A[j], rr(j / max(1, N - 1)); b = t.cross(a); w0 = tw * j / N
            for i in range(n): w = i / n * math.tau + w0; P.append(p[j] + a * math.cos(w) * q + b * math.sin(w) * q * sq)
            if j < N - 1 or closed: Ls.append(Ls[-1] + (p[(j + 1) % N] - p[j]).length)
        if closed: rep = Ls[-1] / max(1, round(Ls[-1] / rep * 16)) * 16
        o = (s.r.random() * 7, s.r.random() * 7); uv = lambda L, i: at('rope', L / rep + o[0], i / n) if rope else (L / 2 * k + o[0], i / n * math.tau * R0 / 2 * k + o[1])
        for j in range(N if closed else N - 1):
            for i in range(n): a, b = j * n, (j + 1) % N * n; e = (i + 1) % n; F.append([a + i, a + e, b + e, b + i]); U.append([uv(Ls[j], i), uv(Ls[j], i + 1), uv(Ls[j + 1], i + 1), uv(Ls[j + 1], i)])
        if caps and not closed:
            for q, L in ((list(range(n))[::-1], 0), ([(N - 1) * n + i for i in range(n)], Ls[N - 1])): F.append(q); U.append([uv(L + math.cos(i / n * math.tau) * R0, i) for i in range(n)])
        return s.put(P, F, U, mat, var, M)
    def ball2(s, r, mat, M=None, n=10, m=6, v0=0, v1=1, **o): return s.turn([(math.cos(a) * r, math.sin(a) * r) for a in [lerp(-math.pi / 2, math.pi / 2, lerp(v0, v1, j / m)) for j in range(m + 1)]], n, mat, M, **o)
    def local(s, vs, fs, mat, M=None, var=1.0, k=1.0, grain=0, jit=.05, ends=None):
        """Flat faces with the picture in the thing's own axes, so that the grain also runs along a slanting plank. ends = part of the picture for sawn ends."""
        vs = [Vector(v) for v in vs]; off = (s.r.random() * 7, s.r.random() * 7); U, E = [], []; o1, o2 = [q for q in range(3) if q != grain]; mn = [min(v[q] for v in vs) for q in (o1, o2)]; ex = [max(v[q] for v in vs) - m for q, m in zip((o1, o2), mn)]; sc = 1 / max(.24, *ex); w = [s.r.uniform(0, 1 - e * sc) for e in ex]
        for i, f in enumerate(fs):
            n = V(0, 0, 0); c = vs[f[0]]
            for a, b in zip(f[1:], f[2:]): n += (vs[a] - c).cross(vs[b] - c)
            ax = max(range(3), key=lambda q: abs(n[q]))
            if ax == grain and ends: E.append(i); U.append([at(ends, w[0] + (vs[q][o1] - mn[0]) * sc, w[1] + (vs[q][o2] - mn[1]) * sc) for q in f])
            elif ax == grain: U.append([(vs[q][o1] / 2 * k + off[0], vs[q][o2] / 2 * k + off[1]) for q in f])
            else: o = 3 - ax - grain; U.append([(vs[q][grain] / 2 * k + off[0], vs[q][o] / 2 * k + off[1]) for q in f])
        n0 = s.put(vs, fs, U, mat, var, M, jit)
        for i in E: s.m[n0 + i] = s.mat('goods')
        return n0
    def take(s, b, mat, M, var, k, grain, ends, jit): b.verts.ensure_lookup_table(); b.verts.index_update(); v, f = [q.co.copy() for q in b.verts], [[q.index for q in f.verts] for f in b.faces]; b.free(); return s.local(v, f, mat, M, var, k, grain, jit, ends)
    def block(s, w, h, d, mat, M=None, bev=.004, var=1.0, k=1.0, grain=None, seg=1, ends=None, jit=.05):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(w, h, d), verts=b.verts)
        if bev: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bev, min(w, h, d) * .32), segments=seg, profile=.5, affect='EDGES')
        return s.take(b, mat, M, var, k, (w, h, d).index(max(w, h, d)) if grain is None else grain, ends, jit)
    def slab(s, pts, d, mat, M=None, bev=.001, var=1.0, k=1.0, grain=0, jit=.03, sharp=.6):
        """Flat outline (x, y) with thickness d along z and bevelled edges."""
        b = bmesh.new(); f = b.faces.new([b.verts.new((x, y, -d / 2)) for x, y in pts]); e = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, 0, d), verts=[q for q in e['geom'] if isinstance(q, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if bev: bmesh.ops.bevel(b, geom=[x for x in b.edges if x.calc_face_angle(0) > 1.2 and abs(x.verts[0].co.z - x.verts[1].co.z) < 1e-6], offset=bev, segments=1, profile=.5, affect='EDGES')
        return s.take(b, mat, M, var, k, grain, None, jit)
    def ribbon(s, path, wid, th, mat, M=None, var=1.0, k=1.0):
        """Flat strip that follows a line in the plane x = 0: path = (y, z), wid = width at t."""
        p = [V(0, a, b) for a, b in path]; N = len(p); P = []
        for j in range(N): t = (p[min(j + 1, N - 1)] - p[max(j - 1, 0)]).normalized(); n = V(1, 0, 0).cross(t); w = wid(j / (N - 1)) / 2; P.append([p[j] + V(x * w, 0, 0) + n * y * th / 2 for x, y in ((-1, -.3), (-.75, -1), (.75, -1), (1, -.3), (1, .3), (.75, 1), (-.75, 1), (-1, .3))])
        s.sheet(lambda u, v: P[round(v * (N - 1))][round(u * 8) % 8], 8, N - 1, mat, var=var, M=M, k=k, out=lambda c: c - min(p, key=lambda q: (q - c).length)); return P
OUT, WANT = [], None
def done(K, n, dist=.4, ground=0, angle=64, ao=True, samples=36, **o):
    """Bake the shade, then normals that keep large faces flat and let small bevels turn the light."""
    if WANT and n not in WANT: return
    ob = K.build(n, ao=ao, dist=dist, ground=ground, angle=angle, samples=samples, **o); me = ob.data
    if K.crisp:
        b = bmesh.new(); b.from_mesh(me)
        for e in b.edges:
            if len(e.link_faces) == 2 and all(f.index in K.crisp for f in e.link_faces) and e.calc_face_angle(0) > .35: me.edges[e.index].use_edge_sharp = True
        b.free()
    m = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 50; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); ob.modifiers.clear(); ob.data = new; new.name = n; OUT.append(ob); return ob

# ----- trade goods -----
def staves(K, rad, H, n, M=None, rows=4, k=3.0, mat='oak'):
    for i in range(n):
        a = i / n * math.tau; w = math.tau / n / 2; cs = [(-w, -.0045), (-w * .90, 0), (w * .90, 0), (w, -.0045)]
        K.sheet(lambda u, v: (lambda c, y: ((rad(y) + c[1]) * math.cos(a + c[0]), y, -(rad(y) + c[1]) * math.sin(a + c[0])))(cs[round(u * 3)], v * H), 3, rows, mat, out=lambda c: V(c.x, 0, c.z), var=K.r.uniform(.72, 1.12), M=M, k=k)
def hoops(K, rad, y0, y1, t0, t1, M=None, n=18, th=.010):
    """A bundle of split willow hoops: in the 17th century casks were bound with wood, not with iron."""
    ym = (y0 + y1) / 2; K.turn([(rad(y0) - .001, y0), (rad(y0) + th, y0 + .003), (rad(ym) + th, ym), (rad(y1) + th, y1 - .003), (rad(y1) - .001, y1)], n, 'goods', M, a0=K.r.random() * 6, R='hoop', rep=.64, tv=[t0, t0 + .01, (t0 + t1) / 2, t1 - .01, t1], var=K.r.uniform(.9, 1.1))
def boards(K, r, nb, mat, M, k=3.0, ch=.0025):
    """Round head of a cask, made of boards; lies in the plane y = 0 and looks up."""
    for b in range(nb):
        x0, x1 = -r + 2 * r * b / nb, -r + 2 * r * (b + 1) / nb; xs = [lerp(x0, x1, i / 3) for i in range(4)]; h = lambda x: math.sqrt(max(0, r * r - x * x)); o = [(x, h(x)) for x in xs] + [(x, -h(x)) for x in xs[::-1]]; o = [p for i, p in enumerate(o) if math.dist(p, o[i - 1]) > 1e-5]; cx, cz = (x0 + x1) / 2, 0
        n = len(o); I = [(cx + (x - cx) * (1 - ch * 2 / (x1 - x0) * 1.2), z * (1 - ch / r)) for x, z in o]; K.local([(x, 0, z) for x, z in I] + [(x, -ch, z) for x, z in o], [list(range(n))] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], mat, M, K.r.uniform(.8, 1.1), k, 2)
def fish(K, M, L=.25, R='fishA', bend=.0, var=1.0, fat=1.0):
    X = [0, .045, .13, .28, .47, .66, .80, .875]; D = [.007, .036, .062, .088, .094, .070, .036, .022]; na = 4; f = lambda x, z: z + bend * (x - .45) ** 2 * L
    K.sheet(lambda u, v: (lambda i, a: ((X[i] - .45) * L, math.sin(a) * D[i] * L * .62 * fat, f(X[i], -math.cos(a) * D[i] * L)))(round(u * 7), v * math.pi), 7, na, 'goods', R, tu=X, tv=[.5 - .5 * math.cos(j / na * math.pi) for j in range(na + 1)], out=(0, 1, 0), var=var, M=M)
    T = [(.872, -.022), (1.0, -.088), (.935, 0), (1.0, .088), (.872, .022)]; K.put([V((x - .45) * L, .0035, f(x, z * L)) for x, z in T], [[0, 2, 1], [0, 4, 2], [4, 3, 2]], [[at(R, T[i][0], .5 + T[i][1] * 5) for i in q] for q in ([0, 2, 1], [0, 4, 2], [4, 3, 2])], 'goods', var, M)
def heap(K, r, n, c, hgt, R, M=None, var=1.0, rz=None):
    """Heap in a round or (rz given) square space: n by n squares, a new piece of the picture every c squares."""
    P, F, U = [], [], []; sq = rz is not None; rz = rz or r; g = lambda i, j: (lerp(-1, 1, i / n), lerp(-1, 1, j / n)); q = {}
    def pt(i, j):
        if (i, j) not in q:
            x, z = g(i, j); d = math.hypot(x, z)
            if not sq and d > 1: x, z = x / d, z / d
            q[(i, j)] = len(P); P.append(V(x * r, hgt(x, z), z * rz))
        return q[(i, j)]
    for j in range(n):
        for i in range(n):
            cs = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if not sq and sum(math.hypot(*g(*k)) < .999 for k in cs) < 1: continue
            f = [pt(*k) for k in cs]; a, b = g(i // c * c, j // c * c); e = 2 * c / n; u = [at(R, clamp((P[k].x / r - a) / e, 0, 1), clamp((P[k].z / rz - b) / e, 0, 1)) for k in f]; F.append(f); U.append(u)
    K.put(P, F, U, 'goods', var, M)
def sack(K, M, h, R, prof, nu=22, nv=10, sq=2.7, fold=.05, var=1.0, neck=None, seed=0):
    P = even([(r, y, 0) for r, y in spline(prof, 4)], nv); r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    def fn(u, v):
        a = u * math.tau; p = P[round(v * nv)]; c, s = math.cos(a), math.sin(a); k = (abs(c) ** sq + abs(s) ** sq) ** (-1 / sq); k = lerp(1, k, clamp(p.x * 1.6 - .5, 0, 1)); y = p.y; lump = .025 * math.sin(2 * a + ph[0]) + .02 * math.sin(3 * a + ph[1] + y * 5) + .014 * math.sin(5 * a + ph[2] - y * 9)
        w = ss((v - .35) / .5) * fold if neck is None else math.exp(-((v - neck) / .16) ** 2) * fold; rr = p.x * R * k * (1 + lump + w * math.sin(8 * a + ph[3] + math.sin(a * 2) * .6)); sag = .016 * math.sin(4 * a + ph[4]) * v + .012 * math.sin(y * 34 + 2 * math.sin(2 * a + ph[5])) * (1 - v) * (v > 0)
        return (c * rr, max(0, y * h + sag * h * 1.4 * (v > .05)), s * rr)
    K.sheet(fn, nu, nv, 'goods', 'weave', 2, 2, out=lambda c: V(c.x, (c.y - h * .45) * .4, c.z), var=var, M=M); return fn
OPEN = [(.82, 0), (.98, .05), (1.05, .22), (1.02, .50), (.92, .76), (.88, .90), (.93, .985), (1.02, .985), (1.07, .92), (1.03, .85)]
SHUT = [(.82, 0), (.98, .05), (1.06, .22), (1.04, .46), (.86, .66), (.52, .78), (.22, .835), (.17, .865), (.24, .92), (.36, .985)]

def herring():
    K = G(101); H, r0, r1 = .60, .168, .203; rad = lambda y: r0 + (r1 - r0) * math.sin(math.pi * clamp(y / H, 0, 1)) ** .85; staves(K, rad, H, 14)
    K.turn([(r0 - .003, H - .0005), (r0 - .015, H - .004), (r0 - .016, H - .11)], 14, 'oak', a0=math.pi / 14, k=3, var=.95)
    for y0, y1, t0, t1 in ((.012, .080, 0, .75), (.135, .182, .5, 1), (.418, .465, 0, .5), (.505, .573, .25, 1)): hoops(K, rad, y0, y1, t0, t1, n=16)
    y = H - .062; K.turn([(r0 - .014, y), (0, y + .001)], 14, 'goods', R='brine', cu=14)
    r = K.r
    for i, (ang, o, dy, L, b) in enumerate(((.3, -.112, -.012, .205, .5), (.3 + math.pi, -.056, -.006, .25, .1), (.3, .0, -.008, .262, 0), (.3 + math.pi, .056, -.004, .25, -.1), (.3, .110, -.012, .20, -.5), (1.35, -.082, .012, .232, .35), (1.35 + math.pi, -.026, .016, .258, 0), (1.42, .030, .012, .255, -.1), (1.35 + math.pi, .086, .012, .225, .3), (2.45, -.035, .034, .245, .2), (2.3 + math.pi, .030, .036, .25, -.25))):
        fish(K, T(math.sin(ang) * o, y + dy, math.cos(ang) * o, r.uniform(-.05, .05), ang, r.uniform(-.05, .05)), L, 'fishA' if i % 3 else 'fishB', b, r.uniform(.94, 1.12))
    done(K, 'good_herring', .25)
def wheel(K, M, r, h, a0=0, a1=math.tau, n=20, var=1.0, flat=False):
    """A cheese, whole or with a piece cut out."""
    e = min(h * .34, .034); q = lambda s, t: (r - e + math.cos(t) * e, h / 2 + s * (h / 2 - e + math.sin(t) * e)); prof = [(r * .62, 0), q(-1, .95), q(-1, .35), (r + h * .035, h * .5), q(1, .35), q(1, .95), (r * .72, h), (r * .38, h * .996), (0, h * .99)]
    full = a1 - a0 > 6.2; K.turn(prof, n, 'goods', M, a0=a0, arc=a1 - a0, R='rind', cu=lambda j: 2 if j < 6 else 5 if n % 5 == 0 else n, cv=2, var=var)
    if not full:
        for a, s in ((a0, 1), (a1, -1)): pts = [(0, 0)] + prof; P = [V(math.cos(a) * x, y, -math.sin(a) * x) for x, y in pts]; f = list(range(len(pts))); f = f if s > 0 else f[::-1]; K.put(P, [f], [[at('paste', pts[i][0] / (r * 1.06), pts[i][1] / max(h * 1.02, r * .8)) for i in f]], 'goods', 1.05, M)
def cheese():
    K = G(102)
    for i, z in enumerate((-.155, 0, .155)): K.block(.86, .026, .150, 'spar', T(0, .045, z, 0, 0, 0), .003, (1, .88, 1.08)[i], 3, ends='end')
    for x in (-.30, .30): K.block(.07, .032, .44, 'spar', T(x, .016, 0), .004, .8, 3, ends='end')
    y = .058; wheel(K, T(-.17, y, -.02, 0, .4), .180, .105, var=1); wheel(K, T(-.165, y + .105, -.015, .0, 2.0), .172, .098, var=.92); wheel(K, T(-.175, y + .203, -.02, .012, 5.45), .165, .095, 0, math.tau * .82, 20, 1.04); wheel(K, T(.115, y, .155, 0, 1.15), .165, .095, 0, math.tau * .13, 4, 1.04)
    ed = [(0, .002), (.036, .004), (.062, .030), (.071, .062), (.062, .096), (.036, .118), (0, .123)]
    for x, z, yy, v in ((.135, -.13, 0, 1.0), (.285, -.055, 0, .92), (.300, .095, 0, 1.06), (.225, -.055, .108, 1.0)): K.turn([(a * 1.02, b) for a, b in ed], 12, 'goods', T(x, y + yy, z, K.r.uniform(-.1, .1), K.r.random() * 6), R='rind', cu=3, cv=3, var=v)
    done(K, 'good_cheese', .3)
def scoop(K, M, L=.15, r=.045, mat='spar'):
    """Wooden scoop: a half round tray, open in front (+z), with a handle."""
    n = 6; K.sheet(lambda u, v: (-math.cos(u * math.pi) * r * (1 + .15 * v), r * .75 - math.sin(u * math.pi) * r * (1 + .05 * v), v * L), n, 1, mat, out=lambda c: V(c.x, c.y - r, 0), M=M, k=5); K.sheet(lambda u, v: (-math.cos(u * math.pi) * (r - .006) * (1 + .15 * v), r * .75 - math.sin(u * math.pi) * (r - .006) * (1 + .05 * v), v * L), n, 1, mat, out=lambda c: V(-c.x, r - c.y, 0), M=M, k=5, var=.9)
    K.sheet(lambda u, v: (-math.cos(u * math.pi) * lerp(r - .006, r, v) * 1.15, r * .75 - math.sin(u * math.pi) * lerp(r - .006, r, v) * 1.05, L), n, 1, mat, out=(0, 0, 1), M=M, k=5, var=1.1); P = [(-math.cos(i / n * math.pi) * r, r * .75 - math.sin(i / n * math.pi) * r, 0) for i in range(n + 1)]; K.local(P, [list(range(n + 1))], mat, M, .95, 5); K.local([(x, y, .006) for x, y, z in P], [list(range(n + 1))[::-1]], mat, M, .85, 5)
    K.pipe([(0, .012, .004), (0, .016, -.05), (0, .02, -.095), (0, .02, -.115)], lambda t: .0095 + .004 * math.sin(t * 5), mat, 6, M, k=5)
def salt():
    K = G(103); R, h = .215, .50; sack(K, T(), h, R, OPEN, seed=4); bump = lambda x, z: h * .845 + .085 * math.exp(-((x + .1) ** 2 + (z + .15) ** 2) * 2.6) + .012 * math.sin(x * 7 + 1) * math.cos(z * 6) - .03 * (x * x + z * z)
    heap(K, R * .93, 8, 2, bump, 'salt', var=1.12); scoop(K, T(.055, h * .875, .035, -.42, 2.5, .15), .14, .043)
    r = K.r
    for i in range(3): a = r.uniform(.6, 2.4); heap(K, r.uniform(.03, .055), 2, 2, lambda x, z: .009 * max(0, 1 - x * x - z * z), 'salt', T(math.cos(a) * .27, .001, math.sin(a) * .27, 0, i), 1.05)
    done(K, 'good_salt', .3)
def grain():
    K = G(104); R, h = .215, .54; M = T(-.20, 0, .06); sack(K, M, h, R, OPEN, seed=8); heap(K, R * .93, 8, 2, lambda x, z: h * .85 + .075 * math.exp(-((x - .1) ** 2 + z * z) * 2.2) - .025 * (x * x + z * z) + .01 * math.sin(6 * x + 2) * math.sin(5 * z), 'grain', M, 1.1)
    M = T(.235, 0, -.07, 0, .5); fn = sack(K, M, .70, .225, SHUT, nv=12, sq=2.5, fold=.30, neck=.80, var=.93, seed=15)
    ym = .70 * .857; K.pipe([(math.cos(a) * .046, ym + .004 * math.sin(a * 2) + d, math.sin(a) * .046) for d in (0,) for a in [i / 10 * math.tau for i in range(10)]], .008, 'rope', 5, M, closed=True); K.pipe([(math.cos(a) * .047, ym + .014 + .004 * math.cos(a), math.sin(a) * .047) for a in [i / 10 * math.tau for i in range(10)]], .008, 'rope', 5, M, closed=True)
    K.pipe([(.046, ym + .006, .012), (.075, ym - .012, .03), (.085, ym - .06, .035), (.105, ym - .10, .03)], .0065, 'rope', 5, M)
    heap(K, .085, 4, 2, lambda x, z: .022 * max(0, 1 - (x * x + z * z)) ** .8, 'grain', T(-.12, .001, .335, 0, .4), 1.1); heap(K, .04, 2, 2, lambda x, z: .01 * max(0, 1 - (x * x + z * z)), 'grain', T(.02, .001, .36, 0, 1.4), 1.05)
    done(K, 'good_grain', .3)
def timber():
    K = G(105); r = K.r
    for x in (-.62, .62): K.block(.09, .07, .62, 'timber', T(x, .035, 0), .005, .9, 3, ends='end')
    y = .07
    for z, w in ((-.215, .16), (-.03, .165), (.175, .20)): K.block(2.0 + r.uniform(-.07, .05), .15, w, 'spar', T(r.uniform(-.03, .03), y + .075, z, 0, r.uniform(-.006, .006)), .008, r.uniform(.78, .95), 2, ends='end')
    y += .15
    for l, (n, t) in enumerate(((3, .040), (3, .036), (3, .036), (2, .036))):
        w = .19; z0 = -(n - 1) / 2 * (w + .006)
        for i in range(n): K.block(2.0 + r.uniform(-.10, .06), t, w - r.uniform(0, .02), 'spar', T(r.uniform(-.04, .04), y + t / 2, z0 + i * (w + .006) + r.uniform(-.006, .006) - (.09 if n == 2 else 0), 0, r.uniform(-.012, .012)), .003, r.uniform(.86, 1.18), 2, ends='end')
        y += t
    top = y + .009
    for x in (-.63, .66):
        o = [(.305, .080), (.306, .215), (.298, .225), (.297, .335), (.105, top + .002), (.09, top), (-.19, top), (-.200, top - .006), (-.299, .333), (-.300, .225), (-.306, .215), (-.306, .080), (-.29, .066), (.29, .066)]; q = [V(x + .01 * math.sin(i), b, a) for i, (a, b) in enumerate(o)]; K.pipe(q, .0095, 'rope', 6, closed=True, caps=False)
        K.pipe([(x + .012 * math.cos(a), top + .012 + .003 * a, .02 + .018 * math.sin(a)) for a in [i * .9 for i in range(8)]], .0085, 'rope', 5); K.pipe([(x + .01, top + .02, .03), (x + .05, top + .012, .07), (x + .07, top + .004, .13), (x + .11, top + .002, .16)], .008, 'rope', 5)
    done(K, 'good_timber', .35)
def roll(K, M, L, r, mat, seed=0, k=4.0, turns=2.4):
    """A roll of cloth lying along x, with its loose edge and the spiral on both ends."""
    q = random.Random(seed); f = lambda a: r - .012 * a / math.tau; n = 14; st = [0, .06, .5, .94, 1]; wob = [q.uniform(-.004, .004) for _ in range(5)]
    K.sheet(lambda u, v: (lambda a, i: ((st[i] - .5) * L, (f(a) + wob[i]) * math.sin(a) - .004 * (i in (0, 4)), (f(a) + wob[i]) * math.cos(a)))(u * math.tau, round(v * 4)), n, 4, mat, out=lambda c: V(0, c.y, c.z), M=M, k=k); K.sheet(lambda u, v: ((u - .5) * L, 0, lerp(r - .012, r, v) + wob[round(u * 4)]), 4, 1, mat, out=(0, -1, 0), M=M, k=k, var=.5)
    N = round(turns * 11)
    for s in (1, -1): K.sheet(lambda u, v: (lambda a: (s * (L / 2 - (.013 if v else -.002 * u)), max(.0, f(a) - (.012 + .010 * turns / 2.4 if v else 0)) * math.sin(a), max(.0, f(a) - (.012 if v else 0)) * math.cos(a)))(u * turns * math.tau) if False else (lambda a, R: (s * (L / 2 + (-.012 if v else .001)), R * math.sin(a), R * math.cos(a)))(u * turns * math.tau, max(.002, lerp(r, .012, u) - (0 if not v else (r - .012) / turns * .96))), N, 1, mat, out=(s, 0, 0), M=M, k=k, var=1.05)
def tie(K, M, w, h, r=.006, n=5, m=None):
    """Cord round a soft bundle: rounded rectangle w by h in the plane x = 0."""
    p = [(0, math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * h / 2, math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * w / 2) for a in [(i + .5) / 12 * math.tau for i in range(12)]]; K.pipe(p, r, 'rope', n, M, closed=True)
def folded(K, M, w, h, d, mat, layers=3, k=4.0, var=1.0):
    """Cloth folded into a flat pack: the folds show in front, the layers at the ends."""
    t = h / layers
    for i in range(layers):
        y = i * t; e = K.r.uniform(-.008, .008); c = [(-d / 2 + .004, .001), (d / 2 - t * .5 + e, .0005), (d / 2 - t * .1 + e, t * .2), (d / 2 + e, t * .5), (d / 2 - t * .1 + e, t * .8), (d / 2 - t * .5 + e, t * .985), (-d / 2 + .004, t * .97)]; bow = lambda x: -.006 * (2 * x) ** 4
        K.sheet(lambda u, v: ((v - .5) * w, y + c[round(u * 6)][1] + bow(v - .5) * (i + 1), c[round(u * 6)][0]), 6, 2, mat, out=lambda q: V(0, q.y - y - t / 2, q.z), M=M, k=k, var=var * K.r.uniform(.92, 1.06))
        for s in (1, -1): f = list(range(7)); K.local([(s * w / 2, y + b + bow(.5) * (i + 1), a) for a, b in c], [f if s < 0 else f[::-1]], mat, M, var * .82, k, 2)
        K.local([(s * w / 2, y + b + bow(.5) * (i + 1), -d / 2 + .004) for s, b in ((-1, .001), (-1, t * .97), (1, t * .97), (1, .001))], [[0, 1, 2, 3]], mat, M, var * .9, k, 0)
def cloth():
    K = G(106); h = .27; W, D = .98, .52
    def bale(u, v):  # bale in sacking, pulled in by three cords
        a = u * math.tau; x = [-1, -.97, -.66, -.55, -.44, -.13, 0, .13, .44, .55, .66, .97, 1][round(v * 12)]; pin = sum(math.exp(-((x - c) / .09) ** 2) for c in (-.55, 0, .55)); e = .80 if abs(x) == 1 else 1; cs, sn = math.cos(a), math.sin(a); q = (abs(cs) ** 5 + abs(sn) ** 5) ** -.2; return (x * W / 2, h / 2 + max(-h / 2, sn * q * h / 2 * e * (1.03 - .06 * pin + .012 * math.sin(3 * a + x * 4))), cs * q * D / 2 * e * (1.03 - .05 * pin))
    K.sheet(bale, 16, 12, 'goods', 'weave', 2, 1, out=lambda c: V(0, c.y - h / 2, c.z)); [K.local([bale(i / 16, 0 if s < 0 else 1) for i in range(16)], [list(range(16))[::s]], 'goods', None, .8, 1, 0, ends='weave') for s in (-1, 1)]
    for x in (-.55, 0, .55): tie(K, T(x * W / 2, h / 2, 0), D * .985, h * .985, .0065)
    folded(K, T(-.17, h * 1.0, .0, 0, .05), .52, .135, .40, 'clothred', 3); folded(K, T(-.165, h + .136, .005, 0, -.03), .50, .085, .38, 'wool', 2); tie(K, T(-.27, h + .112, .0, 0, .05), .405, .236, .0055); tie(K, T(-.07, h + .112, .0, 0, .05), .405, .236, .0055)
    roll(K, T(.255, h + .082, .115, 0, math.pi / 2 + .1), .56, .080, 'clothblue', 2); roll(K, T(.385, h + .078, .06, 0, math.pi / 2 + .02), .52, .076, 'wool', 3) if False else None; roll(K, T(.40, h + .077, .03, 0, math.pi / 2 - .06), .54, .075, 'clothred', 3); roll(K, T(.325, h + .205, .05, 0, math.pi / 2 + .03), .58, .072, 'clothblue', 5)
    # lead seal of the cloth hall, on a string from the red pack
    K.pipe([(-.05, h + .10, .205), (-.045, h + .07, .222), (-.045, h + .035, .224)], .0018, 'rope', 4); K.turn([(0, -.003), (.017, -.003), (.0185, 0), (.017, .003), (0, .003)], 12, 'goods', T(-.045, h + .018, .226, math.pi / 2), R='lead', cu=12, cv=4)
    done(K, 'good_cloth', .3)
def beer():
    K = G(107); L, r0, r1 = .66, .175, .218; rad = lambda y: r0 + (r1 - r0) * math.sin(math.pi * clamp(y / L, 0, 1)) ** .85; y = .315
    for x in (-.235, .235):
        M = T(x, y, -L / 2, math.pi / 2, 0, 0) @ T(0, 0, 0, 0, K.r.random() * .4); staves(K, rad, L, 14, M, 4)
        for y0, y1, t0, t1 in ((.012, .080, 0, .75), (.160, .206, .5, 1), (L - .206, L - .160, 0, .5), (L - .080, L - .012, .25, 1)): hoops(K, rad, y0, y1, t0, t1, M, 16)
        K.turn([(r0 - .003, L - .0005), (r0 - .015, L - .004), (r0 - .016, L - .032)], 14, 'oak', M, a0=math.pi / 14, k=3, var=.95); boards(K, r0 - .015, 4, 'oak', M @ T(0, L - .030, 0, 0, .3)); K.turn([(r0 - .015, .030), (r0 - .015, 0), (r0 - .003, 0)][::1], 14, 'oak', M, k=3, var=.8); K.local([(math.cos(i / 14 * math.tau) * (r0 - .012), .028, math.sin(i / 14 * math.tau) * (r0 - .012)) for i in range(14)], [list(range(14))], 'oak', M, .75, 3, 2)
        K.turn([(.024, 0), (.024, .008), (.021, .012), (0, .013)], 8, 'spar', T(x, y + r1 - .004, 0), k=4)
    for z in (-.215, .215):
        K.block(1.04, .10, .10, 'timber', T(0, .05, z), .006, .95, 3, ends='end')
        for x, s in ((-.42, 1), (-.05, -1), (.05, 1), (.42, -1)): K.slab([(0, 0), (.13, 0), (0, .075)] if s > 0 else [(0, 0), (0, .075), (-.13, 0)], .075, 'timber', T(x - (.02 if abs(x) > .1 else .0) * s, .10, z), .004, 1.05, 3)
    # brass tap, low in the head of the right-hand cask
    M = T(-.235, y - .115, L / 2 - .030); K.turn([(.017, 0), (.017, .012), (.0125, .018), (.0105, .040), (.0155, .046), (.0155, .074), (.0105, .080), (.0095, .118), (.0125, .121), (.0125, .126), (.006, .1265), (.0055, .11)], 10, 'brass', M @ T(0, 0, 0, math.pi / 2)); K.pipe([(0, -.026, .060), (0, -.02, .060), (0, .026, .060), (0, .036, .060)], lambda t: (.007, .0095, .0105, .006)[round(t * 3)], 'brass', 8, M); K.block(.050, .013, .007, 'brass', M @ T(0, .044, .060), .002); K.pipe([(0, 0, .112), (0, -.014, .117), (0, -.034, .117)], .0068, 'brass', 7, M)
    done(K, 'good_beer', .35)
def balance(K, M, w=.24, drop=.15, r=.036, mat='brass'):
    """Small hand scales: hangs from (0, 0, 0)."""
    K.pipe([(math.cos(a) * .010, .008 + math.sin(a) * .010, 0) for a in [i / 8 * math.tau for i in range(8)]], .0017, mat, 5, M, closed=True); K.slab([(-.006, .0), (.006, .0), (.009, -.030), (.004, -.056), (-.004, -.056), (-.009, -.030)], .003, mat, M, .0006); y = -.052
    K.pipe([(lerp(-w / 2, w / 2, i / 8), y - .004 * abs(i / 4 - 1) ** 2 * 2 + (.004 if i in (0, 8) else 0), 0) for i in range(9)], lambda t: .0018 + .0032 * (1 - abs(2 * t - 1)), mat, 6, M); K.slab([(-.0035, 0), (.0035, 0), (0, .046)], .0015, mat, M @ T(0, y, 0), 0)
    for s in (1, -1):
        x, yb = s * w / 2, y - .008; K.turn([(0, 0), (r * .55, .0025), (r * .88, .009), (r, .017), (r + .0015, .018), (r - .002, .0175), (r * .85, .0105), (r * .5, .004), (0, .0017)], 12, mat, M @ T(x, yb - drop, 0)); K.ball2(.003, mat, M @ T(x, yb, 0), 6, 4)
        for i in range(3): a = i / 3 * math.tau + .5; K.pipe([(x, yb, 0), (x + math.cos(a) * r, yb - drop + .018, math.sin(a) * r)], .0009, 'rope', 3, M, caps=False)
def spice():
    K = G(108); W, H, D = .64, .30, .40; t = .018
    for s in (1, -1):
        for i in range(2): K.block(W, H / 2 - .001, t, 'waxed', T(0, .02 + H / 4 + i * H / 2, s * (D / 2 - t / 2)), .002, K.r.uniform(.85, 1.1), 3, 0, ends='end'); K.block(t, H / 2 - .001, D - 2 * t, 'waxed', T(s * (W / 2 - t / 2), .02 + H / 4 + i * H / 2, 0), .002, K.r.uniform(.85, 1.1), 3, 2)
    K.block(W + .03, .035, D + .03, 'waxed', T(0, .0175, 0), .006, .8, 3); top = .02 + H
    K.block(.010, .10, D - 2 * t, 'waxed', T(0, top - .058, 0), .002, 1, 3, 2); K.block(W - 2 * t, .10, .010, 'waxed', T(0, top - .060, 0), .002, 1, 3, 0)
    cx, cz, hx, hz = (W - 2 * t + .01) / 4, (D - 2 * t + .01) / 4, (W - 2 * t - .01) / 4, (D - 2 * t - .01) / 4; y = top - .045; b = lambda a, p: lambda x, z: y + a * (1 - x * x) * (1 - z * z) + p * math.sin(3 * x + 1) * math.cos(2.5 * z)
    heap(K, hx, 4, 2, b(.028, .004), 'pepper', T(-cx, 0, cz), 1.2, hz); heap(K, hx, 4, 2, b(.026, .004), 'clove', T(-cx, 0, -cz), 1.2, hz); heap(K, hx, 2, 1, lambda x, z: y - .012, 'pepper', T(cx, 0, -cz), .5, hz); heap(K, hx, 2, 1, lambda x, z: y - .015, 'cinna', T(cx, 0, cz), .4, hz); r = K.r
    for i in range(13):  # nutmegs
        l = 0 if i < 8 else 1; x, z = ((-.095 + (i % 4) * .062 + (i // 4) * .02, -.042 + (i // 4) * .062) if not l else (-.07 + (i - 8) * .040, -.012 + .03 * ((i * 7) % 3 - 1))); K.ball2(.0165, 'goods', T(cx + x * .92, y + .002 + l * .020, -cz + z, r.uniform(-1, 1), r.random() * 6, r.uniform(-1, 1), (1, 1.32, 1)), 7, 4, R='nutmeg', cu=7, cv=4, var=r.uniform(.95, 1.25))
    for i in range(11):  # cinnamon: rolled bark, a double curl at the end
        l = 0 if i < 5 else 1 if i < 9 else 2; k = i - (0, 5, 9)[l]; rr = r.uniform(.0085, .011); M = T(cx + r.uniform(-.012, .012), y - .004 + l * .017, cz - (.062, .046, .018)[l] + k * .031, 0, math.pi / 2 + r.uniform(-.06, .06), r.uniform(-.02, .02)) @ T(0, 0, 0, 0, 0, 0); Lc = r.uniform(.21, .245)
        K.pipe([(0, 0, -Lc / 2), (0, 0, Lc / 2)], rr, 'cinnatmp', 6, M @ T(0, 0, 0, 0, 0, r.random()), caps=False); n0 = len(K.f) - 6
        for f in range(n0, len(K.f)): j = f - n0; K.m[f] = K.mat('goods'); K.uv[f] = [at('cinna', a, c) for a, c in ((0, j / 6), (0, (j + 1) / 6), (1, (j + 1) / 6), (1, j / 6))]; K.k[f] = r.uniform(1.0, 1.25)
        for s in (1, -1): K.put([V(math.cos(a) * rr, math.sin(a) * rr, s * Lc / 2) for a in [q / 6 * math.tau for q in range(6)]] + [V(0, 0, s * (Lc / 2 - .008))], [[q, (q + 1) % 6, 6][::s] for q in range(6)], [[at('cinna', .5, .5)] * 3] * 6, 'goods', .55, M)
    if 'cinnatmp' in K.mats: i = K.mats.index('cinnatmp'); K.mats.pop(i); K.m = [m - (m > i) for m in K.m]
    # lid, open and leaning back, with iron hinges; the scales hang from a peg on the inside
    L = T(0, top + .002, -D / 2 + .004, -.22)
    for i in range(2): K.block(W + .02, D / 2 - .001, t, 'waxed', L @ T(0, D / 4 + i * D / 2, 0), .002, (.9, 1.05)[i], 3, 0, ends='end')
    for x in (-.25, .25): K.block(.035, D * .8, .014, 'waxed', L @ T(x, D * .5, t / 2 + .007), .003, .85, 3); K.block(.028, .10, .004, 'iron', L @ T(x * .86, .055, t / 2 + .003), .001); K.block(.028, .05, .004, 'iron', T(x * .86, top - .028, -D / 2 - .002), .001)
    K.pipe([(0, 0, 0), (0, 0, .040)], .006, 'spar', 6, L @ T(0, D * .90, t / 2), k=4); balance(K, L @ T(0, D * .90 - .012, t / 2 + .030) @ T(0, 0, 0, .22), .25, .155, .040)
    K.block(.07, .09, .004, 'iron', T(0, top - .05, D / 2 + .002), .0015); K.block(.012, .028, .002, 'black', T(0, top - .055, D / 2 + .0045), 0)
    done(K, 'good_spice', .16)
def closed():
    K = G(109); W, H, D = .76, .50, .52; r = K.r; t = .022
    for s in (1, -1):
        for i in range(3): K.block(W, H / 3 - .003, t, 'spar', T(0, .03 + H / 6 + i * H / 3, s * (D / 2 - t / 2)), .003, r.uniform(.72, 1.0), 2.5, 0, ends='end'); K.block(t, H / 3 - .003, D - 2 * t, 'spar', T(s * (W / 2 - t / 2), .03 + H / 6 + i * H / 3, 0), .003, r.uniform(.72, 1.0), 2.5, 2)
        for x in (-.29, .29): K.block(.075, H, .020, 'spar', T(x, .03 + H / 2, s * (D / 2 + .010)), .004, r.uniform(.6, .8), 2.5, 1, ends='end')
        K.block(.06, .03, D + .04, 'spar', T(s * .29, .015, 0), .004, .7, 2.5, 2, ends='end')
    for i in range(3): K.block(W + .03, .024, D / 3 + .009, 'spar', T(0, .042 + H, (i - 1) * (D / 3 + .012)), .003, r.uniform(.8, 1.05), 2.5, 0, ends='end')
    for x in (-.29, .29):
        for y in (.09, .27, .46): [K.ball2(.007, 'iron', T(x + dx, y, D / 2 + .019, math.pi / 2), 6, 2, .5, 1) for dx in (-.018,)]
    y1 = .054 + H; q = .008
    a = [(-.0, y1 + q, z) for z in (-.24, 0, .24)] + [(0, y1 - .006, D / 2 + .012), (0, H * .7, D / 2 + q), (0, .16, D / 2 + q), (0, .024, D / 2 + .004), (0, .016, 0), (0, .024, -D / 2 - .004), (0, H * .5, -D / 2 - q), (0, y1 - .006, -D / 2 - .012)]; K.pipe(a, .010, 'rope', 6, closed=True)
    b = [(x, y1 + q + (.016 if x == 0 else 0), .03) for x in (-.36, -.12, 0, .12, .36)] + [(W / 2 + .018, y1 - .008, .03), (W / 2 + q, H * .7, .03), (W / 2 + q, .15, .03), (W / 2 + .004, .024, .03), (0, .014, .03), (-W / 2 - .004, .024, .03), (-W / 2 - q, H * .5, .03), (-W / 2 - .018, y1 - .008, .03)]; K.pipe(b, .010, 'rope', 6, closed=True)
    K.pipe([(.030 * math.cos(u) * (1 - u / 40), y1 + .030 + .004 * math.sin(u * 1.5), .03 + .026 * math.sin(u)) for u in [i * .8 for i in range(10)]], .0095, 'rope', 5); K.pipe([(.02, y1 + .03, .05), (.06, y1 + .024, .10), (.11, y1 + .009, .13), (.17, y1 + .009, .12)], .009, 'rope', 5); K.pipe([(-.02, y1 + .03, .04), (-.05, y1 + .028, .09), (-.045, y1 + .009, .15), (-.075, y1 + .009, .19)], .009, 'rope', 5)
    # merchant's mark, burned in: a 4 on a stem over two initials
    z = D / 2 + .0012
    for x, y, w, h, a in ((-.155, .30, .009, .20, 0), (-.180, .345, .008, .085, -.62), (-.150, .318, .085, .008, 0), (-.155, .20, .075, .008, 0), (-.186, .235, .008, .062, 0), (-.124, .235, .008, .062, .28), (-.105, .235, .008, .062, -.28)): K.local([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [[0, 1, 2, 3]], 'black', T(x, y, z, 0, 0, a), 1.6)
    done(K, 'good_closed', .3)
def bracket(K, L, h, x=0):
    """Wrought iron arm that sticks out of a wall (z = 0) along z, with a scroll above it."""
    K.block(.045, h + .16, .010, 'iron', T(0, h / 2 - .02, .005), .003); [K.turn([(.011, 0), (.010, .005), (.005, .009), (0, .010)], 7, 'iron', T(0, y, .010, math.pi / 2)) for y in (h + .03, -.07)]
    K.pipe([(0, 0, 0), (0, 0, L * .5), (0, 0, L - .03)], .0105, 'iron', 4, up=(1, 1, 0)); K.pipe([(0, 0, L - .035), (0, .004, L - .02), (0, .012, L - .006), (0, .032, L)], lambda t: lerp(.0105, .003, t), 'iron', 6)
    p = curl(L * .80, .095, .018, .075, 7.2, 1.55 + math.pi, 12)[::1]; a = [(z, y) for z, y in curl(L * .74, .080, .012, .066, 4.7 + 5.2, 4.7, 13)]; b = [(L * .55, .03), (L * .36, h * .42), (L * .17, h * .72)]; c = curl(.085, h - .035, .055, .012, .35, 5.2, 12); path = spline(a + b + c, 1); K.pipe([(0, y, z) for z, y in path], lambda t: .0075 + .002 * math.sin(t * math.pi), 'iron', 6, sq=1.0)
    K.pipe([(0, y, z) for z, y in [(L * .30, .008)] + curl(L * .30 - .045, .062, .054, .010, -1.4, 3.9, 11)], lambda t: lerp(.007, .005, t), 'iron', 5); [K.pipe([(-.012, y, z), (.012, y, z)], .012, 'iron', 6) for z, y in ((L * .55, .024),)]
def ring(K, M, r, t, mat='iron', n=9, m=5, sx=1, sy=1): K.pipe([(math.cos(a) * r * sx, math.sin(a) * r * sy, 0) for a in [i / n * math.tau for i in range(n)]], t, mat, m, M, closed=True)
def sign():
    K = G(110); L = .78; bracket(K, L, .34); c = .42; w, h = .52, .46; y0 = -.075
    o = [(-w / 2, -h), (w / 2, -h), (w / 2, -.10), (w / 2 - .02, -.075), (w * .30, -.065), (w * .20, -.025), (w * .10, -.004), (0, 0)]; o += [(-x, y) for x, y in o[2:-1][::-1]]; TR = T(0, y0, c, 0, -math.pi / 2)
    K.slab(o, .030, 'paint', TR, .005, 1.0, 2, 1); [K.pipe([(x * .985, y - .006 + .006 * (y < -.3) * 2, s * .016) for x, y in even(o + [o[0]], 26)[:-1]], .0085, 'gold', 5, TR, closed=True) for s in (1, -1)]
    for z in (-.17, .17):
        ring(K, T(0, y0 + .008 - .058, c + z, 0, math.pi / 2), .016, .0035); ring(K, T(0, -.037, c + z, 0, 0, 0), .023, .004, sy=1.3); ring(K, T(0, -.006, c + z, 0, 0), .022, .004)
    for s in (1, -1):  # gilded scales on both sides
        M = TR @ T(0, -.085, s * .017, 0, 0 if s > 0 else math.pi)
        K.pipe([(0, .010, .004), (0, -.05, .004), (0, -.25, .004), (0, -.30, .004)], lambda t: .0055 + .003 * math.sin(t * 9), 'gold', 6, M); K.block(.13, .016, .012, 'gold', M @ T(0, -.31, .004), .004); K.block(.075, .014, .012, 'gold', M @ T(0, -.297, .004), .004); K.pipe([(lerp(-.17, .17, i / 10), -.048 + .020 * math.cos((i / 5 - 1) * 1.5) - .018, .006) for i in range(11)], lambda t: .0042 + .0035 * (1 - abs(2 * t - 1)), 'gold', 6, M); K.ball2(.013, 'gold', M @ T(0, .008, .004), 8, 5)
        for q in (1, -1):
            x = q * .17; K.sheet(lambda u, v: (x + (u * 2 - 1) * .068 * (1 - v * .0), -.225 - math.sin(u * math.pi) * .030 * v, .004 + .012 * math.sin(v * math.pi) ** .5 if 0 < v < 1 else .001), 10, 3, 'gold', out=(0, 0, 1), M=M); K.pipe([(x - .070, -.224, .006), (x + .070, -.224, .006)], .004, 'gold', 5, M); [K.pipe([(x, -.066, .006), (x + d, -.224, .006)], .0022, 'gold', 4, M) for d in (-.062, 0, .062)]
    done(K, 'good_sign', .25, None)

# ----- weapons -----
def pistol():
    """Dutch flintlock pistol, about 1660. The barrel points up (+y), the trigger is at +z, the lock at -x (the right-hand side). The hand closes at (0, 0, 0)."""
    K = G(150); ax = -.0400
    # y, z, half width, half height up and down, slope of the grip in degrees, squareness
    ST = [(-.0765, .0385, .0030, .0040, .0040, 28, 2), (-.0748, .0376, .0105, .0125, .0125, 28, 2), (-.0685, .0346, .0172, .0203, .0200, 28, 2.1), (-.0570, .0291, .0202, .0238, .0232, 28, 2.1), (-.0430, .0220, .0185, .0218, .0212, 28, 2.1), (-.0270, .0138, .0150, .0178, .0175, 27, 2.1), (-.0100, .0052, .0134, .0158, .0158, 26, 2.1), (.0080, -.0035, .0130, .0152, .0154, 25, 2.1), (.0260, -.0120, .0134, .0156, .0158, 23, 2.2), (.0430, -.0190, .0147, .0164, .0162, 17, 2.4), (.0580, -.0238, .0164, .0172, .0162, 10, 2.9), (.0740, -.0270, .0176, .0176, .0150, 4, 3.6),
          (.0950, -.0290, .0180, .0152, .0135, 0, 4.0), (.1250, -.0300, .0180, .0117, .0130, 0, 4.0), (.1600, -.0305, .0177, .0107, .0125, 0, 3.8), (.1860, -.0310, .0158, .0102, .0110, 0, 2.9), (.2150, -.0315, .0138, .0097, .0095, 0, 2.3), (.3000, -.0325, .0125, .0087, .0080, 0, 2.2), (.4000, -.0335, .0113, .0077, .0065, 0, 2.2), (.4180, -.0336, .0110, .0075, .0062, 0, 2.2)]
    SP = spline(ST, 8); pw = lambda x, p: math.copysign(abs(x) ** (2 / p), x)
    def skin(t, a, off=0):
        y, z, w, u, d, f, p = SP[min(len(SP) - 1, round(t * 8))]; f = math.radians(f); lx, lz = pw(math.cos(a), p) * (w + off), pw(math.sin(a), p) * ((d if math.sin(a) > 0 else u) + off); return V(lx, y + lz * math.sin(f), z + lz * math.cos(f))
    ts = [0, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8, 8.5, 9, 9.5, 10, 10.5, 11, 12, 13, 14, 14.5, 15, 15.5, 16, 17, 18, 19]; mid = lambda c: V(0, c.y, SP[min(range(len(SP)), key=lambda i: abs(SP[i][0] - c.y))][1])
    n = 18; N = len(ts) - 1; K.sheet(lambda u, v: skin(ts[round(v * N)], u * math.tau), n, N, 'walnut', out=lambda c: c - mid(c), k=7, grain='v')
    K.local([skin(19, i / n * math.tau) for i in range(n)], [list(range(n))[::-1]], 'walnut', None, .6, 7, 1)
    # brass butt cap with a tongue along both sides, and its button; brass nose at the other end
    tc = lambda a: 2.55 + 1.55 * abs(math.cos(a)) ** 7 + .25 * abs(math.sin(a)) ** 7; q = 7; K.sheet(lambda u, v: (lambda j, a: skin(tc(a) * min(1, (0, .22, .42, .60, .76, .90, 1, 1)[j]), a, .0011 if j < q else -.0002))(round(v * q), u * math.tau), 24, q, 'brass', out=lambda c: c - V(0, -.045, .022)); K.turn([(.0052, -.001), (.0052, .0012), (.0032, .0030), (0, .0036)], 10, 'brass', T(0, -.0772, .0390, -math.radians(28) + math.pi))
    K.sheet(lambda u, v: (lambda t, o: skin(t, u * math.tau, o))((18.35, 18.35, 19, 19)[round(v * 3)], (-.0002, .0009, .0009, -.0030)[round(v * 3)]) + V(0, .0012 * (v > .6), 0), n, 3, 'brass', out=lambda c: c - V(0, .405, -.034))
    # barrel: eight-sided, a turned ring, then round to the muzzle
    B = T(0, 0, ax); fl = 1 / math.cos(math.pi / 8); c0 = len(K.f); K.turn([(0, .0975), (.0122 * fl, .0975), (.0128 * fl, .0982), (.0108 * fl, .2130), (.0100 * fl, .2134)], 8, 'steel', B, a0=math.pi / 8, k=1); K.crisp.update(range(c0, len(K.f)))
    K.turn([(.0100, .2125), (.0112, .2140), (.0119, .2158), (.0112, .2176), (.0101, .2186), (.0101, .2206), (.0108, .2216), (.0104, .2232), (.0099, .2250), (.0090, .3300), (.0083, .4240), (.0083, .4262), (.0091, .4272), (.0094, .4300), (.0091, .4330), (.0082, .4350), (.0069, .4352), (.0066, .4300), (.0066, .3900)], 18, 'steel', B); K.turn([(.0066, .392), (0, .392)], 10, 'black', B); K.slab([(-.0045, 0), (.0045, 0), (.0040, -.022), (.0022, -.030), (-.0022, -.030), (-.0040, -.022)], .0022, 'steel', T(0, .0985, -.0466, -math.pi / 2 + math.pi - .22) @ T(0, 0, 0) if False else Matrix(((1, 0, 0, 0), (0, math.cos(.24), -math.sin(.24), .0990), (0, math.sin(.24) * -1, -math.cos(.24), -.0463), (0, 0, 0, 1))), .0005)
    K.pipe([(0, .4215, ax - .0080), (0, .4285, ax - .0080)], lambda t: .0022, 'brass', 6, sq=.55); K.turn([(.0030, 0), (.0030, .0007), (.0012, .0014), (0, .0014)], 8, 'steel', T(0, .0800, -.0452, -math.pi / 2 - .24))
    # ramrod and its pipes
    zr = -.0262; K.turn([(0, .176), (.0034, .176), (.0034, .4120), (.0046, .4170), (.0049, .4270), (.0043, .4300), (0, .4306)], 8, 'walnut', T(0, 0, zr + .0012), k=7, var=.72)
    for y0, l in ((.206, .024), (.288, .014), (.366, .014)): K.turn([(.0040, y0), (.0052, y0 + .0005), (.0056, y0 + .0018), (.0049, y0 + .0032), (.0049, y0 + l - .0032), (.0056, y0 + l - .0018), (.0052, y0 + l - .0005), (.0038, y0 + l)], 10, 'brass', T(0, 0, zr + .0006))
    # lock plate, with a line cut round its edge
    xs = -.0186; pl = [(.0415, -.0300), (.0490, -.0338), (.0600, -.0372), (.0770, -.0390), (.1000, -.0397), (.1110, -.0412), (.1360, -.0412), (.1470, -.0398), (.1600, -.0383), (.1705, -.0345), (.1730, -.0302), (.1685, -.0258), (.1520, -.0222), (.1300, -.0202), (.1070, -.0187), (.0870, -.0192), (.0680, -.0222), (.0520, -.0262)]; K.slab(pl, .0044, 'steel', SIDE(xs), .0009, 1.05); cc = (.108, -.0302); K.slab([(cc[0] + (a - cc[0]) * .955, cc[1] + (b - cc[1]) * .80) for a, b in pl], .0008, 'steel', SIDE(xs - .0023), .0004, 1.12)
    for y, z, r in ((.0610, -.0300, .0030), (.1625, -.0300, .0028), (.1130, -.0245, .0026)): K.turn([(r, 0), (r * .95, .0008), (r * .6, .0014), (0, .0015)], 8, 'steel', T(xs - .0026, y, z, 0, 0, math.pi / 2), var=.9)
    # pan with its fence, steel standing over it, and the spring that holds the steel
    xp = xs - .0020; K.sheet(lambda u, v: (xp - math.sin(u * math.pi) * .0120 * math.cos(v * math.pi / 2), .1235 - math.cos(u * math.pi) * .0092 * math.cos(v * math.pi / 2), -.0428 + math.sin(v * math.pi / 2) * .0078), 8, 4, 'steel', out=lambda c: c - V(xp, .1235, -.0428)); K.block(.0125, .0022, .0075, 'steel', T(xp - .0058, .1138, -.0445), .0005)
    K.block(.0125, .0185, .0030, 'steel', T(xp - .0064, .1235, -.0444), .0006); fz = spline([(.1180, -.0450), (.1178, -.0520), (.1190, -.0600), (.1222, -.0680), (.1262, -.0728)], 3); K.sheet(lambda u, v: (lambda p, s: (xp - .0064 + (s[0]) * lerp(.0062, .0056, v), p[0] + s[1], p[1] - s[1] * .15))(fz[round(v * 12)], ((-1, 0), (1, 0), (1, .0034 - .0018 * v), (.6, .0042 - .0020 * v), (-.6, .0042 - .0020 * v), (-1, .0034 - .0018 * v))[round(u * 6) % 6]), 6, 12, 'steel', out=lambda c: c - V(xp - .0064, .1215 + max(0, (-.058 - c.z)) * .3, c.z), var=1.1); K.local([(xp - .0064 + a * .0056, fz[-1][0] + b, fz[-1][1] - b * .15) for a, b in ((-1, 0), (1, 0), (1, .0016), (.6, .0022), (-.6, .0022), (-1, .0016))], [[0, 1, 2, 3, 4, 5]], 'steel', None, 1.1); K.local([(xp - .0064 + a * .0056, fz[-1][0] + b, fz[-1][1] - b * .15) for a, b in ((-1, 0), (1, 0), (1, .0016), (.6, .0022), (-.6, .0022), (-1, .0016))], [[5, 4, 3, 2, 1, 0]], 'steel', None, 1.1)
    K.slab([(.1310, -.0462), (.1410, -.0455), (.1480, -.0432), (.1500, -.0395), (.1465, -.0365), (.1425, -.0385), (.1400, -.0420), (.1310, -.0432)], .0042, 'steel', SIDE(xp - .0040), .0006); K.turn([(.0027, 0), (.0025, .0010), (.0012, .0016), (0, .0016)], 8, 'steel', T(xp - .0060, .1450, -.0405, 0, 0, math.pi / 2)); K.ribbon([(.1430, -.0358), (.1500, -.0350), (.1580, -.0348), (.1625, -.0335), (.1630, -.0318), (.1580, -.0308), (.1450, -.0303), (.1320, -.0300)], lambda t: .0040, .0011, 'steel', T(xp - .0022))
    # left side: small brass plate for the two lock screws
    K.slab([(.0700, -.0290), (.0730, -.0325), (.0785, -.0330), (.0840, -.0300), (.0960, -.0280), (.1090, -.0290), (.1200, -.0325), (.1290, -.0345), (.1350, -.0318), (.1340, -.0275), (.1280, -.0262), (.1180, -.0282), (.1070, -.0255), (.0950, -.0240), (.0830, -.0255), (.0760, -.0250), (.0715, -.0262)], .0018, 'brass', SIDE(.0182), .0004)
    for y, z in ((.0775, -.0290), (.1285, -.0304)): K.turn([(.0032, 0), (.0030, .0008), (.0018, .0014), (0, .0015)], 8, 'steel', T(.0190, y, z, 0, 0, -math.pi / 2)); K.block(.0004, .0050, .0008, 'black', T(.0206, y, z, .5), 0)
    # trigger, plate and guard
    K.block(.0085, .046, .0016, 'brass', T(0, .0830, -.0134, 0), .0004); K.pipe([(0, .0790, -.0135), (0, .0792, -.0070), (0, .0775, .0005), (0, .0738, .0060), (0, .0705, .0072), (0, .0692, .0052)], lambda t: lerp(.0030, .0016, t), 'steel', 8, sq=.62, up=(1, 0, 0))
    gp = spline([(.1580, -.0188), (.1500, -.0175), (.1380, -.0164), (.1290, -.0140), (.1240, -.0085), (.1200, .0010), (.1130, .0090), (.1020, .0145), (.0880, .0165), (.0740, .0150), (.0630, .0100), (.0550, .0030), (.0480, -.0014), (.0390, .0005), (.0290, .0046), (.0200, .0090)], 2); K.ribbon(gp, lambda t: .0035 + .0075 * ss(min(1, min(t, 1 - t) * 9)) * (1 - .28 * math.exp(-((t - .60) / .06) ** 2)) - .0040 * math.exp(-((t - .13) / .035) ** 2), .0020, 'brass')
    done(K, 'arm_pistol', .05, None, samples=64)
    # the cock, drawn as it strikes the steel and then turned back: the model as delivered is cocked
    K = G(151); R = T(0, 0, 0, -math.radians(44)); O = [(.0062, .0062), (.0088, .0010), (.0074, -.0046), (.0036, -.0072), (-.0006, -.0100), (-.0024, -.0142), (-.0008, -.0190), (.0040, -.0226), (.0110, -.0252), (.0180, -.0262), (.0262, -.0264), (.0266, -.0296), (.0180, -.0304), (.0100, -.0310), (.0068, -.0330), (.0052, -.0400), (.0030, -.0486), (-.0008, -.0502), (-.0006, -.0440), (-.0010, -.0372), (-.0032, -.0312), (-.0078, -.0260), (-.0104, -.0190), (-.0100, -.0110), (-.0084, -.0040), (-.0076, .0024), (-.0040, .0078), (.0014, .0088)]
    K.slab(O[::-1], .0050, 'steel', R @ SIDE(0), .0011, 1.05); K.turn([(.0062, 0), (.0060, .0012), (.0034, .0026), (0, .0028)], 10, 'steel', R @ T(-.0025, 0, 0, 0, 0, math.pi / 2)); K.block(.0006, .0095, .0012, 'black', R @ T(-.0053, 0, 0, .7), 0)
    J = R @ T(.0015, .0168, -.0283, -.02); K.block(.0135, .0190, .0034, 'steel', J, .0007, 1.05); K.block(.0135, .0185, .0032, 'steel', J @ T(0, 0, -.0118, .05), .0007, 1.05); K.block(.0128, .0165, .0076, 'leather', J @ T(0, .0010, -.0056), .0020, 1.1)
    w = .0060; K.local([(-w, -.006, .0020), (w, -.006, .0020), (w, -.006, -.0026), (-w, -.006, -.0026), (-w, .0070, .0022), (w, .0074, .0022), (w, .0070, -.0026), (-w, .0066, -.0028), (-w * .95, .0165, .0004), (w * .4, .0172, .0002), (w * .97, .0160, .0006)], [[4, 5, 10, 9, 8], [6, 7, 8, 9, 10], [7, 4, 8], [5, 6, 10], [0, 1, 5, 4], [2, 3, 7, 6], [3, 0, 4, 7], [1, 2, 6, 5]], 'flint', J @ T(0, .0010, -.0056)); K.crisp.update(range(len(K.f) - 8, len(K.f)))
    K.pipe([(0, -.0040, .003), (0, -.0040, -.0165)], .0021, 'steel', 7, J); K.turn([(.0021, 0), (.0040, .0010), (.0044, .0026), (.0032, .0046), (0, .0056)], 9, 'steel', J @ T(0, -.0040, -.0134, -math.pi / 2)); done(K, 'arm_cock', .03, None, samples=64)
def chainshot():
    K = G(152); L, r = .60, .045
    for s in (1, -1): M = T(s * (L / 2 - r), r * .98, 0, 0, 0, -s * math.pi / 2) @ T(0, 0, 0, 0, K.r.random() * 3); K.turn([(0, 0), (.020, .0), (r - .003, .0), (r, .003)] + [(math.cos(a) * r, math.sin(a) * r) for a in (.35, .75, 1.15)] + [(0, r)], 14, 'castiron', M, R='cast', cu=7, cv=4); ring(K, T(s * (L / 2 - r - .012), r * .98, 0), .012, .0042, 'iron', 9, 5)
    n = 9; x0, x1 = -(L / 2 - r - .036), L / 2 - r - .036
    for i in range(n):
        x = lerp(x0, x1, i / (n - 1)); t = abs(2 * i / (n - 1) - 1); y = lerp(.0065 + .005 * (i % 2), r * .96, ss(t * 1.1 - .32)); z = .018 * math.sin(i * 1.3) * (1 - t); sl = math.atan((ss(abs(2 * (i + .5) / (n - 1) - 1) * 1.1 - .32) - ss(abs(2 * (i - .5) / (n - 1) - 1) * 1.1 - .32)) * r * .9 / ((x1 - x0) / (n - 1)))
        K.pipe([(math.copysign(.0165, math.cos(a)) + math.cos(a) * .0125, math.sin(a) * .0125, 0) for a in [(q + .5) / 10 * math.tau for q in range(10)]], .0050, 'iron', 5, T(x, y, z, 0, 0, 0) @ Matrix.Rotation(sl, 4, 'Z') @ Matrix.Rotation(math.pi / 2 * (i % 2) + K.r.uniform(-.25, .25) + (.35 if i % 2 == 0 else 0), 4, 'X'), closed=True, var=K.r.uniform(.85, 1.15))
    done(K, 'arm_chain', .1)
def grape():
    K = G(153); r = .0185; R = .036; K.turn([(0, 0), (.048, 0), (.051, .003), (.051, .024), (.048, .028), (.0, .028)], 16, 'spar', k=4); y0 = .044; lay = .0325
    for l in range(4):
        for i in range(6): a = (i + .5 * (l % 2)) / 6 * math.tau; K.ball2(r, 'castiron', T(math.cos(a) * R, y0 + l * lay, math.sin(a) * R, K.r.uniform(-.4, .4), K.r.random() * 6), 9, 6, R='cast', cu=9, cv=6, var=K.r.uniform(.8, 1.2))
    K.pipe([(0, .02, 0), (0, y0 + 3.9 * lay, 0)], .013, 'spar', 7, k=4); K.ball2(r, 'castiron', T(0, y0 + 3.72 * lay, 0), 9, 6, R='cast', cu=9, cv=6)
    # canvas, turned down round the foot, and the cord that ties it all
    K.sheet(lambda u, v: (lambda a, p: (math.cos(a) * p[0] * (1 + .05 * math.sin(6 * a + 1) * v + .03 * math.sin(11 * a) * v), p[1] + .006 * math.sin(5 * a) * v, math.sin(a) * p[0] * (1 + .05 * math.sin(6 * a + 1) * v + .03 * math.sin(11 * a) * v)))(u * math.tau, [(.052, .002), (.0535, .018), (.0530, .036), (.0565, .054), (.0600, .058), (.0625, .050), (.0615, .040)][round(v * 6)]), 24, 6, 'goods', 'weave', 6, 3, out=lambda c: V(c.x, 0, c.z), var=1.15); [K.pipe([(math.cos(a) * .0535, y + .001 * math.sin(3 * a), math.sin(a) * .0535) for a in [i / 14 * math.tau for i in range(14)]], .0026, 'rope', 4, closed=True) for y in (.0165, .0215)]
    top = y0 + 4.25 * lay
    for s in (1, -1):
        for i in range(6): P = [((math.cos(a) * q), y, math.sin(a) * q) for a, y, q in [((i / 6 + s * j / 6 * .34) * math.tau + .26, y0 + lerp(-.018, 3.6, j / 6) * lay, .0535) for j in range(7)]] + [(math.cos((i / 6 + s * .37) * math.tau) * .022, top - .006, math.sin((i / 6 + s * .37) * math.tau) * .022), (0, top + .002, 0)]; K.pipe(P, .0021, 'rope', 3, caps=False)
    K.pipe([(math.cos(a) * .010, top + .003 + a * .0007, math.sin(a) * .010) for a in [i * .85 for i in range(13)]], .0032, 'rope', 5); K.pipe([(0, top, 0), (.004, top + .02, .003), (.018, top + .034, .010), (.034, top + .026, .02)], .0030, 'rope', 5)
    done(K, 'arm_grape', .06)
def shot():
    K = G(154); r = .050; g = 2 * r + .001; y = r + .020; K.block(.40, .02, .40, 'timber', T(0, .01, 0), .003, .8, 3)
    for a in range(4): R = T(0, 0, 0, 0, a * math.pi / 2); K.block(.40, .060, .034, 'timber', R @ T(0, .045, .183), .006, K.r.uniform(.85, 1.05), 3, 0, ends='end'); K.ball2(.0055, 'iron', R @ T(.18, .045, .2005, math.pi / 2), 6, 2, .5, 1)
    for l, m in enumerate((3, 2, 1)):
        for i in range(m):
            for j in range(m): K.ball2(r, 'castiron', T((i - (m - 1) / 2) * g, y + l * g * .7071, (j - (m - 1) / 2) * g, K.r.uniform(-.5, .5), K.r.random() * 6, K.r.uniform(-.5, .5)), 12, 7, R='cast', cu=6, cv=7, var=K.r.uniform(.75, 1.2))
    done(K, 'arm_ball', .12)

# ----- museum -----
def leg(K, M, h, w=.075, n=12):
    """Turned table leg with a ball, square where the rails come in."""
    K.turn([(.018, 0), (.032, .004), (.038, .022), (.034, .042), (.024, .050)], n, 'waxed', M, k=3); K.block(w, .085, w, 'waxed', M @ T(0, .0925, 0), .005, 1, 3, 1); a, b = .135, h - .125
    p = [(.026, 0), (.036, .012), (.036, .024), (.024, .036), (.022, .060), (.030, .085), (.046, .125), (.054, .175), (.052, .225), (.040, .275), (.028, .315), (.022, .365), (.024, .395), (.036, .405), (.036, .420), (.027, .432)]; s = (b - a) / .432; K.turn([(r, a + y * s) for r, y in p], n, 'waxed', M, k=3); K.block(w, .125, w, 'waxed', M @ T(0, h - .0625, 0), .005, 1, 3, 1)
def pane(K, w, h, d, M): K.block(w, h, d, 'glass_case', M, 0, 1.1)
def case_table():
    K = G(170); W, D = 1.40, .65; h = .78; lx, lz = W / 2 - .075, D / 2 - .07
    for x in (1, -1):
        for z in (1, -1): leg(K, T(x * lx, 0, z * lz), h)
        K.block(.05, .04, 2 * lz - .07, 'waxed', T(x * lx, .092, 0), .005, .9, 3); K.block(.022, .095, 2 * lz - .07, 'waxed', T(x * (lx + .012), h - .062, 0), .003, .95, 3)
    for z in (1, -1): K.block(2 * lx - .07, .095, .022, 'waxed', T(0, h - .062, z * (lz + .012)), .003, 1, 3); K.block(2 * lx - .07, .012, .030, 'waxed', T(0, h - .112, z * (lz + .012)), .004, .85, 3)
    K.block(2 * lx - .04, .04, .05, 'waxed', T(0, .092, 0), .005, .9, 3)
    # tray: moulded rail all round, linen on the bottom
    K.block(W - .02, .020, D - .02, 'waxed', T(0, h + .010, 0), .007, .9, 3); y = h + .020; t = .034
    for z in (1, -1): K.block(W, .075, t, 'waxed', T(0, y + .0375, z * (D / 2 - t / 2)), .006, 1.02, 3)
    for x in (1, -1): K.block(t, .075, D - 2 * t, 'waxed', T(x * (W / 2 - t / 2), y + .0375, 0), .006, .98, 3, 2)
    K.block(W - 2 * t + .004, .030, D - 2 * t + .004, 'sail', T(0, .845, 0), .006, 1, 5, seg=1); top = 1.05; g0 = y + .075; b = .009
    for x in (1, -1):
        for z in (1, -1): K.block(b, top - g0, b, 'brass', T(x * (W / 2 - .014), (top + g0) / 2, z * (D / 2 - .014)), .0015)
        K.block(b, b, D - .028 + b, 'brass', T(x * (W / 2 - .014), top - b / 2, 0), .0015)
    for z in (1, -1): K.block(W - .028 + b, b, b, 'brass', T(0, top - b / 2, z * (D / 2 - .014)), .0015)
    K.block(.05, .032, .004, 'brass', T(0, y + .045, D / 2 + .001), .001); K.block(.005, .012, .002, 'black', T(0, y + .043, D / 2 + .0035), 0); done(K, 'case_table', .5)
    K = G(171); e = .014; [pane(K, W - 2 * e - b, top - g0 - b, .004, T(0, (top + g0 - b) / 2, z * (D / 2 - e))) for z in (1, -1)]; [pane(K, .004, top - g0 - b, D - 2 * e - b, T(x * (W / 2 - e), (top + g0 - b) / 2, 0)) for x in (1, -1)]; pane(K, W - 2 * e - b, .004, D - 2 * e - b, T(0, top - .0025, 0)); done(K, 'case_table_glass', ao=False)
def case_tall():
    K = G(172); W = .60; K.block(W, .10, W, 'waxed', T(0, .05, 0), .008, .85, 3, 0); K.block(W - .03, .022, W - .03, 'waxed', T(0, .111, 0), .010, .95, 3, 0); a, b = .122, .925; q = W / 2 - .040; K.block(2 * q - .03, b - a, 2 * q - .03, 'waxed', T(0, (a + b) / 2, 0), 0, .72, 3, 1)
    for x in (1, -1):
        for z in (1, -1): K.block(.075, b - a, .075, 'waxed', T(x * (q - .0375 + .008), (a + b) / 2, z * (q - .0375 + .008)), .005, 1, 3, 1)
    for i in range(4):
        R = T(0, 0, 0, 0, i * math.pi / 2)
        for y, h in ((a + .045, .09), (b - .045, .09)): K.block(2 * q - .13, h, .030, 'waxed', R @ T(0, y, q - .010), .004, .97, 3, 0)
        K.block(2 * q - .21, b - a - .27, .022, 'waxed', R @ T(0, (a + b) / 2, q - .014), .018, 1.02, 3, 1)
    K.block(W - .04, .020, W - .04, 'waxed', T(0, .935, 0), .008, .95, 3, 0); K.block(W, .040, W, 'waxed', T(0, .965, 0), .008, 1, 3, 0); K.block(W - .030, .012, W - .030, 'waxed', T(0, .990, 0), .003, .9, 3, 0); K.block(W - .075, .016, W - .075, 'sail', T(0, .992, 0), .004, 1, 5)
    g, e, top = .985, .008, 1.55; w = W / 2 - .020
    for x in (1, -1):
        for z in (1, -1): K.block(e, top - g, e, 'brass', T(x * w, (top + g) / 2, z * w), .0012)
        K.block(e, e, 2 * w, 'brass', T(x * w, top - e / 2, 0), .0012); K.block(2 * w, e, e, 'brass', T(0, top - e / 2, x * w), .0012); K.block(e * 1.4, .014, 2 * w + e, 'brass', T(x * w, 1.002, 0), .0012); K.block(2 * w + e, .014, e * 1.4, 'brass', T(0, 1.002, x * w), .0012)
    done(K, 'case_tall', .4); K = G(173)
    for s in (1, -1): pane(K, 2 * w - e, top - 1.009 - e, .004, T(0, (top + 1.009 - e) / 2, s * w)); pane(K, .004, top - 1.009 - e, 2 * w - e, T(s * w, (top + 1.009 - e) / 2, 0))
    pane(K, 2 * w - e, .004, 2 * w - e, T(0, top - .003, 0)); done(K, 'case_tall_glass', ao=False)
def case_dress():
    K = G(174); W = 1.10; K.block(W, .055, W, 'waxed', T(0, .0275, 0), .008, .85, 3, 0); K.block(W - .05, .08, W - .05, 'waxed', T(0, .09, 0), 0, .95, 3, 0); K.block(W, .050, W, 'waxed', T(0, .150, 0), .012, 1.0, 3, 0); K.block(W - .11, .012, W - .11, 'sail', T(0, .174, 0), .004, 1, 5); g, top, e = .175, .18 + 1.75, .010; w = W / 2 - .035
    for i in range(4): R = T(0, 0, 0, 0, i * math.pi / 2); [K.block(.44, .044, .012, 'waxed', R @ T(x, .090, W / 2 - .022), .005, 1.05, 3, 0) for x in (-.25, .25)]
    for x in (1, -1):
        for z in (1, -1): K.block(e, top - g, e, 'brass', T(x * w, (top + g) / 2, z * w), .0015); K.ball2(.011, 'brass', T(x * w, top + .004, z * w), 8, 5)
        for y, q in ((top - e / 2, e), (g + .012, .024)): K.block(e, q, 2 * w, 'brass', T(x * w, y, 0), .0015); K.block(2 * w, q, e, 'brass', T(0, y, x * w), .0015)
    done(K, 'case_dress', .5); K = G(175); a = g + .024
    for s in (1, -1): pane(K, 2 * w - e, top - a - e, .005, T(0, (top + a - e) / 2, s * w)); pane(K, .005, top - a - e, 2 * w - e, T(s * w, (top + a - e) / 2, 0))
    pane(K, 2 * w - e, .005, 2 * w - e, T(0, top - .004, 0)); done(K, 'case_dress_glass', ao=False)
def cushion():
    K = G(176); R = .130; n = 14
    def f(u, v, s):
        x, z = u * 2 - 1, v * 2 - 1; ed = max(abs(x), abs(z)); q = 1 - .075 * (1 - x * x) * abs(z) ** 3 - 0, 1 - .075 * (1 - z * z) * abs(x) ** 3; px, pz = x * q[1], z * q[0]; full = ((1 - x ** 4) * (1 - z ** 4)) ** .42; d = math.hypot(x + .06, z - .04)
        if s < 0: return (px * R, .024 - .024 * min(1, full * 1.6), pz * R)
        w = .0022 * math.sin(13 * math.atan2(z, x) + 2 * math.sin(3 * math.atan2(z, x))) * (d * (1 - ed ** 6)); return (px * R, .024 + .040 * full - .0135 * math.exp(-(d / .42) ** 2) + w * full, pz * R)
    c = lambda t: math.sin((t * 2 - 1) * math.pi / 2) * .5 + .5; K.sheet(lambda u, v: f(c(u), c(v), 1), n, n, 'velvet', out=(0, 1, 0), k=6); K.sheet(lambda u, v: f(c(u), c(v), -1), 8, 8, 'velvet', out=(0, -1, 0), k=6, var=.8)
    e = [f(t, 0, 1) for t in [c(i / 8) for i in range(8)]] + [f(1, t, 1) for t in [c(i / 8) for i in range(8)]] + [f(1 - t, 1, 1) for t in [c(i / 8) for i in range(8)]] + [f(0, 1 - t, 1) for t in [c(i / 8) for i in range(8)]]; K.pipe(e, .0032, '+gilt', 5, closed=True)
    done(K, 'cushion', .1)
def label():
    K = G(177); W, L = .14, .07; a = math.radians(32); d, h = math.cos(a) * L, math.sin(a) * L; b = .008; K.slab([(-d / 2, 0), (d / 2, 0), (d / 2, b), (-d / 2, h + b)][::-1], W, 'waxed', T(0, 0, 0, 0, -math.pi / 2), .0015, .95, 5, 2)
    M = T(0, b + h / 2 + .0015, 0, a) if True else None; w, l, t = W / 2 - .005, L / 2 - .005, .0016; q = .0008; P = [(-w, 0, l), (w, 0, l), (w, 0, -l), (-w, 0, -l)]; I = [(x * (1 - q / w), t, z * (1 - q / l)) for x, y, z in P]; uv = lambda x, z: (.5 + x / (2 * w), .5 - z / (2 * l)); F = [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]; A = P + I; K.put(A, F, [[uv(A[i][0], A[i][2]) for i in f] for f in F], 'brass', 1, M)
    for x in (1, -1): K.turn([(.0030, 0), (.0028, .0008), (0, .0014)], 8, 'steel', M @ T(x * (w - .007), t, 0)); K.block(.0040, .0003, .0007, 'black', M @ T(x * (w - .007), t + .0013, 0, 0, .6 * x), 0)
    done(K, 'label', .05)
def frame():
    """Opening 1.0 x 0.7 m. Profile from the picture outwards: (distance, height), then the carving on top."""
    K = G(178); W, H, B, D = 1.0, .7, .115, .055; y0 = B; cy = y0 + H / 2
    pr = [(0, .004), (.0005, .016), (.006, .021), (.012, .016), (.018, .013), (.030, .016), (.038, .024), (.052, .038), (.070, .045), (.088, .040), (.097, .030), (.103, .030), (.111, .024), (.115, .014), (.115, 0)]; n = len(pr) - 1; tv = [.02, .05, .10, .05, .02, .05, .20, .42, .62, .84, .99, .10, .05, .08, .02]
    for i, L in enumerate((W, H, W, H)):
        M = T(0, cy, -D / 2) @ Matrix.Rotation(i * math.pi / 2, 4, 'Z'); q = (H if i % 2 == 0 else W) / 2; nu = 40 if L == W else 28; per = L / round(L / .085)
        def fn(u, v):
            o, h = pr[round(v * n)]; x = (u - .5) * (L + 2 * o); a = clamp((o - .034) / .06, 0, 1); lift = .0065 * math.sin(a * math.pi) * (math.cos(x / per * math.tau)) * (o > .034) * (o < .096) + .0022 * (1 if round(v * n) == 11 else 0) * math.cos(x / per * 2 * math.tau); return (x, -q - o, h + lift)
        K.sheet(fn, nu, n, 'gilt', 'carve', rep=per * 8, tv=tv, out=(0, 0, 1), M=M)
    def leafy(M, s, lobes, a0, a1, rise=.02):
        """Carved leaf: lobes fanning out from the middle, hollow veins between them."""
        m, k = lobes * 4, 5; K.sheet(lambda u, v: (lambda a, e, r: (math.cos(a) * r, math.sin(a) * r, rise * (1 - v ** 2.2) * .55 + (.010 * abs(math.sin(u * lobes * math.pi)) ** .7 + .004) * math.sin(min(1, v * 1.15) * math.pi) + .001))(lerp(a0, a1, u), 0, s * v * (.60 + .40 * abs(math.sin(u * lobes * math.pi)) ** .6) * (1 - .25 * abs(u * 2 - 1) ** 2)), m, k, 'gilt', 'carve', tu=[.03 * i for i in range(m + 1)], tv=[.10 + .015 * j for j in range(k + 1)], out=(0, 0, 1), M=M)
    for x in (1, -1):
        for y in (1, -1): a = math.atan2(y, x); M = T(x * (W / 2 + .056), cy + y * (H / 2 + .056), -D / 2 + .040); leafy(M, .092, 7, a - 2.5, a + 2.5, .022); K.ball2(.0135, 'gilt', M @ T(0, 0, .016, math.pi / 2), 9, 4, .3, 1, R='carve', tu=[.1] * 10, tv=[.12] * 5)
    for a, r in ((0, H / 2), (math.pi, H / 2), (math.pi / 2, W / 2), (-math.pi / 2, W / 2)):
        M = T(0, cy, -D / 2) @ Matrix.Rotation(a, 4, 'Z') @ T(0, r + .064, .040); leafy(M @ T(.010, 0, 0), .080, 5, -1.1, 1.1, .015); leafy(M @ T(-.010, 0, 0), .080, 5, math.pi - 1.1, math.pi + 1.1, .015); K.ball2(.020, 'gilt', M @ T(0, 0, .008, math.pi / 2, 0, 0, (1.25, .8, 1)), 10, 4, .35, 1, R='carve', tu=[.1] * 11, tv=[.12] * 5)
    done(K, 'frame', .07, None)
def box_money():
    K = G(179); w = .30; d = .26; y0, y1 = .70, .955; K.block(.44, .05, .10, 'oak', T(0, .025, 0), .008, .85, 3, 0, ends='end'); K.block(.10, .05, .44, 'oak', T(0, .026, 0), .008, .8, 3, 2, ends='end'); K.block(.115, .66, .115, 'oak', T(0, .37, 0), .014, 1, 3, 1)
    for i in range(4): R = T(0, 0, 0, 0, i * math.pi / 2); K.slab([(0, 0), (.13, 0), (.115, .022), (.05, .06), (.022, .13), (0, .15)], .045, 'oak', R @ T(.055, .05, 0), .005, .9, 3, 0); K.slab([(0, 0), (.06, 0), (.045, -.035), (.02, -.08), (0, -.10)][::-1], .05, 'oak', R @ T(.055, y0, 0), .005, .9, 3, 0)
    K.block(w, .032, d, 'oak', T(0, y0 + .016, 0), .005, .9, 3, 0, ends='end'); m = y0 + .032; h = y1 - m
    for s in (1, -1): [K.block(w - .01, h / 2 - .001, .024, 'oak', T(0, m + h / 4 + i * h / 2, s * (d / 2 - .017)), .003, K.r.uniform(.85, 1.1), 3, 0, ends='end') for i in range(2)]; [K.block(.024, h / 2 - .001, d - .058, 'oak', T(s * (w / 2 - .017), m + h / 4 + i * h / 2, 0), .003, K.r.uniform(.85, 1.1), 3, 2) for i in range(2)]
    K.block(w + .024, .042, d + .024, 'oak', T(0, y1 + .021, 0), .009, 1.02, 3, 0, ends='end'); top = y1 + .042
    for x in (-.105, .105):  # iron straps from the back, over the lid, down the front
        K.block(.032, .004, d + .030, 'iron', T(x, top + .001, 0), .0012); [K.block(.032, .050, .004, 'iron', T(x, y1 + .018, s * (d / 2 + .0135)), .0012) for s in (1, -1)]; [K.block(.032, h + .02, .004, 'iron', T(x, m + h / 2 - .008, s * (d / 2 - .003)), .0012) for s in (1, -1)]; [K.ball2(.0065, 'iron', T(x, top + .002, z), 7, 3, .5, 1) for z in (-.10, .0, .10)]; [K.ball2(.0065, 'iron', T(x, y, d / 2 - .001, math.pi / 2), 7, 3, .5, 1) for y in (m + .03, m + .12, m + .19)]
    for y in (m + .035, m + h - .045): [K.block(.004, .030, d - .008, 'iron', T(s * (w / 2 - .003), y, 0), .0012) for s in (1, -1)]
    K.block(.115, .004, .052, 'iron', T(0, top + .001, 0), .0015); K.block(.062, .0012, .0075, 'black', T(0, top + .0034, 0), 0); K.block(.070, .003, .004, 'iron', T(0, top + .0042, .007), .001); K.block(.070, .003, .004, 'iron', T(0, top + .0042, -.007), .001)
    K.block(.036, .115, .005, 'iron', T(0, y1 - .030, d / 2 + .0145), .0015); K.pipe([(-.013, y1 - .072, d / 2 + .024), (-.013, y1 - .052, d / 2 + .024), (-.007, y1 - .041, d / 2 + .024), (.007, y1 - .041, d / 2 + .024), (.013, y1 - .052, d / 2 + .024), (.013, y1 - .072, d / 2 + .024)], .0036, 'steel', 6); K.slab([(-.024, 0), (-.018, -.034), (0, -.046), (.018, -.034), (.024, 0), (.018, .008), (-.018, .008)][::-1], .018, 'iron', T(0, y1 - .076, d / 2 + .025), .003); K.block(.004, .012, .001, 'black', T(0, y1 - .094, d / 2 + .0345), 0)
    done(K, 'box_money', .3)
def sign_round():
    K = G(180); L = .90; bracket(K, L, .36); c, w, h = .47, .35, .25; yc = -.075 - h; n = 32; O = [(math.cos(i / n * math.tau), math.sin(i / n * math.tau)) for i in range(n)]
    for s in (1, -1):  # the two painted faces: the picture reads from left to right on both sides
        P = [V(s * .0125, yc + b * (h - .010), c + a * (w - .010)) for a, b in O]; f = list(range(n)); f = f if s < 0 else f[::-1]; K.put(P, [f], [[(.5 - s * O[i][0] / 2, .5 + O[i][1] / 2) for i in f]], 'signpaint')
    K.sheet(lambda u, v: (lambda o, p: (p[0], yc + math.sin(o) * (h + p[1]), c + math.cos(o) * (w + p[1])))(u * math.tau, [(-.0124, -.011), (-.0175, -.010), (-.0185, -.002), (-.0120, .003), (.0120, .003), (.0185, -.002), (.0175, -.010), (.0124, -.011)][round(v * 7)]), n, 7, 'waxed', out=lambda q: q - V(0, yc + (q.y - yc) * .955, c + (q.z - c) * .968), k=3, grain='u', var=.8)
    for z in (-.19, .19): y = yc + math.sqrt(1 - (z / w) ** 2) * h; ring(K, T(0, y + .010, c + z, 0, math.pi / 2), .013, .0035); d = -.022 - (y + .024); m = max(1, round(d / .030)); [ring(K, T(0, -.030 - (j + .5) * d / m, c + z, 0, math.pi / 2 * (j % 2)), .010, .0030, sy=max(1.25, d / m / .0145 / 1.35), n=8, m=4) for j in range(m)]; ring(K, T(0, -.008, c + z, 0, 0), .021, .0040)
    done(K, 'sign_round', .25, None)
def sign_lamp():
    K = G(181); L = .52; bracket(K, L, .24); c = .40; r, h = .088, .235; y0 = -.13 - h - .055; n = 6
    ring(K, T(0, -.010, c, 0, 0), .020, .0036); ring(K, T(0, -.047, c, 0, math.pi / 2), .019, .0036, sy=1.2)
    K.turn([(0, y0 - .034), (.010, y0 - .030), (.012, y0 - .022), (.020, y0 - .014), (r + .010, y0 - .008), (r + .018, y0 - .002), (r + .018, y0 + .004), (r + .008, y0 + .010), (r - .004, y0 + .010)], n, 'iron', T(0, 0, c)); P = lambda i, q, y: V(math.cos(i / n * math.tau) * q, y, c - math.sin(i / n * math.tau) * q)
    for i in range(n): K.pipe([P(i, r, y0 + .008), P(i, r + .008, y0 + h)], .0052, 'iron', 4, caps=False); K.put([P(i, r - .004, y0 + .010), P(i + 1, r - .004, y0 + .010), P(i + 1, r + .004, y0 + h), P(i, r + .004, y0 + h)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'lamp')
    for i in range(n): K.pipe([P(i, r + .003, y0 + h * .5), P(i + 1, r + .003, y0 + h * .5)], .0024, 'iron', 4, caps=False)
    t = y0 + h; K.turn([(r + .004, t - .006), (r + .020, t - .004), (r + .022, t + .002), (r + .004, t + .020), (r * .62, t + .052), (.036, t + .072), (.034, t + .078), (.034, t + .100), (.044, t + .102), (.040, t + .110), (.016, t + .124), (.008, t + .130), (0, t + .131)], n, 'iron', T(0, 0, c)); ring(K, T(0, t + .140, c), .012, .0032)
    done(K, 'sign_lamp', .2, None)
def rope_post():
    h = .92
    def post(K):
        K.turn([(.140, 0), (.146, .006), (.146, .022), (.136, .032), (.100, .042), (.052, .056), (.034, .070), (.030, .085)], 20, 'brass'); K.turn([(.024, .075), (.030, .090), (.028, .11), (.0235, .13), (.0225, .45), (.021, h - .10), (.026, h - .085)], 12, 'dark', k=4); K.turn([(.027, h - .095), (.031, h - .088), (.031, h - .078), (.0265, h - .070), (.0265, h - .030), (.031, h - .022), (.031, h - .012), (.018, h - .004), (.016, h + .004), (.026, h + .014), (.0335, h + .032), (.0335, h + .046), (.026, h + .062), (.012, h + .071), (0, h + .073)], 16, 'brass')
        for s in (1, -1): ring(K, T(s * .036, h - .052, 0, 0, 0, 0), .011, .0030, 'brass')
    K = G(182); post(K); a, y1 = 1.2, h - .058; x0, x1 = .050, a - .050; f = lambda t: y1 - .235 * (1 - (2 * t - 1) ** 2) ** 1.0; K.pipe([(lerp(x0 + .024, x1 - .024, t), f(t), 0) for t in [i / 22 for i in range(23)]], .0135, '+cordred', 8, caps=False, lay=1.1)
    for s, x in ((1, x0), (-1, x1)): M = T(x, y1 - .001, 0, 0, 0, -s * math.pi / 2 - s * .62); K.turn([(.0, -.004), (.008, -.002), (.0165, .004), (.0175, .010), (.0165, .034), (.0180, .037), (.0165, .042), (.012, .043)], 10, 'brass', M); K.pipe([(x + s * .002, y1, 0), (x - s * .010, y1 + .010, 0), (x - s * .018, y1 + .006, 0), (x - s * .017, y1 - .004, 0)], .0027, 'brass', 5)
    done(K, 'rope_post', .3); K = G(182); post(K); done(K, 'rope_post_end', .3)
ALL = [herring, cheese, salt, grain, timber, cloth, beer, spice, closed, sign, pistol, chainshot, grape, shot, case_table, case_tall, case_dress, cushion, label, frame, box_money, sign_round, sign_lamp, rope_post]
if __name__ == '__main__':
    if sys.argv[1] == 'tex': textures(sys.argv[2]); sys.exit()
    WANT = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; reset()
    for f in ALL: f()
    export(OUT, sys.argv[1]); size = lambda o: ' x '.join('%.3f' % (max(v.co[a] for v in o.data.vertices) - min(v.co[a] for v in o.data.vertices)) for a in (0, 2, 1))
    for o in OUT: print('%-18s %5d tris  %s  y %.3f..%.3f  %s' % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), size(o), min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices), ' '.join(m.name for m in o.data.materials)))

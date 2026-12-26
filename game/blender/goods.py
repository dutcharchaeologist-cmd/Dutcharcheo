"""Trade goods, weapons and museum furniture.
Usage: python goods.py <out.glb> [name,name]     builds the models (all, or only the ones named); pack them with gltf-transform quantize as in build.sh
       python goods.py tex <assets/tex>          draws the picture that the small things share: tex/goods.webp and tex/hd/goods.webp, _n (relief), _r (shade, roughness)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

# ----- one picture for everything small: fish, cheese, salt, spices, sacking, rope -----
S = 1024
REG = dict(fishA=(0, 0, 512, 128), fishB=(0, 128, 512, 128), rind=(512, 0, 256, 256), paste=(768, 0, 256, 256), salt=(0, 256, 256, 256), grain=(256, 256, 256, 256), pepper=(512, 256, 256, 256), clove=(768, 256, 256, 256),
           nutmeg=(0, 512, 128, 128), cinna=(0, 640, 128, 128), brine=(128, 512, 64, 64), lead=(192, 512, 64, 64), patina=(128, 576, 128, 192), end=(256, 512, 256, 256), weave=(512, 512, 256, 256), cast=(768, 512, 256, 256), rope=(0, 768, 1024, 64), hoop=(0, 832, 1024, 72), carve=(0, 904, 1024, 120))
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
    for n, seed, back, tone in (('fishA', 3, '#1b3540', .95), ('fishB', 9, '#273836', .86)):
        h, w = 240, 1008; X, B = np.meshgrid(np.linspace(0, 1, w), np.linspace(1, -1, h)); f = noise(h, w, (10, 40), seed); sx, sy = X * w / 15, (B + 1) * 9.5; row = np.floor(sy); sx = sx + .5 * (row % 2); q, p = sx % 1, sy % 1
        rn = np.random.default_rng(seed).random((40, 120))[row.astype(int) % 40, np.floor(sx).astype(int) % 120]; sc = np.clip(1 - ((q * 2 - 1) ** 2 + (p * 2 - 1) ** 2) * .62, 0, 1); on = sm(.20, .27, X) * (1 - sm(.80, .88, X)) * sm(-1, -.6, B)
        c = mix(hx('#e6e1d4'), hx('#b4bdbf'), sm(-.95, -.2, B + f * .05)); c = mix(c, hx('#7f959d'), sm(-.05, .28, B + f * .05)); c = mix(c, hx(back), sm(.14, .55, B + f * .07)); c = c * (1 + (.34 * (rn - .5) + .34 * (sc - .55)) * on)[..., None]; c = mix(c, hx('#e9c9a4'), sm(.1, .0, np.abs(B - .12)) * .28 * on)
        hd = 1 - sm(.185, .20, X + .035 * B * B); c = mix(c, hx('#9aa3a0'), hd * .45 * sm(-.7, .1, B)); g = np.exp(-((X + .035 * B * B - .193) / .0045) ** 2); c = mix(c, hx('#4a3a36'), g * .85); c = mix(c, hx('#8f3b30'), sm(.10, .16, X) * (1 - sm(.19, .235, X)) * sm(-.35, -.8, B) * .75)
        e = np.hypot((X - .066) * w / 17, (B - .24) * h / 2 / 50); c = mix(c, hx('#d8c98f'), 1 - sm(.92, 1.05, e)); c = mix(c, hx('#0c0c0e'), 1 - sm(.55, .64, e)); c = mix(c, hx('#ffffff'), 1 - sm(.10, .18, np.hypot((X - .062) * w / 17, (B - .36) * h / 2 / 50))); c = mix(c, hx('#3b3330'), np.exp(-((B + .18 + X * 3) / .05) ** 2) * (X < .045) * .8)
        t = sm(.86, .90, X); ray = .5 + .5 * np.sin(B * (30 - 20 * (X - .87) / .13) * 1.6); c = mix(c, hx('#5c6a6c') * (1), t); c = c * (1 + (ray - .5) * .35 * t)[..., None]
        H = sc * 3.2 * on - g * 5 + f * .8 + (1 - sm(.8, 1.1, e)) * 5 + ray * t * 2; put(n, c * tone, H, .30 + .12 * (1 - on) - .2 * (e < .9), 'edge', 'edge', ns=.6, cav=.12, dirt=.35)
    # cheese: waxy rind with the print of the cloth, and the inside
    n = 480; big, fine = noise(n, n, 60, 11), noise(n, n, 9, 12); Y, X = np.mgrid[0:n, 0:n]; pr = np.sin(X * math.tau / 10) * np.sin(Y * math.tau / 10); H, I, L, W, rn = scatter(n, 70, 7, 6, 0, 13, dome, lo=.3)
    pit = np.where(H > -8, H, 0); c = mix(hx('#d89c36'), hx('#efc05a'), .5 + big * .20 + fine * .05); c = mix(c, hx('#f3d48a'), sm(1.0, 2.4, fine) * .25); c = mix(c, hx('#8d5c22'), np.clip(pit / 7, 0, 1) * .35 + sm(1.5, 2.6, -big) * .15); put('rind', c * (1 + pr * .03)[..., None], fine * .5 + big * .9 + pr * .35 - pit * .35, .40 + .05 * fine, cav=.2)
    H, I, L, W, rn = scatter(n, 34, 17, 14, 0, 15, dome, lo=.25, hi=1.2); hole = np.where(H > -8, H, 0); f = noise(n, n, 14, 16); c = mix(hx('#f4d592'), hx('#fdeabb'), .5 + f * .2); c = mix(c, hx('#c08c44'), np.clip(hole / 12, 0, 1) * .75); put('paste', c, f * .5 - hole * 1.1, .42, cav=.1)
    # heaps
    block = lambda u, v: np.clip(1 - np.maximum(np.abs(u), np.abs(v)) ** 5, 0, 1) * (np.maximum(np.abs(u), np.abs(v)) < 1)
    H, I, L, W, rn = scatter(n, 4600, 8.5, 7, 9, 21, block, tilt=4.5, lo=.45, hi=1.25); c = mix(hx('#cfccc3'), hx('#fbfaf6'), .35 + rn * .75); c = mix(c, hx('#a9987c'), (rn > .985) * .8); put('salt', c, H + noise(n, n, 26, 22) * 2, .34 + rn * .2, cav=.09, dirt=.42)
    H, I, L, W, rn = scatter(n, 1700, 22, 10, 15, 24, lambda u, v: dome(u, v) * (1 - .30 * np.exp(-(v / .15) ** 2) * (np.abs(u) < .85))); c = mix(hx('#a9752b'), hx('#e6bd6c'), rn); c = mix(c, hx('#7d4e1e'), sm(.62, 1, L) * .6 + np.exp(-(W / .10) ** 2) * .3); put('grain', np.where((H < -8)[..., None], .1, c), np.maximum(H, -4), .55, cav=.11, dirt=.8)
    H, I, L, W, rn = scatter(n, 1000, 14, 13.4, 16, 27, dome); w = np.abs(noise(n, n, 3.2, 28, 2)); c = mix(hx('#2a211c'), hx('#7d6753'), rn * .6 + sm(.2, 1.4, w) * .4); put('pepper', np.where((H < -8)[..., None], .04, c), np.maximum(H, -4) + np.minimum(w, 1.4) * 1.6, .62, cav=.11, dirt=.8)
    nail = lambda u, v: np.maximum(np.where((u > -1) & (u < .55), np.sqrt(np.clip(1 - (v / .30) ** 2, 0, 1)) * .32, 0), np.sqrt(np.clip(1 - ((u - .68) / .32) ** 2 - (v / .62) ** 2, 0, 1)) * .62)
    H, I, L, W, rn = scatter(n, 1100, 30, 14, 15, 31, nail); c = mix(hx('#3a1c11'), hx('#8a5232'), rn * .6 + sm(.45, .75, L) * .45); put('clove', np.where((H < -8)[..., None], .05, c), np.maximum(H, -4) + noise(n, n, 2.5, 32, 2) * .5, .6, cav=.11, dirt=.8)
    m = 240; a, b = np.abs(noise(m, m, 9, 41, 2)), noise(m, m, 30, 42); c = mix(hx('#b58f63'), hx('#7a4f31'), sm(.02, .35, a)); put('nutmeg', c * (1 + b * .07)[..., None], sm(.35, 0, a) * 3 + b, .6, cav=.2)
    a, b = noise(m, m, (2.2, 60), 44, 3), noise(m, m, 20, 45); c = mix(hx('#8a4a24'), hx('#c98a55'), .45 + a * .20 + b * .10); put('cinna', c, a * 1.6, .7, cav=.2)
    a = noise(112, 112, 9, 47); c = mix(hx('#1c1f17'), hx('#39392a'), .5 + a * .25); c = mix(c, hx('#a39d82'), sm(1.2, 2.2, a) * .6); put('brine', c, a * .3, .16 + .3 * sm(1.2, 2.2, a), cav=0)
    Y, X = np.mgrid[0:112, 0:112]; d = np.hypot(X - 56, Y - 56) / 50; keys = np.zeros((112, 112))  # the crossed keys of Leiden, as on the seals in Museum De Lakenhal
    for q in (1, -1): u, v = ((X - 56) * q + (Y - 56)) / 1.414, ((X - 56) * q - (Y - 56)) / 1.414; keys = np.maximum(keys, ((np.abs(v) < 3) & (u > -30) & (u < 22)) | (np.abs(np.hypot(u - 25, v) - 6) < 2.6) | ((u > -31) & (u < -17) & (v * q < 0) & (np.abs(v) < 12) & (np.abs(u + 24) > 2)))
    keys = keys.astype(float); a = noise(112, 112, 5, 48); H = np.exp(-((d - .84) / .05) ** 2) * 4 + keys * 5; H = nd.gaussian_filter(H * 1.0, 1.4) + a * .4; c = mix(hx('#6b6e72'), hx('#a3a6a8'), .3 + H * .09 + a * .06); put('lead', c, H, .5, 'edge', 'edge', cav=.15)
    # old polished iron: stains, fine scratches, a few pits
    h, w = 368, 240; a, b, g = noise(h, w, 24, 75), noise(h, w, 2.4, 76, 2), noise(h, w, (30, .8), 77, 2); pit = sm(1.8, 2.7, b); c = mix(hx('#b4b7ba'), hx('#e2e4e5'), .5 + g * .06 + b * .012); c = mix(c, hx('#8f7f6e'), sm(.5, 2.0, a) * .5); c = mix(c, hx('#54463a'), pit * .6); put('patina', c, g * .05 + b * .018 - pit * .7, .33 + .22 * sm(-.3, 1.8, a) + .010 * b + .03 * g + .2 * pit, cav=.1)
    # sawn end of a plank: year rings, cracks, saw marks
    m = 240; Y, X = np.mgrid[0:n, 0:n]; f = noise(n, n, 40, 51); d = np.hypot(X - 170, Y - 640) + f * 7; q = (d / 21 + .3 * np.sin(d / 55)) % 1; late = sm(.45, .93, q) * (1 - sm(.93, 1, q)); an = np.arctan2(Y - 640, X - 170); saw = noise(n, n, (1.4, 90), 53, 2); c = mix(hx('#c29a66'), hx('#8b6038'), late * .8); c = c * (1 + saw * .05 + f * .04)[..., None]; H = late * 1.2 + saw * .8
    for i, (a0, l0, l1) in enumerate(((-1.95, 250, 470), (-1.62, 170, 330), (-1.30, 300, 640), (-1.05, 200, 420), (-1.75, 420, 640))): k = np.exp(-((an - a0 - .02 * np.sin(d / 30)) * d / 2.6) ** 2) * sm(l0, l0 + 40, d) * (1 - sm(l1 - 60, l1, d)); c = mix(c, hx('#3a2616'), k * .9); H = H - k * 6
    put('end', c, H, .85, 'edge', 'edge', cav=.2)
    # sacking: plain weave with thick and thin threads
    p = 10; r = np.random.default_rng(61); i, j = X // p, Y // p; a, b = np.abs(np.sin(math.pi * X / p)), np.abs(np.sin(math.pi * Y / p)); ti, tj = r.uniform(.955, 1.035, 60)[i], r.uniform(.955, 1.035, 60)[j]; sl = noise(n, n, (24, 3), 62, 2) * .08, noise(n, n, (3, 24), 63, 2) * .08
    zw, zf = a * (.9 + sl[0]) + .55 * (-1.) ** i * np.sin(math.pi * Y / p), b * (.9 + sl[1]) - .55 * (-1.) ** j * np.sin(math.pi * X / p); H = np.maximum(zw, zf); c = hx('#cfb08b') * np.where(zw > zf, ti + sl[0], tj + sl[1])[..., None]; c = mix(hx('#5a4330') * np.ones_like(c), c, sm(.25, .95, H)); put('weave', c, H * 2.6, .92, cav=.3, dirt=.55)
    # cast iron: pitted, with rust
    a, b = noise(n, n, 34, 71), noise(n, n, 3, 72, 2); H, I, L, W, rn = scatter(n, 230, 5, 4.6, 0, 73, dome, lo=.3, hi=1.3); pit = np.where(H > -8, H, 0); c = mix(hx('#38383a'), hx('#5b5754'), .45 + b * .16 + a * .1); c = mix(c, hx('#7d4c2d'), sm(.5, 1.9, a + b * .35) * .75); c = mix(c, hx('#2b1c14'), np.clip(pit / 7, 0, 1) * .6); put('cast', c, a * 1.2 + b * .7 - pit * .7, .50 + .22 * sm(.4, 1.6, a), cav=.2)
    # rope of three strands
    h, w = 112, 2048; Y, X = np.mgrid[0:h, 0:w]; v = Y / h; q = (3 * (v - X / 128)) % 1; f = noise(h, w, (1.1, 12), 81, 2); g = noise(h, w, (30, 90), 82); H = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); c = mix(hx('#765637'), hx('#d0ae84'), .25 + H * .6 + f * .13 + g * .05); put('rope', c, H * 11 + f * .8, .9, cav=.10, dirt=.6)
    # four split willow hoops next to each other, bark outside
    h, w = 128, 2048; Y, X = np.mgrid[0:h, 0:w]; i = Y // 32; q = (Y % 32) / 32; f, g = noise(h, w, (3, 60), 85), noise(h, w, (16, 50), 86); H = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); tone = np.stack([hx(s) for s in ('#7b5b3d', '#8d6c4b', '#664a32', '#80603f')])[i]; c = tone * (1 + f * .10 + g * .09)[..., None]; r = np.random.default_rng(87)
    for k in range(26): x0, y0 = r.uniform(0, w), r.integers(0, 4) * 32 + 16; e = np.hypot(((X - x0 + w / 2) % w - w / 2) / 26, (Y - y0) / 13); c = mix(c, hx('#4a3423'), np.exp(-e ** 2) * .7); H = H + np.exp(-e ** 2) * .35
    for k in range(420): x0, y0 = r.uniform(0, w), r.uniform(0, h); xs = np.s_[max(0, int(y0) - 5):int(y0) + 6, max(0, int(x0) - 14):int(x0) + 15]; c[xs] = mix(c[xs], hx('#b39a78'), np.exp(-((X[xs] - x0) / 5) ** 2 - ((Y[xs] - y0) / 1.6) ** 2) * .6)
    c = mix(c, hx('#c9a878'), sm(.90, .97, q) * .7); c = mix(c, hx('#20150d'), sm(.10, .0, q) * .9 + sm(.985, 1, q) * .9); put('hoop', c, H * 7 + f * .8, .8, 'edge', cav=.10, dirt=.55)
    # gilded carving, pale, so that the material gives the colour: from below a plain edge, half a leaf lobe with veins (valley below, ridge above), and a garland of laurel with berries
    h, w, p = 224, 2048, 128; Y, X = np.mgrid[0:h, 0:w]; t = 1 - (Y + .5) / h; H = np.full((h, w), .10); r = np.random.default_rng(90)
    for row, tc in enumerate((.445, .665, .885)):
        for k in range(16):
            x0 = (k + .5 * (row % 2)) * p + r.uniform(-4, 4); u = ((X - x0) % w) / (1.62 * p); v = (Y - (1 - tc) * h - r.uniform(-1, 1) - 5 * np.sin(u * 3)) / (26 * np.sin(math.pi * np.clip(u, 0, 1) ** .60) ** .85 + 1e-3); z = .30 + .62 * u - .26 * v * v - .20 * np.exp(-(v / .10) ** 2) * (1 - u) + .06 * np.sin((u * 11 - np.abs(v) * 2.2) * math.pi); H = np.where((u < 1) & (np.abs(v) < 1), np.maximum(H, z), H)
            for dx, q in ((.30, 8), (.44, 6.5)):
                if row < 2: e = 1 - (((X - x0 - dx * p + w / 2) % w - w / 2) ** 2 + (Y - (1 - tc - .11) * h) ** 2) / q ** 2; H = np.maximum(H, np.where(e > 0, .62 + .42 * np.sqrt(np.clip(e, 0, 1)), 0))
    g = noise(h, w, (1.5, 60), 92, 2); q = np.clip((t - .085) / .235, 0, 1); V2 = .30 + .40 * q + .30 * np.abs(np.sin((q * 4.5 + g * .05) * math.pi)) ** .7; H = nd.gaussian_filter(np.where(t < .075, .55, np.where(t < .325, V2, H)), .9, mode=('nearest', 'wrap')); f = noise(h, w, 7, 91)
    c = mix(hx('#b9824a'), hx('#fff4da'), sm(.05, .66, H + f * .03)); c = mix(c, hx('#dcae7c'), sm(1.4, 2.6, f) * .4); put('carve', c, H * 8.5 + f * .25, .46 - .10 * H + .05 * f, 'edge', cav=.14, dirt=.5)
    N = np.stack([NX, NY, np.ones((S, S))], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); os.makedirs(out + '/hd', exist_ok=True)
    im(C).save(out + '/hd/goods.webp', quality=84, method=6); im(N * .5 + .5).save(out + '/hd/goods_n.webp', quality=77, method=6); im(np.stack([.35 + .65 * A, R, np.zeros((S, S))], 2)).resize((512, 512), Image.LANCZOS).save(out + '/hd/goods_r.webp', quality=78, method=6); im(C).resize((512, 512), Image.LANCZOS).save(out + '/goods.webp', quality=82, method=6)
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
def fold(I, i, n):
    """Place of line I of square i inside a piece of n squares; every second piece is mirrored, so that neighbours share their points."""
    k = i // n; t = (I - k * n) / n; return 1 - t if k % 2 else t
def walk(L, cell):
    """Places along a line of pieces with lengths L, turning back where the picture ends."""
    t, d, o = 0, 1, [0]
    for l in L:
        q = min(1, l / cell)
        if not 0 <= t + d * q <= 1: d = -d
        t = clamp(t + d * q, 0, 1); o.append(t)
    return o
NOPIC = {'iron', 'brass', 'gold', 'steel', 'flint', 'leather', 'glass_case'}
class G(Kit):
    """The kit with seams that do not show, finer pictures for small things (k = how much finer) and the shared picture above."""
    def __init__(s, seed): super().__init__(seed); s.crisp, s.soft = set(), set()
    def fit(s, a, b):
        """Scale and random shift that bring a..b inside -1..1: such places in a picture take half the room in the packed file."""
        k = min(1, 1.998 / max(1e-9, b - a)); return k, s.r.uniform(-.9995 - k * a, .9995 - k * b)
    def put(s, P, F, U, mat, var=1.0, M=None, jit=.0, soft=False, crisp=False, paint=False):
        if mat in NOPIC and not paint: U = [[(0, 0)] * len(f) for f in F]
        n0 = len(s.f); fl = M is not None and M.to_3x3().determinant() < 0; s.raw(P, F, mat, var, [(0, 0)] * len(P), M, True, jit); s.uv[n0:] = [u[::-1] if fl else list(u) for u in U]
        if soft: s.soft.update(range(n0, len(s.f)))
        if crisp: s.crisp.update(range(n0, len(s.f)))
        return n0
    def sheet(s, fn, nu, nv, mat, R=None, cu=1, cv=1, out=None, var=1.0, M=None, k=1.0, grain='v', rep=None, tu=None, tv=None, skip=None, own=None, **o):
        """Bent surface fn(u, v). R = part of the picture, repeated every cu by cv squares; rep = metres per repeat for a strip; tu, tv, own = own places in the picture."""
        W = nu + 1; P = [Vector(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(W)]; key, ix, Q = {}, [], []
        for p in P:
            q = tuple(round(c, 6) + 0. for c in p)
            if q not in key: key[q] = len(Q); Q.append(p)
            ix.append(key[q])
        su, sv = [0], [0]
        for i in range(nu): su.append(su[-1] + max((P[j * W + i + 1] - P[j * W + i]).length for j in range(nv + 1)))
        for j in range(nv): sv.append(sv[-1] + max((P[j * W + W + i] - P[j * W + i]).length for i in range(W)))
        sx, sy = (1 / rep if rep else k / 2), k / 2; (kx, ox), (ky, oy) = s.fit(0, su[-1] * sx), s.fit(0, sv[-1] * sy); F, U = [], []
        for j in range(nv):
            a = cu(j) if callable(cu) else cu
            for i in range(nu):
                if skip and skip(i, j): continue
                f, u = [], []
                for I, J in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    q = ix[J * W + I]
                    if q in f: continue
                    f.append(q); w = own and own(i, j, I, J)
                    if w: u.append(w)
                    elif R: u.append(at(R, su[I] * sx * kx + ox if rep else tu[I] if tu else fold(I, i, a), tv[J] if tv else J / nv if rep else fold(J, j, cv)))
                    else: x, y = su[I] * sx * kx + ox, sv[J] * sy * ky + oy; u.append((y, x) if grain == 'v' else (x, y))
                if len(f) > 2: F.append(f); U.append(u)
        if out is not None:
            t = 0
            for f in F: a, b, c = Q[f[0]], Q[f[1]], Q[f[2]]; m = (a + b + c) / 3; t += (b - a).cross(c - a).dot(out(m) if callable(out) else Vector(out))
            if t < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        return s.put(Q, F, U, mat, var, M, **o)
    def turn(s, prof, n, mat, M=None, a0=0, arc=math.tau, sx=1, sz=1, flat=None, cell=None, **o):
        """Turned on a lathe: (radius, height) from the bottom, outside first. flat = (rows, size): these rows get the picture from above. cell = metres per piece of the picture along the profile."""
        m = len(prof) - 1; an = lambda u: a0 + u * arc; o['cu'] = o.get('cu') or n
        if flat: o['own'] = lambda i, j, I, J: at(o['R'], .5 + math.cos(an(I / n)) * prof[J][0] / flat[1], .5 + math.sin(an(I / n)) * prof[J][0] / flat[1]) if j in flat[0] else None
        if cell: o['tv'] = walk([math.dist(a, b) for a, b in zip(prof, prof[1:])], cell)
        return s.sheet(lambda u, v: (lambda p, a: (math.cos(a) * p[0] * sx, p[1], -math.sin(a) * p[0] * sz))(prof[round(v * m)], an(u)), n, m, mat, M=M, **o)
    def pipe(s, pts, r, mat, n=8, M=None, var=1.0, k=1.0, closed=False, caps=True, sq=1.0, r1=None, up=None, lay=1.0, soft=None, R=None, cu=4):
        """Tube along points. mat 'rope' or a name with + in front: laid rope from the picture, in material goods or that name. R = part of the picture, once every cu steps."""
        rope = mat == 'rope' or mat[0] == '+'; mat = 'goods' if mat == 'rope' else mat.lstrip('+'); p = [Vector(q) for q in pts]; N = len(p); rr = r if callable(r) else (lambda t: lerp(r, r if r1 is None else r1, t)); A, Ls, prev = [], [0], None; soft = n < 6 if soft is None else soft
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
        kx, ox = s.fit(0, Ls[-1] / 2 * k); oy = s.r.uniform(-.9, .5); c0 = s.r.random(); cur = None; bk = math.tau * R0 / 2 * k
        for j in range(N if closed else N - 1):
            if rope:
                x0, x1 = Ls[j] / rep + c0, Ls[j + 1] / rep + c0
                if cur is None or x1 - cur > 1: cur = math.floor(x0) + 1
                uv = lambda e, i: at('rope', (x1 if e else x0) - cur, i / n)
            elif R: uv = lambda e, i: at(R, (j % cu + e) / cu, i / n)
            else: uv = lambda e, i: (Ls[j + e] / 2 * k * kx + ox, i / n * bk + oy)
            for i in range(n): a, b = j * n, (j + 1) % N * n; e = (i + 1) % n; F.append([a + i, a + e, b + e, b + i]); U.append([uv(0, i), uv(0, i + 1), uv(1, i + 1), uv(1, i)])
        if caps and not closed:
            mid = at(R, .5, .5) if R else at('rope', .5, .5) if rope else (ox, oy); F += [list(range(n))[::-1], [(N - 1) * n + i for i in range(n)]]; U += [[(mid[0] + math.cos(i / n * math.tau) * .01, mid[1] + math.sin(i / n * math.tau) * .01) for i in range(n)]] * 2
        return s.put(P, F, U, mat, var, M, 0, soft)
    def ball2(s, r, mat, M=None, n=10, m=6, v0=0, v1=1, **o): return s.turn([(math.cos(a) * r, math.sin(a) * r) for a in [lerp(-math.pi / 2, math.pi / 2, lerp(v0, v1, j / m)) for j in range(m + 1)]], n, mat, M, **o)
    def dome(s, r, d, c, mat, n=7, **o):
        """The outer half of a ball at c that looks in direction d."""
        d = Vector(d).normalized(); M = Matrix.Translation(c) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Rotation(s.r.random() * 6, 4, 'Y'); return s.turn([(math.cos(a) * r, math.sin(a) * r) for a in (-.38, .22, .80, math.pi / 2)], n, mat, M, **o)
    def nail(s, M, r=.007, mat='iron', n=5): return s.turn([(r, 0), (0, r * .6)], n, mat, M, a0=s.r.random() * 6, crisp=True, R='cast' if mat == 'castiron' else None)
    def local(s, vs, fs, mat, M=None, var=1.0, k=1.0, grain=0, jit=.05, ends=None, R=None, face=None, **o):
        """Flat faces with the picture in the thing's own axes, so that the grain also runs along a slanting plank. ends = part of the picture for sawn ends; R = (part, size): everything from that part. face = axis from which the picture is laid on all faces."""
        vs = [Vector(v) for v in vs]; U, E = [], []; o1, o2 = [q for q in range(3) if q != grain]; lo, hi = [min(v[q] for v in vs) for q in range(3)], [max(v[q] for v in vs) for q in range(3)]; ex = [hi[q] - lo[q] for q in range(3)]
        sc = 1 / max(.24, ex[o1], ex[o2]); w = [s.r.uniform(0, 1 - ex[q] * sc) for q in (o1, o2)]; h = k / 2; (ka, oa), (kb, ob) = s.fit(lo[grain] * h, hi[grain] * h), s.fit(min(lo[o1], lo[o2]) * h, max(hi[o1], hi[o2]) * h)
        if R: rs = 1 / max(R[1], *ex); rw = [s.r.uniform(0, 1 - e * rs) for e in ex]
        for i, f in enumerate(fs):
            n = V(0, 0, 0); c = vs[f[0]]
            for a, b in zip(f[1:], f[2:]): n += (vs[a] - c).cross(vs[b] - c)
            ax = max(range(3), key=lambda q: abs(n[q]) + (q == grain) * -1e-7 + q * 1e-9) if face is None else face
            if R: a, b = [q for q in range(3) if q != ax]; U.append([at(R[0], rw[a] + (vs[q][a] - lo[a]) * rs, rw[b] + (vs[q][b] - lo[b]) * rs) for q in f])
            elif ax == grain and ends: E.append(i); U.append([at(ends, w[0] + (vs[q][o1] - lo[o1]) * sc, w[1] + (vs[q][o2] - lo[o2]) * sc) for q in f])
            elif ax == grain: U.append([(vs[q][o1] * h * kb + ob, vs[q][o2] * h * kb + ob) for q in f])
            else: a = 3 - ax - grain; U.append([(vs[q][grain] * h * ka + oa, vs[q][a] * h * kb + ob) for q in f])
        n0 = s.put(vs, fs, U, mat, var, M, jit, **o)
        for i in E: s.m[n0 + i] = s.mat('goods')
        return n0
    def plank(s, vs, fs, mat, M, var, k, g, ends, jit, **o):
        """Like local, for a block with or without bevels: the picture is wrapped round the grain axis g."""
        vs = [Vector(v) for v in vs]; a, b = [q for q in range(3) if q != g]; ha, hb, hg = (max(v[q] for v in vs) for q in (a, b, g)); per = 4 * (ha + hb); h = k / 2; (ka, oa), (kb, ob) = s.fit(-hg * h, hg * h), s.fit(0, (per + .02) * h); U, E = [], []; sc = 1 / max(.24, 2 * ha, 2 * hb); w = [s.r.uniform(0, 1 - 2 * e * sc) for e in (ha, hb)]; e = 1e-5
        def lap(v):  # distance round the block
            x, y = v[a], v[b]
            if x > ha - e and abs(y) < hb + e: return y + hb
            if y > hb - e: return 2 * hb + ha - x
            if x < -ha + e: return 2 * hb + 2 * ha + hb - y
            if y < -hb + e: return 4 * hb + 2 * ha + x + ha
            return (2 * hb if y > 0 else per) if x > 0 else (2 * hb + 2 * ha if y > 0 else 4 * hb + 2 * ha)
        for i, f in enumerate(fs):
            c = vs[f[0]]; n = (vs[f[1]] - c).cross(vs[f[2]] - c)
            if abs(n[g]) > .9 * n.length: E.append(i); U.append([at(ends, w[0] + (vs[q][a] + ha) * sc, w[1] + (vs[q][b] + hb) * sc) if ends else (vs[q][a] * h * ka + oa, (vs[q][b] + hb) * h * kb + ob) for q in f]); continue
            t = [lap(vs[q]) for q in f]; hi = max(t); t = [q + per if hi - q > per / 2 else q for q in t]; lo = min(t); t = [q - per if lo >= per - e else q for q in t]; U.append([(vs[q][g] * h * ka + oa, z * h * kb + ob) for q, z in zip(f, t)])
        n0 = s.put(vs, fs, U, mat, var, M, jit, **o)
        for i in E if ends else []: s.m[n0 + i] = s.mat('goods')
        return n0
    def take(s, b, mat, M, var, k, grain, ends, jit, **o): b.verts.ensure_lookup_table(); b.verts.index_update(); v, f = [q.co.copy() for q in b.verts], [[q.index for q in f.verts] for f in b.faces]; b.free(); return s.local(v, f, mat, M, var, k, grain, jit, ends, **o)
    def block(s, w, h, d, mat, M=None, bev=.004, var=1.0, k=1.0, grain=None, seg=1, ends=None, jit=.05, **o):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(w, h, d), verts=b.verts)
        if bev: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bev, min(w, h, d) * .32), segments=seg, profile=.5, affect='EDGES')
        g = (w, h, d).index(max(w, h, d)) if grain is None else grain
        if o.get('R'): return s.take(b, mat, M, var, k, g, ends, jit, **o)
        b.verts.index_update(); v, f = [q.co.copy() for q in b.verts], [[q.index for q in f.verts] for f in b.faces]; b.free(); return s.plank(v, f, mat, M, var, k, g, ends, jit, **o)
    def slab(s, pts, d, mat, M=None, bev=.001, var=1.0, k=1.0, grain=0, jit=.03, **o):
        """Flat outline (x, y) with thickness d along z and bevelled edges."""
        b = bmesh.new(); f = b.faces.new([b.verts.new((x, y, -d / 2)) for x, y in pts]); e = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, 0, d), verts=[q for q in e['geom'] if isinstance(q, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if bev: bmesh.ops.bevel(b, geom=[x for x in b.edges if x.calc_face_angle(0) > 1.2 and abs(x.verts[0].co.z - x.verts[1].co.z) < 1e-6], offset=bev, segments=1, profile=.5, affect='EDGES')
        return s.take(b, mat, M, var, k, grain, None, jit, **({'face': 2} if d < .012 else {}), **o)
    def ribbon(s, path, wid, th, mat, M=None, var=1.0, k=1.0, **o):
        """Flat strip that follows a line in the plane x = 0: path = (y, z), wid = width at t."""
        p = [V(0, a, b) for a, b in path]; N = len(p); P = []
        for j in range(N): t = (p[min(j + 1, N - 1)] - p[max(j - 1, 0)]).normalized(); n = V(1, 0, 0).cross(t); w = wid(j / (N - 1)) / 2; P.append([p[j] + V(x * w, 0, 0) + n * y * th / 2 for x, y in ((-1, -.2), (-.72, -1), (.72, -1), (1, -.2), (.80, 1), (-.80, 1))])
        s.sheet(lambda u, v: P[round(v * (N - 1))][round(u * 6) % 6], 6, N - 1, mat, var=var, M=M, k=k, out=lambda c: c - min(p, key=lambda q: (q - c).length), **o); return P
OUT, WANT = [], None; SOFT.update(oak=.62, gilt=.22)  # the shade is kept in the corners of the staves, and those lie under the hoops: keep the wood between them light
def done(K, n, dist=.4, ground=0, angle=70, ao=True, samples=36, **o):
    """Bake the shade, then normals that keep large faces flat and let small bevels turn the light."""
    if WANT and n not in WANT: return
    ob = K.build(n, ao=ao, dist=dist, ground=ground, angle=angle, samples=samples, **o); me = ob.data; b = bmesh.new(); b.from_mesh(me)
    for e in b.edges:
        if len(e.link_faces) == 2:
            i, j = (f.index for f in e.link_faces)
            if i in K.crisp and j in K.crisp and e.calc_face_angle(0) > .35: me.edges[e.index].use_edge_sharp = True
            elif i in K.soft and j in K.soft and e.calc_face_angle(0) < 2: me.edges[e.index].use_edge_sharp = False
    b.free(); m = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 50; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); ob.modifiers.clear(); ob.data = new; new.name = n; OUT.append(ob)
    # one shade per corner point and direction: otherwise the packed file repeats every point for every face
    q = len(new.loops); li, no, c = np.empty(q, np.int32), np.empty(q * 3, np.float32), np.empty(q * 4, np.float32); new.loops.foreach_get('vertex_index', li); new.corner_normals.foreach_get('vector', no); a = new.color_attributes['Col'].data; a.foreach_get('color', c); c = c.reshape(-1, 4)
    ky = li.astype(np.int64) * 1000000 + (np.round(no.reshape(-1, 3) * 40).astype(np.int64) + 45) @ np.array([10000, 100, 1]); _, inv = np.unique(ky, return_inverse=True); cnt = np.bincount(inv); c = np.stack([(np.bincount(inv, c[:, i]) / cnt)[inv] for i in range(4)], 1); a.foreach_set('color', c.reshape(-1).astype(np.float32)); return ob

# ----- trade goods -----
def staves(K, rad, H, n, M=None, br=.27, k=3.0, mat='oak'):
    """Staves with a groove between them. They bend at br and 1 - br of the height, where the hoops hide it."""
    hs = [0, br, 1 - br, 1]
    for i in range(n):
        a = i / n * math.tau; w = math.tau / n / 2; cs = [(-w, -.0045), (0, 0), (w, -.0045)]
        K.sheet(lambda u, v: (lambda c, y: ((rad(y) + c[1]) * math.cos(a + c[0]), y, -(rad(y) + c[1]) * math.sin(a + c[0])))(cs[round(u * 2)], hs[round(v * 3)] * H), 2, 3, mat, out=lambda c: V(c.x, 0, c.z), var=K.r.uniform(.82, 1.16), M=M, k=k)
def hoops(K, rad, y0, y1, t0, t1, M=None, n=14, th=.011):
    """A bundle of split hoops of willow or poplar, the usual binding for herring and beer casks."""
    K.turn([(rad(y0) - .003, y0), (rad(y0) + th, y0 + .003), (rad(y1) + th, y1 - .003), (rad(y1) - .003, y1)], n, 'goods', M, a0=K.r.random() * 6, R='hoop', rep=.70, tv=[t0, t0 + .01, t1 - .01, t1], var=K.r.uniform(.92, 1.1))
def boards(K, r, nb, mat, M, k=3.0, ch=.0025):
    """Round head of a cask, made of boards; lies in the plane y = 0 and looks up."""
    for b in range(nb):
        x0, x1 = -r + 2 * r * b / nb, -r + 2 * r * (b + 1) / nb; xs = [lerp(x0, x1, i / 3) for i in range(4)]; h = lambda x: math.sqrt(max(0, r * r - x * x)); o = [(x, h(x)) for x in xs] + [(x, -h(x)) for x in xs[::-1]]; o = [p for i, p in enumerate(o) if math.dist(p, o[i - 1]) > 1e-5]; cx, cz = (x0 + x1) / 2, 0
        n = len(o); I = [(cx + (x - cx) * (1 - ch * 2 / (x1 - x0) * 1.2), z * (1 - ch / r)) for x, z in o]; K.local([(x, 0, z) for x, z in I] + [(x, -ch, z) for x, z in o], [list(range(n))] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], mat, M, K.r.uniform(.8, 1.1), k, 2)
def fish(K, M, L=.25, R='fishA', bend=.0, var=1.0, fat=1.0):
    X = [0, .05, .16, .36, .58, .78, .875]; D = [.007, .038, .068, .094, .084, .042, .022]; na = 4; f = lambda x, z: z + bend * (x - .45) ** 2 * L
    K.sheet(lambda u, v: (lambda i, a: ((X[i] - .45) * L, math.sin(a) * D[i] * L * .66 * fat, f(X[i], -math.cos(a) * D[i] * L)))(round(u * 6), v * math.pi), 6, na, 'goods', R, tu=X, tv=[.5 - .5 * math.cos(j / na * math.pi) for j in range(na + 1)], out=(0, 1, 0), var=var, M=M)
    T = [(.872, -.022), (1.0, -.092), (.935, 0), (1.0, .092), (.872, .022)]; K.put([V((x - .45) * L, .0035, f(x, z * L)) for x, z in T], [[0, 2, 1], [0, 4, 2], [4, 3, 2]], [[at(R, T[i][0], .5 + T[i][1] * 5) for i in q] for q in ([0, 2, 1], [0, 4, 2], [4, 3, 2])], 'goods', var, M)
def heap(K, r, n, c, hgt, R, M=None, var=1.0, rz=None):
    """Heap in a round or (rz given) square space: n by n (or n[0] by n[1]) squares, a new piece of the picture every c squares."""
    P, F, U = [], [], []; sq = rz is not None; rz = rz or r; nx, nz = n if hasattr(n, '__len__') else (n, n); g = lambda i, j: (lerp(-1, 1, i / nx), lerp(-1, 1, j / nz)); q = {}
    def pt(i, j):
        if (i, j) not in q:
            x, z = g(i, j); d = math.hypot(x, z)
            if not sq and d > 1: x, z = x / d, z / d
            q[(i, j)] = len(P); P.append(V(x * r, hgt(x, z), z * rz))
        return q[(i, j)]
    for j in range(nz):
        for i in range(nx):
            cs = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if not sq and sum(math.hypot(*g(*k)) < .999 for k in cs) < 1: continue
            f = [pt(*k) for k in cs]; a, b = g(i // c * c, j // c * c); m = lambda t, k: 1 - clamp(t, 0, 1) if k % 2 else clamp(t, 0, 1); u = [at(R, m((P[k].x / r - a) / (2 * c / nx), i // c), m((P[k].z / rz - b) / (2 * c / nz), j // c)) for k in f]; F.append(f); U.append(u)
    K.put(P, F, U, 'goods', var, M)
def sack(K, M, h, R, prof, nu=20, nv=None, sq=2.7, fold=.05, var=1.0, neck=None, seed=0):
    """prof: rows of (radius, height), or nv rows at equal distances along it. The collar of an open sack is the inside of the cloth, turned over."""
    P = even([(r, y, 0) for r, y in spline(prof, 4)], nv) if nv else [V(r, y, 0) for r, y in prof]; nv = len(P) - 1; r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    def fn(u, v):
        a = u * math.tau; p = P[round(v * nv)]; c, s = math.cos(a), math.sin(a); k = (abs(c) ** sq + abs(s) ** sq) ** (-1 / sq); k = lerp(1, k, clamp(p.x * 1.6 - .5, 0, 1)); y = p.y; lump = .025 * math.sin(2 * a + ph[0]) + .02 * math.sin(3 * a + ph[1] + y * 5) + .014 * math.sin(5 * a + ph[2] - y * 9)
        w = ss((y - .35) / .5) * fold if neck is None else math.exp(-((y - neck) / .16) ** 2) * fold; rr = p.x * R * k * (1 + lump + w * math.sin(8 * a + ph[3] + math.sin(a * 2) * .6)); sag = .016 * math.sin(4 * a + ph[4]) * y + .010 * math.sin(y * 34 + 2 * math.sin(2 * a + ph[5])) * (1 - y)
        return (c * rr, max(0, y * h + sag * h * 1.4 * (y > .02)), s * rr)
    tv = walk([(b - a).length * (h if abs(b.y - a.y) > abs(b.x - a.x) else R) for a, b in zip(P, P[1:])], .085)
    K.sheet(fn, nu, nv, 'goods', 'weave', 1, 1, out=(lambda c: V(c.x, (c.y - h * .45) * .4, c.z)) if neck else (lambda c: V(c.x, 0, c.z) if c.y < h * .7 else V(0, 0, 0)), var=var, M=M, tv=tv); return fn
OPEN = [(.84, 0), (1.0, .07), (1.06, .25), (1.03, .47), (.96, .68), (.93, .83), (1.01, .825), (1.075, .875), (1.065, .95), (.985, .985), (.925, .95), (.90, .84)]
SHUT = [(.82, 0), (.98, .05), (1.06, .22), (1.04, .46), (.86, .66), (.52, .78), (.22, .835), (.17, .865), (.24, .92), (.36, .985)]

def herring():
    K = G(101); H, r0, r1 = .60, .170, .208; rad = lambda y: r0 + (r1 - r0) * math.sin(math.pi * clamp(y / H, 0, 1)) ** .85; staves(K, rad, H, 13)
    K.turn([(r0 - .003, H - .001), (r0 - .016, H - .004), (r0 - .017, H - .09)], 13, 'oak', a0=math.pi / 13, k=3, var=.95)
    for y0, y1, t0, t1 in ((.012, .080, 0, .75), (.138, .185, .5, 1), (.415, .462, 0, .5), (.505, .573, .25, 1)): hoops(K, rad, y0, y1, t0, t1)
    y = H - .052; K.turn([(r0 - .013, y), (0, y)], 12, 'goods', R='brine', cu=12); r = K.r
    for i, (ang, o, dy, L, b, up) in enumerate(((.3, -.118, -.006, .185, .7, 0), (.3 + math.pi, -.070, -.002, .245, .15, 0), (.3, -.022, -.002, .27, 0, 0), (.3 + math.pi, .026, -.002, .27, 0, 0), (.3, .074, -.002, .245, -.15, 0), (.3 + math.pi, .119, -.006, .18, -.7, 0),
            (1.40, -.096, .013, .21, .5, 0), (1.30 + math.pi, -.046, .016, .26, .1, 0), (1.38, .004, .015, .272, 0, 0), (1.33 + math.pi, .053, .016, .255, -.15, 0), (1.42, .098, .013, .205, -.5, 0), (2.50, -.062, .031, .245, .35, .05), (2.35 + math.pi, -.012, .033, .27, -.1, .03), (2.62, .040, .032, .262, .2, .06), (.85, .058, .046, .235, -.3, .10))):
        fish(K, T(math.sin(ang) * o, y + dy, math.cos(ang) * o, r.uniform(-.05, .05), ang, up), L, 'fishA' if i % 3 else 'fishB', b, r.uniform(.95, 1.12))
    done(K, 'good_herring', .22)
def wheel(K, M, r, h, a0=0, a1=math.tau, n=18, var=1.0, top=True, small=False):
    """A cheese, whole or with a piece cut out."""
    e = min(h * .34, .034); q = lambda s, t: (r - e + math.cos(t) * e, h / 2 + s * (h / 2 - e + math.sin(t) * e)); prof = [(r * .70, 0), q(-1, .95), q(-1, .35), (r + h * .035, h * .5), q(1, .35), q(1, .95)] + ([(r * .55, h), (0, h * .99)] if top else [(r * .74, h)])
    if small: prof = [(r * .80, .002), (r * .99, h * .34), (r * .99, h * .66), (r * .80, h * .985), (0, h)]
    full = a1 - a0 > 6.2; K.turn(prof, n, 'goods', M, a0=a0, arc=a1 - a0, R='rind', cu=2 if n % 2 == 0 else n, cell=.12, flat=({3} if small else {5, 6, 7}, r * 2.3), var=var)
    if not full:
        for a, s in ((a0, 1), (a1, -1)): pts = [(0, 0)] + prof; P = [V(math.cos(a) * x, y, -math.sin(a) * x) for x, y in pts]; f = list(range(len(pts))); f = f if s > 0 else f[::-1]; K.put(P, [f], [[at('paste', pts[i][0] / (r * 1.06), pts[i][1] / max(h * 1.02, r * .8)) for i in f]], 'goods', 1.12, M)
def cheese():
    K = G(102)
    for i, z in enumerate((-.155, 0, .155)): K.block(.86, .026, .150, 'spar', T(0, .045, z, 0, 0, 0), .003, (1, .88, 1.08)[i], 3, ends='end')
    for x in (-.30, .30): K.block(.07, .032, .44, 'spar', T(x, .016, 0), 0, .8, 3, ends='end')
    y = .058; wheel(K, T(-.17, y, -.02, 0, .4), .180, .105, var=1, top=False); wheel(K, T(-.165, y + .105, -.015, .0, 2.0), .172, .098, var=.95, top=False); wheel(K, T(-.175, y + .203, -.02, .012, 5.45), .165, .095, 0, math.tau * .82, 16, 1.04); wheel(K, T(.115, y, .155, 0, 1.15), .165, .095, 0, math.tau * .13, 4, 1.04)
    for x, z, yy, r, h, v in ((.145, -.125, 0, .086, .078, .97), (.315, -.045, 0, .090, .080, 1.0), (.205, -.095, .079, .084, .074, 1.05)): wheel(K, T(x, y + yy, z, .02 * (yy > 0), K.r.random() * 6), r, h, n=14, var=v, small=True)
    done(K, 'good_cheese', .3)
def scoop(K, M, L=.15, r=.045, mat='spar'):
    """Wooden scoop: a half round tray, open in front (+z), with a handle."""
    n = 6; K.sheet(lambda u, v: (-math.cos(u * math.pi) * r * (1 + .15 * v), r * .75 - math.sin(u * math.pi) * r * (1 + .05 * v), v * L), n, 1, mat, out=lambda c: V(c.x, c.y - r, 0), M=M, k=5); K.sheet(lambda u, v: (-math.cos(u * math.pi) * (r - .006) * (1 + .15 * v), r * .75 - math.sin(u * math.pi) * (r - .006) * (1 + .05 * v), v * L), n, 1, mat, out=lambda c: V(-c.x, r - c.y, 0), M=M, k=5, var=.9)
    K.sheet(lambda u, v: (-math.cos(u * math.pi) * lerp(r - .006, r, v) * 1.15, r * .75 - math.sin(u * math.pi) * lerp(r - .006, r, v) * 1.05, L), n, 1, mat, out=(0, 0, 1), M=M, k=5, var=1.1); P = [(-math.cos(i / n * math.pi) * r, r * .75 - math.sin(i / n * math.pi) * r, 0) for i in range(n + 1)]; K.local(P, [list(range(n + 1))], mat, M, .95, 5); K.local([(x, y, .006) for x, y, z in P], [list(range(n + 1))[::-1]], mat, M, .85, 5)
    K.pipe([(0, .012, .004), (0, .016, -.05), (0, .02, -.095), (0, .02, -.115)], lambda t: .0095 + .004 * math.sin(t * 5), mat, 6, M, k=5)
def salt():
    K = G(103); R, h = .215, .50; sack(K, T(), h, R, OPEN, seed=4); bump = lambda x, z: h * .865 + .085 * math.exp(-((x + .1) ** 2 + (z + .15) ** 2) * 2.6) + .010 * math.sin(x * 7 + 1) * math.cos(z * 6) - .035 * (x * x + z * z)
    heap(K, R * .91, 8, 2, bump, 'salt', var=1.12); scoop(K, T(.070, h * .925, .020, -.20, 2.35, .10), .14, .043); done(K, 'good_salt', .3)
def spill(K, M, r, h, n, R, seed=0, var=1.0):
    """A little heap on the ground with a ragged edge."""
    q = random.Random(seed); e = [q.uniform(.72, 1.15) for _ in range(n)]; f = lambda i, j: (lambda a, d: V(math.cos(a) * r * d * (e[i % n] if j else 1), h * (1 - d) ** .8 + .001, math.sin(a) * r * d * (e[i % n] if j else 1)))(i / n * math.tau, (.45, 1)[j - 1] if j else 0); P = [V(0, h, 0)] + [f(i, 1) for i in range(n)] + [f(i, 2) for i in range(n)]; uv = lambda p: at(R, clamp(.5 + p.x / .16, 0, 1), clamp(.5 + p.z / .16, 0, 1))
    F = [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)] + [[1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i] for i in range(n)]; K.put(P, F, [[uv(P[i]) for i in g] for g in F], 'goods', var, M)
def grain():
    K = G(104); R, h = .215, .54; M = T(-.20, 0, .06); sack(K, M, h, R, OPEN, seed=8); heap(K, R * .91, 8, 2, lambda x, z: h * .87 + .075 * math.exp(-((x - .1) ** 2 + z * z) * 2.2) - .035 * (x * x + z * z) + .008 * math.sin(6 * x + 2) * math.sin(5 * z), 'grain', M, 1.1)
    M = T(.235, 0, -.07, 0, .5); sack(K, M, .70, .225, SHUT, nv=11, sq=2.5, fold=.30, neck=.84, var=.95, seed=15)
    ym = .70 * .857; [K.pipe([(math.cos(a) * .046, ym + d + .004 * math.sin(a * 2 + d * 90), math.sin(a) * .046) for a in [i / 9 * math.tau for i in range(9)]], .008, 'rope', 5, M, closed=True) for d in (0, .014)]
    K.pipe([(.046, ym + .006, .012), (.075, ym - .012, .03), (.085, ym - .06, .035), (.105, ym - .10, .03)], .0065, 'rope', 5, M); done(K, 'good_grain', .3)
def timber():
    K = G(105); r = K.r
    for x in (-.62, .62): K.block(.09, .07, .62, 'spar', T(x, .035, 0), .005, .55, 3, ends='end')
    y = .07
    for z, w in ((-.215, .16), (-.03, .165), (.175, .20)): K.block(2.0 + r.uniform(-.07, .05), .15, w, 'spar', T(r.uniform(-.03, .03), y + .075, z, 0, r.uniform(-.006, .006)), .008, r.uniform(.78, .95), 2, ends='end')
    y += .15
    for l, (n, t) in enumerate(((3, .040), (3, .036), (3, .036), (2, .036))):
        w = .19; z0 = -(n - 1) / 2 * (w + .006)
        for i in range(n): K.block(2.0 + r.uniform(-.10, .06), t, w - r.uniform(0, .02), 'spar', T(r.uniform(-.04, .04), y + t / 2, z0 + i * (w + .006) + r.uniform(-.006, .006) - (.09 if n == 2 else 0), 0, r.uniform(-.012, .012)), 0 if n == 3 and i == 1 and l < 2 else .003, r.uniform(.86, 1.18), 2, ends='end')
        y += t
    top = y + .009
    for x in (-.63, .66):
        o = [(.305, .080), (.306, .215), (.297, .335), (.105, top + .002), (.09, top), (-.19, top), (-.299, .333), (-.306, .215), (-.306, .080), (-.29, .066), (.29, .066)]; K.pipe([V(x + .01 * math.sin(i), b, a) for i, (a, b) in enumerate(o)], .0095, 'rope', 6, closed=True)
        K.pipe([(x + .012 * math.cos(a), top + .012 + .003 * a, .02 + .018 * math.sin(a)) for a in [i * 1.05 for i in range(7)]], .0085, 'rope', 5); K.pipe([(x + .01, top + .02, .03), (x + .05, top + .012, .07), (x + .07, top + .004, .13), (x + .11, top + .002, .16)], .008, 'rope', 5)
    done(K, 'good_timber', .35)
def roll(K, M, L, r, mat, seed=0, k=4.0, th=.0135):
    """A roll of cloth lying along x, with its loose edge, and the layers of cloth showing at the front end (+x)."""
    f = lambda a: r - th * a / math.tau; n = 14; at2 = lambda x, a, q: (x, q * math.sin(a), q * math.cos(a)); s0 = 2.2; q = random.Random(seed)
    K.sheet(lambda u, v: at2((v - .5) * L, s0 + u * math.tau, f(u * math.tau) + (q.uniform(-.002, .003) if v == .5 else 0)), n, 2, mat, out=lambda c: V(0, c.y, c.z), M=M, k=k); K.sheet(lambda u, v: at2((u - .5) * L, s0, lerp(r - th, r, v)), 1, 1, mat, out=(0, -math.cos(s0), math.sin(s0)), M=M, k=k, var=.55)
    N = int((r - .012) / th * 11); w = lambda a: max(.004, f(a)); K.sheet(lambda u, v: (lambda a: at2(L / 2 + .002 * math.sin(a * 2.3), s0 + a, w(a) if v else w(a + math.tau) + .0022))(u * N / 11 * math.tau), N, 1, mat, out=(1, 0, 0), M=M, k=k, var=1.0)
    for s in (1, -1): K.local([at2(s * (L / 2 - (.005 if s > 0 else 0)), i / 12 * math.tau, r - th * .6) for i in range(12)], [list(range(12))[::-s]], mat, M, .28 if s > 0 else .8, k, 0)
def tie(K, M, w, h, r=.006, n=4, m=10):
    """Cord round a soft bundle: rounded rectangle w by h in the plane x = 0."""
    p = [(0, math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * h / 2, math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * w / 2) for a in [(i + .5) / m * math.tau for i in range(m)]]; K.pipe(p, r, 'rope', n, M, closed=True)
def folded(K, M, w, h, d, mat, layers=3, k=4.0, var=1.0):
    """Cloth folded into a flat pack: the folds show in front, the layers at the ends."""
    t = h / layers
    for i in range(layers):
        y = i * t; e = K.r.uniform(-.008, .008); c = [(-d / 2 + .004, .001), (d / 2 - t * .5 + e, .0005), (d / 2 - t * .1 + e, t * .2), (d / 2 + e, t * .5), (d / 2 - t * .1 + e, t * .8), (d / 2 - t * .5 + e, t * .985), (-d / 2 + .004, t * .97)]; bow = lambda x: -.006 * (2 * x) ** 4
        K.sheet(lambda u, v: ((v - .5) * w, y + c[round(u * 6)][1] + bow(v - .5) * (i + 1), c[round(u * 6)][0]), 6, 2, mat, out=lambda q: V(0, q.y - y - t / 2, q.z), M=M, k=k, var=var * K.r.uniform(.92, 1.06))
        for s in (1, -1): f = list(range(7)); K.local([(s * w / 2, y + b + bow(.5) * (i + 1), a) for a, b in c], [f if s < 0 else f[::-1]], mat, M, var * .82, k, 2)
        K.local([(s * w / 2, y + b + bow(.5) * (i + 1), -d / 2 + .004) for s, b in ((-1, .001), (-1, t * .97), (1, t * .97), (1, .001))], [[0, 1, 2, 3]], mat, M, var * .9, k, 0)
def cloth():
    K = G(106); h = .27; W, D = .98, .52; xs = [-1, -.97, -.72, -.55, -.38, 0, .38, .55, .72, .97, 1]
    def bale(u, v):  # bale in sacking, pulled in by three cords
        a = u * math.tau; x = xs[round(v * 10)]; pin = sum(math.exp(-((x - c) / .09) ** 2) for c in (-.55, 0, .55)); e = .80 if abs(x) == 1 else 1; cs, sn = math.cos(a), math.sin(a); q = (abs(cs) ** 5 + abs(sn) ** 5) ** -.2; return (x * W / 2, h / 2 + max(-h / 2 + .001, sn * q * h / 2 * e * (1.03 - .06 * pin + .012 * math.sin(3 * a + x * 4))), cs * q * D / 2 * e * (1.03 - .05 * pin))
    K.sheet(bale, 16, 10, 'goods', 'weave', 1, 1, out=lambda c: V(0, c.y - h / 2, c.z)); [K.local([bale(i / 16, 0 if s < 0 else 1) for i in range(16)], [list(range(16))[::s]], 'goods', None, .8, 1, 0, ends='weave') for s in (-1, 1)]
    for x in (-.55, 0, .55): K.pipe([(x * W / 2, h / 2 + max(-h / 2 + .005, sn * q * (h / 2 * .985 + .003)), cs * q * (D / 2 * .985 + .003)) for cs, sn, q in [(math.cos(a), math.sin(a), (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** -.2) for a in [i / 12 * math.tau + .26 for i in range(12)]]], .0065, 'rope', 4, closed=True)
    folded(K, T(-.17, h * 1.0, .0, 0, .05), .52, .135, .40, 'clothred', 3); folded(K, T(-.165, h + .136, .005, 0, -.03), .50, .085, .38, 'clothraw', 2); tie(K, T(-.17, h + .112, .0, 0, .05), .408, .238, .0055)
    f = T(0, 0, 0, 0, -math.pi / 2); roll(K, T(.245, h + .080, .06, 0, .08) @ f, .54, .080, 'clothblue', 2); roll(K, T(.405, h + .077, .05, 0, -.05) @ f, .54, .076, 'clothraw', 3, th=.0150); roll(K, T(.328, h + .207, .07, 0, .02) @ f, .56, .073, 'clothred', 5)
    # lead seal of the cloth hall, on a string from the red pack
    K.pipe([(-.05, h + .10, .205), (-.045, h + .07, .222), (-.045, h + .035, .224)], .0018, 'rope', 3); K.turn([(.017, -.003), (.0185, 0), (.017, .003), (0, .003)], 10, 'goods', T(-.045, h + .018, .226, math.pi / 2), R='lead', flat=({0, 1, 2}, .039)); done(K, 'good_cloth', .3)
def beer():
    K = G(107); L, r0, r1 = .66, .177, .222; rad = lambda y: r0 + (r1 - r0) * math.sin(math.pi * clamp(y / L, 0, 1)) ** .85; y = .315
    for x in (-.235, .235):
        M = T(x, y, -L / 2, math.pi / 2, 0, 0) @ T(0, 0, 0, 0, K.r.random() * .4); staves(K, rad, L, 12, M, .278)
        for y0, y1, t0, t1 in ((.012, .080, 0, .75), (.160, .206, .5, 1), (L - .206, L - .160, 0, .5), (L - .080, L - .012, .25, 1)): hoops(K, rad, y0, y1, t0, t1, M, 12)
        K.turn([(r0 - .003, L - .001), (r0 - .016, L - .004), (r0 - .017, L - .034)], 12, 'oak', M, a0=math.pi / 12, k=3, var=.95); boards(K, r0 - .010, 3, 'oak', M @ T(0, L - .030, 0, 0, .3)); K.local([(math.cos(i / 13 * math.tau) * (r0 - .001), .001, math.sin(i / 13 * math.tau) * (r0 - .001)) for i in range(13)], [list(range(13))], 'oak', M, .7, 3, 2); K.turn([(.024, 0), (.022, .011), (0, .013)], 7, 'oak', T(x, y + r1 - .004, 0), k=4, var=1.15)
    for z in (-.215, .215):
        K.block(1.04, .10, .10, 'timber', T(0, .05, z), .006, .95, 3, ends='end')
        for x, s in ((-.42, 1), (-.05, -1), (.05, 1), (.42, -1)): K.slab([(0, 0), (.13, 0), (0, .075)] if s > 0 else [(0, 0), (0, .075), (-.13, 0)], .075, 'timber', T(x - (.02 if abs(x) > .1 else .0) * s, .10, z), 0, 1.05, 3)
    M = T(-.235, y - .115, L / 2 - .030); K.turn([(.017, 0), (.0165, .012), (.0105, .020), (.0105, .044), (.0155, .048), (.0155, .074), (.0095, .082), (.0095, .118), (.0125, .122), (0, .126)], 7, 'brass', M @ T(0, 0, 0, math.pi / 2)); K.pipe([(0, .012, .060), (0, .026, .060), (0, .036, .060)], lambda t: (.0105, .0100, .006)[round(t * 2)], 'brass', 6, M); K.block(.050, .013, .007, 'brass', M @ T(0, .044, .060), 0); K.pipe([(0, 0, .112), (0, -.014, .117), (0, -.034, .117)], .0068, 'brass', 6, M); done(K, 'good_beer', .35)
def balance(K, M, w=.24, drop=.15, r=.036, mat='brass'):
    """Small hand scales: hangs from (0, 0, 0)."""
    K.pipe([(math.cos(a) * .011, .008 + math.sin(a) * .011, 0) for a in [i / 7 * math.tau for i in range(7)]], .0022, mat, 3, M, closed=True); K.slab([(-.007, .0), (.007, .0), (.010, -.030), (.005, -.058), (-.005, -.058), (-.010, -.030)], .004, mat, M, 0); y = -.054
    K.pipe([(lerp(-w / 2, w / 2, i / 6), y - .010 * abs(i / 3 - 1) ** 2 + (.007 if i in (0, 6) else 0), 0) for i in range(7)], lambda t: .0028 + .0040 * (1 - abs(2 * t - 1)), mat, 5, M); K.slab([(-.0035, 0), (.0035, 0), (0, .050)], .002, mat, M @ T(0, y, 0), 0)
    for s in (1, -1):
        x, yb = s * w / 2, y - .008; K.turn([(0, 0), (r * .72, .005), (r, .019), (r * .93, .0185), (r * .60, .0068), (0, .003)], 11, mat, M @ T(x, yb - drop, 0))
        for i in range(3): a = i / 3 * math.tau + .5; K.pipe([(x, yb + .004, 0), (x + math.cos(a) * r * .97, yb - drop + .018, math.sin(a) * r * .97)], .0014, 'rope', 3, M, caps=False)
def spice():
    K = G(108); W, H, D = .64, .30, .40; t = .018
    for s in (1, -1): K.block(W, H, t, 'waxed', T(0, .02 + H / 2, s * (D / 2 - t / 2)), .003, 1, 3, 0); K.block(t, H, D - 2 * t, 'waxed', T(s * (W / 2 - t / 2), .02 + H / 2, 0), 0, .95, 3, 2)
    K.block(W + .03, .035, D + .03, 'waxed', T(0, .0175, 0), .006, .8, 3); top = .02 + H; K.block(.010, .08, D - 2 * t, 'waxed', T(0, top - .044, 0), 0, 1.1, 3, 2); K.block(W - 2 * t, .08, .010, 'waxed', T(0, top - .045, 0), 0, 1.1, 3, 0)
    cx, cz, hx, hz = (W - 2 * t + .01) / 4, (D - 2 * t + .01) / 4, (W - 2 * t - .01) / 4, (D - 2 * t - .01) / 4; y = top - .026; b = lambda a, p: lambda x, z: y + a * (1 - x * x) * (1 - z * z) + p * math.sin(3 * x + 1) * math.cos(2.5 * z); r = K.r
    heap(K, hx, (6, 4), 2, b(.034, .004), 'pepper', T(-cx, 0, cz), 1.2, hz); heap(K, hx, (6, 4), 2, b(.032, .004), 'clove', T(-cx, 0, -cz), 1.2, hz); heap(K, hx, 2, 1, lambda x, z: y - .010, 'nutmeg', T(cx, 0, -cz), .5, hz); heap(K, hx, 1, 1, lambda x, z: y - .012, 'cinna', T(cx, 0, cz), .5, hz)
    for i in range(12):  # nutmegs
        l = i >= 8; x, z = (-.105 + (i % 4) * .068 + (i // 4) * .012, -.036 + (i // 4) * .066) if not l else (-.070 + (i - 8) * .050, -.006 + .016 * (-1) ** i); K.ball2(.0185, 'goods', T(cx + x, y + .004 + l * .024, -cz + z, r.uniform(-.5, .5), r.random() * 6, r.uniform(-.5, .5), (1, 1.2, 1)), 6, 3, .25, 1, R='nutmeg', cu=6, cv=3, var=r.uniform(.95, 1.25))
    for i in range(10):  # cinnamon: rolled bark, hollow at the end
        l = 0 if i < 5 else 1 if i < 9 else 2; k = i - (0, 5, 9)[l]; rr = r.uniform(.0105, .0125); Lc = r.uniform(.21, .245); M = T(cx + r.uniform(-.012, .012), y + l * .019, cz - (.062, .046, .018)[l] + k * .031, 0, math.pi / 2 + r.uniform(-.06, .06), r.uniform(-.02, .02)) @ T(0, 0, 0, 0, 0, r.random()); c = lambda q, z, f=1: V(math.cos(q / 6 * math.tau) * rr * f, math.sin(q / 6 * math.tau) * rr * f, z)
        K.put([c(q, -Lc / 2) for q in range(6)] + [c(q, Lc / 2) for q in range(6)], [[q, (q + 1) % 6, 6 + (q + 1) % 6, 6 + q] for q in range(6)], [[at('cinna', 0, q / 6), at('cinna', 0, (q + 1) / 6), at('cinna', 1, (q + 1) / 6), at('cinna', 1, q / 6)] for q in range(6)], 'goods', r.uniform(1.0, 1.25), M); K.put([c(q, Lc / 2) for q in range(6)] + [V(0, 0, Lc / 2 - .010)], [[q, (q + 1) % 6, 6] for q in range(6)], [[at('cinna', .5, .5)] * 3] * 6, 'goods', .5, M, crisp=True)
    L = T(0, top + .002, -D / 2 + .004, -.22)  # lid, open and leaning back; the scales hang from a peg on the inside
    for i in range(2): K.block(W + .02, D / 2 - .001, t, 'waxed', L @ T(0, D / 4 + i * D / 2, 0), .002, (.9, 1.05)[i], 3, 0)
    for x in (-.28, .28): K.block(.035, D * .86, .014, 'waxed', L @ T(x, D * .5, t / 2 + .007), 0, .85, 3); K.block(.028, .10, .004, 'iron', L @ T(x * .78, .055, t / 2 + .003), 0); K.block(.028, .05, .004, 'iron', T(x * .78, top - .028, -D / 2 - .002), 0)
    K.pipe([(0, 0, 0), (0, 0, .075)], .007, 'waxed', 6, L @ T(0, D * .90, t / 2), k=4); balance(K, L @ T(0, D * .90 - .012, t / 2 + .062) @ T(0, 0, 0, .22), .30, .145, .055); K.block(.07, .09, .004, 'brass', T(0, top - .05, D / 2 + .002), .0015); K.block(.012, .028, .002, 'iron', T(0, top - .055, D / 2 + .0045), 0, .15); done(K, 'good_spice', .16)
def closed():
    K = G(109); W, H, D = .76, .50, .52; r = K.r; t = .022
    for s in (1, -1):
        for i in range(3): K.block(W, H / 3 - .003, t, 'spar', T(0, .03 + H / 6 + i * H / 3, s * (D / 2 - t / 2)), .003, r.uniform(.72, 1.0), 2.5, 0, ends='end'); K.block(t, H / 3 - .003, D - 2 * t, 'spar', T(s * (W / 2 - t / 2), .03 + H / 6 + i * H / 3, 0), .003, r.uniform(.72, 1.0), 2.5, 2)
        for x in (-.29, .29): K.block(.075, H, .020, 'spar', T(x, .03 + H / 2, s * (D / 2 + .010)), .004, r.uniform(.6, .8), 2.5, 1, ends='end'); [K.nail(T(x + .018 * (-1) ** i, y, s * (D / 2 + .0195), s * math.pi / 2), .008) for i, y in enumerate((.085, .145, .25, .315, .42, .48))]
        K.block(.06, .03, D + .04, 'spar', T(s * .29, .015, 0), 0, .7, 2.5, 2, ends='end')
    for i in range(3): K.block(W + .03, .024, D / 3 + .009, 'spar', T(0, .042 + H, (i - 1) * (D / 3 + .012)), .003, r.uniform(.8, 1.05), 2.5, 0, ends='end')
    y1 = .054 + H; q = .008
    a = [(0, y1 + q, z) for z in (-.24, 0, .24)] + [(0, y1 - .006, D / 2 + .012), (0, H * .5, D / 2 + q), (0, .024, D / 2 + .004), (0, .016, 0), (0, .024, -D / 2 - .004), (0, H * .5, -D / 2 - q), (0, y1 - .006, -D / 2 - .012)]; K.pipe(a, .010, 'rope', 6, closed=True)
    b = [(x, y1 + q + (.016 if x == 0 else 0), .03) for x in (-.36, -.12, 0, .12, .36)] + [(W / 2 + .018, y1 - .008, .03), (W / 2 + q, H * .5, .03), (W / 2 + .004, .024, .03), (0, .014, .03), (-W / 2 - .004, .024, .03), (-W / 2 - q, H * .5, .03), (-W / 2 - .018, y1 - .008, .03)]; K.pipe(b, .010, 'rope', 6, closed=True)
    K.pipe([(.030 * math.cos(u) * (1 - u / 40), y1 + .030 + .004 * math.sin(u * 1.5), .03 + .026 * math.sin(u)) for u in [i * .9 for i in range(8)]], .0095, 'rope', 5); K.pipe([(.02, y1 + .03, .05), (.06, y1 + .024, .10), (.11, y1 + .009, .13), (.17, y1 + .009, .12)], .009, 'rope', 5); K.pipe([(-.02, y1 + .03, .04), (-.05, y1 + .028, .09), (-.045, y1 + .009, .15), (-.075, y1 + .009, .19)], .009, 'rope', 5)
    # merchant's mark, burned in: a 4 on a stem over two initials
    z = D / 2 + .0012
    for x, y, w, h, a in ((-.155, .30, .009, .20, 0), (-.180, .345, .008, .085, -.62), (-.150, .318, .085, .008, 0), (-.155, .20, .075, .008, 0), (-.186, .235, .008, .062, 0), (-.124, .235, .008, .062, .28), (-.105, .235, .008, .062, -.28)): K.local([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [[0, 1, 2, 3]], 'iron', T(x, y, z, 0, 0, a), .14)
    done(K, 'good_closed', .3)
def bracket(K, L, h, x=0):
    """Wrought iron arm that sticks out of a wall (z = 0) along z, with a scroll above it."""
    K.block(.045, h + .16, .010, 'iron', T(0, h / 2 - .02, .005), .003); [K.nail(T(0, y, .010, math.pi / 2), .012) for y in (h + .03, h - .02, -.07)]
    K.pipe([(0, 0, 0), (0, 0, L - .03)], .0110, 'iron', 4, up=(1, 1, 0), soft=False); K.pipe([(0, 0, L - .035), (0, .004, L - .02), (0, .012, L - .006), (0, .032, L)], lambda t: lerp(.0115, .003, t), 'iron', 5)
    a = [(z, y) for z, y in curl(L * .74, .080, .012, .066, 4.7 + 5.2, 4.7, 10)]; b = [(L * .55, .03), (L * .36, h * .42), (L * .17, h * .72)]; c = curl(.085, h - .035, .055, .012, .35, 5.2, 9); K.pipe([(0, y, z) for z, y in a + b + c], lambda t: .0075 + .002 * math.sin(t * math.pi), 'iron', 5)
    K.pipe([(0, y, z) for z, y in [(L * .30, .008)] + curl(L * .30 - .045, .062, .054, .010, -1.4, 3.9, 8)], lambda t: lerp(.007, .005, t), 'iron', 5); K.block(.024, .030, .016, 'iron', T(0, .014, L * .55), 0)
def ring(K, M, r, t, mat='iron', n=7, m=4, sx=1, sy=1): K.pipe([(math.cos(a) * r * sx, math.sin(a) * r * sy, 0) for a in [i / n * math.tau for i in range(n)]], t, mat, m, M, closed=True, R='cast' if mat == 'castiron' else None)
def sign():
    K = G(110); L = .78; bracket(K, L, .34); c = .42; w, h = .52, .46; y0 = -.075
    o = [(-w / 2, -h), (w / 2, -h), (w / 2, -.10), (w / 2 - .02, -.075), (w * .30, -.065), (w * .20, -.025), (w * .10, -.004), (0, 0)]; o += [(-x, y) for x, y in o[2:-1][::-1]]; TR = T(0, y0, c, 0, -math.pi / 2)
    K.slab(o, .030, 'paint', TR, .005, 1.0, 2, 1); [K.pipe([(x * .985, y - .004 + .012 * (y < -.3), s * .016) for x, y in o], .0095, 'gold', 3, TR, closed=True) for s in (1, -1)]
    for z in (-.17, .17): ring(K, T(0, y0 - .046, c + z, 0, math.pi / 2), .018, .0036, sy=1.25); ring(K, T(0, -.020, c + z, 0, 0, 0), .026, .0042, n=6, sy=1.35)
    for s in (1, -1):  # gilded scales on both sides
        M = TR @ T(0, -.085, s * .017, 0, 0 if s > 0 else math.pi)
        K.pipe([(0, .010, .004), (0, -.05, .004), (0, -.25, .004), (0, -.30, .004)], lambda t: .0055 + .003 * math.sin(t * 9), 'gold', 4, M); K.block(.13, .016, .012, 'gold', M @ T(0, -.31, .004), 0); K.block(.075, .014, .012, 'gold', M @ T(0, -.297, .004), 0); K.pipe([(lerp(-.17, .17, i / 8), -.066 + .020 * math.cos((i / 4 - 1) * 1.5), .006) for i in range(9)], lambda t: .0045 + .0040 * (1 - abs(2 * t - 1)), 'gold', 5, M); K.ball2(.013, 'gold', M @ T(0, .008, .004), 6, 3)
        for q in (1, -1):
            x = q * .17; K.sheet(lambda u, v: (x + (u * 2 - 1) * .068, -.225 - math.sin(u * math.pi) * .030 * v, .004 + .012 * math.sin(v * math.pi) ** .5 if 0 < v < 1 else .001), 8, 2, 'gold', out=(0, 0, 1), M=M); K.pipe([(x - .070, -.224, .006), (x + .070, -.224, .006)], .0045, 'gold', 4, M); [K.pipe([(x, -.066, .006), (x + d, -.224, .006)], .0026, 'gold', 3, M, caps=False) for d in (-.062, 0, .062)]
    done(K, 'good_sign', .25, None)

# ----- weapons -----
def pistol():
    """Dutch flintlock pistol, about 1660, after the ones from Maastricht in the Rijksmuseum (NG-2002-23-191 and 198: 46 cm, bore 12 to 14 mm, ring and drum-shaped band on the barrel). The barrel points up (+y), the trigger is at +z, the lock at -x (the right-hand side). The hand closes at (0, 0, 0)."""
    K = G(150); ax = -.0400; PA = ('patina', .13); st = lambda **o: dict(R='patina', cell=.12, **o)
    # y, z, half width, half height up and down, slope of the grip in degrees, squareness
    ST = [(-.0765, .0385, .0030, .0040, .0040, 28, 2), (-.0748, .0376, .0105, .0125, .0125, 28, 2), (-.0685, .0346, .0172, .0203, .0200, 28, 2.1), (-.0570, .0291, .0202, .0238, .0232, 28, 2.1), (-.0430, .0220, .0185, .0218, .0212, 28, 2.1), (-.0270, .0138, .0150, .0178, .0175, 27, 2.1), (-.0100, .0052, .0134, .0158, .0158, 26, 2.1), (.0080, -.0035, .0130, .0152, .0154, 25, 2.1), (.0260, -.0120, .0134, .0156, .0158, 23, 2.2), (.0430, -.0190, .0147, .0164, .0162, 17, 2.4), (.0580, -.0238, .0164, .0172, .0162, 10, 2.9), (.0740, -.0270, .0176, .0176, .0150, 4, 3.6),
          (.0950, -.0290, .0180, .0152, .0135, 0, 4.0), (.1250, -.0300, .0180, .0117, .0130, 0, 4.0), (.1600, -.0305, .0177, .0107, .0125, 0, 3.8), (.1860, -.0310, .0158, .0102, .0110, 0, 2.9), (.2150, -.0315, .0138, .0097, .0095, 0, 2.3), (.3000, -.0325, .0125, .0087, .0080, 0, 2.2), (.4000, -.0335, .0113, .0077, .0065, 0, 2.2), (.4180, -.0336, .0110, .0075, .0062, 0, 2.2)]
    SP = spline(ST, 8); pw = lambda x, p: math.copysign(abs(x) ** (2 / p), x)
    def skin(t, a, off=0):
        y, z, w, u, d, f, p = SP[min(len(SP) - 1, round(t * 8))]; f = math.radians(f); lx, lz = pw(math.cos(a), p) * (w + off), pw(math.sin(a), p) * ((d if math.sin(a) > 0 else u) + off); return V(lx, y + lz * math.sin(f), z + lz * math.cos(f))
    ts = [0, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 8.5, 9, 9.5, 10, 10.5, 11, 12, 13, 14, 14.5, 15, 15.5, 16, 17, 18, 19]; mid = lambda c: V(0, c.y, SP[min(range(len(SP)), key=lambda i: abs(SP[i][0] - c.y))][1])
    n = 16; N = len(ts) - 1; K.sheet(lambda u, v: skin(ts[round(v * N)], u * math.tau), n, N, 'walnut', out=lambda c: c - mid(c), k=6, grain='v'); K.local([skin(19, i / n * math.tau) for i in range(n)], [list(range(n))[::-1]], 'walnut', None, .6, 7, 1)
    # brass butt cap with a tongue along both sides, and its button; brass nose at the other end
    tc = lambda a: 2.55 + 1.55 * abs(math.cos(a)) ** 7 + .25 * abs(math.sin(a)) ** 7; q = 6; K.sheet(lambda u, v: (lambda j, a: skin(tc(a) * (0, .24, .46, .66, .84, 1, 1)[j], a, .0012 if j < q else -.0002))(round(v * q), u * math.tau), 18, q, 'brass', out=lambda c: c - V(0, -.045, .022)); K.turn([(.0056, -.001), (.0056, .0014), (.0034, .0032), (0, .0038)], 10, 'brass', T(0, -.0772, .0390, -math.radians(28) + math.pi)); K.block(.0078, .0005, .0010, 'brass', T(0, -.0772, .0390, -math.radians(28) + math.pi) @ T(0, .0037, 0, 0, .5), 0, .12)
    K.sheet(lambda u, v: (lambda t, o: skin(t, u * math.tau, o))((18.35, 18.35, 19, 19)[round(v * 3)], (-.0002, .0009, .0009, -.0030)[round(v * 3)]) + V(0, .0012 * (v > .6), 0), n, 3, 'brass', out=lambda c: c - V(0, .405, -.034))
    # barrel: eight-sided, a turned ring, then round to the muzzle
    B = T(0, 0, ax); fl = 1 / math.cos(math.pi / 8); K.turn([(0, .0975), (.0122 * fl, .0975), (.0128 * fl, .0982), (.0108 * fl, .2130), (.0100 * fl, .2134)], 8, 'gunsteel', B, a0=math.pi / 8, crisp=True, **st())
    K.turn([(.0100, .2125), (.0116, .2142), (.0121, .2160), (.0103, .2184), (.0103, .2206), (.0110, .2218), (.0099, .2244), (.0090, .3300), (.0083, .4205), (.0094, .4212), (.0097, .4270), (.0095, .4340), (.0085, .4350), (.0068, .4350), (.0066, .3900)], 16, 'gunsteel', B, **st()); K.turn([(.0066, .392), (0, .392)], 8, 'gunsteel', B, var=.05, R='patina')
    TG = Matrix(((1, 0, 0, 0), (0, math.cos(.24), -math.sin(.24), .0990), (0, math.sin(.24) * -1, -math.cos(.24), -.0463), (0, 0, 0, 1))); K.slab([(-.0045, 0), (.0045, 0), (.0040, -.022), (.0022, -.030), (-.0022, -.030), (-.0040, -.022)], .0022, 'gunsteel', TG, .0005, R=PA); K.pipe([(0, .4235, ax - .0096), (0, .4310, ax - .0096)], .0022, 'brass', 6, sq=.55); K.turn([(.0030, 0), (.0030, .0007), (.0012, .0014), (0, .0014)], 8, 'gunsteel', T(0, .0800, -.0452, -math.pi / 2 - .24), R='patina', cu=8)
    # ramrod and its pipes
    zr = -.0238; K.turn([(.0036, .200), (.0036, .4110), (.0046, .4160), (.0050, .4270), (.0044, .4305), (0, .4312)], 8, 'walnut', T(0, 0, zr), k=6, var=.75)
    for y0, l in ((.198, .030), (.290, .014), (.368, .014)): K.turn([(.0042, y0), (.0059, y0 + .0010), (.0051, y0 + .0032), (.0051, y0 + l - .0032), (.0059, y0 + l - .0010), (.0040, y0 + l)], 9, 'brass', T(0, 0, zr))
    # lock plate, with a line cut round its edge
    xs = -.0186; pl = [(.0415, -.0300), (.0490, -.0338), (.0600, -.0372), (.0770, -.0390), (.1000, -.0397), (.1110, -.0412), (.1360, -.0412), (.1470, -.0398), (.1600, -.0383), (.1705, -.0345), (.1730, -.0302), (.1685, -.0258), (.1520, -.0222), (.1300, -.0202), (.1070, -.0187), (.0870, -.0192), (.0680, -.0222), (.0520, -.0262)]; K.slab(pl, .0044, 'gunsteel', SIDE(xs), .0009, .92, R=PA); cc = (.108, -.0302); K.slab([(cc[0] + (a - cc[0]) * .955, cc[1] + (b - cc[1]) * .80) for a, b in pl], .0008, 'gunsteel', SIDE(xs - .0023), .0004, 1.12, R=PA)
    for y, z, r in ((.0610, -.0300, .0030), (.1625, -.0300, .0028), (.1130, -.0245, .0026)): K.turn([(r, 0), (r * .95, .0008), (r * .6, .0014), (0, .0015)], 8, 'gunsteel', T(xs - .0026, y, z, 0, 0, math.pi / 2), var=.9, R='patina', cu=8); K.block(.0003, r * 1.6, .0006, 'gunsteel', T(xs - .0042, y, z, y * 40), 0, .08)
    # pan with its fence, steel standing over it, and the spring that holds the steel
    xp = xs - .0020; K.sheet(lambda u, v: (xp - math.sin(u * math.pi) * .0122 * math.cos(v * math.pi / 2), .1235 - math.cos(u * math.pi) * .0094 * math.cos(v * math.pi / 2), -.0428 + math.sin(v * math.pi / 2) * .0082), 8, 4, 'gunsteel', 'patina', 8, 4, out=lambda c: c - V(xp, .1235, -.0428)); K.block(.0125, .0024, .0085, 'gunsteel', T(xp - .0058, .1132, -.0448), .0005, R=PA)
    K.block(.0130, .0190, .0032, 'gunsteel', T(xp - .0064, .1238, -.0445), .0008, R=PA); fz = [(.1166, -.0452), (.1164, -.0520), (.1168, -.0580), (.1178, -.0640), (.1196, -.0695), (.1212, -.0722)]; bk = [(.1222, -.0452), (.1206, -.0520), (.1206, -.0580), (.1212, -.0640), (.1222, -.0690), (.1226, -.0716)]; X = lambda s, v: xp - .0064 + s * lerp(.0066, .0060, v)
    sec = [(-1, 0), (1, 0), (1, .55), (.62, 1), (-.62, 1), (-1, .55)]; K.sheet(lambda u, v: (lambda j, s: (X(s[0], v), lerp(fz[j][0], bk[j][0], s[1]), lerp(fz[j][1], bk[j][1], s[1])))(round(v * 5), sec[round(u * 6) % 6]), 6, 5, 'gunsteel', 'patina', 6, 5, out=lambda c: c - V(xp - .0064, .1194, c.z), var=1.1); K.local([(X(s[0], 1), lerp(fz[5][0], bk[5][0], s[1]), lerp(fz[5][1], bk[5][1], s[1])) for s in sec], [[5, 4, 3, 2, 1, 0]], 'gunsteel', None, 1.1, R=PA)
    K.slab([(.1310, -.0463), (.1410, -.0456), (.1480, -.0434), (.1504, -.0395), (.1470, -.0360), (.1425, -.0380), (.1395, -.0418), (.1310, -.0430)], .0048, 'gunsteel', SIDE(xp - .0040), .0008, R=PA); K.turn([(.0029, 0), (.0027, .0012), (.0013, .0018), (0, .0018)], 8, 'gunsteel', T(xp - .0063, .1450, -.0405, 0, 0, math.pi / 2), R='patina', cu=8); K.ribbon([(.1430, -.0356), (.1500, -.0348), (.1580, -.0346), (.1625, -.0333), (.1630, -.0316), (.1580, -.0306), (.1450, -.0301), (.1320, -.0298)], lambda t: .0046, .0013, 'gunsteel', T(xp - .0024), R='patina', cu=6, cv=7)
    # left side: small brass plate for the two lock screws
    K.slab([(.0700, -.0290), (.0730, -.0325), (.0785, -.0330), (.0840, -.0300), (.0960, -.0280), (.1090, -.0290), (.1200, -.0325), (.1290, -.0345), (.1350, -.0318), (.1340, -.0275), (.1280, -.0262), (.1180, -.0282), (.1070, -.0255), (.0950, -.0240), (.0830, -.0255), (.0760, -.0250), (.0715, -.0262)], .0018, 'brass', SIDE(.0182), .0004)
    for y, z in ((.0775, -.0290), (.1285, -.0304)): K.turn([(.0032, 0), (.0030, .0008), (.0018, .0014), (0, .0015)], 8, 'gunsteel', T(.0190, y, z, 0, 0, -math.pi / 2), R='patina', cu=8); K.block(.0004, .0050, .0008, 'gunsteel', T(.0206, y, z, .5), 0, .08)
    # trigger, plate and guard
    K.block(.0085, .046, .0016, 'brass', T(0, .0830, -.0134, 0), .0004); K.pipe([(0, .0790, -.0135), (0, .0792, -.0070), (0, .0775, .0005), (0, .0738, .0060), (0, .0705, .0072), (0, .0692, .0052)], lambda t: lerp(.0032, .0017, t), 'gunsteel', 8, sq=.62, up=(1, 0, 0), R='patina', cu=5)
    gp = [(.1600, -.0186), (.1520, -.0177), (.1400, -.0166), (.1310, -.0146), (.1255, -.0100), (.1225, -.0030), (.1190, .0045), (.1125, .0110), (.1030, .0150), (.0920, .0166), (.0810, .0160), (.0710, .0134), (.0635, .0086), (.0575, .0030), (.0505, -.0002), (.0430, .0002), (.0350, .0028), (.0270, .0064), (.0200, .0094)]; K.ribbon(gp, lambda t: .0040 + .0078 * ss(min(1, min(t, 1 - t) * 9)) * (1 - .28 * math.exp(-((t - .72) / .06) ** 2)) - .0040 * math.exp(-((t - .13) / .035) ** 2), .0026, 'brass')
    done(K, 'arm_pistol', .05, None, samples=64)
    # the cock, drawn as it strikes the steel and then turned back: the model as delivered is cocked
    K = G(151); R = T(0, 0, 0, -math.radians(44)); O = [(.0062, .0062), (.0088, .0010), (.0074, -.0046), (.0036, -.0072), (-.0006, -.0100), (-.0024, -.0142), (-.0008, -.0190), (.0040, -.0226), (.0110, -.0252), (.0180, -.0262), (.0262, -.0264), (.0266, -.0296), (.0180, -.0304), (.0100, -.0310), (.0068, -.0330), (.0052, -.0400), (.0030, -.0486), (-.0008, -.0502), (-.0006, -.0440), (-.0010, -.0372), (-.0032, -.0312), (-.0078, -.0260), (-.0104, -.0190), (-.0100, -.0110), (-.0084, -.0040), (-.0076, .0024), (-.0040, .0078), (.0014, .0088)]
    K.slab(O[::-1], .0054, 'gunsteel', R @ SIDE(0), .0012, 1.05, R=PA); K.turn([(.0062, 0), (.0060, .0012), (.0034, .0026), (0, .0028)], 10, 'gunsteel', R @ T(-.0027, 0, 0, 0, 0, math.pi / 2), R='patina', cu=10); K.block(.0006, .0095, .0012, 'gunsteel', R @ T(-.0055, 0, 0, .7), 0, .08)
    J = R @ T(.0015, .0168, -.0283, -.02); K.block(.0140, .0195, .0036, 'gunsteel', J, .0008, 1.05, R=PA); K.block(.0140, .0190, .0034, 'gunsteel', J @ T(0, 0, -.0118, .05), .0008, 1.05, R=PA); K.block(.0128, .0165, .0076, 'leather', J @ T(0, .0010, -.0056), .0020, 1.1); w = .0060
    K.local([(-w, -.006, .0020), (w, -.006, .0020), (w, -.006, -.0026), (-w, -.006, -.0026), (-w, .0070, .0022), (w, .0074, .0022), (w, .0070, -.0026), (-w, .0066, -.0028), (-w * .95, .0165, .0004), (w * .4, .0172, .0002), (w * .97, .0160, .0006)], [[4, 5, 10, 9, 8], [6, 7, 8, 9, 10], [7, 4, 8], [5, 6, 10], [0, 1, 5, 4], [2, 3, 7, 6], [3, 0, 4, 7], [1, 2, 6, 5]], 'flint', J @ T(0, .0010, -.0056), crisp=True)
    K.pipe([(0, -.0040, .003), (0, -.0040, -.0165)], .0021, 'gunsteel', 6, J, R='patina', cu=1); K.turn([(.0021, 0), (.0040, .0010), (.0044, .0026), (.0032, .0046), (0, .0056)], 9, 'gunsteel', J @ T(0, -.0040, -.0134, -math.pi / 2), R='patina', cu=9); done(K, 'arm_cock', .03, None, samples=64)
def chainshot():
    K = G(152); L, r = .60, .045
    for s in (1, -1): M = T(s * (L / 2 - r), r, 0, 0, 0, -s * math.pi / 2) @ T(0, 0, 0, 0, K.r.random() * 3); K.turn([(0, 0), (r - .003, .0), (r, .003)] + [(math.cos(a) * r, math.sin(a) * r) for a in (.38, .80, 1.2)] + [(0, r)], 14, 'castiron', M, R='cast', cu=7, cell=.12, flat=({0}, .12)); ring(K, T(s * (L / 2 - r - .012), r, 0), .012, .0045, 'castiron', 7, 4)
    n = 9; x1 = L / 2 - r - .036; p = lambda t: ss(abs(2 * t - 1) * 1.12 - .30); d = 2 * x1 / (n - 1)
    for i in range(n):
        t = i / (n - 1); sl = math.atan((p(t + .5 / (n - 1)) - p(t - .5 / (n - 1))) * r * .82 / d); flat = 1 if i % 2 == 0 else 0
        K.pipe([(math.copysign(.0165, math.cos(a)) + math.cos(a) * .0125, math.sin(a) * .0125, 0) for a in [(q + .5) / 8 * math.tau for q in range(8)]], .0052, 'castiron', 6, T(lerp(-x1, x1, t), lerp(.0062 + .0115 * (1 - flat), r * .97, p(t)), .018 * math.sin(i * 1.3) * (1 - abs(2 * t - 1))) @ Matrix.Rotation(sl, 4, 'Z') @ Matrix.Rotation(math.pi / 2 - .12 * (1 if i % 4 else -1) if flat else .30, 4, 'X'), closed=True, var=K.r.uniform(.85, 1.15), R='cast', cu=4)
    done(K, 'arm_chain', .1)
def grape():
    K = G(153); r = .0212; R = .0335; K.turn([(.048, 0), (.051, .003), (.051, .024), (.048, .028), (.0, .028)], 14, 'spar', k=4); y0 = .046; lay = .0375
    for l in range(3):
        for i in range(6): a = (i + .5 * (l % 2)) / 6 * math.tau; K.dome(r, (math.cos(a), .25 * l - .1, math.sin(a)), (math.cos(a) * R, y0 + l * lay, math.sin(a) * R), 'castiron', 7, R='cast', cu=7, cv=3, var=K.r.uniform(.8, 1.2))
    for i in range(3): a = i / 3 * math.tau + .4; K.dome(r, (math.cos(a) * .6, 1, math.sin(a) * .6), (math.cos(a) * .020, y0 + 2.92 * lay, math.sin(a) * .020), 'castiron', 7, R='cast', cu=7, cv=3, var=K.r.uniform(.8, 1.2))
    K.pipe([(0, .02, 0), (0, y0 + 2.6 * lay, 0)], .020, 'castiron', 6, var=.25, R='cast')
    # canvas, turned down round the foot, and the cord that ties it all
    pr = [(.0525, .002), (.0540, .018), (.0540, .034), (.0590, .032), (.0630, .040), (.0620, .056), (.0570, .060), (.0535, .050)]; K.sheet(lambda u, v: (lambda a, p: (math.cos(a) * p[0] * (1 + (.05 * math.sin(6 * a + 1) + .03 * math.sin(11 * a)) * max(0, v - .3)), p[1] + .005 * math.sin(5 * a) * (v > .4), math.sin(a) * p[0] * (1 + (.05 * math.sin(6 * a + 1) + .03 * math.sin(11 * a)) * max(0, v - .3))))(u * math.tau, pr[round(v * 7)]), 16, 7, 'goods', 'weave', 4, 1, out=lambda c: V(c.x, 0, c.z) if c.y < .03 else V(0, 0, 0), var=1.12, tv=[0, .2, .4, .46, .56, .76, .82, .95])
    [K.pipe([(math.cos(a) * .0548, y + .001 * math.sin(3 * a), math.sin(a) * .0548) for a in [i / 12 * math.tau for i in range(12)]], .0032, 'rope', 4, closed=True) for y in (.0165,)]; top = y0 + 3.62 * lay
    for s in (1, -1):
        for i in range(6): K.pipe([((math.cos(a) * q), y, math.sin(a) * q) for a, y, q in [((i / 6 + s * j / 4 * .34) * math.tau + .26, y0 + lerp(-.018, 2.9, j / 4) * lay, .0568) for j in range(5)]] + [(math.cos((i / 6 + s * .37) * math.tau) * .026, top - .010, math.sin((i / 6 + s * .37) * math.tau) * .026), (0, top + .002, 0)], .0023, 'rope', 3, caps=False)
    K.pipe([(math.cos(a) * .010, top + .001 + a * .0008, math.sin(a) * .010) for a in [i * 1.05 for i in range(10)]], .0034, 'rope', 4); K.pipe([(0, top, 0), (.004, top + .02, .003), (.018, top + .034, .010), (.034, top + .026, .02)], .0032, 'rope', 4); done(K, 'arm_grape', .06)
def shot():
    K = G(154); r = .050; g = 2 * r + .001; y = r + .020; K.block(.38, .02, .38, 'timber', T(0, .01, 0), 0, .8, 3)
    for a in range(4): R = T(0, 0, 0, 0, a * math.pi / 2); K.block(.40, .060, .034, 'timber', R @ T(0, .034, .183), .006, K.r.uniform(.85, 1.05), 3, 0, ends='end'); [K.nail(R @ T(x, .034, .200, math.pi / 2), .007, 'castiron') for x in (-.18, .18)]
    for l, m in enumerate((3, 2, 1)):
        for i in range(m):
            for j in range(m):
                if l == 0 and i == j == 1: continue
                K.ball2(r, 'castiron', T((i - (m - 1) / 2) * g, y + l * g * .7071, (j - (m - 1) / 2) * g, 0 if l == 0 else K.r.uniform(-.5, .5), K.r.random() * 6, 0 if l == 0 else K.r.uniform(-.5, .5)), 10, 4 if l == 0 else 6, .36 if l == 0 else 0, R='cast', cu=5, cell=.12, var=K.r.uniform(.75, 1.2))
    done(K, 'arm_ball', .12)

# ----- museum -----
def leg(K, M, h, w=.075, n=10):
    """Turned table leg with a ball, square where the rails come in."""
    K.turn([(.022, 0), (.038, .018), (.034, .040), (.022, .050)], n, 'waxed', M, k=3); K.block(w, .085, w, 'waxed', M @ T(0, .0925, 0), .005, 1, 3, 1); a, b = .135, h - .125
    p = [(.030, 0), (.036, .018), (.023, .040), (.024, .070), (.050, .135), (.055, .195), (.040, .280), (.022, .350), (.025, .395), (.036, .412), (.027, .432)]; s = (b - a) / .432; K.turn([(r, a + y * s) for r, y in p], n, 'waxed', M, k=3); K.block(w, .125, w, 'waxed', M @ T(0, h - .0625, 0), 0, 1, 3, 1)
def pane(K, w, h, d, M): K.block(w, h, d, 'glass_case', M, 0, 1.1)
def case_table():
    K = G(170); W, D = 1.40, .65; h = .78; lx, lz = W / 2 - .075, D / 2 - .07
    for x in (1, -1):
        for z in (1, -1): leg(K, T(x * lx, 0, z * lz), h)
        K.block(.05, .04, 2 * lz - .07, 'waxed', T(x * lx, .092, 0), .005, .9, 3); K.block(.022, .095, 2 * lz - .07, 'waxed', T(x * (lx + .012), h - .062, 0), 0, .95, 3)
    for z in (1, -1): K.block(2 * lx - .07, .095, .022, 'waxed', T(0, h - .062, z * (lz + .012)), 0, 1, 3); K.block(2 * lx - .07, .012, .030, 'waxed', T(0, h - .112, z * (lz + .012)), .004, .85, 3)
    K.block(2 * lx - .04, .04, .05, 'waxed', T(0, .092, 0), .005, .9, 3); K.block(W - .02, .020, D - .02, 'waxed', T(0, h + .010, 0), .007, .9, 3); y = h + .020; t = .034  # tray: rail all round, linen on the bottom
    for z in (1, -1): K.block(W, .075, t, 'waxed', T(0, y + .0375, z * (D / 2 - t / 2)), .006, 1.02, 3)
    for x in (1, -1): K.block(t, .075, D - 2 * t, 'waxed', T(x * (W / 2 - t / 2), y + .0375, 0), .006, .98, 3, 2)
    K.block(W - 2 * t + .004, .030, D - 2 * t + .004, 'sail', T(0, .845, 0), 0, 1, 4); top = 1.05; g0 = y + .075; b = .009
    for x in (1, -1):
        for z in (1, -1): K.block(b, top - g0, b, 'brass', T(x * (W / 2 - .014), (top + g0) / 2, z * (D / 2 - .014)), 0)
        K.block(b, b, D - .028 + b, 'brass', T(x * (W / 2 - .014), top - b / 2, 0), 0)
    for z in (1, -1): K.block(W - .028 + b, b, b, 'brass', T(0, top - b / 2, z * (D / 2 - .014)), 0)
    K.block(.05, .032, .004, 'brass', T(0, y + .045, D / 2 + .001), .001); K.block(.005, .012, .002, 'brass', T(0, y + .043, D / 2 + .0035), 0, .10); done(K, 'case_table', .5)
    K = G(171); e = .014; [pane(K, W - 2 * e - b, top - g0 - b, .004, T(0, (top + g0 - b) / 2, z * (D / 2 - e))) for z in (1, -1)]; [pane(K, .004, top - g0 - b, D - 2 * e - b, T(x * (W / 2 - e), (top + g0 - b) / 2, 0)) for x in (1, -1)]; pane(K, W - 2 * e - b, .004, D - 2 * e - b, T(0, top - .0025, 0)); done(K, 'case_table_glass', ao=False)
def case_tall():
    K = G(172); W = .60; K.block(W, .10, W, 'waxed', T(0, .05, 0), .008, .85, 3, 0); K.block(W - .03, .022, W - .03, 'waxed', T(0, .111, 0), .010, .95, 3, 0); a, b = .122, .925; q = W / 2 - .040; K.block(2 * q - .03, b - a, 2 * q - .03, 'waxed', T(0, (a + b) / 2, 0), 0, .72, 3, 1)
    for x in (1, -1):
        for z in (1, -1): K.block(.075, b - a, .075, 'waxed', T(x * (q - .0375 + .008), (a + b) / 2, z * (q - .0375 + .008)), .005, 1, 3, 1)
    for i in range(4):
        R = T(0, 0, 0, 0, i * math.pi / 2)
        for y, h in ((a + .045, .09), (b - .045, .09)): K.block(2 * q - .13, h, .030, 'waxed', R @ T(0, y, q - .010), .004, .97, 3, 0)
        K.block(2 * q - .21, b - a - .27, .022, 'waxed', R @ T(0, (a + b) / 2, q - .014), .018, 1.02, 3, 1)
    K.block(W - .04, .020, W - .04, 'waxed', T(0, .935, 0), .008, .95, 3, 0); K.block(W, .040, W, 'waxed', T(0, .965, 0), .008, 1, 3, 0); K.block(W - .030, .012, W - .030, 'waxed', T(0, .990, 0), 0, .9, 3, 0); K.block(W - .075, .016, W - .075, 'sail', T(0, .992, 0), 0, 1, 4)
    g, e, top = .985, .008, 1.55; w = W / 2 - .020
    for x in (1, -1):
        for z in (1, -1): K.block(e, top - g, e, 'brass', T(x * w, (top + g) / 2, z * w), 0)
        for y, q, p in ((top - e / 2, e, e), (1.002, .014, e * 1.4)): K.block(p, q, 2 * w + e, 'brass', T(x * w, y, 0), 0); K.block(2 * w + e, q, p, 'brass', T(0, y, x * w), 0)
    done(K, 'case_tall', .4); K = G(173)
    for s in (1, -1): pane(K, 2 * w - e, top - 1.009 - e, .004, T(0, (top + 1.009 - e) / 2, s * w)); pane(K, .004, top - 1.009 - e, 2 * w - e, T(s * w, (top + 1.009 - e) / 2, 0))
    pane(K, 2 * w - e, .004, 2 * w - e, T(0, top - .003, 0)); done(K, 'case_tall_glass', ao=False)
def case_dress():
    K = G(174); W = 1.10; K.block(W, .055, W, 'waxed', T(0, .0275, 0), .008, .85, 3, 0); K.block(W - .05, .08, W - .05, 'waxed', T(0, .09, 0), 0, .95, 3, 0); K.block(W, .050, W, 'waxed', T(0, .150, 0), .012, 1.0, 3, 0); K.block(W - .11, .012, W - .11, 'sail', T(0, .174, 0), 0, 1, 4); g, top, e = .175, .18 + 1.75, .010; w = W / 2 - .035
    for i in range(4): R = T(0, 0, 0, 0, i * math.pi / 2); [K.block(.44, .044, .012, 'waxed', R @ T(x, .090, W / 2 - .022), .005, 1.05, 3, 0) for x in (-.25, .25)]
    for x in (1, -1):
        for z in (1, -1): K.block(e, top - g, e, 'brass', T(x * w, (top + g) / 2, z * w), 0)
        for y, q in ((top - e / 2, e), (g + .012, .024)): K.block(e, q, 2 * w + e, 'brass', T(x * w, y, 0), 0); K.block(2 * w + e, q, e, 'brass', T(0, y, x * w), 0)
    done(K, 'case_dress', .5); K = G(175); a = g + .024
    for s in (1, -1): pane(K, 2 * w - e, top - a - e, .005, T(0, (top + a - e) / 2, s * w)); pane(K, .005, top - a - e, 2 * w - e, T(s * w, (top + a - e) / 2, 0))
    pane(K, 2 * w - e, .005, 2 * w - e, T(0, top - .004, 0)); done(K, 'case_dress_glass', ao=False)
def cushion():
    K = G(176); R = .130; n = 14
    def f(u, v, s):
        x, z = u * 2 - 1, v * 2 - 1; ed = max(abs(x), abs(z)); px, pz = x * (1 - .075 * (1 - z * z) * abs(x) ** 3), z * (1 - .075 * (1 - x * x) * abs(z) ** 3); full = ((1 - x ** 4) * (1 - z ** 4)) ** .42; d = math.hypot(x + .06, z - .04); a = math.atan2(z, x)
        if s < 0: return (px * R, .024 - .024 * min(1, full * 1.6), pz * R)
        w = .0020 * math.sin(9 * a + 2 * math.sin(3 * a)) * (d * (1 - ed ** 6)); return (px * R, .024 + .040 * full - .0140 * math.exp(-(d / .42) ** 2) + w * full, pz * R)
    c = lambda t: math.sin((t * 2 - 1) * math.pi / 2) * .5 + .5; K.sheet(lambda u, v: f(c(u), c(v), 1), n, n, 'velvet', out=(0, 1, 0), k=6); K.sheet(lambda u, v: f(c(u), c(v), -1), 6, 6, 'velvet', out=(0, -1, 0), k=6, var=.8)
    q = [c(i / 6) for i in range(6)]; K.pipe([f(t, 0, 1) for t in q] + [f(1, t, 1) for t in q] + [f(1 - t, 1, 1) for t in q] + [f(0, 1 - t, 1) for t in q], .0034, '+gilt', 4, closed=True); done(K, 'cushion', .1)
def label():
    K = G(177); W, L = .14, .07; a = math.radians(32); d, h = math.cos(a) * L, math.sin(a) * L; b = .008; K.slab([(-d / 2, 0), (d / 2, 0), (d / 2, b), (-d / 2, h + b)][::-1], W, 'waxed', T(0, 0, 0, 0, -math.pi / 2), .0015, .95, 5, 2)
    M = T(0, b + h / 2 + .0012, 0, a); w, l, t = W / 2 - .004, L / 2 - .004, .0016; q = .0009; P = [(-w, 0, l), (w, 0, l), (w, 0, -l), (-w, 0, -l)]; I = [(x * (1 - q / w), t, z * (1 - q / l)) for x, y, z in P]; uv = lambda x, z: (.5 + x / (2 * w), .5 - z / (2 * l)); F = [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]; A = P + I; K.put(A, F, [[uv(A[i][0], A[i][2]) for i in f] for f in F], 'brass', 1, M, paint=True)  # the game can paint a text on the plate
    for x in (1, -1): K.turn([(.0030, 0), (.0028, .0008), (0, .0014)], 8, 'iron', M @ T(x * (w - .007), t, 0), var=1.2); K.block(.0040, .0003, .0007, 'iron', M @ T(x * (w - .007), t + .0013, 0, 0, .6 * x), 0, .15)
    done(K, 'label', .05)
def frame():
    """Opening 1.0 x 0.7 m; the moulding is 11.5 cm wide: a garland of laurel, held by carved leaves on the corners and in the middle of the sides. Rows of the profile: (distance from the opening, height)."""
    K = G(178); W, H, B, D = 1.0, .7, .115, .055; cy = B + H / 2; per = .74
    P1, P2, P3 = [(0, 0), (0, .015), (.005, .020), (.011, .015), (.026, .013), (.033, .019)], [(.033, .019), (.044, .034), (.058, .043), (.072, .043), (.086, .034), (.096, .021)], [(.096, .021), (.098, .027), (.104, .029), (.111, .023), (.115, .013), (.115, 0)]; PP = P1[1:] + P2[1:] + P3[1:-1]
    def zp(o): k = next((i for i in range(len(PP) - 1) if PP[i + 1][0] >= o - 1e-9), len(PP) - 2); (a, x), (b, y) = PP[k:k + 2]; return lerp(x, y, clamp((o - a) / max(1e-9, b - a), 0, 1))
    LO = 5; nu = LO * 2; lob = lambda u: round(u * nu) % 2; O = lambda u: lerp(.021, .1065, u); pl = lambda n, m: dict(tu=[.004 * i for i in range(n + 1)], tv=[.035] * (m + 1))
    edge = lambda u, L: L * (.66 + .34 * lob(u)) * (1 - .42 * abs(u * 2 - 1) ** 1.5); lift = lambda u, t: (.0004 + .0092 * lob(u)) * (1 - .80 * t ** 3) * (.55 + .45 * min(1, t * 4)) + .0012
    vein = lambda m, l: lambda i, j, I, J: at('carve', J / m * l / per * 1.6, .315 if I % 2 else .090)
    for i, L in enumerate((W, H, W, H)):
        M = T(0, cy, -D / 2) @ Matrix.Rotation(i * math.pi / 2, 4, 'Z'); q = (H if i % 2 == 0 else W) / 2
        def side(P, X, tv):  # X: places along the side, clear of the carved leaves, so that their shadow does not darken all of it
            m, nn = len(P) - 1, len(X) + 1; x = lambda i, o: -L / 2 - o if i == 0 else L / 2 + o if i == nn else X[i - 1]; K.sheet(lambda u, v: (lambda o, h: (x(round(u * nn), o), -q - o, h))(*P[round(v * m)]), nn, m, 'gilt', 'carve', tu=[abs(x(i, .065)) / per for i in range(nn + 1)], tv=tv, out=(0, -.3, 1), M=M)
        e = L / 2 - .088; side(P1, [-e, e], [.01, .03, .06, .02, .05, .065]); side(P2, [-e, -.108, 0, .108, e], [.337, .47, .60, .73, .87, .985]); side(P3, [-e, e], [.02, .04, .065, .05, .03, .01])
        for s in (1, -1): K.sheet(lambda u, v: (s * (L / 2 + O(u) - v * edge(u, .125)), -q - O(u), zp(O(u)) + lift(u, v)), nu, 4, 'gilt', 'carve', own=vein(4, .125), out=(0, 0, 1), M=M, soft=True)
        J = [-1, -.72, -.16, 0, .16, .72, 1]; K.sheet(lambda u, v: (lambda t: (t * edge(u, .092), -q - O(u), zp(O(u)) + (lift(u, abs(t)) if abs(t) > .1 else .0135)))(J[round(v * 6)]), nu, 6, 'gilt', 'carve', own=vein(6, .184), out=(0, 0, 1), M=M, soft=True)
    done(K, 'frame', .035, None)
def box_money():
    K = G(179); w = .30; d = .26; y0, y1 = .70, .955; m = 'waxed'; K.block(.44, .05, .10, m, T(0, .025, 0), .008, .85, 3, 0); K.block(.10, .05, .44, m, T(0, .026, 0), .008, .8, 3, 2); K.block(.115, .66, .115, m, T(0, .37, 0), .014, 1, 3, 1)
    for i in range(4): R = T(0, 0, 0, 0, i * math.pi / 2); K.slab([(0, 0), (.13, 0), (.115, .022), (.05, .06), (.022, .13), (0, .15)], .045, m, R @ T(.055, .05, 0), .004, .9, 3, 0); K.slab([(0, 0), (.06, 0), (.045, -.035), (.02, -.08), (0, -.10)][::-1], .05, m, R @ T(.055, y0, 0), .004, .9, 3, 0)
    K.block(w, .032, d, m, T(0, y0 + .016, 0), .005, .9, 3, 0); q = y0 + .032; h = y1 - q
    for s in (1, -1): [K.block(w - .01, h / 2 - .001, .024, m, T(0, q + h / 4 + i * h / 2, s * (d / 2 - .017)), .003, K.r.uniform(.85, 1.1), 3, 0) for i in range(2)]; [K.block(.024, h / 2 - .001, d - .058, m, T(s * (w / 2 - .017), q + h / 4 + i * h / 2, 0), 0, K.r.uniform(.85, 1.1), 3, 2) for i in range(2)]
    K.block(w + .024, .042, d + .024, m, T(0, y1 + .021, 0), .009, 1.02, 3, 0); top = y1 + .042
    for x in (-.105, .105):  # iron straps from the back, over the lid, down the front
        K.block(.032, .004, d + .030, 'iron', T(x, top + .001, 0), .0012); [K.block(.032, .050, .004, 'iron', T(x, y1 + .018, s * (d / 2 + .0135)), 0) for s in (1, -1)]; [K.block(.032, h + .02, .004, 'iron', T(x, q + h / 2 - .008, s * (d / 2 - .003)), 0) for s in (1, -1)]; [K.nail(T(x, top + .003, z), .008) for z in (-.10, .0, .10)]; [K.nail(T(x, y, d / 2 - .001, math.pi / 2), .008) for y in (q + .03, q + .12, q + .19)]
    for y in (q + .035, q + h - .045): [K.block(.004, .030, d - .008, 'iron', T(s * (w / 2 - .003), y, 0), 0) for s in (1, -1)]; [K.nail(T(s * (w / 2 - .001), y, z, 0, 0, -s * math.pi / 2), .008) for s in (1, -1) for z in (-.08, .08)]
    K.block(.115, .004, .052, 'iron', T(0, top + .001, 0), .0015); K.block(.062, .0012, .0075, 'iron', T(0, top + .0034, 0), 0, .10); [K.block(.070, .003, .004, 'iron', T(0, top + .0042, z), 0) for z in (-.007, .007)]
    K.block(.036, .115, .005, 'iron', T(0, y1 - .030, d / 2 + .0145), .0015); K.pipe([(-.013, y1 - .072, d / 2 + .024), (-.013, y1 - .052, d / 2 + .024), (-.007, y1 - .041, d / 2 + .024), (.007, y1 - .041, d / 2 + .024), (.013, y1 - .052, d / 2 + .024), (.013, y1 - .072, d / 2 + .024)], .0038, 'iron', 5, var=1.2); K.slab([(-.024, 0), (-.018, -.034), (0, -.046), (.018, -.034), (.024, 0), (.018, .008), (-.018, .008)][::-1], .018, 'iron', T(0, y1 - .076, d / 2 + .025), .003); K.block(.004, .012, .001, 'iron', T(0, y1 - .094, d / 2 + .0345), 0, .12); done(K, 'box_money', .3)
def sign_round():
    K = G(180); L = .90; bracket(K, L, .36); c, w, h = .47, .35, .25; yc = -.075 - h; n = 28; O = [(math.cos(i / n * math.tau), math.sin(i / n * math.tau)) for i in range(n)]
    for s in (1, -1): P = [V(s * .0125, yc + b * (h - .010), c + a * (w - .010)) for a, b in O]; f = list(range(n)); f = f if s < 0 else f[::-1]; K.put(P, [f], [[(.5 - s * O[i][0] / 2, .5 + O[i][1] / 2) for i in f]], 'signpaint')  # the two painted faces: the picture reads from left to right on both sides
    K.sheet(lambda u, v: (lambda o, p: (p[0], yc + math.sin(o) * (h + p[1]), c + math.cos(o) * (w + p[1])))(u * math.tau, [(-.0124, -.012), (-.0185, -.008), (-.0150, .002), (.0150, .002), (.0185, -.008), (.0124, -.012)][round(v * 5)]), n, 5, 'waxed', out=lambda q: q - V(0, yc + (q.y - yc) * .955, c + (q.z - c) * .968), k=3, grain='u', var=.8)
    for z in (-.19, .19): y = yc + math.sqrt(1 - (z / w) ** 2) * h; a, b = y + .016, -.030; ring(K, T(0, y + .006, c + z, 0, math.pi / 2), .015, .0036); ring(K, T(0, (a + b) / 2, c + z), .011, .0032, sy=(b - a + .016) / 2 / .011); ring(K, T(0, -.012, c + z, 0, math.pi / 2, 0), .001 + .024, .0040)
    done(K, 'sign_round', .25, None)
def sign_lamp():
    K = G(181); L = .52; bracket(K, L, .24); c = .40; r, h = .088, .235; y0 = -.13 - h - .055; n = 6; ring(K, T(0, -.012, c, 0, math.pi / 2), .024, .0038); ring(K, T(0, -.052, c), .021, .0036, sy=1.2)
    K.turn([(0, y0 - .034), (.012, y0 - .028), (.020, y0 - .014), (r + .010, y0 - .008), (r + .018, y0 - .002), (r + .018, y0 + .004), (r + .006, y0 + .010), (r - .004, y0 + .010)], n, 'iron', T(0, 0, c), crisp=True); P = lambda i, q, y: V(math.cos(i / n * math.tau) * q, y, c - math.sin(i / n * math.tau) * q)
    for i in range(n): K.pipe([P(i, r, y0 + .008), P(i, r + .008, y0 + h)], .0056, 'iron', 4, caps=False, soft=False); K.put([P(i, r - .004, y0 + .010), P(i + 1, r - .004, y0 + .010), P(i + 1, r + .004, y0 + h), P(i, r + .004, y0 + h)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 'lamp', crisp=True); K.pipe([P(i, r + .003, y0 + h * .5), P(i + 1, r + .003, y0 + h * .5)], .0026, 'iron', 4, caps=False)
    t = y0 + h; K.turn([(r + .004, t - .006), (r + .020, t - .004), (r + .022, t + .002), (r + .004, t + .020), (r * .62, t + .052), (.036, t + .072), (.034, t + .078), (.034, t + .100), (.044, t + .102), (.040, t + .110), (.012, t + .126), (0, t + .130)], n, 'iron', T(0, 0, c), crisp=True); ring(K, T(0, t + .140, c, 0, math.pi / 2), .014, .0034); done(K, 'sign_lamp', .2, None)
def rope_post():
    """Post with a cord to the next one, 1.2 m to the right; and the same post without cord, for the end of the row."""
    h = .92; K = G(182); K.turn([(.140, 0), (.146, .008), (.144, .022), (.128, .034), (.060, .052), (.034, .070), (.030, .085)], 18, 'brass'); K.turn([(.024, .075), (.030, .095), (.0235, .13), (.0225, .45), (.021, h - .10), (.026, h - .085)], 10, 'waxed', k=4, var=.34); K.turn([(.027, h - .095), (.031, h - .083), (.0265, h - .070), (.0265, h - .030), (.031, h - .017), (.018, h - .004), (.017, h + .006), (.032, h + .028), (.034, h + .044), (.024, h + .064), (0, h + .073)], 14, 'brass')
    for s in (1, -1): ring(K, T(s * .036, h - .052, 0), .011, .0032, 'brass')
    end = done(K, 'rope_post_end', .3); K = G(183); a, y1 = 1.2, h - .058; x0, x1 = .050, a - .050; f = lambda t: y1 - .235 * (1 - (2 * t - 1) ** 2); K.pipe([(lerp(x0 + .024, x1 - .024, t), f(t), 0) for t in [i / 18 for i in range(19)]], .0135, '+cordred', 7, caps=False, lay=1.1)
    for s, x in ((1, x0), (-1, x1)): M = T(x, y1 - .001, 0, 0, 0, -s * math.pi / 2 - s * .62); K.turn([(.0, -.004), (.0165, .003), (.0165, .034), (.0180, .038), (.012, .043)], 9, 'brass', M); K.pipe([(x + s * .002, y1, 0), (x - s * .010, y1 + .010, 0), (x - s * .018, y1 + .006, 0), (x - s * .017, y1 - .004, 0)], .0030, 'brass', 4)
    cord = done(K, 'rope_post_cord', .3)
    if end and cord: OUT.remove(cord); o = bpy.data.objects.new('rope_post', end.data); bpy.context.collection.objects.link(o); cord.parent = o; OUT.append(o)  # both posts share one mesh
def shrink(path):
    """Places in the picture outside 0..1 as 16-bit numbers too: the packer only does that for places inside 0..1."""
    import json, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]; A, B = j['accessors'], j['bufferViews']; part = [raw[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in B]
    for i in {p['attributes']['TEXCOORD_0'] for m in j['meshes'] for p in m['primitives']}:
        a = A[i]; d = np.frombuffer(part[a['bufferView']], '<f4').reshape(-1, 2).copy()
        if np.ptp(d, 0).max() < 1e-6:  # no picture on this part (see NOPIC)
            for m in j['meshes']:
                for p in m['primitives']:
                    if p['attributes'].get('TEXCOORD_0') == i: del p['attributes']['TEXCOORD_0']
            continue
        if d.min() > -1e-5 and d.max() < 1 + 1e-5: continue
        d -= np.maximum(0, np.ceil(d.max(0) - 1 - 1e-4)); assert d.min() > -1.001 and d.max() < 1.001, (i, d.min(0), d.max(0)); part[a['bufferView']] = np.round(np.clip(d, -1, 1) * 32767).astype('<i2').tobytes(); a.update(componentType=5122, normalized=True); a.pop('min', 0); a.pop('max', 0)
    o = b''
    for v, p in zip(B, part): v['byteOffset'] = len(o); v['byteLength'] = len(p); o += p + b'\0' * (-len(p) % 4)
    j['buffers'][0]['byteLength'] = len(o); j['materials'] = [{'name': m['name']} for m in j['materials']]; j['extensionsUsed'] = j['extensionsRequired'] = ['KHR_mesh_quantization']; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(o)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(o), 0x004E4942) + o)
ALL = [herring, cheese, salt, grain, timber, cloth, beer, spice, closed, sign, pistol, chainshot, grape, shot, case_table, case_tall, case_dress, cushion, label, frame, box_money, sign_round, sign_lamp, rope_post]
if __name__ == '__main__':
    if sys.argv[1] == 'tex': textures(sys.argv[2]); sys.exit()
    WANT = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; reset()
    for f in ALL: f()
    export(OUT, sys.argv[1]); shrink(sys.argv[1]); size = lambda o: ' x '.join('%.3f' % (max(v.co[a] for v in o.data.vertices) - min(v.co[a] for v in o.data.vertices)) for a in (0, 2, 1))
    for o in OUT: print('%-18s %5d tris  %s  y %.3f..%.3f  %s' % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), size(o), min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices), ' '.join(m.name for m in o.data.materials)))

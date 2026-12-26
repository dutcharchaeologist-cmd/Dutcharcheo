"""Pictures for wreck.glb: wood from the sea floor, crusted iron, and one sheet with fish, crab, starfish, rope, end grain and grit.
Usage: python wreck_tex.py <texture folder>     needs hd/wood.webp (see photo.py)
Writes wreckwood, crust and sealife: 512 px, and in hd 1024 px with relief (_n) and with shade, roughness (_r)."""
import sys, os, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
S = 1024
# place of everything in the picture sealife (pixels): left, top, right, bottom
REG = dict(cod=(0, 0, 1024, 256), herring=(0, 256, 512, 384), flounder=(512, 256, 1024, 544), crab=(0, 384, 256, 592), star=(256, 384, 512, 640), rope=(0, 640, 512, 704), fin=(0, 704, 256, 832), rings=(256, 704, 384, 832), plain=(384, 704, 512, 832), hide=(0, 832, 256, 1024), bed=(256, 832, 512, 1024), grit=(544, 576, 1024, 1024))
R = np.random.default_rng(7)
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def soft(shape, s, wrap=True, seed=None):
    """Clouds without a seam, about -2..2. s = size of a cloud in pixels (one number, or down and across)."""
    q = nd.gaussian_filter((R if seed is None else np.random.default_rng(seed)).standard_normal(shape), s, mode='wrap' if wrap else 'reflect'); return (q - q.mean()) / q.std()
A_ = np.array
def mix(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def relief(h, k=1.): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def cells(n, s, seed, stretch=1.):
    """Distance to the nearest and second nearest of n points on a tile of s x s, and which point it is."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); p = r.random((n, 2)) * s; Q = np.concatenate([p + [a * s, b * s] for a in (-1, 0, 1) for b in (-1, 0, 1)]); g = np.stack(np.meshgrid(np.arange(s), np.arange(s), indexing='ij'), -1).reshape(-1, 2) * [1, 1 / stretch]; Q = Q * [1, 1 / stretch]; d, i = cKDTree(Q).query(g, k=2); return d[:, 0].reshape(s, s), d[:, 1].reshape(s, s), (i[:, 0] % n).reshape(s, s)
def save(D, n, c, h, k, rough, shade):
    im = Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f'{D}/hd/{n}.webp', quality=84, method=6); im.resize((512, 512), Image.LANCZOS).save(f'{D}/{n}.webp', quality=80, method=6)
    Image.fromarray((relief(h, k) * 255 + .5).astype(np.uint8)).save(f'{D}/hd/{n}_n.webp', quality=82, method=6)
    Image.fromarray((np.clip(np.stack([shade, rough, np.zeros_like(shade)], 2), 0, 1) * 255 + .5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{D}/hd/{n}_r.webp', quality=80, method=6); print(n, 'mean', np.round(c.mean((0, 1)), 2))

def wreckwood(D):
    """Grain along x. Soft wood gone, hard rings left standing, cracks, round holes and open tunnels of the shipworm with a chalk lining."""
    w = np.asarray(Image.open(f'{D}/hd/wood.webp').convert('RGB'), float) / 255; l = w.mean(2); d = l - nd.gaussian_filter(l, 30, mode='wrap'); d /= d.std(); big = soft((S, S), (40, 110)); mid = soft((S, S), (7, 60)); g = np.clip(.5 + .16 * d + .09 * mid, 0, 1)
    n = soft((S, S), (2.6, 90)); crack = np.exp(-(n / .045) ** 2) * st(soft((S, S), (30, 80)), .2, 1.2); crack = np.clip(nd.gaussian_filter(crack, (.7, 1.5), mode='wrap') * 1.5, 0, 1)
    holes, tun, lime = np.zeros((S, S)), np.zeros((S, S)), np.zeros((S, S)); worm = st(soft((S, S), 95), -.5, .9)
    def dot(img, x, y, r, v=1.): 
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): cv2.circle(img, (int((x + ox) * 16), int((y + oy) * 16)), int(r * 16), v, -1, cv2.LINE_AA, 4)
    k = 0
    while k < 520:
        x, y = R.random(2) * S
        if R.random() < worm[int(y), int(x)] ** 2: dot(holes, x, y, R.uniform(1.7, 4.2)); k += 1
    k = 0
    while k < 34:
        x, y = R.random(2) * S
        if R.random() < worm[int(y), int(x)]:
            k += 1; a = R.uniform(-.25, .25); r = R.uniform(2.6, 5); L = int(R.uniform(16, 80))
            for i in range(L): x += 2.4; a = a * .93 + R.normal(0, .06); y += 2.4 * np.sin(a); q = r * min(1, (i + 2) / 8, (L - i + 1) / 5); dot(tun, x % S, y % S, q); dot(lime, x % S, y % S, q + 1.2) if (i // 7 + k) % 3 else None
    tun = nd.gaussian_filter(tun, .8, mode='wrap'); lime = np.clip(nd.gaussian_filter(lime, .8, mode='wrap') - tun * .55, 0, 1)
    c = mix((.30, .245, .195), (.74, .66, .56), g); c = mix(c, c * (.80, .84, .86), st(big, -.6, 1.4)); c = mix(c, (.53, .43, .31), st(-big, .5, 1.8) * .45); c = mix(c, (.13, .10, .08), crack * .85); c = mix(c, (.70, .66, .58), lime * .55); c = mix(c, (.17, .135, .11), tun * .72); c = mix(c, (.07, .055, .05), nd.gaussian_filter(holes, .6, mode='wrap') * .95); c *= (1 + .05 * soft((S, S), 1.1))[..., None]; c = mix(c, c.mean(2)[..., None] * np.ones(3) * (1.03, 1., .95), .38) * 1.06
    h = .55 * nd.gaussian_filter(d, .8, mode='wrap') + .5 * mid + .8 * big - 3.2 * crack - 3.4 * nd.gaussian_filter(holes, 1, mode='wrap') - 2.8 * tun + .6 * lime
    save(D, 'wreckwood', c, h, .75, .93 - .12 * g + .05 * crack, 1 - .6 * crack - .5 * holes - .3 * tun)
def crust(D):
    """What grows round iron in the sea: sand and shells baked together by rust. Kept grey-brown; the points of the model tint it."""
    big, mid, fine = soft((S, S), 70), soft((S, S), 16), soft((S, S), 3.2); d1, d2, i = cells(900, S, 3); e1, e2, j = cells(5200, S, 5); peb = np.clip(1 - d1 / 17, 0, 1) ** .6; gr = np.clip(1 - e1 / 7, 0, 1) ** .7; tone = np.random.default_rng(1).random(900)[i]; ton2 = np.random.default_rng(2).random(5200)[j]
    c = mix((.42, .33, .24), (.66, .56, .44), st(mid + .5 * big, -1.4, 1.6)); c = mix(c, (.60, .36, .19), st(big + .7 * mid, .6, 2.1) * .62); c = mix(c, (.20, .155, .13), st(-mid - .6 * big, .9, 2.2) * .8); c = mix(c, (.80, .75, .66), (tone > .90) * st(peb, .25, .5) * .8); c = mix(c, c * .62, (tone < .16) * st(peb, .2, .5)); c *= (.80 + .34 * gr * ton2 + .06 * fine)[..., None]
    h = 2.2 * mid + 2.6 * big + peb * (1.2 + 3 * tone) + 1.3 * gr * ton2 + .25 * fine
    for _ in range(46):  # barnacles
        x, y, r = R.random() * S, R.random() * S, R.uniform(6, 13)
        yy, xx = np.ogrid[:S, :S]; dx, dy = (xx - x + S / 2) % S - S / 2, (yy - y + S / 2) % S - S / 2; q = np.hypot(dx, dy) / (r * (1 + .10 * np.sin(np.arctan2(dy, dx) * 6 + x))); m = st(-q, -1.05, -.9); c = mix(c, np.array((.80, .77, .70)) * (.82 + .2 * np.clip(np.sin(np.arctan2(dy, dx) * 6 + x), 0, 1))[..., None], m * .92); c = mix(c, (.16, .13, .11), st(-q, -.42, -.30)); h = h * (1 - m) + m * (h[int(y), int(x)] + 9 * np.clip(1.25 - q, 0, .8)) - 7 * st(-q, -.42, -.25)
    save(D, 'crust', c, h, .30, .90 + .04 * fine, np.clip(.86 + .16 * st(h, -6, 5), 0, 1))

def sealife(D):
    C, H, Q = np.full((S, S, 3), .92), np.zeros((S, S)), np.full((S, S), .75)
    def put(n, c, h=None, q=None): a, b, e, f = REG[n]; C[b:f, a:e] = c; H[b:f, a:e] = 0 if h is None else h; Q[b:f, a:e] = .75 if q is None else q
    def area(n): a, b, e, f = REG[n]; w, h = e - a, f - b; v, u = np.mgrid[0:h, 0:w]; return w, h, (u + .5) / w, (v + .5) / h
    noise = lambda w, h, s, seed: soft((h, w), s, False, seed)
    # cod: nose on the left, back on top, belly at the bottom
    w, h, u, v = area('cod'); n1, n2, n3 = noise(w, h, 13, 1), noise(w, h, 4.2, 2), noise(w, h, 2, 3); t = st(v + .05 * n1, .40, .78); c = mix((.33, .30, .17), (.60, .55, .37), st(v + .04 * n1, .05, .52)); c = mix(c, (.92, .90, .85), t); sp = st(n2 + .45 * n1, .35, .85) * (1 - st(v, .52, .74)) * st(u, .10, .2); c = mix(c, (.25, .18, .085), sp * .72); c = mix(c, (.72, .64, .42), st(-n2 - .3 * n1, .7, 1.4) * (1 - t) * .5)
    lv = .30 + .13 * st(u, .30, .62) + .05 * st(u, .6, 1) - .05 * np.exp(-((u - .30) / .08) ** 2); ln = np.exp(-((v - lv) * h / 3.2) ** 2) * st(u, .22, .26); c = mix(c, (.90, .87, .74), ln * .85)
    gill = np.exp(-((u - (.235 - .55 * (v - .55) ** 2)) * w / 3.) ** 2) * st(v, .16, .24) * (1 - st(v, .84, .94)); c = mix(c, (.17, .13, .08), gill * .7); c = mix(c, (.30, .22, .16), np.exp(-((v - (.60 - .35 * u)) * h / 2.2) ** 2) * (1 - st(u, .055, .075)) * .9); c = mix(c, (.55, .47, .33), (1 - st(u, .02, .2)) * .35 * (1 - t))
    sc = np.sin((u * w + v * h) * .62) * np.sin((u * w - v * h) * .62); put('cod', c * (1 + .035 * n3 + .03 * sc)[..., None], .5 * n2 * (1 - t) + .5 * sc - 2 * gill + 1.2 * ln, .42 + .1 * t)
    # herring: blue-green back, silver sides with scales
    w, h, u, v = area('herring'); n1, n2 = noise(w, h, 9, 4), noise(w, h, 1.5, 5); c = mix((.10, .19, .24), (.30, .46, .50), st(v, .02, .30)); c = mix(c, (.80, .84, .85), st(v + .02 * n1, .26, .40)); c = mix(c, (.93, .93, .91), st(v, .72, .95)); X, Y = u * w / 8., v * h / 6.; ro = np.floor(Y); fx, fy = (X + .5 * (ro % 2)) % 1 - .5, Y % 1; arc = np.hypot(fx * 1.15, fy - .1); sc = np.clip(1 - np.abs(arc - .62) / .12, 0, 1) * st(u, .24, .27); c *= (1 - .26 * sc * st(v, .2, .4) + .05 * n1 + .04 * n2)[..., None]
    c = mix(c, (.36, .40, .42), np.exp(-((u - (.215 - .5 * (v - .5) ** 2)) * w / 2.) ** 2) * .85); c = mix(c, (.70, .66, .55), (1 - st(u, .05, .2)) * .4 * st(v, .3, .5)); d = np.hypot((u - .085) * w, (v - .40) * h); c = mix(c, (.80, .76, .60), st(-d, -9.5, -8.2)); c = mix(c, (.02, .02, .03), st(-d, -5.6, -4.6)); put('herring', c, -.8 * sc, .30)
    # flounder from above: head on the left, rays of the fin seam towards the edge
    w, h, u, v = area('flounder'); n1, n2, n3 = noise(w, h, 17, 6), noise(w, h, 5, 7), noise(w, h, 1.8, 8); x, y = u * 2 - 1, v * 2 - 1; rim = np.hypot(np.clip(np.abs(x + .08) - .1, 0, 9) / .84, y / .98); c = mix((.25, .20, .12), (.46, .39, .25), st(n1 + .5 * n2, -1.4, 1.5)); c = mix(c, (.62, .56, .40), st(n2 - .4 * n1, 1.0, 1.9) * .6); c = mix(c, (.14, .11, .06), st(-n2 + .2 * n1, 1.1, 1.9) * .7)
    for _ in range(24):
        a, r = R.random() * 6.28, R.uniform(.12, .92) ** .7; px, py, s = np.cos(a) * r * .78 - .05, np.sin(a) * r * .72, R.uniform(4, 7.5); q = np.hypot((x - px) * w / 2, (y - py) * h / 2); c = mix(c, (.66, .32, .12), st(-q, -s, -s * .55) * .8)
    ray = np.sin(u * w * .55 + y * np.sign(y) * 6 * x); seam = st(rim, .74, .80); c = mix(c, c * (1.10 + .22 * ray)[..., None], seam); c = mix(c, (.52, .45, .30), np.exp(-((y - .06 * np.exp(-((x + .55) / .16) ** 2)) * h / 2 / 2.2) ** 2) * (1 - seam) * .5); put('flounder', c * (1 + .05 * n3)[..., None], .6 * n2 + .8 * ray * seam, .5)
    # shore crab from above: eyes at the top
    w, h, u, v = area('crab'); n1, n2 = noise(w, h, 9, 9), noise(w, h, 2.4, 10); x, y = np.abs(u * 2 - 1), v * 2 - 1; c = mix((.15, .17, .10), (.34, .35, .20), st(n1, -1.3, 1.5)); c = mix(c, (.62, .58, .38), st(n2 + .3 * n1, 1.1, 1.8) * .7); mark = np.exp(-((np.hypot(x - .02, (y - .25) * 1.1) - .40) / .045) ** 2) * st(y, .0, .3) + .8 * np.exp(-((y + .22 + .4 * x * x) / .05) ** 2) * (x < .55); c = mix(c, (.09, .095, .06), np.clip(mark, 0, 1) * .75); c = mix(c, (.50, .33, .16), st(np.hypot(x, y * .98), .82, 1.02) * .6); put('crab', c, 1.1 * n2 - 3.5 * mark, .42)
    # starfish: five arms, white spines in rows
    w, h, u, v = area('star'); n1, n2 = noise(w, h, 11, 11), noise(w, h, 2, 12); x, y = u * 2 - 1, 1 - v * 2; r, a = np.hypot(x, y), (np.arctan2(x, y) / (2 * np.pi) * 5 + .5) % 1 - .5; side = np.sin(a * 2 * np.pi / 5) * r; c = mix((.50, .27, .15), (.70, .46, .28), st(n1 + n2 * .4, -1.4, 1.6)); d1, d2, i = cells(560, 256, 9); sp = st(-d1, -3.1, -1.7); c = mix(c, (.93, .85, .70), sp * .9); row = np.exp(-(side * w / 2 / 2.2) ** 2) * (np.sin(r * 74) > -.2) * (r > .1); c = mix(c, (.95, .88, .74), row * .9); c = mix(c, (.34, .13, .06), st(np.abs(side), .10, .20) * .45); q = np.hypot(x - .06, y - .10); c = mix(c, (.92, .87, .76), st(-q, -.045, -.03)); put('star', c, 3.5 * sp + 3 * row, .72)
    # rope, laid of three strands
    w, h, u, v = area('rope'); p = (u * 16 + v * 1.0) % 1; b = np.abs(p - .5) * 2; f = noise(w, h, (1.2, 5), 13); c = mix((.62, .53, .40), (.25, .19, .13), b ** 3); yarn = np.sin((u * 16 - v * 2.2) * 2 * np.pi * 4); put('rope', c * (1 + .10 * f + .07 * yarn)[..., None], 6 * (1 - b ** 2) + .5 * yarn, .92)
    w, h, u, v = area('fin'); ray = np.sin(u * 2 * np.pi * 17 + v * 1.5); c = mix((.50, .44, .29), (.66, .60, .43), st(ray, -.7, .8)); c = mix(c, (.72, .67, .52), st(v, .5, 1) * .6); put('fin', c * (1 + .06 * noise(w, h, 3, 14))[..., None], 1.6 * ray, .5)
    w, h, u, v = area('rings'); x, y = u * 2 - 1.05, v * 2 - .93; r, a = np.hypot(x, y), np.arctan2(y, x); q = r * 44 + 1.6 * np.sin(a * 2 + 1) + .8 * np.sin(a * 5); c = mix((.47, .39, .28), (.62, .54, .40), st(np.sin(q), -.6, .8)); ck = np.max([np.exp(-(((a - z + np.pi) % (2 * np.pi) - np.pi) * r * 64 / 1.3) ** 2) * (r < e) for z, e in ((.4, .9), (2.3, .7), (-1.9, .95), (-.7, .5))], 0); c = mix(c, (.16, .11, .07), ck * .8); c = mix(c, (.24, .19, .13), st(r, .84, .98) * .8); put('rings', c, 1.2 * np.sin(q) - 5 * ck, .85)
    put('plain', .92)
    w, h, u, v = area('hide'); n1, n2, n3 = noise(w, h, 14, 15), noise(w, h, 4, 16), noise(w, h, 1.4, 17); cr = np.exp(-(noise(w, h, (4, 9), 18) / .10) ** 2); c = mix((.62, .60, .57), (.92, .90, .86), st(n1 + .5 * n2, -1.6, 1.6)) * (1 + .05 * n3 - .22 * cr)[..., None]; put('hide', c, 1.1 * n2 + .5 * n3 - 1.6 * cr, .72)
    w, h, u, v = area('bed'); c = np.tile(A_((.085, .072, .055)), (h, w, 1)); H_ = np.zeros((h, w)); r = np.random.default_rng(5); yy, xx = np.mgrid[0:h, 0:w]  # mussels, one over the other
    for k in range(230):
        x, y, a, l = r.random() * (w + 20) - 10, r.random() * (h + 20) - 10, r.random() * 6.28, r.uniform(15, 24); dx, dy = (xx - x) * np.cos(a) + (yy - y) * np.sin(a), (yy - y) * np.cos(a) - (xx - x) * np.sin(a); p, q = dx / l, dy / (l * .50); q = q / np.clip(1 + .38 * p, .3, 2); e = 1 - p * p - q * q; m = st(e, .0, .07); hh = np.sqrt(np.clip(e, 0, 1)); tint = r.uniform(.7, 1.3); f = mix(A_((.115, .115, .135)) * tint, A_((.235, .235, .265)) * tint, hh ** 2 * .7); f = mix(f, (.27, .185, .095), st(p, .25, .95) * r.uniform(.2, .75)); f = mix(f, (.46, .42, .45), st(-p, .55, .95) * .6); f *= (1 + .16 * np.sin(np.hypot(p + 1, q * .7) * 26))[..., None] * (.55 + .45 * st(e, 0, .35))[..., None]; c = mix(c, f, m); H_ = H_ * (1 - m) + m * (k * .012 + 9 * hh)
        if r.random() < .22: z = np.hypot(xx - x - r.normal(0, 4), yy - y - r.normal(0, 4)) / r.uniform(2, 3.6); c = mix(c, (.78, .75, .68), st(-z, -1.1, -.8)); c = mix(c, (.2, .17, .14), st(-z, -.4, -.25)); H_ += 2 * st(-z, -1.1, -.6)
    put('bed', c, H_, .5)
    w, h, u, v = area('grit'); n1, n2, n3, n4 = noise(w, h, 40, 19), noise(w, h, 8, 20), noise(w, h, 2.2, 21), noise(w, h, 1, 22); pit = st(n3 + .3 * n4, 1.5, 2.1); c = mix((.64, .63, .61), (.93, .92, .90), st(n1 * .6 + n2, -1.8, 1.8)) * (1 + .05 * n4 + .04 * n3 - .30 * pit)[..., None]; put('grit', c, .9 * n2 + .6 * n3 + .3 * n4 - 3 * pit, .78)
    save(D, 'sealife', C, H, .32, Q, np.ones((S, S)))
if __name__ == '__main__':
    os.makedirs(sys.argv[1] + '/hd', exist_ok=True)
    for f in (wreckwood, crust, sealife):
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]: f(sys.argv[1])

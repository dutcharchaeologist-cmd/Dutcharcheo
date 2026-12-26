"""Pictures for the archaeological finds: museum photos in the public domain and drawn patterns become colour, relief and gloss.
Usage: python finds_tex.py <work folder> ../assets/tex     Photos that are not in the work folder yet are fetched from the museums.
Outlines, profiles and heights that finds.py needs go to <work folder>/shapes.pkl."""
import sys, os, math, pickle, urllib.request, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd
MICRIO, MET = 'https://iiif.micr.io/%s/full/2400,/0/default.jpg', 'https://images.metmuseum.org/CRDImages/%s'
SRC = dict(tile=MICRIO % 'Kjaga', lion=MICRIO % 'ZTKhI', real=MICRIO % 'MfXFc', jug=MICRIO % 'QevQV', print=MICRIO % 'yihut', badge=MET % 'cl/original/cdi1996-260-2s1.jpg', comb=MET % 'md/original/dp30524.jpg')
# Rijksmuseum (public domain mark): tile BK-NM-11954, lion dollar 1663 KOG-MP-1-1558A, Mexican piece of eight NG-1986-1-15, jug BK-NM-10069, print from Nova Zembla NG-2011-42-2
# The Met, Open Access (CC0): badge of Saint Adrian 466291, comb 465459
im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
lum = lambda c: c @ np.array([.3, .59, .11], np.float32)
def G(a, s, wrap=False): return nd.gaussian_filter(a, s if a.ndim == 2 else (s, s, 0), mode='wrap' if wrap else 'nearest')
def norm(h, p=2): a, b = np.percentile(h, p), np.percentile(h, 100 - p); return np.clip((h - a) / (b - a + 1e-9), 0, 1)
def sst(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load(n):
    f = f'{WORK}/{n}.jpg'
    if not os.path.exists(f): b = urllib.request.urlopen(urllib.request.Request(SRC[n], headers={'User-Agent': 'Mozilla/5.0'}), timeout=90).read(); open(f, 'wb').write(b)
    return np.asarray(Image.open(f).convert('RGB'), np.float32) / 255
def noise(H, W, beta, seed, lo=1, hi=1e9, ax=(1, 1)):
    """Noise that repeats without a seam. ax: stretch in x and y."""
    f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((H, W))); k = np.hypot(np.fft.rfftfreq(W)[None] * W * ax[0], np.fft.fftfreq(H)[:, None] * H * ax[1]); k[0, 0] = 1
    o = np.fft.irfft2(f * np.where((k >= lo) & (k <= hi), k ** -beta, 0), (H, W)); return (o / o.std()).astype(np.float32)
def alone(a):
    """The game lays every relief over itself once more, 4.7 times as small, as fine grain up close. For a picture that is not a pattern that would show small ghosts of the picture: take them out beforehand."""
    H, W = a.shape; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); u, v = ((X + .5) / W * 4.7 + .31) % 1 * W - .5, ((Y + .5) / H * 4.7 + .31) % 1 * H - .5; o = a.copy()
    for _ in range(7): o = a - .42 * cv2.remap(cv2.GaussianBlur(np.pad(o, 8, mode='wrap'), (0, 0), 1.3), u.astype(np.float32) + 8, v.astype(np.float32) + 8, cv2.INTER_LINEAR)
    return o
def save(n, col, h, rough, wrap=False, s=1.0, rs=2, q=84, ao=None, low=.5):
    """col: colour, h: relief in pixels, rough: gloss map."""
    H, W = h.shape; d = (lambda x: (np.roll(h, -1, x) - np.roll(h, 1, x)) / 2) if wrap else (lambda x: np.gradient(h, axis=x)); dx, dy = d(1) * s, d(0) * s; l = np.sqrt(dx ** 2 + dy ** 2 + 1); nx, ny = -dx / l, dy / l
    if not wrap: nx, ny = alone(nx), alone(ny)
    nx, ny = np.clip(nx, -.95, .95), np.clip(ny, -.95, .95); nm = np.stack([nx, ny, np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, .04, 1))], 2) * .5 + .5; rough = np.broadcast_to(np.asarray(rough, np.float32), (H, W)); orm = np.stack([np.ones((H, W)) if ao is None else ao, rough, np.zeros((H, W))], 2)
    os.makedirs(f'{OUT}/hd', exist_ok=True); im(col).save(f'{OUT}/hd/{n}.webp', quality=q, method=6); im(nm).save(f'{OUT}/hd/{n}_n.webp', quality=86, method=6); im(orm).resize((W // rs, H // rs), Image.LANCZOS).save(f'{OUT}/hd/{n}_r.webp', quality=78, method=6); im(col).resize((int(W * low), int(H * low)), Image.LANCZOS).save(f'{OUT}/{n}.webp', quality=80, method=6)
    print(n.ljust(12), W, H, 'mean', np.round(col.mean((0, 1)), 2), 'kB', [os.path.getsize(f'{OUT}/{p}') // 1024 for p in (f'hd/{n}.webp', f'hd/{n}_n.webp', f'hd/{n}_r.webp', f'{n}.webp')])
def sfs(L, light=(-.7, -.7), a=.5, big=22, eps=.02):
    """Relief guessed from one photo: worn high parts are bright, and slopes that face the lamp are brighter than slopes that turn away."""
    I = L / (G(L, big) + .02) - 1; H, W = I.shape; p = 32; Q = np.pad(I, p, mode='reflect'); kx, ky = np.meshgrid(np.fft.fftfreq(W + 2 * p), np.fft.fftfreq(H + 2 * p)); k = (kx * light[0] + ky * light[1]) * 2 * np.pi
    s = np.real(np.fft.ifft2(np.fft.fft2(Q) * 1j * k / (k * k + eps)))[p:-p, p:-p]; s -= G(s, big); b = G(I, .8) - G(I, big); return a * b / b.std() + (1 - a) * s / s.std()
def outline(mask, eps, least=30):
    """Outer edges and holes of a mask as polygons in pixels."""
    c, hi = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return [(cv2.approxPolyDP(q, eps, True)[:, 0].astype(float), bool(hi[0][i][3] >= 0)) for i, q in enumerate(c) if cv2.contourArea(q) > least]
# ----- letters: a few strokes each, as a die cutter would punch them -----
LET = dict(P='11 17,1 17,41 46 44 14,14', H='11 17,41 47,14 44', I='21 27', L='17 11 41', V='17 31 57', S='46 37 17 15 34 43 31 11', D='11 17 37 45 43 31 11', G='46 27 14 21 41 44 34', R='11 17 37 45 34 14,24 41', A='11 37 51,13 43', N='11 17 41 47', M='11 17 33 57 51', E='41 11 17 47,14 34', X='11 57,17 51', C='46 37 17 13 21 41', O='21 12 16 27 37 46 42 31 21', T='17 57,31 37', B='11 17 37 45 34 14,34 43 31 11', **{'1': '16 27 21', '2': '16 37 45 11 41', '3': '17 47 24 44 42 11', '4': '31 37 13 43', '5': '47 17 14 34 43 31 11', '6': '46 27 13 21 41 43 34 14', '7': '17 47 21', '8': '24 16 37 45 24 13 21 41 43 24', '9': '11 41 46 27 15 24 44', '0': '21 12 16 27 37 46 42 31 21', '.': '34 34', '+': '22 26,14 44'})
def glyph(ch): return [[(int(p[0]) / 5, int(p[1]) / 7) for p in s.split()] for s in LET.get(ch, '').replace('1 17,1 17', '1 17').split(',') if len(s) > 2]
def ring_text(d, t, c, r, size, a0, step, w, up=1):
    """Text along a circle; a0 = where it begins (0 = top), in degrees, clockwise."""
    for i, ch in enumerate(t):
        a = math.radians(a0 + i * step * up); R = np.array([[math.cos(a), math.sin(a)], [math.sin(a), -math.cos(a)]])
        for s in glyph(ch): P = [tuple(np.array(c) + R @ np.array([(x - .55) * size * .8 * up, r + (y - .57) * size * up])) for x, y in s]; d.line(P, fill=255, width=w, joint='curve'); [d.ellipse([x - w * .62, y - w * .62, x + w * .62, y + w * .62], fill=255) for x, y in (P[0], P[-1])]
# ----- the finds -----
def tile():
    a = load('tile'); warm = G(a[..., 0] - a[..., 2], 3); m = nd.binary_opening(warm > .028, iterations=4); l, k = nd.label(m); m = nd.binary_fill_holes(l == np.argmax(np.bincount(l.ravel())[1:]) + 1); c = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(np.float32)
    q = np.array([c[np.argmin(c @ w)] for w in ((1, 1), (-1, 1), (-1, -1), (1, -1))], np.float32); N = 896; col = cv2.warpPerspective(a, cv2.getPerspectiveTransform(q, np.array([[0, 0], [N, 0], [N, N], [0, N]], np.float32)), (N, N), flags=cv2.INTER_AREA)
    L = lum(col); col = col * (L.mean() / G(L, 140))[..., None] ** .6; L = lum(col); clay = sst(G(col[..., 0] - col[..., 2], 2), .11, .2); blue = sst(G(col[..., 2] - col[..., 0], 1.5), .0, .1); crack = np.clip(G(L, 6) - L, 0, .1) * (1 - blue) * (1 - clay)
    col = np.clip(col * (1 - 1.6 * crack[..., None] * np.array([.7, 1, 1.3])), 0, 1); h = -crack * 16 - G(clay, 2.5) * 5 + noise(N, N, 1.9, 3, 1, 9) * 1.3 + noise(N, N, .4, 4, 60, 300) * .10 * clay; save('find_tile', col * .96, h, .17 + .6 * clay + .06 * blue + .2 * np.clip(crack * 12, 0, 1), q=86); SH['tile'] = G(clay, 1)[::8, ::8]
def disc(a, warm, N=512, R=236):
    """A coin cut out of a photo: picture, relief and the distance from the middle to the edge in every direction."""
    w = G(a[..., 0] - a[..., 2], 3) > warm; m = nd.binary_fill_holes(nd.binary_opening(w | (np.abs(lum(a) - .77) > .13), iterations=3)); l, k = nd.label(m); m = l == np.argmax(np.bincount(l.ravel())[1:]) + 1; cy, cx = nd.center_of_mass(m); rad = math.sqrt(m.sum() / math.pi); s = rad / R; Y, X = np.mgrid[0:N, 0:N].astype(np.float32); f = lambda A, i=cv2.INTER_LINEAR: cv2.remap(A, (cx + (X - N / 2) * s).astype(np.float32), (cy + (Y - N / 2) * s).astype(np.float32), i, borderMode=cv2.BORDER_REPLICATE)
    c = f(cv2.GaussianBlur(a, (0, 0), max(.3, s * .42))); M = f(m.astype(np.float32)) > .5; e = [max([r for r in range(120, 256) if M[int(N / 2 + math.sin(t) * r) % N, int(N / 2 + math.cos(t) * r) % N]] or [R]) for t in np.arange(96) / 96 * math.tau]; e = nd.median_filter(np.array(e, float), 3, mode='wrap'); return c, e, M
def patch(A, xy, a, w, h, inv=None):
    """An upright piece (w x h pixels) of a picture around xy, turned a degrees, or put it back."""
    t = math.radians(a); c, s = math.cos(t), math.sin(t); F = np.float32([[c, -s, xy[0] - c * w / 2 + s * h / 2], [s, c, xy[1] - s * w / 2 - c * h / 2]])
    return cv2.warpAffine(A, F, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP) if inv is None else cv2.warpAffine(inv, F, A.shape[1::-1], flags=cv2.INTER_LINEAR)
def coins():
    A = np.full((1024, 1024, 3), .6, np.float32); H = np.zeros((1024, 1024), np.float32); R = np.full((1024, 1024), .45, np.float32); half = lambda a: (a[:, :int(a.shape[1] * .492)], a[:, int(a.shape[1] * .508):])
    def put(i, j, o, h, k): x, y = 512 * i, 512 * j; A[y:y + 512, x:x + 512] = o; H[y:y + 512, x:x + 512] = h * k; R[y:y + 512, x:x + 512] = np.clip(.60 - .30 * norm(lum(o)), .26, .7); return G(h * k, 7)[::4, ::4]
    for i, p in enumerate(half(load('lion'))):  # the coin in the photo is of 1663, the find of 1641
        c, e, M = disc(p, .02)
        if i: c = strike(strike(c, (256 + math.sin(math.radians(-13.2)) * 212, 256 - math.cos(math.radians(-13.2)) * 212), -13.2, '4'), (256 + math.sin(math.radians(-2.6)) * 212, 256 - math.cos(math.radians(-2.6)) * 212), -2.6, '1')
        o, h = silver(c, M, e, .70, 1.7); SH[f'lion{i}'] = e; SH[f'lionh{i}'] = put(i, 0, o, h, 1.0)
    T = [disc(p, .02, 512, 196) for p in half(load('real'))]; c, e, M = T[0]  # a Mexican coin of 1733 of the same kind; the find is of 1628, when there were no French lilies in the arms yet
    for xy, a, ch in (((143, 223), -84, '6'), ((157, 182), -66, '2'), ((181, 149), -50, '8')): c = strike(c, xy, a, ch, 40, 48, 19, (112, 150))
    m = Image.new('L', (512, 512)); d = ImageDraw.Draw(m); [d.ellipse([x - a, y - b, x + a, y + b], fill=255) for x, y, a, b in ((304, 244, 25, 27), (350, 244, 25, 26), (337, 287, 24, 30))]; q = np.asarray(m); f = cv2.inpaint((np.clip(c, 0, 1) * 255).astype(np.uint8), q, 9, cv2.INPAINT_TELEA).astype(np.float32) / 255 + (noise(512, 512, .7, 9, 20, 200) * .022)[..., None]; k = G(q.astype(np.float32) / 255, 2)[..., None]; c = c * (1 - k) + f * k
    c2, e2, M2 = T[1]; t = np.arange(96); s = min(range(96), key=lambda s: ((e - e2[(48 - t + s) % 96]) ** 2).sum()); rot = cv2.getRotationMatrix2D((256, 256), s * 3.75, 1); c2 = cv2.warpAffine(c2, rot, (512, 512), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); M2 = cv2.warpAffine(M2.astype(np.uint8), rot, (512, 512)) > 0; e2 = np.roll(e2, -s); print('cob: back turned', s * 3.75, 'misfit', np.abs(e - e2[(48 - t) % 96]).mean().round(1))
    for i, (c, e, M) in enumerate(((c, e, M), (c2, e2, M2))): E = nd.gaussian_filter1d(nd.percentile_filter(e, 70, 7, mode='wrap'), .8, mode='wrap'); o, h = silver(c, M, E, .72, 1.45); SH[f'real{i}'] = E; SH[f'realh{i}'] = put(i, 1, o, h, 1.1)
    save('find_coins', A, H, R, q=88)
def cutout(n, box, W, dark, name):
    a = load(n); H0, W0 = a.shape[:2]; x0, y0, x1, y1 = [int(v * s) for v, s in zip(box, (W0, H0, W0, H0))]; a = a[y0:y1, x0:x1]; H = int(round(W * a.shape[0] / a.shape[1])); s = a.shape[1] / W; m = dark(a); m = nd.binary_opening(m, iterations=max(1, int(s))); l, k = nd.label(m); z = np.bincount(l.ravel()); m = np.isin(l, [i for i in range(1, k + 1) if z[i] > 250 * s * s]); return cv2.resize(cv2.GaussianBlur(a, (0, 0), max(.3, s * .4)), (W, H), interpolation=cv2.INTER_AREA), cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
def bleed(c, m, n=26):
    """Let the colour at the edge run on outside the shape, so that no background shows at the rim."""
    i = nd.distance_transform_edt(m < .75, return_distances=False, return_indices=True); o = c[i[0], i[1]]; k = G((m > .75).astype(np.float32), .8)[..., None]; return c * k + o * (1 - k)
def badge():
    c, m = cutout('badge', (.21, .115, .74, .915), 512, lambda a: lum(a) < .40, 'badge'); L = lum(c); d = nd.distance_transform_edt(m > .5); h = np.minimum(d, 13) ** .6 * 2.2 + np.clip(sfs(L, (-.6, -.8), .35, 16), -2.6, 2.6) * 1.5; c = bleed(c, m); L = lum(c); c = np.clip(c * (.20 / np.clip(G(L, 40), .05, 1))[..., None] ** .5 * 1.75, 0, 1)
    save('find_badge', c, h * (m > .3), np.clip(.70 - .22 * norm(L), .4, .8), q=88); SH['badge'] = (outline(m > .5, 2.3), G(h * (m > .4), 1.6), m.shape)
def comb():
    c, m = cutout('comb', (.035, .355, .985, .685), 1024, lambda a: (G(a[..., 0] - a[..., 2], 1.5) > .055) | (lum(a) < .5), 'comb'); w = cv2.dilate(cv2.fillPoly(np.zeros(m.shape, np.uint8), [np.int32([(579, 71), (606, 94), (582, 117), (562, 96)])], 1), np.ones((7, 7))); c = cv2.inpaint((c * 255).astype(np.uint8), w, 7, cv2.INPAINT_TELEA).astype(np.float32) / 255  # the museum's paper number goes
    L = lum(c); c = bleed(c, m); h = np.clip(sfs(L, (-.5, -.85), .5, 14), -2.6, 2.6) * 1.15 * (m > .4); L = lum(c); save('find_comb', np.clip(c * (.58 / G(L, 40))[..., None] ** .35 * np.array([.96, .92, .84]), 0, 1), h, np.clip(.72 - .2 * norm(L), .4, .85), q=88); SH['comb'] = (outline(m > .5, 1.1), h, m.shape)
def prints():
    c, m = cutout('print', (.04, .10, .955, .90), 1024, lambda a: np.ones(a.shape[:2], bool), 'print'); L = lum(c); save('find_print', np.clip(c * np.array([.97, .93, .85]), 0, 1), noise(*L.shape, 1.5, 5, 2, 60) * 1.0 + noise(*L.shape, .3, 6, 80, 400) * .08, .92, q=82); SH['print'] = c.shape
PHI, K = math.radians(26), .45
def around(u): t = 2 * np.asarray(u) - 1; return math.pi * (K * t + (1 - K) * t ** 3)  # the front gets more of the picture than the back
def jug():
    a = load('jug'); s = a.shape[1] / 2400; cx, H, D, yc, yh, y0 = 1153, 2059, 15700, 4009, -1219, 2790; warm = cv2.GaussianBlur(a[..., 0] - a[..., 2], (0, 0), 3 * s); Ys = np.arange(0, H + 26, 4); R = []
    for y in Ys:
        row = warm[int((y0 - y) * s)]; xs = np.nonzero(row[int(300 * s):int(1150 * s)] > .085)[0]; run = [x for x in xs if (row[int(300 * s) + x:int(300 * s) + x + int(14 * s)] > .085).all()]; R.append(cx - 300 - (run[0] / s if run else np.nan))
    R = np.array(R); ok = ~np.isnan(R); R = np.interp(Ys, Ys[ok], R[ok]); R = nd.gaussian_filter1d(nd.median_filter(R, 7), 1.6); W, Hh = 1280, 1024; L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(Ys)))]); v = (np.arange(Hh) + .5) / Hh; l = (1 - v) * L[-1]; Y = np.interp(l, L, Ys)[:, None]; r = np.interp(l, L, R)[:, None]; th = around((np.arange(W) + .5) / W)[None]
    def take(t): X, z = r * np.sin(t), r * np.cos(t); return cv2.remap(cv2.GaussianBlur(a, (0, 0), .8), ((cx + D * X / (D - z)) * s).astype(np.float32), ((yh + D * (yc - Y) / (D - z)) * s).astype(np.float32), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
    front = take(np.clip(th - PHI, -1.2, 1.2) + 0 * r); q = front.mean(2, keepdims=True); front = np.where((front[..., 2:] > front[..., :1] - .015), q * np.array([1.04, 1.0, .92]), front).astype(np.float32); mir = lambda t, a0, a1: a0 + (a1 - a0) * (1 - np.abs((t / (a1 - a0)) % 2 - 1)); g = math.radians; low, up = take(mir(th + .3, g(-3), g(34)) + 0 * r), take(mir(th + .3, g(27), g(60)) + 0 * r); k = sst(Y / H, .56, .66)[..., None]
    even = lambda c: c * (lum(c)[:, :].mean() * 0 + np.interp(np.arange(Hh), np.arange(Hh), G(np.median(lum(low), 1)[:, None] * (1 - k[:, 0]) + np.median(lum(up), 1)[:, None] * k[:, 0], 12)[:, 0])[:, None] / (G(lum(c), 60) + .02))[..., None] ** .85
    fill = even(low) * (1 - k) + even(up) * k; row = G(np.median(fill, 1, keepdims=True).repeat(3, 1), 3)[:, 1:2]; fill = np.clip(fill * (row / (np.stack([G(fill[..., i], 24) for i in range(3)], 2) + .02)) ** .92 * (1 + .05 * noise(Hh, W, 1.8, 77, 1, 9))[..., None], 0, 1); m = (sst(th, g(-40), g(-33)) * (1 - sst(th, g(52), g(62))))[..., None]; col = even(front) * m + fill * (1 - m); Lm = lum(col); d = G(Lm, .9) - G(Lm, 11)
    e = lambda t0, y1, rt, ry: np.sqrt(((th - g(t0)) / g(rt)) ** 2 + ((Y / H - y1) / ry) ** 2); fc, md = e(-3, .765, 31, .135), e(0, .385, 24.5, .172); mf, mm = 1 - sst(fc, .86, 1.02), 1 - sst(md, .94, 1.03); q = d / d.std()
    h = mf * 5 + mm * 4 + np.clip(q, -2.6, 2.6) * (.13 + 1.15 * mf + 1.25 * mm) + (1 - sst(np.abs(md - .95), .0, .07)) * 2; save('find_jug', np.clip(col * 1.05, 0, 1), h, np.clip(.36 + .16 * (1 - norm(Lm)) + .3 * (1 - sst(Y / H, .10, .2)), .2, .8), q=86)
    SH['jug'] = (Ys / H, R / H, L / L[-1], G(mf * 5 + mm * 4 + np.clip(q, -2.6, 2.6) * (2.3 * mf + 1.4 * mm), 3.0), (W, Hh)); print('jug profile', [(round(float(y), 2), round(float(x), 3)) for y, x in zip(Ys[::40] / H, R[::40] / H)])
def bone():
    N = 512; f = noise(N, N, .9, 1, 2, 200); s = noise(N, N, 1.0, 2, 3, 220, (1, .09)); p = noise(N, N, .5, 3, 30, 160); st = noise(N, N, 1.9, 4, 1, 12); ln = np.exp(-(noise(N, N, 1.3, 8, 1, 60, (1, .12)) / .035) ** 2); pit = sst(p, 1.9, 3.0); L = .80 + .030 * f + .035 * s + .05 * st - .22 * pit - .13 * ln * sst(st, -.2, 1)
    save('find_bone', np.clip(L[..., None] * (1 + np.stack([0 * st, -.012 - .012 * st, -.05 - .035 * st], 2)), 0, 1), f * .30 + s * .26 - pit * 2.0 - ln * 1.4, np.clip(.72 - .10 * s * .5 + .15 * pit, .4, 1), wrap=True)
def silk():
    N = 1024; t = Image.new('L', (N, N)); d = ImageDraw.Draw(t); poly = lambda P, f: [d.polygon([(x + ox, y + oy) for x, y in P], fill=f) for ox in (-N, 0, N) for oy in (-N, 0, N) if max(x for x, _ in P) + ox > 0 and min(x for x, _ in P) + ox < N and max(y for _, y in P) + oy > 0 and min(y for _, y in P) + oy < N]
    def leaf(x, y, a, l, w, b=0, f=255, sharp=.75, vein=1):
        n = 16; p = np.array([x, y], float); q = a; c = []
        for i in range(n + 1): k = math.sin(math.pi * (i / n) ** sharp); c.append((p.copy(), q, w * max(0, k) ** .85)); p += np.array([math.cos(q), math.sin(q)]) * l / n; q += b / n
        s = lambda k, v=1: [tuple(o + np.array([-math.sin(g), math.cos(g)]) * z * k) for o, g, z in c][::v]; poly(s(1) + s(-1, -1), f)
        if vein and f and w > 9: poly(s(.10) + s(-.10, -1), 0); [poly([tuple(c[i][0]), tuple(c[min(n, i + 3)][0] + np.array([-math.sin(c[i][1]), math.cos(c[i][1])]) * v * c[min(n, i + 3)][2] * .8), tuple(c[i][0] + np.array([math.cos(c[i][1]), math.sin(c[i][1])]) * 4)], 0) for i in range(3, n - 3, 3) for v in (1, -1)]
        return [o for o, _, _ in c], q
    def pink(x, y, a, s):  # carnation from the side
        for ring, (n, l, sp) in enumerate(((9, 118, 2.2), (6, 82, 1.5))):
            for i in range(n):
                g = a + (i - (n - 1) / 2) * sp / (n - 1); w = 17 - ring * 2; P = [(0, 0), (.45, -.55), (.92, -1), (1.0, -.62), (.95, -.35), (1.05, 0), (.95, .35), (1.0, .62), (.92, 1), (.45, .55)]; Q = lambda k: [(x + s * (math.cos(g) * u * l * k - math.sin(g) * v * w * k), y + s * (math.sin(g) * u * l * k + math.cos(g) * v * w * k)) for u, v in P]; poly(Q(1.07), 0); poly(Q(1), 255); poly([(x + s * math.cos(g + v * .02) * l * k, y + s * math.sin(g + v * .02) * l * k) for k, v in ((.35, 0), (.8, 1), (.8, -1))], 0)
        for v in (-1, 0, 1): leaf(x - math.cos(a) * 46 * s, y - math.sin(a) * 46 * s, a + v * .34, 74 * s, 13 * s, 0, 255, .9, 0)
    def tulip(x, y, a, s): [(leaf(x, y, a + v * .52, 128 * s, 25 * s, -v * .9, 0, .8, 0), leaf(x, y, a + v * .52, 122 * s, 21 * s, -v * .9, 255, .8, 0), leaf(x, y, a + v * .5, 80 * s, 4 * s, -v * .8, 0, .8, 0)) for v in (-1, 1)]; leaf(x, y, a, 130 * s, 24 * s, 0, 0, .8, 0); leaf(x, y, a, 124 * s, 19 * s, 0, 255, .8, 0); leaf(x, y, a, 84 * s, 4 * s, 0, 0, .8, 0)
    def rose(x, y, s): [leaf(x + math.cos(i / 6 * math.tau) * 7 * s, y + math.sin(i / 6 * math.tau) * 7 * s, i / 6 * math.tau, 34 * s, 13 * s, 0, 255, .62, 0) for i in range(6)]; poly([(x + math.cos(i / 9 * math.tau) * 7 * s, y + math.sin(i / 9 * math.tau) * 7 * s) for i in range(9)], 0)
    def sprig(x, y, s, m, head):
        c, q = leaf(x, y + 215 * s, -math.pi / 2 + m * .55, 330 * s, 6 * s, -m * 1.25, 255, .3, 0); e, g = c[-1], q; head(e[0], e[1], g, 1.0 * s)
        for i, v, l, w, b in ((2, 1, 150, 24, 1.5), (4, -1, 170, 26, -1.6), (7, 1, 150, 23, 1.7), (10, -1, 120, 18, -1.5), (12, 1, 84, 14, 1.3)): leaf(*c[i], -math.pi / 2 + m * (.5 - i * .075) + v * .85, l * s, w * s, b)
        for i, v, l in ((5, 1, 150), (8, -1, 140)): z, _ = leaf(*c[i], -math.pi / 2 + v * 1.15, l * s, 4 * s, -v * 1.2, 255, .4, 0); rose(*z[-1], 1.15 * s)
        leaf(*c[0], math.pi / 2 - m * .2, 60 * s, 5 * s, m * 1.6, 255, .5, 0)
    sprig(256, 262, 1.12, 1, pink); sprig(768, 262 + 512, 1.12, -1, pink); sprig(768, 250, .94, -1, tulip); sprig(256, 250 + 512, .94, 1, tulip); [rose(x, y, 1.0) for x, y in ((512, 60), (0, 512 + 60), (512, 560), (0, 30))]
    p = G(np.asarray(t, np.float32) / 255, 1.3, True); Y, X = np.mgrid[0:N, 0:N]; rib = np.sin(X * math.tau / 5.12) * .5; tw = np.sin((X + Y) * math.tau / 8) * .5; slub = noise(N, N, .8, 5, 6, 400, (.05, 1)); st = noise(N, N, 1.8, 6, 1, 10); L = .66 + .16 * p + .018 * slub + .03 * st + .012 * (rib * p + tw * (1 - p)); r = .62 - .30 * p + .04 * slub; col = np.clip(L, 0, 1)[..., None] * np.array([1, .985, .95]); k = lambda z: cv2.resize(z.astype(np.float32), (768, 768), interpolation=cv2.INTER_AREA); save('find_silk', k(col), k(G(p, 1.6, True) * 1.5 + slub * .16 + (rib * p + tw * (1 - p)) * .5), np.clip(k(r), .2, .95), wrap=True, q=80)
def astro():
    N = 768; S = 2; t = Image.new('L', (N * S, N * S)); d = ImageDraw.Draw(t); c = N * S / 2; u = N * S / 2 * .97; tick = lambda a, r0, r1, w: d.line([(c + math.sin(a) * r0 * u, c - math.cos(a) * r0 * u), (c + math.sin(a) * r1 * u, c - math.cos(a) * r1 * u)], fill=255, width=w)
    for r, w in ((.975, 5), (.90, 4), (.865, 3), (.755, 4), (.735, 3)): d.ellipse([c - r * u, c - r * u, c + r * u, c + r * u], outline=255, width=w)
    for i in range(-90, 91): a = math.radians(i); tick(a, .90, .865 if i % 5 else .835, 3); (i % 10 == 0) and tick(a, .90, .755, 4)
    for i in range(-80, 81, 10):  # height of the sun above the horizon: 90 at the top would be the zenith, here the common way of counting from the horizon
        n = str(90 - abs(i)); [ring_text(d, ch, (c, c), .795 * u, 62, i + (j - (len(n) - 1) / 2) * 4.0 + (3.4 if i <= 0 else -3.4) * 0 + 5 * 0, 0, 6) for j, ch in enumerate(n)] if i else None
    e = cv2.resize(np.asarray(t, np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA); n1, n2, n3 = noise(N, N, 1.6, 11, 1, 60), noise(N, N, .8, 12, 10, 300), noise(N, N, 1.9, 13, 1, 14); pit = sst(noise(N, N, .7, 14, 20, 180), 1.6, 2.7); grn = sst(n3 + .4 * n1, .9, 2.0); wear = sst(n1, -1.2, 1)
    e = e * (.45 + .55 * wear); L = .60 + .055 * n1 + .035 * n2 - .28 * pit; col = L[..., None] * np.array([1.0, .80, .47]); dk = np.clip(e * .72 + .22 * sst(-n3, .3, 1.6), 0, 1)[..., None]; col = col * (1 - dk) + np.array([.16, .11, .06]) * dk; col = col * (1 - grn[..., None] * .55) + np.array([.34, .43, .34]) * L[..., None] * 1.4 * grn[..., None] * .55
    save('find_astro', np.clip(col, 0, 1), n1 * .5 + G(n2, .6) * .40 - pit * 2.2 - e * 2.8, np.clip(.42 + .12 * -n1 + .3 * pit + .3 * grn + .2 * e, .25, .95), q=84)
def feather():
    N = 512; Y, X = np.mgrid[0:N, 0:N] / N; x = X * 2; f = x < 1; a = np.abs(x - .5) * 2; rach = np.exp(-(a / .05) ** 2); wob = noise(N, N, 1.8, 3, 1, 6); barb = np.sin((Y * 40 + a * 6.5 + wob * .15) * math.tau) * .5 + .3 * np.sin((Y * 97 + a * 16) * math.tau + 3 * noise(N, N, 1.4, 2, 2, 30)); split = np.exp(-(((Y * 5.3 + a * .85 + wob * .05) % 1 - .5) / .02) ** 2) * sst(a, .35, .9)
    h1 = rach * 6 + barb * .6 * (1 - rach) - a ** 2 * 6 - split * 3.5; q = (x - 1) * 6; r = Y * 11; z = np.full((N, N), -2.)
    for k in (0, 1):  # rows of small feathers; the tips of one row lie over the roots of the next
        ro = np.floor(r) - k; fr = r - ro; dx = (q - (np.round(q - (ro % 2) * .5) + (ro % 2) * .5)) * 2; n = np.sin(np.round(q - (ro % 2) * .5) * 12.9 + ro * 4.1) * .06; on = (fr < 1.62 + n - .85 * np.abs(dx) ** 2.4) & (np.abs(dx) <= 1.0); z = np.where(on | (k == 0), fr * 3.6 - np.abs(dx) ** 2 * 2.4 + np.exp(-(dx / .09) ** 2) * 1.0 + np.sin((fr * 4.6 + np.abs(dx) * 1.9) * math.tau) * .30, z)
    h = G(np.where(f, h1, z).astype(np.float32), .7); dk = norm(h - G(h, 8), 3); L = .52 + .38 * dk; save('find_gild', L[..., None] * np.array([1, .97, .90]), h * 1.0, np.clip(.58 - .30 * dk, .2, .8), wrap=True, q=84)
def strike(c, xy, a, ch, w=46, h=60, pen=22, size=(150, 176)):
    """Give a coin another figure: fill up the old one and punch the new one."""
    b = patch(c, xy, a, w, h); fill = cv2.inpaint((np.clip(b, 0, 1) * 255).astype(np.uint8), np.pad(np.ones((h - 14, w - 10), np.uint8), ((7, 7), (5, 5))), 7, cv2.INPAINT_TELEA).astype(np.float32) / 255; g = noise(h, w, .8, 7 + ord(ch), 2, 30)[..., None] * .016
    t = Image.new('L', (w * 4, h * 4)); d = ImageDraw.Draw(t); [d.line([((x - .45) * size[0] + w * 2, (.57 - y) * size[1] + h * 2) for x, y in s], fill=255, width=pen, joint='curve') for s in glyph(ch)]; m = G(np.asarray(t.resize((w, h), Image.LANCZOS), np.float32) / 255, .8); sh = np.clip(np.roll(m, (2, 2), (0, 1)) - m, 0, 1); lt = np.clip(np.roll(m, (-1, -1), (0, 1)) - m, 0, 1); n = (fill + g) * (1 + .16 * m - .42 * sh + .12 * lt)[..., None]
    k = G(np.pad(np.ones((h - 14, w - 10), np.float32), ((7, 7), (5, 5))), 2.2); return c * (1 - patch(c, xy, a, w, h, k))[..., None] + patch(c, xy, a, w, h, (n * k[..., None]).astype(np.float32))
def silver(c, M, e, tone, deep):
    """Even out the light of the photo: worn high parts shine, toning stays in the depths. Behind the edge and in cracks no background."""
    N = len(c); Y, X = np.mgrid[0:N, 0:N] - N / 2; inside = np.hypot(X, Y) < np.interp(np.arctan2(Y, X) % math.tau, np.arange(97) / 96 * math.tau, np.append(e, e[0])); c = bleed(c, M.astype(np.float32)); L = lum(c); d = L / (G(L, 24) + .02) - 1; B = G(L, 60); B = B / B[M].mean(); g = G(c / np.maximum(L, .05)[..., None], 4); g = 1 + (g / g.mean(2, keepdims=True) - 1) * .8
    o = np.clip(tone * B ** .4 * (1 + deep * d), .07, 1)[..., None] * g; edge = nd.binary_erosion(inside, iterations=6); o[edge & ~M] = .09; h = np.clip(sfs(L, (-.7, -.7), .5, 20), -2.6, 2.6); h[edge & ~M] = -4; return np.clip(o, 0, 1), np.where(inside, h, 0)
SH = {}
if __name__ == '__main__':
    WORK, OUT = sys.argv[1:3]; want = sys.argv[3:]; f = f'{WORK}/shapes.pkl'; SH.update(pickle.load(open(f, 'rb')) if os.path.exists(f) else {})
    for g in (tile, coins, badge, comb, prints, jug, bone, silk, astro, feather):
        if not want or g.__name__ in want: g()
    pickle.dump(SH, open(f, 'wb'))

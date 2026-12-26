"""Pictures for the archaeological finds: museum photos in the public domain and drawn patterns become colour, relief and gloss.
Usage: python finds_tex.py <work folder> ../assets/tex     Photos that are not in the work folder yet are fetched from the museums.
Outlines, profiles and heights that finds.py needs go to <work folder>/shapes.pkl."""
import sys, os, math, pickle, urllib.request, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd
MICRIO, MET = 'https://iiif.micr.io/%s/full/2400,/0/default.jpg', 'https://images.metmuseum.org/CRDImages/%s'
SRC = {}
im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
lum = lambda c: c @ np.array([.3, .59, .11], np.float32)
def G(a, s, wrap=False): return nd.gaussian_filter(a, s if a.ndim == 2 else (s, s, 0), mode='wrap' if wrap else 'nearest')
def norm(h, p=2): a, b = np.percentile(h, p), np.percentile(h, 100 - p); return np.clip((h - a) / (b - a + 1e-9), 0, 1)
def sst(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load(n):
    f = f'{WORK}/{n}.jpg'
    if not os.path.exists(f): urllib.request.urlretrieve(SRC[n], f)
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
    q = np.array([c[np.argmin(c @ w)] for w in ((1, 1), (-1, 1), (-1, -1), (1, -1))], np.float32); print('tile corners', q.round()); N = 896; col = cv2.warpPerspective(a, cv2.getPerspectiveTransform(q, np.array([[0, 0], [N, 0], [N, N], [0, N]], np.float32)), (N, N), flags=cv2.INTER_AREA)
    L = lum(col); col = col * (L.mean() / G(L, 140))[..., None] ** .6; L = lum(col); clay = sst(G(col[..., 0] - col[..., 2], 2), .11, .2); blue = sst(G(col[..., 2] - col[..., 0], 1.5), .0, .1); crack = np.clip(G(L, 6) - L, 0, .1) * (1 - blue) * (1 - clay)
    h = -crack * 22 - G(clay, 2.5) * 5 + noise(N, N, 1.6, 3, 2, 40) * 1.2 + noise(N, N, .4, 4, 60, 300) * .06 * (1 + 6 * clay); save('find_tile', col, h, .16 + .6 * clay + .06 * blue + .2 * np.clip(crack * 12, 0, 1), q=86); SH['tile'] = G(clay, 1)[::8, ::8]
def disc(a, warm, N=512, R=236):
    """A coin cut out of a photo: picture, relief and the distance from the middle to the edge in every direction."""
    w = G(a[..., 0] - a[..., 2], 3) > warm; m = nd.binary_fill_holes(nd.binary_opening(w | (np.abs(lum(a) - .77) > .13), iterations=3)); l, k = nd.label(m); m = l == np.argmax(np.bincount(l.ravel())[1:]) + 1; cy, cx = nd.center_of_mass(m); rad = math.sqrt(m.sum() / math.pi); s = rad / R; Y, X = np.mgrid[0:N, 0:N].astype(np.float32); f = lambda A, i=cv2.INTER_LINEAR: cv2.remap(A, (cx + (X - N / 2) * s).astype(np.float32), (cy + (Y - N / 2) * s).astype(np.float32), i, borderMode=cv2.BORDER_REPLICATE)
    c = f(cv2.GaussianBlur(a, (0, 0), max(.3, s * .42))); M = f(m.astype(np.float32)) > .5; e = [max([r for r in range(120, 256) if M[int(N / 2 + math.sin(t) * r) % N, int(N / 2 + math.cos(t) * r) % N]] or [R]) for t in np.arange(96) / 96 * math.tau]; e = nd.median_filter(np.array(e, float), 3, mode='wrap'); return c, e, M
def patch(A, c, r, a, w, h, inv=None):
    """An upright piece (w x h pixels) of a ring at angle a (degrees, 0 = top) and distance r, or put it back."""
    t = math.radians(a); M = np.array([[math.cos(t), -math.sin(t), c + math.sin(t) * r], [math.sin(t), math.cos(t), c - math.cos(t) * r]]); F = np.float32([[M[0, 0], M[0, 1], M[0, 2] - M[0, 0] * w / 2 - M[0, 1] * h / 2], [M[1, 0], M[1, 1], M[1, 2] - M[1, 0] * w / 2 - M[1, 1] * h / 2]])
    if inv is None: return cv2.warpAffine(A, F, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    return cv2.warpAffine(inv, F, A.shape[1::-1], flags=cv2.INTER_LINEAR)
def coins():
    A = np.full((1024, 1024, 3), .45, np.float32); H = np.zeros((1024, 1024), np.float32); R = np.full((1024, 1024), .45, np.float32); a = load('lion'); w = a.shape[1]; h0 = a.shape[0]; S = w / 3000; halves = [a[:, :int(w * .492)], a[:, int(w * .508):]]
    for i, p in enumerate(halves):
        c, e, M = disc(p, .02)
        if i:  # the coin in the photo is of 1663, the find of 1641: another 4 and 1
            P = lambda ang, W=46, Hh=60: patch(c, 256, 212, ang, W, Hh)
            for ang, ch in ((-13.2, '4'), (-2.6, '1')):
                b = P(ang); fill = cv2.inpaint((b * 255).astype(np.uint8), (np.pad(np.ones((44, 34), np.uint8), ((8, 8), (6, 6)))), 7, cv2.INPAINT_TELEA).astype(np.float32) / 255; g = noise(60, 46, 1, 7, 2, 30)[..., None] * .012
                t = Image.new('L', (46 * 4, 60 * 4)); d = ImageDraw.Draw(t); [d.line([(28 + x * 150, 206 - y * 176) for x, y in s], fill=255, width=22, joint='curve') for s in glyph(ch)]; m = G(np.asarray(t.resize((46, 60), Image.LANCZOS), np.float32) / 255, .7); sh = np.clip(np.roll(m, (2, 2), (0, 1)) - m, 0, 1); lt = np.clip(np.roll(m, (-1, -1), (0, 1)) - m, 0, 1); n = (fill + g) * (1 + .20 * m - .30 * sh + .14 * lt)[..., None]
                k = np.ones((60, 46), np.float32); k = G(np.pad(k[8:-8, 6:-6], ((8, 8), (6, 6))), 2.5); c = c * (1 - patch(c, 256, 212, ang, 46, 60, k))[..., None] + patch(c, 256, 212, ang, 46, 60, (n * k[..., None]).astype(np.float32))
        L = lum(c); h = sfs(L, (-.7, -.7), .55, 20); h = np.clip(h, -2.6, 2.6) * 1.25; g = c / np.maximum(L, .05)[..., None]; c = np.clip(c * (.40 / G(L, 60))[..., None] ** .7, 0, 1); L = lum(c); c = np.clip((c - L[..., None]) * .8 + (L ** 1.0)[..., None] * 1.42, 0, 1)
        x = 512 * i; A[:512, x:x + 512] = c; H[:512, x:x + 512] = np.where(M, h, 0); R[:512, x:x + 512] = np.clip(.62 - .25 * norm(L), .3, .7); SH[f'lion{i}'] = e; SH[f'lionh{i}'] = G(np.where(M, h, 0), 7)[::4, ::4]
    # piece of eight: drawn, because there was no free photo
    N = 1024; Y, X = np.mgrid[0:N, 0:N] - N / 2; r = np.hypot(X, Y) / 472; ph = np.arctan2(Y, X)
    for i in (0, 1):
        t = Image.new('L', (N, N)); d = ImageDraw.Draw(t); c = (N / 2, N / 2); ln = lambda P, w: d.line([(N / 2 + x, N / 2 + y) for x, y in P], fill=255, width=w, joint='curve')
        def castle(x, y, s): [d.polygon([(N / 2 + x + s * q[0], N / 2 + y + s * q[1]) for q in P], fill=230) for P in ([(-1, 1), (-1, .1), (1, .1), (1, 1)], [(-1.05, .1), (-1.05, -.55), (-.5, -.55), (-.5, .1)], [(1.05, .1), (1.05, -.55), (.5, -.55), (.5, .1)], [(-.3, .1), (-.3, -1.05), (.3, -1.05), (.3, .1)])]; d.rectangle([N / 2 + x - s * .22, N / 2 + y + s * .45, N / 2 + x + s * .22, N / 2 + y + s], fill=60)
        def lion(x, y, s):
            q = lambda P, w: d.line([(N / 2 + x + s * a, N / 2 + y + s * b) for a, b in P], fill=235, width=max(3, int(w * s)), joint='curve')
            q([(.05, .5), (-.05, .0), (-.25, -.45)], .5); q([(-.3, -.6), (-.35, -.75)], .52); q([(-.2, -.3), (-.75, -.5), (-.95, -.3)], .2); q([(-.1, -.1), (-.7, .05), (-.9, .25)], .2); q([(.05, .45), (-.4, .65), (-.45, 1.0), (-.7, 1.0)], .22); q([(.1, .5), (.55, .7), (.45, 1.0), (.2, 1.02)], .22); q([(.2, .45), (.7, .35), (.62, -.1), (.85, -.4), (.6, -.75)], .14)
        if i == 0:
            sh = [(-190, -170), (190, -170), (190, 90), (150, 190), (0, 262), (-150, 190), (-190, 90)]; ln(sh + sh[:1], 13); ln([(0, -170), (0, 250)], 9); ln([(-190, 20), (190, 20)], 9); castle(-140, -118, 34); lion(-52, -118, 34); lion(-140, -30, 34); castle(-52, -30, 34); [ln([(x, -150), (x, 4)], 9) for x in (40, 75, 110, 145, 175)]
            [ln([(-170, y), (-20, y)], 12) for y in (55, 95, 135, 172)]; [d.ellipse([N / 2 + x - 9, N / 2 + y - 9, N / 2 + x + 9, N / 2 + y + 9], fill=230) for x, y in ((40, 60), (80, 60), (60, 95), (100, 95), (40, 130), (80, 130))]; lion(120, 135, 40); ln([(-150, -192), (-170, -250), (-105, -225), (-85, -290), (-40, -240), (0, -316), (40, -240), (85, -290), (105, -225), (170, -250), (150, -192), (-150, -192)], 14); ln([(-150, -178), (150, -178)], 10)
            [d.line([(N / 2 + 236 + x * 62, N / 2 + 30 - y * 74) for x, y in s], fill=255, width=13) for s in glyph('8')]; [d.line([(N / 2 - 296 + x * 60, N / 2 - 40 - y * 70) for x, y in s], fill=255, width=12) for s in glyph('P')]; tx = 'PHILIPPVS.IIII.D.G.'
        else:
            for a in range(4): q = a * math.pi / 2; ln([(math.cos(q) * 20, math.sin(q) * 20), (math.cos(q) * 250, math.sin(q) * 250)], 30); ln([(math.cos(q) * 250 - math.sin(q) * 62, math.sin(q) * 250 + math.cos(q) * 62), (math.cos(q) * 250 + math.sin(q) * 62, math.sin(q) * 250 - math.cos(q) * 62)], 24)
            castle(-122, -122, 74); lion(126, -122, 82); lion(-120, 126, 82); castle(124, 124, 74); L8 = [(math.cos(q) * (302 + 26 * abs(math.sin(q * 4))), math.sin(q) * (302 + 26 * abs(math.sin(q * 4)))) for q in np.linspace(0, math.tau, 240)]; ln(L8, 9); tx = 'HISPANIARVM.REX.1628.'
        ring_text(d, tx, c, 396, 92, 10 if i == 0 else -8, 348 / len(tx), 15); [d.ellipse([N / 2 + math.cos(q) * 460 - 9, N / 2 + math.sin(q) * 460 - 9, N / 2 + math.cos(q) * 460 + 9, N / 2 + math.sin(q) * 460 + 9], fill=190) for q in np.arange(90) / 90 * math.tau]; [ln([(math.cos(q) * 340, math.sin(q) * 340), (math.cos(q + .03) * 340, math.sin(q + .03) * 340)], 8) for q in np.arange(100) / 100 * math.tau]
        t = np.roll(np.asarray(t, np.float32) / 255, ((-26, 34), (22, -30))[i], (0, 1)); n1, n2 = noise(N, N, 1.7, 21 + i, 1, 40), noise(N, N, 1.1, 31 + i, 3, 200); warp = np.stack([noise(N, N, 1.8, 41 + i, 2, 30), noise(N, N, 1.8, 51 + i, 2, 30)]) * 5; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); t = cv2.remap(t.astype(np.float32), xx + warp[0].astype(np.float32), yy + warp[1].astype(np.float32), cv2.INTER_LINEAR)
        flat = np.clip(sst(n1, -.9 + .3 * i, .5) * sst(np.hypot(X - 300 * (1 - 2 * i), Y + 220), 60, 330) + .10, 0, 1); h = (G(t, 3.0) * .7 + G(t, 7) * .5) * flat * 8 + n1 * 1.3 + n2 * .5 - 3 * sst(noise(N, N, 1.0, 61 + i, 8, 90), 1.7, 2.6); hh = cv2.resize(h.astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA) / 1.7; q = norm(hh - G(hh, 14)); dir_ = np.gradient(hh, axis=0) + np.gradient(hh, axis=1)
        L = .30 + .26 * q + .045 * cv2.resize(n2, (512, 512)) + .05 * cv2.resize(n1, (512, 512)) + .07 * np.clip(dir_, -1.5, 1.5); col = np.clip(L, .06, .9)[..., None] * np.array([1.05, 1.0, .93]) * 1.3; x = 512 * i; A[512:, x:x + 512] = col; H[512:, x:x + 512] = hh; R[512:, x:x + 512] = np.clip(.66 - .28 * q, .3, .75); SH[f'realh{i}'] = G(hh, 7)[::4, ::4]
    save('find_coins', A, H, R, q=88); SH['px'] = 472
def cutout(n, box, W, dark, name):
    a = load(n); H0, W0 = a.shape[:2]; x0, y0, x1, y1 = [int(v * s) for v, s in zip(box, (W0, H0, W0, H0))]; a = a[y0:y1, x0:x1]; H = int(round(W * a.shape[0] / a.shape[1])); s = a.shape[1] / W; m = dark(a); m = nd.binary_opening(m, iterations=max(1, int(s))); l, k = nd.label(m); z = np.bincount(l.ravel()); m = np.isin(l, [i for i in range(1, k + 1) if z[i] > 250 * s * s]); return cv2.resize(cv2.GaussianBlur(a, (0, 0), max(.3, s * .4)), (W, H), interpolation=cv2.INTER_AREA), cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
def bleed(c, m, n=26):
    """Let the colour at the edge run on outside the shape, so that no background shows at the rim."""
    i = nd.distance_transform_edt(m < .75, return_distances=False, return_indices=True); o = c[i[0], i[1]]; k = G((m > .75).astype(np.float32), .8)[..., None]; return c * k + o * (1 - k)
def badge():
    c, m = cutout('badge', (.21, .115, .74, .915), 512, lambda a: lum(a) < .40, 'badge'); L = lum(c); d = nd.distance_transform_edt(m > .5); h = np.minimum(d, 13) ** .6 * 2.2 + np.clip(sfs(L, (-.6, -.8), .35, 16), -2.6, 2.6) * 1.9; c = bleed(c, m); L = lum(c); c = np.clip(c * (.20 / np.clip(G(L, 40), .05, 1))[..., None] ** .5 * 1.75, 0, 1)
    save('find_badge', c, h * (m > .3), np.clip(.70 - .22 * norm(L), .4, .8), q=88); SH['badge'] = (outline(m > .5, .9), G(h * (m > .4), 1.6), m.shape)
def comb():
    c, m = cutout('comb', (.035, .355, .985, .685), 1024, lambda a: (G(a[..., 0] - a[..., 2], 1.5) > .055) | (lum(a) < .5), 'comb'); L = lum(c); c = bleed(c, m); h = np.clip(sfs(L, (-.5, -.85), .5, 14), -2.6, 2.6) * 1.7 * (m > .4); c2 = c; H = c.shape[0]; print('comb', c.shape)
    save('find_comb', np.clip(c * 1.06, 0, 1), h, np.clip(.72 - .2 * norm(lum(c)), .4, .85), q=88); SH['comb'] = (outline(m > .5, .8), h, m.shape)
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
    front = take(np.clip(th - PHI, -1.2, 1.2) + 0 * r); mir = lambda t, a0, a1: a0 + (a1 - a0) * (1 - np.abs((t / (a1 - a0)) % 2 - 1)); g = math.radians; low, up = take(mir(th + .3, g(-3), g(34)) + 0 * r), take(mir(th + .3, g(27), g(60)) + 0 * r); k = sst(Y / H, .56, .66)[..., None]
    even = lambda c: c * (lum(c)[:, :].mean() * 0 + np.interp(np.arange(Hh), np.arange(Hh), G(np.median(lum(low), 1)[:, None] * (1 - k[:, 0]) + np.median(lum(up), 1)[:, None] * k[:, 0], 12)[:, 0])[:, None] / (G(lum(c), 60) + .02))[..., None] ** .85
    fill = even(low) * (1 - k) + even(up) * k; m = (sst(th, g(-40), g(-33)) * (1 - sst(th, g(52), g(62))))[..., None]; col = even(front) * m + fill * (1 - m); Lm = lum(col); d = G(Lm, .9) - G(Lm, 11)
    e = lambda t0, y1, rt, ry: np.sqrt(((th - g(t0)) / g(rt)) ** 2 + ((Y / H - y1) / ry) ** 2); fc, md = e(-3, .765, 31, .135), e(0, .385, 24.5, .172); mf, mm = 1 - sst(fc, .86, 1.02), 1 - sst(md, .94, 1.03); q = d / d.std()
    h = mf * 5 + mm * 4 + np.clip(q, -2.6, 2.6) * (.35 + 2.3 * mf + 1.7 * mm) + (1 - sst(np.abs(md - .95), .0, .07)) * 2; save('find_jug', np.clip(col * 1.05, 0, 1), h, np.clip(.36 + .16 * (1 - norm(Lm)) + .3 * (1 - sst(Y / H, .10, .2)), .2, .8), q=86)
    SH['jug'] = (Ys / H, R / H, L / L[-1], G(mf * 5 + mm * 4 + np.clip(q, -2.6, 2.6) * (2.3 * mf + 1.4 * mm), 3.0), (W, Hh)); print('jug profile', [(round(float(y), 2), round(float(x), 3)) for y, x in zip(Ys[::40] / H, R[::40] / H)])
def bone():
    N = 512; f = noise(N, N, .9, 1, 2, 200); s = noise(N, N, 1.0, 2, 3, 220, (1, .09)); p = noise(N, N, .5, 3, 30, 160); st = noise(N, N, 1.9, 4, 1, 12); ln = np.exp(-(noise(N, N, 1.3, 8, 1, 60, (1, .12)) / .035) ** 2); pit = sst(p, 1.9, 3.0); L = .80 + .030 * f + .035 * s + .05 * st - .22 * pit - .13 * ln * sst(st, -.2, 1)
    save('find_bone', np.clip(L[..., None] * (1 + np.stack([.02 * st, 0 * st, -.05 * st], 2)), 0, 1), f * .35 + s * .30 - pit * 2.2 - ln * 1.4, np.clip(.72 - .10 * s * .5 + .15 * pit, .4, 1), wrap=True)
def silk():
    N = 1024; t = Image.new('L', (N, N)); d = ImageDraw.Draw(t)
    def leaf(x, y, a, l, w, b=0, f=255):
        n = 14; c = []; p = np.array([x, y], float); q = a
        for i in range(n + 1): c.append((p.copy(), q, w * math.sin(math.pi * (i / n) ** .72) ** .9)); p += np.array([math.cos(q), math.sin(q)]) * l / n; q += b / n
        P = [tuple(o + np.array([-math.sin(g), math.cos(g)]) * v) for o, g, v in c] + [tuple(o - np.array([-math.sin(g), math.cos(g)]) * v) for o, g, v in c[::-1]]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): d.polygon([(X + ox, Y + oy) for X, Y in P], fill=f)
        return [o for o, _, _ in c]
    def flower(x, y, s, n=7, inner=0):
        for i in range(n): a = -math.pi / 2 + (i - (n - 1) / 2) * 2.5 / n; leaf(x, y, a, 150 * s, 25 * s, .0); leaf(x + math.cos(a) * 40 * s, y + math.sin(a) * 40 * s, a, 86 * s, 7 * s, 0, inner)
        leaf(x, y + 34 * s, -math.pi / 2, 70 * s, 34 * s); leaf(x, y + 22 * s, -math.pi / 2, 44 * s, 15 * s, 0, inner)
        for q in (1, -1): leaf(x, y + 20 * s, math.pi / 2 - q * 1.9, 120 * s, 13 * s, q * 1.6)
    for ox, oy, k in ((N / 2, 330, 1.25), (0, 330 + N / 2, 1.0)):
        flower(ox, oy, k)
        for q in (1, -1):
            stem = leaf(ox, oy + 40 * k, math.pi / 2 - q * .5, 420 * k, 6, q * .95)
            for j, (l, w, b) in enumerate(((150, 25, 1.5), (170, 27, -1.4), (130, 21, 1.6))): o = stem[4 + j * 3]; leaf(o[0], o[1], math.pi / 2 - q * (.1 + (1.5 if j % 2 else -1.1)), l * k, w * k, q * b); leaf(o[0], o[1], math.pi / 2 - q * (.1 + (1.5 if j % 2 else -1.1)), l * k * .8, 4 * k, q * b, 0)
            e = stem[-1]
            for i in range(6): leaf(e[0], e[1], i / 6 * math.tau, 46 * k, 15 * k)
            leaf(e[0] - 9, e[1], 0, 18, 9, 0, 0)
    p = G(np.asarray(t, np.float32) / 255, 1.2, True); Y, X = np.mgrid[0:N, 0:N]; w1 = np.sin((X + Y * .0) * math.pi * .5) * .5; w2 = np.sin(Y * math.pi * .5) * .5; slub = noise(N, N, .8, 5, 6, 400, (.05, 1)); st = noise(N, N, 1.8, 6, 1, 10); thr = w1 * (1 - p) + w2 * p
    L = .80 - .10 * p + .018 * slub + .035 * st + .03 * thr; r = .40 + .30 * p + .04 * slub; col = np.clip(L, 0, 1)[..., None] * np.array([1, .985, .95]); k = lambda z: cv2.resize(z.astype(np.float32), (768, 768), interpolation=cv2.INTER_AREA); save('find_silk', k(col), k(G(p, 1.5, True) * 1.6 + slub * .18 + thr * .3), np.clip(k(r), .2, .95), wrap=True, q=80)
def astro():
    N = 896; S = 2; t = Image.new('L', (N * S, N * S)); d = ImageDraw.Draw(t); c = N * S / 2; u = N * S / 2 * .97; tick = lambda a, r0, r1, w: d.line([(c + math.sin(a) * r0 * u, c - math.cos(a) * r0 * u), (c + math.sin(a) * r1 * u, c - math.cos(a) * r1 * u)], fill=255, width=w)
    for r, w in ((.975, 5), (.90, 4), (.865, 3), (.755, 4), (.735, 3)): d.ellipse([c - r * u, c - r * u, c + r * u, c + r * u], outline=255, width=w)
    for i in range(-90, 91): a = math.radians(i); tick(a, .90, .865 if i % 5 else .835, 3); (i % 10 == 0) and tick(a, .90, .755, 4)
    for i in range(-80, 81, 10):  # height of the sun above the horizon: 90 at the top would be the zenith, here the common way of counting from the horizon
        n = str(90 - abs(i)); [ring_text(d, ch, (c, c), .795 * u, 62, i + (j - (len(n) - 1) / 2) * 4.0 + (3.4 if i <= 0 else -3.4) * 0 + 5 * 0, 0, 6) for j, ch in enumerate(n)] if i else None
    e = cv2.resize(np.asarray(t, np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA); n1, n2, n3 = noise(N, N, 1.6, 11, 1, 60), noise(N, N, .8, 12, 10, 300), noise(N, N, 1.9, 13, 1, 14); pit = sst(noise(N, N, .7, 14, 20, 180), 1.6, 2.7); grn = sst(n3 + .4 * n1, .9, 2.0); wear = sst(n1, -1.2, 1)
    e = e * (.45 + .55 * wear); L = .60 + .055 * n1 + .035 * n2 - .28 * pit; col = L[..., None] * np.array([1.0, .80, .47]); dk = np.clip(e * .72 + .22 * sst(-n3, .3, 1.6), 0, 1)[..., None]; col = col * (1 - dk) + np.array([.16, .11, .06]) * dk; col = col * (1 - grn[..., None] * .55) + np.array([.34, .43, .34]) * L[..., None] * 1.4 * grn[..., None] * .55
    save('find_astro', np.clip(col, 0, 1), n1 * .5 + n2 * .35 - pit * 2.4 - e * 3.0, np.clip(.42 + .12 * -n1 + .3 * pit + .3 * grn + .2 * e, .25, .95), q=84)
def feather():
    N = 512; Y, X = np.mgrid[0:N, 0:N] / N; x = X * 2; f = (x < 1); a = np.abs(x - .5) * 2; rach = np.exp(-(a / .045) ** 2); barb = np.sin((Y * 46 + a * 7.5) * math.tau) * .5 + .3 * np.sin((Y * 97 + a * 16) * math.tau + 3 * noise(N, N, 1.4, 2, 2, 30)); split = np.exp(-(((Y * 5.3 + a * .85 + noise(N, N, 1.8, 3, 1, 6) * .04) % 1 - .5) / .02) ** 2) * sst(a, .35, .9)
    h1 = rach * 6 + barb * .55 * (1 - rach) - a ** 2 * 5 - split * 3; q = (x - 1) * 7; r = Y * 12; row = np.floor(r); best = np.full((N, N), -9.)
    for k in (0, 1):  # rows of small feathers that overlap like tiles
        ro = np.floor(r) - k; fr = r - ro; cx = np.round(q - (ro % 2) * .5) + (ro % 2) * .5; dx = (q - cx) * 2; tip = 1.45 - .75 * np.abs(dx) ** 2.2; z = np.where(fr < tip, (-k * 1.0 + fr * .75) * 5 - np.abs(dx) ** 2 * 1.6 + np.exp(-(dx / .10) ** 2) * .8 + np.sin((fr * 4.2 + np.abs(dx) * 1.6) * math.tau) * .22, -99); best = np.maximum(best, z)
    h = np.where(f, h1, best); h = G(h.astype(np.float32), .7); dk = norm(h - G(h, 7), 3); L = .60 + .28 * dk; save('find_gild', L[..., None] * np.array([1, .97, .90]), h * 1.0, np.clip(.62 - .30 * dk, .25, .8), wrap=True, q=84)
SH = {}
if __name__ == '__main__':
    WORK, OUT = sys.argv[1:3]; want = sys.argv[3:]; f = f'{WORK}/shapes.pkl'; SH.update(pickle.load(open(f, 'rb')) if os.path.exists(f) else {})
    for g in (tile, coins, badge, comb, prints, jug, bone, silk, astro, feather):
        if not want or g.__name__ in want: g()
    pickle.dump(SH, open(f, 'wb'))

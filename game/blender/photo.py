"""Turns flat, evenly lit pictures of materials into tiling textures with relief and gloss.
Also makes the carved work of the big ship and the sailcloth.
Usage: python photo.py photo ../assets/tex     The pictures in photo/ were made with Higgsfield (see README)."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
SRC, OUT = sys.argv[1:3]; N = 1024
def load(n): return np.asarray(Image.open(f'{SRC}/{n}.webp').convert('RGB'), np.float32) / 255
def blur(a, r):  # wraps around the edges
    a = np.atleast_3d(a); p = int(r * 3) + 1; q = np.pad(a, ((p, p), (p, p), (0, 0)), mode='wrap'); k = np.exp(-np.arange(-p, p + 1) ** 2 / (2 * r * r)); k /= k.sum()
    f = np.fft.rfft2(q, axes=(0, 1)); K = np.zeros(q.shape[:2], np.float32); c = np.outer(k, k); K[:c.shape[0], :c.shape[1]] = c; K = np.roll(K, (-p, -p), (0, 1)); o = np.fft.irfft2(f * np.fft.rfft2(K)[..., None], q.shape[:2], axes=(0, 1))[p:-p, p:-p]; return o[..., 0] if o.shape[2] == 1 else o
def tile(c, most=.09, soft=.012):
    """Cut the picture where the end fits the beginning best, then let the last few pixels flow into each other."""
    for ax in (1, 0):
        a = np.moveaxis(c, ax, 0); L = len(a); w = 6; best = min(range(int(L * (1 - most)), L - w), key=lambda e: np.abs(a[e:e + w] - a[:w]).mean()); m = max(4, int(L * soft)); b = a[:best].copy(); t = np.linspace(0, 1, m)[:, None, None]; e = min(m, L - best); b[:e] = a[best:best + e] * (1 - t[:e]) + b[:e] * t[:e]; c = np.moveaxis(b, 0, ax)
    return c
def fit(c): return np.asarray(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS), np.float32) / 255
lum = lambda c: c @ np.array([.3, .59, .11], np.float32); norm = lambda h: np.clip((h - np.percentile(h, 2)) / (np.percentile(h, 98) - np.percentile(h, 2)), 0, 1)
def even(c, k=.75): L = blur(lum(c), 150); return c * (1 + (L.mean() / L - 1) * k)[..., None]  # no light or dark corners
Y, X = np.mgrid[0:N, 0:N] / N
def dark(c, r=1.2): return norm(blur(lum(c), r) - blur(lum(c), 40) * .8)  # grooves are dark
def h_brick(c): s = blur(c.max(2) - c.min(2), 2.2); return np.clip(norm(s) * 1.5, 0, 1) * .8 + norm(lum(c) - blur(lum(c), 6)) * .2  # mortar has no colour
def h_tiles(c, cols=8, rows=6):
    l = blur(lum(c), 2); p = (l - blur(l, 60)).mean(0); f = np.fft.rfft(p)[cols]; ph = -np.angle(f) / (2 * np.pi); w = .5 + .5 * np.cos(2 * np.pi * (cols * X - 0 + np.angle(f) / (2 * np.pi))); q = (l - blur(l, 60)).mean(1); g = np.fft.rfft(q)[rows]; step = (rows * Y + np.angle(g) / (2 * np.pi) + .5) % 1
    return w * .62 + step * .20 + norm(l - blur(l, 9)) * .18
# name: (mean colour the game expects, relief from picture, strength, clean gloss, extra roughness in grooves)
M = dict(wood=((.77, .76, .74), lambda c: dark(c, .8), .9, .50, .42), deck=((.84, .83, .81), lambda c: dark(c, .9), 1.1, .58, .38), brick=((.545, .355, .30), h_brick, 1.5, .84, .16), tiles=((.75, .73, .70), h_tiles, 2.2, .55, .38), plaster=((.88, .88, .87), lambda c: dark(c, .8), .55, .82, .16), thatch=((.65, .62, .56), lambda c: dark(c, .8), 1.4, .90, .1),
         cobble=((.56, .55, .53), lambda c: np.clip(norm(blur(lum(c), 2.5) - blur(lum(c), 60) * .6) * 1.35, 0, 1) ** .8, 2.0, .48, .46), sand=((.88, .88, .88), lambda c: norm(blur(lum(c), 1.5) - blur(lum(c), 90)), .8, .88, .12), grass=((.74, .75, .60), lambda c: dark(c, .7), .8, .82, .18), earth=((.54, .51, .47), lambda c: dark(c, 1), 1.0, .86, .14))
HUE = dict(tiles=.55, thatch=.8, plaster=.55, sand=.7, wood=.75, deck=.75, cobble=1.0, grass=.85, earth=.8, brick=1.0)  # how much of its own colour differences stays
os.makedirs(f'{OUT}/hd', exist_ok=True)
for n, (mean, rel, k, r0, r1) in M.items():
    if not os.path.exists(f'{SRC}/{n}.webp'): continue
    c = even(fit(tile(load(n)))); h = rel(c); lo = lum(c); m = c.reshape(-1, 3).mean(0); g = lo[..., None] / lo.mean(); own = c / m; c = (own * HUE[n] + g * (1 - HUE[n])) * np.array(mean); c = np.clip(c, 0, 1.0)
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k * 5; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k * 5; l = np.sqrt(dx ** 2 + dy ** 2 + 1); nm = np.stack([-dx / l, dy / l, 1 / l], 2) * .5 + .5
    groove = np.clip(blur(h, 7) - h, 0, 1) * 2; ao = np.clip(1 - groove * 1.1, .3, 1); rough = np.clip(r0 + r1 * np.clip((1 - h) * .9 + groove, 0, 1), .05, 1); orm = np.stack([ao, rough, np.zeros_like(ao)], 2)
    im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    im(c).save(f'{OUT}/hd/{n}.webp', quality=86, method=5); im(nm).save(f'{OUT}/hd/{n}_n.webp', quality=88, method=5); im(orm).resize((512, 512), Image.LANCZOS).save(f'{OUT}/hd/{n}_r.webp', quality=82, method=5); im(c).resize((512, 512), Image.LANCZOS).save(f'{OUT}/{n}.webp', quality=84, method=5); im(nm).resize((512, 512), Image.LANCZOS).save(f'{OUT}/{n}_n.webp', quality=86, method=5)
    x = lum(c); print(n.ljust(8), 'gemiddeld', np.round(c.mean((0, 1)), 2), 'naad x %.3f y %.3f' % (np.abs(x[:, 0] - x[:, -1]).mean() / np.abs(x[:, 1:] - x[:, :-1]).mean(), np.abs(x[0] - x[-1]).mean() / np.abs(x[1:] - x[:-1]).mean()))
# the yellow brick is the red one in another clay
if os.path.exists(f'{SRC}/brick.webp'):
    for d in ('hd/', ''): c = np.asarray(Image.open(f'{OUT}/{d}brick.webp').convert('RGB'), np.float32) / 255; s = np.clip((c.max(2) - c.min(2)) * 4.5, 0, 1)[..., None]; g = lum(c)[..., None]; y = g / g.mean() * np.array([.70, .58, .40]) * s + g / g.mean() * np.array([.66, .63, .57]) * (1 - s); Image.fromarray((np.clip(y, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{d}brickY.webp', quality=85); Image.open(f'{OUT}/{d}brick_n.webp').save(f'{OUT}/{d}brickY_n.webp', quality=88)
    Image.open(f'{OUT}/hd/brick_r.webp').save(f'{OUT}/hd/brickY_r.webp', quality=82)
# carved and gilded work: colour, relief from the height map (name_h.webp) and which parts are gold
im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def carve(name, low):
    a = Image.open(f'{SRC}/{name}.webp').convert('RGB'); size = a.size; A = np.asarray(a, np.float32) / 255; H = np.asarray(Image.open(f'{SRC}/{name}_h.webp').convert('L').resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255
    A = np.clip(A ** .92 * 1.12, 0, 1); gold = np.clip((A[..., 0] - A[..., 2]) * 3.2 - .35, 0, 1) * np.clip((A[..., 1] - A[..., 2]) * 5 - .35, 0, 1) * np.clip(H * 8, 0, 1)
    dx = np.gradient(H, axis=1) * size[0] / 110; dy = np.gradient(H, axis=0) * size[0] / 110; l = np.sqrt(dx ** 2 + dy ** 2 + 1); nm = np.stack([-dx / l, dy / l, 1 / l], 2) * .5 + .5; orm = np.stack([.45 + .75 * np.clip(H * 3, 0, 1), .58 - .22 * gold, gold * .82], 2)
    im(A).save(f'{OUT}/hd/{name}.webp', quality=86, method=5); im(nm).save(f'{OUT}/hd/{name}_n.webp', quality=86, method=5); im(orm).save(f'{OUT}/hd/{name}_r.webp', quality=82, method=5); im(A).resize(low, Image.LANCZOS).save(f'{OUT}/{name}.webp', quality=82, method=5); im(nm).resize(low, Image.LANCZOS).save(f'{OUT}/{name}_n.webp', quality=82, method=5); print(name, size)
carve('zp_spiegel', (768, 432)); carve('zp_band', (768, 256))
a = load('sail'); a = im(a / a.mean((0, 1)) * np.array([.95, .915, .84])); a.resize((1024, 1024), Image.LANCZOS).save(f'{OUT}/hd/sail.webp', quality=86, method=5); a.resize((512, 512), Image.LANCZOS).save(f'{OUT}/sail.webp', quality=84, method=5)

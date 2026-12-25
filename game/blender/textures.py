"""Seamless materials (colour + normal map). Usage: python textures.py <out folder>"""
import sys, os, numpy as np
from PIL import Image
N = int(sys.argv[2]) if len(sys.argv) > 2 else 512; HD = N / 512; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(4); Y, X = np.mgrid[0:N, 0:N] / N
def noise(fx, fy, seed=0, oct=4):
    out = np.zeros((N, N)); amp = 1; tot = 0
    for o in range(oct):
        a, b = int(fx * 2 ** o), int(fy * 2 ** o); g = np.random.default_rng(seed * 31 + o).random((b, a)); u, v = X * a, Y * b; i, j = u.astype(int), v.astype(int); s, t = u - i, v - j; s = s * s * (3 - 2 * s); t = t * t * (3 - 2 * t); G = lambda p, q: g[q % b, p % a]
        out += amp * ((G(i, j) * (1 - s) + G(i + 1, j) * s) * (1 - t) + (G(i, j + 1) * (1 - s) + G(i + 1, j + 1) * s) * t); tot += amp; amp *= .5
    return out / tot
def save(n, c, h=None, k=2.0, q=84):
    c = np.clip(c, 0, 1); c = np.repeat(c[..., None], 3, 2) if c.ndim == 2 else c; Image.fromarray((c * 255).astype(np.uint8)).save(f'{OUT}/{n}.webp', quality=q)
    if h is not None: dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k * 8 * HD ** .6; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k * 8 * HD ** .6; l = np.sqrt(dx ** 2 + dy ** 2 + 1); Image.fromarray(((np.stack([-dx / l, dy / l, 1 / l], 2) * .5 + .5) * 255).astype(np.uint8)).save(f'{OUT}/{n}_n.webp', quality=88)
hx = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]); mix = lambda a, b, t: a + (b - a) * t[..., None]
# wood: grain along u
warp = noise(3, 5, 1) * .35; g = noise(5, 90, 2, 3); rings = np.sin((Y * 16 + warp * 9) * 2 * np.pi) * .5 + .5; pores = noise(12, 256, 3, 2); crack = np.clip((noise(3, 70, 4, 3) - .66) * 9, 0, 1); knots = np.zeros((N, N))
for _ in range(4): a, b, r = rng.random(), rng.random(), rng.uniform(.012, .022); dx = np.abs((X - a + .5) % 1 - .5) / 2.0; dy = np.abs((Y - b + .5) % 1 - .5); knots = np.maximum(knots, np.exp(-(dx ** 2 + dy ** 2) / r ** 2))
v = .80 + (g - .5) * .42 + (rings - .5) * .10 + (pores - .5) * .20 - crack * .34 - knots * .42; fib = noise(24, 512, 77, 1) if HD > 1 else .5; v = v + (fib - .5) * .16; save('wood', np.stack([v, v * .985, v * .96], 2), g * .5 + pores * .28 - crack * .8 - knots * .3, .55)
# deck planks, 8 per tile, with caulking and trenails
P = 8; row = np.floor(Y * P); fy = Y * P - row; c = np.zeros((N, N)); h = np.zeros((N, N)); G2 = noise(4, 120, 7, 3); por = noise(10, 256, 8, 2)
for r in range(P): m = row == r; s = rng.random(); j = np.abs((X - s + .5) % 1 - .5); vv = rng.uniform(.80, 1.0); c[m] = (vv + (np.roll(G2, r * 57, 1) - .5) * .40 + (por - .5) * .16)[m]; h[m] = 1; gap = (j < .0032) & m; c[gap] = .16; h[gap] = 0; [c.__setitem__(((((X - s - o) % 1 - 0) ** 2 * 1 + ((fy - q) / P) ** 2) < .0045 ** 2) & m, .42) for o in (.018, .982) for q in (.27, .73)]
e = np.minimum(fy, 1 - fy); c = np.where(e < .035, .15, c * (1 - .28 * np.clip(1 - e / .12, 0, 1))); h = h * np.clip((e - .02) / .06, 0, 1) + G2 * .22; save('deck', np.stack([c, c * .985, c * .95], 2), h, .50)
# brick, 2 m tile: Flemish-ish bond
def brick(name, cols, mortar, seed):
    r = np.random.default_rng(seed); R, C = 32, 9; ry = np.floor(Y * R).astype(int); fy = Y * R - ry; ox = X * C + (ry % 2) * .5; cx = np.floor(ox).astype(int) % C; fx = ox - np.floor(ox); val = r.random((R, C)); pick = r.integers(0, len(cols), (R, C)); n = noise(40, 40, seed + 1, 3); wob = (noise(24, 24, seed + 2, 3) - .5); mx = np.minimum(fx, 1 - fx) / C * R + wob * .10; my = np.minimum(fy, 1 - fy) + wob * .12; m = np.clip((np.minimum(mx, my) - .07) / .08, 0, 1); C3 = np.array([hx(q) for q in cols])[pick[ry, cx]] * (.80 + .36 * val[ry, cx] + (n - .5) * .4)[..., None]; g = noise(3, 3, seed + 5, 4); out = mix(hx(mortar) * (.85 + .3 * n)[..., None], C3, m) * (.84 + .32 * g)[..., None]; save(name, out, m * .8 + n * .25 + val[ry, cx] * .22, .5)
brick('brick', ['a5523a', '9a4a35', 'b0604a', '8a3f30', '7a3a32'], 'b8aa94', 11); brick('brickY', ['c9a566', 'c2985a', 'd1b078', 'b88f55', 'a98350'], 'cfc3a8', 12)
# roof tiles (pannen): S profile
R, C = 6, 9; ry = np.floor(Y * R).astype(int); fy = Y * R - ry; cx = np.floor(X * C).astype(int); fx = X * C - cx; val = np.random.default_rng(3).random((R, C))[ry % R, cx % C]; prof = np.sin(fx * 2 * np.pi) * .5 + .5; n = noise(30, 30, 21, 3); lap = np.clip(fy / .10, 0, 1); c = (.62 + .30 * val) * (.72 + .36 * prof) * (.55 + .45 * lap) * (.86 + .28 * n); save('tiles', np.stack([c, c * .97, c * .93], 2) * 1.12, prof * 1.5 + fy * -.5 * 1 + n * .14, .42)
# thatch: straw running down
s1, s2 = noise(170, 7, 31, 2), noise(90, 4, 32, 3); lay = (Y * 5) % 1; c = .48 + (s1 - .5) * .75 + (s2 - .5) * .5 + .14 * lay; save('thatch', np.stack([c, c * .95, c * .86], 2) * 1.2, s1 * .9 + s2 * .5 + lay * .25, .5)
# plaster, stone, cloth
n = noise(6, 6, 41, 5); m = noise(60, 60, 42, 2); save('plaster', .90 + (n - .5) * .24 + (m - .5) * .08, n * .5 + m * .3, .35)
wv = (np.sin(X * 2 * np.pi * 96) * np.sin(Y * 2 * np.pi * 96)) * .5 + .5; save('cloth', .92 + (wv - .5) * .12 + (noise(5, 5, 43, 4) - .5) * .14, wv * .3 + noise(5, 5, 44, 3) * .9, .32)
# ground: sand ripples and grass
wr = noise(3, 3, 51, 3); rp = np.sin((Y * 18 + wr * 3.0 + .35 * np.sin(X * 6.283 * 2)) * 2 * np.pi) * .5 + .5; gr = noise(200, 200, 52, 1); save('sand', .90 + (rp - .5) * .10 + (gr - .5) * .16 + (wr - .5) * .1, rp * .8 + gr * .14, .28)
rngg = np.random.default_rng(9); gs = np.zeros((N, N)); gh = np.zeros((N, N))  # thousands of short blades
for i in range(int(9000 * HD)):
    x, y, l, a, v = rngg.random() * N, rngg.random() * N, rngg.uniform(9, 24) * HD, rngg.uniform(-.9, .9) - np.pi / 2, i / (9000 * HD)
    t = np.linspace(0, 1, int(l)); px = (x + np.cos(a + t * .5) * t * l).astype(int) % N; py = (y + np.sin(a + t * .5) * t * l).astype(int) % N; val = (.30 + .70 * v) * (.55 + .45 * t) + rngg.uniform(-.1, .1)
    for w in range(int(1 + HD)): gs[py, (px + w) % N] = val; gh[py, (px + w) % N] = v * .6 + t * .4
pt = noise(5, 5, 63, 4); sv = .52 + gs * .55 + (pt - .5) * .3; save('grass', np.stack([sv * .98 + (pt - .5) * .16, sv, sv * .80], 2), gh, .5)
# cobbles for the street
P = rngg.random((14, 14, 2)); best = np.full((N, N), 9.0); sec = np.full((N, N), 9.0); idv = np.zeros((N, N)); vals = rngg.random((14, 14)); U, W = X * 14, Y * 14; I, J = U.astype(int), W.astype(int)
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        a, b = (I + dx) % 14, (J + dy) % 14; q = P[b, a]; d = np.hypot((I + dx + .2 + q[..., 0] * .6 - U), (J + dy + .2 + q[..., 1] * .6 - W)); m = d < best; sec = np.where(m, best, np.minimum(sec, d)); idv = np.where(m, vals[b, a], idv); best = np.where(m, d, best)
ed = np.clip((sec - best - .06) / .22, 0, 1); n = noise(50, 50, 71, 3); cc = (.60 + .34 * idv + (n - .5) * .3) * (.35 + .65 * ed); save('cobble', np.stack([cc, cc * .975, cc * .93], 2), ed ** .6 * 1.6 + n * .16, .5)
print('ok', sorted(os.listdir(OUT)))
# more kinds of ground: dark earth, dune moss with heather, crushed shells
n = noise(7, 7, 81, 5); m = noise(60, 60, 82, 3); cl = np.clip((noise(26, 26, 83, 2) - .5) * 3 + .5, 0, 1); c = .52 + (n - .5) * .5 + (m - .5) * .34 + (cl - .5) * .22; save('earth', np.stack([c * 1.04, c * .98, c * .90], 2), cl * .8 + m * .5 + n * .6, .5)
n = noise(6, 6, 91, 5); tuft = np.clip((noise(38, 38, 92, 2) - .42) * 3.2, 0, 1); f = noise(150, 150, 93, 2); her = np.clip((noise(11, 11, 94, 3) - .56) * 6, 0, 1); c = .40 + tuft * .34 + (f - .5) * .42 + (n - .5) * .3; save('moss', np.stack([c * (1 + her * .34), c * (1.02 - her * .22), c * (.72 + her * .42)], 2), tuft + f * .4, .5)
rs = np.random.default_rng(17); sh = np.full((N, N), .46) + (noise(40, 40, 95, 3) - .5) * .3; hh = np.zeros((N, N)); tint = np.ones((N, N, 3)) * np.array([1, .95, .84])
for i in range(int(2600)):
    x, y, r, a, e, v = rs.random() * N, rs.random() * N, rs.uniform(3.5, 10) * HD, rs.random() * 6.28, rs.uniform(.45, .9), rs.uniform(.62, 1.0); q = int(r + 2); gy, gx = np.mgrid[-q:q + 1, -q:q + 1]; u, w = gx * np.cos(a) + gy * np.sin(a), (-gx * np.sin(a) + gy * np.cos(a)) / e; d = np.hypot(u, w) / r; k = d < 1; iy, ix = (int(y) + gy) % N, (int(x) + gx) % N; rib = .5 + .5 * np.cos(np.arctan2(w, u + r) * 16); val = v * (.70 + .30 * np.sqrt(np.clip(1 - d ** 2, 0, 1))) * (.86 + .14 * rib); sh[iy[k], ix[k]] = val[k]; hh[iy[k], ix[k]] = (.4 + i / 2600 * .5 + .5 * np.sqrt(np.clip(1 - d ** 2, 0, 1)))[k]; tint[iy[k], ix[k]] = [[1, .97, .90], [1, .90, .80], [.93, .95, 1.0], [1, .84, .70]][rs.integers(0, 4)]
save('shell', sh[..., None] * tint, hh, .5)

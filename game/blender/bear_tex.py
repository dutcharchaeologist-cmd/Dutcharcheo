"""Paints the coat of the bear and the fox. Usage: python bear_tex.py <assets/tex folder>
bearfur  = a tile of overlapping locks, root at the top, point at the bottom; repeats in both directions
bearhair = eight loose tufts next to each other, see-through between the hairs (alpha)
Writes <name>.webp, hd/<name>.webp, hd/<name>_n.webp (relief) and hd/<name>_r.webp (red = shade, green = roughness)."""
import sys, os, math, numpy as np, cv2
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT + '/hd', exist_ok=True); R = np.random.default_rng(7)
enc = lambda c: (np.clip(np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055), 0, 1) * 255 + .5).astype(np.uint8)
def wrapblur(a, sx, sy):
    """Blur that runs on over the edges, wide in one direction and narrow in the other."""
    f = lambda n, s: np.exp(-2 * (math.pi * s * np.fft.fftfreq(n)) ** 2); return np.real(np.fft.ifft2(np.fft.fft2(a) * f(a.shape[0], sy)[:, None] * f(a.shape[1], sx)[None]))
def relief(H, k):
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k; n = np.dstack([-dx, dy, np.ones_like(H)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
unit = lambda n: n / np.linalg.norm(n, axis=2, keepdims=True)
def save(name, col, nrm, ao, rough, n, alpha=None, q=(82, 78, 80, 78)):
    im = lambda a: Image.fromarray(a); c = enc(col); c = np.dstack([c, (alpha * 255 + .5).astype(np.uint8)]) if alpha is not None else c; I = im(c); o = dict(method=6, exact=True); I.save(f'{OUT}/hd/{name}.webp', quality=q[0], **o); I.resize((n[0] // 2, n[1] // 2), Image.LANCZOS).save(f'{OUT}/{name}.webp', quality=q[1], **o); im(((nrm * .5 + .5) * 255 + .5).clip(0, 255).astype(np.uint8)).save(f'{OUT}/hd/{name}_n.webp', quality=q[2], method=6); im((np.dstack([ao, rough, np.zeros_like(ao)]) * 255 + .5).clip(0, 255).astype(np.uint8)).resize((n[0] // 2, n[1] // 2), Image.LANCZOS).save(f'{OUT}/hd/{name}_r.webp', quality=q[3], method=6); print(name, {f: os.path.getsize(f'{OUT}/{f}.webp') // 1024 for f in (name, 'hd/' + name, 'hd/' + name + '_n', 'hd/' + name + '_r')}, 'mean', np.round(col.mean((0, 1)), 3))

def tile(N=1024):
    """Wavy locks that lie over each other, each made of single hairs that run together towards the point."""
    Z = np.full((N, N), -9.0); S = np.zeros((N, N)); G = np.zeros((N, N)); T = np.zeros((N, N))
    for size, count, base in ((1.75, 300, .02), (1.15, 700, .0), (.7, 1100, -.10)):
        for _ in range(count):
            L = R.uniform(170, 330) * size; W = R.uniform(9, 26) * size; x0, y0 = R.integers(0, N, 2); bend = R.normal(0, 24) * size; ph, am = R.uniform(0, 6.3), R.uniform(2, 9) * size; h = int(L) + 1; w = int(W * 1.2 + abs(bend) + am + 5); a = np.arange(-w, w + 1); A, B = np.meshgrid(a, np.arange(h)); s = B / L; cx = bend * s ** 1.6 + am * np.sin(s * 7 + ph); wd = np.maximum(.9, W * np.minimum(1, .55 + s * 1.8) * np.clip(1 - s, 0, 1) ** .55); t = (A - cx) / wd; n = int(W * 1.15) + 4; hr = R.random(n); q = (t + 1) / 2 * (n - 1); i0 = np.clip(np.floor(q).astype(int), 0, n - 1); fr = q - np.floor(q); hair = hr[i0] * (1 - (2 * fr - 1) ** 4 * .85); z = base + R.uniform(-.14, .14) + .78 * s - .42 * np.abs(t) ** 2.2 + .15 * hair; z[np.abs(t) > 1] = -9; ix, iy = (x0 + a) % N, (y0 + np.arange(h)) % N; o = np.ix_(iy, ix); m = z > Z[o]; Z[o] = np.where(m, z, Z[o]); S[o] = np.where(m, s, S[o]); G[o] = np.where(m, hair, G[o]); T[o] = np.where(m, R.random(), T[o])
    H = wrapblur(Z, .45, .8); fine = wrapblur(R.random((N, N)), .55, 22); fine = (fine - fine.mean()) / fine.std(); hol = np.clip(wrapblur(H, 13, 18) - wrapblur(H, 1.6, 3), 0, .30) / .30; soft = wrapblur(H, 2.6, 4); big = wrapblur(R.random((N, N)), 55, 90); big = (big - big.mean()) / big.std(); lum = .70 + .07 * (T - .5) + .15 * (G - .45) + .022 * fine + .05 * (S - .5) - .27 * hol + .010 * big; tint = np.dstack([1 - .02 * hol, 1 - .06 * hol, 1 - .17 * hol]); lum = lum / lum.mean() * .72; col = np.clip(lum, .05, 1)[..., None] * tint; ao = np.clip(1 - .65 * hol, .3, 1); save('bearfur', col, unit(relief(soft, 5.0) * [1, 1, .5] + relief(H + .010 * fine, 1.1) * [1, 1, .5]), ao, np.clip(.80 + .16 * hol - .08 * (G - .5), 0, 1), (N, N), q=(82, 80, 80, 74)); return col
def cards(cells=8, w=128, h=384):
    """Every hair starts at its own height, so that a tuft has no straight edge at the root."""
    Q = 3; A = np.zeros((h, w * cells), np.float32); C = np.zeros_like(A); Hh = np.zeros_like(A)
    for c in range(cells):
        a = np.zeros((h * Q, w * Q), np.uint8); l = np.zeros((h * Q, w * Q), np.uint8); z = np.zeros((h * Q, w * Q), np.uint8); lock = R.uniform(.12, .88, 6 + c % 4); n = 104
        for i in range(n):
            x0 = R.uniform(.05, .95); y0 = R.uniform(0, .26) * (.4 + 1.2 * abs(x0 - .5)); tip = lock[np.argmin(np.abs(lock - x0) + R.normal(0, .08, len(lock)))]; L = R.uniform(.52, 1.0) * (1 - .34 * abs(x0 - .5) * 2); s = np.linspace(0, 1, 26); x = x0 + (tip - x0) * .70 * s ** 1.5 + .022 * np.sin(s * R.uniform(3, 7) + R.uniform(0, 6)) * s; y = y0 + s * (L * .985 - y0); p = np.stack([x * w * Q, y * h * Q], 1); v = int(np.clip(R.normal(186, 26), 105, 250)); r = R.uniform(1.0, 2.1) * Q * .5
            for j in range(25): k = s[j]; th = max(1, int(round(2 * r * min(1, .45 + 4 * k) * (1 - k) ** .5 + .5))); q = [np.round(p[j]).astype(int).tolist(), np.round(p[j + 1]).astype(int).tolist()]; cv2.line(a, q[0], q[1], 255, th, cv2.LINE_AA); cv2.line(l, q[0], q[1], int(np.clip(v * (.86 + .16 * k), 0, 255)), th, cv2.LINE_8); cv2.line(z, q[0], q[1], int(90 + 160 * i / n), th, cv2.LINE_8)
        d = lambda m: cv2.resize(m.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA); al = d(a); ll = d(l); A[:, c * w:(c + 1) * w] = al; C[:, c * w:(c + 1) * w] = np.where(al > .02, ll / np.maximum(al, .02), 0); Hh[:, c * w:(c + 1) * w] = d(z)
    # the hairs run out into the gaps, so that no dark edge appears when the picture gets smaller
    m = (A > .25).astype(np.float32); B = C * m; W_ = m.copy()
    for s in (1.5, 4, 12, 40): b, w_ = cv2.GaussianBlur(B, (0, 0), s), cv2.GaussianBlur(W_, (0, 0), s); f = m < .5; B[f & (w_ > 1e-3)] = (b / np.maximum(w_, 1e-6))[f & (w_ > 1e-3)]; W_ = np.maximum(W_, (w_ > 1e-3) * 1.0); m = np.maximum(m, (w_ > 1e-3) * 1.0)
    lum = np.clip(B, .3, 1); lum = lum / lum[A > .5].mean() * .73; col = lum[..., None] * np.array([1, .985, .95]); save('bearhair', col, relief(cv2.GaussianBlur(Hh, (0, 0), .8), 1.1), np.ones_like(A), np.full_like(A, .84), (w * cells, h), A, q=(78, 78, 60, 60)); return col, A
if __name__ == '__main__': tile(); cards()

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
def save(name, col, nrm, ao, rough, n, alpha=None, q=(82, 78, 80, 78)):
    im = lambda a: Image.fromarray(a); c = enc(col); c = np.dstack([c, (alpha * 255 + .5).astype(np.uint8)]) if alpha is not None else c; I = im(c); o = dict(method=6, exact=True); I.save(f'{OUT}/hd/{name}.webp', quality=q[0], **o); I.resize((n[0] // 2, n[1] // 2), Image.LANCZOS).save(f'{OUT}/{name}.webp', quality=q[1], **o); im(((nrm * .5 + .5) * 255 + .5).clip(0, 255).astype(np.uint8)).save(f'{OUT}/hd/{name}_n.webp', quality=q[2], method=6); im((np.dstack([ao, rough, np.zeros_like(ao)]) * 255 + .5).clip(0, 255).astype(np.uint8)).resize((n[0] // 2, n[1] // 2), Image.LANCZOS).save(f'{OUT}/hd/{name}_r.webp', quality=q[3], method=6); print(name, {f: os.path.getsize(f'{OUT}/{f}.webp') // 1024 for f in (name, 'hd/' + name, 'hd/' + name + '_n', 'hd/' + name + '_r')}, 'mean', np.round(col.mean((0, 1)), 3))

def tile(N=1024):
    Z = np.full((N, N), -9.0); S = np.zeros((N, N)); G = np.zeros((N, N)); T = np.zeros((N, N)); k = N / 1024; yy, xx = np.mgrid[0:N, 0:N]; wav = lambda y: 7 * k * np.sin(y / N * 2 * math.pi * 2 + 1.1) + 4 * k * np.sin(y / N * 2 * math.pi * 5 + .4)
    for size, count in ((1.0, 1500), (.62, 1500)):
        for _ in range(count):
            L = R.uniform(120, 215) * k * size; W = R.uniform(11, 25) * k * size; x0, y0 = R.integers(0, N, 2); bend = R.normal(0, 20) * k * size; h = int(L) + 1; w = int(W * 1.3 + abs(bend) + 6 * k); a = np.arange(-w, w + 1); b = np.arange(h); A, B = np.meshgrid(a, b); s = B / L; cx = bend * s ** 1.7; wd = np.maximum(.8, W * np.minimum(1, .45 + s * 2.2) * np.clip(1 - s, 0, 1) ** .62); t = (A - cx) / wd; hairs = R.random(int(W / k * 1.1) + 4); st_ = np.interp((t + 1) / 2 * (len(hairs) - 1), np.arange(len(hairs)), hairs); z = R.uniform(-.16, .16) + .80 * s - .34 * t * t + .16 * st_ - (.10 if size < 1 else 0); z[np.abs(t) > 1] = -9; ix, iy = (x0 + a) % N, (y0 + b) % N; q = np.ix_(iy, ix); m = z > Z[q]; Z[q] = np.where(m, z, Z[q]); S[q] = np.where(m, s, S[q]); G[q] = np.where(m, st_, G[q]); T[q] = np.where(m, R.random(), T[q])
    H = wrapblur(Z, .7 * k, .9 * k); fine = wrapblur(R.random((N, N)), .75 * k, 26 * k); fine = (fine - fine.mean()) / fine.std(); hol = np.clip(wrapblur(H, 9 * k, 9 * k) - H, 0, .5) / .5; big = wrapblur(R.random((N, N)), 60 * k, 90 * k); big = (big - big.mean()) / big.std(); lum = .735 + .055 * (T - .5) + .075 * (G - .5) + .018 * fine + .035 * (S - .5) - .24 * hol + .012 * big; tint = np.dstack([1 - .02 * hol, 1 - .07 * hol, 1 - .20 * hol]); col = np.clip(lum, .05, 1)[..., None] * tint; ao = np.clip(1 - .75 * hol, .3, 1); save('bearfur', col, relief(H + .010 * fine, 2.6 / k ** .0), ao, np.clip(.80 + .16 * hol - .05 * (G - .5), 0, 1), (N, N), q=(70, 74, 72, 74))
def cards(cells=8, w=128, h=384):
    Q = 3; A = np.zeros((h, w * cells), np.float32); C = np.zeros_like(A); Hh = np.zeros_like(A)
    for c in range(cells):
        a = np.zeros((h * Q, w * Q), np.uint8); l = np.zeros((h * Q, w * Q), np.uint8); z = np.zeros((h * Q, w * Q), np.uint8); lock = R.uniform(.16, .84, 5 + c % 3); n = 92
        for i in range(n):
            x0 = R.uniform(.07, .93); tip = lock[np.argmin(np.abs(lock - x0) + R.normal(0, .10, len(lock)))]; L = R.uniform(.50, 1.0) * (1 - .30 * abs(x0 - .5) * 2); s = np.linspace(0, 1, 26); x = x0 + (tip - x0) * .72 * s ** 1.6 + .018 * np.sin(s * R.uniform(3, 7) + R.uniform(0, 6)) * s; y = s * L * .985; p = np.stack([x * w * Q, y * h * Q], 1); v = int(np.clip(R.normal(188, 20), 120, 250)); r = R.uniform(1.5, 3.0) * Q * .5
            for j in range(25): k = s[j]; th = max(1, int(round(2 * r * (1 - k) ** .55 + .4))); q = [np.round(p[j]).astype(int).tolist(), np.round(p[j + 1]).astype(int).tolist()]; cv2.line(a, q[0], q[1], 255, th, cv2.LINE_AA); cv2.line(l, q[0], q[1], int(np.clip(v * (.86 + .16 * k), 0, 255)), th, cv2.LINE_8); cv2.line(z, q[0], q[1], int(90 + 160 * i / n), th, cv2.LINE_8)
        d = lambda m: cv2.resize(m.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA); al = d(a); ll = d(l); A[:, c * w:(c + 1) * w] = al; C[:, c * w:(c + 1) * w] = np.where(al > .02, ll / np.maximum(al, .02), 0); Hh[:, c * w:(c + 1) * w] = d(z)
    # the hairs run out into the gaps, so that no dark edge appears when the picture gets smaller
    m = (A > .25).astype(np.float32); B = C * m; W_ = m.copy()
    for s in (1.5, 4, 12, 40): b, w_ = cv2.GaussianBlur(B, (0, 0), s), cv2.GaussianBlur(W_, (0, 0), s); f = m < .5; B[f & (w_ > 1e-3)] = (b / np.maximum(w_, 1e-6))[f & (w_ > 1e-3)]; W_ = np.maximum(W_, (w_ > 1e-3) * 1.0); m = np.maximum(m, (w_ > 1e-3) * 1.0)
    lum = np.clip(B, .3, 1); lum = lum / lum[A > .5].mean() * .735; col = lum[..., None] * np.array([1, .99, .965]); save('bearhair', col, relief(cv2.GaussianBlur(Hh, (0, 0), .8), 1.1), np.ones_like(A), np.full_like(A, .84), (w * cells, h), A, q=(80, 80, 72, 60))
tile(); cards()

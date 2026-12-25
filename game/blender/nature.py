"""Ocean surface and cloud noise. Usage: python nature.py <out folder>
ocean.webp  32 looping frames (8 x 4) of a 256 px water tile: red/green = slope, blue = breaking foam
cloud.webp  a 64 x 64 x 64 tiling noise volume as 8 x 8 slices: red = billowy shape, green/blue = finer erosion"""
import sys, numpy as np
from PIL import Image
OUT = sys.argv[1]
def ocean(N=256, L=20.0, T=6.4, F=32, wind=7.5, seed=3):
    r = np.random.default_rng(seed); g = 9.81; k1 = np.fft.fftfreq(N, 1 / N) * 2 * np.pi / L; kx, kz = np.meshgrid(k1, k1); k = np.hypot(kx, kz); k[0, 0] = 1e9
    # Phillips spectrum, spread around +x, without the long waves that the game moves as geometry
    Lw = wind ** 2 / g; P = np.exp(-1 / (k * Lw) ** 2) / k ** 4 * (.12 + .88 * np.clip(kx / k, 0, 1) ** 2) * np.exp(-(k * .045) ** 2) * (1 - np.exp(-(k / (2 * np.pi / 9)) ** 4)); P[0, 0] = 0
    h0 = (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))) * np.sqrt(P / 2); w0 = 2 * np.pi / T; w = np.maximum(1, np.round(np.sqrt(g * k) / w0)) * w0; w[0, 0] = 0
    yy, xx = np.mgrid[0:N, 0:N]; frames = []; lam = 1.0; scale = None
    for f in range(F):
        t = f / F * T; H = h0 * np.exp(-1j * w * t); re = lambda a: np.fft.ifft2(a).real * N * N; h = re(H); 
        if scale is None: scale = .42 / np.std(re(1j * kx * H))      # target slope
        sx, sz = re(1j * kx * H) * scale, re(1j * kz * H) * scale; dx, dz = re(-1j * kx / k * H) * scale, re(-1j * kz / k * H) * scale
        jxx, jzz, jxz = re(kx * kx / k * H) * scale, re(kz * kz / k * H) * scale, re(kx * kz / k * H) * scale; J = (1 - lam * jxx) * (1 - lam * jzz) - (lam * jxz) ** 2
        # move the surface sideways towards the crests: sharp tops, wide troughs
        px, pz = (xx - dx * lam * N / L) % N, (yy - dz * lam * N / L) % N; i, j = px.astype(int), pz.astype(int); a, b = px - i, pz - j; i1, j1 = (i + 1) % N, (j + 1) % N
        S = lambda q: (q[j % N, i % N] * (1 - a) + q[j % N, i1] * a) * (1 - b) + (q[j1, i % N] * (1 - a) + q[j1, i1] * a) * b
        frames.append(np.stack([S(sx), S(sz), np.clip((.55 - S(J)) * 1.3, 0, 1)], 2))
    A = np.zeros((N * 4, N * 8, 3), np.uint8)
    for f, im in enumerate(frames): y, x = f // 8, f % 8; A[y * N:(y + 1) * N, x * N:(x + 1) * N] = np.clip(np.stack([im[..., 0] / 3.2 + .5, im[..., 1] / 3.2 + .5, im[..., 2]], 2) * 255, 0, 255)
    Image.fromarray(A).save(f'{OUT}/ocean.webp', quality=92); print('ocean slope', [round(float(np.std(f[..., 0])), 2) for f in frames[:2]], 'foam', round(float(np.mean(frames[0][..., 2])), 3))
def worley(n, N, r):  # distance to the nearest of n^3 tiling points
    P = r.random((n, n, n, 3)); g = (np.stack(np.meshgrid(*[np.arange(N)] * 3, indexing='ij'), 3) + .5) / N * n; c = g.astype(int); best = np.full((N,) * 3, 9.0)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1): q = c + [a, b, d]; p = P[q[..., 0] % n, q[..., 1] % n, q[..., 2] % n]; best = np.minimum(best, ((q + p - g) ** 2).sum(3))
    return 1 - np.clip(np.sqrt(best), 0, 1)
def perlin(n, N, r):
    G = r.normal(size=(n, n, n, 3)); G /= np.linalg.norm(G, axis=3, keepdims=True); g = (np.stack(np.meshgrid(*[np.arange(N)] * 3, indexing='ij'), 3) + .5) / N * n; c = g.astype(int); f = g - c; u = f ** 3 * (f * (f * 6 - 15) + 10); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): v = G[(c[..., 0] + a) % n, (c[..., 1] + b) % n, (c[..., 2] + d) % n]; out = out + (v * (f - [a, b, d])).sum(3) * np.where(a, u[..., 0], 1 - u[..., 0]) * np.where(b, u[..., 1], 1 - u[..., 1]) * np.where(d, u[..., 2], 1 - u[..., 2])
    return out
def cloud(N=64):
    r = np.random.default_rng(12); W = {n: worley(n, N, r) for n in (3, 4, 6, 8, 12, 16)}; p = sum(perlin(n, N, r) * a for n, a in ((3, 1), (6, .5), (12, .25))); p = (p - p.min()) / (p.max() - p.min())
    w = W[3] * .55 + W[6] * .3 + W[12] * .15; R = np.clip((p - (1 - w) * .72) / (1 - (1 - w) * .72), 0, 1); R = (R - R.min()) / (R.max() - R.min()); G = W[4] * .6 + W[8] * .28 + W[16] * .12; B = W[8] * .65 + W[16] * .35; n1 = lambda a: (a - a.min()) / (a.max() - a.min()); V = np.stack([R, n1(G), n1(B)], 3); A = np.zeros((N * 8, N * 8, 3), np.uint8)
    for z in range(N): y, x = z // 8, z % 8; A[y * N:(y + 1) * N, x * N:(x + 1) * N] = V[z] * 255
    Image.fromarray(A).save(f'{OUT}/cloud.webp', quality=94); print('cloud mean', V.reshape(-1, 3).mean(0).round(2), 'pct', np.percentile(V[..., 0], [10, 50, 90]).round(2))
ocean(); cloud()

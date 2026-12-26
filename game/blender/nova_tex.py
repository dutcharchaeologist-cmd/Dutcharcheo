"""Pictures for nova.glb: snow, ice, and one sheet with log ends, the clock dial and fox fur.
Usage: python nova_tex.py <assets/tex folder> [name ...]   writes <name>.webp, hd/<name>.webp, hd/<name>_n.webp (relief) and hd/<name>_r.webp (red = shade, green = roughness)"""
import sys; _a = sys.argv; sys.argv = [_a[0], _a[1] if len(_a) > 1 else '../assets/tex', '-']  # '-': home_tex paints as soon as it is loaded, here it only lends its tools
import home_tex as H; from home_tex import *
OUT = H.OUT; WANT = _a[2:]
def blur(a, s): p = int(s * 4) + 2; return cv2.GaussianBlur(np.pad(a, p, mode='wrap'), (0, 0), s)[p:-p, p:-p]
def snow(N=512):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; w = noise(N, N, 3, 1, 4); w2 = noise(N, N, 5, 2, 3)
    rip = np.sin((y * 9 + (w - .5) * 5.2 + .35 * np.sin(x * math.tau + w2 * 4)) * math.tau) * .5 + .5; rip = rip ** 1.6 * np.clip((w2 - .40) * 4, 0, 1)  # wind ripples, here and there
    g = np.random.default_rng(5).random((N, N)).astype(np.float32); g = blur(g, .8); g = (g - g.mean()) / g.std(); g2 = blur(np.random.default_rng(6).random((N, N)).astype(np.float32), 2.4); g2 = (g2 - g2.mean()) / g2.std()
    soft = noise(N, N, 4, 7, 5); h = soft * 9 + rip * 2.4 + g * .16 + g2 * .42; low = blur(h, 14); dip = np.clip((h - low) / 2.2, -1, 1)
    c = .905 + .055 * dip + .012 * g + (w - .5) * .05; C = np.stack([c - .030 * np.clip(-dip, 0, 1) - .012, c - .006, c + .012 + .012 * np.clip(-dip, 0, 1)], 2); sp = (g > 2.35).astype(np.float32); C += sp[..., None] * .10
    H.save('snow', C, h, np.clip(.80 + .05 * dip - .45 * blur(sp, .6), .2, 1), .55, np.clip(.94 + .10 * dip, 0, 1), 84)
def ice(N=512):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; r = np.random.default_rng(3); w = noise(N, N, 4, 11, 5); w2 = noise(N, N, 3, 12, 5); milk = np.clip((noise(N, N, 4, 13, 5) - .46) * 4.2, 0, 1)
    def cracks(n, seed, warp):  # edges between cells
        q = np.random.default_rng(seed); p = q.random((n, 2)); X, Y = (x + (w - .5) * warp) % 1, (y + (w2 - .5) * warp) % 1; b1 = np.full((N, N), 9., np.float32); b2 = b1.copy()
        for a, b in p: dx, dy = np.abs(X - a), np.abs(Y - b); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); m = d < b1; b2 = np.where(m, b1, np.minimum(b2, d)); b1 = np.where(m, d, b1)
        return b2 - b1
    big, fine = cracks(9, 21, .30), cracks(46, 22, .14); k1 = np.exp(-(big / .0045) ** 2) + .30 * np.exp(-big / .030); k2 = np.exp(-(fine / .0030) ** 2) * np.clip((noise(N, N, 5, 14, 3) - .42) * 5, 0, 1); bub = np.zeros((N, N), np.float32)
    for _ in range(420): a, b, q = r.random() * N, r.random() * N, r.uniform(.6, 2.2); cv2.circle(bub, (int(a * 16), int(b * 16)), int(q * 16), float(r.uniform(.3, 1)), -1, cv2.LINE_AA, 4)
    bub = blur(bub, .5) * np.clip((w2 - .42) * 4, 0, 1); white = np.clip(.75 * milk + .60 * k1 + .40 * k2 + .5 * bub, 0, 1); streak = noise(N, N, 3, 15, 3); lay = .5 + .5 * np.sin((y * 7 + (w - .5) * 2.6) * math.tau)
    base = hx('#93b9bf') * (1 - w2[..., None]) + hx('#cfe3e4') * w2[..., None]; base = base * (.95 + .07 * lay[..., None]); C = base * (1 - white[..., None] * .8) + hx('#eef8f8') * white[..., None] * .8
    h = w * 10 + w2 * 7 + milk * .8 - k1 * 1.7 - k2 * .8 + blur(np.random.default_rng(9).random((N, N)).astype(np.float32), 1.6) * 1.2; H.save('ice', C, h, np.clip(.20 + .46 * milk + .30 * k1 + .15 * bub, 0, 1), .50, np.clip(1 - .15 * k1, 0, 1), 84)
def nova(N=512):
    """Four pictures of N/2: two log ends, the dial of the clock, white fur."""
    n = N // 2; C = np.zeros((N, N, 3), np.float32); Hh = np.zeros((N, N), np.float32); Rg = np.full((N, N), .88, np.float32); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    for k, (cx, cy, a, b, crk) in enumerate(((.06, -.05, '#a08a6c', '#c9b797', 9), (-.12, .10, '#87765f', '#b5a386', 7))):
        w = noise(n, n, 3, 31 + k, 4, False); d = np.hypot(x - cx, y - cy) * (1 + (w - .5) * .22); ang = np.arctan2(y - cy, x - cx); ring = .5 + .5 * np.sin((d * 15 + (noise(n, n, 2, 41 + k, 3, False) - .5) * 1.6) * math.tau); ring = ring ** 1.5; f = noise(n, n, 50, 51 + k, 2, False); c = hx(a) * (1 - ring[..., None]) + hx(b) * ring[..., None]; c = c * (.86 + .26 * f + .22 * (w - .5))[..., None]; r = np.random.default_rng(61 + k); cr = np.zeros((n, n), np.float32)
        for i in range(crk): t = r.random() * math.tau; L = r.uniform(.35, .95); da = np.abs((ang - t - (d - .3) * r.uniform(-.25, .25) + math.pi) % math.tau - math.pi) * d; cr = np.maximum(cr, np.exp(-(da / (.005 + .016 * d)) ** 2) * r.uniform(.35, 1) * (d < L) * np.clip(d * 6, 0, 1))
        c = c * (1 - .62 * cr[..., None]); edge = np.clip((np.hypot(x, y) - .80) * 5, 0, 1); c = c * (1 - .28 * edge[..., None]); heart = np.exp(-(d / .10) ** 2); c = c * (1 - .35 * heart[..., None]); s = (slice(0, n), slice(k * n, k * n + n)); C[s] = c; Hh[s] = ring * .9 + f * 1.1 - cr * 4
    im = np.zeros((n * 3, n * 3), np.float32); m = n * 3; c0 = m / 2; R = c0 * .96  # dial: painted ring with Roman numerals
    P = lambda r, a: (int((c0 + math.sin(a) * r * R) * 16), int((c0 - math.cos(a) * r * R) * 16))
    for r, w in ((.985, 7), (.52, 6), (.60, 3)): cv2.circle(im, (int(c0 * 16), int(c0 * 16)), int(r * R * 16), 1., w, cv2.LINE_AA, 4)
    for h in range(12):
        t = ('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')[h]; a = h / 12 * math.tau; ws = [dict(I=.040, V=.085, X=.085)[c] for c in t]; o = -sum(ws) / 2
        for ch, w in zip(t, ws):
            q = lambda dx, r: P(r, a + (o + w / 2 + dx) / .78); hi, lo = .93, .66
            for (x0, r0, x1, r1, th) in dict(I=[(0, hi, 0, lo, 13)], V=[(-.030, hi, 0, lo, 13), (.030, hi, 0, lo, 6)], X=[(-.030, hi, .030, lo, 13), (.030, hi, -.030, lo, 6)])[ch]: cv2.line(im, q(x0, r0), q(x1, r1), 1., th, cv2.LINE_AA, 4)
            o += w
        cv2.circle(im, P(.56, a + math.tau / 24), int(5 * 16), 1., -1, cv2.LINE_AA, 4)
    im = cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA); w = noise(n, n, 9, 71, 4, False); chip = np.clip((w - .69) * 9, 0, 1) * .8; C[n:, :n] = (hx('#cdbf9c') * (.80 + .35 * w[..., None])) * (1 - .88 * im[..., None]) + hx('#1d1713') * .88 * im[..., None]; C[n:, :n] = C[n:, :n] * (1 - chip[..., None]) + hx('#3b332c') * chip[..., None]; Rg[n:, :n] = .6; Hh[n:, :n] = -chip * 1.2 + im * .3
    f = np.full((n * 2, n * 2), .62, np.float32); r = np.random.default_rng(8); u = np.full((n * 2, n * 2), .0, np.float32)  # fur: thousands of hairs, combed down
    for i in range(9000):
        px, py = r.random() * n * 2, r.random() * n * 2; a = math.pi / 2 + r.normal(0, .30) + .5 * math.sin(px / 40) * .6; L = r.uniform(22, 52); v = float(.52 + .48 * i / 9000 * r.uniform(.8, 1.05)); q = r.uniform(-.25, .25); pts = [(px, py)]
        for _ in range(4): pts.append((pts[-1][0] + math.cos(a) * L / 4, pts[-1][1] + math.sin(a) * L / 4)); a += q
        cv2.polylines(f, [np.array([[int(c * 16) for c in p] for p in pts], np.int32)], False, v, 1, cv2.LINE_AA, 4)
    f = cv2.resize(f, (n, n), interpolation=cv2.INTER_AREA); g = noise(n, n, 5, 81, 3, False); f = f * (.88 + .22 * g); C[n:, n:] = np.stack([f * 1.02, f * .995, f * .94], 2) + .03; Hh[n:, n:] = f * 7; Rg[n:, n:] = .95
    H.save('nova', C, Hh, Rg, .9, None, 86)
if __name__ == '__main__':
    for n in WANT or ['snow', 'ice', 'nova']: globals()[n]()

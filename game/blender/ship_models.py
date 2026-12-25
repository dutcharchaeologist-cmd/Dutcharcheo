"""Builds the three ships. Usage: python ship_models.py <jacht|snauw|spiegel> <out.glb> [preview.png]
The hull formulas are the same as in js/ships.js, so walking, hits and cannon positions line up."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ships.json')))

class Hull:
    def __init__(s, t):
        d = s.d = DATA[t]; s.t = t; s.L, s.B, s.dr, s.bul, s.Z = d['L'], d['B'], d['draft'], d['bul'], d['zones']; s.my = next(q for q in s.Z if q['z1'] > 0 and q['z0'] < 0)['y']; s.k = s.B / 10; s.ramps = []
        for i in range(1, len(s.Z)):
            a, b = s.Z[i - 1], s.Z[i]; dh = a['y'] - b['y']; ln = abs(dh) * .95 + .3; zc = b['z0']; x = s.half(zc, max(a['y'], b['y'])) * .56
            for q in (-1, 1): s.ramps.append(dict(x=q * x, z0=zc if dh > 0 else zc - ln, z1=zc + ln if dh > 0 else zc, y0=a['y'], y1=b['y']))
        s.RW = .42 if t == 'jacht' else .55
    def deck(s, z): return next((q['y'] for q in s.Z if z < q['z1']), s.Z[-1]['y'])
    def sdeck(s, z):
        y = s.Z[0]['y']
        for q in s.Z[1:]: y = lerp(y, q['y'], ss((z - q['z0'] + 1.1) / 2.2))
        return y
    def sheer(s, u): return s.sdeck((u - .5) * s.L) + s.bul + .5 * clamp((u - .72) / .28, 0, 1) ** 2 * s.bul + .35 * clamp((.3 - u) / .3, 0, 1) ** 2 * s.bul
    def plan(s, u): return s.B / 2 * (lerp(s.d['sternW'], 1, ss(u / .42)) if u < .42 else 1) * (max(0, 1 - ((u - .52) / .48) ** 2.7) ** .6 if u > .52 else 1)
    def pt(s, u, y):
        S = s.sheer(u); k = -s.dr; v = clamp((y - k) / (S - k), 0, 1); vm = (s.dr + .35) / (S + s.dr); st = ss((.3 - u) / .3); bw = ss((u - .62) / .38)
        w = math.sin(v / vm * math.pi / 2) ** (lerp(.5, 1.5, st) + bw * .55) if v < vm else 1 - lerp(.13, .24, st) * ((v - vm) / (1 - vm)) ** 1.5
        return V(s.plan(u) * w, y, (u - .5) * s.L - (1 - v) ** 1.9 * s.L * .13 * bw - y * .1 * st)
    def half(s, z, y): return s.pt(clamp(z / s.L + .5, 0, 1), y).x
    def nrm(s, u, y):
        e = .004; a, b = s.pt(min(1, u + e), y), s.pt(max(0, u - e), y); S = s.sheer(u); c, d = s.pt(u, min(S, y + .05)), s.pt(u, max(-s.dr, y - .05)); n = (c - d).cross(a - b)
        if n.x < 0: n = -n
        n = n.normalized() if n.length > 1e-6 else V(0, 0, 1)
        if u > .985: n = n.lerp(V(.25, 0, 1).normalized(), ss((u - .985) / .015)).normalized()
        return n
    def surf(s, u, y, off=0, side=1): p = s.pt(u, y) + s.nrm(u, y) * off; return V(p.x * side, p.y, p.z)

# ----- carved work of De Zeven Provincien: a picture and the height map that belongs to it (photo/) -----
class Carve:
    def __init__(s, n):
        from PIL import Image
        i = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo', n + '_h.webp')).convert('L'); s.h = np.asarray(i, np.float32) / 255; s.H, s.W = s.h.shape
    def __call__(s, u, v):  # v = 0 at the bottom
        x, y = (u % 1) * (s.W - 1), clamp(1 - v, 0, 1) * (s.H - 1); a, b = int(x), int(y); c, d = min(a + 1, s.W - 1), min(b + 1, s.H - 1); p, q = x - a, y - b; h = s.h; return float((h[b, a] * (1 - p) + h[b, c] * p) * (1 - q) + (h[d, a] * (1 - p) + h[d, c] * p) * q)
def relief(K, fn, nu, nv, mat, out, uv):
    """A grid with exact picture coordinates. fn(i, j) and uv(i, j) run from 0 to 1."""
    o, f0 = len(K.v), len(K.f); K.grid(fn, nu, nv, mat, out)
    for q in range(f0, len(K.f)): K.uv[q] = [uv(((k - o) % (nu + 1)) / nu, ((k - o) // (nu + 1)) / nv) for k in K.f[q]]
un = lambda i: i if i < .5 else .5 + (1 - (1 - (i - .5) * 2) ** 1.55) * .5
def build(t):
    H = Hull(t); K = Kit({'jacht': 3, 'snauw': 5, 'spiegel': 7}[t]); k, L, B, bul, my = H.k, H.L, H.B, H.bul, H.my; Lh = L / 2; big = t == 'spiegel'; r = K.r; gz = H.d['gunZ']
    up = lambda u: H.sheer(u) - bul * 1.12; port = lambda s: (lambda p: V(s, .15, 0))
    # ---------- planking: every strake is its own strip with a groove along the edges ----------
    def strake(y0, y1, mat, u0=0, u1=1, n=40, off=0, side=1, var=1, pf=((0, -.03), (.07, 0), (.93, 0), (1, -.03))):
        def f(i, j):
            u = lerp(u0, u1, i); a, b = pf[round(j * (len(pf) - 1))]; return H.surf(u, lerp(y0(u), y1(u), a), b + off, side)
        o = r.random() * 9; K.grid(f, n, len(pf) - 1, mat, port(side), var, lambda i, j, p: (p.z / 2 + o, pf[round(j * (len(pf) - 1))][0] * .16 + o * .37))
    def planks(y0, y1, n, mat, seg, skip=None):
        for s in (1, -1):
            for q in range(n):
                a = (lambda q: lambda u: lerp(y0(u), y1(u), q / n))(q); b = (lambda q: lambda u: lerp(y0(u), y1(u), (q + 1) / n))(q); cuts = [0]; z = r.uniform(.25, 1) * seg / L
                while z < 1 - .4 * seg / L: cuts.append(z); z += seg / L * r.uniform(.85, 1.15)
                cuts.append(1)
                for i in range(len(cuts) - 1): strake(a, b, mat, cuts[i], cuts[i + 1], max(3, round((cuts[i + 1] - cuts[i]) * 46)), 0, s, r.uniform(.80, 1.12))
    planks(lambda u: -H.dr, lambda u: .1, 3, 'bottom', 9); nst = {'jacht': 4, 'snauw': 6, 'spiegel': 9}[t]; br = H.Z[1]['z0'] / L + .5 if t != 'spiegel' else H.Z[2]['z0'] / L + .5
    base = lambda u: min(up(u), my - .12 * bul + clamp((br - u) / br, 0, 1) ** 2 * (H.Z[0]['y'] - my) * .30 + clamp((u - .8) / .2, 0, 1) ** 2 * .45 * k)
    planks(lambda u: .1, base, nst, 'oak', 6); hs = .34; nx = math.ceil(max(up(i / 60) - base(i / 60) for i in range(61)) / hs)
    for q in range(nx):  # upper strakes, cut off by the painted band
        lo, hi = (lambda q: lambda u: min(up(u), base(u) + q * hs))(q), (lambda q: lambda u: min(up(u), base(u) + (q + 1) * hs))(q); on = [i / 90 for i in range(91) if up(i / 90) - base(i / 90) > q * hs + .02]
        for a, b in ((min([u for u in on if u < .5], default=None), max([u for u in on if u < .5], default=None)), (min([u for u in on if u >= .5], default=None), max([u for u in on if u >= .5], default=None))):
            if a is None: continue
            a, b = max(0, a - .012), min(1, b + .012); c = lerp(a, b, r.uniform(.35, .65))
            for s in (1, -1): strake(lo, hi, 'oak', a, c, max(4, round((c - a) * 60)), 0, s, r.uniform(.8, 1.1)); strake(lo, hi, 'oak', c, b, max(4, round((b - c) * 60)), 0, s, r.uniform(.8, 1.1))
    # painted upper works in three strakes; the middle one is open at the gun ports
    ph = .52 if t == 'jacht' else .62; f0 = (.2 + .12 * bul) / (1.12 * bul); f1 = min(.93, (.2 + ph + .12 * bul) / (1.12 * bul)); yy = lambda f: (lambda u: lerp(up(u), H.sheer(u), f)); pw = .36 if t != 'jacht' else .3
    ports = [((z - pw) / L + .5, (z + pw) / L + .5) for z in gz]; spans = []; a = 0
    for p in ports: spans.append((a, p[0])); a = p[1]
    spans.append((a, 1))
    for s in (1, -1):
        strake(yy(0), yy(f0), 'paint', 0, 1, 46, 0, s, .98); strake(yy(f1), yy(1), 'paint', 0, 1, 46, 0, s, 1.0)
        for a, b in spans: strake(yy(f0), yy(f1), 'paint', a, b, max(2, round((b - a) * 46)), 0, s, 1.04)
        # inside of the bulwark
        for q in H.Z:
            z0, z1 = max(q['z0'], -Lh + .15), min(q['z1'], Lh - .5); y = q['y']; ii = [(z0, z1)]
            if y == my: e = [z0] + [c for z in gz for c in (z - pw, z + pw)] + [z1]; ii = [(e[i], e[i + 1]) for i in range(0, len(e), 2)]
            fr = (lambda f: lambda u: lerp(up(u), H.sheer(u), f))
            def inner(za, zb, lo, hi, n):
                K.grid(lambda i, j: (lambda u: H.surf(u, lerp(lo(u), hi(u), j), -.17, s))(lerp(za, zb, i) / L + .5), n, 2, 'inner', V(-s, 0, 0), 1, lambda i, j, p: (p.z / 2, p.y / 1.5))
            if y == my:
                inner(z0, z1, lambda u: y - .05, fr(f0), 24); inner(z0, z1, fr(f1), fr(1), 24)
                for a, b in ii: inner(a, b, fr(f0), fr(f1), max(2, round((b - a) * 1.6)))
            else: inner(z0, z1, lambda u: y - .05, fr(1), 12)
            z = z0 + .5
            while z < z1 - .3:
                if y != my or all(abs(z - g) > pw + .18 for g in gz):
                    u = z / L + .5; top = H.sheer(u) - .04; p = H.surf(u, y + .1, -.24, s); q2 = H.surf(u, top, -.23, s); K.box(.15, (q2 - p).length + .1, .15, 'inner', Matrix.Translation((p + q2) / 2) @ V(0, 1, 0).rotation_difference(q2 - p).to_matrix().to_4x4(), .02, .82)
                z += .92 if t != 'jacht' else .8
        # port frames, lids
        for z in gz:
            u = z / L + .5; y0, y1 = yy(f0)(u), yy(f1)(u); m = V(0, 0, 0); hx = H.half(z, (y0 + y1) / 2); an = s * math.atan2(H.half(z - .5, my + .5) - H.half(z + .5, my + .5), 1); X = s * (hx - .085)
            for dy in (y0, y1): K.box(.22, .06, pw * 2 + .1, 'dark', T(X, dy, z, 0, an, 0), .012)
            for dz in (-pw, pw): K.box(.22, y1 - y0, .06, 'dark', T(X, (y0 + y1) / 2, z + dz, 0, an, 0), .012)
            lid = T(s * (hx + .05), y1 + .03, z, 0, an, 0) @ T(0, 0, 0, 0, 0, s * .28) @ T(s * .27, 0, 0); K.box(.52, .05, pw * 2 - .02, 'paint', lid @ T(0, .025), .012); K.box(.5, .03, pw * 2 - .05, 'red', lid @ T(0, -.015), .008)
            for dz in (-.17, .17): K.box(.42, .02, .05, 'iron', lid @ T(-s * .04, .06, dz), .005)
            K.rod(lid @ V(s * .2, .03, 0), H.surf(u, H.sheer(u) - .02, .04, s), .012, 'rope', n=4)
    # wales, mouldings, cap rail
    def band(yf, h, th, mat, n=52, pf=None, u0=0, u1=1, var=1):
        pf = pf or ((.5, -.02), (.5, th * .7), (.34, th), (-.34, th), (-.5, th * .7), (-.5, -.02))
        for s in (1, -1): o = r.random() * 9; K.grid(lambda i, j: (lambda u, q: H.surf(u, yf(u) + q[0] * h, q[1], s))(un(lerp(u0, u1, i)), pf[round(j * (len(pf) - 1))]), n, len(pf) - 1, mat, port(s), var, lambda i, j, p: (p.z / 2 + o, j * .2 + o))
    rnd = ((.5, -.02), (.42, .6), (.18, 1), (-.18, 1), (-.42, .6), (-.5, -.02)); rd = lambda th: tuple((a, b * th if b > 0 else b) for a, b in rnd)
    if big:
        for yw, hw in ((.26, .26), (.60, .24), (1.60, .23), (1.90, .22), (2.80, .18)): band(lambda u, yw=yw: yw + .42 * (u - .45) ** 2 * 2.2, hw, .10, 'dark')
        gunports(K, H)
    else:
        band(lambda u: .75 * k + .25 + .3 * u * u, .24 * k + .07, .085, 'dark')
        if t != 'jacht': band(lambda u: 1.55 * k + .45 + .35 * u * u, .2 * k + .07, .085, 'dark')
    band(up, .13, .085, 'gold', pf=rd(.085)); band(lambda u: H.sheer(u) - .13, .06, .05, 'gold', pf=rd(.05))
    for s in (1, -1):
        cr = [(-.27, -.03), (-.27, .05), (-.24, .08), (.07, .08), (.10, .05), (.10, -.03), (-.27, -.03)]
        def cap(i, j):
            u = un(i); o, y = cr[round(j * 6)]; p = H.surf(u, H.sheer(u), 0, s); n = H.nrm(u, H.sheer(u)); n = V(n.x * s, 0, n.z).normalized(); return p + n * o + V(0, y + .02, 0)
        K.grid(cap, 56, 6, 'dark' , lambda c: V(0, 1, 0), 1.25, lambda i, j, p: (p.z / 2, j * .3))
    # carved scrollwork along the painted band aft and at the bow
    def scroll(u, y, s, h, d):
        pts = []
        for i in range(23): a = i / 22 * 9.2; R = h * (.10 + .40 * i / 22); pts.append((d * math.cos(a + 2.2) * R, math.sin(a + 2.2) * R))
        x, yv = pts[-1]
        for i in range(1, 7): pts.append((x + d * h * .95 * i / 6, yv * (1 - i / 6) - h * .25 * math.sin(i / 6 * 3.1)))
        K.tube([H.surf(clamp(u + a / L, .002, .998), y(u) + b, .035, s) for a, b in pts], lambda q: h * (.055 + .04 * math.sin(q * 3.1)), 'gold', 5, var=1)
        K.ball(h * .11, 'gold', Matrix.Translation(H.surf(u, y(u), .04, s)), 6)
    if big:  # carved and gilded panels along the poop and the quarterdeck
        C = Carve('zp_band')
        for a, b in ((-18.75, -13.75), (-12.7, -7.3)):
            for s in (1, -1): n = round((b - a) * 13); relief(K, lambda i, j: (lambda u: H.surf(u, lerp(H.sheer(u) - .98, H.sheer(u) - .16, j), .03 + .10 * C(lerp(a, b, i) / 2.0 * s, j), s))(lerp(a, b, i) / L + .5), n, 13, 'zp_band', V(s, 0, 0), lambda i, j: (lerp(a, b, i) / 2.0 * s, j))
    hb = bul * .62; mid = lambda u: H.sheer(u) - bul * .56
    zz = -Lh + 1.1
    while zz < Lh - 1.4:
        u = zz / L + .5
        if (not big or zz > -6.9) and all(abs(zz - g) > 1.0 for g in gz) and (zz < min(gz) - .9 or zz > max(gz) + .9 or t == 'jacht'):
            for s in (1, -1): scroll(u, mid, s, hb * .8, -1 if zz < 0 else 1)
        elif zz < 0 or t == 'spiegel':
            pass
        zz += hb * 1.75
    # ---------- decks ----------
    for n, q in enumerate(H.Z):
        z0, z1, y = q['z0'], min(q['z1'], Lh - .3), q['y']; nz = max(4, round((z1 - z0) / .7)); z0 += .02 if n else .05 - y * .1
        K.grid(lambda i, j: V((i * 2 - 1) * max(.02, H.half(lerp(z0, z1, j), y + .02) - .15), y, lerp(z0, z1, j)), 14, nz, 'deck', V(0, 1, 0), 1, lambda i, j, p: (p.z / 3, p.x / 1.6))
        for s in (1, -1): K.grid(lambda i, j: (lambda z, w: V(s * (max(.05, H.half(z, y + .05) - .16) - (.2 if w > 1 else 0)), y + (.09 if w < 2 else 0), z) if w < 3 else V(0, 0, 0))(lerp(z0, z1, i), round(j * 2)), nz, 2, 'dark', V(-s, 1, 0), 1.3)
    # bulkheads between decks: vertical boards, posts, door, windows, beam
    for n in range(len(H.Z) - 1):
        a, b = H.Z[n], H.Z[n + 1]; aft = a['y'] > b['y']; hi, lo = max(a['y'], b['y']), min(a['y'], b['y']); z = b['z0']; f = 1 if aft else -1; w = H.half(z, lo + .1) - .17; hgt = hi - lo; nb = round(w * 2 / .26); rx = abs(next(q['x'] for q in H.ramps if abs(q['z0' if aft else 'z1'] - z) < .02))
        for i in range(nb): x = lerp(-w, w, (i + .5) / nb); K.box(w * 2 / nb - .012, hgt, .06, 'oak', T(x, lo + hgt / 2, z - f * .02), .012, r.uniform(.85, 1.1), grain=1)
        K.box(w * 2 + .2, .16, .16, 'gold', T(0, hi - .09, z + f * .03), .03); K.box(w * 2 + .24, .1, .3, 'dark', T(0, hi + .0, z + f * .03), .02, 1.3)
        dh = min(1.6, hgt - .22); dw = .42 if t == 'jacht' else .5
        if hgt > .9:
            K.box(dw * 2 + .16, dh + .08, .08, 'dark', T(0, lo + dh / 2 + .04, z + f * .03), .015, 1.4)
            K.box(dw * 2, dh, .08, 'paint', T(0, lo + dh / 2, z + f * .055), .015)
            for dy in ((.28, .72) if dh > 1.2 else (.5,)): K.box(dw * 1.4, dh * (.32 if dh > 1.2 else .62), .06, 'paint', T(0, lo + dh * dy, z + f * .085), .03, .85)
            K.ball(.035, 'gold', T(dw * .75, lo + dh * .5, z + f * .13), 8)
            for dy in (.2, .8): K.box(.3, .04, .02, 'iron', T(-dw + .16, lo + dh * dy, z + f * .11), .005)
        if hgt > 1.3:
            for s in (1, -1):
                x = s * lerp(dw, w, .5 if w - dw > 2.2 else .45)
                if abs(abs(x) - rx) < H.RW + .3 and w > 3: x = s * (rx + H.RW + .75)
                if abs(x) < w - .35: window(K, T(x, lo + hgt * .56, z + f * .05, 0, 0 if f > 0 else math.pi), .62, .66)
        # balustrade
        X = rx - H.RW - .1; zr = z - f * .1; K.box(X * 2 + .1, .09, .14, 'dark', T(0, hi + .86, zr), .025, 1.3)
        nn = max(4, round(X * 2 / .3))
        for i in range(nn + 1): K.lathe([(.05, 0), (.05, .07), (.03, .1), (.055, .3), (.03, .52), (.03, .62), (.05, .68), (.05, .82)], 6, 'paint' if i % 4 else 'gold', T(lerp(-X, X, i / nn), hi, zr))
        for s in (1, -1):
            x0, x1 = rx + H.RW + .1, H.half(z, hi + .3) - .2
            if x1 - x0 > .3:
                K.box(x1 - x0, .09, .14, 'dark', T(s * (x0 + x1) / 2, hi + .86, zr), .025, 1.3)
                for i in range(max(2, round((x1 - x0) / .3)) + 1): K.lathe([(.05, 0), (.03, .1), (.055, .3), (.03, .55), (.05, .82)], 6, 'paint', T(s * lerp(x0, x1, i / max(2, round((x1 - x0) / .3))), hi, zr))
    for q in H.ramps:
        dy = q['y1'] - q['y0']; dz = q['z1'] - q['z0']; n = max(3, round(abs(dy) / .24)); an = math.atan2(-dy, dz); ln = math.hypot(dy, dz)
        for i in range(n): e = (i + .5) / n; K.box(H.RW * 1.75, .055, dz / n * 1.12, 'deck', T(q['x'], lerp(q['y0'], q['y1'], e) - .02, lerp(q['z0'], q['z1'], e)), .012, r.uniform(.85, 1.05), grain=0)
        for s in (1, -1):
            c = T(q['x'] + s * (H.RW * .93), (q['y0'] + q['y1']) / 2 - .06, (q['z0'] + q['z1']) / 2, an); K.box(.07, .26, ln + .1, 'dark', c, .015, 1.5)
            for e in (.06, .94): K.lathe([(.05, 0), (.05, .08), (.032, .12), (.05, .4), (.032, .78), (.06, .84), (.05, .92), (.0, .95)], 7, 'paint', T(q['x'] + s * H.RW * .93, lerp(q['y0'], q['y1'], e), lerp(q['z0'], q['z1'], e)))
            K.tube([V(q['x'] + s * H.RW * .93, lerp(q['y0'], q['y1'], lerp(.06, .94, e)) + .8 - math.sin(e * 3.14) * .1, lerp(q['z0'], q['z1'], lerp(.06, .94, e))) for e in [i / 6 for i in range(7)]], .022, 'rope', 6)
    stern(K, H, t); bow(K, H, t); rig(K, H, t); fittings(K, H, t)
    return K, H

def gunports(K, H):
    """Two gun decks: black openings, red lids thrown up, the muzzles run out."""
    L, r = H.L, K.r; row = lambda y0: lambda u: y0 + .42 * (u - .45) ** 2 * 2.2
    for yf, z0, z1, n, sz in ((row(1.12), -15.9, 13.9, 15, .30), (row(2.36), -14.8, 12.9, 14, .27)):
        for q in range(n):
            z = lerp(z0, z1, q / (n - 1)); u = z / L + .5; y = yf(u)
            for s in (1, -1):
                p = H.surf(u, y, 0, s); m = H.nrm(u, y); m = V(m.x * s, m.y, m.z).normalized(); f = H.surf(min(1, u + .01), y, 0, s) - H.surf(u - .01, y, 0, s); f.normalize(); up = m.cross(f) * (1 if s > 0 else -1); up = up if up.y > 0 else -up; R = Matrix((( *f, 0), (*up, 0), (*m, 0), (0, 0, 0, 1))).transposed(); M = Matrix.Translation(p) @ R  # x forward, y up, z out
                K.box(sz * 2, sz * 2, .05, 'black', M @ T(0, 0, .012), 0)
                for e in (1, -1): K.box(.07, sz * 2 + .16, .09, 'dark', M @ T(e * (sz + .035), 0, .03), .012, 1.3); K.box(sz * 2 + .16, .07, .09, 'dark', M @ T(0, e * (sz + .035), .03), .012, 1.3)
                D = M @ T(0, sz + .06, .13, .34 + r.uniform(-.07, .07)); K.box(sz * 2 + .02, sz * 2, .07, 'oak', D @ T(0, sz * .98, -.02 + .035), .012, .9); K.box(sz * 2 - .04, sz * 2 - .06, .03, 'red', D @ T(0, sz * .98, .062), .008)
                for e in (1, -1): K.box(.05, sz * 1.5, .02, 'iron', D @ T(e * sz * .55, sz * .8, -.03), .004); K.rod(D @ V(e * sz * .6, sz * 1.8, .05), M @ V(e * sz * .6, sz + .62, .03), .011, 'rope', n=3)
                G = M @ T(0, -.03, 0, math.pi / 2 - .02); K.lathe([(.0, .04), (.135, .04), (.118, .34), (.108, .50), (.135, .53), (.14, .60), (.115, .62), (.062, .62), (.055, .45)], 9, 'iron', G); K.lathe([(.058, .52), (0, .52)], 9, 'black', G)

def window(K, M, w, h, lights=(3, 3), frame='gold'):
    """Leaded window facing +z of M."""
    K.box(w, h, .03, 'glass', M, 0, 1)
    for s in (1, -1): K.box(.08, h + .14, .11, frame, M @ T(s * (w / 2 + .02), 0, .02), .02); K.box(w + .16, .08, .13, frame, M @ T(0, s * (h / 2 + .02), .02), .02)
    for i in range(1, lights[0]): K.box(.022, h, .03, 'dark', M @ T(lerp(-w / 2, w / 2, i / lights[0]), 0, .025), .004)
    for i in range(1, lights[1]): K.box(w, .022, .03, 'dark', M @ T(0, lerp(-h / 2, h / 2, i / lights[1]), .025), .004)

def column(K, p, h, r, mat='gold', n=8): K.lathe([(r * 1.5, 0), (r * 1.5, .08 * h), (r * 1.1, .1 * h), (r * 1.15, .3 * h), (r * .8, .86 * h), (r * 1.3, .89 * h), (r * 1.6, .97 * h), (r * 1.6, h)], n, mat, Matrix.Translation(p))
def face(K, M, s):  # carved mask with curls
    K.ball(.16 * s, 'gold', M @ T(0, 0, 0, s=(1, 1.2, .8)), 10); K.ball(.045 * s, 'gold', M @ T(0, -.02 * s, .13 * s), 6)
    for q in (1, -1):
        K.ball(.03 * s, 'gold', M @ T(q * .06 * s, .05 * s, .115 * s), 6); 
        for a, b in ((.15, .1), (.18, -.02), (.15, -.14), (.08, .18)): K.ball(.075 * s, 'gold', M @ T(q * a * s, b * s, 0), 7)

def stern(K, H, t):
    k, L = H.k, H.L; S0 = H.sheer(0); ta = H.d['taff']; big = t == 'spiegel'; y0 = .35 if t == 'jacht' else .9 * k + .3; rake = lambda y: H.pt(0, clamp(y, 0, S0)).z - max(0, y - S0) * .14 - .04; w0 = H.pt(0, S0).x + .03
    wAt = lambda y: H.pt(0, y).x + .03 if y <= S0 else w0 * max(0, 1 - ((y - S0) / ta) ** (7 if big else 2.4)) ** .5
    yT = {'jacht': 1.86, 'snauw': 3.2, 'spiegel': 5.2}[t]; top = S0 + ta; B = V(0, 0, -1)
    K.grid(lambda i, j: (lambda y: V((1 - i * 2) * wAt(y), y, rake(y)))(lerp(top - .002, yT, j ** .8)), 16, 16, 'stern', B, 1, None)
    # exact 0..1 uv for the painted panel
    o = sum(1 for m in K.m if K.mats[m] == 'stern'); n = len(K.f)
    for q in range(n - o, n): K.uv[q] = [((1 - K.v[i].x / (w0 * 1.02)) / 2, (K.v[i].y - yT) / (top - yT)) for i in K.f[q]]
    if big:  # lions, crown and coats of arms stand out of the wood; the flat painting behind it serves the other designs
        C = Carve('zp_spiegel'); tp = top - .03; fy = lambda j: lerp(yT + .04, tp, j); ux = lambda x: (1 - x / (w0 * 1.0)) / 2; vy = lambda y: (y - yT) / (top - yT)
        relief(K, lambda i, j: (lambda y: (lambda x: V(x, y, rake(y) - .05 - .40 * C(ux(x), vy(y)) ** .9))((1 - i * 2) * wAt(y) * .985))(fy(j)), 130, 74, 'zp_spiegel', B, lambda i, j: (ux((1 - i * 2) * wAt(fy(j)) * .985), vy(fy(j))))
        D = Carve('zp_band'); relief(K, lambda i, j: (lambda y: (lambda x: V(x, y, rake(y) - .10 - .17 * D((1 - x / 3.0) / 2, j)))((1 - i * 2) * wAt(y)))(lerp(1.66, 2.94, j)), 132, 26, 'zp_band', B, lambda i, j: ((1 - (1 - i * 2) * wAt(lerp(1.66, 2.94, j)) / 3.0) / 2, j))
        for sx in (1, -1): K.box(.62, .5, .06, 'black', T(sx * 1.55, .86, rake(.86) - .05), 0); K.box(.60, .52, .07, 'red', T(sx * 1.55, 1.24, rake(1.2) - .30, -1.15), .01); K.box(.78, .08, .12, 'dark', T(sx * 1.55, .57, rake(.6) - .07), .012); [K.box(.08, .62, .12, 'dark', T(sx * 1.55 + e * .35, .86, rake(.86) - .07), .012) for e in (1, -1)]
    nl = max(3, round((yT - y0) / .3))
    for q in range(nl): a, b = lerp(y0, yT, q / nl), lerp(y0, yT, (q + 1) / nl); pf = ((0, .03), (.06, 0), (.94, 0), (1, .03)); K.grid(lambda i, j: (lambda e: (lambda y: V((1 - i * 2) * wAt(y), y, rake(y) + e[1]))(lerp(a, b, e[0])))(pf[round(j * 3)]), 10, 3, 'paint', B, K.r.uniform(.88, 1.06), lambda i, j, p: (p.x / 2, pf[round(j * 3)][0] * .16 + q * .3))
    nb = max(3, round((y0 + H.dr) / .4))
    for q in range(nb): a, b = lerp(-H.dr, y0, q / nb), lerp(-H.dr, y0, (q + 1) / nb); pf = ((0, .03), (.06, 0), (.94, 0), (1, .03)); K.grid(lambda i, j: (lambda e: (lambda y: V((1 - i * 2) * max(.02, H.pt(0, y).x), y, H.pt(0, max(0, y)).z + e[1]))(lerp(a, b, e[0])))(pf[round(j * 3)]), 8, 3, 'oak' if b > .1 else 'bottom', B, K.r.uniform(.82, 1.05), lambda i, j, p: (p.x / 2, pf[round(j * 3)][0] * .16 + q * .3))
    # arch, corner posts, cornices
    arch = [(lambda a: (lambda y: V(math.cos(a) * w0, y, rake(y) - .04))(S0 + abs(math.sin(a)) ** .83 * ta))(i / 24 * math.pi) for i in range(25)]; K.tube(arch, .1 * k + .035, 'gold', 8); K.tube([p + V(0, -.02, .1) for p in arch], .06 * k + .03, 'dark', 6)
    for s in (1, -1):
        K.tube([V(s * wAt(y), y, rake(y) - .03) for y in [lerp(y0, S0, i / 8) for i in range(9)]], .09 * k + .035, 'gold', 8)
        # corner figure
        y = yT - .1; p = V(s * (wAt(S0 - .2) - .02), y, rake(y) - .10 * k - .05); hh = S0 - yT + .1; K.lathe([(.05, 0), (.10 * k + .05, .12 * hh), (.08 * k + .04, .3 * hh), (.15 * k + .05, .55 * hh), (.13 * k + .05, .72 * hh), (.06 * k + .02, .8 * hh)], 8, 'gold', Matrix.Translation(p)); face(K, T(p.x, p.y + hh * .9, p.z - .03, 0, math.pi, 0), 1.1 * k + .35)
    def cornice(y, h, d):
        w = wAt(y) + .05; z = rake(y); K.box(w * 2, h, d, 'gold', T(0, y, z - d * .3), .025, seg=2, cut=6); K.box(w * 2 + .08, h * .4, d * 1.25, 'dark', T(0, y + h * .62, z - d * .3), .012, 1.4, cut=6)
        for i in range(max(8, round(w * 2 / .22))): K.box(.09, h * .55, .07, 'gold', T(lerp(-w + .1, w - .1, i / (max(8, round(w * 2 / .22)) - 1)), y - h * .72, z - d * .42), .012)
    rows = {'jacht': [(.98, .52, 4)], 'snauw': [(2.28, .80, 4)], 'spiegel': [(4.08, 1.0, 7)]}[t]; cornice(yT, .13, .2); cornice(y0 + .08, .13, .18)
    if big: cornice(3.02, .15, .22)
    for yc, h, n in rows:
        w = wAt(yc); st = w * 2 / (n + .12); ww = st * .56
        for i in range(n): window(K, T(lerp(-w + st * .56, w - st * .56, i / (n - 1)), yc, rake(yc) - .06, 0, math.pi, 0), ww, h, (3, 4))
        for i in range(n + 1): x = lerp(-w + .1, w - .1, i / n); column(K, V(x, yc - h * .62, rake(yc) - .1), h * 1.24, .05 * k + .02)
    if big:  # gallery rail under the upper windows
        for i in range(19): x = lerp(-1, 1, i / 18) * (wAt(3.2) - .05); K.lathe([(.05, 0), (.03, .05), (.055, .16), (.03, .3), (.05, .36)], 6, 'gold', T(x, 3.12, rake(3.1) - .34))
        K.box(wAt(3.2) * 2 + .1, .07, .12, 'dark', T(0, 3.5, rake(3.1) - .34), .015, 1.4, cut=4); K.box(wAt(3.1) * 2 + .1, .08, .36, 'dark', T(0, 3.09, rake(3.1) - .2), .015, 1.4, cut=4)
        for s in (1, -1):  # quarter galleries
            z = -H.L / 2 + 2.15; x = H.half(z, 4.4); M = T(s * (x - .10), 2.55, z, 0, s * math.pi / 2, 0, 1.42); pr = [(0, -.5), (.25, -.42), (.5, -.12), (.62, 0), (.62, 1.5), (.74, 1.55), (.74, 1.66), (.6, 1.72), (.62, 2.0), (.4, 2.35), (.16, 2.55), (.06, 2.9), (0, 2.95)]; K.lathe(pr, 14, 'paint', M @ T(0, 0, 0, 0, 0, 0, (1.25, 1, .8)))
            for y, rr in ((0, .63), (1.6, .76)): K.torus(rr, .06, 'gold', M @ T(0, y, 0, 0, 0, 0, (1.25, 1, .8)), 16, 6)
            K.ball(.1, 'gold', M @ T(0, 2.98, 0), 8); [K.tube([M @ V(math.sin(a) * rr * 1.25, y, math.cos(a) * rr * .8) for rr, y in ((.60, 1.74), (.63, 2.0), (.41, 2.35), (.17, 2.56), (.07, 2.9))], .035, 'gold', 5) for a in (-1.2, -.6, 0, .6, 1.2)]; [column(K, M @ V(math.sin(a) * .80, .22, math.cos(a) * .51), .85, .045) for a in (-1.35, -.48, .48, 1.35)]
            for a in (-.95, 0, .95): window(K, M @ T(math.sin(a) * .78, .8, math.cos(a) * .5, 0, a, 0), .46, .95, (2, 4))
    face(K, T(0, top + .06, rake(top) - .12, 0, math.pi, 0), 1.0 if big else 1.6 * k + .4)
    for s in (1, -1):  # volutes on the arch
        for c, q in ((.62, 1), (.94, .8)): p = arch[round(12 + s * 12 * c)]; K.tube([p + V(s * math.cos(a) * .26 * q * k * (1 - i / 20), .1 + math.sin(a) * .26 * q * k * (1 - i / 20), -.05) for i in range(16) for a in [i * .5]], .05 * k + .015, 'gold', 5)
    if big:
        pass
    # lanterns: five on the flagship, the middle one is the largest
    for i in range(5 if big else 1):
        x = (i - (2 if big else 0)) * (1.35 if i in (1, 3) else 1.95); y = S0 + ta * (.82 if x else 1) + .12; z = rake(y) - .42; s = .5 + k / 2
        if big: x, y, z, s = ((3.95, S0 - .55, rake(S0) - .25, 1.15), (1.18, top + .28, rake(top) - .55, 1.05), (0, top + .52, rake(top) - .62, 1.65), (-1.18, top + .28, rake(top) - .55, 1.05), (-3.95, S0 - .55, rake(S0) - .25, 1.15))[i]
        if abs(x) > 3: K.tube([V(x * .84, y - .30, z + .15), V(x * .95, y - .28, z + .05), V(x, y + .04, z)], .05, 'gold', 6); K.ball(.10, 'gold', T(x * .84, y - .3, z + .15), 7)
        else: K.tube([V(x, y - .35, z + .42), V(x, y - .2, z + .12), V(x, y + .06, z)], .035, 'iron', 6)
        M = T(x, y + .1, z, s=s)
        K.lathe([(.06, -.12), (.2, 0), (.24, .05), (.2, .08)], 6, 'gold', M); K.lathe([(.17, .08), (.25, .62)], 6, 'lamp', M); K.lathe([(.29, .6), (.31, .66), (.2, .78), (.08, .9), (.05, 1.0), (.07, 1.06), (0, 1.1)], 6, 'gold', M)
        for a in range(6): c = a / 6 * math.tau; K.rod(M @ V(math.cos(c) * .185, .08, -math.sin(c) * .185), M @ V(math.cos(c) * .265, .62, -math.sin(c) * .265), .018, 'gold', n=4)
    # rudder and flagstaff
    z = H.pt(0, 0).z; K.poly([(0, -H.dr), (-.75 * k - .4, -H.dr), (-.6 * k - .3, .4), (-.3 * k - .15, y0 + .5), (0, y0 + .5)], .14 * k + .05, 'oak', Matrix.Translation((0, 0, z - .03)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), .02, .8, grain=1)
    for q in (.0, .5, 1.0): y = lerp(-H.dr * .7, y0, q); K.box(.14 * k + .1, .07, .6 * k + .3, 'iron', T(0, y, z - .22 * k - .12), .01)
    e = {'jacht': 2.4, 'snauw': 3.4, 'spiegel': 5}[t]; q = {'jacht': .6, 'snauw': .8, 'spiegel': 1.2}[t]; K.rod(V(0, S0 + ta - .5, rake(top) + .14), V(0, S0 + ta + e, rake(S0) - q), .06 + .03 * k, 'spar', .03); K.ball(.09, 'gold', T(0, S0 + ta + e, rake(S0) - q), 8)

def lion(K, x, y, z, s, ry=0):
    """Red lion with a golden mane, the usual Dutch figurehead."""
    M = T(x, y, z, .12, ry, 0, s)
    K.blob([(0, -.05, -.62, .36, 1, 1, 1.3), (0, .1, -.28, .38, 1, 1.1, 1.1), (.2, -.2, .08, .15), (-.2, -.2, .08, .15), (.23, -.3, .3, .12), (-.23, -.3, .3, .12), (.24, -.34, .46, .13), (-.24, -.34, .46, .13), (.27, -.1, -.85, .24), (-.27, -.1, -.85, .24)], 'red', M, .06, 1500)
    K.blob([(0, .52, .16, .25, 1, 1, .9), (0, .43, .36, .15, 1.1, .8, 1), (0, .47, .46, .10), (.1, .60, .33, .07), (-.1, .60, .33, .07), (0, .33, .36, .09, 1.2, .7, 1), (.2, .72, .1, .08), (-.2, .72, .1, .08)], 'red', M, .035, 1400, 1.1)
    mane = [(0, .42, -.05, .34, 1.05, 1.15, .8)]
    for ring, (R, zz, n, rr) in enumerate(((.33, .13, 11, .12), (.42, -.03, 13, .14), (.40, -.22, 11, .15), (.30, -.4, 8, .14))):
        for i in range(n): a = i / n * math.tau + ring * .3; mane.append((math.cos(a) * R, .45 + math.sin(a) * R * 1.12 - ring * .05, zz, rr))
    K.blob(mane, 'gold', M, .05, 2600)
    for q in (1, -1): K.ball(.035, 'black', M @ T(q * .09, .60, .395), 7); K.ball(.03, 'black', M @ T(0, .49, .555, s=(1.4, .8, .8)), 6)
    for q in (1, -1):
        for i in (-1, 0, 1): K.ball(.03, 'white', M @ T(q * .24 + i * .05, -.36, .565), 5)
    K.lathe([(.15, 0), (.17, .03), (.15, .07), (.16, .12)], 12, 'gold', M @ T(0, .77, .1))
    for i in range(5): a = i / 5 * math.tau; K.ball(.04, 'gold', M @ T(math.cos(a) * .16, .92, .1 - math.sin(a) * .16), 6)

def bow(K, H, t):
    k, L, bul = H.k, H.L, H.bul; Lh = L / 2; S = H.sheer(1); st = [H.pt(1, lerp(-H.dr, S + .1, j / 14)) + V(0, 0, .02) for j in range(15)]; K.tube(st, .15 * k + .06, 'dark', 8, var=1.4, sq=1)
    bx = Lh + .1; by = S - bul * .9
    if t == 'jacht': lion(K, 0, S + .02, bx + .28, .62); return
    bl = L * .09; tip = V(0, by + .15 * k, bx + bl)
    # knee of the head, cheeks, rails, panels
    K.poly([(0, -1.9 * k), (.5 * k, -1.5 * k), (bl * .55, -.55 * k), (bl + .1, .1 * k), (bl + .05, .42 * k), (bl * .5, .05 * k), (0, -.3 * k)], .2 * k, 'dark', Matrix.Translation((0, by, bx - .25)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), .03, 1.4)
    for s in (1, -1):
        def rail(y0, y1, w0, sag, r, m): K.tube([V(s * lerp(w0 * k, .11, e ** .8), by + lerp(y0, y1, e) * k - math.sin(e * 3.14) * sag * k, lerp(bx - 1.35 * k, bx + bl, e)) for e in [i / 12 for i in range(13)]], r, m, 7)
        rail(.55, .72, 1.35, .28, .06 * k + .025, 'gold'); rail(.0, .42, 1.25, .30, .05 * k + .02, 'dark'); rail(-.55, .1, 1.05, .3, .07 * k + .025, 'gold')
        K.grid(lambda i, j: V(s * (lerp(1.32 * k, .1, i ** .8) - j * .12 * k), by + lerp(lerp(.5, .68, i), lerp(-.5, .14, i), j) * k - math.sin(i * 3.14) * .29 * k, lerp(bx - 1.35 * k, bx + bl, i)), 12, 3, 'paint', V(s, 0, .4), .95)
        for e in (.12, .32, .52, .72): 
            a = V(s * lerp(1.35 * k, .11, e ** .8), by + lerp(.55, .72, e) * k - math.sin(e * 3.14) * .28 * k, lerp(bx - 1.35 * k, bx + bl, e)); b = V(s * lerp(1.05 * k, .11, e ** .8), by + lerp(-.55, .1, e) * k - math.sin(e * 3.14) * .3 * k, a.z); K.rod(a, b, .06 * k + .02, 'gold', n=6)
        # hawse holes and anchor
        u = .955; y = by - .75 * k; p = H.surf(u, y, .02, s); n = H.nrm(u, y); q = V(0, 1, 0).rotation_difference(V(n.x * s, n.y, n.z)).to_matrix().to_4x4(); K.torus(.17 * k + .04, .05, 'iron', Matrix.Translation(p) @ q, 14, 6); K.lathe([(0, .012), (.17 * k + .04, .01)], 12, 'black', Matrix.Translation(p) @ q)
        z = Lh * .66; hx = H.half(z, H.sheer(z / L + .5) - .3); y = H.sheer(z / L + .5) - .15; M = T(s * (hx + .22), y - 1.15 * k - .3, z, 0, 0, s * -.05, k + .15); K.rod(M @ V(0, -.9, 0), M @ V(0, .95, 0), .075, 'iron', .055); K.tube([M @ V(0, -.62 - .32 * math.cos(a), math.sin(a) * .72) for a in [lerp(-1.25, 1.25, i / 12) for i in range(13)]], .07, 'iron', 7)
        for q2 in (1, -1): K.box(.2, .05, .26, 'iron', M @ T(0, -.70, q2 * .66, q2 * -.9), .012)
        K.box(.16, .18, 1.5, 'oak', M @ T(0, .72, 0), .03, .85, cut=3); K.torus(.13, .025, 'iron', M @ T(0, 1.05, 0, 0, 0, math.pi / 2), 12, 5); K.rod(M @ V(0, 1.1, 0), V(s * (hx - .1), y + .25, z), .03, 'rope', n=5)
    for i in range(7): e = (i + .5) / 7; K.box(lerp(2.3 * k, .3, e), .05, .07, 'deck', T(0, by + lerp(.1, .48, e) * k - math.sin(e * 3.14) * .28 * k, lerp(bx - .9 * k, bx + bl * .92, e)), .01, .8)
    lion(K, 0, by + .62 * k, bx + bl + .1, k * 1.0 + .1)

def rig(K, H, t):
    k, L = H.k, H.L; Lh = L / 2
    def mast(z, hgt, r, rk=0, caps=(), bands=True):
        y = H.deck(z) - .5; at = lambda q: V(0, y + hgt * q, z - hgt * rk * q); K.tube([at(i / 10) for i in range(11)], r, 'spar', 12, r * .45)
        if bands:
            for q in [i * .035 + .06 for i in range(1, 14 if t != 'jacht' else 7)]: rr = lerp(r, r * .45, q); K.torus(rr, .022 + .01 * k, 'rope' if round(q * 100) % 2 else 'iron', Matrix.Translation(at(q)), 12, 5)
        K.lathe([(r * 1.9, 0), (r * 1.8, .1), (r * 1.35, .2), (r * 1.05, .24)], 12, 'dark', T(0, H.deck(z), z), 1.5); K.ball(r * .8, 'gold', Matrix.Translation(at(1.0)), 8); return at
    def top(at, q, R):
        M = Matrix.Translation(at(q)); K.lathe([(R * .3, -.28), (R * .72, -.1), (R * .95, .0), (R, .05), (R, .12), (R * .92, .12), (0, .1)], 18, 'oak', M, .85); K.torus(R, .035, 'gold', M @ T(0, .12), 18, 6)
        if R > .7:
            for i in range(10): a = i / 10 * math.tau; K.rod(M @ V(math.cos(a) * R * .95, .1, math.sin(a) * R * .95), M @ V(math.cos(a) * R * 1.03, .62, math.sin(a) * R * 1.03), .025, 'oak', n=5)
            K.torus(R * 1.03, .035, 'dark', M @ T(0, .64), 18, 6, 1.4)
        K.rod(M @ V(-R * 1.1, -.12, .2), M @ V(R * 1.1, -.12, .2), .05, 'oak', n=6); K.rod(M @ V(-R * 1.1, -.12, -.2), M @ V(R * 1.1, -.12, -.2), .05, 'oak', n=6)
    def shrouds(at, z, q, dz, n, gap, rows):
        tp = at(q)
        for s in (1, -1):
            sh = lambda zz: H.sheer(zz / L + .5); zs = [z + dz - (i - .6) * gap for i in range(n)]; ln = (n - 1) * gap + .7; zc = (zs[0] + zs[-1]) / 2; yc = sh(zc) - .16; hx = H.half(zc, yc); K.box(.42, .09, ln, 'dark', T(s * (hx + .19), yc, zc), .02, 1.4, cut=4); ft = []
            for zz in zs:
                f = V(s * (hx + .33), yc + .1, zz); ft.append(f); d = (tp - f).normalized(); Q = V(0, 1, 0).rotation_difference(V(1, 0, 0)).to_matrix().to_4x4(); up2 = f + d * .42
                for p in (f + d * .06, up2): K.lathe([(0, -.045), (.075, -.045), (.09, 0), (.075, .045), (0, .045)], 9, 'dark', Matrix.Translation(p) @ Q, 1.2)
                for o in (-.035, .035): K.rod(f + d * .06 + V(0, 0, o), up2 + V(0, 0, o), .01, 'rope', n=3)
                K.rod(f + V(0, -.05, 0), H.surf(clamp(zz / L + .5, 0, 1), yc - .62, .03, s), .018, 'iron', n=4); K.rod(up2, tp + V(s * .08, 0, 0), .026, 'rope', .02, n=4)
            for i in range(1, rows + 1): c = .06 + .78 * i / rows; K.rod(ft[0].lerp(tp, c), ft[-1].lerp(tp, c), .011, 'rope', n=3)
    def stay(a, b, r=.028): K.tube([a.lerp(b, e) - V(0, math.sin(e * 3.14) * (a - b).length * .012, 0) for e in [i / 6 for i in range(7)]], r, 'rope', 4)
    S1 = H.sheer(1)
    if t == 'jacht':
        a = mast(.9, 13.2, .19); shrouds(a, .9, .82, -.35, 3, .55, 12); K.torus(.2, .04, 'iron', Matrix.Translation(a(.82)), 12, 6); bs = V(0, S1 + 1.0, Lh + 3.4); K.rod(V(0, S1 - .1, Lh - 1.5), bs, .1, 'spar', .06, 10); stay(a(.80), bs); stay(a(.98), bs)
        for s in (1, -1): stay(a(.8), V(s * (H.half(-4, 2.8) - .1), 2.9, -4.2), .02)
    elif t == 'snauw':
        a = mast(6.3, 17.5, .25); b = mast(-2.6, 19.5, .28, .015)
        for m, z in ((a, 6.3), (b, -2.6)): top(m, .56, .78); shrouds(m, z, .555, -.5, 4, .62, 15); [stay(m(.57) + V(s * .7, .1, 0), m(.86), .016) for s in (1, -1)]
        bs = V(0, S1 + 2.2, Lh + 6); K.rod(V(0, S1 - .4, Lh - 2.2), bs, .16, 'spar', .07, 10); stay(a(.55), bs - V(0, .3, .9)); stay(a(.86), bs); stay(a(.99), bs); stay(b(.55), a(.10)); stay(b(.86), a(.55)); stay(b(.99), a(.9)); K.rod(V(0, S1 + .3, Lh + .2), V(0, S1 - 1.2, Lh + 1.0), .03, 'rope')
    else:
        a = mast(11, 24, .36); b = mast(-.6, 27.5, .42, .01); c = mast(-11.3, 17.5, .27, .03)
        for m, z, n in ((a, 11, 5), (b, -.6, 6)): top(m, .50, 1.5); top(m, .79, .82); shrouds(m, z, .495, -.7, n, .66, 16); [stay(m(.51) + V(s * 1.1, .1, dz), m(.785), .018) for s in (1, -1) for dz in (-.4, 0, .4)]
        top(c, .56, 1.0); shrouds(c, -11.3, .555, -.4, 4, .6, 12); bs = V(0, S1 + 4.6, Lh + 9.5); K.rod(V(0, S1 - .8, Lh - 2.5), bs, .27, 'spar', .1, 12)
        sp = V(0, S1 - .8, Lh - 2.5).lerp(bs, .90); top(lambda q: sp + V(0, .22, 0), 0, .72); K.rod(sp, sp + V(0, 4.3, -.25), .10, 'spar', .05, 9); K.ball(.09, 'gold', Matrix.Translation(sp + V(0, 4.35, -.25)), 8); [K.rod(sp + V(q * .70, .3, z2), sp + V(0, 3.0, -.2), .014, 'rope', n=3) for q in (1, -1) for z2 in (-.35, 0, .35)]; stay(a(.5), sp + V(0, 2.9, -.2), .016)
        for e in (.35, .4, .45, .7): K.torus(lerp(.27, .1, e) + .02, .03, 'rope', Matrix.Translation(V(0, S1 - .8, Lh - 2.5).lerp(bs, e)) @ T(rx=1.1), 12, 5)
        stay(a(.5), bs - V(0, 1.4, 3.6), .04); stay(a(.79), bs - V(0, .5, 1.3)); stay(a(.99), bs, .02); stay(b(.5), a(.10), .045); stay(b(.79), a(.5)); stay(b(.99), a(.9), .02); stay(c(.56), b(.12)); stay(c(.98), b(.5), .02)

def fittings(K, H, t):
    my, L = H.my, H.L; r = K.r; big = t == 'spiegel'; helm = {'jacht': -5.4, 'snauw': -8.4, 'spiegel': -9.2}[t]; pz = {'jacht': -.9, 'snauw': -2.2, 'spiegel': -3}[t]; px = -.95 if t == 'jacht' else -1.3
    # pump
    K.lathe([(.2, 0), (.2, .08), (.14, .12), (.13, 1.0), (.17, 1.02), (.17, 1.08), (.09, 1.08), (.09, .95)], 10, 'oak', T(px, my, pz), .8); [K.torus(.145, .02, 'iron', T(px, my + y, pz), 12, 5) for y in (.3, .7)]; K.box(.1, .09, .34, 'oak', T(px, my + .8, pz - .25), .015); K.rod(V(px, my + 1.0, pz - .13), V(px, my + 1.24, pz - .13), .03, 'iron')
    def barrel(x, y, z, s=1, tilt=0): M = T(x, y, z, tilt, r.random() * 6, 0, s); barrel_mesh(K, M)
    def coil(x, y, z, s=1): [K.torus(.24 * s - i % 2 * .02, .03, 'rope', T(x, y + .03 + i * .05, z, 0, r.random() * 6), 14, 5, r.uniform(.85, 1.1)) for i in range(4)]
    if t == 'jacht': barrel(.95, my, -.95, .8); coil(-.9, my, 3.6, .9); coil(.7, H.deck(-7), -7.2)
    else:
        barrel(1.2, my, pz + .1); barrel(1.35, my, pz + .85, .85); barrel(1.9, my, pz + .3, .9) if big else None
        hz = 2.6 if t == 'snauw' else 3.4; K.box(1.7, .18, .12, 'dark', T(0, my + .09, hz + 1.0), .02, 1.4); K.box(1.7, .18, .12, 'dark', T(0, my + .09, hz - 1.0), .02, 1.4); [K.box(.12, .18, 2.0, 'dark', T(s * .8, my + .09, hz), .02, 1.4) for s in (1, -1)]; K.grid(lambda i, j: V((i - .5) * 1.5, my + .03, hz + (j - .5) * 1.9), 1, 1, 'black', V(0, 1, 0))
        for i in range(10): K.box(1.5, .05, .06, 'deck', T(0, my + .15, hz - .9 + i * .2), .008, .85, grain=0)
        for i in range(7): K.box(.06, .05, 1.9, 'deck', T(-.6 + i * .2, my + .155, hz), .008, .9, grain=2)
        coil(-1.7, my, pz + 2.1); coil(1.9 if big else 1.6, H.deck(helm - 2), helm - 2.6); coil(-1.2, H.deck(L / 2 - 4), L / 2 - 4.6)
        bz = 8.9 if t == 'snauw' else 13.2; by = H.deck(bz)  # bell
        for s in (1, -1): K.rod(V(s * .42, by, bz), V(s * .36, by + 1.5, bz), .05, 'paint')
        K.tube([V(math.cos(a) * .4, by + 1.45 + math.sin(a) * .28, bz) for a in [i / 10 * math.pi for i in range(11)]], .05, 'gold', 6); K.lathe([(0, .3), (.06, .29), (.1, .2), (.12, .06), (.17, 0), (.15, 0), (.1, .06), (0, .24)], 14, 'gold', T(0, by + 1.32, bz))
    # shot racks and belaying pins
    for s in (1, -1):
        for z in H.d['gunZ']:
            zc = z + .82 if t != 'jacht' else z + .75; x = s * (H.half(zc, my) - .34); K.box(.24, .09, .78, 'oak', T(x, my + .3, zc), .015, .8)
            for i in range(4): K.ball(.085, 'iron', T(x, my + .39, zc - .29 + i * .19), 9)
        for z in ([-2.6, .6, 3.6] if t == 'jacht' else [q + .9 for q in H.d['gunZ']]):
            u = z / L + .5; y = H.sheer(u) - .12; x = s * (H.half(z, y) - .3); K.box(.14, .05, .8, 'oak', T(x, y, z), .01)
            for i in range(4): K.lathe([(.012, -.2), (.018, 0), (.022, .02), (.02, .15), (.0, .17)], 6, 'oak', T(x, y, z - .27 + i * .18)); 
            K.torus(.09, .022, 'rope', T(x - s * .03, y - .16, z - .09, 0, 0, 1.45), 10, 5)
    if t == 'jacht':  # leeboards
        for s in (1, -1):
            pts = []
            for i in range(13): a = lerp(-.25, math.pi + .25, i / 12); pts.append((-math.cos(a) * 1.15, -math.sin(a) * 1.0 - .4))
            pts += [(.42, .85), (-.42, .85)]; M = T(s * (H.half(.6, .6) + .17), .55, .4, 0, math.pi / 2, 0); K.poly(pts, .11, 'oak', M, .03, .85, grain=1)
            for a in (-.6, .1, .7): K.box(2.0 if a < 0 else 1.1, .07, .15, 'iron', M @ T(0, a, 0), .01)
            K.ball(.1, 'gold', T(s * (H.half(.6, .6) + .25), 1.25, .4), 9)

def barrel_mesh(K, M):
    for i in range(12):
        a = i / 12 * math.tau; w = math.tau / 24; pr = [(.2, 0), (.245, .17), (.262, .34), (.245, .51), (.2, .68)]
        K.grid(lambda u, v: (lambda q, an: M @ V(math.cos(an) * q[0], q[1], math.sin(an) * q[0]))(pr[round(v * 4)], a + lerp(-w, w, u) * .97), 2, 4, 'oak', (lambda M, a: lambda c: (M.to_3x3() @ V(math.cos(a), 0, math.sin(a))))(M, a), K.r.uniform(.8, 1.1), lambda u, v, p: (v * .34, u * .1 + i * .3))
    for y, rr in ((.05, .218), (.2, .255), (.48, .255), (.63, .218)): K.lathe([(rr - .01, -.025), (rr + .012, -.02), (rr + .012, .02), (rr - .01, .025)], 14, 'iron', M @ T(0, y))
    K.lathe([(.195, .645), (0, .645)], 12, 'oak', M, .8)

if __name__ == '__main__':
    import time; t0 = time.time(); reset(); K, H = build(sys.argv[1]); print('faces', len(K.f), 'materials', K.mats, round(time.time() - t0, 1)); o = K.build(sys.argv[1], samples=24, dist=2.0); print('baked', round(time.time() - t0, 1)); export([o], sys.argv[2])
    if len(sys.argv) > 3:
        TX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/tex/'); hang({n: TX + 'hd/' + n + '.webp' for n in ('zp_spiegel', 'zp_band')}); L = H.L; preview(os.path.abspath(sys.argv[3]).replace('.png', '_a.png'), (L * .8, L * .32, L * .78), (0, L * .16, 0), samples=20, size=(1100, 720)); preview(os.path.abspath(sys.argv[3]).replace('.png', '_b.png'), (-L * .30, L * .20, -L * .80), (0, L * .11, -L * .3), samples=20, size=(1100, 720), sun=(-.5, .6, -.8)); print('rendered', round(time.time() - t0, 1))

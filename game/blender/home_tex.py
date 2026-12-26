"""Painted pictures for home.glb: Delft tiles, table carpet, lid of the virginal, basket weave.
Usage: python home_tex.py <assets/tex folder> [name ...]   writes <name>.webp, hd/<name>.webp, hd/<name>_n.webp (relief) and hd/<name>_r.webp (red = shade, green = roughness, blue = metal)"""
import sys, os, math, random, numpy as np, cv2
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '../assets/tex'; WANT = sys.argv[2:]
hx = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def noise(h, w, f, seed=0, oct=4, wrap=True):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for k in range(oct):
        n = max(2, int(f * 2 ** k)); g = r.random((n, max(2, round(n * w / h)))).astype(np.float32); g = np.pad(g, 2, mode='wrap' if wrap else 'edge'); H, W = g.shape; m = cv2.resize(g, None, fx=w / (W - 4), fy=h / (H - 4), interpolation=cv2.INTER_CUBIC); oy, ox = (m.shape[0] - h) // 2, (m.shape[1] - w) // 2; o += a * m[oy:oy + h, ox:ox + w]; t += a; a *= .5
    return o / t
def save(n, c, h=None, rough=None, k=1.0, ao=None, q=86, small=.5):
    """c = colour 0..1, h = height, rough = 0..1"""
    os.makedirs(f'{OUT}/hd', exist_ok=True); im = Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f'{OUT}/hd/{n}.webp', quality=q, method=6); im.resize((round(im.width * small), round(im.height * small)), Image.LANCZOS).save(f'{OUT}/{n}.webp', quality=q - 4, method=6); H, W = c.shape[:2]
    h = np.zeros((H, W), np.float32) if h is None else h; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); Image.fromarray(((np.stack([-dx / l, dy / l, 1 / l], 2) * .5 + .5) * 255 + .5).astype(np.uint8)).save(f'{OUT}/hd/{n}_n.webp', quality=88, method=6)
    r = np.full((H, W), .8, np.float32) if rough is None else rough; a = np.ones((H, W), np.float32) if ao is None else ao; R = np.stack([a, r, np.zeros((H, W), np.float32)], 2); s = (max(4, W // 2), max(4, H // 2)); Image.fromarray((cv2.resize(np.clip(R, 0, 1), s, interpolation=cv2.INTER_AREA) * 255 + .5).astype(np.uint8)).save(f'{OUT}/hd/{n}_r.webp', quality=80, method=6)
    print(n, im.size, {f: os.path.getsize(f'{OUT}/{f}.webp') // 1024 for f in (n, 'hd/' + n, 'hd/' + n + '_n', 'hd/' + n + '_r')})

# ---------- Delft tiles ----------
class Brush:
    """Cobalt paint on white glaze: density of the paint 0..1, drawn four times too large."""
    def __init__(s, w, h, seed=1): s.k = 3; s.a = np.zeros((h * s.k, w * s.k), np.float32); s.w, s.h = w * s.k, h * s.k; s.r = random.Random(seed); s.M = np.array([[1, 0, 0], [0, 1, 0]], float); s.sc = s.h
    def place(s, x=0, y=0, k=1, a=0, flip=1): c, q = math.cos(a) * k, math.sin(a) * k; s.M = np.array([[c * flip, -q, x], [q * flip, c, y]]); s.u = k; return s
    def pt(s, p): x, y = p; return (s.M[0, 0] * x + s.M[0, 1] * y + s.M[0, 2]) * s.sc, (s.M[1, 0] * x + s.M[1, 1] * y + s.M[1, 2]) * s.sc
    def curve(s, P, n=14):
        P = [np.array(p, float) for p in P]
        if len(P) < 3: return [P[0] + (P[1] - P[0]) * t for t in np.linspace(0, 1, n)]
        Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
        for i in range(1, len(Q) - 2):
            for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        return o + [P[-1]]
    def line(s, P, w=.008, v=.9, taper=True):
        """Stroke that starts and ends thin."""
        C = s.curve(P); L = np.zeros_like(s.a); n = len(C); jit = s.r.uniform(.85, 1.15)
        for i in range(n - 1): k = math.sin(min(1, max(0, (i + .5) / n)) * math.pi) ** .5 if taper else 1; cv2.line(L, tuple(int(q * 16) for q in s.pt(C[i])), tuple(int(q * 16) for q in s.pt(C[i + 1])), v, max(1, round(w * s.u * s.sc * (.35 + .65 * k) * jit)), cv2.LINE_AA, 4)
        s.a = np.maximum(s.a, L); return s
    def wash(s, P, v=.4, curve=True):
        C = s.curve(P + [P[0]], 8) if curve else P; L = np.zeros_like(s.a); cv2.fillPoly(L, [np.array([[int(q * 16) for q in s.pt(c)] for c in C], np.int32)], 1.0, cv2.LINE_AA, 4); L = cv2.GaussianBlur(L, (0, 0), s.sc * .0022) * v; s.a = s.a + L * (1 - s.a * .8); return s
    def dot(s, p, r, v=.9): x, y = s.pt(p); L = np.zeros_like(s.a); cv2.circle(L, (int(x * 16), int(y * 16)), int(r * s.u * s.sc * 16), v, -1, cv2.LINE_AA, 4); s.a = np.maximum(s.a, L); return s
    def out(s): return cv2.resize(cv2.GaussianBlur(s.a, (0, 0), s.k * .45), (s.w // s.k, s.h // s.k), interpolation=cv2.INTER_AREA)
def ground(b, y=.80):
    b.wash([(.16, y), (.5, y - .012), (.84, y + .004), (.74, y + .035), (.5, y + .045), (.25, y + .035)], .34); b.line([(.14, y), (.35, y - .008), (.62, y + .006), (.87, y)], .007, .8)
    for x, k in ((.20, 1), (.27, .7), (.76, 1), (.82, .8), (.55, .6)): [b.line([(x, y + .006), (x + d, y - .045 * k)], .005, .8) for d in (-.014, 0, .016)]
def child(b, x, y, h, legs, arms, lean=0, hat=True, skirt=False):
    """Little figure as on 17th-century tiles. x, y = between the feet, h = height; legs and arms = knee, foot / elbow, hand as steps from hip and shoulder."""
    P = lambda dx, dy: (x + (dx + lean * -dy) * h, y + dy * h); hip, neck = (0, -.46), (0, -.80); hipw, shw = .085, .10
    for (kx, ky), (fx, fy) in legs: b.line([P(hip[0] + kx * .3, hip[1]), P(kx, hip[1] + ky), P(fx, hip[1] + fy)], .030 * h * 1.6, .62, False); b.line([P(fx - .01, hip[1] + fy), P(fx + .06, hip[1] + fy + .008)], .030 * h, .95)
    if skirt: b.wash([P(-.07, -.60), P(.07, -.60), P(.16, -.14), P(0, -.10), P(-.17, -.14)], .55); [b.line([P(q * .4, -.56), P(q, -.14)], .006, .9) for q in (-.13, -.05, .05, .13)]
    else: b.wash([P(-.10, -.50), P(.10, -.50), P(.125, -.33), P(.03, -.28), P(0, -.36), P(-.03, -.28), P(-.125, -.33)], .72); b.line([P(-.10, -.47), P(-.125, -.33)], .007, 1)
    b.wash([P(-.09, -.79), P(.09, -.79), P(.085, -.50), P(-.085, -.50)], .42); b.line([P(-.095, -.79), P(-.085, -.62), P(-.095, -.48)], .007, .95); b.line([P(.095, -.79), P(.088, -.62), P(.095, -.48)], .007, .95); b.line([P(0, -.77), P(0, -.52)], .004, .8); b.line([P(-.10, -.49), P(.10, -.49)], .006, .9)
    for (ex, ey), (hx_, hy) in arms: s = .09 if ex > 0 else -.09; b.line([P(s * .8, -.76), P(s * .8 + ex, -.76 + ey), P(s * .8 + hx_, -.76 + hy)], .030 * h * 1.35, .62, False)
    b.wash([P(-.09, -.80), P(.09, -.80), P(.06, -.765), P(-.06, -.765)], .18); c = P(0, -.885); b.line([(c[0] + math.cos(a) * .062 * h, c[1] + math.sin(a) * .070 * h) for a in np.linspace(0, 6.28, 12)], .006, .9, False); b.wash([P(-.07, -.92), P(-.02, -.955), P(-.045, -.84)], .6); b.dot(P(.026, -.893), .006, 1); b.dot(P(.062, -.880), .004, .8)
    if hat: b.line([P(-.135, -.935), P(0, -.945), P(.135, -.925)], .014, 1); b.wash([P(-.065, -.94), P(.065, -.94), P(.055, -1.03), P(-.055, -1.03)], .85)
def corner(b, kind=0):
    """Ox-head in every corner."""
    for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        b.place(x, y, 1, i * math.pi / 2); d = [(.035, .035), (.075, .075), (.115, .115)]; b.line([(.02, .02), (.12, .12)], .016, .75); b.dot((.128, .128), .013, .9)
        for s in (0, 1): f = (lambda p: p) if s == 0 else (lambda p: p[::-1]); b.line([f(p) for p in ((.045, .040), (.090, .030), (.125, .045), (.130, .075), (.108, .080))], .011, .85); b.line([f(p) for p in ((.02, .06), (.030, .105), (.018, .140))], .009, .8); b.wash([f(p) for p in ((.045, .035), (.095, .028), (.118, .052), (.075, .062))], .35)
    b.place()
def tile(k, n):
    b = Brush(n, n, k); b.place(); corner(b); W = .74  # weight of the wash
    if k == 0:  # ship before the wind
        b.wash([(.26, .635), (.40, .655), (.62, .655), (.77, .60), (.74, .70), (.66, .735), (.36, .735), (.29, .70)], .80); b.line([(.25, .625), (.40, .650), (.62, .650), (.78, .59)], .010, 1); b.line([(.77, .60), (.70, .60), (.695, .645)], .008, 1); b.line([(.26, .63), (.16, .575)], .008, 1)
        for x, y0, y1 in ((.38, .65, .27), (.55, .65, .22), (.69, .60, .36)): b.line([(x, y0), (x, y1)], .008, 1, False)
        for x, y, w, h in ((.38, .46, .15, .15), (.38, .32, .10, .10), (.55, .43, .18, .18), (.55, .27, .12, .12), (.69, .45, .10, .10)): b.wash([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w * .62, y + h * .1), (x + w * .56, y + h / 2), (x - w * .40, y + h / 2), (x - w * .30, y)], .26); b.line([(x - w * .52, y - h / 2), (x + w * .52, y - h / 2)], .007, .95); b.line([(x + w / 2, y - h / 2), (x + w * .64, y + h * .1), (x + w * .56, y + h / 2)], .006, .9); b.line([(x - w * .40, y + h / 2), (x, y + h * .42), (x + w * .56, y + h / 2)], .006, .9); b.line([(x - w / 2, y - h / 2), (x - w * .30, y), (x - w * .40, y + h / 2)], .005, .8)
        for x, y in ((.38, .27), (.55, .20), (.69, .35)): b.wash([(x, y - .035), (x + .075, y - .030), (x + .085, y - .012), (x, y - .005)], .8)
        for y, a, c in ((.74, .16, .86), (.775, .20, .80), (.81, .27, .73)): b.line([(lerp, y + .010 * math.sin(i * 1.7 + y * 40)) for i, lerp in enumerate(np.linspace(a, c, 9))], .009, .75)
        b.wash([(.17, .735), (.86, .73), (.78, .83), (.28, .83)], .22); [b.line([(x, y), (x + .02, y - .012), (x + .04, y)], .005, .8) for x, y in ((.20, .25), (.25, .30), (.80, .27))]
    elif k == 1:  # boy with a hoop
        ground(b); child(b, .42, .79, .50, [((.09, .20), (.02, .455)), ((-.05, .23), (-.17, .40))], [((.10, .12), (.24, .10)), ((-.10, .10), (-.05, .22))], .10); b.line([(.70 + math.cos(a) * .115, .675 + math.sin(a) * .115) for a in np.linspace(0, 6.3, 22)], .011, .95, False); b.line([(.55, .475), (.62, .575)], .008, 1); [b.dot((.70 + math.cos(a) * .115, .675 + math.sin(a) * .115), .010, 1) for a in np.linspace(0, 5.3, 6)]
    elif k == 2:  # tulip
        b.line([(.5, .80), (.495, .62), (.5, .46)], .013, .95); b.wash([(.5, .47), (.415, .42), (.395, .31), (.43, .22), (.47, .29), (.5, .20), (.53, .29), (.57, .22), (.605, .31), (.585, .42)], .50)
        for P in ([(.5, .47), (.415, .42), (.395, .31), (.43, .22)], [(.43, .22), (.47, .30), (.5, .20)], [(.5, .20), (.53, .30), (.57, .22)], [(.57, .22), (.605, .31), (.585, .42), (.5, .47)], [(.5, .46), (.465, .38), (.47, .30)], [(.5, .46), (.535, .38), (.53, .30)]): b.line(P, .009, 1)
        for x in (.44, .5, .56): b.line([(x, .44), (x, .34)], .006, .8)
        for s in (1, -1): f = lambda x: .5 + s * x; b.wash([(f(0), .76), (f(.10), .66), (f(.20), .52), (f(.235), .40), (f(.16), .47), (f(.06), .62)], .58); b.line([(f(0), .77), (f(.11), .66), (f(.205), .52), (f(.235), .40)], .009, 1); b.line([(f(.235), .40), (f(.15), .48), (f(.05), .62), (f(0), .74)], .008, .95); b.line([(f(.01), .75), (f(.10), .60), (f(.21), .44)], .005, .8)
        b.wash([(.36, .80), (.5, .785), (.64, .80), (.56, .835), (.44, .835)], .5); b.line([(.33, .80), (.5, .785), (.67, .80)], .008, .9)
    elif k == 3:  # flying a kite
        ground(b); child(b, .34, .79, .46, [((.07, .22), (.07, .455)), ((-.06, .23), (-.10, .45))], [((.08, -.10), (.20, -.20)), ((-.09, .12), (-.03, .22))]); b.line([(.475, .345), (.56, .33), (.66, .27)], .004, .9); b.wash([(.72, .155), (.79, .235), (.70, .315), (.645, .235)], .48, False); b.line([(.72, .155), (.79, .235), (.70, .315), (.645, .235), (.72, .155)], .008, 1, False); b.line([(.72, .155), (.70, .315)], .005, .9); b.line([(.645, .235), (.79, .235)], .005, .9)
        b.line([(.70, .315), (.725, .37), (.695, .42), (.73, .47), (.71, .51)], .005, .9); [b.line([(x - .018, y - .008), (x + .018, y + .008)], .008, .9) for x, y in ((.722, .37), (.698, .42), (.728, .47))]
    elif k == 4:  # walking on stilts
        ground(b, .82); child(b, .50, .675, .44, [((.06, .22), (.10, .44)), ((-.06, .22), (-.10, .40))], [((.10, .10), (.13, .22)), ((-.10, .10), (-.13, .20))]); [b.line([(.5 + s * .085, .37), (.5 + s * .070, .60), (.5 + s * .055, .82)], .011, .95, False) for s in (1, -1)]; [b.line([(.5 + s * .03, .675 + (0 if s > 0 else -.015)), (.5 + s * .085, .670 + (0 if s > 0 else -.015))], .012, 1) for s in (1, -1)]
    elif k == 5:  # carnation in a pot
        b.wash([(.41, .66), (.59, .66), (.565, .80), (.435, .80)], .55); b.line([(.40, .655), (.60, .655)], .013, 1); b.line([(.415, .67), (.44, .80), (.56, .80), (.585, .67)], .008, 1); b.line([(.425, .72), (.575, .72)], .005, .8)
        for P, c in (([(.5, .65), (.5, .50), (.5, .36)], (.5, .28)), ([(.49, .65), (.42, .53), (.345, .47)], (.31, .42)), ([(.51, .65), (.58, .53), (.655, .47)], (.69, .42))):
            b.line(P, .009, .95); r = .085 if c[0] == .5 else .066
            for i in range(9): a = -math.pi / 2 + (i - 4) * .52; q = r * (1 - .10 * (i % 2)); b.wash([c, (c[0] + math.cos(a - .22) * q, c[1] + math.sin(a - .22) * q), (c[0] + math.cos(a) * q * 1.12, c[1] + math.sin(a) * q * 1.12), (c[0] + math.cos(a + .22) * q, c[1] + math.sin(a + .22) * q)], .30 + .22 * (i % 2)); b.line([c, (c[0] + math.cos(a) * q, c[1] + math.sin(a) * q)], .005, .9)
            b.dot(c, .015, .95)
        for x0, y0, x1, y1 in ((.5, .56, .43, .47), (.5, .52, .57, .43), (.44, .57, .35, .58), (.56, .57, .65, .58)): b.wash([(x0, y0), ((x0 + x1) / 2 - .012, (y0 + y1) / 2 - .014), (x1, y1), ((x0 + x1) / 2 + .012, (y0 + y1) / 2 + .014)], .7)
        b.line([(.30, .805), (.5, .80), (.70, .807)], .008, .9)
    elif k == 6:  # spinning tops with a whip
        ground(b); child(b, .40, .79, .48, [((.08, .22), (.10, .455)), ((-.06, .22), (-.13, .44))], [((.10, -.03), (.22, -.12)), ((-.10, .10), (-.12, .22))], .06); b.line([(.54, .37), (.63, .30)], .010, 1); b.line([(.63, .30), (.72, .36), (.70, .50), (.735, .64)], .004, .95); b.wash([(.69, .68), (.77, .68), (.75, .74), (.73, .785), (.71, .74)], .75); b.line([(.685, .675), (.775, .675)], .009, 1); b.line([(.73, .675), (.73, .655)], .007, 1); [b.line([(.73 + s * .06, .79), (.73 + s * .085, .775)], .005, .7) for s in (1, -1)]
    else:  # fishing boat with a spritsail
        b.wash([(.25, .62), (.45, .665), (.68, .65), (.76, .59), (.74, .69), (.62, .735), (.38, .735), (.28, .69)], .78); b.line([(.24, .61), (.45, .660), (.68, .645), (.77, .575)], .010, 1); b.line([(.47, .66), (.47, .22)], .009, 1, False); b.line([(.47, .60), (.70, .28)], .006, .95, False); b.wash([(.475, .25), (.70, .29), (.735, .56), (.475, .60)], .24, False); b.line([(.475, .25), (.70, .29)], .007, .95); b.line([(.70, .29), (.745, .43), (.735, .56)], .007, .95); b.line([(.735, .56), (.60, .60), (.475, .60)], .007, .95); b.wash([(.46, .30), (.28, .59), (.46, .59)], .18, False); b.line([(.465, .28), (.27, .60)], .006, .9); b.line([(.27, .60), (.46, .595)], .006, .9)
        [b.line([(.475, .25 + q), (.70 + q * .10, .29 + q)], .003, .55) for q in (.08, .16, .24)]; b.wash([(.47, .215), (.55, .205), (.56, .225), (.47, .235)], .85); child(b, .66, .655, .20, [((.02, .1), (.02, .2))], [((.09, .10), (.18, .16))]); b.line([(.72, .53), (.80, .74)], .007, .95)
        for y, a, c in ((.74, .15, .86), (.775, .20, .80), (.81, .28, .72)): b.line([(x, y + .010 * math.sin(i * 1.9 + y * 50)) for i, x in enumerate(np.linspace(a, c, 9))], .009, .75)
        b.wash([(.16, .735), (.86, .73), (.78, .83), (.28, .83)], .22)
    return b.out()
def delft():
    N = 256; C = np.zeros((N * 3, N * 4, 3), np.float32); Hh = np.zeros((N * 3, N * 4), np.float32); Rg = np.full((N * 3, N * 4), .74, np.float32); white, blue, deep = hx('#d9dedd'), hx('#3d62a6'), hx('#16295e'); y, x = np.mgrid[0:N, 0:N] / N
    def paint(a, base, seed): n = noise(*a.shape, 9, seed, 4, False); a = np.clip(a * (.80 + .45 * n), 0, 1); c = base[None, None] * (.955 + .09 * noise(*a.shape, 5, seed + 50, 5, False))[..., None]; m = np.clip(a * 1.5, 0, 1)[..., None]; d = np.clip(a * 1.7 - .75, 0, 1)[..., None]; return (c * (1 - m) + blue * m) * (1 - d) + deep * d
    for k in range(8):
        a = tile(k, N); r = random.Random(k); base = white * np.array([r.uniform(.97, 1.02), r.uniform(.98, 1.01), r.uniform(.97, 1.03)], np.float32); c = paint(a, base, k); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) + (noise(N, N, 14, k + 9, 3, False) - .5) * .012; gr = np.clip((.010 - e) / .006, 0, 1); c = c * (1 - gr[..., None]) + hx('#8d8271') * gr[..., None]; chip = np.clip((noise(N, N, 10, k + 77, 4, False) - .80 + np.clip(.05 - e, 0, 1) * 2.4) * 12, 0, 1); c = c * (1 - chip[..., None]) + hx('#b08a62') * chip[..., None]
        pin = np.zeros((N, N), np.float32); [cv2.circle(pin, (int(px * N), int(py * N)), 1, .5, -1, cv2.LINE_AA) for px, py in np.random.default_rng(k).random((16, 2))]; c = c * (1 - pin[..., None] * .5); j, i = k // 4 * N, k % 4 * N; C[j:j + N, i:i + N] = c; Hh[j:j + N, i:i + N] = np.clip(e / .035, 0, 1) ** .5 * 1.0 + noise(N, N, 4, k + 30, 3, False) * .9 - chip * .4; Rg[j:j + N, i:i + N] = .70 + .30 * np.clip(gr + chip, 0, 1)
    b = Brush(N * 4, N, 9); b.sc = b.h; cy = .50  # band for jars: scrolls with big flowers, borders above and below
    b.place()
    for y0, w, v in ((.035, .018, .9), (.075, .008, .8), (.965, .018, .9), (.925, .008, .8)): b.line([(q, y0) for q in np.linspace(0, 4, 5)], w, v, False)
    for i in range(32): u = (i + .5) / 8; b.place(u, .078); b.wash([(-.055, 0), (.055, 0), (.040, .065), (0, .105), (-.040, .065)], .70); b.line([(-.055, 0), (-.040, .068), (0, .110), (.040, .068), (.055, 0)], .008, .95); b.place(u, .922); b.wash([(-.05, 0), (.05, 0), (0, -.075)], .55)
    for i in range(4):
        b.place(i + .5, .50); [b.wash([(0, 0), (math.cos(a - .30) * .13, math.sin(a - .30) * .13), (math.cos(a) * .185, math.sin(a) * .185), (math.cos(a + .30) * .13, math.sin(a + .30) * .13)], .34 + .26 * (q % 2)) for q, a in enumerate(np.linspace(0, 6.283, 9)[:-1])]; [b.line([(math.cos(a) * .05, math.sin(a) * .05), (math.cos(a) * .165, math.sin(a) * .165)], .007, .95) for a in np.linspace(0, 6.283, 9)[:-1]]; b.dot((0, 0), .045, .95)
        for s in (1, -1):
            b.place(i + .5, .50, 1, 0, s); b.line([(.17, .02), (.27, -.16), (.40, -.19), (.50, -.05)], .012, .95); b.line([(.16, .06), (.28, .20), (.42, .20), (.50, .08)], .012, .95)
            for lx, ly, a in ((.25, -.15, -1.9), (.34, -.20, -1.2), (.42, -.17, -.5), (.27, .17, 1.9), (.36, .22, 1.3), (.45, .17, .5), (.33, -.13, .8), (.36, .14, -.8)): c, q = math.cos(a), math.sin(a); b.wash([(lx, ly), (lx + c * .045 - q * .022, ly + q * .045 + c * .022), (lx + c * .095, ly + q * .095), (lx + c * .045 + q * .022, ly + q * .045 - c * .022)], .72)
        b.place(i, .50); [b.wash([(0, 0), (math.cos(a - .4) * .05, math.sin(a - .4) * .05), (math.cos(a) * .085, math.sin(a) * .085), (math.cos(a + .4) * .05, math.sin(a + .4) * .05)], .6) for a in np.linspace(0, 6.283, 6)[:-1]]; b.dot((0, 0), .022, 1)
    a = b.out(); a[:, :6] = np.maximum(a[:, :6], a[:, -6:][:, ::-1]); C[2 * N:] = paint(a, white, 40); Hh[2 * N:] = noise(N, N * 4, 5, 60, 3) * .8; save('delft', C / 1.18, Hh, Rg, 2.2)

# ---------- Oriental carpet: drawn knot by knot ----------
def carpet():
    W, H = 288, 216; y, x = np.mgrid[0:H, 0:W]; d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)); pal = [hx(c) for c in ('#7d2219', '#d3a245', '#24375c', '#e0d0a8', '#2b1712', '#5d7a78', '#a8502a')]; m = np.zeros((H, W), int)
    fx, fy = x - W // 2, y - H // 2; P = 44; row = np.floor((fy + P / 4) / (P / 2)).astype(int); cx = (fx + (row % 2) * P // 2 + P // 2) % P - P // 2; cy = (fy + P / 4) % (P / 2) - P / 4; ax, ay = np.abs(cx), np.abs(cy)
    m[:] = 0; oct_ = np.maximum(np.maximum(ax, ay * 1.55), (ax + ay * 1.55) * .74); m[(oct_ < 15.5) & (oct_ >= 13.2)] = 1; m[(oct_ < 13.2) & (oct_ >= 11.5)] = 4; m[oct_ < 11.5] = 2; st = np.minimum(np.maximum(ax, ay), (ax + ay) * .62); m[(st < 6.2)] = 1; m[st < 4.4] = 0; m[(ax < 1.2) & (ay < 4)] = 3; m[(ay < 1.2) & (ax < 6)] = 3; m[(np.abs(ax - 8.6) < 1.1) & (ay < 1.6)] = 3; m[(oct_ >= 17.5) & (np.abs(ax - 22) + ay < 5.5)] = 1; m[(oct_ >= 17.5) & (np.abs(ax - 22) + ay < 3)] = 2; m[(oct_ > 16.6) & (oct_ < 17.6) & ((ax + ay) % 4 < 2)] = 6
    B = 34; along = np.where(np.minimum(y, H - 1 - y) < np.minimum(x, W - 1 - x), x - W / 2, y - H / 2); bd = d < B; m[bd] = 2; u = (along + 14) % 28 - 14; v = d - 17.5; r = np.maximum(np.abs(u), np.abs(v)); q = np.abs(u) + np.abs(v); M = bd & (d >= 8) & (d < 28); m[M & (q < 10.5)] = 0; m[M & (q < 10.5) & (q > 8.2)] = 1; m[M & (q < 5.2)] = 3; m[M & (q < 2.6)] = 2; w2 = (along + 28) % 28 - 14; m[M & (np.abs(np.abs(w2) + np.abs(v) - 6) < 1.4)] = 1; m[M & ((np.abs(w2) + np.abs(v)) < 3)] = 6
    for a, b_, c0, c1 in ((28, 33, 3, 0), (3, 8, 3, 0)): S = bd & (d >= a) & (d < b_); m[S] = c0; z = np.abs((along % 8) - 4); m[S & (z > (d - a) * .9)] = c1
    m[(d == 33) | (d == 28) | (d == 7) | (d == 3)] = 4; m[d < 3] = 0; m[d < 1] = 4
    r0 = np.random.default_rng(3); c = np.array(pal, np.float32)[m]; ab = noise(H, W, 7, 5, 3)[..., None]; rowv = cv2.GaussianBlur(r0.random((H, 1)).astype(np.float32), (1, 0) if False else (1, 9), 2.2); c = c * (.86 + .28 * ab) * (.92 + .16 * (rowv[..., None] - .5) * 2.4) * (.88 + .24 * r0.random((H, W, 1)).astype(np.float32)); K = 4; c = np.repeat(np.repeat(c, K, 0), K, 1); yy, xx = np.mgrid[0:H * K, 0:W * K]; kn = np.sin((xx % K + .5) / K * np.pi) * np.sin((yy % K + .5) / K * np.pi); n = noise(H * K, W * K, 90, 8, 2); c = c * (.66 + .36 * kn + .22 * (n - .5))[..., None]; w = noise(H * K, W * K, 3, 9, 4)[..., None]; c = c * (.90 + .2 * w); save('carpet', c / 1.05, kn * .8 + n * .5, np.full(kn.shape, .96, np.float32), 1.6, None, 82, .5)

# ---------- lid of the virginal: a landscape of 1648 above, soundboard with flowers in the middle, printed paper below ----------
def lidpaint():
    W, H = 1024, 512; C = np.zeros((H, W, 3), np.float32); h = H // 2; r = random.Random(3); im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo/home_lid.webp')).convert('RGB').resize((W, h), Image.LANCZOS)  # Salomon van Ruysdael, A Country Road, 1648 (Metropolitan Museum of Art, 437586, CC0)
    C[:h] = np.clip(np.asarray(im, np.float32) / 255 * 1.12, 0, 1)
    b0, b1 = 262, 386; t = noise(b1 - b0, W, 3, 11, 3, False); g = noise(b1 - b0, W, 60, 12, 2, False); C[b0 - 6:b1 + 6] = hx('#c9a76c'); C[b0:b1] = hx('#c9a76c') * (.88 + .2 * t + .10 * g)[..., None]; im = C.copy()
    for i in range(46):
        px, py = r.uniform(20, W - 20), r.uniform(b0 + 14, b1 - 14); k = [hx(q) for q in ('#a3352a', '#e6dcc4', '#3d5688', '#c98a2c')][i % 4]
        for q in range(4): a = r.uniform(0, 6.28); cv2.ellipse(im, (int(px + math.cos(a) * 13), int(py + math.sin(a) * 9)), (6, 2), math.degrees(a), 0, 360, (.27, .36, .18), -1, cv2.LINE_AA)
        for q in range(6): a = q / 6 * 6.283; cv2.circle(im, (int(px + math.cos(a) * 4), int(py + math.sin(a) * 4)), 3, tuple(float(z) for z in k), -1, cv2.LINE_AA)
        cv2.circle(im, (int(px), int(py)), 2, (.85, .68, .25), -1, cv2.LINE_AA)
    cv2.circle(im, (640, (b0 + b1) // 2), 26, (.10, .07, .05), -1, cv2.LINE_AA); [cv2.circle(im, (640, (b0 + b1) // 2), q, (.72, .52, .22), 2, cv2.LINE_AA) for q in (28, 18, 9)]; C = im
    p0 = 394; pap = np.zeros((H - p0, 128), np.float32)
    def sp(P, w): cv2.polylines(pap, [np.array(P, np.int32) * 1], False, 1, w, cv2.LINE_AA)
    hh = H - p0; leaf = lambda cx, cy, a, l, w: cv2.fillPoly(pap, [np.array([(cx + math.cos(a) * l * t - math.sin(a) * w * math.sin(t * math.pi) * s, cy + math.sin(a) * l * t + math.cos(a) * w * math.sin(t * math.pi) * s) for s, T_ in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for t in T_], np.int32)], 1, cv2.LINE_AA)
    for s in (0, 1):  # arabesque as on printed papers: a stem that curls outward, with leaves
        f = (lambda q: q) if s == 0 else (lambda q: 128 - q); g = lambda a: a if s == 0 else math.pi - a; sp([(f(64 - 30 * math.sin(t * 1.9)), 100 - 78 * t) for t in np.linspace(0, .62, 20)], 4); c = [(f(36 + 20 * math.cos(t) * (1 - t / 8.5) - 4), 40 + 19 * math.sin(t) * (1 - t / 8.5)) for t in np.linspace(.9, 6.2, 36)]; sp(c, 4)
        for cx, cy, a, l, w in ((46, 84, 3.5, 26, 6), (38, 70, 2.6, 22, 5), (30, 60, 2.3, 20, 5), (18, 32, 4.1, 17, 4), (34, 20, 5.0, 14, 4), (52, 66, -.2, 12, 4), (12, 48, 3.0, 12, 4)): leaf(f(cx), cy, g(a), l, w)
    for a, l, w in ((-1.571, 40, 7), (-1.05, 26, 5), (-2.09, 26, 5), (1.571, 18, 6)): leaf(64, 84, a, l, w)
    leaf(64, 40, -1.571, 24, 8); leaf(0, 100, -1.1, 26, 6); leaf(128, 100, -2.04, 26, 6); cv2.line(pap, (0, 4), (128, 4), 1, 4); cv2.line(pap, (0, hh - 6), (128, hh - 6), 1, 4); pp = np.tile(pap, (1, 8))[..., None]; C[p0:] = hx('#dccfa9') * (1 - pp) + hx('#2a211a') * pp; C[p0:] *= (.9 + .2 * noise(hh, W, 8, 14, 4, False))[..., None]
    save('lidpaint', C / 1.1, noise(H, W, 90, 15, 2, False) * .5, np.full((H, W), .82, np.float32), 1.0, None, 84)

def waxwood():
    """Old waxed oak, calmer and finer than the weathered planks of the ships. One picture = 1 m. Grain along u."""
    N = 1024; r = np.random.default_rng(12); y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; st = lambda fu, fv, s, o=3: sum((.5 ** k) * cv2.resize(np.pad(np.random.default_rng(s * 17 + k).random((fv * 2 ** k, fu * 2 ** k)).astype(np.float32), 2, mode='wrap'), (int(N * (1 + 4 / (fu * 2 ** k))), int(N * (1 + 4 / (fv * 2 ** k)))), interpolation=cv2.INTER_CUBIC)[int(N * 2 / (fv * 2 ** k)):, int(N * 2 / (fu * 2 ** k)):][:N, :N] for k in range(o)) / sum(.5 ** k for k in range(o))
    ph = y * 15 + 3.4 * st(2, 3, 1, 2) + .9 * st(4, 12, 2, 2); fr = ph - np.floor(ph); early = np.exp(-((fr - .12) / .11) ** 2); late = np.clip((fr - .55) / .45, 0, 1); fib = st(14, 420, 3, 1); tone = st(3, 9, 4, 3); c = .80 - .10 * early - .07 * late + (fib - .5) * .13 + (tone - .5) * .22; h = fib * .25 - early * .25; pore = np.zeros((N, N), np.float32)
    for _ in range(15000):
        a, b = r.random(2); i, j = int(a * N), int(b * N)
        if r.random() > .16 + .84 * early[j, i]: continue
        L = int(r.uniform(3, 14)); s = r.uniform(-.03, .03); v = r.uniform(.2, .6); q = (i + np.arange(L)) % N; w = (j + np.round(np.arange(L) * s).astype(int)) % N; pore[w, q] = np.maximum(pore[w, q], v)
    ray = np.zeros((N, N), np.float32)
    for _ in range(420): a, b = r.random(2) * N; cv2.ellipse(ray, (int(a), int(b)), (int(r.uniform(5, 17)), int(r.uniform(1, 2.4))), r.uniform(-16, -7), 0, 360, float(r.uniform(.3, 1)), -1, cv2.LINE_AA)
    ray = cv2.GaussianBlur(ray, (0, 0), .8); c = c * (1 - pore * .42) + ray * .055; h = h - pore * 1.3 + ray * .1; save('waxwood', np.stack([c, c * (.985 - .02 * late), c * (.955 - .05 * late)], 2), h, np.clip(.66 + pore * .3 + (tone - .5) * .5, 0, 1), .55, 1 - pore * .35, 80)

def wicker():
    N = 256; y, x = np.mgrid[0:N, 0:N] / N; R, S = 16, 8; row = np.floor(y * R).astype(int); fy = y * R - row; ph = x * S * np.pi + (row % 2) * np.pi; over = np.sin(ph); r = np.random.default_rng(6); val = r.random((R, 1))[row, 0]; prof = np.sqrt(np.clip(1 - (fy * 2 - 1) ** 2, 0, 1)); h = prof * (.55 + .45 * over); st = np.cos((x * S * np.pi + np.pi / 2) % np.pi - np.pi / 2) if False else np.clip(1 - np.abs(((x * S + .5) % 1) - .5) * 5, 0, 1); hs = np.sqrt(st) * .55; stake = hs > h; H_ = np.maximum(h, hs); fib = noise(N, N, 24, 3, 2); c = (.50 + .45 * H_) * (.80 + .35 * val) * (.82 + .36 * fib); col = np.stack([c * 1.06, c * .82, c * .54], 2) * 1.0; col[stake] *= .82; deep = np.clip((H_ - .12) / .25, 0, 1); col *= (.25 + .75 * deep)[..., None]; save('wicker', col, H_ * 3.2, np.full((N, N), .95, np.float32), 1.0, .3 + .7 * deep, 86)
for n, f in dict(delft=delft, carpet=carpet, lidpaint=lidpaint, waxwood=waxwood, wicker=wicker).items():
    if not WANT or n in WANT: f()

"""Trees and dune shrubs, shaped by the sea wind. Usage: python flora.py <out.glb> [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
COL.update(bark=(.20, .15, .10), leaf=(.14, .22, .06), leaf2=(.30, .34, .20), berry=(.85, .32, .04), timber=(.2, .12, .07)); OUT = []
def leafy(K, P, n, size, mat, r, core):
    """Cards that each carry a twig full of leaves (the picture is drawn in js/art.js)."""
    c = sum(P, V(0, 0, 0)) / len(P); rad = max((p - c).length for p in P) + size
    for i in range(n):
        p = P[i % len(P)] + V(r.gauss(0, 1), r.gauss(0, .55), r.gauss(0, 1)) * core; d = p - c; o = clamp(d.length / rad, 0, 1); nr = (d.normalized() * .8 + V(r.uniform(-.7, .7), r.uniform(-.1, .9), r.uniform(-.7, .7))).normalized(); a = nr.cross(V(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(); b = nr.cross(a); s = size * r.uniform(.7, 1.2) / 2
        shade = (.40 + .60 * o ** 1.4) * (.68 + .32 * clamp((p.y - c.y) / rad + .5, 0, 1)) * r.uniform(.85, 1.15); K.raw([p - a * s - b * s, p + a * s - b * s, p + a * s + b * s, p - a * s + b * s], [[0, 1, 2, 3]], mat, shade, [(0, 0), (1, 0), (1, 1), (0, 1)], None, True)
def tree(name, seed, h, lean, n, far=False):  # far = the same tree for a distance: only the thick branches, few and large leaf cards
    K = Kit(seed); r = K.r; tips = []; D = Kit(seed); D.r = r
    def grow(p, d, l, rad, lvl):
        pts = [p]; q = p
        for i in range(4): d = (d + V(r.uniform(-.16, .16) + lean * .10, r.uniform(-.02, .10), r.uniform(-.16, .16))).normalized(); q = q + d * l / 4; pts.append(q)
        (D if far else K).tube(pts, (lambda q: rad * (lerp(1, .62, q) + .9 * (1 - q) ** 9)) if not lvl else rad, 'bark', 11 if not lvl else 7 if lvl < 2 else 5, rad * .62, caps=False, jitter=.1)
        if far and lvl < 3: st = r.getstate(); K.tube(pts[::2], [rad, rad * .8, rad * .62][min(2, lvl)] if lvl else (lambda q: rad * (lerp(1, .62, q) + .9 * (1 - q) ** 9)), 'bark', 5 if not lvl else 3, rad * .62, caps=False, jitter=0); r.setstate(st)
        if lvl >= 3: tips.append(q); tips.append(pts[2]); return
        k = 3 if lvl else 4
        for i in range(k): a = i / k * math.tau + r.uniform(-.5, .5); s = r.uniform(.55, .95); grow(pts[-1 if i else 3], (d * .75 + V(math.cos(a) * s + lean * .3, r.uniform(.05, .5), math.sin(a) * s)).normalized(), l * r.uniform(.60, .80), rad * .58, lvl + 1)
    grow(V(0, -.4, 0), V(lean * .2, 1, 0).normalized(), h * .40, h * .036, 0)
    if far: tips = tips[::3]; leafy(K, tips, n // 6, h * .30, 'leaf', r, h * .050)
    else: leafy(K, tips, n, h * .135, 'leaf', r, h * .050)
    o = K.build(name, dist=1.2, samples=12, floor=.3); OUT.append(o)
def bush(name, seed, n):
    K = Kit(seed); r = K.r; tips = []
    for i in range(16):
        a = r.uniform(0, 6.28); d = V(math.cos(a) * r.uniform(.3, 1), r.uniform(.6, 1.1), math.sin(a) * r.uniform(.3, 1)); p = V(math.cos(a) * .12, -.1, math.sin(a) * .12); q = p + d * r.uniform(.6, 1.05); K.tube([p, p.lerp(q, .5) + V(r.uniform(-.1, .1), .05, r.uniform(-.1, .1)), q], .022, 'bark', 4, .008, caps=False); tips += [q, p.lerp(q, .65)]
    leafy(K, tips, n, .44, 'leaf2', r, .12)
    o = K.build(name, dist=.6, samples=12, floor=.35); OUT.append(o)
if __name__ == '__main__':
    reset(); SOFT.update(leaf=.72, leaf2=.72, berry=.8); tree('tree1', 5, 8.5, .25, 620); tree('tree2', 9, 6.2, 1.0, 460); tree('tree1f', 5, 8.5, .25, 620, True); tree('tree2f', 9, 6.2, 1.0, 460, True); bush('bush', 3, 190); export(OUT, sys.argv[1]); print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT})
    if len(sys.argv) > 2:
        for i, o in enumerate(OUT): o.location.x = (0, 9, 0, 9, 14.5)[i]; o.location.y = (0, 0, -9, -9, 0)[i]
        preview(os.path.abspath(sys.argv[2]), (7, 3.4, 17), (6.6, 3.6, 0), samples=20, fov=50, size=(1100, 560), sun=(-.5, .8, .7)); print('rendered')

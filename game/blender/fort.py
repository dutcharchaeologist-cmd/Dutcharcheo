"""A small seventeenth-century fort in parts, a treasure chest and a diving bell. Usage: python fort.py <out.glb> [preview.png]
Every wall part is 4 m wide along x and looks outwards along +z; y = 0 is the yard."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amsterdam as A
from amsterdam import *
OUT = L.OUT
def merlon(K, M, w=1.05, h=.95, d=.62): bx(K, w, h, d, 'brick2', M @ T(0, h / 2, 0)); K.box(w + .14, .12, d + .14, 'stone', M @ T(0, h + .05, 0), .02)
def muur():
    K = Kit(201); H = 4.4; bx(K, 4.02, H + 3.2, 1.15, 'brick', T(0, (H - 3.2) / 2, 0)); bx(K, 4.02, .8, 1.45, 'stone', T(0, .1, .03)); bx(K, 4.04, .20, 1.40, 'stone', T(0, H - .55, .03)); K.box(4.04, .16, 1.36, 'stone', T(0, H + .04, 0), .02)
    for x in (-1, 1): merlon(K, T(x, H + .10, .30))
    K.poly([(0, -3), (.95, -3), (.42, 2.9), (0, 3.3)], .75, 'brick2', T(0, 0, .5, 0, -math.pi / 2, 0), 0)  # buttress
    for y in (1.9,): K.box(.34, .5, .08, 'black', T(-1.1, y, .58), 0); bx(K, .5, .1, .1, 'stone', T(-1.1, y + .3, .60)); K.box(.34, .5, .08, 'black', T(1.1, y, .58), 0); bx(K, .5, .1, .1, 'stone', T(1.1, y + .3, .60))
    for i in range(4): K.box(4.0, .08, .34, 'deck', T(0, 3.16, -.78 - i * .37), .01, K.r.uniform(.85, 1.05))  # wall walk
    for x in (-1.9, 1.9): K.rod(V(x, -.3, -2.05), V(x, 4.1, -2.05), .08, 'timber', n=7); K.rod(V(x, 2.3, -2.05), V(x, 3.1, -1.2), .06, 'timber', n=6)
    K.rod(V(-2, 3.0, -2.05), V(2, 3.0, -2.05), .08, 'timber', n=6); K.rod(V(-2, 4.05, -2.05), V(2, 4.05, -2.05), .045, 'timber', n=6); done(K, 'fmuur', 201, dist=1.6)
def hoek():
    K = Kit(203); R = 2.9; K.lathe([(R + .75, -3.2), (R + .35, .2), (R, 1.0), (R, 4.7), (R + .32, 5.1), (R + .32, 5.5), (R - .5, 5.5), (R - .5, 5.35), (0, 5.35)], 22, 'brick'); [K.torus(q, .13, 'stone', T(0, y, 0), 22, 6) for q, y in ((R + .05, 1.0), (R + .34, 5.1), (R + .30, 5.55))]
    for i in range(10): a = i / 10 * math.tau + .1; merlon(K, T(math.sin(a) * (R - .05), 5.5, math.cos(a) * (R - .05), 0, a, 0), .85, .85, .5)
    for i in range(5): a = i / 5 * math.tau + .3; bx(K, .3, .9, .1, 'black', T(math.sin(a) * (R + .0), 3.2, math.cos(a) * R, 0, a, 0)); bx(K, .55, .12, .16, 'stone', T(math.sin(a) * R, 3.75, math.cos(a) * R, 0, a, 0))
    done(K, 'fhoek', 203, dist=1.8)
def poort():
    K = Kit(205); W, D, H, w, h = 8.4, 3.6, 7.0, 3.4, 2.5; ar = [(math.cos(a) * w / 2, h + math.sin(a) * w / 2) for a in [i / 14 * math.pi for i in range(15)]]
    for s in (1, -1): K.poly([(-W / 2, -3), (-W / 2, H), (W / 2, H), (W / 2, -3), (w / 2, -3)] + ar + [(-w / 2, -3)], .5, 'brick', T(0, 0, s * (D / 2 - .25), 0, 0 if s > 0 else math.pi, 0), 0); [bx(K, .5, .42, .34, 'stone', T(s2 * (w / 2 + .12 + (i % 2) * .1), .25 + i * .5, s * (D / 2 - .06))) for s2 in (1, -1) for i in range(5)]; K.tube([V(x * 1.08, h + (y - h) * 1.08, s * (D / 2 + .03)) for x, y in ar], .20, 'stone', 5); K.poly([(-.3, 0), (.3, 0), (.38, .75), (-.38, .75)], .34, 'stone', T(0, h + w / 2 - .05, s * (D / 2 + .02)), .02)
    for s in (1, -1): bx(K, .5, H + 3, D, 'brick', T(s * (W / 2 - .25), (H - 3) / 2, 0)); K.box((W - w) / 2, H - .4 + 3, D - .3, 'brick', T(s * (W + w) / 4, (H - .4 - 3) / 2, 0), 0)
    K.grid(lambda i, j: V(ar[int(round(i * 14))][0], ar[int(round(i * 14))][1], lerp(-D / 2 + .1, D / 2 - .1, j)), 14, 2, 'brick2', V(0, -1, 0)); [bx(K, W + .2, .22, D + .24, 'stone', T(0, y, 0)) for y in (4.75, H)]
    for x in (-2.2, 0, 2.2): lwin(K, T(x, 5.85, D / 2 + .02), .72, 1.15, False)
    K.box(1.1, 1.3, .14, 'stone', T(0, 4.0 + .0, D / 2 + .24), .05); K.poly([(-.36, .42), (.36, .42), (.36, -.05), (0, -.5), (-.36, -.05)], .08, 'red', T(0, 4.03, D / 2 + .32), .01); [K.box(.12, .12, .05, 'gold', T(0, 4.03 + y, D / 2 + .38, 0, 0, math.pi / 4), 0) for y in (.24, 0, -.24)]
    rh = 2.7
    for s in (1, -1): a, b, nn = V(0, H, s * (D / 2 + .35)), V(0, H + rh, 0), V(0, D / 2, s * rh).normalized(); K.grid(lambda i, j: a.lerp(b, j) + V(lerp(-W / 2 - .2, W / 2 + .2, i), 0, 0) + nn * .1, 6, 4, 'tiles', nn, 1, lambda i, j, p: (p.x / 2, j * 1.6)); K.poly([(-D / 2, 0), (D / 2, 0), (0, rh)], .4, 'brick', T(s * (W / 2 - .2), H, 0, 0, math.pi / 2, 0), 0)
    bx(K, W + .5, .16, .24, 'stone', T(0, H + rh + .12, 0))
    for s in (1, -1):  # gate leaves, thrown open to the inside
        M = T(s * w / 2, 0, -D / 2 + .2, 0, s * -1.45 if s < 0 else 1.45, 0); [K.box(.27, 3.7 - abs(i - 2.5) * .10, .09, 'door', M @ T((-s) * (.16 + i * .275), 1.85, 0), .01, K.r.uniform(.85, 1.1)) for i in range(6)]; [K.box(1.6, .12, .05, 'iron', M @ T(-s * .84, y, .07), .01) for y in (.7, 2.0, 3.1)]
    done(K, 'fpoort', 205, dist=2.2)
def toren():
    K = Kit(207); W, H = 7.2, 12.5; bx(K, W, H + 2, W, 'brick', T(0, H / 2 - 1, 0)); bx(K, W + .5, 1.2, W + .5, 'stone', T(0, .1, 0)); [bx(K, W + .24, .26, W + .24, 'stone', T(0, y, 0)) for y in (4.4, 8.4)]; bx(K, W + .7, .5, W + .7, 'stone', T(0, H, 0))
    for a in range(4):
        R = T(0, 0, 0, 0, a * math.pi / 2, 0); [bx(K, .55, .4, .3, 'stone', R @ T(s * (W / 2 - .2), .9 + i * .8, W / 2 - .06)) for s in (1, -1) for i in range(14)]
        for y in ((6.2, 10.2) if a == 0 else (2.6, 6.2, 10.2)): [lwin(K, R @ T(x, y, W / 2 + .02), .85, 1.5, y > 5) for x in (-1.7, 1.7)]
        for x in (-2.6, -.87, .87, 2.6): merlon(K, R @ T(x, H + .24, W / 2 + .05), .95, .9, .5)
        K.grid(lambda i, j: (R @ V(lerp(-W / 2 + .5, W / 2 - .5, i) * (1 - j * .86), H + .3 + j * 4.2, (W / 2 - .5) * (1 - j * .86))), 6, 6, 'tiles2', (R.to_3x3() @ V(0, .6, .8)), 1, lambda i, j, p: (lerp(-W / 2, W / 2, i) * (1 - j) / 2, j * 2.4))
    K.lathe([(.62, 0), (.62, 1.2), (.85, 1.3), (.1, 2.3), (0, 2.3)], 8, 'tiles2', T(0, H + 4.4, 0)); K.rod(V(0, H + 6.4, 0), V(0, H + 12.2, 0), .07, 'spar', n=8); K.ball(.14, 'gold', T(0, H + 12.3, 0), 8)
    ldoor(K, T(0, .75, W / 2 + .04), 1.5, 2.6); stoep(K, T(0, 0, W / 2 + .2), 3.0, 4); done(K, 'ftoren', 207, dist=2.4)
def barak():
    K = Kit(209); W, D, H, rh = 8.6, 4.8, 2.7, 2.5; bx(K, W, H + .8, D, 'timber', T(0, H / 2 - .4, 0)); [K.box(W + .04, .20, .05, 'timber', T(0, .15 + i * .26, D / 2 + .03, -.12), .01, K.r.uniform(.8, 1.15)) for i in range(10)]
    for s in (1, -1): a, b, nn = V(0, H - .15, s * (D / 2 + .5)), V(0, H + rh, 0), V(0, D / 2, s * rh).normalized(); K.grid(lambda i, j: a.lerp(b, j) + V(lerp(-W / 2 - .4, W / 2 + .4, i), 0, 0) + nn * (.22 + .03 * math.sin(i * 31 + j * 17)), 14, 7, 'thatch', nn, 1, lambda i, j, p: (p.x / 2, j * 1.7)); K.poly([(-D / 2, 0), (D / 2, 0), (0, rh)], .2, 'timber', T(s * (W / 2 - .1), H, 0, 0, math.pi / 2, 0), 0)
    ldoor(K, T(-1.6, 0, D / 2 + .08), 1.1, 2.0); lwin(K, T(1.6, 1.5, D / 2 + .08), .9, .9, False, False); K.box(2.4, .08, .5, 'timber', T(1.6, .5, D / 2 + .7), .01); [K.rod(V(1.6 + x, 0, D / 2 + .7), V(1.6 + x, .5, D / 2 + .7), .05, 'timber', n=6) for x in (-1, 1)]; done(K, 'fbarak', 209, dist=1.4)
def klein():
    K = Kit(211); K.rod(V(0, -.2, 0), V(0, 1.35, 0), .07, 'iron', n=8); [K.tube([V(math.cos(a) * .10, 1.3, math.sin(a) * .10), V(math.cos(a) * .32, 1.5, math.sin(a) * .32), V(math.cos(a) * .36, 1.95, math.sin(a) * .36)], .022, 'iron', 5) for a in [i / 8 * math.tau for i in range(8)]]; [K.torus(q, .022, 'iron', T(0, y, 0), 16, 5) for q, y in ((.32, 1.5), (.36, 1.93))]; [K.rod(V(math.cos(a) * .24, 1.55, math.sin(a) * .24), V(-math.cos(a) * .12, 2.02, -math.sin(a) * .16), .06, 'timber', n=6) for a in [i / 5 * math.tau for i in range(5)]]; K.ball(.22, 'lamp', T(0, 1.72, 0, s=(1, .8, 1)), 8); [K.rod(V(math.cos(a) * .42, -.1, math.sin(a) * .42), V(0, .75, 0), .035, 'iron', n=6) for a in (0, 2.09, 4.19)]; done(K, 'vuurkorf', 211, dist=.5)
    K = Kit(213); W, H, D = 1.55, .62, .92  # treasure chest: box, lid (hinge at the back), and what lies in it
    for s in (1, -1): [K.box(W, H / 3 - .012, .06, 'oak', T(0, H / 6 + i * H / 3, s * (D / 2 - .03)), .008, K.r.uniform(.85, 1.1)) for i in range(3)]; K.box(.06, H, D - .1, 'oak', T(s * (W / 2 - .03), H / 2, 0), .008)
    K.box(W, .06, D, 'dark', T(0, .03, 0), .005)
    for x in (-.6, 0, .6): K.box(.10, H + .02, .025, 'iron', T(x, H / 2, D / 2 + .006), .004); K.box(.10, H + .02, .025, 'iron', T(x, H / 2, -D / 2 - .006), .004); [K.ball(.022, 'iron', T(x, y, D / 2 + .024), 6) for y in (.08, .24, .40, .55)]
    K.box(.30, .28, .05, 'gold', T(0, .46, D / 2 + .03), .01); K.box(.05, .10, .06, 'black', T(0, .44, D / 2 + .035), 0); [K.torus(.10, .022, 'iron', T(s * (W / 2 + .03), .36, 0, 0, 0, math.pi / 2), 12, 5) for s in (1, -1)]; [K.box(.14, .10, .14, 'dark', T(x, -.04, z), .02) for x in (-.62, .62) for z in (-.32, .32)]; done(K, 'skist', 213, dist=.5)
    K = Kit(214); ring = [(math.cos(a) * D / 2, math.sin(a) * .36) for a in [i / 9 * math.pi for i in range(10)]]; K.grid(lambda i, j: V(lerp(-W / 2, W / 2, i), ring[int(round(j * 9))][1], D / 2 - ring[int(round(j * 9))][0]), 4, 9, 'oak', lambda p: V(0, p.y + .1, p.z - D / 2), 1); K.grid(lambda i, j: V(lerp(-W / 2 + .04, W / 2 - .04, i), ring[int(round(j * 9))][1] * .86, D / 2 - ring[int(round(j * 9))][0] * .9), 2, 9, 'dark', lambda p: V(0, -1, 0), 1); [K.poly([(z, y) for z, y in ring], .05, 'oak', T(s * (W / 2 - .025), 0, D / 2, 0, math.pi / 2, 0), 0) for s in (1, -1)]
    for x in (-.6, 0, .6): K.tube([V(x, y * 1.03 + .01, D / 2 - z * 1.02) for z, y in ring], .03, 'iron', 4)
    K.box(.16, .24, .05, 'gold', T(0, .0, D + .035), .01); done(K, 'sdeksel', 214, dist=.5)
    K = Kit(215); r = K.r; K.grid(lambda i, j: V(lerp(-.70, .70, i), .40 + .20 * math.sin(i * math.pi) * math.sin(j * math.pi) + .025 * math.sin(i * 37 + j * 23), lerp(-.38, .38, j)), 16, 10, 'gold', V(0, 1, 0))
    for i in range(90): x, z = r.uniform(-.62, .62), r.uniform(-.32, .32); y = .42 + .20 * math.sin((x / 1.4 + .5) * math.pi) * math.sin((z / .76 + .5) * math.pi); K.lathe([(0, .012), (.036, .012), (.036, 0), (0, 0)], 9, 'gold' if r.random() < .7 else 'steel', T(x, y, z, r.uniform(-.7, .7), r.uniform(0, 6), r.uniform(-.7, .7)))
    K.lathe([(.0, 0), (.07, .0), (.03, .05), (.03, .13), (.10, .20), (.11, .30), (.09, .30)], 14, 'gold', T(-.30, .56, .05, .5, 0, .35)); [K.ball(.030, ['red', 'crown', 'moss'][i % 3], T(r.uniform(-.5, .5), .60, r.uniform(-.2, .2)), 6) for i in range(9)]; K.tube([V(.1 + .22 * math.cos(a), .60 + .03 * math.sin(a * 3), .02 + .16 * math.sin(a)) for a in [i / 18 * math.tau for i in range(19)]], .018, 'white', 5); done(K, 'sgoud', 215, dist=.4)
def duiken():
    K = Kit(217); K.lathe([(1.12, 0), (1.10, .1), (1.02, .9), (.84, 1.5), (.45, 1.82), (0, 1.90)], 24, 'steel'); K.lathe([(1.04, 0), (.96, .9), (.78, 1.45), (0, 1.8)], 24, 'black'); [K.torus(q, .05, 'iron', T(0, y, 0), 24, 6) for q, y in ((1.13, .04), (1.05, .78), (.86, 1.46))]; K.torus(.20, .05, 'iron', T(0, 2.08, 0, math.pi / 2), 14, 6)
    for a in range(3): b = a * 2.09; K.rod(V(math.cos(b) * 1.05, .05, math.sin(b) * 1.05), V(math.cos(b) * .75, -1.05, math.sin(b) * .75), .025, 'rope', n=5); K.ball(.17, 'dark', T(math.cos(b) * .75, -1.12, math.sin(b) * .75, s=(1, 1.3, 1)), 8)
    K.lathe([(0, .05), (.82, .05), (.82, 0), (0, 0)], 16, 'deck', T(0, -.95, 0)); K.lathe([(.0, .02), (.20, .02), (.24, -.03)], 14, 'glass', T(0, 1.05, 1.0, 1.35)); K.torus(.23, .035, 'gold', T(0, 1.05, 1.0, 1.35), 14, 5); done(K, 'duikklok', 217, dist=.8)
    K = Kit(219); r = K.r
    for i in range(5): K.box(r.uniform(.22, .34), .06, r.uniform(1.6, 3.2), 'timber', T(r.uniform(-.9, .9), r.uniform(-.05, .1), r.uniform(-.6, .6), r.uniform(-.1, .1), r.uniform(-.6, .6), r.uniform(-.1, .1)), .01, r.uniform(.7, 1.1))
    K.rod(V(-1.6, .05, -.4), V(1.9, .12, .5), .13, 'spar', n=8); K.tube([V(1.2, .16, .3), V(1.6, .1, .9), V(2.3, .0, .8)], .03, 'rope', 5); done(K, 'wrakhout', 219, dist=.6)
if __name__ == '__main__':
    A.COL.update(crown=(.03, .10, .30), cobble=(.4, .38, .34), black=(.01, .01, .01), sail=(.8, .72, .58)); reset(); OUT.clear(); muur(); hoek(); poort(); toren(); barak(); klein(); duiken(); export(OUT, sys.argv[1]); print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT})
    if len(sys.argv) > 2:
        X = dict(fmuur=(0, 0), fhoek=(5.6, 0), fpoort=(14, 0), ftoren=(25, -2), fbarak=(36, 0), vuurkorf=(41.8, 1), skist=(43.6, 1), sdeksel=(45.6, 1), sgoud=(47.6, 1), duikklok=(50.4, 0), wrakhout=(54.5, 0))
        for o in OUT: o.location.x, o.location.y = X[o.name][0], -X[o.name][1]
        for f, c, l, v in (('', (20, 9, 42), (19, 6, 0), 52), ('_2', (47, 2.6, 9.5), (47.6, .9, 0), 62)): preview(os.path.abspath(sys.argv[2]).replace('.png', f + '.png'), c, l, samples=12, fov=v, size=(1300, 620), sun=(.5, .7, .8))
        print('rendered')

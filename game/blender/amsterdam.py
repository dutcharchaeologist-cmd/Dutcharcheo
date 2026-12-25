"""Amsterdam around 1650, and small things for the hamlets. Usage: python amsterdam.py <city|town> <out.glb> [preview.png]
Windows are only a pane and a frame: the lead between the panes and the room behind the glass are drawn by the game (js/interior.js)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land as L
from land import *
OUT = L.OUT
def bx(K, w, h, d, m, M, var=1.0): K.box(w, h, d, m, M, 0, var, .05)
def lwin(K, M, w, h, shut=True, arch=True):  # light cross window
    bx(K, w, h, .04, 'glass', M @ T(0, 0, -.03))
    for s in (1, -1): bx(K, .10, h + .18, .14, 'trim', M @ T(s * (w / 2 + .03), 0, .01)); bx(K, w + .16, .10, .15, 'trim', M @ T(0, s * (h / 2 + .035), .012))
    bx(K, .075, h, .11, 'trim', M); bx(K, w, .075, .11, 'trim', M @ T(0, h * .10, 0)); bx(K, w + .3, .08, .22, 'stone', M @ T(0, -h / 2 - .12, .05))
    if arch: bx(K, w + .34, .17, .07, 'stone', M @ T(0, h / 2 + .19, .012))
    if shut:
        for s in (1, -1): S = M @ T(s * (w / 2 + .09 + w * .17), -h * .215, .07, 0, s * -.12, 0); bx(K, w * .34, h * .57, .05, 'shut', S); K.poly([(-w * .14, h * .25), (w * .14, h * .25), (0, 0)], .02, 'trim', S @ T(0, 0, .028), 0); K.poly([(-w * .14, -h * .25), (0, 0), (w * .14, -h * .25)], .02, 'trim', S @ T(0, 0, .028), 0)
def ldoor(K, M, w=1.05, h=2.3): bx(K, w + .34, h + .85, .14, 'stone', M @ T(0, h / 2 + .36, -.01)); K.box(w, h, .1, 'door', M @ T(0, h / 2, .045), .012); bx(K, w, .5, .05, 'glass', M @ T(0, h + .36, .05)); bx(K, w + .1, .09, .14, 'trim', M @ T(0, h + .05, .05)); [K.box(w * .36, hh, .05, 'door', M @ T(x * w, y * h, .10), .02, .85) for x in (-.24, .24) for y, hh in ((.74, h * .36), (.28, h * .36))]; K.ball(.04, 'gold', M @ T(w * .34, h * .48, .15), 7)
def stoep(K, M, w, n=3):
    for i in range(n): bx(K, w - i * .16, .17, 1.35 - i * .36, 'stone', M @ T(0, .085 + i * .17, (1.35 - i * .36) / 2))
    for s in (1, -1): K.tube([M @ V(s * (w / 2 - .06), .1, 1.25), M @ V(s * (w / 2 - .06), .95, 1.2), M @ V(s * (w / 2 - .12), 1.28, .1)], .022, 'iron', 5)
def outline(kind, w, rh):  # half outline of the gable from the eaves up: [(half width, height)]
    if kind == 'step': N = 7; return [(w / 2 * (1 - i / N) + .05, y) for i in range(N) for y in (rh * 1.10 * i / N, rh * 1.10 * (i + 1) / N)]
    if kind == 'spout': return [(w / 2, 0), (w * .13, rh * .98), (w * .13, rh * 1.16)]
    if kind == 'neck': return [(w / 2, 0), (w / 2, rh * .10), (w * .215, rh * .16), (w * .215, rh * 1.02)]
    if kind == 'bell': return [(w / 2 * (1 - ss(min(1, t * 1.25)) * .56), rh * 1.05 * t) for t in [i / 14 for i in range(15)]]
    return [(w / 2, 0), (w / 2, .5)]
def house(n, seed, w, d, fl, kind, wall, rmat, store=False, wood=False):
    K = Kit(seed); r = K.r; hs = [3.3, 3.0, 2.75, 2.5, 2.3][:fl]; h = sum(hs) + .5; rh = w * (.95 if kind != 'cornice' else .55); fz = d / 2; wl = 'clap' if wood else wall
    K.box(w, h + .8, d, wl, T(0, h / 2 - .4, 0), 0); bx(K, w + .06, .75, d + .08, 'stone', T(0, .12, 0)); sl = math.hypot(w / 2, rh)
    for s in (1, -1): a, b, nn = V(s * (w / 2 + .05), h - .05, 0), V(0, h + rh, 0), V(s * rh, w / 2, 0).normalized(); K.grid(lambda i, j: a.lerp(b, j) + nn * .10 + V(0, 0, lerp(-d / 2 + .2, d / 2 - .25, i)), 4, 3, rmat, nn, 1, lambda i, j, p: (p.z / 2, j * sl / 2))
    bx(K, .22, .16, d - .4, 'stone', T(0, h + rh + .12, 0))
    for x, z in ((w * .28, -d * .22), (-w * .28, d * .08)): bx(K, .7, 2.2, .7, 'brick', T(x, h + rh * .62, z)); bx(K, .84, .12, .84, 'stone', T(x, h + rh * .62 + 1.08, z)); [K.lathe([(.13, 0), (.11, .4), (.1, .4)], 7, 'tiles', T(x + q * .16, h + rh * .62 + 1.12, z)) for q in (1, -1)]
    for s in (1, -1):  # front and back gable
        k = kind if s > 0 else 'spout'; O = outline(k, w, rh); M = T(0, 0, s * (d / 2 - .15), 0, 0 if s > 0 else math.pi, 0); P = [(-a, h - .02 + y) for a, y in O]; K.poly(P + [(-a, b) for a, b in P[::-1]], .32, wl if not (wood and s > 0) else 'clap', M, 0)
        if s < 0: [lwin(K, M @ T(x * w, .5 + sum(hs[:f]) + hs[f] * .5, .19), 1.0, 1.5, False, False) for f in range(fl) for x in (-.24, .24)]; continue
        if k == 'step':
            N = 7
            for i in range(N): a = w / 2 * (1 - i / N) + .05; [bx(K, w / 2 / N + .12, .09, .46, 'stone', M @ T(q * (a - w / 4 / N), h + rh * 1.10 * (i + 1) / N + .03, 0)) for q in ((1, -1) if i < N - 1 else (0,))]
        elif k == 'neck':
            tp = h + rh * 1.02; K.poly([(-w * .27, 0), (w * .27, 0), (0, rh * .20)], .46, 'stone', M @ T(0, tp), .02); bx(K, w * .56, .13, .5, 'stone', M @ T(0, tp, 0)); K.ball(.14, 'stone', M @ T(0, tp + rh * .24, 0), 8)
            for q in (1, -1): bx(K, .30, rh * .84, .42, 'stone', M @ T(q * w * .185, h + rh * .58, .02)); K.tube([M @ V(q * (w * .25 + .05 + (w * .22) * (1 - math.cos(t * 1.57))), h + rh * .60 - rh * .47 * math.sin(t * 1.57), .08) for t in [i / 9 for i in range(10)]], .11, 'stone', 6); K.tube([M @ V(q * (w * .44 + math.cos(t) * .24 * (1 - t / 9)), h + rh * .24 + math.sin(t) * .24 * (1 - t / 9), .10) for t in [i * .7 for i in range(10)]], .075, 'stone', 6)
        elif k == 'bell':
            for q in (1, -1): K.tube([M @ V(q * a, h + y, .03) for a, y in O], .10, 'stone', 6)
            tp = h + rh * 1.05; K.poly([(-w * .24, 0), (w * .24, 0), (w * .13, rh * .10), (0, rh * .15), (-w * .13, rh * .10)], .44, 'stone', M @ T(0, tp - .02), .02); K.ball(.13, 'stone', M @ T(0, tp + rh * .18, 0), 8)
        elif k == 'spout': bx(K, w * .34, .12, .44, 'stone', M @ T(0, h + rh * 1.16, 0)); [K.rod(M @ V(q * w / 2, h, .10), M @ V(q * w * .13, h + rh * .98, .10), .06, 'stone', n=4) for q in (1, -1)]
        elif k == 'cornice': K.poly([(-w / 2, h), (w / 2, h), (0, h + rh)], .3, wall, M @ T(0, 0, -.5), 0); bx(K, w + .5, .5, .8, 'trim', M @ T(0, h + .30, .16)); bx(K, w + .7, .12, 1.0, 'trim', M @ T(0, h + .58, .22)); K.poly([(-w * .32, 0), (w * .32, 0), (0, w * .17)], .5, 'trim', M @ T(0, h + .62, .06), .02); K.ball(.30, 'gold', M @ T(0, h + .62 + w * .06, .30, s=(1, 1, .4)), 9)
        F = M @ T(0, 0, .17); y0 = .5; nw = 3 if w > 5.6 else 2
        for f in range(fl):
            hh = hs[f]; yc = y0 + hh * .50; wh = hh * .62
            if store:  # warehouse: big doors in the middle, small shuttered windows
                if f: bx(K, 1.5, hh * .74, .10, 'shut', F @ T(0, yc - .12, 0)); bx(K, 1.76, .16, .16, 'stone', F @ T(0, yc + hh * .32, .02)); bx(K, .05, hh * .74, .13, 'timber', F @ T(0, yc - .12, .01)); [bx(K, 1.2, .05, .13, 'iron', F @ T(0, yc - .12 + q * hh * .25, .012)) for q in (1, -1)]
                else: ldoor(K, F @ T(0, .5, 0), 1.7, 2.5)
                for q in (1, -1): X = F @ T(q * w * .34, yc, 0); bx(K, .72, hh * .42, .04, 'glass', X @ T(0, 0, -.03)); bx(K, .95, .12, .12, 'stone', X @ T(0, hh * .25, .01)); bx(K, .95, .10, .16, 'stone', X @ T(0, -hh * .25, .02)); [bx(K, .36, hh * .42, .05, 'shut', X @ T(o * .56, 0, .05, 0, o * -.2, 0)) for o in (1, -1)]
            else:
                xs = [(i - (nw - 1) / 2) * w / nw * .94 for i in range(nw)]; ww = w / nw * .50
                for i, x in enumerate(xs):
                    if f == 0 and i == (nw - 1 if seed % 2 else 0): ldoor(K, F @ T(x, .52, 0)); stoep(K, F @ T(x, 0, .02), 2.0)
                    else: lwin(K, F @ T(x, yc + (.15 if f == 0 else 0), .02), ww, wh, f < fl - 1 and (seed + f) % 3 != 0)
            if f < fl - 1: bx(K, w + .02, .10, .36, 'stone', M @ T(0, y0 + hh - .02, .02))
            y0 += hh
        for q in (1, -1): anchor(K, *(F @ V(q * w * .40, sum(hs[:2]) + .42, .02)))
        if kind == 'cornice': [bx(K, .42, h - 4.2, .16, 'stone', F @ T(q * w * .47, h / 2 + 1.9, .02)) for q in (1, -1)]; [bx(K, .34, h - 4.2, .14, 'stone', F @ T(q * w * .16, h / 2 + 1.9, .02)) for q in (1, -1)]
        else:
            gy = h + rh * (.32 if kind != 'neck' else .40)
            if store: bx(K, 1.3, rh * .42, .10, 'shut', F @ T(0, gy, .02)); bx(K, 1.5, .14, .14, 'stone', F @ T(0, gy + rh * .23, .03))
            else: lwin(K, F @ T(0, gy, .02), w * .17, rh * .34, False, False)
            by = h + rh * (.80 if kind != 'neck' else .86); bx(K, .18, .22, 1.3, 'timber', F @ T(0, by, .55)); K.torus(.10, .024, 'iron', F @ T(0, by - .22, 1.05, math.pi / 2), 10, 5); K.rod(F @ V(0, by - .3, 1.05), F @ V(0, by - (2.2 if not store else 5.5), 1.05), .014, 'rope', n=4)
        if seed % 3 == 0 and kind != 'cornice': K.box(.62, .5, .10, 'stone', F @ T(0, sum(hs[:1]) + .55, .03), .03); K.ball(.15, 'gold', F @ T(0, sum(hs[:1]) + .55, .07, s=(1, 1, .4)), 9)  # gable stone
        if seed % 4 == 1: bx(K, w * .86, .08, 1.3, 'timber', F @ T(0, 3.35, .62, .22)); [K.rod(F @ V(q * w * .40, 2.7, .05), F @ V(q * w * .40, 3.2, 1.15), .03, 'timber', n=4) for q in (1, -1)]  # awning of a shop
    done(K, n, seed, dist=1.8)

def clock(K, M, R):
    K.lathe([(0, .05), (R, .05), (R, -.05)], 28, 'black', M @ T(0, 0, 0, math.pi / 2)); K.torus(R, .05, 'gold', M @ T(0, 0, .05, math.pi / 2), 28, 5)
    for i in range(12): a = i / 12 * math.tau; bx(K, .06, R * .20, .03, 'gold', M @ T(math.sin(a) * R * .8, math.cos(a) * R * .8, .07, 0, 0, -a))
    bx(K, .08, R * .7, .03, 'gold', M @ T(R * .18, R * .28, .09, 0, 0, -.6)); bx(K, .10, R * .46, .03, 'gold', M @ T(-R * .2, .06, .09, 0, 0, 1.3))
def montelbaan():
    K = Kit(71); K.lathe([(5.6, -3.5), (5.4, 1.2), (5.0, 1.4), (4.85, 15.5), (5.3, 15.9), (5.3, 16.4), (0, 16.4)], 28, 'brick', None); K.torus(5.1, .16, 'stone', T(0, 1.5, 0), 28, 6); K.torus(5.25, .20, 'stone', T(0, 16.1, 0), 28, 6)
    for i in range(20): a = i / 20 * math.tau; bx(K, .16, .85, .16, 'stone', T(math.cos(a) * 5.0, 16.8, math.sin(a) * 5.0, 0, -a, 0))
    K.torus(5.0, .10, 'stone', T(0, 17.25, 0), 28, 5)
    for y in (5.2, 9.4, 13.2):
        for i in range(6): a = i / 6 * math.tau + y; M = T(math.sin(a) * 4.9, y, math.cos(a) * 4.9, 0, a, 0); lwin(K, M, .8, 1.5, False)
    oc = lambda R0, y0, R1, y1, m: K.lathe([(R0, y0), (R1, y1)], 8, m, T(0, 0, 0, 0, math.pi / 8, 0))
    oc(3.7, 16.4, 3.5, 23.6, 'trim'); oc(4.1, 23.6, 4.1, 24.0, 'trim'); oc(4.1, 24.0, 2.6, 25.6, 'tiles2'); oc(2.5, 25.6, 2.4, 30.4, 'trim'); oc(2.8, 30.4, 2.8, 30.7, 'trim'); oc(2.8, 30.7, 1.6, 32.4, 'tiles2'); oc(1.5, 32.4, 1.4, 35.6, 'trim'); K.lathe([(1.7, 35.6), (1.75, 36.2), (1.1, 37.4), (.5, 38.2), (.32, 40.6), (.08, 44.0)], 8, 'tiles2', T(0, 0, 0, 0, math.pi / 8, 0)); K.ball(.34, 'gold', T(0, 44.2, 0), 10); K.rod(V(0, 44.4, 0), V(0, 46.2, 0), .04, 'iron'); bx(K, .9, .5, .04, 'gold', T(.4, 45.8, 0))
    for i in range(8):
        a = i / 8 * math.tau; M = T(math.sin(a) * 3.34, 20.2, math.cos(a) * 3.34, 0, a, 0)
        if i % 2: K.poly([(-.7, -2.2), (.7, -2.2), (.7, 1.6), (0, 2.3), (-.7, 1.6)], .06, 'black', M, 0)
        else: clock(K, M @ T(0, .4, 0), 1.15)
        K.poly([(-.5, -1.8), (.5, -1.8), (.5, 1.2), (0, 1.8), (-.5, 1.2)], .06, 'black', T(math.sin(a) * 2.28, 28.0, math.cos(a) * 2.28, 0, a, 0), 0); K.poly([(-.3, -1.1), (.3, -1.1), (.3, .8), (0, 1.1), (-.3, .8)], .06, 'black', T(math.sin(a) * 1.36, 34.0, math.cos(a) * 1.36, 0, a, 0), 0)
    ldoor(K, T(0, 1.2, 5.0), 1.3, 2.6); stoep(K, T(0, 0, 5.4), 2.6, 5); done(K, 'montelbaan', 71, dist=3)
def wester():
    K = Kit(73); S = lambda w, h, y, m, d=None: K.box(w, h, d or w, m, T(0, y + h / 2, 0), 0); S(9.4, 27, -1, 'brick'); S(9.9, 1.4, -1, 'stone'); [bx(K, 1.0, 27, 1.0, 'stone', T(sx * 4.6, 12.5, sz * 4.6)) for sx in (1, -1) for sz in (1, -1)]; S(10.6, .7, 26, 'stone'); [S(9.9, .35, y, 'stone') for y in (8.6, 17.4)]
    for a in range(4):
        R = T(0, 0, 0, 0, a * math.pi / 2, 0)
        for y in (4.6, 13.2): lwin(K, R @ T(0, y, 4.72), 1.7, 4.2, False)
        K.poly([(-1.2, -3), (1.2, -3), (1.2, 1.4), (.6, 2.4), (0, 2.7), (-.6, 2.4), (-1.2, 1.4)], .10, 'black', R @ T(0, 21.4, 4.72), 0); [bx(K, 2.4, .12, .2, 'timber', R @ T(0, 18.8 + i * .7, 4.76, .5)) for i in range(7)]
        clock(K, R @ T(0, 31.2, 3.72), 1.7); [K.lathe([(.36, 0), (.30, 6.4), (.42, 6.5)], 10, 'stone', R @ T(x, 27.0, 3.95)) for x in (-3.4, 3.4)]
        [K.lathe([(.28, 0), (.22, 5.2), (.34, 5.3)], 9, 'stone', R @ T(x, 34.4, 2.8)) for x in (-2.3, 2.3)]; K.poly([(-.9, -2), (.9, -2), (.9, 1), (0, 1.9), (-.9, 1)], .08, 'black', R @ T(0, 37.0, 2.42), 0); [K.ball(.42, 'gold', R @ T(x, 34.3, 3.9), 8) for x in (-3.5, 3.5)]
    S(7.3, 7.2, 26.6, 'stone'); S(8.8, .6, 33.6, 'stone'); S(4.7, 6, 34.2, 'stone'); S(6.6, .5, 40, 'stone'); K.lathe([(2.5, 40.4), (2.3, 44.6), (2.9, 44.8), (2.9, 45.2)], 8, 'stone', T(0, 0, 0, 0, math.pi / 8, 0)); [K.poly([(-.45, -1.4), (.45, -1.4), (.45, .8), (0, 1.3), (-.45, .8)], .06, 'black', T(math.sin(a) * 2.24, 42.6, math.cos(a) * 2.24, 0, a, 0), 0) for a in [i / 8 * math.tau for i in range(8)]]
    # the imperial crown of 1638
    K.lathe([(2.4, 45.2), (2.5, 46.0), (2.35, 46.1)], 20, 'gold'); K.lathe([(2.2, 46.0), (2.5, 47.0), (2.35, 48.2), (1.6, 49.2), (.5, 49.7), (0, 49.8)], 20, 'crown'); [K.tube([V(math.cos(a) * r0, y, math.sin(a) * r0) for r0, y in ((2.45, 46), (2.75, 47.2), (2.5, 48.5), (1.6, 49.6), (.2, 50.2))], .13, 'gold', 6) for a in [i / 8 * math.tau for i in range(8)]]; [K.ball(.24, 'gold', T(math.cos(a) * 2.5, 46.6, math.sin(a) * 2.5), 7) for a in [i / 8 * math.tau + .39 for i in range(8)]]; K.ball(.55, 'gold', T(0, 50.6, 0), 10); K.rod(V(0, 51, 0), V(0, 53.4, 0), .06, 'gold'); bx(K, .9, .12, .12, 'gold', T(0, 52.5, 0))
    # the church behind it
    B = T(0, 0, -19); K.box(15, 13, 29, 'brick', B @ T(0, 5.5, 0), 0); bx(K, 15.4, 1.2, 29.4, 'stone', B @ T(0, 0, 0)); sl = math.hypot(7.7, 8)
    for s in (1, -1): a, b, nn = V(s * 7.8, 12, -19), V(0, 20, -19), V(s * 8, 7.7, 0).normalized(); K.grid(lambda i, j: a.lerp(b, j) + V(0, 0, lerp(-14.7, 14.7, i)), 6, 5, 'tiles2', nn, 1, lambda i, j, p: (p.z / 2, j * sl / 2)); [lwin(K, B @ T(s * 7.52, 6.2, -11 + i * 5.5, 0, s * math.pi / 2, 0), 2.3, 7.2, False) for i in range(5)]; [bx(K, .7, 12, 1.0, 'stone', B @ T(s * 7.6, 5.6, -13.8 + i * 5.5)) for i in range(6)]
    K.poly([(-7.6, 12), (7.6, 12), (0, 20.4)], .4, 'brick', B @ T(0, 0, -14.3), 0); done(K, 'wester', 73, dist=3)
def harbour():
    K = Kit(75)  # quay wall, 6 m: brick on piles, bluestone edge
    K.box(6.02, 3.4, .5, 'brick2', T(0, .15, -.25), 0); K.box(6.02, 1.6, .55, 'timber', T(0, -2.3, -.22), 0); K.box(6.02, .24, 2.3, 'stone', T(0, 1.93, -1.02), .03); [K.rod(V(x, -4, .12), V(x, .5, .12), .15, 'timber', n=8) for x in (-2.5, -.5, 1.5)]; bx(K, 6.02, .26, .2, 'timber', T(0, .35, .16)); K.torus(.16, .035, 'iron', T(1, 1.2, .06), 12, 6); done(K, 'kade', 75)
    K = Kit(76); L_ = 13.6; up = lambda u: 1.15 * (1 - (2 * u / L_) ** 2) ** .8 if abs(2 * u / L_) < 1 else 0  # arched bridge over the canal
    K.grid(lambda i, j: V(lerp(-2.6, 2.6, i), 2.06 + up((j - .5) * L_), (j - .5) * L_), 2, 18, 'cobble', V(0, 1, 0), 1, lambda i, j, p: (p.x * .35, p.z * .35))
    for s in (1, -1):
        P = [((j / 18 - .5) * L_, 2.02 + up((j / 18 - .5) * L_)) for j in range(19)]; A = [(math.cos(a) * 4.4, -.35 + math.sin(a) * 2.6) for a in [i / 12 * math.pi for i in range(13)]]; K.poly(P + [(L_ / 2, -2.6), (4.4, -2.6)] + A + [(-4.4, -2.6), (-L_ / 2, -2.6)], .45, 'brick', T(s * 2.45, 0, 0, 0, math.pi / 2, 0), 0); K.tube([V(s * 2.7, y + 0, -z) for z, y in A], .18, 'stone', 5); K.tube([V(s * 2.45, y + .98, z) for z, y in P], .06, 'iron', 5); [K.rod(V(s * 2.45, y - .05, z), V(s * 2.45, y + .98, z), .035, 'iron', n=5) for z, y in P[::2]]; [K.lathe([(.22, -.1), (.2, 1.15), (.28, 1.2), (.0, 1.5)], 8, 'stone', T(s * 2.45, 2.0, q * L_ * .49)) for q in (1, -1)]
    K.grid(lambda i, j: V(lerp(-2.4, 2.4, i), A[int(round(j * 12))][1], A[int(round(j * 12))][0]), 1, 12, 'brick2', V(0, -1, 0)); done(K, 'boogbrug', 76, dist=2)
    K = Kit(77); L_ = 12.6; dk = lambda u: 2.06 + .75 * (1 - (2 * u / L_) ** 2) ** .8 if abs(2 * u / L_) < 1 else 2.06  # wooden drawbridge
    for i in range(42): z = (i / 41 - .5) * L_; K.box(4.0, .10, .28, 'deck', T(0, dk(z), z), .01, K.r.uniform(.85, 1.05))
    for s in (1, -1): K.tube([V(s * 1.9, dk(z) - .22, z) for z in [(-.5 + j / 10) * L_ for j in range(11)]], .15, 'timber', 6); K.tube([V(s * 1.92, dk(z) + .95, z) for z in [(-.5 + j / 10) * L_ for j in range(11)]], .05, 'trim', 5); [K.rod(V(s * 1.92, dk(z), z), V(s * 1.92, dk(z) + .95, z), .05, 'trim', n=5) for z in [(-.5 + j / 10) * L_ for j in range(11)]]; [K.rod(V(s * 1.5, -3.4, z), V(s * 1.5, 2.3, z), .17, 'timber', n=8) for z in (-3.4, 3.4)]; K.box(.34, 6.6, .34, 'trim', T(s * 2.05, 5.2, 3.3), .03); K.box(.26, .3, 9.2, 'trim', T(s * 1.55, 8.5, 1.4, .10), .03); K.rod(V(s * 1.55, 8.9, -3.0), V(s * 1.7, dk(-1.6), -1.6), .03, 'iron', n=5)
    K.box(4.6, .36, .36, 'trim', T(0, 8.2, 3.3), .03); K.box(3.4, .8, .9, 'timber', T(0, 8.0, 5.7), .03); done(K, 'ophaalbrug', 77, dist=2)
    K = Kit(78)  # harbour crane with treadwheel
    K.box(3.4, 3.2, 3.8, 'clap', T(0, 2.2, 0), .02); K.lathe([(2.9, 3.8), (.5, 6.6), (0, 6.7)], 8, 'tiles', T(0, 0, 0, 0, math.pi / 8, 0)); [K.rod(V(sx * 1.6, 0, sz * 1.8), V(sx * 1.6, 1.2, sz * 1.8), .16, 'timber', n=8) for sx in (1, -1) for sz in (1, -1)]; K.rod(V(0, 1, 0), V(0, 9.2, 0), .30, 'timber', n=10); K.rod(V(0, 5.6, .3), V(0, 10.8, 7.2), .20, 'timber', r1=.14, n=8); K.rod(V(0, 9.0, 0), V(0, 10.7, 7.0), .06, 'rope'); K.rod(V(0, 10.7, 7.1), V(0, 4.0, 7.1), .03, 'rope'); K.torus(.14, .04, 'iron', T(0, 3.85, 7.1, 0, 0, math.pi / 2), 12, 5); [K.torus(1.7, .10, 'timber', T(s * 1.95, 2.4, 0, 0, 0, math.pi / 2), 24, 5) for s in (1, 1.35)]; [bx(K, .7, .06, .26, 'timber', T(2.28, 2.4 + math.sin(a) * 1.6, math.cos(a) * 1.6, -a)) for a in [i / 14 * math.tau for i in range(14)]]; done(K, 'kraan', 78, dist=1.5)
    K = Kit(79)  # market stall
    for sx in (1, -1): [K.rod(V(sx * 1.3, 0, z), V(sx * 1.3, 2.35 if z > 0 else 2.0, z), .045, 'timber', n=6) for z in (.8, -.8)]
    K.grid(lambda i, j: V(lerp(-1.6, 1.6, i), lerp(2.45, 1.95, j) + .05 * math.sin(i * 19), lerp(1.15, -1.15, j)), 16, 4, 'sail', V(0, 1, 0)); K.box(2.7, .08, 1.2, 'timber', T(0, .9, 0), .01); bx(K, 2.6, .8, .05, 'timber', T(0, .48, -.55))
    for i in range(6): x = -1.1 + i * .44; K.box(.40, .16, .5, 'timber', T(x, 1.02, K.r.uniform(-.2, .25)), .01); [K.ball(K.r.uniform(.07, .10), ['red', 'moss', 'gold', 'white'][(i + j) % 4], T(x + K.r.uniform(-.13, .13), 1.14, K.r.uniform(-.25, .3)), 6) for j in range(6)]
    done(K, 'kraam', 79, dist=.8)
    K = Kit(80); K.rod(V(0, 0, 0), V(0, 3.1, 0), .07, 'timber', r1=.05, n=8); K.box(.34, .06, .34, 'iron', T(0, 3.1, 0), 0); K.box(.26, .36, .26, 'lamp', T(0, 3.32, 0), 0); K.lathe([(.25, 0), (.05, .22), (0, .26)], 4, 'iron', T(0, 3.5, 0, 0, math.pi / 4, 0)); [K.rod(V(a * .15, 3.12, b * .15), V(a * .15, 3.5, b * .15), .012, 'iron', n=4) for a in (1, -1) for b in (1, -1)]; done(K, 'lantaarn', 80, dist=.5)
def rural():
    K = Kit(90); [K.rod(V(x, -.3, 0), V(x, 1.15, 0), .055, 'timber', n=6) for x in (-1.75, 0, 1.75)]; [K.box(3.6, .09, .04, 'timber', T(0, y, .06, 0, 0, K.r.uniform(-.01, .01)), .01) for y in (.45, .85)]; [K.box(.08, 1.0, .03, 'timber', T(-1.6 + i * .4, .62, .09, 0, 0, K.r.uniform(-.03, .03)), .01) for i in range(9)]; done(K, 'hek', 90, dist=.6)
    K = Kit(91); [K.rod(V(math.cos(a) * 2.3, 0, math.sin(a) * 2.3), V(math.cos(a) * 2.3, 6.2, math.sin(a) * 2.3), .09, 'timber', n=6) for a in [i / 5 * math.tau for i in range(5)]]; K.lathe([(1.9, 0), (2.15, 1.2), (2.05, 3.0), (1.5, 3.9), (0, 4.4)], 18, 'thatch', None, .92, .1); K.lathe([(2.9, 4.6), (1.4, 5.9), (.1, 6.9), (0, 6.9)], 10, 'thatch', None); done(K, 'hooiberg', 91, dist=1.5)
    K = Kit(92); K.lathe([(1.0, -.3), (1.0, .85), (.72, .85), (.72, -.3)], 16, 'brick'); K.torus(.86, .10, 'stone', T(0, .88, 0), 18, 6); K.lathe([(.7, .3), (0, .3)], 14, 'black'); [K.rod(V(s * .92, .5, 0), V(s * .92, 2.4, 0), .07, 'timber', n=6) for s in (1, -1)]; K.rod(V(-1, 2.1, 0), V(1, 2.1, 0), .06, 'timber', n=6); [K.box(2.4, .05, .8, 'timber', T(0, 2.55, s * .32, s * .55), .01) for s in (1, -1)]; K.rod(V(.1, 2.1, 0), V(.1, 1.2, 0), .015, 'rope'); K.lathe([(.12, 0), (.16, .28), (.14, .28), (.1, .03)], 10, 'timber', T(.1, .95, 0)); done(K, 'put', 92, dist=.8)
    K = Kit(93); [K.rod(V(x, 0, z), V(x, 1.9, z * .2), .05, 'timber', n=6) for x in (-1.6, 1.6) for z in (.5, -.5)]; [K.rod(V(-1.75, y, 0), V(1.75, y, 0), .03, 'timber', n=5) for y in (1.85, 1.35)]
    for y in (1.85, 1.35): [K.poly([(0, 0), (.09, -.10), (.07, -.27), (.11, -.38), (0, -.32), (-.11, -.38), (-.07, -.27), (-.09, -.10)], .025, 'fish', T(-1.6 + i * .2, y - .02, 0, 0, math.pi / 2 + K.r.uniform(-.5, .5), 0), .006, K.r.uniform(.8, 1.1)) for i in range(17)]
    done(K, 'visrek', 93, dist=.5)
    K = Kit(94)
    for z in (-1.2, -.4, .4, 1.2):
        K.grid(lambda i, j: V(lerp(-2, 2, i), .16 * math.sin(j * math.pi) + .01, z + lerp(-.32, .32, j)), 12, 4, 'soil', V(0, 1, 0))
        for i in range(7): x = -1.75 + i * .58; g = K.r.uniform(.8, 1.15); K.ball(.13 * g, 'cabbage', T(x, .25, z), 7); [K.grid(lambda i, j: (lambda a, q: V(x + math.cos(a) * q * .27 * g, .16 + .16 * g * (1 - (1 - q) ** 2) + .02 * math.sin(i * 9), z + math.sin(a) * q * .27 * g))(o + (i - .5) * 1.5, j), 4, 3, 'cabbage', V(0, 1, 0), K.r.uniform(.8, 1.1)) for o in [k / 5 * math.tau for k in range(5)]]
    done(K, 'moestuin', 94, dist=.4)
    K = Kit(95); [K.rod(V(-.55 + K.r.uniform(-.04, .04), .11 + y * .19, -1.1 + x * .22 + (y % 2) * .11), V(.55 + K.r.uniform(-.04, .04), .11 + y * .19, -1.1 + x * .22 + (y % 2) * .11), .10, 'timber', n=7) for y in range(5) for x in range(11 - y)]; [K.rod(V(0, 0, z), V(0, 1.2, z), .05, 'timber', n=6) for z in (-1.3, 1.3)]; done(K, 'houtstapel', 95, dist=.5)
if __name__ == '__main__':
    COL.update(crown=(.03, .10, .30), cobble=(.4, .38, .34), fish=(.62, .56, .46), soil=(.10, .06, .03), cabbage=(.16, .28, .10), sail=(.8, .72, .58), black=(.01, .01, .01)); reset(); OUT.clear(); k = sys.argv[1]
    if k == 'city':
        for a in [('g1', 101, 5.4, 11, 3, 'step', 'brick', 'tiles'), ('g2', 102, 5.0, 12, 4, 'neck', 'brick2', 'tiles2'), ('g3', 103, 5.9, 11, 3, 'bell', 'brick', 'tiles'), ('g4', 104, 4.7, 12, 4, 'spout', 'brick', 'tiles', True), ('g5', 105, 6.2, 12, 4, 'step', 'brick2', 'tiles2'), ('g6', 106, 7.4, 12, 3, 'cornice', 'brick', 'tiles2'), ('g7', 107, 5.2, 11, 3, 'neck', 'brick', 'tiles'), ('g8', 108, 6.8, 13, 5, 'spout', 'brick2', 'tiles', True), ('g9', 109, 4.9, 10, 2, 'spout', 'clap', 'tiles', False, True), ('g10', 110, 5.1, 11, 4, 'bell', 'plaster', 'tiles')]: house(*a)
    else: montelbaan(); wester(); harbour(); rural()
    export(OUT, sys.argv[2]); print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT})
    if len(sys.argv) > 3:
        x = 0; W = dict(g1=5.4, g2=5, g3=5.9, g4=4.7, g5=6.2, g6=7.4, g7=5.2, g8=6.8, g9=4.9, g10=5.1, montelbaan=14, wester=20, kade=7, boogbrug=8, ophaalbrug=8, kraan=10, kraam=5, lantaarn=3, hek=5, hooiberg=7, put=4, visrek=5, moestuin=6, houtstapel=4)
        for o in OUT: w = W[o.name]; o.location.x = x + w / 2; x += w
        for f, c, l, v in (('', (x / 2 + 6, 9 if k == 'city' else 14, 44 if k == 'city' else 74), (x / 2, 8 if k == 'city' else 13, 0), 62), ('_2', (9 if k == 'city' else 84, 4 if k == 'city' else 5, 17), (9 if k == 'city' else 74, 6 if k == 'city' else 2, 0), 62)): preview(os.path.abspath(sys.argv[3]).replace('.png', f + '.png'), c, l, samples=12, fov=v, size=(1500, 640), sun=(.5, .7, .8))
        print('rendered')

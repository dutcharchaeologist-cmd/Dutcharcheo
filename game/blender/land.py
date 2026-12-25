"""Buildings and harbour. Usage: python land.py <out.glb> [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
COL.update(brick=(.36, .12, .07), brick2=(.42, .19, .10), brick3=(.55, .40, .20), plaster=(.78, .72, .60), stone=(.62, .58, .50), tiles=(.48, .16, .07), tiles2=(.10, .12, .14), thatch=(.24, .18, .11), trim=(.80, .75, .65), shut=(.45, .05, .04), door=(.05, .15, .10), clap=(.04, .11, .09), timber=(.20, .12, .07), moss=(.2, .25, .1), sail=(.75, .68, .55), signface=(.6, .55, .4))
OUT = []
def done(K, n, x, **k): o = K.build(n, ground=0 if k.pop('g', True) else None, floor=.2, **k); o['x'] = x; OUT.append(o); return o

def win(K, M, w, h, shutters=True, cross=True, arch=True):
    """Dutch cross window: white frame, leaded glass above, shutters below."""
    K.box(w, h, .04, 'glass', M @ T(0, 0, -.02), 0)
    for s in (1, -1): K.box(.09, h + .16, .14, 'trim', M @ T(s * (w / 2 + .03), 0, .01), .015); K.box(w + .15, .09, .15, 'trim', M @ T(0, s * (h / 2 + .035), .012), .015)
    if cross: K.box(.07, h, .11, 'trim', M, .012); K.box(w, .07, .11, 'trim', M @ T(0, h * .08, 0), .012)
    for i in (1, 2, 4, 5): K.box(.014, h, .03, 'timber', M @ T(lerp(-w / 2, w / 2, i / 6), 0, .01), 0)
    for i in range(1, 8): K.box(w, .014, .03, 'timber', M @ T(0, lerp(-h / 2, h / 2, i / 8), .01), 0)
    K.box(w + .3, .07, .22, 'stone', M @ T(0, -h / 2 - .11, .05), .015)
    if arch: K.poly([(-w / 2 - .12, 0), (w / 2 + .12, 0), (w / 2 + .2, .2), (0, .27), (-w / 2 - .2, .2)], .06, 'brick3', M @ T(0, h / 2 + .08, .015), .01)
    if shutters:
        for s in (1, -1):
            sw, sh = w * .5, h * .55; S = M @ T(s * (w / 2 + .09 + sw / 2), -h * .2, .07, 0, s * -.12, 0); K.box(sw, sh, .045, 'shut', S, .01); K.poly([(-sw * .42, sh * .44), (sw * .42, sh * .44), (0, 0)], .02, 'trim', S @ T(0, 0, .024), 0); K.poly([(-sw * .42, -sh * .44), (0, 0), (sw * .42, -sh * .44)], .02, 'trim', S @ T(0, 0, .024), 0)
            for y in (.3, -.3): K.box(sw * .8, .035, .02, 'iron', S @ T(-s * .06, y * sh, .035), .004)
def door(K, M, w=1.0, h=2.1):
    K.box(w + .3, h + .55, .12, 'trim', M @ T(0, h / 2 + .24, -.01), .02); K.box(w, h, .1, 'door', M @ T(0, h / 2, .035), .012); K.box(w, .3, .06, 'glass', M @ T(0, h + .22, .045), 0); [K.box(.03, .3, .07, 'trim', M @ T(x * w, h + .22, .05), 0) for x in (-.25, 0, .25)]
    for x in (-.24, .24): K.box(w * .36, h * .36, .05, 'door', M @ T(x * w, h * .74, .085), .025, .85); K.box(w * .36, h * .36, .05, 'door', M @ T(x * w, h * .28, .085), .025, .85)
    K.box(w + .04, .05, .13, 'trim', M @ T(0, h * .51, .045), .01); K.ball(.04, 'gold', M @ T(w * .34, h * .5, .14), 8)
    K.box(w + .9, .16, .8, 'stone', M @ T(0, .06, .42), .03); K.box(w + .5, .16, .5, 'stone', M @ T(0, .2, .3), .03)
def roof(K, w, h, d, rh, mat, over=.28, hip=False):
    sl = math.hypot(w / 2 + over, rh * (1 + over / (w / 2)))
    for s in (1, -1):
        a = V(s * (w / 2 + over), h - rh * over / (w / 2), 0); b = V(0, h + rh, 0); n = V(s * rh, w / 2, 0).normalized()
        for t, o in ((.12, 1), (.0, -1)): K.grid(lambda i, j: a.lerp(b, j) + n * t + V(0, .05 * math.sin(j * 3.1) * -1, lerp(-d / 2, d / 2, i)), 14, 8, mat, n * o, 1, lambda i, j, p: (p.z / 2, j * sl / 2))
        K.box(.12, .2, d + .02, 'timber', T(a.x, a.y - .02, 0), .02)
    for i in range(round(d / .34)): K.lathe([(.13, -.18), (.15, -.16), (.13, .18)], 8, mat, T(0, h + rh + .08, -d / 2 + .17 + i * .34, math.pi / 2), 1.1, arc=math.pi)
def chimney(K, x, y, z, h=1.5): K.box(.72, h, .72, 'brick', T(x, y + h / 2, z), .02); K.box(.88, .14, .88, 'stone', T(x, y + h * .82, z), .03); K.box(.84, .1, .84, 'brick', T(x, y + h, z), .02); [K.lathe([(.14, 0), (.12, .4), (.15, .42), (.11, .42), (.1, .1)], 9, 'tiles', T(x + s * .17, y + h + .04, z)) for s in (1, -1)]
def anchor(K, x, y, z, k=0): # iron wall anchors
    if k == 0: K.box(.05, .5, .05, 'iron', T(x, y, z), .01); [K.tube([V(x + s * .02, y + q * .25, z), V(x + s * .11, y + q * .31, z), V(x + s * .13, y + q * .22, z)], .022, 'iron', 5) for s in (1, -1) for q in (1, -1)]
def digits(K, s, x, y, z):  # year in wrought iron
    G = {'1': [(0, -1), (0, 1), (-.4, .6)], '6': [(.5, .9), (-.3, .5), (-.5, -.4), (0, -1), (.5, -.5), (.1, 0), (-.45, -.2)], '3': [(-.5, 1), (.5, .9), (0, .1), (.5, -.4), (0, -1), (-.5, -.7)], '4': [(.2, -1), (.2, 1), (-.6, -.3), (.6, -.3)], '2': [(-.5, .6), (0, 1), (.5, .5), (-.5, -1), (.55, -1)], '8': [(0, 0), (.45, .5), (0, 1), (-.45, .5), (0, 0), (.5, -.5), (0, -1), (-.5, -.5), (0, 0)], '5': [(.5, 1), (-.4, 1), (-.4, .2), (.3, .2), (.5, -.4), (0, -1), (-.5, -.7)], '7': [(-.5, 1), (.5, 1), (-.1, -1)]}
    for i, c in enumerate(s): K.tube([V(x + (i - 1.5) * .95 + a * .2, y + b * .24, z) for a, b in G[c]], .028, 'iron', 5)

def house(n, x, w, d, h, wall, rmat, style, year='1634', floors=2):
    K = Kit(50 + int(x)); rh = w * .72; K.box(w, h + 1, d, wall, T(0, h / 2 - .5, 0), .03); K.box(w + .1, .5, d + .1, 'stone', T(0, .1, 0), .04); roof(K, w, h, d - .5, rh, rmat); fz = d / 2
    for s in (1, -1):  # gables
        M = T(0, 0, s * (d / 2 - .16), 0, 0 if s > 0 else math.pi, 0); pts = [(-w / 2, h - .02)]
        if style == 'step':
            N = 6; st = []
            for i in range(N): xw = w / 2 * (1 - i / N) + .06; y0, y1 = h + (rh + .75) * i / N, h + (rh + .75) * (i + 1) / N; st.append((xw, y0, y1))
            L = [(-a, y) for a, y0, y1 in st for y in (y0, y1)]; pts = L + [(-a, b) for a, b in L[::-1]]; K.poly(pts, .36, wall, M, .012)
            for a, y0, y1 in st:
                nxt = max(0, a - w / 2 / N); 
                for q in (1, -1): K.box(w / 2 / N + .14, .09, .5, 'stone', M @ T(q * (a - w / 4 / N), y1 + .04, 0), .015)
        elif style == 'bell':
            L = []
            for i in range(17): t = i / 16; xw = w / 2 * (1 - ss(t * 1.15) * .62) if t < .9 else w * .19; L.append((-xw, h + (rh + .9) * t))
            pts = L + [(-a, b) for a, b in L[::-1]]; K.poly(pts, .36, wall, M, .012); tp = h + rh + .9
            for q in (1, -1): K.tube([M @ V(q * -a, b, .02) for a, b in L], .1, 'stone', 7); K.tube([M @ V(q * (w / 2 - .1 - math.cos(i * .6) * .3 * (1 - i / 14)), h + .35 + math.sin(i * .6) * .3 * (1 - i / 14), .1) for i in range(12)], .07, 'stone', 6)
            K.poly([(-w * .21, 0), (w * .21, 0), (w * .1, .3), (0, .42), (-w * .1, .3)], .5, 'stone', M @ T(0, tp - .02), .03); K.ball(.15, 'stone', M @ T(0, tp + .52, 0), 9)
        else: K.poly([(-w / 2, h - .02), (0, h + rh + .02), (w / 2, h - .02)], .3, 'clap' if style == 'wood' else wall, M, .01); [K.rod(M @ V(q * (w / 2 + .3), h - .4, .24), M @ V(0, h + rh + .16, .24), .08, 'trim', n=4) for q in (1, -1)]
        for q in (1, -1): anchor(K, *(M @ V(q * w * .36, h - .15, .2))) if style != 'wood' else None
        if style != 'wood':
            gy = h + rh * .30; win(K, M @ T(0, gy, .19), .8, 1.1, True); K.box(.2, .22, 1.0, 'timber', M @ T(0, h + rh * .84, .5), .02); K.torus(.09, .025, 'iron', M @ T(0, h + rh * .84 - .2, .85, math.pi / 2), 10, 5)
            K.box(w + .06, .12, .1, 'stone', M @ T(0, h, .2), .02)
        else: win(K, M @ T(0, h + rh * .30, .16), .7, .8, False, arch=False)
    F = T(0, 0, fz + .02); fh = h / floors; dx = 0 if w > 5 else -w * .24; door(K, F @ T(dx, 0, .04))
    if style != 'wood' and style != 'plain': digits(K, year, 0, h - .42, fz + .05)
    for fl in range(floors):
        for q in ((-1, 1) if fl == 0 and dx == 0 else (1,) if fl == 0 else (-1, 0, 1) if w > 5 else (-.7, .7)): win(K, F @ T(q * w * .315 if fl or dx == 0 else w * .22, fl * fh + (1.55 if fl == 0 else fh * .52), .02), .95 if w > 5 else .85, 1.45 if fl == 0 else 1.25, fl == 0 or style != 'step', arch=style != 'wood')
    for s in (1, -1):
        for fl in range(floors):
            for q in (-.3, .05, .34): win(K, T(s * (w / 2 + .02), fl * fh + (1.55 if fl == 0 else fh * .52), q * d, 0, s * math.pi / 2, 0), .85, 1.3, False, arch=style != 'wood')
    for q in (-1, 0, 1) if w > 5 else (0,): win(K, T(q * w * .3, 1.55, -fz - .02, 0, math.pi, 0), .8, 1.2, False, arch=style != 'wood')
    chimney(K, 0, h + rh * .82, -d * .24)
    if style == 'wood':  # boarded walls
        for a, (ww, dd) in enumerate(((w, d), (d, w), (w, d), (d, w))):
            R = Matrix.Rotation(a * math.pi / 2, 4, 'Y'); nb = round(h / .24)
            for i in range(nb): K.box(ww + .06, .25, .05, 'clap', R @ T(0, .4 + (h - .4) * (i + .5) / nb, dd / 2 + .025, .12), .008, K.r.uniform(.85, 1.15), grain=0)
            for q in (1, -1): K.box(.16, h, .16, 'trim', R @ T(q * (ww / 2 + .03), h / 2, dd / 2 + .03), .015)
    # bench, barrel by the door
    if style != 'wood': bx = w * .33; K.box(1.3, .07, .36, 'timber', T(bx, .48, fz + .42), .015); [K.box(.08, .46, .32, 'timber', T(bx + q * .5, .24, fz + .42), .01) for q in (1, -1)]
    done(K, n, x, dist=1.6, samples=24)

def mill():
    K = Kit(70); oc = lambda r, y, i: V(math.cos((i + .5) / 8 * math.tau) * r, y, math.sin((i + .5) / 8 * math.tau) * r)
    def body(prof, mat, sub=1):
        for i in range(8):
            for (r0, y0), (r1, y1) in zip(prof, prof[1:]): K.grid(lambda a, b: oc(r0, y0, i).lerp(oc(r0, y0, i + 1), a).lerp(oc(r1, y1, i).lerp(oc(r1, y1, i + 1), a), b), 4, 5, mat, lambda c: V(c.x, .1, c.z), 1, lambda a, b, p: ((a - .5) * lerp(r0, r1, b) * .76 / 2 + i, p.y / 2))
    body([(4.0, -1), (3.75, 3.6)], 'brick'); body([(3.35, 3.5), (3.0, 4.6), (2.0, 10.0), (1.9, 10.6)], 'thatch')
    for i in range(8): K.box(.16, 7.2, .16, 'thatch', Matrix.Translation(oc(2.62, 7.0, i)) @ V(0, 1, 0).rotation_difference(oc(1.95, 10.5, i) - oc(3.32, 3.6, i)).to_matrix().to_4x4(), .05, .8)
    K.lathe([(2.0, 10.4), (2.35, 10.45), (2.35, 10.65), (2.0, 10.7)], 24, 'timber')
    K.lathe([(5.1, 3.55), (5.15, 3.6), (5.15, 3.72), (5.1, 3.76), (3.0, 3.76)], 24, 'timber', None, 1.1); K.lathe([(3.0, 3.5), (5.1, 3.55)], 24, 'timber')
    for i in range(48): a = i / 48 * math.tau; K.box(.05, .85, .05, 'trim', T(math.cos(a) * 5.0, 4.2, math.sin(a) * 5.0, 0, -a, 0), .006)
    for y in (4.25, 4.68): K.torus(5.0, .05, 'trim', T(0, y, 0), 48, 5)
    for i in range(16): a = i / 16 * math.tau; K.rod(V(math.cos(a) * 3.7, 2.0, math.sin(a) * 3.7), V(math.cos(a) * 4.9, 3.55, math.sin(a) * 4.9), .07, 'timber', n=5)
    for a, y in ((0, 0),): door(K, T(0, .0, 3.62, 0, 0, 0), 1.5, 2.3)
    for a in (math.pi * .5, math.pi, math.pi * 1.5): win(K, T(math.sin(a) * 3.58, 1.8, math.cos(a) * 3.58, 0, a, 0), .8, 1.1, True)
    for a, y, r in ((0, 5.6, 2.62), (math.pi, 5.6, 2.62), (math.pi / 2, 7.6, 2.18), (0, 8.4, 2.0)): win(K, T(math.sin(a) * r, y, math.cos(a) * r, -.18, a, 0), .6, .8, False, arch=False)
    # cap: upturned boat shape in thatch
    def cap(i, j): a = i * math.tau; b = j * math.pi / 2; r = math.cos(b); return V(math.cos(a) * 2.15 * r, 10.65 + math.sin(b) ** .9 * 2.5, math.sin(a) * 2.75 * r + .25 * math.sin(b))
    K.grid(cap, 28, 10, 'thatch', lambda c: V(c.x, c.y - 10.5, c.z), 1, lambda i, j, p: (i * 6, j * 1.6)); K.tube([V(0, 12.2 + math.sin(i / 8 * 3.14) * .95, -2.2 + i * .58) for i in range(9)], .13, 'moss', 7)
    K.poly([(-1.35, 0), (1.35, 0), (1.0, 1.2), (0, 1.75), (-1.0, 1.2)], .16, 'door', T(0, 10.75, 2.55), .02); K.rod(V(0, 11.55, 1.5), V(0, 11.75, 3.5), .24, 'timber', .2, 12); K.box(1.4, .28, .06, 'trim', T(0, 11.0, 2.68), .02)
    for s in (1, -1): K.rod(V(s * .9, 10.9, -2.3), V(s * .25, 4.0, -6.0), .09, 'timber', n=7)
    K.rod(V(0, 11.5, -2.4), V(0, 3.95, -6.4), .14, 'timber', n=8); K.lathe([(.5, -.08), (.55, 0), (.5, .08)], 14, 'timber', T(0, 4.3, -6.3, 0, 0, math.pi / 2)); done(K, 'mill', 6, dist=2.6, samples=24)
    K = Kit(71); K.lathe([(.0, -.35), (.3, -.3), (.34, .2), (.2, .34), (0, .38)], 14, 'iron', T(0, 0, 0, math.pi / 2)); K.ball(.16, 'gold', T(0, 0, .42), 9)
    for k in range(4):
        R = Matrix.Rotation(k * math.pi / 2, 4, 'Z'); K.tube([R @ V(0, 0, .0), R @ V(0, 4.6, .03), R @ V(0, 9.2, .12)], .17, 'trim', 6, .09)
        tw = lambda y: lerp(.34, .10, y / 9); P = lambda x, y, o=0: R @ V(x, y, .06 - x * math.sin(tw(y)) + o)
        for i in range(19): y = 1.9 + i * .4; K.rod(P(-.32, y), P(1.55, y), .028, 'timber', n=5)
        for x in (.55, 1.05, 1.55): K.tube([P(x, 1.9 + i * 1.2) for i in range(7)], .026, 'timber', 5)
        K.grid(lambda i, j: P(lerp(.12, 1.52, i), lerp(2.0, 8.9, j), .055 + .05 * math.sin(i * 3.14) * (1 + .6 * math.sin(j * 40))), 6, 40, 'sail', R @ V(0, 0, 1), 1, lambda i, j, p: (i, j * 5)); K.box(.34, 7.0, .035, 'shut', R @ T(-.2, 5.4, .08, 0, -.2, 0), .008)
    done(K, 'millsails', 7, g=False, dist=.8, samples=24)

def tower():
    K = Kit(80); w = 5.6; H = 20
    def box(w0, w1, y0, y1, mat):
        for a in range(4): R = Matrix.Rotation(a * math.pi / 2, 4, 'Y'); K.grid(lambda i, j: R @ V(lerp(-1, 1, i) * lerp(w0, w1, j) / 2, lerp(y0, y1, j), lerp(w0, w1, j) / 2), 6, max(3, round((y1 - y0) / 1)), mat, R @ V(0, 0, 1), 1, lambda i, j, p: ((i - .5) * w0 / 2 + a, p.y / 2))
    box(w, w * .96, -1, 6.6, 'brick3'); box(w * .92, w * .88, 6.8, 12.8, 'brick3'); box(w * .84, w * .8, 13.0, H, 'brick3')
    for y, ww in ((.3, w + .3), (6.7, w + .22), (12.9, w * .92 + .22)): K.box(ww, .34, ww, 'stone', T(0, y, 0), .06)
    K.box(w * .8 + .9, .3, w * .8 + .9, 'stone', T(0, H + .1, 0), .06); K.box(w * .8 + .5, .3, w * .8 + .5, 'stone', T(0, H - .2, 0), .06)
    for a in range(4):
        R = Matrix.Rotation(a * math.pi / 2, 4, 'Y')
        for y, z in ((9.6, w * .455), (15.8, w * .415)): win(K, R @ T(0, y, z), .8, 1.5, False)
        if a: win(K, R @ T(0, 4.0, w * .487), .8, 1.4, False)
        for q in (-1, 1): 
            for y0, y1, z in ((.6, 6.4, w * .49), (7.1, 12.6, w * .45), (13.2, H - .4, w * .41)): K.box(.7, y1 - y0, .16, 'brick3', R @ T(q * (z - .3), (y0 + y1) / 2, z + .02), .02, .95)
        for i in range(9): K.box(.06, .9, .06, 'iron', R @ T(-2.4 + i * .6, H + .7, 2.45), .008)
        K.box(5.0, .07, .07, 'iron', R @ T(0, H + 1.15, 2.45), .01)
    door(K, T(0, .3, w * .5 + .02), 1.2, 2.3); K.lathe([(1.5, H + .25), (1.5, H + .9), (1.62, H + .95), (1.62, H + 1.05)], 12, 'stone'); K.lathe([(1.45, H + 1.0), (1.45, H + 2.7)], 12, 'lamp')
    for i in range(12): a = i / 12 * math.tau; K.rod(V(math.cos(a) * 1.47, H + 1, math.sin(a) * 1.47), V(math.cos(a) * 1.47, H + 2.7, math.sin(a) * 1.47), .05, 'iron', n=5)
    K.lathe([(1.75, H + 2.65), (1.8, H + 2.75), (1.5, H + 3.2), (.7, H + 3.7), (.25, H + 4.2), (.12, H + 4.4), (0, H + 4.4)], 16, 'tiles2'); K.ball(.2, 'gold', T(0, H + 4.6, 0), 10); K.rod(V(0, H + 4.7, 0), V(0, H + 5.6, 0), .03, 'iron', n=5); K.box(.7, .3, .03, 'gold', T(.3, H + 5.4, 0), .01); done(K, 'brandaris', 9, dist=2.2, samples=24)

def church():
    K = Kit(81); w, d, h, rh = 7.6, 14, 5.0, 5.2; K.box(w, h + 1, d, 'brick', T(0, h / 2 - .5, 0), .03); K.box(w + .3, .6, d + .3, 'stone', T(0, .1, 0), .05); roof(K, w, h, d, rh, 'tiles2', .35)
    for s in (1, -1):
        K.poly([(-w / 2, h - .02), (0, h + rh + .02), (w / 2, h - .02)], .3, 'brick', T(0, 0, s * (d / 2 - .1)), .01)
        for i in range(4):
            z = -5 + i * 3.3; M = T(s * (w / 2 + .02), 2.9, z, 0, s * math.pi / 2, 0); ar = [(-.6, -1.4), (.6, -1.4), (.6, .7), (.38, 1.25), (0, 1.6), (-.38, 1.25), (-.6, .7)]; K.poly(ar, .05, 'glass', M, 0); K.tube([M @ V(a, b, .05) for a, b in ar + ar[:1]], .09, 'stone', 6); K.box(.06, 2.7, .08, 'stone', M @ T(0, 0, .04), .01); K.box(1.2, .06, .08, 'stone', M @ T(0, .3, .04), .01)
            K.box(.7, 4.2, .8, 'brick', T(s * (w / 2 + .3), 1.9, z + 1.65), .03); K.box(.8, .16, .95, 'stone', T(s * (w / 2 + .3), 4.05, z + 1.65, 0, 0, s * -.4), .03)
    z = d / 2 + 1.7; t = 4.2; K.box(t, 13, t, 'brick', T(0, 5.5, z), .03)
    for y in (4.2, 8.2, 11.9): K.box(t + .24, .24, t + .24, 'stone', T(0, y, z), .05)
    for a in range(4):
        R = T(0, 0, z) @ Matrix.Rotation(a * math.pi / 2, 4, 'Y')
        for q in (-.75, .75): K.box(.75, 1.9, .1, 'black', R @ T(q, 10.2, t / 2 + .0), 0); [K.box(.7, .05, .14, 'timber', R @ T(q, 9.4 + i * .26, t / 2 + .03, .5), .005) for i in range(7)]; K.box(.95, .1, .16, 'stone', R @ T(q, 9.2, t / 2 + .02), .015)
        K.lathe([(.62, 0), (.62, .04), (0, .05)], 20, 'tiles2', R @ T(0, 7.2, t / 2 + .02, math.pi / 2)); K.torus(.62, .05, 'gold', R @ T(0, 7.2, t / 2 + .06, math.pi / 2), 20, 5); K.box(.05, .5, .03, 'gold', R @ T(.0, 7.42, t / 2 + .1), .005); K.box(.05, .36, .03, 'gold', R @ T(.12, 7.1, t / 2 + .1, 0, 0, .9), .005)
    def sp(r, y): return [(r, y)]
    K.lathe([(t * .74, 12.0), (t * .70, 12.15), (1.75, 13.4), (.9, 16.5), (.12, 21.5), (0, 21.6)], 8, 'tiles2', T(0, 0, z, 0, math.pi / 8, 0)); K.ball(.2, 'gold', T(0, 21.8, z), 9); K.rod(V(0, 21.8, z), V(0, 23.2, z), .035, 'iron', n=5); K.blob([(0, 23.3, z, .14, .5, .9, 1.4), (0, 23.5, z + .2, .08, .6, 1, 1), (0, 23.45, z - .26, .1, .4, 1.3, .8)], 'gold', None, .05, 200); door(K, T(0, 0, z + t / 2 + .02), 1.5, 2.6); done(K, 'church', 10, dist=2.4, samples=24)

def harbour():
    K = Kit(90); L = 5.2; r = K.r  # one section of jetty along +z
    for i in range(20): K.box(4.3 + r.uniform(-.12, .16), .1, .235, 'deck', T(r.uniform(-.05, .05), -.05 + r.uniform(-.008, .008), .13 + i * .26, 0, r.uniform(-.012, .012), 0), .012, r.uniform(.72, 1.05), grain=0, cut=3)
    for x in (-1.75, 0, 1.75): K.box(.2, .26, L, 'timber', T(x, -.24, L / 2), .03)
    K.box(4.7, .28, .28, 'timber', T(0, -.48, .5), .04)
    for s in (1, -1): K.rod(V(s * 1.9, -3.4, .5), V(-s * 1.9, -.7, .5), .09, 'timber', n=6)
    done(K, 'jetty', 11, g=False, dist=1.2)
    K = Kit(91); K.lathe([(.2, -5.5), (.21, -1.5), (.19, .6), (.2, .78), (.17, .84), (0, .85)], 10, 'timber', None, .9); K.lathe([(.205, .55), (.215, .57), (.21, .72), (.205, .74)], 10, 'iron'); [K.torus(.225, .032, 'rope', T(0, .12 + i * .065, 0, .02 * (i % 2)), 14, 5) for i in range(4)]; K.lathe([(.225, -2.6), (.25, -2.2), (.24, -1.9), (.21, -1.7)], 10, 'moss'); done(K, 'pile', 12, g=False, dist=.7)
    K = Kit(92)  # rowing boat
    hw = lambda i: .72 * math.sin(min(1, (1 - i) * 1.9 + .02) * math.pi / 2) ** .7 * (lerp(.72, 1, ss(i * 3)))
    pf = lambda i, a: V(hw(i) * math.sin(a * 1.45) ** .8 if a > 0 else 0, .1 + .62 * a ** 1.5 + .28 * (i - .35) ** 2 * a, (i - .5) * 4.0)
    for s in (1, -1):
        for q in range(5):
            for o, t in ((0, 1), (-.03, -1)): K.grid(lambda i, j: (lambda p: V(s * (p.x + o + .012 * (1 - j)), p.y, p.z))(pf(i, lerp(q / 5, (q + 1) / 5 + .015, j))), 22, 1, 'oak' if q < 4 else 'door', V(s * t, -.2 * t, 0), r.uniform(.8, 1.1), lambda i, j, p: (p.z / 2, q * .2 + j * .15))
        K.tube([V(s * hw(i / 20), pf(i / 20, 1).y, (i / 20 - .5) * 4) for i in range(21)], .04, 'timber', 6); K.rod(V(s * .5, .62, -1.3), V(s * .35, .72, 1.7), .03, 'spar', n=7); K.box(.03, .16, .55, 'spar', T(s * .52, .61, -1.5, .03, 0, .3), .008)
    for z in (-1.1, .1, 1.0): K.box(hw(z / 4 + .5) * 1.85, .045, .26, 'deck', T(0, .5, z), .01, .9)
    K.box(hw(0) * 1.9, .55, .06, 'oak', T(0, .46, -1.98), .02); done(K, 'boat', 13, dist=.6)
    K = Kit(93)  # sign post
    K.box(.13, 3.1, .13, 'timber', T(0, 1.55, 0), .025); K.box(1.5, .1, .1, 'timber', T(.62, 2.85, 0), .02); K.rod(V(.03, 2.3, 0), V(.55, 2.82, 0), .035, 'timber', n=6); K.ball(.09, 'gold', T(0, 3.16, 0), 9)
    for x in (.35, 1.1): K.torus(.05, .012, 'iron', T(x, 2.74, 0, math.pi / 2), 9, 4)
    K.box(1.2, .92, .06, 'timber', T(.72, 2.2, 0), .02); K.grid(lambda i, j: V(.17 + i * 1.1, 1.79 + j * .82, .034), 1, 1, 'signface', V(0, 0, 1), 1, None); K.grid(lambda i, j: V(1.27 - i * 1.1, 1.79 + j * .82, -.034), 1, 1, 'signface', V(0, 0, -1), 1, None)
    for q in range(2): K.uv[len(K.uv) - 1 - q] = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for q in range(2):
        f = K.f[len(K.f) - 1 - q]; s = 1 if K.v[f[0]].z > 0 else -1; K.uv[len(K.uv) - 1 - q] = [(((K.v[i].x - .17) / 1.1) if s > 0 else 1 - (K.v[i].x - .17) / 1.1, (K.v[i].y - 1.79) / .82) for i in f]
    done(K, 'sign', 14, dist=.6)
    K = Kit(94)  # ship on the slipway: keel, ribs, first planks
    K.box(.3, .4, 11, 'oak', T(0, .75, 0), .03, .9); K.tube([V(0, .8, 5.2), V(0, 1.6, 6.1), V(0, 3.4, 6.7)], .17, 'oak', 6); K.box(.26, 3.2, .4, 'oak', T(0, 2.3, -5.4, -.12), .03)
    prof = lambda q, a: V((.35 + 1.75 * math.sin(clamp(q * 1.15 + .15, 0, 1) * math.pi) ** .55) * math.sin(a * 1.5) ** .7 if a > 0 else 0, .85 + 2.4 * a ** 1.35, -4.8 + q * 9.8)
    for i in range(13):
        for s in (1, -1): K.tube([V(s * p.x, p.y, p.z) for p in [prof(i / 12, j / 9) for j in range(10)]], .085, 'deck', 6, .065, var=r.uniform(.8, 1.05))
    for q in range(4):
        for s in (1, -1): K.grid(lambda i, j: (lambda p: V(s * (p.x + .1), p.y, p.z))(prof(i * (.95 - .12 * q), lerp(.1 + q * .1, .1 + (q + 1) * .1, j))), 20, 1, 'oak', V(s, -.4, 0), r.uniform(.85, 1.1), lambda i, j, p: (p.z / 2, q * .2 + j * .15))
    for i in range(6):
        z = -4.5 + i * 1.8; K.box(1.6, .28, .3, 'timber', T(0, .3, z), .03)
        for s in (1, -1): K.rod(V(s * 3.0, 0, z), V(s * 1.9, 2.4, z), .08, 'spar', n=6)
    for s in (1, -1): K.box(.7, .06, 9, 'deck', T(s * 2.75, 1.5, 0), .01, .9, cut=5)
    done(K, 'slip', 15, dist=1.6)

if __name__ == '__main__':
    reset(); house('house1', 1, 5.8, 9, 6.0, 'brick', 'tiles', 'step', '1634'); house('house2', 2, 5.4, 8.5, 5.8, 'brick2', 'tiles2', 'bell', '1658'); house('house3', 3, 6.2, 8, 3.1, 'plaster', 'tiles', 'plain', floors=1); house('house4', 4, 4.8, 7.6, 2.9, 'brick2', 'tiles', 'plain', floors=1); house('house5', 5, 4.8, 7.2, 2.9, 'clap', 'tiles', 'wood', floors=1); mill(); tower(); church(); harbour()
    export(OUT, sys.argv[1]); print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT})
    if len(sys.argv) > 2:
        X = dict(house1=0, house2=7.5, house3=15.5, house4=23, house5=30, mill=41, brandaris=54, church=-12, jetty=2, pile=6, boat=9, sign=13, slip=19)
        for o in OUT: o.location.x = X.get(o.name, 41); o.location.y = 0 if o['x'] < 11 else -11
        next(o for o in OUT if o.name == 'millsails').location = (41, -3.6, 11.7); p = os.path.abspath(sys.argv[2]); preview(p, (20, 9, 44), (20, 5.5, 0), samples=20, fov=74, size=(1500, 640), sun=(-.5, .7, .9)); print('rendered')

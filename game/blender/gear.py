"""Loose gear and sheep. Usage: python gear.py <out.glb> [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from ship_models import barrel_mesh
COL.update(skin=(.70, .42, .28), coat=(.10, .20, .38), cloth=(.80, .74, .62), hat=(.03, .025, .02), hair=(.22, .11, .05), breech=(.14, .11, .08), leather=(.16, .08, .04), wool=(.80, .75, .65), feather=(.6, .08, .05), steel=(.35, .37, .38), sail=(.8, .74, .6), blackwool=(.05, .04, .035))
OUT = []
def done(K, n, x, **k): o = K.build(n, **k); o.location = (0, 0, 0); OUT.append(o); o['x'] = x; return o

def cannon():
    K = Kit(11); M = T(0, .56, .1, math.pi / 2)
    K.lathe([(0, -1.02), (.05, -1.0), (.06, -.95), (.04, -.91), (.09, -.88), (.165, -.85), (.18, -.80), (.18, -.76), (.165, -.74), (.16, -.58), (.175, -.56), (.175, -.52), (.155, -.5), (.145, -.12), (.158, -.10), (.158, -.05), (.14, -.03), (.115, .62), (.13, .64), (.13, .69), (.115, .71), (.14, .80), (.15, .86), (.14, .9), (.085, .91), (.08, .5)], 18, 'iron', M); K.lathe([(0, .52), (.08, .52)], 12, 'black', M)
    K.rod(V(-.27, .55, .02), V(.27, .55, .02), .05, 'iron', n=10); K.tube([V(0, .72 + math.sin(a) * .07, -.18 + math.cos(a) * .09) for a in [i / 8 * math.pi for i in range(9)]], .018, 'iron', 6)
    for s in (1, -1):
        pr = [(-.78, .14), (.42, .14), (.42, .50), (.14, .50), (.10, .46), (-.02, .46), (-.06, .5), (-.22, .5), (-.22, .42), (-.42, .42), (-.42, .34), (-.6, .34), (-.6, .26), (-.78, .26)]; K.poly([(a, b) for a, b in pr], .1, 'red', Matrix.Translation((s * .23, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), .012, 1, grain=2)
        for z in (.26, -.56): K.lathe([(0, -.05), (.15, -.05), (.155, -.03), (.155, .03), (.15, .05), (0, .05)], 14, 'oak', T(s * .33, .15, z, 0, 0, math.pi / 2), .7); K.ball(.035, 'iron', T(s * .4, .15, z), 7)
        K.box(.02, .05, .3, 'iron', T(s * .285, .5, .02), .005); K.torus(.045, .012, 'iron', T(s * .3, .3, -.1, 0, 0, math.pi / 2), 9, 5)
    for z in (.26, -.56): K.box(.62, .09, .1, 'oak', T(0, .15, z), .012, .75)
    K.box(.4, .1, .2, 'red', T(0, .24, .34), .012); K.box(.2, .09, .4, 'oak', T(0, .36, -.62, .12), .01, .9)
    K.tube([V(math.cos(a) * .33, .34 + .05 * math.cos(a * 2), -.75 - math.sin(a) * .28) for a in [i / 12 * math.pi for i in range(13)]], .02, 'rope', 6); done(K, 'cannon', 0, dist=.8)
def capstan():
    K = Kit(12); K.lathe([(.42, 0), (.42, .07), (.36, .1), (.27, .14), (.22, .3), (.21, .5), (.25, .66), (.34, .72), (.36, .75), (.36, .9), (.32, .94), (0, .95)], 16, 'oak', None, .9); K.lathe([(0, .94), (.1, .94), (.12, .98), (0, 1.02)], 10, 'iron')
    for i in range(6): a = i / 6 * math.tau; K.box(.07, .5, .1, 'oak', T(math.cos(a) * .25, .38, math.sin(a) * .25, 0, -a, 0), .02, .8); K.rod(V(math.cos(a) * .2, .83, math.sin(a) * .2), V(math.cos(a) * 1.12, .83, math.sin(a) * 1.12), .042, 'spar', .032, 8)
    for i in range(4): K.torus(.25 + (i % 2) * .01, .03, 'rope', T(0, .24 + i * .06, 0), 16, 6)
    done(K, 'capstan', 2)
def helm():
    # steering wheel: turns around z, the helmsman stands behind it (at -z)
    K = Kit(13); A = T(0, 0, 0, math.pi / 2)
    K.lathe([(.405, -.034), (.495, -.034), (.505, -.02), (.505, .02), (.495, .034), (.405, .034), (.395, .02), (.395, -.02), (.405, -.034)], 40, 'spar', A, .95)
    for z in (-.037, .037): K.lathe([(.432, z - .004), (.468, z - .004), (.468, z + .004), (.432, z + .004), (.432, z - .004)], 40, 'gold', A)
    for i in range(8):
        R = Matrix.Rotation(i / 8 * math.tau, 4, 'Z'); K.lathe([(.03, .10), (.036, .15), (.022, .19), (.03, .27), (.022, .36), (.028, .40)], 9, 'spar', R); K.lathe([(.022, .50), (.03, .515), (.018, .535), (.026, .585), (.029, .64), (.022, .685), (0, .70)], 9, 'spar', R, 1.1)
        K.ball(.012, 'gold', R @ T(0, .45, -.045), 6)
    K.lathe([(0, -.075), (.05, -.07), (.075, -.05), (.12, -.042), (.125, .042), (.06, .06), (0, .06)], 18, 'spar', A, .85); K.lathe([(0, -.095), (.035, -.09), (.055, -.074), (.055, -.06), (.02, -.06)], 14, 'gold', A)
    K.torus(.03, .013, 'rope', T(0, .60, 0), 10, 5); done(K, 'wheel', 4, dist=.5)
    K = Kit(14); h = 1.02
    for z in (.16, .74):
        K.poly([(-.30, 0), (.30, 0), (.25, .10), (.12, .22), (.085, .62), (.10, h - .06), (.07, h + .10), (0, h + .15), (-.07, h + .10), (-.10, h - .06), (-.085, .62), (-.12, .22), (-.25, .10)], .085, 'oak', T(0, 0, z), .014, .9, grain=1); K.lathe([(.05, -.052), (.06, -.05), (.06, .05), (.05, .052)], 12, 'gold', T(0, h, z, math.pi / 2)); K.ball(.035, 'gold', T(0, h + .17, z), 8)
    K.lathe([(.05, .10), (.05, .2), (.145, .22), (.145, .235), (.12, .25), (.12, .65), (.145, .665), (.145, .68), (.05, .70)], 16, 'spar', T(0, h, 0, math.pi / 2), .9)
    for i in range(6): K.torus(.142, .023, 'rope', T(0, h, .29 + i * .063, math.pi / 2, 0, .05), 18, 6)
    for s2 in (1, -1): K.rod(V(s2 * .14, h, .29 if s2 > 0 else .605), V(s2 * .16, .02, .29 if s2 > 0 else .605), .02, 'rope', n=6)
    K.box(.09, .09, .62, 'oak', T(0, .14, .45), .012, .8); K.box(.78, .05, .86, 'dark', T(0, .025, .45), .014, 1.4); done(K, 'wheelstand', 5, dist=.8)
    K = Kit(15); K.tube([V(0, 0, -.25), V(0, .03, 0), V(0, .12, .55), V(0, .14, .95)], .034, 'spar', 8, .028); K.box(.05, .16, .16, 'iron', T(0, 0, 0), .01); K.rod(V(0, 0, -.22), V(0, -.35, -.24), .015, 'iron', n=6); done(K, 'lever', 6)
def cargo():
    K = Kit(16); barrel_mesh(K, T()); done(K, 'barrel', 7, dist=.7)
    K = Kit(17); s = .5
    for y in (-1, 1):
        for i in range(4): K.box(.24, .035, .96, 'deck', T(-.37 + i * .247, .5 + y * .45, 0), .008, K.r.uniform(.8, 1.1), grain=2)
    for a in range(4):
        R = Matrix.Rotation(a * math.pi / 2, 4, 'Y')
        for i in range(4): K.box(.94, .215, .035, 'deck', R @ T(0, .14 + i * .235, .46), .008, K.r.uniform(.8, 1.1), grain=0)
        K.box(.09, .98, .05, 'oak', R @ T(.44, .5, .49), .01, .85); K.box(.09, .98, .05, 'oak', R @ T(-.44, .5, .49), .01, .85); K.box(.08, 1.12, .04, 'oak', R @ T(0, .5, .488, 0, 0, .74), .01, .9)
        for y in (.07, .93): K.box(.96, .09, .05, 'oak', R @ T(0, y, .49), .01, .85)
    done(K, 'crate', 8, dist=.7)
    K = Kit(18)  # chest for finds
    for a, (w, z) in enumerate(((.64, .21), (.42, .32), (.64, .21), (.42, .32))):
        R = Matrix.Rotation(a * math.pi / 2, 4, 'Y'); [K.box(w, .105, .03, 'oak', R @ T(0, .06 + i * .11, z), .006, K.r.uniform(.85, 1.1), grain=0) for i in range(3)]
    for i in range(9): a = lerp(-.0, math.pi, (i + .5) / 9); K.box(.66, .025, .085, 'oak', T(0, .335 + math.sin(a) * .13, math.cos(a) * .215, math.pi / 2 - a + 0, 0, 0), .006, K.r.uniform(.85, 1.1), grain=0)
    for x in (-.32, .32): K.poly([(math.cos(i / 10 * math.pi) * .2, .33 + math.sin(i / 10 * math.pi) * .12) for i in range(11)], .02, 'oak', T(x, 0, 0, 0, math.pi / 2), 0, .9)
    for x in (-.23, .23):
        K.tube([V(x, .335 + math.sin(a) * .15, math.cos(a) * .235) for a in [i / 10 * math.pi for i in range(11)]], .022, 'iron', 6); [K.box(.05, .33, .015, 'iron', T(x, .165, q * .235), .004) for q in (1, -1)]
    K.box(.11, .13, .03, 'gold', T(0, .28, .245), .012); K.ball(.016, 'black', T(0, .28, .262), 6)
    for s in (1, -1): K.torus(.07, .014, 'iron', T(s * .36, .2, 0, 0, 0, s * .25 + math.pi / 2), 12, 5)
    done(K, 'chest', 9, dist=.5)
    K = Kit(19)  # spade: wooden with an iron edge
    K.tube([V(0, -.62, 0), V(0, .1, .01), V(0, .55, 0)], .021, 'spar', 10); K.rod(V(-.085, -.63, 0), V(.085, -.63, 0), .02, 'spar', n=9); K.poly([(-.095, .5), (.095, .5), (.105, .66), (.10, .78), (.06, .85), (0, .87), (-.06, .85), (-.10, .78), (-.105, .66)], .022, 'steel', None, .006); K.box(.05, .16, .04, 'spar', T(0, .53, 0), .012, .9); done(K, 'spade', 10, dist=.5)

def sword():
    # Dutch hanger (houwer), about 1650: short, slightly curved blade, brass shell guard, wire-bound grip. Origin in the hand, blade up.
    K = Kit(31); L = .66; bend = lambda t: -.045 * t * t; wid = lambda t: .0185 * (1 - .22 * t) * (1 if t < .86 else math.sqrt(max(.0, 1 - ((t - .86) / .14) ** 2)) * .98 + .02)
    prof = [(1.0, 0), (.55, .0021), (.30, .0012), (0, .0012), (-.45, .0014), (-.62, .0030), (-1.0, .0026)]; ring = [(x, z) for x, z in prof] + [(x, -z) for x, z in prof[::-1]]; n = len(ring)
    K.grid(lambda i, j: (lambda p, t: V(bend(t) + p[0] * wid(t), .075 + t * L, p[1] * (1 - .55 * t)))(ring[int(round(i * (n - 1)))], j), n - 1, 34, 'steel', lambda c: V(0, 0, c.z), 1.15)
    K.tube([V(0, -.062, 0), V(0, -.03, 0), V(0, .02, 0), V(0, .066, 0)], lambda t: .0135 + .0028 * math.sin(t * math.pi), 'dark', 12, sq=.78)
    for i in range(19): y = -.056 + i * .0064; K.torus(.0137 + .0026 * math.sin((y + .062) / .128 * math.pi), .0011, 'gold', T(0, y, 0, .10, 0, .06, (1, 1, .80)), 14, 4)
    K.ball(.0185, 'gold', T(0, -.079, 0, 0, 0, 0, (1, 1.05, .82)), 14); K.ball(.006, 'gold', T(0, -.099, 0), 8); K.torus(.0145, .0032, 'gold', T(0, -.061, 0, 0, 0, 0, (1, 1, .8)), 16, 6)
    K.box(.030, .016, .024, 'gold', T(0, .070, 0), .004)
    # knuckle bow from cross to pommel, and a short curled quillon at the back
    K.tube([V(.012 + .050 * math.sin(a) ** .8, .070 - .148 * (1 - math.cos(a)) / 2, 0) for a in [i / 16 * math.pi for i in range(17)]], .0042, 'gold', 8, sq=1.5)
    K.tube([V(-.010 - .040 * t, .070 + .012 * math.sin(t * 3.0), 0) for t in [i / 8 for i in range(9)]], .0042, 'gold', 8, .0030); K.ball(.0068, 'gold', T(-.051, .072, 0), 10)
    # scallop shell on the outside of the hand
    K.grid(lambda i, j: (lambda a, r: V(math.sin(a) * r * 1.02, .066 - math.cos(a) * r * .95, .016 + .016 * math.sin(min(1, r / .052) * 1.5) + .0016 * math.cos(a * 15) * r / .052))(lerp(-1.75, 1.75, i), .004 + .050 * j), 60, 9, 'gold', V(0, 0, 1), 1.0); K.grid(lambda i, j: (lambda a, r: V(math.sin(a) * r * 1.02, .066 - math.cos(a) * r * .95, .0135 + .016 * math.sin(min(1, r / .052) * 1.5) + .0016 * math.cos(a * 15) * r / .052))(lerp(-1.75, 1.75, i), .004 + .050 * j), 60, 9, 'gold', V(0, 0, -1), .8)
    done(K, 'sword', 12, dist=.12)
def sheep():
    K = Kit(40); r = K.r; b = [(0, .55, 0, .27, 1, .95, 1.5)]
    for i in range(34): a, z = r.uniform(0, 6.28), r.uniform(-.38, .36); R = .23 * math.sqrt(max(.1, 1 - (z / .5) ** 2)); b.append((math.cos(a) * R, .56 + math.sin(a) * R * .9, z, r.uniform(.08, .12)))
    b += [(0, .74, .4, .12), (0, .78, .46, .08)]; K.blob(b, 'wool', None, .045, 1900); K.blob([(0, .74, .52, .075, .85, 1, 1.2), (0, .69, .62, .05), (0, .67, .66, .038)], 'cloth', None, .028, 300)
    for s in (1, -1):
        K.ball(.05, 'cloth', T(s * .1, .77, .48, 0, 0, s * -.4, (1.4, .5, .8)), 8); K.ball(.012, 'black', T(s * .052, .765, .585), 6)
        for z in (.22, -.24): K.lathe([(.035, 0), (.03, .05), (.028, .2), (.045, .34)], 8, 'cloth', T(s * .12, 0, z), .8); K.lathe([(0, .0), (.036, .0), (.034, .05)], 8, 'black', T(s * .12, 0, z), 3)
    done(K, 'sheep', 20, dist=.6)
if __name__ == '__main__':
    reset(); cannon(); capstan(); helm(); cargo(); sword()
    sheep()
    export(OUT, sys.argv[1]); print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OUT})
    if len(sys.argv) > 2:
        for o in OUT: o.location.x = {**{'cannon': 0, 'capstan': 2.2, 'wheel': 4, 'wheelstand': 4, 'lever': 5.4, 'barrel': 6.4, 'crate': 7.6, 'chest': 8.8, 'spade': 9.7, 'sword': 10.4}, 'sheep': 1}[o.name]; o.location.y = 0 if o['x'] < 11 else -3.4
        next(o for o in OUT if o.name == 'wheel').location.z = 1.02; p = os.path.abspath(sys.argv[2]); preview(p.replace('.png', '_wheel.png'), (5.3, 1.75, -1.9), (4, .85, .3), samples=20, fov=42, size=(800, 700), sun=(.5, .8, -.9)); preview(p, (4.4, 2.0, 8.6), (4.4, .95, 3.4), samples=24, fov=50, size=(1300, 620), sun=(-.4, .8, 1)); o = next(o for o in OUT if o.name == 'sword'); preview(p.replace('.png', '_sword.png'), (10.75, .22, .62), (10.38, .20, 0), samples=28, fov=66, size=(900, 700), sun=(-.4, .7, 1)); print('rendered')

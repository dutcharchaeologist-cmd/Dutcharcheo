"""Horse, dog, cat and pigeon. The bodies are modelled as distances (soft-joined sections, as a sculptor builds up clay), measured from photographs, then thinned out and laid flat.
Their coats are painted by home_fur.py into one picture, `fauna`; for that every animal leaves its shape behind in the cache folder."""
from home_kit import *
import home_kit
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
TINT.add('hairs'); FLAT.discard('hairs')
# place of every part in the picture: left, bottom, right, top
SPOT = dict(horse=(.004, .524, .640, .996), horse_head=(.648, .524, .996, .996), horse_leg_b=(.004, .262, .150, .516), horse_leg_b_in=(.004, .004, .150, .256), horse_leg_f=(.156, .300, .250, .516), horse_leg_f_in=(.256, .300, .350, .516), horse_shin_f=(.156, .152, .216, .294), horse_shin_f_in=(.222, .152, .282, .294), horse_shin_b=(.156, .004, .216, .146), horse_shin_b_in=(.222, .004, .282, .146),
            dog=(.356, .264, .676, .516), dog_in=(.356, .006, .676, .258), dog_leg=(.288, .152, .318, .294), dog_leg_in=(.320, .152, .350, .294), dog_leg_b=(.288, .004, .318, .146), dog_leg_b_in=(.320, .004, .350, .146), cat=(.682, .212, .996, .516), pigeon=(.682, .064, .860, .206), wing=(.866, .064, .996, .206))
HAIR = (.684, .004, .994, .058)  # strands for loose locks: root on the left, tip on the right
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
class Clay:
    """Distances on a grid, metres; below 0 = inside. half = only x >= 0 is computed, the other side is its mirror image."""
    def __init__(s, lo, hi, h, half=True):
        s.h, s.half = h, half; lo = [0 if half else lo[0], *lo[1:]]; s.lo = np.array(lo, float); n = [int(math.ceil((hi[i] - lo[i]) / h)) + 1 for i in range(3)]; s.X, s.Y, s.Z = np.meshgrid(*[(lo[i] + h * np.arange(n[i])).astype(np.float32) for i in range(3)], indexing='ij'); s.F = np.full(n, 9, np.float32)
    def spine(s, pts, x0=0, n=40, x1=None):
        """Body along a line in the plane x = x0 (to x1 at the end). pts = [(y, z, half height above, below, half width)]."""
        q = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; t = np.linspace(0, d[-1], n); A = PchipInterpolator(d, q)(t); best = np.full(s.F.shape, 9, np.float32); xs = np.linspace(x0, x0 if x1 is None else x1, n)
        for a, b, xa, xb in zip(A, A[1:], xs, xs[1:]):
            e = b[:2] - a[:2]; l = float(e @ e)
            if l < 1e-12: continue
            u, w = s.Y - a[0], s.Z - a[1]; k = np.clip((u * e[0] + w * e[1]) / l, 0, 1); du, dw = u - k * e[0], w - k * e[1]; up = (du * e[1] - dw * e[0]) > 0; dd = np.sqrt(du * du + dw * dw); hh = np.where(up, a[2] + k * (b[2] - a[2]), a[3] + k * (b[3] - a[3])); wd = a[4] + k * (b[4] - a[4]); X = np.abs(s.X - (xa + k * (xb - xa))); k0 = np.sqrt((dd / hh) ** 2 + (X / wd) ** 2); k1 = np.sqrt((dd / hh ** 2) ** 2 + (X / wd ** 2) ** 2); np.minimum(best, np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -np.minimum(hh, wd)), out=best)
        return best
    def ell(s, c, r, rx=0, ry=0, rz=0):
        """Ellipsoid at c with radii r, turned."""
        R = np.array((Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(rz, 3, 'Z')).transposed()); d = [s.X - c[0], s.Y - c[1], s.Z - c[2]]; q = [sum(R[i][j] * d[j] for j in range(3)) for i in range(3)]; k0 = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))); return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -min(r)).astype(np.float32)
    def tube3(s, q, r0, r1):
        """Round tube along points in space."""
        best = np.full(s.F.shape, 9, np.float32); n = len(q)
        for i in range(n - 1): a, b = np.array(q[i]), np.array(q[i + 1]); e = b - a; k = np.clip(((s.X - a[0]) * e[0] + (s.Y - a[1]) * e[1] + (s.Z - a[2]) * e[2]) / (e @ e), 0, 1); np.minimum(best, np.sqrt((s.X - a[0] - k * e[0]) ** 2 + (s.Y - a[1] - k * e[1]) ** 2 + (s.Z - a[2] - k * e[2]) ** 2) - (r0 + (r1 - r0) * (i + k) / (n - 1)), out=best)
        return best
    def add(s, f, k=.03): s.F = smin(s.F, f, k); return s
    def cut(s, f, k=.02): s.F = -smin(-s.F, f, k); return s
    def at(s, P): P = np.atleast_2d(np.asarray(P, float)).copy(); P[:, 0] = np.abs(P[:, 0]) if s.half else P[:, 0]; return map_coordinates(s.F, ((P - s.lo) / s.h).T, order=1, mode='nearest')
    def out(s, p, d=0.0):
        """The point nearest to p that lies d outside the body."""
        p = np.array(p, float); h = s.h * .8
        for _ in range(8): g = np.array([(s.at(p + e)[0] - s.at(p - e)[0]) for e in np.eye(3) * h]) / (2 * h); l = float(g @ g); p = p - g * ((s.at(p)[0] - d) / max(l, 1e-4)) if l > 1e-6 else p
        return V(*p)
    def surface(s, tris, smooth=2):
        F, lo = s.F, s.lo.copy()
        if s.half: F = np.concatenate([F[:0:-1], F], 0); lo[0] = -s.h * (s.F.shape[0] - 1)
        S = F < 0; n = np.array(F.shape); c = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(np.uint8) for i in (0, 1) for j in (0, 1) for k in (0, 1)); act = (c > 0) & (c < 8); I = np.argwhere(act); idx = np.full(act.shape, -1); idx[act] = np.arange(len(I)); P = np.zeros((len(I), 3)); W = np.zeros(len(I))
        for ax in range(3):
            for a in (0, 1):
                for b in (0, 1): o = np.zeros(3, int); o[(ax + 1) % 3], o[(ax + 2) % 3] = a, b; p0 = I + o; p1 = p0.copy(); p1[:, ax] += 1; f0, f1 = F[tuple(p0.T)], F[tuple(p1.T)]; m = (f0 < 0) != (f1 < 0); t = np.where(m, f0 / np.where(m, f0 - f1, 1), 0); P += (o + np.eye(3)[ax] * t[:, None]) * m[:, None]; W += m
        P = (P / W[:, None] + I) * s.h + lo; T_ = []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3; A = np.moveaxis(S, (ax, u, v), (0, 1, 2)); J = np.moveaxis(idx, (ax, u, v), (0, 1, 2)); E = A[:-1, 1:-1, 1:-1] != A[1:, 1:-1, 1:-1]; i, j, k = np.nonzero(E); j += 1; k += 1; q = np.stack([J[i, j - 1, k - 1], J[i, j, k - 1], J[i, j, k], J[i, j - 1, k]], 1); f = ~A[i, j, k]; q[f] = q[f][:, ::-1]; T_.append(q)
        Q = np.concatenate(T_); me = bpy.data.meshes.new('clay'); me.from_pydata([tuple(p) for p in P], [], Q.tolist()); ob = bpy.data.objects.new('clay', me); bpy.context.collection.objects.link(ob); m = ob.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth; m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / (2 * len(Q))); m.use_symmetry = s.half; m.symmetry_axis = 'X'; bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); return m2
def side(me, x0, keep):
    """One half of a mesh, cut at x = x0: (points, faces)."""
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-5, plane_co=(x0, 0, 0), plane_no=(keep, 0, 0), clear_inner=True); bmesh.ops.triangulate(b, faces=b.faces[:]); b.verts.index_update(); P = [tuple(v.co) for v in b.verts]; F = [[v.index for v in f.verts] for f in b.faces]; b.free(); return P, F
def lay(P, F, box, smart=False):
    """Lay a piece of skin flat in its box of the picture."""
    me = bpy.data.meshes.new('u'); me.from_pydata(P, [], F); ob = bpy.data.objects.new('u', me); bpy.context.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if smart: bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=.012, area_weight=.3)
    else: bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, margin=.01)
    bpy.ops.object.mode_set(mode='OBJECT'); U = np.array([tuple(u.uv) for u in me.uv_layers[0].data]); L = [list(p.loop_indices) for p in me.polygons]; bpy.data.objects.remove(ob); w, h = box[2] - box[0], box[3] - box[1]; best = None
    for a in np.linspace(0, math.pi, 37 if not smart else 1)[:-1] if not smart else [0]: q = U @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); lo, hi = q.min(0), q.max(0); k = min(w / (hi[0] - lo[0]), h / (hi[1] - lo[1])); best = (k, q, lo, hi) if best is None or k > best[0] else best
    k, q, lo, hi = best; q = (q - (lo + hi) / 2) * k + [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2]; return [[tuple(q[i]) for i in l] for l in L]
def hide(K, c, name, tris, x0=0, S=1, smart=False):
    """Skin of the clay: left half and right half share one place in the picture when only half was modelled, otherwise each has its own."""
    me = c.surface(tris)
    if smart: P = [tuple(v.co) for v in me.vertices]; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces[:]); F = [[v.index for v in f.verts] for f in b.faces]; b.free(); parts = [(P, F, lay(P, F, SPOT[name], True))]
    else:
        P, F = side(me, x0, 1)
        if name + '_head' in SPOT:  # neck and head lie apart from the trunk
            hd_ = [np.mean([P[i] for i in f], 0) @ np.array([0, .60, .80]) > 1.300 for f in F]; U = [None] * len(F)
            for w, box in ((False, SPOT[name]), (True, SPOT[name + '_head'])): I = [i for i in range(len(F)) if hd_[i] == w]; v = sorted({k for i in I for k in F[i]}); to = {k: n for n, k in enumerate(v)}; L = lay([P[k] for k in v], [[to[k] for k in F[i]] for i in I], box); U = [L[I.index(i)] if hd_[i] == w else U[i] for i in range(len(F))]
        else: U = lay(P, F, SPOT[name])
        parts = [(P, F, U)]
        if c.half and name + '_in' not in SPOT: parts.append(([(-x, y, z) for x, y, z in P], [f[::-1] for f in F], [u[::-1] for u in U]))
        else: P, F = side(me, x0, -1); parts.append((P, F, lay(P, F, SPOT[name + '_in'])))
    A, B, W = [], [], []
    for P, F, U in parts:
        for f, u in zip(F, U): B.append(list(range(len(A), len(A) + 3))); A += [tuple(q * S for q in P[i]) for i in f]; W += u
    K.raw(A, B, 'fur', 1, W); K.clay = (c, name, S); bpy.data.meshes.remove(me)
def finish(K, name, **k):
    """done(), and leave the skin and the clay behind for the painter."""
    o = done(K, name, **k); me = o.data
    if not home_kit.CACHE: return o
    i = o.material_slots.find('fur'); me.calc_loop_triangles(); L = np.array([t.loops[:] for t in me.loop_triangles if t.material_index == i]); co = np.array([tuple(v.co) for v in me.vertices]); vi = np.array([l.vertex_index for l in me.loops]); nn = np.array([tuple(n.vector) for n in me.corner_normals]); uv = np.array([tuple(u.uv) for u in me.uv_layers[0].data]); G = lambda q: np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1); U = uv[L]; ok = ~(U[..., 1] < HAIR[3] + .003).all(1) | (U[..., 0] < HAIR[0] - .003).any(1); L = L[ok]; c, n, S = K.clay; np.savez_compressed(f'{home_kit.CACHE}/{name}.npz', P=G(co[vi[L]]), N=G(nn[L]), U=uv[L], F=c.F.astype(np.float16), lo=c.lo, h=c.h, half=c.half, S=S); return o
def lock(K, pts, nrm, w, th=.35, hue='#1a120d', tip=.10, root=.6):
    """Lock of hair along pts, flat side towards nrm, widest in the middle, pointed at the end."""
    pts = [V(*p) for p in pts]; n = len(pts); P, F, U = [], [], []; K.hue = rgb(hue) if isinstance(hue, str) else hue; v0 = K.r.uniform(HAIR[1] + .001, HAIR[3] - .020)
    for j, p in enumerate(pts):
        t = (pts[min(j + 1, n - 1)] - pts[max(j - 1, 0)]).normalized(); N = nrm(p) if callable(nrm) else V(*nrm); N = (N - t * N.dot(t)).normalized(); s = t.cross(N); k = j / (n - 1); q = w * (lerp(root, 1.1, ss(k * 2.2)) if k < .45 else lerp(1.1, tip, ((k - .45) / .55) ** 1.5)); P += [p + s * q, p + N * q * th, p - s * q, p - N * q * th * .5]; u = lerp(HAIR[0] + .004, HAIR[2] - .004, k); U += [(u, v0), (u, v0 + .009), (u, v0 + .018), (u, v0 + .009)]
    for j in range(n - 1): F += [[j * 4 + i, j * 4 + 4 + i, j * 4 + 4 + (i + 1) % 4, j * 4 + (i + 1) % 4] for i in range(4)]
    F += [[n * 4 - 1 - i for i in range(4)]]; K.soft(K.raw, P, F, 'hairs', K.r.uniform(.85, 1.15), U)

# ---------- horse: 1.55 m at the withers, measured from a draught horse photographed from the side ----------
SHO, HIP = (.175, .98, .655), (.165, 1.18, -.50); KNEE, HOCK = (0, -.495, -.060), (0, -.645, -.160)  # where the legs turn on the body, and where the lower leg hangs on the upper leg
HP, HD, HU = np.array([1.71, 1.235]), np.array([-.839, .545]), np.array([.545, .839])  # head: start at the poll, along the face, out of the face
def hd(d, u, x=0): q = HP + HD * d + HU * u; return (x, float(q[0]), float(q[1]))
def ear(K, M, L, w, hue, inner, n=6, m=4):
    """Ear: a leaf rolled into a cup, open towards +z of M."""
    f = lambda u, v, d: (lambda a, r: M @ V(math.sin(a) * r, v * L, -math.cos(a) * r * .8 + .10 * L * v * v + d))(lerp(2.2, -2.2, u), w * (math.sin(min(1, .30 + v * .75) * PI) ** .75 * (1 - v ** 6) + .02))
    K.hue = rgb(hue); K.grid(lambda u, v: f(u, v, 0), n, m, 'tinted'); K.hue = rgb(inner); K.grid(lambda u, v: f(1 - u, v, .10 * w), n, m, 'tinted')
def horse_clay():
    c = Clay((0, .72, -.98), (.40, 1.90, 1.70), .0105); c.F = c.spine([(1.06, -.64, .21, .18, .15), (1.15, -.53, .32, .24, .262), (1.20, -.40, .36, .28, .298), (1.19, -.26, .37, .29, .298), (1.16, -.12, .372, .315, .292), (1.125, .03, .375, .335, .305), (1.115, .18, .385, .34, .310), (1.12, .32, .392, .335, .298), (1.15, .44, .405, .345, .268), (1.16, .56, .38, .345, .252), (1.14, .68, .29, .285, .222), (1.10, .765, .18, .19, .172)], n=48)
    c.add(c.spine([(1.31, .66, .345, .36, .195), (1.434, .845, .292, .30, .130), (1.511, 1.007, .233, .238, .104), (1.585, 1.13, .172, .180, .088), (1.66, 1.205, .115, .125, .080)]), .075)
    c.add(c.spine([(*hd(d, 0)[1:], a, b, w) for d, a, b, w in ((0, .070, .095, .070), (.10, .092, .130, .098), (.19, .092, .158, .099), (.29, .082, .146, .082), (.38, .073, .096, .061), (.47, .066, .070, .052), (.55, .064, .066, .056), (.602, .048, .054, .048))]), .04)
    E = c.ell; q = hd(.17, -.070, .068); c.add(E(q, (.034, .098, .080), .55), .022); q = hd(.175, .050, .103); c.cut(E(q, (.018, .024, .024)), .014); q = hd(.150, .066, .082); c.add(E(q, (.024, .016, .040), .57), .014); q = hd(.30, .020, .062); c.add(E(q, (.014, .075, .013), -1.02), .016); q = hd(.27, -.005, .098); c.cut(E(q, (.018, .060, .020), .57), .022)  # cheek, eye, brow, cheek bone and the hollow under it
    q = hd(.548, .030, .054); c.add(E(q, (.020, .030, .030)), .015); c.cut(E(hd(.556, .034, .066), (.017, .022, .0125), .35), .008); c.cut(E(hd(.590, -.018, .03), (.055, .040, .0042), .57), .008); c.add(E(hd(.565, -.052), (.040, .032, .028)), .02)  # nostril, mouth, chin
    c.add(E((.185, 1.24, .565), (.095, .30, .125), .50), .07); c.add(E((.185, .985, .60), (.090, .150, .150)), .06); c.cut(c.spine([(1.42, .33, .014, .014, .09), (1.16, .40, .016, .016, .09), (.93, .42, .012, .012, .08)], .335), .07); c.cut(c.spine([(1.46, 1.12, .016, .016, .05), (1.28, .97, .020, .020, .06), (1.10, .86, .016, .016, .07)], .175), .05)  # shoulder blade, upper arm, the line behind it, groove of the neck
    c.add(E((.092, 1.02, .835), (.090, .115, .090)), .05); c.cut(c.spine([(1.16, .955, .02, .02, .010), (.86, .90, .02, .02, .010)]), .045)  # chest
    c.add(E((.215, 1.385, -.245), (.060, .055, .055)), .06); c.cut(E((.315, 1.255, -.165), (.040, .115, .075), -.2), .07); c.add(E((.155, 1.13, -.60), (.135, .230, .205)), .07); c.cut(c.spine([(1.40, -.665, .013, .013, .07), (1.18, -.71, .015, .015, .07), (1.00, -.71, .012, .012, .07)], .285), .05); c.cut(E((0, 1.02, -.86), (.018, .20, .06)), .05)  # hip bone, flank, thigh, the line in the hindquarter
    return c
@model
def horse():
    c = horse_clay()
    K = H(61); hide(K, c, 'horse', 2900); r = K.r
    for s in (1, -1):
        x, y, z = hd(.172, .050); K.hue = rgb('#0b0705'); K.ball(.0215, 'glazed', T(s * .0850, y, z, 0, 0, 0, (.78, 1, 1.05)), 11); K.hue = rgb('#20130d')
        for k, o in ((1, .0), (-1, .0)): K.tube([V(s * (.0850 + .0165 * math.cos(a * .9)), y + k * .0135 * math.cos(a) + .001, z + .0245 * math.sin(a)) for a in [lerp(-1.45, 1.45, i / 6) for i in range(7)]], lambda t: .0022 + .0032 * math.sin(t * PI), 'tinted', 5)  # eyelids
        x, y, z = hd(-.008, .052); ear(K, T(s * .050, y, z, .16, s * .40, -s * .20), .150, .033, '#4a2817', '#2a1a11')
    # mane: falls to the left, a lock now and then to the right; every lock lies on the neck
    top = lambda t: (lambda w: (float(w[0]), float(w[1])))(PchipInterpolator([0, .2, .4, .6, .8, 1], [(1.605, .470), (1.668, .640), (1.708, .820), (1.732, .990), (1.752, 1.130), (1.785, 1.235)])(t)); G = lambda p: (c.out(p, .02) - c.out(p, 0)).normalized()
    n = 26; ln = [(.23 + .09 * math.sin((i + .5) / n * PI)) * r.uniform(.80, 1.12) for i in range(n + 1)]; rows = 6; A = [[tuple(c.out(p, q)) for p, q in ((lambda y, z, L, w: (((-.034, y - .020, z - .004), .003), ((-.004, y + .018, z), .012), ((.050, y - .008, z + .010), .014), ((.092, y - L * .34, z + .036 + w), .014), ((.118, y - L * .68, z + .060 + w * 1.6), .012), ((.128, y - L, z + .076 + w * 2.2), .003)))(*top(i / n), ln[i], .010 * math.sin(i * 2.1)))] for i in range(n + 1)]
    U = [(lerp(HAIR[0] + .004, HAIR[2] - .004, j / (rows - 1)), lerp(HAIR[1] + .001, HAIR[3] - .001, abs((i * .23) % 2 - 1))) for i in range(n + 1) for j in range(rows)]; K.hue = rgb('#17110d'); K.soft(K.raw, [V(*p) for q in A for p in q], [[i * rows + j, i * rows + j + 1, (i + 1) * rows + j + 1, (i + 1) * rows + j] for i in range(n) for j in range(rows - 1)], 'hairs', 1, U)
    for i in range(24):
        t = (i + .5) / 24; y, z = top(t); s = -1 if i % 15 == 7 else 1; L = (.27 + .09 * math.sin(t * PI) + r.uniform(-.05, .05)) * (1 if s > 0 else .55); d = r.uniform(-.03, .03); f = [c.out((s * a, y + e, z + g), q) for a, e, g, q in ((.004, .014, 0, .008), (.050, -.010, .012, .021), (.090, -L * .32, .040 + d * .4, .021), (.118, -L * .68, .066 + d, .018), (.130, -L * 1.04, .082 + d * 1.6, .007))]; lock(K, f, lambda p: G(p), r.uniform(.024, .036), .22, ('#16100c', '#241912', '#0f0b09')[i % 3])
    for i in range(7): a = (i - 3) * .013; lock(K, [c.out(hd(d, .06, a * k), o) for d, k, o in ((-.035, .6, .010), (.045, 1.1, .015), (.13, 1.5, .013), (.205 + .02 * (i % 3), 1.8, .006))], (0, .55, .84), .019, .30, ('#16100c', '#1f1610')[i % 2])  # forelock
    for i in range(20):  # tail
        a = i * 2.4; q = math.sqrt((i + .5) / 20); x, z = math.cos(a) * q, math.sin(a) * q; e = r.uniform(-.04, .04); lock(K, [(x * .020, 1.335 + .02 * z, -.800), (x * .034, 1.300, -.872 + z * .018), (x * .052, 1.14, -.905 + z * .040), (x * .070, .90, -.905 + z * .055), (x * .066 + e * .5, .66, -.895 + z * .055), (x * .040 + e, .44 + abs(e) + .05 * (1 - q), -.885 + z * .035)], (x + .001, .1, z - .25), .036, .5, ('#16100c', '#1f1610', '#0f0b09')[i % 3], .12, .7)
    finish(K, 'horse', dist=.40, floor=.30)
@model
def horse_harness():
    """Bridle, collar and traces of a sledge horse; same origin as `horse`. The hook in the middle of the swingletree is at (0, .62, -1.27)."""
    c = horse_clay(); K = H(72); g = lambda p: (c.out(p, .02) - c.out(p, 0)).normalized()
    def strap(pts, w, o=.007, lay=True, loop=False):
        Q = [c.out(p, o) if lay else V(*p) for p in pts]; P, F = [], []; n = len(Q)
        for i, p in enumerate(Q): t = (Q[(i + 1) % n if loop else min(i + 1, n - 1)] - Q[i - 1 if loop else max(i - 1, 0)]).normalized(); N = g(p); s = t.cross(N).normalized(); P += [p + s * w / 2 - N * .004, p + N * .003, p - s * w / 2 - N * .004]
        for i in range(n if loop else n - 1): j = (i + 1) % n; F += [[i * 3 + k, j * 3 + k, j * 3 + k + 1, i * 3 + k + 1] for k in (0, 1)]
        K.raw(P, F, 'leather', .75)
    for s in (1, -1):
        strap([hd(d, u, s * x) for d, u, x in ((-.045, .085, .030), (-.030, .045, .075), (.06, .005, .100), (.17, -.030, .110), (.30, -.020, .090), (.42, -.005, .070), (.500, -.004, .062))], .024)
        x, y, z = hd(.512, -.004, .066); K.torus(.026, .0042, 'iron', T(s * x, y, z, 0, 0, PI / 2), 12, 5); strap([hd(.055, u, s * x) for u, x in ((.012, .100), (.055, .098), (.092, .060), (.098, 0))], .024)
        strap([hd(d, u, s * x) for d, u, x in ((-.02, .02, .085), (.03, -.06, .095), (.07, -.11, .070), (.09, -.135, 0))], .018); K.lathe([(.013, 0), (.011, .004), (0, .005)], 8, 'brass', Matrix.Translation(c.out(hd(.055, .012, s * .100), .010)) @ T(0, 0, 0, 0, 0, -s * PI / 2))
        strap([hd(.512, -.004, s * .068), (s * .125, 1.36, 1.44), (s * .165, 1.42, 1.18), (s * .195, 1.52, .95), (s * .150, 1.66, .74)], .018, 0, False)
    strap([hd(.36, .078 * math.cos(a) - .006, .072 * math.sin(a)) for a in [i / 16 * math.tau for i in range(16)]], .024, loop=True)
    # collar: stuffed leather round the foot of the neck, wooden hames with brass knobs
    cen, up = V(0, 1.335, .775), V(0, .80, -.60); ring = lambda a, k=1, o=.030: c.out(cen + up * math.cos(a) * .40 * k + V(1, 0, 0) * math.sin(a) * .26 * k, o); n = 26; Q = [ring(i / n * math.tau) for i in range(n + 1)]; K.soft(K.tube, Q, lambda t: .040 + .010 * math.sin(t * math.tau - PI / 2), 'leather', 9, caps=False, var=.6)
    for s in (1, -1): K.tube([ring(s * a, 1, .072) + V(0, .02, .0) * (1 - a) for a in [lerp(.02, 2.75, i / 11) for i in range(12)]] , lambda t: .019 - .004 * abs(t * 2 - 1), 'waxed', 7, var=.9); p = ring(s * .10, 1, .085); K.tube([p, p + V(s * .035, .075, -.012), p + V(s * .050, .135, -.015)], .013, 'waxed', 7, .010, var=.9); K.ball(.020, 'brass', Matrix.Translation(p + V(s * .052, .150, -.016)), 9)
    # traces, back strap and belly band, swingletree
    band = [c.out((math.sin(a) * .33, 1.13 + math.cos(a) * .37, .16), .007) for a in [i / 26 * math.tau for i in range(26)]]; strap([tuple(p) for p in band], .055, .007, True, True)
    for s in (1, -1):
        a = ring(s * 1.62, 1, .085); K.tube([a, V(s * .345, 1.075, .16), V(s * .345, .92, -.45), V(s * .36, .70, -1.00), V(s * .37, .625, -1.22)], .011, 'leather', 6, var=.7); K.torus(.024, .006, 'iron', Matrix.Translation(a) @ T(0, 0, 0, 0, 0, PI / 2), 10, 5)
    K.tube([V(-.41, .62, -1.225), V(0, .62, -1.235), V(.41, .62, -1.225)], lambda t: .017 + .012 * math.sin(t * PI), 'oak', 8, var=.9); K.torus(.024, .0065, 'iron', T(0, .62, -1.272, 0, PI / 2, PI / 2), 10, 5); [K.lathe([(.024, -.012), (.024, .012)], 9, 'iron', T(s * .37, .62, -1.225, 0, 0, PI / 2)) for s in (1, -1)]
    done(K, 'horse_harness', dist=.15, floor=.35)
@model
def horse_leg_f():
    c = Clay((-.13, -.55, -.20), (.13, .20, .20), .0072, False); c.F = c.spine([(.06, 0, .115, .115, .060), (-.06, 0, .122, .122, .072), (-.204, -.005, .100, .104, .068), (-.300, -.022, .080, .084, .058), (-.400, -.043, .062, .064, .049), (-.495, -.060, .052, .052, .047)], 0, 30); c.add(c.ell((.026, -.17, .045), (.044, .13, .050)), .03); c.add(c.ell((.010, -.10, -.10), (.040, .060, .040)), .03); c.cut(c.spine([(-.10, -.02, .010, .010, .03), (-.38, -.055, .008, .008, .03)], .085), .03); K = H(62); hide(K, c, 'horse_leg_f', 460); finish(K, 'horse_leg_f', dist=.35, floor=.42)
@model
def horse_leg_b():
    c = Clay((-.16, -.71, -.40), (.16, .22, .26), .0085, False); c.F = c.spine([(.05, -.03, .16, .18, .075), (-.11, -.070, .215, .215, .100), (-.21, -.076, .198, .196, .098), (-.307, -.096, .142, .140, .080), (-.404, -.108, .094, .092, .060), (-.500, -.128, .062, .062, .046), (-.575, -.146, .053, .056, .042), (-.645, -.160, .055, .058, .044)], 0, 34); c.add(c.ell((.02, -.22, .085), (.055, .075, .060)), .04); c.add(c.ell((0, -.600, -.222), (.024, .060, .024), .18), .022); c.cut(c.spine([(-.30, -.16, .008, .008, .03), (-.56, -.185, .008, .008, .03)], .075), .025); K = H(63); hide(K, c, 'horse_leg_b', 560); finish(K, 'horse_leg_b', dist=.35, floor=.42)
def shin(name, seed, back, y1):
    """Lower leg: knee or hock at the origin, ground at y1."""
    c = Clay((-.085, y1 + .06, -.12), (.085, .08, .14), .0055, False); h = y1 + .30; c.F = c.spine([(.035, 0, .052, .054, .046), (-.035, .002, .053, .054, .049), (-.095, .002, .040, .050, .038), (h, 0, .034, .047, .031), (y1 + .190, 0, .037, .049, .034), (y1 + .155, .003, .046, .056, .043), (y1 + .118, .022, .040, .043, .040), (y1 + .080, .044, .050, .052, .052)], 0, 30)
    if back: c.add(c.ell((0, .025, -.050), (.023, .060, .026), -.2), .02)
    else: c.add(c.ell((0, 0, .034), (.040, .046, .026)), .02)
    [c.cut(c.spine([(-.08, -.012, .006, .006, .02), (y1 + .20, -.012, .006, .006, .02)], s * .046), .018) for s in (1, -1)]
    K = H(seed); hide(K, c, name, 460); A = T(0, y1, 0); n = 13; ring = lambda y, r, zc: [A @ V(math.sin(a) * r, y, zc + math.cos(a) * r * (1.10 if math.cos(a) > 0 else .90)) for a in [i / n * math.tau for i in range(n + 1)]]; P = ring(0, .076, .070) + ring(.014, .076, .068) + ring(.055, .064, .056) + ring(.088, .055, .046) + ring(.096, .048, .044); K.vc = lambda p: tuple(x * (.8 + .5 * noise3(np.array([[p.x * .4, p.y * 5, p.z * .4]]), 30, 3)[0]) for x in rgb('#3d322a')); K.raw(P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(4) for i in range(n)] + [list(range(n))[::-1]], 'glazed'); K.vc = None; r = K.r
    for i in range(12): a = PI + (i - 5.5) * .36; x, z = math.sin(a), math.cos(a); u = r.uniform(.9, 1.1); lock(K, [A @ V(x * .038, .235, z * .044), A @ V(x * .058 * u, .175, .002 + z * .070), A @ V(x * .072 * u, .110, .012 + z * .090), A @ V(x * .078 * u, .030 + r.uniform(0, .02), .024 + z * .094)], (x, .2, z), .0165, .35, ('#16100c', '#231811', '#0f0b09')[i % 3])  # long hair over the hoof
    finish(K, name, dist=.22, floor=.38)
@model
def horse_shin_f(): shin('horse_shin_f', 64, False, -.485)
@model
def horse_shin_b(): shin('horse_shin_b', 65, True, -.535)

# ---------- dog: kooikerhondje, 40 cm at the shoulder, measured from a photograph ----------
RED, WHT = rgb('#8a451c'), rgb('#ebe3d6'); tone = lambda K, c, a=.82, b=1.06: (lambda k: tuple(x * k for x in c))(K.r.uniform(a, b))
@model
def dog():
    c = Clay((0, .15, -.42), (.13, .54, .46), .0042); c.F = c.spine([(.295, -.235, .048, .040, .042), (.305, -.200, .070, .075, .062), (.315, -.145, .080, .082, .073), (.322, -.080, .082, .078, .071), (.318, 0, .084, .084, .074), (.302, .070, .092, .098, .082), (.295, .130, .094, .101, .082), (.300, .180, .082, .092, .071), (.305, .210, .055, .066, .050)])
    c.add(c.spine([(.345, .165, .058, .078, .060), (.378, .225, .050, .060, .051), (.402, .275, .045, .048, .046)]), .03); c.add(c.ell((0, .425, .318), (.049, .042, .056), .15), .022); c.add(c.spine([(.416, .350, .031, .032, .031), (.394, .390, .0225, .0240, .0235), (.383, .417, .0165, .0180, .0190)]), .016)
    c.add(c.ell((.050, .275, -.185), (.036, .078, .066)), .03); c.add(c.ell((.050, .265, .130), (.032, .075, .048)), .03); c.add(c.ell((0, .290, .228), (.040, .068, .026), .25), .02); c.add(c.ell((0, .216, -.01), (.020, .018, .10), .10), .025); c.add(c.ell((.034, .262, -.258), (.024, .062, .020), -.15), .018)  # chest fur, belly, trousers
    c.add(c.spine([(.500, -.350, .008, .012, .007), (.470, -.372, .018, .024, .015), (.425, -.375, .023, .037, .021), (.378, -.345, .021, .036, .020), (.345, -.298, .016, .026, .017), (.332, -.250, .016, .018, .016)]), .012)  # plume
    c.cut(c.ell((.0300, .4325, .3585), (.0110, .0100, .0100)), .006); c.add(c.ell((.0275, .4435, .3575), (.0120, .0055, .0130), .2), .006); c.cut(c.ell((.010, .3700, .4150), (.022, .0020, .034), .62), .003); c.add(c.ell((.0610, .3720, .2980), (.0100, .0600, .0320), .06, 0, -.10), .006); c.add(c.ell((.0480, .4300, .3040), (.0170, .0110, .0240), 0, 0, -.5), .010)  # eye, mouth, ear
    K = H(66); hide(K, c, 'dog', 2100); r = K.r; K.hue = rgb('#120c0a'); K.ball(.0125, 'glazed', T(0, .3885, .4355, .4, 0, 0, (1.08, .88, .85)), 9)
    for s in (1, -1):
        K.hue = rgb('#1f1007'); K.ball(.0092, 'glazed', T(s * .0268, .4325, .3578), 9); K.hue = rgb('#2a170d'); [K.tube([V(s * (.0262 + .0085 * math.cos(a)), .4325 + k * .0068 * math.cos(a), .3578 + .0118 * math.sin(a)) for a in [lerp(-1.5, 1.5, i / 5) for i in range(6)]], lambda t: .0008 + .0013 * math.sin(t * PI), 'tinted', 4) for k in (1, -1)]
        for i in range(6): a = (i - 2.5) / 2.5; lock(K, [(s * .067, .352 + .008 * abs(a), .298 + a * .022), (s * .070, .328, .298 + a * .025), (s * .064, .294 + .016 * abs(a) + r.uniform(-.008, .008), .300 + a * .024)], (s, .1, 0), .0085, .45, '#1a100b')
        for i in range(5): y = .285 - .020 * i; lock(K, [(s * .036, y, -.262), (s * .038, y - .016, -.280), (s * .036, y - .040, -.283)], (s * .4, 0, -1), .0095, .45, tone(K, WHT))
    for i in range(20):  # loose hair along the plume
        t = i / 19; q = t * 3.99; bx = [(.345, -.300), (.385, -.352), (.430, -.385), (.470, -.378), (.498, -.352)]; k = int(q); q -= k; y, z = lerp(bx[k][0], bx[k + 1][0], q), lerp(bx[k][1], bx[k + 1][1], q); a = r.uniform(-.5, .5); u = lerp(-1.1, 1.3, t); d = V(a * .5, math.sin(u) * .8 - .10, -math.cos(u)).normalized(); L = r.uniform(.045, .070); b = V(a * .018, y - d.y * .012, z - d.z * .012); lock(K, [b, b + d * L * .5 + V(0, -.004, 0), b + d * L + V(0, -.016, 0)], (1 if i % 2 else -1, .3, 0), r.uniform(.0085, .0115), .5, tone(K, WHT, .9, 1.06))
    finish(K, 'dog', dist=.12, floor=.46)
def dogleg(name, seed, pts, paw, hair):
    c = Clay((-.045, -.236, -.085), (.045, .05, .075), .0030, False); c.F = c.spine(pts, 0, 28); c.add(c.ell((0, -.2185, paw), (.0190, .0140, .0275)), .010); [c.cut(c.ell((q, -.2185, paw + .024), (.0015, .012, .014)), .003) for q in (-.0068, .0068)]; K = H(seed); hide(K, c, name, 300); r = K.r; K.hue = rgb('#1c1411'); [K.ball(.0040, 'glazed', T(q, -.2245, paw + .0255, 0, 0, 0, (.7, .8, 1.4)), 5) for q in (-.011, 0, .011)]
    for y, z in hair: lock(K, [(0, y, z + .004), (.002, y - .014, z - .010), (0, y - .046, z - .006)], (.3 * r.uniform(-1, 1), 0, -1), .0105, .45, tone(K, WHT))
    finish(K, name, dist=.07, floor=.48)
@model
def dog_leg(): dogleg('dog_leg', 67, [(.022, 0, .034, .036, .022), (-.02, -.002, .034, .036, .025), (-.065, -.005, .0225, .0240, .0185), (-.115, -.004, .0170, .0180, .0150), (-.165, -.002, .0150, .0155, .0135), (-.196, 0, .0170, .0165, .0155)], .012, [(-.030 - .021 * i, -.022 + .002 * i) for i in range(6)])
@model
def dog_leg_b():
    """Hind leg with a hock; origin at the top as well."""
    dogleg('dog_leg_b', 71, [(.018, .010, .046, .046, .026), (-.030, .008, .042, .042, .026), (-.072, -.012, .024, .026, .0185), (-.104, -.034, .0165, .0175, .0140), (-.128, -.042, .0160, .0180, .0135), (-.165, -.030, .0140, .0145, .0125), (-.196, -.018, .0165, .0160, .0150)], -.004, [(-.045, -.026), (-.066, -.038)])
@model
def cat():
    S = 1.14; c = Clay((-.14, -.004, -.17), (.14, .34, .145), .0033, False); c.F = c.spine([(.050, -.058, .076, .078, .073), (.095, -.050, .080, .080, .076), (.145, -.026, .069, .073, .066), (.190, .000, .055, .062, .054), (.225, .022, .043, .049, .043)]); from scipy.interpolate import CubicSpline
    for s in (1, -1): c.add(c.ell((s * .060, .062, -.016), (.034, .064, .074), .15), .020); c.add(c.spine([(.013, .010, .013, .012, .016), (.013, .060, .013, .011, .017), (.012, .086, .011, .010, .017)], s * .060), .010); c.add(c.spine([(.165, .036, .026, .028, .022), (.100, .060, .0185, .0195, .0170), (.045, .069, .0148, .0158, .0138), (.018, .072, .0136, .0146, .0136)], s * .0250), .012); c.add(c.ell((s * .0250, .0125, .084), (.0168, .0126, .0225)), .008)
    c.add(c.ell((0, .272, .046), (.0465, .0405, .0445)), .016); [c.add(c.ell((s * .0105, .2580, .0855), (.0138, .0108, .0125)), .007) for s in (1, -1)]; c.add(c.ell((0, .2475, .081), (.0110, .0075, .0100)), .006); c.add(c.ell((0, .2720, .0855), (.0082, .0150, .0095), -.25), .010); [c.cut(c.ell((s * .0208, .2790, .0838), (.0100, .0088, .0082)), .004) for s in (1, -1)]; [c.add(c.ell((s * .0285, .2600, .0600), (.0200, .0170, .0200)), .010) for s in (1, -1)]; [c.cut(c.ell((s * .009, .2500, .0945), (.0085, .0010, .0060), 0, 0, s * .35), .002) for s in (1, -1)]
    tl = [(-.02, .018, -.128), (-.078, .017, -.112), (-.112, .016, -.055), (-.115, .015, .012), (-.092, .015, .068), (-.046, .016, .110), (.002, .017, .124)]; c.add(c.tube3(CubicSpline(np.linspace(0, 1, 7), tl)(np.linspace(0, 1, 26)), .0168, .0130), .008); K = H(68); hide(K, c, 'cat', 1750, 0, S, True); r = K.r
    for s in (1, -1): ear(K, T(s * .0285 * S, .300 * S, .036 * S, -.05, s * .25, -s * .24, S), .041, .0190, '#5d4731', '#b98a77', 6, 3); K.hue = rgb('#7f7a34'); K.ball(.0084 * S, 'glazed', T(s * .0204 * S, .2788 * S, .0795 * S), 9); K.hue = (.004, .004, .003); K.lathe([(.0050 * S, 0), (.003 * S, .0010 * S), (0, .0013 * S)], 8, 'glazed', T(s * .0219 * S, .2790 * S, .0871 * S, PI / 2, s * .20, 0) @ T(0, 0, 0, 0, 0, 0, (.62, 1, 1.05)))
    K.hue = rgb('#b06a5c'); K.poly([(-.0050, .003), (.0050, .003), (0, -.0045)], .004, 'glazed', T(0, .2650 * S, .0962 * S, -.3), 0); K.hue = rgb('#efeae0')
    for s in (1, -1): [K.tube([V(s * .014 * S, (.2575 + .003 * (i - 1.5)) * S, .0955 * S), V(s * .045 * S, (.262 + .008 * (i - 1.5)) * S, .098 * S), V(s * .080 * S, (.255 + .014 * (i - 1.5)) * S, .083 * S)], .00035, 'glazed', 3, .0001, caps=False) for i in range(4)]
    finish(K, 'cat', dist=.09, floor=.46, ground=0)

# ---------- pigeon: measured from a photograph, 24 cm high ----------
@model
def pigeon():
    q = .80; c = Clay((0, .035, -.215), (.075, .255, .125), .0027); sp = lambda L: [tuple(v * q for v in p) for p in L]
    c.F = c.spine(sp([(.066, -.180, .012, .014, .026), (.096, -.110, .032, .034, .042), (.124, -.045, .056, .063, .060), (.140, .012, .062, .071, .066), (.160, .056, .058, .068, .059), (.197, .080, .043, .048, .043), (.236, .096, .031, .033, .031), (.264, .106, .027, .027, .026)])); c.add(c.ell((0, .278 * q, .116 * q), (.0245 * q, .0235 * q, .0300 * q)), .008)
    c.add(c.spine(sp([(.178, .050, .030, .034, .014), (.150, -.020, .040, .044, .016), (.112, -.095, .030, .036, .013), (.082, -.165, .013, .018, .008), (.068, -.215, .007, .010, .006)]), .056 * q, 30, .016 * q), .005); K = H(69); hide(K, c, 'pigeon', 700); r = K.r
    for i in range(7):  # tail feathers
        a = (i - 3) / 3; y = (.064 + .0015 * (3 - abs(i - 3))) * q; w = .0125 * q; P = [(a * .010 * q - w * .8, y, -.150 * q), (a * .010 * q + w * .8, y, -.150 * q), (a * .021 * q + w, y - .026 * q, -.225 * q), (a * .022 * q + w * .9, y - .032 * q, -.247 * q), (a * .022 * q - w * .9, y - .032 * q, -.247 * q), (a * .021 * q - w, y - .026 * q, -.225 * q)]; g = rgb('#7d848c'); K.hue = tone(K, g, .9, 1.1); K.raw(P, [[0, 5, 2, 1]], 'tinted'); K.raw([(x, y_ - .0012, z) for x, y_, z in P], [[0, 1, 2, 5]], 'tinted'); K.hue = rgb('#26282c'); K.raw(P, [[5, 4, 3, 2]], 'tinted'); K.raw([(x, y_ - .0012, z) for x, y_, z in P], [[2, 3, 4, 5]], 'tinted')
    K.hue = rgb('#39332f'); K.lathe([(.0062, 0), (.0050, .008), (.0032, .018), (.0011, .025), (0, .026)], 7, 'glazed', T(0, .2205, .1125, PI / 2 + .42)); K.hue = rgb('#dcd8d2'); [K.ball(.0040, 'tinted', T(s * .0024, .2245, .1165, .4, 0, 0, (.9, .75, 1.35)), 6) for s in (1, -1)]
    for s in (1, -1):
        K.hue = rgb('#c4551c'); K.ball(.0050, 'glazed', T(s * .0160, .2275, .0955), 8); K.hue = (.004, .003, .003); K.lathe([(.0028, 0), (0, .0009)], 7, 'glazed', T(s * .0207, .2275, .0958, 0, 0, -s * PI / 2)); K.hue = rgb('#b9b2ab'); K.torus(.0052, .0011, 'tinted', T(s * .0183, .2275, .0956, 0, 0, PI / 2), 9, 3)
        K.hue = rgb('#7d848c'); K.tube([V(s * .021, .068, .006), V(s * .021, .048, -.002), V(s * .021, .034, -.006)], lambda t: .0115 - .0065 * t, 'tinted', 7); K.hue = rgb('#a83a34'); K.tube([V(s * .021, .040, -.005), V(s * .021, .020, -.002), V(s * .021, .006, .004)], .0032, 'tinted', 6)
        for a, L in ((-.45, .029), (0, .034), (.45, .029), (PI, .018)): x, z = s * .021 + math.sin(a) * L, .004 + math.cos(a) * L; K.hue = rgb('#a83a34'); K.tube([V(s * .021, .0065, .004), V(lerp(s * .021, x, .55), .0060, lerp(.004, z, .55)), V(x, .0030, z)], .0027, 'tinted', 5, .0014); K.hue = rgb('#2b2a2c'); K.rod(V(x, .003, z), V(x + math.sin(a) * .006, .0012, z + math.cos(a) * .006), .0012, 'tinted', .0003, 3)
    finish(K, 'pigeon', dist=.05, floor=.48, ground=0)
@model
def pigeon_wing():
    """Spread wing to +x, front edge to +z; the other side is the same with scale.x = -1. Drawn as one cut-out shape of single feathers."""
    K = H(70); top, und, dk = rgb('#8d949b'), rgb('#dfe3e6'), rgb('#3a3d42'); r = K.r
    def feather(x, z, a, L, w, c, y): ca, sa = math.cos(a), math.sin(a); f = lambda t, s: (x + sa * t * L + ca * s * w, y + .004 * math.sin(t * PI) - .006 * t * t, z - ca * t * L + sa * s * w); P = [f(0, -.5), f(0, .5), f(.7, .62), f(.94, .40), f(1, 0), f(.94, -.40), f(.7, -.62)]; K.hue = c; K.raw(P, [[0, 1, 2, 3, 4, 5, 6]], 'tinted', r.uniform(.9, 1.08)); K.hue = tuple(q * .85 for q in und); K.raw([(p[0], p[1] - .0012, p[2]) for p in P], [[6, 5, 4, 3, 2, 1, 0]], 'tinted')
    for i in range(10): t = i / 9; feather(.165 + .095 * t, .012 - .010 * t * t, lerp(.10, 1.28, t ** .9), lerp(.105, .150, math.sin(t * 2.4)), .024, tuple(lerp(p, q, .75) for p, q in zip(top, dk)), .0015 * i)
    for i in range(9): t = i / 8; feather(.012 + .150 * t, .004 + .010 * t, lerp(-.12, .08, t), lerp(.085, .105, t), .026, top, -.002 + .0010 * i)
    for j, (dz, L, k) in enumerate(((0, .062, dk), (.004, .050, top), (.010, .034, dk), (.014, .024, top))):
        for i in range(8): t = i / 7; feather(.012 + .160 * t, .012 + .012 * math.sin(t * 2.2) + dz * .3, lerp(-.10, .20, t), L, .026, k, .004 + .0016 * j)
    K.hue = top; K.tube([V(0, .002, .010), V(.06, .006, .030), V(.13, .006, .034), V(.20, .004, .024), V(.262, .001, .004)], lambda t: .0115 - .008 * t, 'tinted', 6, sq=.7); done(K, 'pigeon_wing', dist=.05, floor=.5)

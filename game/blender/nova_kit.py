"""Tools for nova.py: driftwood, snow that finds its own place on whatever is built, broken ice, stones."""
from home_kit import *
import home_kit
from mathutils.bvhtree import BVHTree
FREE = dict(snow=1, ice=.66, greywood=1, oldwood=1, plank=1.5, rock=1.3, canvas=4, dyed=3)  # seamless pictures that may run on past the edge -> how fine they lie: 1 = metres / 2
ASTINT = dict(rope=rgb('#a88a5c'), black=(.006, .005, .004), leather=rgb('#5e3b25'))  # these go along with 'tinted': fewer pieces to draw
PICS = {'nova', 'find_print'}  # pictures counted from the top left corner
SOFT.update(snow=.42, ice=.34, canvas=.25); METAL['lead'] = rgb('#5f656b'); CACHE = [None]
WHITE = (1, 1, 1)
class N(H):
    """Kit whose snow, ice, grey wood and rock keep their real scale, and take a colour per point (tone)."""
    def raw(s, verts, faces, mat, var=1.0, uvs=None, M=None, smooth=True, jitter=0.0, grain=None):
        if mat in ASTINT: h, v_, s.hue, s.vc = s.hue, s.vc, ASTINT[mat], None; s.raw(verts, faces, 'tinted', var, uvs, M, smooth, jitter, grain); s.hue, s.vc = h, v_; return
        if mat in PICS and uvs: uvs = [(a, 1 - b) for a, b in uvs]
        if mat not in FREE: return super().raw(verts, faces, mat, var, uvs, M, smooth, jitter, grain)
        v0, f0 = len(s.v), len(s.f); Kit.raw(s, verts, faces, mat, var, uvs, M, smooth, jitter, grain); seen, to, keep, F = {}, [], [], []
        for p in s.v[v0:]:
            k = (round(p.x, 5), round(p.y, 5), round(p.z, 5))
            if k not in seen: seen[k] = v0 + len(keep); keep.append(p)
            to.append(seen[k])
        s.v[v0:] = keep; s.wt[v0:] = [None] * len(keep)
        for q in zip(s.f[f0:], s.uv[f0:], s.m[f0:], s.k[f0:], s.smooth[f0:]):
            g = [to[i - v0] for i in q[0]]; pick = [i for i in range(len(g)) if g[i] != g[i - 1]]
            if len(set(g)) == len(pick) > 2: F.append(([g[i] for i in pick], [q[1][i] for i in pick], *q[2:]))
        for n, L in enumerate((s.f, s.uv, s.m, s.k, s.smooth)): L[f0:] = [x[n] for x in F]
        if F:
            z = FREE[mat]; s.uv[f0:] = [s.lie([(u * z, v * z) for u, v in f[1]], f[0], z) if s.along else [(u * z, v * z) for u, v in f[1]] for f in F]; s.uv[f0:] = s.settle([f[0] for f in F], s.uv[f0:], mat)
        s.sf += [s.round] * len(F); s.fm += [s.firm] * len(F); tn, s.tone = s.tone, None; tn = tn and dict(zip(to, tn)); s.c += [[tn[i] for i in f[0]] if tn else s.hue if mat in TINT else WHITE for f in F]
    along = None
    def settle(s, F, U, mat):
        """Moves every loose piece of the picture to a place between -1 and 1 (0 and 2 upwards, the game counts from the top): that takes half the room in the file. Wide snow and ice get a somewhat larger picture."""
        up, K = {}, [[(i, round(u, 3), round(v, 3)) for i, (u, v) in zip(f, q)] for f, q in zip(F, U)]
        def find(a):
            while up[a] != a: up[a] = up[up[a]]; a = up[a]
            return a
        for ks in K:
            for k in ks: up.setdefault(k, k)
            for k in ks[1:]: up[find(k)] = find(ks[0])
        part = {}; [part.setdefault(find(ks[0]), []).append(n) for n, ks in enumerate(K)]
        for fs in part.values():
            lo = [min(u[i] for n in fs for u in U[n]) for i in (0, 1)]; sp = [max(u[i] for n in fs for u in U[n]) - lo[i] for i in (0, 1)]; m = max(sp); k = 1.985 / m if 1.985 < m < 6.4 and mat in ('snow', 'ice') else 1; o = [t + s.r.random() * max(0, 1.99 - q * k) if q * k < 1.99 else 0 for q, t in zip(sp, (-.995, .005))]
            for n in fs: U[n] = [((u[0] - lo[0]) * k + o[0], (u[1] - lo[1]) * k + o[1]) for u in U[n]]
        return U
    def lie(s, u, f, z):
        """Grain along a long beam: the picture runs to and fro between its two ends instead of on and on."""
        Mi, g, ts, us = s.along; t = [(Mi @ s.v[i])[g] for i in f]
        if max(t) - min(t) < .012: a, b = (min(q[i] for q in u) for i in (0, 1)); return [(q[0] - a, q[1] - b) for q in u]
        b = math.floor(min(q[1] for q in u)); return [(float(np.interp(w, ts, us)), q[1] - b) for w, q in zip(t, u)]
    def bx(s, w, h, d, mat, M=None, bev=.006, var=1.0, grain=None, n=1, wob=0, jit=.06, ends=None):
        D = (w, h, d); g = D.index(max(D)) if grain is None else grain; L = D[g] / 2
        if mat in FREE and D[g] * FREE[mat] > 1.9: ts = [lerp(-L, L, j / n) for j in range(n + 1)]; s.along = ((M or T()).inverted(), g, ts, fold(ts, FREE[mat] / 2))
        super().bx(w, h, d, mat, M, bev, var, grain, n, wob, jit, ends); s.along = None
def fold(ts, k):
    """Picture coordinates for steps along a beam, turning back at a step whenever the picture ends."""
    u, d, o = 0.0, 1, [0.0]
    for a, b in zip(ts, ts[1:]):
        q = abs(b - a) * k
        if not -1e-6 <= u + d * q <= .998: d = -d
        u = clamp(u + d * q, 0, .998) if -1e-6 <= u + d * q <= .998 else (.998 if u < .5 else 0); o.append(u)
    return o
def mesh_in(K, P, F, mat, tris=0, var=1.0, scale=2.0, tone=None):
    """Loose mesh into the kit, with fewer triangles if asked; picture laid on from above, and down the steep sides as well."""
    if tris and sum(len(f) - 2 for f in F) > tris:
        me = bpy.data.meshes.new('t'); me.from_pydata([tuple(p) for p in P], [], F); ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = tris / sum(len(f) - 2 for f in F); bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = [Vector(v.co) for v in m2.vertices]; F = [list(p.vertices) for p in m2.polygons]; bpy.data.objects.remove(ob); bpy.data.meshes.remove(m2)
    if not F: return
    if tone: K.tone = [tone(p) for p in P]
    K.round = True; K.raw(P, F, mat, var, [((p[0] + .4 * p[1]) / scale, (p[2] - 1.25 * p[1]) / scale) for p in P]); K.round = False
def snow_on(K, depth=.05, cell=.08, box=None, slope=.62, bare=0.0, corner=0.0, seed=1, skip=(), tris=0, step=None, wide=None, ragged=.16, keep=None, top=60, lumps=.5, f=1.1, crumb=6):
    """Lets snow fall on everything built so far: it lies where the surface is flat enough, thins out to nothing at an edge, and heaps up against anything that rises beside it (corner).
    bare = share blown clean, keep(x, y, z) -> 0..1 = how much stays there."""
    fc = [q for q, m in zip(K.f, K.m) if K.mats[m] not in ('ember', 'flame', *skip)]; bvh = BVHTree.FromPolygons([tuple(v) for v in K.v], fc); down = V(0, -1, 0); step = step or cell * 1.05; wide = wide or max(cell * 1.4, depth * 1.6)
    used = {i for q in fc for i in q}; xs, zs = [K.v[i].x for i in used], [K.v[i].z for i in used]; x0, x1, z0, z1 = box or (min(xs) - .01, max(xs) + .01, min(zs) - .01, max(zs) + .01); nx, nz = max(1, math.ceil((x1 - x0) / cell)), max(1, math.ceil((z1 - z0) / cell)); X = lambda i: x0 + (x1 - x0) * i / nx + .00037; Zz = lambda j: z0 + (z1 - z0) * j / nz + .00041
    G = np.array([[X(i), 0, Zz(j)] for j in range(nz + 1) for i in range(nx + 1)]); rag = (noise3(G, 6 * f, seed) - .5) * 2 * ragged; pat = noise3(G, f, seed + 7) * .65 + noise3(G, 2.7 * f, seed + 8) * .35; lum = noise3(G, 2.2 * f, seed + 3)
    def hit(x, z):
        p, n, i, d = bvh.ray_cast(V(x, top, z), down); return (p.y, abs(n.y)) if p is not None else None
    W = nx + 1; node, H0 = {}, {}
    for k, (x, _, z) in enumerate(G):
        h = hit(x, z)
        if h: H0[k] = h[0]
        if h and h[1] > slope + rag[k] and pat[k] > bare * .8 and (keep is None or keep(x, h[0], z) > .04): node[k] = h[0]
    def bound(a, b):
        """Last point from a towards b that still carries snow; True when the way is blocked by something higher."""
        pa, pb = G[a], G[b]; ya = node[a]; lo, hi = 0.0, 1.0; best = (pa[0], ya, pa[2]); wall = H0.get(b, -99) > ya + step
        for _ in range(6):
            t = (lo + hi) / 2; x, z = pa[0] + (pb[0] - pa[0]) * t, pa[2] + (pb[2] - pa[2]) * t; h = hit(x, z)
            if h and h[1] > slope + rag[a] and abs(h[0] - ya) < step * max(.35, t): lo = t; best = (x, h[0], z)
            else: hi = t
        return best, lo, wall
    link = lambda a, b: a in node and b in node and abs(node[a] - node[b]) < step
    left = set(node)
    while left:  # loose crumbs of snow look like mistakes: only patches of some size stay
        q = [left.pop()]; part = list(q)
        while q:
            k = q.pop()
            for m in (k - 1, k + 1, k - W, k + W):
                if m in left and abs(m % W - k % W) < 2 and link(k, m): left.discard(m); q.append(m); part.append(m)
        if len(part) < crumb: [node.pop(k) for k in part]
    edge, far, near = {}, {k: 9.0 for k in node}, {k: 9.0 for k in node}
    for k in node:
        i, j = k % W, k // W
        for q, ok in ((k - 1, i > 0), (k + 1, i < nx), (k - W, j > 0), (k + W, j < nz)):
            if ok and not link(k, q): e = bound(k, q); edge[(k, q)] = e; g = near if e[2] else far; g[k] = min(g[k], e[1] * cell)
            elif not ok: far[k] = min(far[k], cell * .5)
    for _ in range(max(nx, nz)):
        ch = False
        for k in node:
            for q in (k - 1, k + 1, k - W, k + W):
                if q in node and abs(q % W - k % W) < 2 and link(k, q):
                    for g in (far, near):
                        if g[q] + cell < g[k] - 1e-6: g[k] = g[q] + cell; ch = True
        if not ch: break
    def thick(k): d = min(1, far[k] / wide); return (depth * math.sqrt(max(0, 1 - (1 - d) ** 2)) * (1 - lumps / 2 + lumps * lum[k]) + corner * math.exp(-near[k] / max(.05, corner * 1.3)) * min(1, d + .3)) * ss((pat[k] - bare * .8) / .11 + .12) * (keep(G[k][0], node[k], G[k][2]) if keep else 1)
    top_ = {k: node[k] + thick(k) for k in node}
    for _ in range(2):
        new = {}
        for k in node: q = [top_[m] for m in (k - 1, k + 1, k - W, k + W) if m in node and abs(m % W - k % W) < 2 and link(k, m)]; new[k] = max(node[k] + .25 * thick(k), (top_[k] * 2 + sum(q)) / (2 + len(q))) if len(q) > 1 else top_[k]
        top_ = new
    P, F, at = [], [], {}
    def pt(key):
        if key in at: return at[key]
        if isinstance(key, tuple): (x, y, z), t, wall = edge[key]; y = y + (top_[key[0]] - node[key[0]]) * 1.05 if wall else y - .003
        else: x, z = G[key][0], G[key][2]; y = top_[key]
        at[key] = len(P); P.append(V(x, y, z)); return at[key]
    for j in range(nz):
        for i in range(nx):
            c = [j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i]; ins = [k in node for k in c]
            if not any(ins): continue
            gr = [0, 1, 2, 3]
            for _ in range(3):
                for a in range(4):
                    b = (a + 1) % 4
                    if link(c[a], c[b]): gr[a] = gr[b] = min(gr[a], gr[b])
            for g in {gr[a] for a in range(4) if ins[a]}:
                q = []
                for a in range(4):
                    b = (a + 1) % 4; ia, ib = ins[a] and gr[a] == g, ins[b] and gr[b] == g
                    if ia: q.append(pt(c[a]))
                    if ia and ib and link(c[a], c[b]): continue
                    if ia: q.append(pt((c[a], c[b])))
                    if ib: q.append(pt((c[b], c[a])))
                q = [v for n, v in enumerate(q) if v != q[n - 1]]
                if len(q) > 2: F.append(q[::-1])
    if len(P) > 3: mesh_in(K, P, F, 'snow', tris)
def endgrain(K, ring, cell, var=1.0, flip=False, spin=0):
    """Sawn or chopped end of a log: the picture shows its rings. ring = points round the edge."""
    n = len(ring); cx, cy = .25 + .5 * (cell % 2), .25; K.raw(ring, [list(range(n))[::-1] if flip else list(range(n))], 'nova', var, [(cx + math.cos(i / n * math.tau + spin) * .232, cy + math.sin(i / n * math.tau + spin) * .232) for i in range(n)], None, True)
def trunk(K, a, b, r0, r1=None, n=9, rows=None, mat='greywood', bend=.010, wob=.09, var=1.0, ends=(1, 1), seed=0, flare=0, tw=.5):
    """Driftwood: no bark, not quite round, not quite straight. ends: 0 = open, 1 = cut (rings show), 2 = worn round, 3 = broken off."""
    a, b = V(*a), V(*b); R = random.Random(seed * 7 + 3); r1 = r0 * .86 if r1 is None else r1; L = (b - a).length; t = (b - a) / L; u = t.orthogonal().normalized(); v = t.cross(u); rows = rows or max(2, round(L / .8)); w = [1 + R.uniform(-wob, wob) for _ in range(n)]; ph, sp = R.uniform(0, 6.28), R.uniform(-tw, tw); bd = (u * math.cos(ph) + v * math.sin(ph)) * bend * L; o = (R.random(), R.random()); var *= R.uniform(.88, 1.08)
    P, U = [], []; fu = fold([j / rows * L for j in range(rows + 1)], .5); S = [(j / rows, 1, 0) for j in range(rows + 1)]
    if ends[0] == 2: S = [(0, .30, -.62), (0, .74, -.38)] + S
    if ends[1] == 2: S = S + [(1, .74, .38), (1, .30, .62)]
    if ends[0] == 3: S = [(0, .55, -1.5)] + S
    if ends[1] == 3: S = S + [(1, .55, 1.5)]
    for j, (s, k, e) in enumerate(S):
        r = lerp(r0, r1, s) * (1 + flare * max(0, (s - .72) / .28) ** 2); c = a + (b - a) * s + bd * math.sin(PI * s) + t * e * r
        for i in range(n + 1): q = i / n * math.tau + sp * s; h = r * k * (w[i % n] + .035 * math.sin(j * 2.3 + (i % n) * 1.9)) * (1 if abs(e) < 1 else R.uniform(.3, 1.5)); P.append(c + (u * math.cos(q) + v * math.sin(q)) * h + (t * R.uniform(-.7, .7) * r if abs(e) > 1 else V(0, 0, 0))); U.append((fu[round(s * rows)] + abs(e) * r / 2 * (1 if fu[round(s * rows)] < .5 else -1), i / n * math.tau * (r0 + r1) / 4 + o[1]))
        if abs(e) > 1: P[-1] = P[-1 - n].copy()
    m = len(S); K.soft(K.raw, P, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m - 1) for i in range(n)], mat, var, U)
    for e, j, f in ((ends[0], 0, True), (ends[1], m - 1, False)):
        ring = [P[j * (n + 1) + i] for i in range(n)]
        if e == 1: endgrain(K, ring, R.randrange(2), var * R.uniform(.85, 1.05), f, R.random() * 6)
        elif e: K.raw(ring, [list(range(n))[::-1] if f else list(range(n))], mat, var * .8)
    return t, u, v
def shard(K, M, w, d, th, seed=0, n=8, crust=1.0, var=1.0, deep=1.0, rows=3, under=True):
    """Broken slab of ice, lying flat in M with its upper side at y = 0: white crust on top, blue-green and clear in the breaks. crust = 0: bare ice on top as well."""
    R = random.Random(seed); ph = R.random() * 6.28; A = [(i + R.uniform(-.36, .36)) / n * math.tau + ph for i in range(n)]; E = [(math.cos(a) * w / 2 * R.uniform(.76, 1.06), math.sin(a) * d / 2 * R.uniform(.76, 1.06)) for a in A]; P, C = [], []
    lv = [(-.0, .955, (1, 1, 1)), (-.12, 1.0, (.90, .97, .98)), (-.52, 1.0, (.74, .89, .92)), (-1.0, .95, (.62, .81, .86))] if rows > 2 else [(0, .98, (1, 1, 1)), (-1.0, .97, (.66, .85, .89))] if rows < 2 else [(0, .96, (1, 1, 1)), (-.16, 1.0, (.86, .95, .97)), (-1.0, .96, (.66, .85, .89))]
    for j, (y, k, c) in enumerate(lv):
        for i in range(n): q = k * R.uniform(.955, 1.03) if j > 1 else k; P.append(V(E[i][0] * q, y * th * (R.uniform(.86, 1.12) if j > 1 or rows < 2 else 1), E[i][1] * q)); g = R.uniform(.88, 1.1); C.append(tuple(min(1.1, lerp(1, x, deep) * g) for x in c))
    m = len(lv); F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i][::-1] for j in range(m - 1) for i in range(n)] + ([[(m - 1) * n + i for i in range(n)]] if under else [])
    F = [f[::-1] for f in F]; K.tone = C; K.raw(P, F, 'ice', var, None, M)
    top = [P[i] for i in range(n)]; g = .9 + .1 * crust; K.tone = [(g, g, 1)] * n; K.raw(top, [list(range(n))[::-1]], 'snow' if crust else 'ice', var * (.97 if crust else .9), None, M)
def chunk(K, M, size, seed=0, mat='rock', cuts=10, sub=2, rough=.10, var=1.0, tone=None, smooth=True, low=None):
    """Stone or lump: a ball cut off by flat planes, so that it has faces and worn edges. low = leave out what faces down more than this."""
    R = random.Random(seed); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); pl = []
    for _ in range(cuts): n = V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)).normalized(); pl.append((n, R.uniform(.58, .90)))
    A = np.array([tuple(v.co) for v in b.verts]); nz = noise3(A + seed * 1.37, 2.2, seed % 97)
    for v, q in zip(b.verts, nz):
        p = v.co * (1 + (q - .5) * 2 * rough)
        for n, d in pl:
            e = p.dot(n) - d
            if e > 0: p -= n * e * .93
        v.co = V(p.x * size[0], p.y * size[1], p.z * size[2])
    P = [v.co.copy() for v in b.verts]
    b.verts.index_update()
    if tone: K.tone = [tone(p) for p in P]
    R3 = M.to_3x3(); K.raw(P, [[v.index for v in f.verts] for f in b.faces if low is None or (R3 @ (f.verts[1].co - f.verts[0].co).cross(f.verts[2].co - f.verts[0].co)).normalized().y > low], mat, var, None, M, smooth); b.free()
def cut(K, M, size, seed=0, mat='ice', cuts=9, var=1.0, tone=None, keep=(.55, .92), low=None):
    """Lump with sharp flat breaks: a block from which slices are cut."""
    R = random.Random(seed); b = bmesh.new(); bmesh.ops.create_cube(b, size=2)
    for _ in range(cuts):
        n = V(R.gauss(0, 1), R.gauss(0, .8), R.gauss(0, 1)).normalized(); d = R.uniform(*keep) * (abs(n.x) + abs(n.y) + abs(n.z)) * .78; g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=n * d, plane_no=n, clear_outer=True); ed = [e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        if ed: bmesh.ops.edgenet_fill(b, edges=ed)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .35], offset=.035, segments=1, profile=.5, affect='EDGES'); b.verts.index_update()
    P = [V(v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]) for v in b.verts]
    if tone: K.tone = [tone(p) for p in P]
    K.raw(P, [[v.index for v in f.verts] for f in b.faces], mat, var, None, M, True); b.free()
def bar(K, a, b, w, h, mat='greywood', var=1.0, n=1, bev=.008, wob=0, roll=0, ends=None):
    """Squared beam or board from a to b, w wide and h high."""
    a, b = V(*a), V(*b); t = (b - a).normalized(); up = V(0, 1, 0) if abs(t.y) < .97 else V(0, 0, 1); x = up.cross(t).normalized(); y = t.cross(x); M = Matrix(((x.x, y.x, t.x, 0), (x.y, y.y, t.y, 0), (x.z, y.z, t.z, 0), (0, 0, 0, 1))); M.translation = (a + b) / 2; L = (b - a).length; M = M @ Matrix.Rotation(roll, 4, 'Z')
    K.bx(w, h, L, mat, M, bev, var, 2, n, wob, .06, ends)
def staves(K, M, L, R, r, n=14, rows=3, mat='oak', var=.85, hoops=(-.44, -.30, .30, .44), hole=None, open_top=False, inside=True):
    """Upright barrel of single staves. hole(i, j) = leave this piece of stave out; open_top = one can look in."""
    rad = lambda y: r + (R - r) * math.cos(PI * y / L) ** .9 if abs(y) < L / 2 - 1e-6 else r; ys = [lerp(-L / 2, L / 2, j / rows) for j in range(rows + 1)]
    for i in range(n):
        a0, a1 = (i + .02) / n * math.tau, (i + .98) / n * math.tau; o = K.r.random() * 4; g = [j for j in range(rows) if not (hole and hole(i, j))]; k = var * K.r.uniform(.76, 1.14)
        K.raw([(math.cos(a) * rad(y), y, -math.sin(a) * rad(y)) for y in ys for a in (a0, a1)], [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in g], mat, k, [(y / 2 + o, q * .055 + i * .055) for y in ys for q in (0, 1)], M)
        if inside: K.raw([(math.cos(a) * (rad(y) - .022), y, -math.sin(a) * (rad(y) - .022)) for y in ys for a in (a0 - .01, a1 + .01)], [[2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j] for j in g], mat, k * .42, [(y / 2 + o, q * .055 + i * .055) for y in ys for q in (0, 1)], M)
    K.lathe([(r - .022, L / 2), (r, L / 2)][::-1], n, mat, M, var * .9); K.lathe([(r - .022, -L / 2), (r, -L / 2)], n, mat, M, var * .7)
    for y in hoops: w = .034; y *= L; q0, q1 = rad(y - w / 2), rad(y + w / 2); K.lathe([(q0 + .004, y - w / 2), (q1 + .004, y + w / 2)], n, 'iron', M, .9)
    return rad
def fin(K, name, tint=None, **k):
    """Bake, then make the shade in snow and ice blue instead of brown."""
    home_kit.CACHE = None; k.setdefault('floor', .30); k.setdefault('power', 1.0); o = done(K, name, **k); OUT.pop(); me = o.data; n = len(me.loops); c = np.empty(n * 4, np.float32); a = me.color_attributes['Col'].data; a.foreach_get('color', c); c = c.reshape(-1, 4); m = np.repeat(np.array(K.mats)[np.array(K.m)], [len(f) for f in K.f])
    for q, cold, p in (('snow', (.50, .70, 1.02), 1.5), ('ice', (.60, .79, .88), 1.0)):
        i = m == q
        if not i.any(): continue
        g = np.clip(c[i, :3] / np.array([1, 1, 1]), 0, 1); s = np.clip(g[:, 0:1] / .86, 0, 1); f = np.array(cold) + (1 - np.array(cold)) * s ** p; warm = np.stack([np.ones(len(s)), .94 + .06 * s[:, 0], .87 + .13 * s[:, 0]], 1); c[i, :3] = np.clip(g / warm * f * (1.06 if q == 'snow' else 1), 0, 1)
    if tint: li = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', li); c[:, :3] *= tint(np.array([tuple(v) for v in K.v], np.float32)[li], m)
    a.foreach_set('color', np.clip(c, 0, 1).reshape(-1)); OUT.append(o)
    if CACHE[0]: bpy.data.libraries.write(f'{CACHE[0]}/{name}.blend', {o})
    return o
def n1(x, y=0.0, z=0.0, f=1.0, seed=0): return float(noise3(np.array([[x, y, z]]), f, seed)[0])

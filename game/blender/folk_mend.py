"""Mends what the cloth simulation and the photographs left wrong on a person. It works in the files of the game itself: the same mesh, bones and texture places stay, only numbers and pixels change.
Usage: python folk_mend.py <name> <assets> [again]      after folk_photo.py; wright first, and guide before scholar, because they lend skin and linen to others.
A model is mended once. After new photographs on a mended model: "again" does the pictures only. Needs: pip install numpy scipy opencv-python-headless
- Belt, apron, skirt and coat tails were bound to the hands that hang beside them, so they flew up with a lifted arm. Now they follow the trunk and the legs.
- The skirts were draped over the hands. The sides fall straight again and the arms hang a little wider, so the real hands lie on the outside of the cloth.
- When a woman sat down her knees came through the apron. Her stockings now end at the calf.
- The photographs show people with hanging arms, so hands, cuffs and sleeves were painted on the clothes behind them. Cloth from beside the spot takes their place, in every colour of clothes.
- What no camera saw was a guess: palms, finger tips and the inside of sleeves and cuffs were dark. Skin and cloth now run on from the parts that were seen."""
import sys, json, glob, struct, numpy as np, cv2
from scipy.sparse import coo_matrix, diags; from scipy.sparse.csgraph import connected_components, dijkstra; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, maximum_filter, gaussian_filter, map_coordinates, distance_transform_edt, binary_fill_holes
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
ARMS = ['armL', 'armR', 'foreL', 'foreR', 'handL', 'handR']

class Glb:
    """A quantized .glb whose numbers can be changed in place."""
    T = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def __init__(s, f):
        s.f, d, o = f, open(f, 'rb').read(), 12
        while o < len(d):
            n, t = struct.unpack('<II', d[o:o + 8]); c = d[o + 8:o + 8 + n]; o += 8 + n
            if t == 0x4E4F534A: s.j = json.loads(c)
            else: s.b = bytearray(c)
    def raw(s, i): a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; t, n = np.dtype(s.T[a['componentType']]), s.N[a['type']]; return np.ndarray((a['count'], n), t, s.b, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or t.itemsize * n, t.itemsize))
    def get(s, i): r = s.raw(i); return r / np.iinfo(r.dtype).max if s.j['accessors'][i].get('normalized') else r.astype(float)
    def put(s, i, v):
        r = s.raw(i); a = s.j['accessors'][i]; r[:] = np.round(np.clip(v, -1, 1) * np.iinfo(r.dtype).max) if a.get('normalized') else v
        if 'min' in a: a['min'], a['max'] = [[(float if r.dtype.kind == 'f' else int)(q) for q in f(0)] for f in (r.min, r.max)]
    def save(s):
        j = json.dumps(s.j, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); b = bytes(s.b) + b'\0' * (-len(s.b) % 4); open(s.f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x4E4942) + b)

class Body:
    """The person in metres (y up, z forward), standing as modelled. parts = one per material: X points, N normals, W weight per bone, uv, I triangles, k = points that are the same place, c = loose piece."""
    def __init__(s, g):
        s.g, j = g, g.j; nd = j['nodes']; sk = j['skins'][0]; s.bones = [nd[i]['name'] for i in sk['joints']]; s.node = {q['name']: q for q in nd}; s.up = {nd[c]['name']: q['name'] for q in nd for c in q.get('children', [])}; s.ibm = sk['inverseBindMatrices']; s.R = {b: s.rest(b) for b in s.bones}
        m = g.get(s.ibm)[0].reshape(4, 4).T; s.s, s.t = m[0, 0], m[:3, 3] + s.R[s.bones[0]]; s.parts = []
        for p in j['meshes'][0]['primitives']:
            a = p['attributes']; J, w = g.raw(a['JOINTS_0']).astype(int), g.get(a['WEIGHTS_0']); W = np.zeros((len(J), len(s.bones))); np.add.at(W, (np.arange(len(J))[:, None], J), w); I = g.raw(p['indices']).astype(int).reshape(-1, 3); P = g.raw(a['POSITION'])
            k = np.unique(P, axis=0, return_inverse=True)[1].ravel(); s.parts.append(dict(a=a, mat=j['materials'][p['material']]['name'].split('.')[0], X=g.get(a['POSITION']) * s.s + s.t, N=g.get(a['NORMAL']), W=W / W.sum(1, keepdims=True), uv=g.get(a['TEXCOORD_0']), I=I, k=k, c=pieces(k[I], k.max() + 1)[k]))
    def rest(s, b): return np.array(s.node[b].get('translation', [0, 0, 0]), float) + (s.rest(s.up[b]) if s.up.get(b) in s.bones else 0)
    def bone(s, *n): return [s.bones.index(q) for q in n]
    def store(s):
        for p in s.parts:
            o = np.argsort(-p['W'], 1)[:, :4]; w = np.take_along_axis(p['W'], o, 1); w /= w.sum(1, keepdims=True); q = np.floor(w * 255); r = (255 - q.sum(1)).astype(int); q += np.argsort(np.argsort(-(w * 255 - q), 1), 1) < r[:, None]; a = p['a']  # rounded so that the four together are exactly one
            s.g.raw(a['JOINTS_0'])[:] = np.where(q > 0, o, 0); s.g.raw(a['WEIGHTS_0'])[:] = q; s.g.put(a['POSITION'], (p['X'] - s.t) / s.s); s.g.put(a['NORMAL'], p['N'])
        M = np.tile(np.eye(4), (len(s.bones), 1, 1)); M[:, :3, :3] *= s.s; M[:, :3, 3] = [s.t - s.R[b] for b in s.bones]; s.g.raw(s.ibm)[:] = M.transpose(0, 2, 1).reshape(-1, 16)
        for b in s.bones: s.node[b]['translation'] = [round(float(q), 7) for q in s.R[b] - (s.R[s.up[b]] if s.up.get(b) in s.bones else 0)]

def arm(B, p, q): return p['W'][q][:, B.bone(*ARMS)].sum(1)  # how much points q hang on the arms
def coat_of(B):
    """Part and loose piece of the coat, sleeves and all."""
    return next((i, c) for i, p in enumerate(B.parts) if p['mat'] in ('folk', 'coat') for c in np.unique(p['c']) if (p['c'] == c).sum() > 1500 and np.mean(arm(B, p, p['c'] == c) > .9) > .15)
def cuff_of(B, p, g):
    """The cuff on her left (g = 1) or right (-1) arm, if there is one."""
    return next((c for c in np.unique(p['c']) if (p['c'] == c).sum() > 100 and arm(B, p, p['c'] == c).mean() > .9 and p['X'][p['c'] == c, 0].mean() * g > 0), None)
def cloak_of(B):
    """Part and loose piece of a cloak: wide, from the shoulders to the hips, and nowhere bound to the arms."""
    for i, p in enumerate(B.parts):
        for c in np.unique(p['c']) if p['mat'] == 'folk' else []:
            q = p['c'] == c; X = p['X'][q]
            if q.sum() > 500 and np.ptp(X[:, 0]) > .5 and X[:, 1].max() > B.R['armL'][1] and X[:, 1].min() < B.R['spine'][1] and arm(B, p, q).max() < .1: return i, c
def along(B, X, S, g, b, up):
    """Points in the frame of an arm: y from the wrist (at height up) towards bone b, z towards the body."""
    h = B.R['hand' + S]; y = B.R[b + S] - h; y = y / np.linalg.norm(y); z = np.array([-g, 0, 0]) + y * g * y[0]; z /= np.linalg.norm(z); return (X - h) @ np.stack([np.cross(y, z), y, z], 1) + [0, up, 0]
def edges(F): e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return np.unique(e[e[:, 0] != e[:, 1]], axis=0)
def pieces(F, n): e = edges(F); return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
def spread(F, n, v, known):
    """Values that are not known run smoothly over the cloth from the known ones."""
    e = edges(F); A = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); L = diags(np.asarray(A.sum(1)).ravel() + 1e-6) - A; u = ~known; v = v.copy(); v[u] = spsolve(L[u][:, u].tocsc(), A[u][:, known] @ v[known]).reshape(u.sum(), -1); return v

# ---------- clothes let go of the arms ----------
def trunk(p, B, c):
    """Of a coat: which points belong to the trunk, not to a sleeve. Below the armpit the three hang loose from each other."""
    k, F = p['k'], p['k'][p['I']]; n = k.max() + 1; Y = np.zeros((n, 3)); Y[k] = p['X']; mine = np.zeros(n, bool); mine[k[p['c'] == c]] = True; top = B.R['armL'][1]
    for y in np.arange(top, top - .35, -.005):
        q = pieces(F[(Y[F, 1] < y).all(1)], n); i = mine & (Y[:, 1] < y); z = np.bincount(q[i], minlength=n); x = np.bincount(q[i], Y[i, 0], n) / np.maximum(z, 1); mid = np.bincount(q[i & (np.abs(Y[:, 0]) < .04)]).argmax(); big = (z > mine.sum() * .05) & (np.arange(n) != mid)
        if (big & (x > .13)).any() and (big & (x < -.13)).any(): return i & (q == mid), y
    raise SystemExit('no trunk found')
def let_go(B):
    ai = B.bone(*ARMS); low = B.bone(*ARMS[2:]); top = B.R['armL'][1]; n_ = 0
    for p in B.parts:
        if p['mat'] in ('skin', 'eye', 'strand'): continue
        k, F = p['k'], p['k'][p['I']]; n = k.max() + 1; W = np.zeros((n, len(B.bones))); W[k] = p['W']; X = np.zeros((n, 3)); X[k] = p['X']; cc = np.zeros(n, int); cc[k] = p['c']; free = np.zeros(n)  # how far a point has to let go, 0..1
        for c in np.unique(cc):
            i = cc == c; a = W[i][:, ai].sum(1)
            if a.max() < .02 or a.mean() > .9 or X[i, 1].min() > top - .12: continue  # nothing wrong, a cuff, or a collar that lies on the shoulders
            t, y = trunk(p, B, c) if i.sum() > 400 and np.mean(a > .9) > .15 else (i, top - .10); free[t] = ss(y - .02, y - .12, X[t, 1])
        w = W.copy(); w[:, ai] *= 1 - free[:, None]; w[:, low] *= (free == 0)[:, None]; r = w.sum(1); known = r > .97; known[free == 0] = True; n_ += (~known).sum(); w /= np.maximum(r, 1e-9)[:, None]
        if known.all(): continue
        w = spread(F, n, w, known); w = np.maximum(w, 0); w /= w.sum(1, keepdims=True); p['W'] = w[k]
    return n_

def follow(B, top=1.06, low=.93):
    """Coat tail and apron move with the breeches underneath: they get the bone weights of the nearest breeches, so a knee no longer comes through when he walks."""
    p0 = B.parts[0]; th = B.bone('thighL', 'thighR'); b = max((c for c in np.unique(p0['c']) if .4 < p0['W'][p0['c'] == c][:, th].sum(1).mean() < .75), key=lambda c: (p0['c'] == c).sum()); q = p0['c'] == b; T = cKDTree(p0['X'][q]); W0 = p0['W'][q]; n = 0; i, c = coat_of(B); p = B.parts[i]; t, _ = trunk(p, B, c); jobs = [(p, (p['c'] == c) & t[p['k']])]
    for c in np.unique(p0['c']):  # an apron: hangs in front, from the chest to the knees
        m = p0['c'] == c; X = p0['X'][m]
        if c != b and m.sum() > 200 and X[:, 1].min() < .7 and X[:, 1].max() > 1.2 and X[:, 2].min() > -.12: jobs.append((p0, m))
    for p, m in jobs:
        m = np.nonzero(m & (p['X'][:, 1] < top))[0]; d, j = T.query(p['X'][m], k=12); w = 1 / (d + .01) ** 2; w /= w.sum(1, keepdims=True); f = ss(top, low, p['X'][m, 1])[:, None]; p['W'][m] = p['W'][m] * (1 - f) + (W0[j] * w[..., None]).sum(1) * f; n += len(m)
    return n

def dense(X, N, F, n=5):
    """Many points on the triangles F, with their normals."""
    g = [(a / n, b / n) for a in range(n + 1) for b in range(n + 1 - a)]; f = lambda Q: np.concatenate([Q[F[:, 0]] * (1 - a - b) + Q[F[:, 1]] * a + Q[F[:, 2]] * b for a, b in g]); return f(X), f(N)

def tuck(B, deep=.025):
    """The breeches that lie hidden under the coat tail go a little inwards, so they do not come through when he kneels or sits. Fades out above the hem."""
    p0 = B.parts[0]; th = B.bone('thighL', 'thighR'); b = max((c for c in np.unique(p0['c']) if .4 < p0['W'][p0['c'] == c][:, th].sum(1).mean() < .75), key=lambda c: (p0['c'] == c).sum()); i, c = coat_of(B); p = B.parts[i]; t, _ = trunk(p, B, c); k = (p['c'] == c) & t[p['k']] & (p['X'][:, 1] < 1.04)
    c0, n0 = dense(p['X'], p['N'], p['I'][k[p['I']].all(1)]); q = np.nonzero(p0['c'] == b)[0]; X = p0['X'][q]; d, j = cKDTree(c0).query(X); n = n0[j] / np.linalg.norm(n0[j], axis=1, keepdims=True); h = ((X - c0[j]) * n).sum(1)
    way = lambda P: ((np.degrees(np.arctan2(P[:, 0], P[:, 2] - np.median(c0[:, 2]))) + 180) // 12).astype(int) % 30; a = way(c0); hem = np.array([c0[a == s, 1].min() if (a == s).any() else .9 for s in range(30)])[way(X)]
    w = ss(.0, .045, X[:, 1] - hem) * ss(.09, .06, d) * ss(.006, .0, h); p0['X'][q] = X - n * (deep * w)[:, None]; return int((w > .5).sum())

# ---------- skirts ----------
def turn(a): c, d = np.cos(a), np.sin(a); return np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]])
def wider(B, deg):
    """Lets the arms hang wider. deg = how much upper arm, lower arm and hand turn outwards, seen from the front."""
    M = {}; R = {b: q.copy() for b, q in B.R.items()}
    for S, k in (('L', 1), ('R', -1)):
        p = R['arm' + S]
        for b, a, nxt in zip(('arm' + S, 'fore' + S, 'hand' + S), deg, ('fore' + S, 'hand' + S, None)):
            r = turn(np.radians(a) * k); M[b] = (r, p - r @ B.R[b])
            if nxt: p = r @ B.R[nxt] + M[b][1]; R[nxt] = p
    for p in B.parts:
        X, N = np.zeros_like(p['X']), np.zeros_like(p['N'])
        for i, b in enumerate(B.bones): r, t = M.get(b, (np.eye(3), 0)); w = p['W'][:, i:i + 1]; X += w * (p['X'] @ r.T + t); N += w * (p['N'] @ r.T)
        p['X'], p['N'] = X, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    B.R = R
def skirts(p):
    """Loose pieces that are the skirt, and the apron on it."""
    o = []
    for c in np.argsort(-np.bincount(p['c']))[:12]:
        y = p['X'][p['c'] == c, 1]
        if y.max() > .9 and y.min() < .4 and len(y) > 200: o.append(c)
    return o
def ring(X, F, zc, n=360, h=100):
    """How wide the cloth is at every angle (0 = front, + = her left) and height (cm)."""
    a, y, r = np.degrees(np.arctan2(X[:, 0], X[:, 2] - zc)), X[:, 1] * 100, np.hypot(X[:, 0], X[:, 2] - zc); Z = np.zeros((h, n)); g = np.linspace(0, 1, 14); u, v = [q.ravel() for q in np.meshgrid(g, g)]; o = u + v <= 1; b = np.stack([1 - u[o] - v[o], u[o], v[o]]); A = a[F]; A = A - np.round((A - A[:, :1]) / 360) * 360
    np.maximum.at(Z, (np.clip(y[F] @ b, 0, h - 1).astype(int).ravel(), (A @ b).astype(int).ravel() % n), (r[F] @ b).ravel()); return Z
def blow(p, i, zc, f): X = p['X'][i]; p['X'][i] = np.stack([X[:, 0] * f, X[:, 1], zc + (X[:, 2] - zc) * f], 1)  # further from the middle, f times
def fall(p, zc, top=.935, low=.42):
    """Skirt and apron go straight down from the waist at the sides, where they hung over the hands. Folds stay, only softer."""
    sk, ap = sorted(skirts(p), key=lambda c: p['X'][p['c'] == c, 1].min()); tri = lambda c: p['I'][p['c'][p['I'][:, 0]] == c]; Z = ring(p['X'], tri(sk), zc); line = lambda y: gaussian_filter1d(Z[int(y * 100) - 1:int(y * 100) + 2].mean(0), 7, mode='wrap'); A, C = line(top), line(low); done = []
    for c in (sk, ap):
        i = np.unique(tri(c)); X = p['X'][i]; a = np.degrees(np.arctan2(X[:, 0], X[:, 2] - zc)); r = np.hypot(X[:, 0], X[:, 2] - zc); at = lambda v: np.interp(a % 360, np.arange(361), np.append(v, v[0])); t = np.clip((top - X[:, 1]) / (top - low), 0, 1) ** .92; want = at(A) * (1 - t) + at(C) * t; d = r - want; D = .012 + .05 * ss(.35, .9, t); side = ss(26, 44, np.abs(a)) * ss(128, 108, np.abs(a)) * (X[:, 1] < top) * (X[:, 1] > low); new = np.where(d > 0, want + D * (1 - np.exp(-np.maximum(d, 0) / D)), r); new = r + side * (new - r)
        if c == ap: K = gaussian_filter(maximum_filter(ring(p['X'], tri(sk), zc), (4, 7), mode=('nearest', 'wrap')), (1.5, 3), mode=('nearest', 'wrap')); under = map_coordinates(K, [X[:, 1] * 100 - .5, a % 360 - .5], order=1, mode='grid-wrap'); new = np.where(side > 0, np.minimum(np.maximum(new, under + .006 * ss(0, .3, side)), np.maximum(r, new)), new)  # the apron stays outside the skirt
        blow(p, i, zc, new / r); done.append(i)
    a, b = ring(p['X'], tri(sk), zc), ring(p['X'], tri(ap), zc); d = gaussian_filter(maximum_filter(np.where((a > 0) & (b > 0), np.maximum(a + .004 - b, 0), 0), (5, 9), mode=('nearest', 'wrap')), (1.2, 2.5), mode=('nearest', 'wrap')); X = p['X'][i]; r = np.hypot(X[:, 0], X[:, 2] - zc); f = 1 + map_coordinates(d, [X[:, 1] * 100 - .5, np.degrees(np.arctan2(X[:, 0], X[:, 2] - zc)) % 360 - .5], order=1, mode='grid-wrap') / r; blow(p, i, zc, f)  # a fold of the skirt came through the apron
    return np.concatenate(done)
def renormal(p, i):
    """New smooth normals for points i."""
    n = p['k'].max() + 1; V = p['X'][p['I']]; f = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); N = np.zeros((n, 3)); K = p['k'][p['I']]
    for j in range(3): e, g = V[:, (j + 1) % 3] - V[:, j], V[:, (j + 2) % 3] - V[:, j]; w = np.arccos(np.clip((e * g).sum(1) / np.maximum(np.linalg.norm(e, axis=1) * np.linalg.norm(g, axis=1), 1e-12), -1, 1)); np.add.at(N, K[:, j], f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12) * w[:, None])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); p['N'][i] = N[p['k'][i]]
def unfold(p, i):
    """Little folds that turned inside out show as a dark triangle: their points go to the mean of their neighbours until they face outwards again."""
    k, F = p['k'], p['k'][p['I']]; n = k.max() + 1; X = np.zeros((n, 3)); X[k] = p['X']; mine = np.zeros(n, bool); mine[k[i]] = True; T = F[mine[F].all(1)]; e = edges(T); a = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); N = np.zeros((n, 3)); N[k] = p['N']; c = 0
    for _ in range(40):
        V = X[T]; f = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); l = np.linalg.norm(f, axis=1); bad = ((f * N[T].mean(1)).sum(1) < 0) & (l > 2e-5)
        if not bad.any(): break
        c = max(c, bad.sum()); q = np.unique(T[bad]); X[q] = .5 * X[q] + .5 * (a[q] @ X) / np.maximum(np.asarray(a[q].sum(1)), 1)
    p['X'][i] = X[k[i]]; renormal(p, i); print('  triangles that were inside out:', c, 'left:', int(bad.sum()))
def off_cuffs(B, gap):
    """The front edge of a cloak that hangs over the arms stays clear of the cuffs, also when the arms move a little."""
    i, c = cloak_of(B); p = B.parts[i]; k = np.nonzero(p['c'] == c)[0]
    for S_, g in (('L', 1), ('R', -1)):
        h, y = B.R['hand' + S_], B.R['fore' + S_] - B.R['hand' + S_]; y = y / np.linalg.norm(y); a = p['X'][p['c'] == cuff_of(B, p, g)] - h; t = a @ y; R = np.linalg.norm(a - t[:, None] * y, axis=1).max(); lo, hi = t.min(), t.max()
        X = p['X'][k]; u = (X - h) @ y; d = X - h - u[:, None] * y; r = np.linalg.norm(d, axis=1); w = R + gap * ss(lo - .14, lo - .02, u) * ss(hi + .16, hi + .03, u); q = (r < w) & (X[:, 0] * g > 0) & (u > lo - .14) & (u < hi + .16); X[q] += d[q] * (w / np.maximum(r, 1e-3) - 1)[q, None]; p['X'][k] = X
    renormal(p, k)
def stockings(p, B, top=.24):
    """Nobody sees the legs under a skirt, but when she sits the knees came through the apron. The stockings end at the calf."""
    for c in np.unique(p['c']):
        q = np.nonzero(p['c'] == c)[0]; y = p['X'][q, 1]
        if len(q) > 150 and y.min() < .1 and .4 < y.max() < .6: k = q[y > top]; p['X'][k, 1] = top + (p['X'][k, 1] - top) * .02; p['W'][k] = np.eye(len(B.bones))[B.bone('shinL' if p['X'][q, 0].mean() > 0 else 'shinR')[0]]
WOMEN = ('woman1', 'woman2'); ZC = -.10; ARMS_OUT = (6.5, 4, 8)  # middle of the skirt from front to back; degrees for upper arm, lower arm and hand

# ---------- pictures ----------
S = 1536; gb = lambda a, r: cv2.GaussianBlur(a.astype(np.float32), (0, 0), r); lum = lambda c: c @ np.array([.3, .59, .11], np.float32); lab = lambda c: cv2.cvtColor(np.clip(c, 0, 1).astype(np.float32), cv2.COLOR_RGB2Lab)
class Atlas:
    """What every pixel of the pictures shows: part, triangle, place on the body, direction."""
    def __init__(s, B):
        U = np.concatenate([p['uv'][p['I']] for p in B.parts if p['mat'] != 'strand']) * S; T = np.full((S, S), -1, np.int32); fx = lambda t: np.round((t - .5) * 256).astype(np.int32)
        for k, t in enumerate(U): cv2.polylines(T, [fx(t)], True, k, 2, cv2.LINE_8, 8)
        for k, t in enumerate(U): cv2.fillConvexPoly(T, fx(t), k, cv2.LINE_8, 8)
        n_ = 0; many = np.zeros((S, S), np.uint8); tag = []
        for p in B.parts:
            if p['mat'] != 'strand': tag.append(p['c'][p['I'][:, 0]] + n_); n_ += p['c'].max() + 1
        tag = np.concatenate(tag)
        for c in np.unique(tag): m = np.zeros((S, S), np.uint8); [cv2.fillConvexPoly(m, fx(t), 1, cv2.LINE_8, 8) for t in U[tag == c]]; many += m
        s.shared = many > 1
        s.on = T >= 0; s.t = q = T[s.on]; y, x = np.nonzero(s.on); a, b, c = U[q, 0], U[q, 1], U[q, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(np.abs(d) < 1e-9, 1e-9, d); x, y = x + .5, y + .5
        v = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (y - a[:, 1])) / d; w = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; k = np.clip(np.stack([1 - v - w, v, w], 1), 0, 1); s.b = k / k.sum(1, keepdims=True)
        P = [p for p in B.parts if p['mat'] != 'strand']; n = np.cumsum([0] + [len(p['X']) for p in P]); s.v = np.concatenate([p['I'] + n[i] for i, p in enumerate(P)])[q]; s.part = np.searchsorted(n, s.v[:, 0], 'right') - 1; s.c = np.concatenate([p['c'] for p in P])[s.v[:, 0]]; s.X, s.N = s.of([p['X'] for p in P]), s.of([p['N'] for p in P])
    def of(s, vals): v = np.concatenate(vals)[s.v]; return (v * s.b.reshape(s.b.shape + (1,) * (v.ndim - 2))).sum(1)
    def full(s, v, z=0): q = np.full((S, S) + np.shape(v)[1:], z, np.float32); q[s.on] = v; return q

W_, H_ = 2000, 900  # cloth rolled out: columns = angle around it, rows = height (the top is 1 m)
wrap = lambda a, n: np.concatenate([a[:, -n:], a, a[:, :n]], 1)
look = lambda im, M: cv2.remap(im, M[..., 0] * im.shape[1] - .5, M[..., 1] * im.shape[0] - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)
def grown(m, r): return cv2.dilate(wrap(m.astype(np.uint8), 60), ell(r))[:, 60:-60] > 0
def closed(m, r): return cv2.morphologyEx(np.pad(wrap(m.astype(np.uint8), 60), ((60, 60), (0, 0))), cv2.MORPH_CLOSE, ell(r))[60:-60, 60:-60] > 0
def around(a, r): return gb(wrap(a, 100), r)[:, 100:-100]
def fit(U, m, D, seen):
    """Donor cloth D, with its light and colour bent towards what lies around the hole m in U."""
    n = 260; small = lambda q: cv2.resize(wrap(q.astype(np.float32), n), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); s4 = small(seen); u, d, m4 = small(U * seen[..., None]), small(D * seen[..., None]), small(m); bad = m4 > .02; k = ((cv2.dilate(bad.astype(np.uint8), np.ones((15, 15))) > 0) & ~bad & (s4 > .5)).astype(np.float32); d = (gb(u, 1.3) - gb(d, 1.3)) / np.maximum(gb(s4, 1.3), 1e-3)[..., None]; o = np.zeros_like(u)
    for r in (50, 25, 12, 6, 3): w = gb(k, r); q = ss(.02, .3, w)[..., None]; o = np.where((w > 1e-6)[..., None], o * (1 - q) + gb(d * k[..., None], r) / np.maximum(w, 1e-6)[..., None] * q, o)
    return np.clip(D + cv2.resize(o, (U.shape[1] + 2 * n, U.shape[0]), interpolation=cv2.INTER_LINEAR)[:, n:-n], 0, 1)
class Flat:
    """A piece of clothing rolled out, as seen from outside. f = its triangles in part i, Q = the points in a frame of its own: y along it, z towards the middle column."""
    C, R = np.meshgrid(np.arange(W_, dtype=np.float32), np.arange(H_, dtype=np.float32)); ang = (C + .5 - W_ / 2) / W_ * 360
    def __init__(s, B, A, i, f, Q):
        s.A = A; p = B.parts[i]; F = p['I'][f]; a = (np.arctan2(Q[:, 0], Q[:, 2]) / (2 * np.pi) + .5) * W_; y = (1 - Q[:, 1]) * H_; r = np.hypot(Q[:, 0], Q[:, 2]); Z = np.full((H_, W_), -1., np.float32); s.M = np.full((H_, W_, 2), -1, np.float32)
        for t in F:
            q = np.stack([a[t], y[t]], 1); q[:, 0] -= np.round((q[:, 0] - q[0, 0]) / W_) * W_; lo, hi = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int) + 1
            if (hi - lo).max() > 900: continue
            g, h = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(max(lo[1], 0), min(hi[1], H_)) + .5); a_, b_, c_ = q; D = (b_[0] - a_[0]) * (c_[1] - a_[1]) - (c_[0] - a_[0]) * (b_[1] - a_[1])
            if not g.size or abs(D) < 1e-9: continue
            v = ((g - a_[0]) * (c_[1] - a_[1]) - (c_[0] - a_[0]) * (h - a_[1])) / D; w = ((b_[0] - a_[0]) * (h - a_[1]) - (g - a_[0]) * (b_[1] - a_[1])) / D; k = (v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6); b = np.stack([1 - v[k] - w[k], v[k], w[k]], 1); z = b @ r[t]; e = h[k].astype(int), g[k].astype(int) % W_; o = z > Z[e]; e = e[0][o], e[1][o]; Z[e] = z[o]; s.M[e] = b[o] @ p['uv'][t]
        P = [q for q in B.parts if q['mat'] != 'strand']; n = np.cumsum([0] + [len(q['I']) for q in P]); j = next(k for k, q in enumerate(P) if q is p); mine = np.zeros(n[-1], bool); mine[n[j]:n[j + 1]] = f; s.px = np.nonzero(mine[A.t])[0]; m = np.cumsum([0] + [len(q['X']) for q in P])[j]; q = (Q[A.v[s.px] - m] * A.b[s.px][..., None]).sum(1); s.seen = Z > 0; s.near = distance_transform_edt(cv2.erode(s.seen.astype(np.uint8), ell(7)) == 0, return_distances=False, return_indices=True); s.u = ((np.arctan2(q[:, 0], q[:, 2]) / (2 * np.pi) + .5) * W_ - .5).astype(np.float32), ((1 - q[:, 1]) * H_ - .5).astype(np.float32)
    def at(s, q, k=slice(None)): x, y = s.u[0][k], s.u[1][k]; return np.concatenate([cv2.remap(q.astype(np.float32), x[i:i + 30000].reshape(-1, 1), y[i:i + 30000].reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, *q.shape[2:]) for i in range(0, max(1, len(x)), 30000)])
    def see(s, im): return look(im, s.M)[s.near[0], s.near[1]]  # the cloth runs on past its edges
    def job(s, m, donor, dark=None, own_only=False):
        """[pixels of the atlas, weight, function that makes their colour from any picture of this person]"""
        w = s.at(m); w = np.where(s.A.shared[s.A.on][s.px], 0, w) if own_only else w; k = np.nonzero(w > .004)[0]; m = m.astype(np.float32)
        return s.px[k], w[k], lambda im: s.at(gb(fit(look(im, s.M), m, donor(s.see(im)), s.seen) * (1 if dark is None else dark[..., None]), .6), k)
    def from_(s, U, col, row=0): return cv2.remap(U, (col % W_).astype(np.float32), s.R + np.float32(row), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def beside(s, a, b):
        """Cloth for the hole between columns a and b, mirrored from both sides of it. Is the hole wider than what is left, then the mirror goes to and fro."""
        l = max(W_ - (b - a), 8); d = (s.C - a) % W_; k = ss(-.06, .06, d / (b - a) - .5)[..., None]; go = lambda u: l - np.abs(l - u % (2 * l)); return lambda U: s.from_(U, a - go(d)) * (1 - k) + s.from_(U, b + go((b - a) - d)) * k
    def copies(s, a, n):
        """The n columns from a on, again and again next to each other. Folds do not turn into butterflies here, as in a mirror. A second row, half a piece further, hides the joints."""
        u = (s.C - a) % n; t = u / n; w = (ss(0, .18, t) * ss(1, .82, t))[..., None]; return lambda U: s.from_(U, a + u) * w + s.from_(U, a + (u + n / 2) % n) * (1 - w)

def dress(B, A, im, zc):
    """Finds the hands, cuffs and sleeves of the photographs on skirt and apron, and gives jobs to mend them."""
    p = B.parts[0]; sk, ap = sorted(skirts(p), key=lambda c: p['X'][p['c'] == c, 1].min()); Q = p['X'] - [0, 0, zc]; pc = p['c'][p['I'][:, 0]]; s, t = Flat(B, A, 0, pc == sk, Q), Flat(B, A, 0, pc == ap, Q); ang, R = s.ang, s.R; jobs = []
    U = look(im, s.M); L = lab(U); q = L[s.seen & (np.abs(ang) > 125) & (R > 90) & (R < 780)]; T = np.c_[np.ones(len(q)), q[:, 0]]; f = [np.linalg.lstsq(T, q[:, i], rcond=None)[0] for i in (1, 2)]; far = np.hypot(*[(L[..., i] - f[i - 1][0] - f[i - 1][1] * L[..., 0]) / max(1.2, 1.4826 * np.median(np.abs(q[:, i] - T @ f[i - 1]))) for i in (1, 2)]); hi = np.percentile(q[:, 0], 99.7) + 4
    hem = grown(s.seen & (R > 800) & ((L[..., 0] > hi) | (L[..., 0] < np.percentile(q[:, 0], .3) * .6)), 6) & s.seen; jobs.append(s.job(np.where(hem, 1, gb(hem, 3)), lambda U: s.from_(U, s.C, -48)))
    l = gb(L[..., 0], 9); odd = s.seen & ((far > 5) | (L[..., 0] > hi) | (l < np.percentile(l[s.seen & (np.abs(ang) > 125)], 3) * .75))  # not the colour of this cloth, or a black hole
    c = np.where(t.seen.any(1))[0]; e0, e1 = [np.interp(np.arange(H_), c, [f(np.nonzero(t.seen[r])[0]) for r in c])[:, None] for f in (np.min, np.max)]; beside = ((s.C > e0 - 100) & (s.C < e0 + 8) | (s.C < e1 + 100) & (s.C > e1 - 8)) & s.seen  # torn folds right beside the apron
    m = grown(closed(odd & (np.abs(ang) < 110) & (R < 760) | t.seen, 16) & (np.abs(ang) < 112), 13) | beside; x = np.abs(ang[0])[(m & (R > 70) & (R < 300)).any(0)].max() + 1; e = lambda k: W_ / 2 + k * x / 360 * W_; d = cv2.distanceTransform(t.seen.astype(np.uint8), cv2.DIST_L2, 5)
    jobs.append(s.job(np.clip(gb(m, 7) * 1.25, 0, 1) * s.seen, s.beside(e(-1), e(1)), 1 - .42 * gb(ss(0, 26, d), 3)))  # it stays dark under the apron
    L = lab(look(im, t.M)); q = np.median(L[t.seen], 0); m = t.seen & (np.abs(ang) > 34) & (R > 90) & (R < 330) & (L[..., 1] > q[1] + 5.5)
    for k in (-1, 1):
        i = grown(m & (ang * k > 0), 5)
        if i.any(): i = grown(closed(i, 12), 16 if q[0] < 78 else 34) & t.seen & (ang * k > 0); c = W_ / 2 + k * (np.abs(t.C[i] - W_ / 2).min() - 6); jobs.append(t.job(np.clip(gb(i, 6) * 1.25, 0, 1) * t.seen, lambda U, c=c: t.from_(U, 2 * c - t.C)))
    w = [c for c in np.unique(p['c']) if (p['c'] == c).sum() > 200 and np.ptp(p['X'][p['c'] == c, 1]) < .05 and .85 < p['X'][p['c'] == c, 1].mean() < 1.1]
    if w: jobs += ribbon(Flat(B, A, 0, pc == w[0], Q), im, .97, 9)
    return jobs
def stretch(good, gap):
    """Longest run of good columns around the cloth, small gaps do not count: first and last column (the last may lie past the end)."""
    good = cv2.morphologyEx(np.tile(good.astype(np.uint8), 3)[None], cv2.MORPH_CLOSE, np.ones((1, gap)))[0, W_:2 * W_] > 0; r, best, at = 0, 0, 0
    for c in range(2 * W_):
        r = r + 1 if good[c % W_] else 0
        if r > best: best, at = min(r, W_), c
    return at - best + 1, at
def ribbon(s, im, dark=.9, gap=41, lend=None):
    """A cuff or a waistband: its longest clean stretch goes all the way round. lend = the same piece of somebody else, stretched to this one."""
    if lend:
        o, pic, (a, b) = lend; P = o.see(pic); D = np.where((((o.C - a) % W_) <= b - a)[..., None], o.beside(a, b)(P), P); e = lambda q: [around(np.repeat(v[None].astype(np.float32), 3, 0), 30)[1] for v in (q.seen.argmax(0), H_ - q.seen[::-1].argmax(0))]; (t0, t1), (o0, o1) = e(s), e(o); k = np.clip((s.R - t0) / np.maximum(t1 - t0, 1), .08, .90); D = cv2.remap(D, s.C, (o0 + k * (o1 - o0)).astype(np.float32), cv2.INTER_LINEAR); return [(s.px, np.ones(len(s.px), np.float32), lambda im: s.at(gb(D, .6)))]
    U = look(im, s.M); L = lab(U); n = s.seen.sum(0); ok = n > 3; med = np.array([np.median(L[s.seen[:, c], c], 0) if ok[c] else (0, 0, 0) for c in range(W_)]); top = np.percentile(med[ok, 0], 88); mid = np.median(med[med[:, 0] > top - 5], 0); good = ok & (med[:, 0] > top - 11) & (np.abs(med[:, 1] - mid[1]) < 5) & (np.abs(med[:, 2] - mid[2]) < 7); b, a = stretch(good, gap); e = int((a - b) * .06) + 12; b, a = (b + e) % W_, (a - e) % W_; b += W_ * (b <= a); s.hole = a, b; k = (s.C - a) % W_ / (b - a); m = np.clip(ss(-.004, .02, k) * ss(1.004, .98, k), 0, 1) * (((s.C - a) % W_) <= (b - a)); jobs = []
    # skin and shadow along the rim, where the cuff of the photograph was shorter
    rim = s.seen & ((L[..., 0] < mid[0] - 13) | (L[..., 1] > mid[1] + 5)) & (m < .5); up = s.R > (s.R * s.seen).sum(0) / np.maximum(n, 1)
    for k2, h in ((rim & up, -24), (rim & ~up, 24)): q = grown(k2, 3) & s.seen; jobs.append(s.job(np.where(q, 1, gb(q, 2)) * s.seen, lambda U, h=h: s.from_(U, s.C, h)))
    return [*(jobs if gap > 20 else []), s.job(m * s.seen, s.beside(a, b), 1 - (1 - dark) * np.sin(np.clip(k, 0, 1) * np.pi))]
def cuffs(B, A, im, lend=None):
    """The side of the cuffs that lies against the body. lend = cuffs of somebody else."""
    i, p = next((i, q) for i, q in enumerate(B.parts) if q['mat'] == 'folk'); jobs, mine = [], []
    for S_, g in (('L', 1), ('R', -1)):
        c = cuff_of(B, p, g)
        if c is not None: s = Flat(B, A, i, p['c'][p['I'][:, 0]] == c, along(B, p['X'], S_, g, 'fore', .5)); jobs += ribbon(s, im, .86, 41, lend and lend[len(mine)]); mine.append((s, im, getattr(s, 'hole', None)))
    return jobs, mine

def odd_one(L, ref, seen):
    """Where the colours L are not those of the clean cloth ref at the same height."""
    r = np.nonzero(ref.sum(1) > 12)[0]; m = np.array([np.median(L[i][ref[i]], 0) for i in r]); m = np.stack([np.interp(np.arange(H_), r, np.convolve(np.pad(m[:, k], 6, 'edge'), np.ones(13) / 13, 'valid')) for k in range(3)], 1)[:, None]; d = L - m; sd = 1.4826 * np.median(np.abs(d[ref]), 0); l = around(d[..., 0] * seen, 4) / np.maximum(around(seen.astype(np.float32), 4), .05)
    return seen & ((((d[..., 1:] / np.maximum(sd[1:], 1.4)) ** 2).sum(2) > 24) | (l < -np.maximum(.2 * m[..., 0], 2.4 * sd[0])) | (d[..., 0] > np.maximum(14, 4 * sd[0])))
def coat(B, A, im, front=True, back=True, twin=False):
    """The sides of a coat and the inside of its sleeves: there the photographs showed the arms in front of it. front, back = where good cloth can be taken from, twin = the right sleeve is a copy of the left."""
    i, c = coat_of(B); p = B.parts[i]; t, y0 = trunk(p, B, c); k, F, X = p['k'], p['k'][p['I']], p['X']; low = np.zeros(len(t), bool); low[k[(p['c'] == c) & (X[:, 1] < y0)]] = True; jobs = []
    f = t[F].all(1); u = np.unique(p['I'][f]); s = Flat(B, A, i, f, X - [0, X[u, 1].max() - .98, np.median(X[u, 2])]); y = s.R / H_ - .02; L = lab(look(im, s.M)); a = np.abs(s.ang); rows = s.seen & (y > .05); bad = odd_one(L, rows & ((front & (a > 12) & (a < 42)) | (back & (a > 128) & (a < 168))), s.seen)
    for g in (-1, 1):
        e = s.ang * g; d = binary_fill_holes(closed(bad & (e > 40) & (e < 132), 9)); n = (d & rows).sum(0) / np.maximum(rows.sum(0), 1); w = np.abs(s.ang[0])[(n > .08) & (s.ang[0] * g > 0)]
        if len(w) < 8: continue
        z0, z1 = max(w.min() - 2, 38), min(w.max() + 2, 134); m = grown(d, 9) & (e > z0 - 3) & (e < z1 + 3); lf, lb = min(z0 - 13, (z1 - z0) * .6), min(172 - z1, (z1 - z0) * (.6 if front else 1)); q = (ss(.38, .62, (e - z0) / (z1 - z0)) if front and back else np.full_like(e, float(back)))[..., None]; at = lambda v0, v1, g=g: s.copies((min(v0 * g, v1 * g) + 180) * W_ / 360, abs(v1 - v0) * W_ / 360)
        jobs.append(s.job(np.clip(around(m, 5) * 1.25, 0, 1) * np.where(s.seen, ss(.005, .035, y), 0), lambda U, a=at(z0 - lf, z0), b=at(z1, z1 + lb), q=q: a(U) * (1 - q) + b(U) * q))
    for S_, g in (('L', 1), ('R', -1)):
        s = Flat(B, A, i, (low & ~t)[F].all(1) & (X[p['I'][:, 0], 0] * g > 0), along(B, X, S_, g, 'arm', .30)); high = 1 - s.R / H_; d = B.R['arm' + S_] - B.R['hand' + S_]; end = (y0 - B.R['hand' + S_][1]) / d[1] * np.linalg.norm(d) + .30; top_ = s.seen * ss(end + .01, end - .04, high)
        if twin and S_ == 'R': w = s.at(top_); q = np.nonzero(w > .004)[0]; jobs.append((s.px[q], w[q], lambda im, l=left: s.at(gb(l.see(im)[:, ::-1], .6), q))); continue
        left = s; L = lab(look(im, s.M)); r = s.seen & (high > .36); med = np.array([np.median(L[r[:, c], c], 0) if r[:, c].sum() > 9 else (0, 0, 0) for c in range(W_)]); top = np.percentile(med[:, 0], 90); mid = np.median(med[med[:, 0] > top * .9], 0)
        b, a = stretch((med[:, 0] > top * (.82 if top > 60 else .72)) & (np.abs(med[:, 1:] - mid[1:]).max(1) < 8), 61); ref = s.seen & ((s.C - b - (a - b) * .12) % W_ < (a - b) * .76); bad = binary_fill_holes(closed(odd_one(L, ref, s.seen) & ~ref, 9)) & ~ref; n = (bad & r).sum(0) / np.maximum(r.sum(0), 1); b, a = stretch((n < .12) | ref.any(0), 1)  # from b to a the sleeve is good
        if a - b > W_ * .93: continue
        m = grown(bad, 9) & ((s.C - a + 20) % W_ < b + W_ - a + 40); h = b + W_ - a; l = min(a - b, h * .56); k = ss(-.06, .06, ((s.C - a) % W_) / h - .5)[..., None]; jobs.append(s.job(np.clip(around(m, 5) * 1.25, 0, 1) * top_, lambda U, p=s.copies(a - l, l), q=s.copies(b, l), k=k: p(U) * (1 - k) + q(U) * k))
    return jobs

def hem(B, A, im):
    """Hands of the photographs on the hem of a cloak: cloth from just above it takes their place."""
    i, c = cloak_of(B); p = B.parts[i]; X = p['X'] - [0, p['X'][p['c'] == c, 1].max() - .98, -.15]; s = Flat(B, A, i, p['c'][p['I'][:, 0]] == c, X); L = lab(look(im, s.M)); q = np.median(L[s.seen], 0); m = grown(closed(s.seen & (np.hypot(L[..., 1] - q[1], L[..., 2] - q[2]) > 6) & (s.R > 240), 6), 9) & s.seen; n = m.sum(0).max(); return [s.job(np.clip(gb(m, 5) * 1.25, 0, 1) * s.seen, lambda U: s.from_(U, s.C, -min(n + 12, 170)))]

def cloak_stains(B, A, im):
    """In the folds of a cloak the photographs left scraps of light background and skin: the nearest clean cloth takes their place. The rim counts too, so that no light dots stay along the seams."""
    i, c = cloak_of(B); p = B.parts[i]; P = [q for q in B.parts if q['mat'] != 'strand']; j = next(k for k, q in enumerate(P) if q is p); m = (A.part == j) & (A.c == c); L = lab(im[A.on][None])[0]; o = np.median(L[m], 0); odd = A.full((m & ((L[:, 0] > o[0] + 14) | (np.hypot(L[:, 1] - o[1], L[:, 2] - o[2]) > 7))).astype(np.float32)) > .5; odd = (cv2.dilate(odd.astype(np.uint8), np.ones((5, 5))) > 0)[A.on] & m; rim = m & (cv2.erode(A.full(m.astype(np.float32)), np.ones((5, 5))) < .5)[A.on]; bad = np.nonzero(odd | rim)[0]; good = np.nonzero(m & ~odd & ~rim)[0]; d, k = cKDTree(np.c_[A.X[good], A.N[good] * .02]).query(np.c_[A.X[bad], A.N[bad] * .02], k=6); k = good[k]; return [(bad, np.ones(len(bad), np.float32), lambda im: im[A.on][k].mean(1))]
def armpit(B, A, im):
    """High on the inside of a sleeve, above where the rolled out sleeve ends, there was only shadow in the photographs: the cloth from just below it, mirrored, runs on up to the seam."""
    i, c = coat_of(B); p = B.parts[i]; P = [q for q in B.parts if q['mat'] != 'strand']; j = next(k for k, q in enumerate(P) if q is p); w = A.of([q['W'][:, B.bone(*ARMS)].sum(1) for q in P]); _, y0 = trunk(p, B, c); L = lab(im[A.on][None])[0]; jobs = []
    for S_, g in (('L', 1), ('R', -1)):
        o = B.R['arm' + S_]; ax = o - B.R['fore' + S_]; ax /= np.linalg.norm(ax); h = (A.X - o) @ ax; h0 = (y0 - o[1]) / ax[1] - .05; mine = (A.part == j) & (A.c == c) & (A.X[:, 0] * g > 0) & (w > .3); out = mine & (h > h0 - .12) & (h < h0 + .14) & (A.N[:, 0] * g > .3)
        if out.sum() < 200: continue
        ref = np.median(L[out], 0); q = np.nonzero(mine & (h > h0) & (h < h0 + .17) & (A.N[:, 0] * g < .25) & (L[:, 0] < ref[0] * .62))[0]; src = np.nonzero(mine & (h < h0) & (h > h0 - .19))[0]
        if len(q) < 60 or len(src) < 200: continue
        X = A.X[q] - 2 * (h[q] - h0)[:, None] * ax; k = src[cKDTree(np.c_[A.X[src], A.N[src] * .03]).query(np.c_[X, A.N[q] * .03])[1]]; v = ss(h0 + .17, h0 + .14, h[q]) * ss(.25, .05, A.N[q, 0] * g); jobs.append((q, v, lambda im, k=k: im[A.on][k]))
    return jobs
def nape(B, A, b, face):
    """A pale strip on the back of a dark neck: it gets the colour of the skin beside it."""
    y = B.R['head'][1]; sk = A.part == face; r = sk & (A.N[:, 2] < 0) & (A.X[:, 1] > y - .10) & (A.X[:, 1] < y - .015); x = np.abs(A.X[:, 0]); C = b[A.on]; L = lab(C[:, :3][None])[0]; side = r & (x > .035) & (x < .075)
    if side.sum() < 100: return 0
    o = np.median(L[side], 0); q = np.nonzero(r & (x < .05) & (L[:, 0] > o[0] + 7))[0]
    if len(q) < 60: return 0
    l = L[q].copy(); l[:, 0] = o[0] + (l[:, 0] - np.median(l[:, 0])) * .25; l[:, 1:] = o[1:]; C[q, :3] = np.clip(cv2.cvtColor(l[None].astype(np.float32), cv2.COLOR_Lab2RGB)[0], 0, 1); b[A.on] = C; return len(q)
def breeches(B, A, im):
    """Fingers of the photographs on the breeches, just below the hem of the coat: cloth from lower on the same leg takes their place."""
    p = B.parts[0]; th = B.bone('thighL', 'thighR'); c = max((c for c in np.unique(p['c']) if .4 < p['W'][p['c'] == c][:, th].sum(1).mean() < .75), key=lambda c: (p['c'] == c).sum()); jobs = []
    for g in (1, -1):
        f = (p['c'][p['I'][:, 0]] == c) & (p['X'][p['I']][..., 0] * g > 0).all(1); X = p['X'][np.unique(p['I'][f])]; X = X[(X[:, 1] > .6) & (X[:, 1] < .8)]; s = Flat(B, A, 0, f, p['X'] - [(X[:, 0].min() + X[:, 0].max()) / 2, 0, (X[:, 2].min() + X[:, 2].max()) / 2]); y, e = 1 - s.R / H_, s.ang * g; U = look(im, s.M); L = lab(U)
        ref = s.seen & (y > .60) & (y < .95) & (e > 95) & (e < 165); low = s.seen & (y > .60) & (y < .70) & (e > 0) & (e < 165); q = L[low]; o, sd = np.median(q, 0), np.maximum(1.4826 * np.median(np.abs(q - np.median(q, 0)), 0), (3, 1.2, 1.2)); d = (L - o) / sd
        bad = s.seen & (y > .69) & (y < .95) & (e > -50) & (e < 120) & ((np.hypot(d[..., 1], d[..., 2]) > 4.5) | (gb(d[..., 0], 2) < -2.6)); m = grown(closed(bad, 12), 9) & s.seen & (y > .68) & (e > -62) & (e < 130); r = np.nonzero(m.any(1))[0]
        if not len(r): continue
        h = min(r.max() - max(r.min(), 90) + 14, 200); jobs.append(s.job(np.clip(gb(m, 6) * 1.25, 0, 1) * s.seen, lambda U, s=s, h=h: s.from_(U, s.C, h), own_only=True))
    return jobs

# ---------- hands ----------
def noise(P, f):  # soft spots, -1..1
    r = np.random.default_rng(int(f)); return sum(np.sin(P @ (v / np.linalg.norm(v) * f * k) + p) for v, k, p in zip(r.normal(size=(9, 3)), r.uniform(.5, 1.5, 9), r.uniform(0, 6.3, 9))) / 4.5
def hollow(X, N, F, far=.05):
    """How much light reaches every point, 0..1: dark between the fingers and in a closed fist."""
    r = np.random.default_rng(3); q = np.arange(72) + .5; z = np.sqrt(1 - q / 72); a = q * 2.399963; D = np.stack([np.cos(a) * np.sqrt(q / 72), np.sin(a) * np.sqrt(q / 72), z], 1); A = X[F[:, 0]]; E, G = X[F[:, 1]] - A, X[F[:, 2]] - A; o = np.zeros(len(X))
    for i, (x, n) in enumerate(zip(X, N)):
        t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); d = D @ np.stack([t, np.cross(n, t), n]); near = ((A - x) ** 2).sum(1) < (far + .03) ** 2; e, g, T = E[near], G[near], x + n * .0012 - A[near]; P = np.cross(d[:, None], g[None]); det = (P * e).sum(-1); det = np.where(np.abs(det) < 1e-14, 1e-14, det); u = (P * T).sum(-1) / det; Q = np.cross(T, e); v = (d @ Q.T) / det; h = (Q * g).sum(1) / det; k = (u >= 0) & (v >= 0) & (u + v <= 1) & (h > 0) & (h < far); o[i] = np.where(k, 1 - h / far, 0).max(1).mean()
    return 1 - o
class Hand:
    """One hand as a left hand, seen from the wrist. X = the points before the arms were moved."""
    def __init__(s, B, A, S, X, R):
        i = next(k for k, p in enumerate(B.parts) if p['mat'] == 'skin'); p = B.parts[i]; s.i = i; c = np.bincount(p['c'][p['W'][:, B.bone('hand' + S)[0]] > .9]).argmax(); f = np.array([1. if S == 'L' else -1, 1, 1]); s.F = F = p['k'][p['I'][p['c'][p['I'][:, 0]] == c]]; n = p['k'].max() + 1; Q = np.zeros((n, 3)); Q[p['k']] = (X - R['hand' + S]) * f; s.F = F if S == 'L' else F[:, ::-1]; s.Q = Q; u = np.unique(F); s.u = u
        V = Q[s.F]; N = np.zeros((n, 3)); [np.add.at(N, s.F[:, j], np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])) for j in range(3)]; s.N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        s.px = np.nonzero((A.part == i) & (A.c == c))[0]; k = p['k']; s.to = lambda v: (v[k[A.v[s.px] - s.v0]] * A.b[s.px].reshape(-1, 3, *[1] * (v.ndim - 1))).sum(1); s.v0 = sum(len(q['X']) for q in B.parts[:i] if q['mat'] != 'strand'); s.q, s.n = s.to(Q), s.to(s.N); s.n /= np.maximum(np.linalg.norm(s.n, axis=1, keepdims=True), 1e-9)
        l = np.ones(n); l[u] = hollow(Q[u], s.N[u], np.searchsorted(u, s.F)); s.light = s.to(l)
    def on(s, o):
        """The same places on hand o: a stretch and turn that lays this hand on that one."""
        a, b = s.Q[s.u], o.Q[o.u]; T = cKDTree(np.c_[b, o.N[o.u] * .02]); M = np.eye(4)[:3]; M[:, :3] *= np.ptp(b[b[:, 1] < 0], 0)[1] / np.ptp(a[a[:, 1] < 0], 0)[1]; H = np.c_[a, np.ones(len(a))]; ok = a[:, 1] < .01
        for _ in range(25): j = T.query(np.c_[H @ M.T, s.N[s.u] * .02])[1]; M = np.linalg.lstsq(H[ok], b[j[ok]], rcond=None)[0].T
        return np.c_[s.q, np.ones(len(s.q))] @ M.T
def skin_like(c, t):
    """How much a colour looks like the skin t (Lab), 0..1."""
    L = lab(c[None])[0]; return ss(7, 11, L[:, 1]) * ss(t[1] + 10, t[1] + 6, L[:, 1]) * ss(t[0] - 30, t[0] - 20, L[:, 0]) * ss(t[0] + 30, t[0] + 22, L[:, 0]) * ss(.95, .7, np.abs(np.arctan2(L[:, 2], L[:, 1]) - np.arctan2(t[2], t[1])))
def mean_near(P, C, w, Q, r=.006):
    """Mean of C (weights w) around places Q, and how sure that is."""
    T = cKDTree(P); d, j = T.query(Q, k=40, distance_upper_bound=r); k = np.where(np.isfinite(d), 1 - np.minimum(d / r, 1), 0); j = np.minimum(j, len(P) - 1); v = k * w[j]; return (C[j] * v[..., None]).sum(1) / np.maximum(v.sum(1), 1e-6)[:, None], v.sum(1) / np.maximum(k.sum(1), 1e-6)
def nails(h):
    """1 on the finger nails, and how close to their rim (0..1). The tips are the places furthest from the wrist, measured over the skin."""
    e = edges(h.F); n = len(h.Q); L = np.linalg.norm(h.Q[e[:, 0]] - h.Q[e[:, 1]], axis=1); G = coo_matrix((np.r_[L, L] + 1e-7, (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); top = h.u[np.argsort(-h.Q[h.u, 1])[:12]]; d = dijkstra(G, indices=top).min(0); d[~np.isfinite(d)] = 0; tips = []
    for i in h.u[np.argsort(-d[h.u])]:
        if d[i] > .07 and all(np.linalg.norm(h.Q[i] - h.Q[j]) > .017 for j in tips) and d[i] >= d[[*G[i].indices]].max() and len(tips) < 5: tips.append(i)
    on, rim = np.zeros(len(h.q)), np.zeros(len(h.q)); D = dijkstra(G, indices=tips)
    for i, r in zip(tips, D):
        at = lambda a, b: h.Q[h.u[(r[h.u] > a) & (r[h.u] < b)]].mean(0); t, m, o = h.Q[i], at(.015, .026), at(.034, .048); x = t - m; x /= np.linalg.norm(x); y = m - o; y /= np.linalg.norm(y); z = y - x; z -= z @ x * x  # the back of a finger is the outside of its bend
        if np.linalg.norm(z) < .04: continue
        z /= np.linalg.norm(z); w = np.cross(x, z); q = h.q - t; thick = np.ptp(h.Q[h.u[r[h.u] < .02]] @ w); a, b = (q @ x + thick * .50) / (thick * .42), (q @ w) / (thick * .37); k = (np.abs(a) ** 2.6 + np.abs(b) ** 2.6) ** (1 / 2.6); f = (np.linalg.norm(q, axis=1) < .03) * ss(.15, .4, h.n @ z); on = np.maximum(on, ss(1.08, .92, k) * f); rim = np.maximum(rim, np.exp(-((k - 1.05) / .16) ** 2) * f)
    return on, rim
PALM = [[(-.022, -.063), (.004, -.068), (.018, -.073), (.029, -.083)], [(.044, -.059), (.016, -.053), (-.016, -.042)], [(.044, -.057), (.026, -.045), (.015, -.028), (.013, -.012), (.018, .002)]]  # heart, head and life line: forward, up
def hand_skin(h, own, tone, wrist=0., master=None, keep=1.):
    """Colour for every pixel of hand h. own = what is there now, tone = colour of the skin (sRGB), wrist = up to where the photograph is trusted, master = (places, directions, detail, trust) of a well photographed hand."""
    t = lab(np.array([[tone]], np.float32))[0, 0]; good = skin_like(own, t) * ss(-.15, .25, h.n[:, 0] + .35 * ss(.5, .9, h.n[:, 2])) * ss(wrist, wrist - .02, h.q[:, 1]) * keep; low, sure = mean_near(h.q, own, good, h.Q[h.u]); known = sure > .8; n = len(h.Q); base = np.repeat(np.array(tone, float)[None], n, 0); g = np.zeros(n)
    if known.sum() > 30:  # the colour of the good skin runs on over the rest of the hand
        k = np.zeros(n, bool); k[h.u[known]] = True; rest = np.ones(n, bool); rest[h.u] = False; v = np.zeros((n, 3)); v[h.u[known]] = low[known]; base[h.u] = spread(h.F, n, v, k | rest)[h.u]; dist = cKDTree(h.Q[k]).query(h.Q)[0]; base = base + (np.array(tone) - base) * ss(.0, .05, dist)[:, None]; g[h.u] = ss(.55, .92, sure)
    c = h.to(base); g = h.to(g) * ss(.2, .7, good); palm = ss(.3, -.5, h.n[:, 0]); warm = np.clip(ss(-.09, -.12, h.q[:, 1]) + ss(.055, .072, h.q[:, 2]) * ss(-.03, -.05, h.q[:, 1]), 0, 1)[:, None]; k = 0
    for l in PALM: l = np.array(l); q = h.q[:, None, 2:0:-1]; e = l[1:] - l[:-1]; t = np.clip(((q - l[:-1]) * e).sum(-1) / (e ** 2).sum(-1), 0, 1); c = c * (1 - .13 * palm * np.exp(-(np.linalg.norm(q - l[:-1] - e * t[..., None], axis=-1).min(1) / .0014) ** 2))[:, None]
    c = c * (1 + palm[:, None] * np.array([.05, .0, -.01])) * (1 + warm * np.array([.02, -.04, -.05])) * (1 + (.035 * noise(h.q, 95) + .03 * noise(h.q, 260) * (.5 + .5 * palm) + .02 * noise(h.q, 900))[:, None]) * (1 + .04 * noise(h.q, 70)[:, None] * np.array([-.3, 1, .8]))
    if master: P, N, D, sure = master; d, j = cKDTree(np.c_[P, N * .012]).query(np.c_[h.at, h.n * .012], k=5); w = 1 / (d + .0006) ** 2; w /= w.sum(1, keepdims=True); k = (sure[j] * w).sum(1) * ss(.012, .005, d[:, 0]); c = c * (1 + ((D[j] * w[..., None]).sum(1) - 1) * k[:, None])
    on, rim = nails(h); c = c * (1 - .20 * (rim * (1 - on))[:, None]) * (1 + on[:, None] * np.array([.10, .09, .10])); shade = 1 - (.5 - .5 * h.light ** 1.2) * (1 - .75 * k); return np.clip(own * g[:, None] + c * shade[:, None] * (1 - g[:, None]), 0, 1), 1 - g
def hand_tone(H, own):
    """The colour of the skin on the backs of the hands."""
    c = np.concatenate([c[(h.n[:, 0] > .5) & (h.q[:, 1] < -.02) & (h.q[:, 1] > -.085)] for h, c in zip(H, own)]); L = lab(c[None])[0]; return np.median(c[(L[:, 1] > 9) & (L[:, 2] > 5) & (L[:, 0] > np.percentile(L[:, 0], 25))], 0)

# ---------- all pictures of one person ----------
rd = lambda f, a=cv2.IMREAD_COLOR: cv2.cvtColor(cv2.imread(f, a), cv2.COLOR_BGRA2RGBA if a != cv2.IMREAD_COLOR else cv2.COLOR_BGR2RGB).astype(np.float32) / 255
sv = lambda a, f, q: cv2.imwrite(f, cv2.cvtColor((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA if a.shape[2] == 4 else cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, q])
def skin_points(B): return next(p for p in B.parts if p['mat'] == 'skin')['X'].copy()
def craftsman(OUT):
    """The left hand of the shipwright, the best photographed one: places, directions, light and dark of the skin, trust."""
    B = Body(Glb(f'{OUT}/folk/wright.glb')); A = Atlas(B); h = Hand(B, A, 'L', skin_points(B), B.R); c = rd(f'{OUT}/tex/hd/folk/wright.webp')[A.on][h.px]; t = hand_tone([h], [c]); c, w = hand_skin(h, c, t, 9.); d = np.clip(c / t, .55, 1.4); m = lum(d)[:, None]; return h, (h.q, h.n, 1 + (m - 1) * .85 + (d - m) * .55, np.ones(len(c)))
PIECES = {'woman1b': ('#3f4833', '#7d5a35'), 'woman1c': ('#7a5a2e', '#6d2a2c'), 'woman2b': ('#3f3a38', '#33343a'), 'woman2c': ('#6d3f33', '#3e5648')}  # skirt, jacket
def dye(n, k, B, A, im, b):
    """Skirt and jacket each get their own colour, the whole piece and nothing but the piece."""
    if n + k not in PIECES: return np.zeros((S, S), bool)
    i, c = coat_of(B); p = B.parts[0]; sk = sorted(skirts(p), key=lambda c: p['X'][p['c'] == c, 1].min())[0]; L = lab(im[A.on][None])[0]; C = b[A.on]
    for m, new in (((A.part == 0) & (A.c == sk), PIECES[n + k][0]), ((A.part == i) & (A.c == c), PIECES[n + k][1])):
        t = lab(np.array([[[int(new[j:j + 2], 16) / 255 for j in (1, 3, 5)]]], np.float32))[0, 0]; q = L[m]; o = np.median(q, 0); N = np.stack([np.clip(t[0] + (q[:, 0] - o[0]) * np.clip(t[0] / max(o[0], 4), .8, 1.35), 1, 97), t[1] + (q[:, 1] - o[1]) * .5, t[2] + (q[:, 2] - o[2]) * .5], 1).astype(np.float32); C[m] = np.c_[np.clip(cv2.cvtColor(N[None], cv2.COLOR_Lab2RGB)[0], 0, 1), np.ones(m.sum())]
    b[A.on] = C; return A.full((((A.part == 0) & (A.c == sk)) | ((A.part == i) & (A.c == c))).astype(np.float32)) > .5
def paint(n, B, OUT, X, R, zc):
    """X, R = points and joints before the arms were moved."""
    A = Atlas(B); hd, sm = f'{OUT}/tex/hd/folk/{n}', f'{OUT}/tex/folk/{n}'; old = rd(hd + '.webp'); H = [Hand(B, A, S_, X, R) for S_ in 'LR']; own = [old[A.on][h.px] for h in H]; tone = hand_tone(H, own); wrist = 9. if n == 'wright' else -.008; skin = []
    if n in ('woman2', 'scholar'): c = old[A.on][(A.part == H[0].i) & (A.X[:, 1] > B.R['head'][1] - .02) & (A.N[:, 2] > .3)]; L = lab(c[None])[0]; tone = np.median(c[(L[:, 1] > 9) & (L[:, 0] > 35)], 0) * (.92 if n == 'scholar' else 1)  # no camera saw her hands: they get the colour of her face
    m = None
    if zc is not None or n == 'scholar': o, m = craftsman(OUT)
    for h, c, S_ in zip(H, own, 'LR'):
        if m: h.at = h.on(o)
        c, w = hand_skin(h, c, tone, wrist, m, 0. if n in ('woman2', 'scholar') or (n == 'woman1' and S_ == 'R') else 1.); skin.append((h.px, w, c))
        if n == 'woman1': o, m = h, (h.q, h.n, np.clip(c / tone, .5, 1.5), np.ones(len(c)))  # her left hand is the example for the right
    lend = None
    if n == 'scholar': q = Body(Glb(f'{OUT}/folk/guide.glb')); lend = cuffs(q, Atlas(q), rd(f'{OUT}/tex/hd/folk/guide.webp'))[1]  # his own hardly showed under the cloak
    jobs = (dress(B, A, old, zc) if zc is not None else []) + cuffs(B, A, old, lend)[0] + coat(B, A, old, n != 'wright', n not in ('captain', 'scholar'), n == 'captain') + (hem(B, A, old) if n in ('captain', 'scholar') else []); jobs += breeches(B, A, old) if n in ('wright', 'sailor1', 'scholar') else []; jobs += armpit(B, A, old); jobs += cloak_stains(B, A, old) if n in ('captain', 'scholar') else []; jobs = [j for j in jobs if len(j[0])]; off, (iy, ix) = distance_transform_edt(~A.on, return_indices=True); W = np.zeros(len(A.t), np.float32); w_ = W.copy()
    for i, w, _ in jobs: w_[i] = np.maximum(w_[i], w)
    for i, w, _ in skin: W[i] = np.maximum(W[i], w)
    run = lambda v: np.where(((off <= 10) if v.ndim < 3 else (off <= 10)[..., None]), v[iy, ix], v)  # colour runs on a little past the edges, against seams
    def cloth(im):
        im = im.copy()
        for i, w, make in jobs: c = make(im); f = im[A.on]; f[i] = f[i] * (1 - w[:, None]) + c * w[:, None]; im[A.on] = f
        return im
    new = cloth(old); f = new[A.on]
    for i, w, c in skin: f[i] = c
    new[A.on] = f; Wc, Wh = run(A.full(w_)), run(A.full(W)); ch = np.maximum(Wc, Wh) > .01; new = np.where(ch[..., None], run(new), old); sv(new, hd + '.webp', 88)
    s0 = rd(sm + '.webp'); z = s0.shape[0]; r = cv2.resize(ch.astype(np.float32), (z, z), interpolation=cv2.INTER_AREA) > 0; sv(np.where(r[..., None], cv2.resize(new, (z, z), interpolation=cv2.INTER_AREA), s0), sm + '.webp', 88)
    # relief: the hands stood out in it too. Only the weave of the new cloth and the lines of the new skin stay
    nm = rd(hd + '_n.webp') * 2 - 1; z = nm.shape[0]; to = lambda q, h=cv2.INTER_AREA: cv2.resize(q.astype(np.float32), (z, z), interpolation=h); l = lum(to(new)); d = l - gb(l, 2.5); id_ = A.full((A.c + 1000 * A.part + 1).astype(np.float32)); same = to((cv2.erode(id_, np.ones((5, 5))) == cv2.dilate(id_, np.ones((5, 5)))) & A.on) > .9; k = 7.8 * (1 - .55 * (to(Wh) > .5)) * same; w = to(np.maximum(Wc, Wh))[..., None]; v = nm * (1 - w) + np.dstack([-np.gradient(d, axis=1) * k, np.gradient(d, axis=0) * k, np.ones_like(d)]) * w; sv(v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5, hd + '_n.webp', 88)
    # other faces and colours: a see-through layer over the picture
    for f in sorted(glob.glob(sm + '-?.webp')):
        q = rd(f, cv2.IMREAD_UNCHANGED); z = q.shape[0]; b = cv2.resize(np.dstack([q[..., :3] * q[..., 3:], q[..., 3]]), (S, S), interpolation=cv2.INTER_LINEAR); dyed = dye(n, f[-6], B, A, old, b); dyed = run(dyed); z_ = nape(B, A, b, H[0].i) if (n, f[-6]) == ('woman1', 'c') else 0; print('  nape', z_) if z_ else None; al = b[..., 3:]; now = cloth(old * (1 - al) + b[..., :3]); now = np.where(((Wc > .01) | dyed)[..., None], run(now), new); hand = np.concatenate([i for i, _, _ in skin]); t = b[A.on][hand]
        if np.median(t[:, 3]) > .5:  # another colour of skin: the hands go with the face
            e = t[:, 3] > .9; a = old[A.on][hand][e]; g = a.max(1) > .25; tn = np.median(t[e][g, :3] / np.maximum(a[g], .02), 0); c = now[A.on]; c[hand] = np.clip(new[A.on][hand] ** (1 / .92 if tn.mean() < 1 else 1) * tn, 0, 1); now[A.on] = c; now = np.where((Wh > .01)[..., None], run(now), now)
        else:
            F = (A.part == H[0].i) & (A.X[:, 1] > B.R['head'][1] - .02) & (A.N[:, 2] > .3); a, e = old[A.on][F], b[A.on][F]; g = (e[:, 3] > .9) & (a.max(1) > np.percentile(a.max(1), 35)); tn = np.median(e[g, :3], 0) / np.median(a[g], 0) if g.sum() > 200 else np.ones(3)
            if np.abs(tn - 1).max() > .08: c = now[A.on]; c[hand] = np.clip(new[A.on][hand] * tn, 0, 1); now[A.on] = c; h_ = np.zeros(len(A.t), np.float32); h_[hand] = 1; h_ = run(A.full(h_)) > .5; now = np.where(h_[..., None], run(now), now); dyed = dyed | h_; print('  hands go with the face of', f[-6], tn.round(2))
        r = (ch | dyed) & ((np.abs(now - new).max(2) > .012) | (al[..., 0] > .02)); k = cv2.resize(r.astype(np.float32), (z, z), interpolation=cv2.INTER_AREA)[..., None]; c = cv2.resize(now * r[..., None], (z, z), interpolation=cv2.INTER_AREA); a = q[..., 3:] * (1 - k) + k; sv(np.dstack([np.where(k > 0, (q[..., :3] * q[..., 3:] * (1 - k) + c) / np.maximum(a, 1e-3), q[..., :3]), a]), f, 85)
    return (Wc > .5).sum(), (Wh > .5).sum()

if __name__ == '__main__':
    n, OUT = sys.argv[1:3]; again = 'again' in sys.argv[3:]; g = Glb(f'{OUT}/folk/{n}.glb'); note = g.j['asset'].setdefault('extras', {}); zc = ZC if n in WOMEN else None
    if bool(note.get('mended')) != again: print(n, 'was mended before' if not again else 'was not mended yet'); sys.exit()
    B = Body(g); k = 0
    if again: B2 = Body(g); zc and wider(B2, [-a for a in ARMS_OUT]); X, R = skin_points(B2), B2.R
    else:
        X, R = skin_points(B), dict(B.R); k = let_go(B)
        if zc: wider(B, ARMS_OUT); i_ = fall(B.parts[0], zc); renormal(B.parts[0], i_); unfold(B.parts[0], i_); stockings(B.parts[0], B)
        if n == 'scholar': off_cuffs(B, .055)
        if n not in WOMEN: print('  points that follow the breeches', follow(B))
    c, h = paint(n, B, OUT, X, R, zc); print(n, 'points that hung on the arms', k, 'new cloth', c, 'and skin', h, 'pixels')
    if not again:
        if n in ('sailor1', 'sailor2', 'guide', 'captain'): print('  points of the breeches tucked in under the coat', tuck(B))
        B.store(); note['mended'] = 1; g.save()

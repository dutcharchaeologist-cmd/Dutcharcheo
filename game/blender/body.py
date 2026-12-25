"""Anatomical bodies from the MakeHuman base mesh (CC0). The data is not in this repository:
    pip download anny --no-deps   and unzip it; pass .../anny/data/mpfb2 as DATA (environment variable MPFB)."""
import os, gzip, json, functools
import numpy as np
D = os.environ.get('MPFB', 'mpfb2')
@functools.lru_cache(None)
def base():
    v, t, f, ft, grp = [], [], [], [], []; cur = None
    for l in open(f'{D}/3dobjs/base.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': v.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': t.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': cur = p[1]
        elif p[0] == 'f': q = [x.split('/') for x in p[1:]]; f.append([int(x[0]) - 1 for x in q]); ft.append([int(x[1]) - 1 for x in q]); grp.append(cur)
    vg = {k: np.concatenate([np.arange(a, b + 1) for a, b in r]) for k, r in json.load(open(f'{D}/mesh_metadata/basemesh_vertex_groups.json')).items()}
    return np.array(v), np.array(t), f, ft, np.array(grp), vg
@functools.lru_cache(None)
def target(name):
    i, d = [], []
    for l in gzip.open(f'{D}/targets/{name}.target.gz', 'rt'):
        p = l.split()
        if len(p) == 4 and p[0][0] != '#': i.append(int(p[0])); d.append([float(x) for x in p[1:]])
    return np.array(i, int), np.array(d).reshape(-1, 3)
RIG = lambda: json.load(open(f'{D}/rigs/standard/rig.game_engine.json'))
WEI = lambda: json.load(open(f'{D}/rigs/standard/weights.game_engine.json'))['weights']
def rot(axis, a): axis = axis / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def arc(a, b): a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-6 else rot(c, np.arctan2(s, a @ b))
# joints used by the game <- joints of the detailed rig
MAP = {'hips': ['Root', 'pelvis'], 'spine': ['spine_01'], 'chest': ['spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'], 'head': ['head']}
for S, s in (('L', 'l'), ('R', 'r')): MAP.update({'arm' + S: ['upperarm_' + s], 'fore' + S: ['lowerarm_' + s], 'hand' + S: ['hand_' + s] + [f'{f}_0{i}_{s}' for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in (1, 2, 3)], 'thigh' + S: ['thigh_' + s], 'shin' + S: ['calf_' + s], 'foot' + S: ['foot_' + s, 'ball_' + s]})
PARENT = {'hips': None, 'spine': 'hips', 'chest': 'spine', 'head': 'chest'}
for S in 'LR': PARENT.update({'arm' + S: 'chest', 'fore' + S: 'arm' + S, 'hand' + S: 'fore' + S, 'thigh' + S: 'hips', 'shin' + S: 'thigh' + S, 'foot' + S: 'shin' + S})
BN = list(MAP)

class Body:
    """sex 'male'/'female'; age 0 (25 years) .. 1 (90); muscle, weight -1..1; face = {target: amount}"""
    def __init__(s, sex='male', age=.2, muscle=.2, weight=0, height=1.72, face={}):
        v, s.uv, s.f, s.ft, s.grp, s.vg = base(); V = v.copy()
        def add(n, k):
            if abs(k) > 1e-4: i, d = target(n); V[i] += d * k
        m = {'maxmuscle': max(0, muscle), 'averagemuscle': 1 - abs(muscle), 'minmuscle': max(0, -muscle)}; w = {'maxweight': max(0, weight), 'averageweight': 1 - abs(weight), 'minweight': max(0, -weight)}
        for a, k in (('young', 1 - age), ('old', age)):
            add(f'macrodetails/caucasian-{sex}-{a}', k)
            for mm, x in m.items():
                for ww, y in w.items(): add(f'macrodetails/universal-{sex}-{a}-{mm}-{ww}', k * x * y)
        for n, k in face.items(): add(n, k)
        body = s.vg['body']; lo, hi = V[body, 1].min(), V[body, 1].max(); k = height / (hi - lo); V = (V - [0, lo, V[body, 2].mean()]) * k; s.V = V
        rig = RIG(); s.J = {}; s.tail = {}
        for n, b in rig.items():
            for part, out in (('head', s.J), ('tail', s.tail)):
                h = b[part]; out[n] = V[s.vg[h['cube_name']]].mean(0) if h['strategy'] == 'CUBE' else V[h['vertex_indices']].mean(0) if h['strategy'] == 'MEAN' else V[h['vertex_index']]
        s.par = {n: (b['parent'] or None) for n, b in rig.items()}; W = WEI(); s.W = np.zeros((len(V), len(rig))); s.bn = list(rig)
        for n, l in W.items():
            if l and n in rig: a = np.array(l); s.W[a[:, 0].astype(int), s.bn.index(n)] = a[:, 1]
        t = s.W.sum(1); s.W[t < 1e-6, s.bn.index('pelvis')] = 1; s.W /= s.W.sum(1, keepdims=True); s.eye = {S: V[s.vg[f'helper-{S.lower()}-eye']] for S in 'LR'}
        s.eyec = {S: (e.min(0) + e.max(0)) / 2 for S, e in s.eye.items()}; s.eyer = {S: np.ptp(e, 0)[:2].mean() / 2 for S, e in s.eye.items()}
    def pose(s, R):  # {bone: 3x3 rotation in model space, applied around that joint}
        M = {}
        def get(n):
            if n in M: return M[n]
            P = get(s.par[n]) if s.par[n] else np.eye(4); L = np.eye(4); r = R.get(n)
            if r is not None: r = r(P[:3, :3]) if callable(r) else r; L[:3, :3] = r; L[:3, 3] = s.J[n] - r @ s.J[n]
            M[n] = P @ L; return M[n]
        T = np.stack([get(n) for n in s.bn]); A = np.einsum('vb,bij->vij', s.W, T); s.V = np.einsum('vij,vj->vi', A[:, :3, :3], s.V) + A[:, :3, 3]
        for S in 'LR': n = s.bn.index('head'); s.eyec[S] = T[n][:3, :3] @ s.eyec[S] + T[n][:3, 3]
        s.J = {n: T[i][:3, :3] @ s.J[n] + T[i][:3, 3] for i, n in enumerate(s.bn)}
    def relax(s, grip=False):
        """Arms down, elbows and fingers slightly bent, feet a little apart."""
        def aim(a, b, t): return lambda P: np.linalg.inv(P) @ arc(P @ (s.J[b] - s.J[a]), np.array(t, float)) @ P
        R = {}
        for q, k in (('l', 1), ('r', -1)):
            R['upperarm_' + q] = aim('upperarm_' + q, 'lowerarm_' + q, (.20 * k, -.97, -.04)); R['lowerarm_' + q] = aim('lowerarm_' + q, 'hand_' + q, (.10 * k, -.95, .26)); R['thigh_' + q] = aim('thigh_' + q, 'calf_' + q, (.045 * k, -1, .02)); R['calf_' + q] = aim('calf_' + q, 'foot_' + q, (.02 * k, -1, -.05))
        s.pose(R); R = {}
        for q, k in (('l', 1), ('r', -1)):
            h = s.J['hand_' + q]; a, b = s.J['index_01_' + q] - h, s.J['pinky_01_' + q] - h; n = np.cross(a, b); n /= np.linalg.norm(n); n = n * np.sign(n @ np.array([-k, -.1, -.15]))
            for f, g in ((('index', 1.02), ('middle', 1.10), ('ring', 1.14), ('pinky', 1.16)) if grip else (('index', .26), ('middle', .32), ('ring', .38), ('pinky', .42))):
                for i in (1, 2, 3): d = s.J[f'{f}_02_{q}'] - s.J[f'{f}_01_{q}']; R[f'{f}_0{i}_{q}'] = rot(np.cross(d, n), g * (.75 if i == 1 else 1.15))
            d = s.J['thumb_02_' + q] - s.J['thumb_01_' + q]; R['thumb_02_' + q] = rot(np.cross(d, n + .4 * a / np.linalg.norm(a)), .75 if grip else .22)
        s.pose(R); dy = np.array([0, s.V[s.vg['body'], 1].min(), 0]); s.V -= dy; s.J = {n: p - dy for n, p in s.J.items()}; s.eyec = {S: p - dy for S, p in s.eyec.items()}; return s
    def finish(s):
        lo = 0; s.JJ = {n: s.J[m[0] if m[0] != 'Root' else 'pelvis'].copy() for n, m in MAP.items()}; s.JJ['chest'] = s.J['spine_02'].copy()
        w = np.zeros((len(s.V), len(BN)))
        for i, n in enumerate(BN):
            for b in MAP[n]: w[:, i] += s.W[:, s.bn.index(b)]
        k = s.W[:, s.bn.index('neck_01')]; w[:, BN.index('head')] += k * .45; w[:, BN.index('chest')] += k * .55; s.w = w / w.sum(1, keepdims=True); return s

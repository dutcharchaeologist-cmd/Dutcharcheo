"""Puts photo-like pictures of a person back onto the 3D model.
Usage: python folk_photo.py <name> <views folder from folk_views.py> <pictures folder> <assets/tex>      pictures: <name>_body.webp and <name>_head.webp, same layout as the views (made with Higgsfield, see README)"""
import sys, json, numpy as np, cv2
from scipy.spatial import cKDTree
n, VW, AI, OUT = sys.argv[1:5]; S = 1536; g = np.load(f'{VW}/{n}.npz'); lay = json.load(open(f'{VW}/{n}.json')); P, N, U, M, names = g['p'].astype(np.float64), g['n'].astype(np.float64), g['uv'].astype(np.float64), g['mat'], [str(q) for q in g['names']]; eye = P[M == names.index('eye')].reshape(-1, 3).mean(0)
rd = lambda f: cv2.imread(f)[..., ::-1].astype(np.float32) / 255; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lum = lambda c: c @ np.array([.3, .59, .11], np.float32)
# ----- which point of the body does every pixel of the atlas show -----
T = np.full((S, S), -1, np.int32); B = np.zeros((S, S, 3), np.float32); uv = U.copy(); uv[..., 0] *= S; uv[..., 1] = (1 - uv[..., 1]) * S
for i, t in enumerate(uv):
    a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(d) < 1e-9: continue
    lo = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0); hi = np.minimum(np.ceil(t.max(0)).astype(int) + 1, S)
    if (hi <= lo).any() or (hi - lo).max() > 900: continue
    X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; u = 1 - v - w; m = np.minimum(np.minimum(u, v), w); old = T[lo[1]:hi[1], lo[0]:hi[0]]; e = .6 / max(1, np.sqrt(abs(d))); k = (m >= -1e-4) | ((m > -e * 2) & (old < 0)); old[k] = i; B[lo[1]:hi[1], lo[0]:hi[0]][k] = np.stack([u, v, w], -1)[k]
on = T >= 0; ti = T[on]; bc = np.clip(B[on], 0, 1); bc /= bc.sum(1, keepdims=True); pos = (P[ti] * bc[..., None]).sum(1); nor = (N[ti] * bc[..., None]).sum(1); nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-9; mat = M[ti]; skin = np.isin(mat, [names.index(q) for q in ('skin', 'eye') if q in names]); eyes = mat == names.index('eye'); coat = mat == (names.index('coat') if 'coat' in names else -9)
if len(sys.argv) > 7: np.savez_compressed(sys.argv[7], on=on, skin=skin | eyes, coat=coat, z=pos[:, 2].astype(np.float32))  # what every pixel of the atlas is, for folk_faces.py
org = cv2.resize(rd(f'{OUT}/hd/folk/{n}.webp') if len(sys.argv) < 6 else rd(sys.argv[5]), (S, S), interpolation=cv2.INTER_CUBIC)[on]; acc = np.zeros((len(pos), 3), np.float32); W = np.zeros(len(pos), np.float32); shade = []
hairy = names.index('strand') if 'strand' in names else -1; vis = M != hairy
for pic in ('body', 'head'):
    A, R, L = rd(f'{AI}/{n}_{pic}.webp'), rd(f'{VW}/{n}_{pic}.png'), lay[pic]; h, w = A.shape[:2]; R = cv2.resize(R, (w, h), interpolation=cv2.INTER_CUBIC); acc_, W_ = np.zeros_like(acc), np.zeros_like(W)
    for V in L['views']:
        x0, x1 = round(V['x'] * w), round((V['x'] + V['wide'] / L['wide']) * w); a, r = A[:, x0:x1], R[:, x0:x1]; ww = x1 - x0; q = np.radians(V['a']); d = np.array([np.sin(q), -np.cos(q), 0]); rt = np.array([np.cos(q), np.sin(q), 0]); ce = np.array([0, V['cy'] * abs(np.sin(q)), 0])
        px = lambda p: np.stack([((p - ce) @ rt / V['wide'] + .5) * ww, (.5 - (p[..., 2] - L['cz']) / L['tall']) * h], -1)
        # depth picture from points spread over every triangle
        h2, w2 = h // 2, ww // 2; z = np.full((h2, w2), -9., np.float32); q3 = P[vis]; q3 = q3[(np.cross(q3[:, 1] - q3[:, 0], q3[:, 2] - q3[:, 0]) @ d) != 0]; s = px(q3) / 2; size = np.linalg.norm(s - np.roll(s, 1, 1), axis=2).max(1); dep = q3 @ d
        for k in (2, 4, 8, 16, 32, 64, 128, 256):
            j = np.where((size <= k) & (size > (k / 2 if k > 2 else 0)))[0]; g1 = np.linspace(0, 1, int(k * 1.3) + 2); uu, vv = np.meshgrid(g1, g1); o = uu + vv <= 1.0001; bb = np.stack([1 - uu[o] - vv[o], uu[o], vv[o]], -1)
            for c in range(0, len(j), max(1, 4000000 // len(bb))): J = j[c:c + max(1, 4000000 // len(bb))]; xy = np.einsum('tkc,bk->tbc', s[J], bb).reshape(-1, 2); zz = np.einsum('tk,bk->tb', dep[J], bb).ravel(); xi, yi = xy[:, 0].astype(int), xy[:, 1].astype(int); o2 = (xi >= 0) & (xi < w2) & (yi >= 0) & (yi < h2); np.maximum.at(z, (yi[o2], xi[o2]), zz[o2])
        z = np.maximum(z, np.where(z < -5, cv2.erode(cv2.dilate(z, np.ones((3, 3))), np.ones((3, 3))), z)); z = cv2.resize(z, (ww, h), interpolation=cv2.INTER_NEAREST); body = (z > -5).astype(np.uint8)
        # the picture may have shifted a few pixels: find out where everything went
        ga, gr = [np.clip(lum(cv2.GaussianBlur(c, (0, 0), 2)) * 255, 0, 255).astype(np.uint8) for c in (a, r)]; ga = np.clip(ga.astype(float) + (np.median(gr[body == 0]) - np.median(ga[body == 0])), 0, 255).astype(np.uint8); f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setFinestScale(2); fl = f.calc(gr, ga, None); near = cv2.dilate(body, np.ones((31, 31))).astype(np.float32); sg = h / 110; fl = np.stack([cv2.GaussianBlur(fl[..., c] * near, (0, 0), sg) / (cv2.GaussianBlur(near, (0, 0), sg) + 1e-3) for c in (0, 1)], -1); lim = h / 90; fl = np.clip(fl, -lim, lim)
        X, Y = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(h, dtype=np.float32)); a2 = cv2.remap(a, X + fl[..., 0].astype(np.float32), Y + fl[..., 1].astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        jump = (cv2.dilate(z, np.ones((3, 3))) - cv2.erode(z, np.ones((3, 3)))) > .035; dist = cv2.distanceTransform((~jump & (body > 0)).astype(np.uint8), cv2.DIST_L2, 5); solid = ss(h / 700, h / 220, dist).astype(np.float32)
        s = px(pos).astype(np.float32); near_ = lambda im, how=cv2.INTER_LINEAR: cv2.remap(im, s[:, 0].reshape(-1, 1), s[:, 1].reshape(-1, 1), how, borderMode=cv2.BORDER_CONSTANT, borderValue=0).reshape(len(s), *im.shape[2:]) if len(s) < 32000 else np.concatenate([cv2.remap(im, s[c:c + 32000, 0].reshape(-1, 1), s[c:c + 32000, 1].reshape(-1, 1), how, borderMode=cv2.BORDER_CONSTANT, borderValue=0).reshape(-1, *im.shape[2:]) for c in range(0, len(s), 32000)])
        seen = (pos @ d) > near_(z, cv2.INTER_NEAREST) - .016; k = ss(.12, .85, nor @ d) ** 2 * seen * near_(solid)
        if pic == 'head': k *= ss(0, ww * .06, s[:, 0]) * ss(0, ww * .06, ww - s[:, 0]) * ss(0, h * .16, h - s[:, 1]) * ss(0, h * .03, s[:, 1])
        rr = near_(r); o = k > .5; k = k * (1 - ss(.15, .30, np.abs(rr * np.median(org[o] / np.maximum(rr[o], .02), 0) - org).max(1))) if o.sum() > 500 else k  # another colour means another garment lies in front
        k = k.astype(np.float32); acc_ += near_(a2) * k[:, None]; W_ += k; o = k > .5; shade.append((pic, V['a'], round(float(np.abs(fl[body > 0]).mean()), 1), np.median(org[o] / np.maximum(near_(r)[o], .02), 0) if o.sum() > 500 else None))
    k = ss(.0, .25, W_) if pic == 'head' else np.ones_like(W_); c = acc_ / np.maximum(W_, 1e-5)[:, None]; acc = np.where(W_[:, None] > 0, acc * (1 - k[:, None]) + c * k[:, None], acc) if pic == 'head' else c; W = np.maximum(W * (1 - k), W_) if pic == 'head' else W_
gain = np.median([lum(s[3]) for s in shade if s[3] is not None]); acc = np.clip(acc * gain, 0, 1); conf = ss(.01, .22, W)
# ----- places no camera saw take the colour of the closest similar place -----
good = np.where(conf > .9)[0]; rng = np.random.default_rng(1); pick = rng.choice(good, min(len(good), 60000), replace=False); feat = lambda i: np.concatenate([pos[i], nor[i] * .02, org[i] * 1.1, (skin[i] * .6 + coat[i] * 1.2 + eyes[i] * 1.8)[:, None]], 1); bad = np.where(conf < .999)[0]; step = np.zeros((S, S), bool); step[::3, ::3] = True; few = bad[step[on][bad]]; dd, ix = cKDTree(feat(pick)).query(feat(few), k=6, eps=.4, workers=2); w8 = 1 / (dd + .004) ** 2; w8 /= w8.sum(1, keepdims=True); c1 = (acc[pick][ix] * w8[..., None]).sum(1); l1 = (org[pick][ix] * w8[..., None]).sum(1); ys, xs = np.nonzero(on); _, near1 = cKDTree(np.stack([ys[few], xs[few]], 1)).query(np.stack([ys[bad], xs[bad]], 1), workers=2); fillc = c1[near1]; lo8 = l1[near1]; fillc *= np.clip(lum(org[bad]) / np.maximum(lum(lo8), .02), .6, 1.4)[:, None]; col = acc.copy(); k = conf[bad][:, None]; col[bad] = acc[bad] * k + fillc * (1 - k)
if coat.any(): m = np.median(col[coat], 0); col[coat] = np.clip(.80 * (np.maximum(col[coat], 1e-3) / m) ** .85, 0, 1)  # the game dyes jackets itself, so they have to be colourless here
im = np.zeros((S, S, 3), np.float32); im[on] = col; full = on.copy()
for _ in range(10):  # colour runs on a little past the edges, against seams
    k = np.ones((3, 3), np.float32); s = cv2.filter2D(im * full[..., None], -1, k); c = cv2.filter2D(full.astype(np.float32), -1, k); e = ~full & (c > 0); im[e] = s[e] / c[e][:, None]; full |= e
im[~full] = col.mean(0); sv = lambda a, f, q: cv2.imwrite(f, (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])
# fine relief of the weave and the pores
nm = rd(f'{OUT}/hd/folk/{n}_n.webp') if len(sys.argv) < 7 else rd(sys.argv[6]); s1 = nm.shape[0]; l = lum(cv2.resize(im, (s1, s1), interpolation=cv2.INTER_AREA)); hi_ = l - cv2.GaussianBlur(l, (0, 0), 2.5); sk = cv2.resize((lambda q: (q.__setitem__(on, skin), q)[1])(np.zeros((S, S), np.float32)), (s1, s1)); k = 2.6 * (1 - .55 * sk); v = nm * 2 - 1; v[..., 0] -= np.gradient(hi_, axis=1) * k * 3; v[..., 1] += np.gradient(hi_, axis=0) * k * 3; v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-6
sv(im, f'{OUT}/hd/folk/{n}.webp', 87); sv(cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA), f'{OUT}/folk/{n}.webp', 86); sv(v * .5 + .5, f'{OUT}/hd/folk/{n}_n.webp', 88)
print(n, 'covered', round(float((conf > .5).mean()), 2), 'gain', round(float(gain), 2), 'shift px', [(s[0], s[1], s[2]) for s in shade])

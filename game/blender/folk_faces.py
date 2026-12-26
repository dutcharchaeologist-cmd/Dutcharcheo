"""Another face, and other colours of clothing, for a person of the game: a see-through layer that the game lays over the atlas (see LOOKS in js/models.js).
Usage: python folk_faces.py <name> <letter> <views folder> <photo/folk> <assets/tex> <atlas before folk_photo.py> <its _n>     needs photo/folk/<name>-<letter>_head.webp"""
import sys, os, shutil, subprocess, tempfile, numpy as np, cv2
n, k, VW, AI, OUT, OA, ON = sys.argv[1:8]; here = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); S = 1536
for d in ('ai', 'tex/folk', 'tex/hd/folk'): os.makedirs(f'{T}/{d}')
shutil.copy(f'{AI}/{n}_body.webp', f'{T}/ai/'); shutil.copy(f'{AI}/{n}-{k}_head.webp', f'{T}/ai/{n}_head.webp')
print(subprocess.run([sys.executable, f'{here}/folk_photo.py', n, VW, f'{T}/ai', f'{T}/tex', OA, ON, f'{T}/m.npz'], capture_output=True, text=True).stdout.strip()[:160])
rd = lambda f: cv2.imread(f)[..., ::-1].astype(np.float32) / 255; A, B = rd(f'{OUT}/hd/folk/{n}.webp'), rd(f'{T}/tex/hd/folk/{n}.webp'); g = np.load(f'{T}/m.npz'); on = g['on']; full = lambda v, z=0: (lambda q: (q.__setitem__(on, v), q)[1])(np.full((S, S), z, np.float32)); skin, Z, coat = full(g['skin']) > .5, full(g['z'], -9), full(g['coat']) > .5
lab = lambda c: cv2.cvtColor(c.astype(np.float32), cv2.COLOR_RGB2Lab); hexc = lambda h: lab(np.array([[[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]]], np.float32))[0, 0]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); neck = {'woman1': 1.36, 'woman2': 1.36}.get(n, 1.46)
head = skin & (Z > neck); use = head.copy(); C = A.copy(); C[head] = B[head]
# hands and legs get the tone of the new face
cheek = head & (np.abs(A - np.median(A[head], 0)).max(1 if A.ndim < 3 else 2) < .16); tone = np.median(B[cheek], 0) / np.median(A[cheek], 0)
if np.abs(tone - 1).max() > .22: rest = skin & ~head; C[rest] = np.clip(A[rest] ** (1 / .92 if tone.mean() < 1 else 1) * tone, 0, 1); use |= rest
# clothes: [height from, to, colour now, new colour, how far around it]
DYE = {'sailor1-b': [(1.3, 9, '#8e2a26', '#5d584c', 30)], 'sailor1-c': [(1.3, 9, '#8e2a26', '#2f4d63', 30)], 'sailor2-b': [(1.5, 9, '#3a2f26', '#4d4130', 16)], 'captain-b': [(1.5, 9, '#8f1d22', '#b88a2e', 30)], 'guide-b': [(.75, 1.62, '#4d5634', '#5c3c28', 20)], 'wright-b': [(1.5, 9, '#3c5674', '#6a3a30', 20)],
  'woman1-b': [(0, 1.1, '#7a2425', '#3f4833', 30), (.95, 1.6, '#33557e', '#7d5a35', 26)], 'woman1-c': [(0, 1.1, '#7a2425', '#7a5a2e', 30), (.95, 1.6, '#33557e', '#6d2a2c', 26)], 'woman2-b': [(0, 1.1, '#243d5c', '#3f3a38', 24), (.95, 1.6, '#3c2530', '#33343a', 14)], 'woman2-c': [(0, 1.1, '#243d5c', '#6d3f33', 24), (.95, 1.6, '#3c2530', '#3e5648', 14)]}
for lo, hi, now, new, far in DYE.get(f'{n}-{k}', []):
    reg = ~skin & ~coat & (Z > lo) & (Z < hi); L = lab(C); a, b = hexc(now), hexc(new); w = reg * (1 - ss(far * .7, far * 1.3, np.hypot(L[..., 1] - a[1], L[..., 2] - a[2]))) * (1 - ss(28, 48, np.abs(L[..., 0] - a[0]))); q = w > .5; print('  dye', now, '->', new, round(float(q.sum() / max(1, reg.sum())), 2), 'median now', np.median(L[q], 0).round() if q.any() else None, 'wanted', a.round())
    m = np.median(L[q], 0) if q.any() else a; N = L.copy(); N[..., 0] = np.clip(L[..., 0] * np.clip(b[0] / max(m[0], 4), .5, 2.6), 0, 98); N[..., 1] = b[1] + (L[..., 1] - m[1]) * .5; N[..., 2] = b[2] + (L[..., 2] - m[2]) * .5; R = np.clip(cv2.cvtColor(N, cv2.COLOR_Lab2RGB), 0, 1); C = C * (1 - w[..., None]) + R * w[..., None]; use |= w > .02
use = cv2.dilate(use.astype(np.uint8), np.ones((3, 3))) > 0; f = use & on; 
for _ in range(5):  # a little past the edges, against seams
    o = np.ones((3, 3), np.float32); s = cv2.filter2D(C * f[..., None], -1, o); c = cv2.filter2D(f.astype(np.float32), -1, o); e = ~f & (c > 0) & ~on; C[e] = s[e] / c[e][:, None]; f |= e
im = np.dstack([np.where(f[..., None], C, 0), f.astype(np.float32)]); im[..., :3] *= im[..., 3:]; im = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA); im[..., :3] /= np.maximum(im[..., 3:], 1e-3); os.makedirs(f'{OUT}/folk', exist_ok=True)
cv2.imwrite(f'{OUT}/folk/{n}-{k}.webp', (np.clip(im, 0, 1)[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84]); shutil.rmtree(T); print(n, k, 'tone', tone.round(2), 'part', round(float(f.mean()), 2), os.path.getsize(f'{OUT}/folk/{n}-{k}.webp') // 1024, 'KB')

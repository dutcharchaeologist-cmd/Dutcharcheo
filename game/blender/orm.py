"""Roughness and shade maps for the tiling pictures, made from the colour and relief that are already there.
Usage: python orm.py <hd texture folder>   writes <name>_r.webp: red = shade in the grooves, green = roughness, blue = metal"""
import sys, numpy as np
from PIL import Image, ImageFilter
D = sys.argv[1]
# name: (roughness of clean high parts, extra in grooves and pale worn parts)
R = dict(brick=(.80, .20), brickY=(.80, .20), cloth=(.86, .14), cobble=(.52, .46), deck=(.58, .40), grass=(.80, .2), plaster=(.80, .2), sand=(.86, .14), thatch=(.88, .12), tiles=(.42, .45), wood=(.46, .46))
blur = lambda a, r: np.asarray(Image.fromarray((np.clip(np.pad(a, r * 2, mode='wrap'), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float)[r * 2:-r * 2, r * 2:-r * 2] / 255
for n, (r0, r1) in R.items():
    c = np.asarray(Image.open(f'{D}/{n}.webp').convert('RGB').resize((512, 512), Image.LANCZOS), float) / 255; m = np.asarray(Image.open(f'{D}/{n}_n.webp').convert('RGB').resize((512, 512), Image.LANCZOS), float) / 255
    l = c.mean(2); hi = l - blur(l, 14); steep = np.hypot(m[..., 0] - .5, m[..., 1] - .5) * 2; groove = np.clip(-hi * 3.2, 0, 1); fine = blur(steep, 3); k = np.clip(groove * .75 + fine * .7 + (l - np.median(l)) * .9 + .10, 0, 1); rough = np.clip(r0 + r1 * k, .04, 1); ao = np.clip(1 - groove * .85 - fine * .25, .25, 1)
    Image.fromarray((np.stack([ao, rough, np.zeros_like(ao)], 2) * 255 + .5).astype(np.uint8)).save(f'{D}/{n}_r.webp', quality=82, method=5); print(n, 'rough %.2f-%.2f' % tuple(np.percentile(rough, [5, 95])), 'ao %.2f' % ao.mean())

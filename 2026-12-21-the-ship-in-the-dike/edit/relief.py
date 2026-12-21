#!/usr/bin/env python3
"""Cinematografische reliëfkaarten uit AHN (dtm 0,5 m, PDOK WCS, CC0).
Schrijft edit/build/assets/img/relief_{region,nl}.jpg + relief_*_below.png (alles onder NAP)
en edit/build/relief.json met pixelposities van plaatsen.
Kleuren: donker petrol (water), gedempt grasgroen, warme aarde, gebroken wit; amber als accent (in de compositie)."""
import json, os, math
import numpy as np, tifffile
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
D = os.path.join(EP, 'media/data')
OUT = os.path.join(HERE, 'build/assets/img')


def wgs2rd(lat, lon):  # benadering (Schreutelkamp & Strang van Hees), < 1 m
    dphi = 0.36 * (lat - 52.15517440); dlam = 0.36 * (lon - 5.38720621)
    x = 155000 + 190094.945 * dlam - 11832.228 * dphi * dlam - 114.221 * dphi**2 * dlam - 32.391 * dlam**3 \
        - 0.705 * dphi - 2.340 * dphi**3 * dlam - 0.608 * dphi * dlam**3 - 0.008 * dlam**2 + 0.148 * dphi**2 * dlam**3
    y = 463000 + 309056.544 * dphi + 3638.893 * dlam**2 + 73.077 * dphi**2 - 157.984 * dphi * dlam**2 \
        + 59.788 * dphi**3 + 0.433 * dlam - 6.439 * dphi**2 * dlam**2 - 0.032 * dphi * dlam + 0.092 * dlam**4 - 0.054 * dphi * dlam**4
    return x, y


PLACES = {'Nieuwerkerk aan den IJssel': (51.966, 4.615), 'Ouderkerk aan den IJssel': (51.934, 4.635),
          'Rotterdam': (51.922, 4.479), 'Gouda': (52.012, 4.711), 'Krimpen aan den IJssel': (51.916, 4.596),
          'Zuidplaspolder': (52.000, 4.600), 'Groenendijk (monument)': (51.9536, 4.6411),
          'Amsterdam': (52.373, 4.893), 'Haarlem': (52.381, 4.636), 'Spaarndam': (52.410, 4.682),
          'The Hague': (52.078, 4.300), 'Zierikzee': (51.650, 3.918), 'Utrecht': (52.091, 5.122),
          'Moordrecht': (51.987, 4.669), 'Capelle aan den IJssel': (51.929, 4.578)}


def lerp(c1, c2, t):
    return c1 + (c2 - c1) * t[..., None]


def render(src, bbox, name, px_m, sun_az=315, sun_alt=28, zfac=6.0, crop16x9=True, neighbours=None):
    a = tifffile.imread(os.path.join(D, src)).astype(np.float64)
    water = ~(a < 1e30)
    z = np.where(water, np.nan, a)
    # gaten opvullen voor schaduwberekening
    zf = np.where(water, -1.5, z)
    from scipy.ndimage import gaussian_filter
    zf = gaussian_filter(zf, 0.8)
    gy, gx = np.gradient(zf * zfac, px_m)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(360 - sun_az + 90), math.radians(sun_alt)
    hs = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    hs = np.clip(hs, 0, 1)
    # hypsometrische kleuren
    C = {k: np.array(v, float) / 255 for k, v in dict(
        deep=(28, 50, 52), low=(74, 92, 60), mid=(104, 112, 70), high=(150, 128, 88), top=(205, 186, 150),
        water=(22, 44, 50), watersh=(40, 70, 76)).items()}
    zz = np.nan_to_num(z, nan=0)
    col = np.zeros(z.shape + (3,))
    t = np.clip((zz + 7) / 5, 0, 1); col = lerp(C['deep'], C['low'], t)
    t = np.clip((zz + 2) / 2.5, 0, 1); col = np.where((zz > -2)[..., None], lerp(C['low'], C['mid'], t), col)
    t = np.clip((zz - 0.5) / 4, 0, 1); col = np.where((zz > 0.5)[..., None], lerp(C['mid'], C['high'], t), col)
    t = np.clip((zz - 4.5) / 15, 0, 1); col = np.where((zz > 4.5)[..., None], lerp(C['high'], C['top'], t), col)
    shade = (0.35 + 0.95 * hs)[..., None]
    rgb = col * shade
    # water: donker petrol met lichte glans richting zon
    rng = np.random.default_rng(3)
    sheen = np.array(Image.fromarray((rng.random(z.shape) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))) / 255
    wcol = lerp(C['water'], C['watersh'], np.clip(sheen * 1.6 - .3, 0, 1))
    rgb = np.where(water[..., None], wcol, rgb)
    if neighbours is not None:
        rgb = np.where((water & neighbours)[..., None], np.array([0.20, 0.20, 0.17]) * (0.8 + 0.2 * sheen[..., None]), rgb)
    # atmosferische diepte: zacht vignet + lichte warmte linksboven (zonzijde)
    h, w = z.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    rgb *= (1 - 0.35 * np.clip(r - .45, 0, 1))[..., None]
    warm = np.clip(1 - np.hypot(xx / w, yy / h) * 1.4, 0, 1)[..., None]
    rgb = rgb + warm * np.array([0.06, 0.035, 0.0])
    # papier/korrel-textuur
    grain = rng.normal(0, 0.018, z.shape)[..., None]
    rgb = np.clip(rgb + grain, 0, 1)
    img = Image.fromarray((rgb * 255).astype(np.uint8))
    below = ((zz < 0) & ~water)
    ov = np.zeros((h, w, 4), np.uint8)
    dep = np.clip(-zz / 6.5, 0, 1)
    ov[below, 0] = 70; ov[below, 1] = 170; ov[below, 2] = 180
    ov[..., 3] = np.where(below, (60 + 150 * dep).astype(np.uint8), 0)  # onder NAP: petrol-cyaan, dieper = sterker
    ovi = Image.fromarray(ov).filter(ImageFilter.GaussianBlur(0.6))
    # crop naar 16:9 rond centrum
    if crop16x9:
        ch = int(w * 9 / 16)
        if ch <= h:
            top = (h - ch) // 2; box = (0, top, w, top + ch)
        else:
            cw = int(h * 16 / 9); left = (w - cw) // 2; box = (left, 0, left + cw, h)
        img = img.crop(box); ovi = ovi.crop(box)
    else:
        box = (0, 0, w, h)
    img.save(os.path.join(OUT, f'relief_{name}.jpg'), quality=92)
    ovi.save(os.path.join(OUT, f'relief_{name}_below.png'))
    x0, y0, x1, y1 = bbox
    sx, sy = (x1 - x0) / w, (y1 - y0) / h
    pl = {}
    for n, (la, lo) in PLACES.items():
        X, Y = wgs2rd(la, lo)
        px, py = (X - x0) / sx - box[0], (y1 - Y) / sy - box[1]
        if 0 <= px < box[2] - box[0] and 0 <= py < box[3] - box[1]:
            pl[n] = [round(px / (box[2] - box[0]), 4), round(py / (box[3] - box[1]), 4)]
    stats = {'min': float(np.nanpercentile(z, 0.5)), 'below_frac': float(below.mean() / max(1e-9, (~water).mean()))}
    return {'size': [box[2] - box[0], box[3] - box[1]], 'm_per_px': sx, 'places': pl, 'stats': stats}


if __name__ == '__main__':
    from PIL import ImageDraw
    ne = json.load(open('/tmp/claude-0/s/503179471392/scratchpad/ne.geojson'))
    mask = Image.new('L', (1620, 1920), 0); dr = ImageDraw.Draw(mask)
    x0, y0, x1, y1 = (10000, 300000, 280000, 620000)
    for f in ne['features']:
        if f['properties']['ADMIN'] not in ('Belgium', 'Germany', 'France', 'Luxembourg'): continue
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            r = p[0]
            if not any(2 < c[0] < 8.5 and 49.5 < c[1] < 54 for c in r): continue
            pts = []
            for lo, la in r:
                if not (0 < lo < 10 and 48 < la < 55): continue
                X, Y = wgs2rd(la, lo); pts.append(((X - x0) / 166.6667, (y1 - Y) / 166.6667))
            if len(pts) > 2: dr.polygon(pts, fill=255)
    nb = np.array(mask) > 0
    meta = {'region': render('ahn_region.tif', (84000, 428000, 114000, 452000), 'region', 12.0),
            'nl': render('ahn_nl.tif', (10000, 300000, 280000, 620000), 'nl', 166.7, zfac=10, crop16x9=False, neighbours=nb)}
    json.dump(meta, open(os.path.join(HERE, 'build/relief.json'), 'w'), indent=1)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'places'} for k, v in meta.items()}))
    print(meta['region']['places'])

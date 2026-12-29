#!/usr/bin/env python3
"""Open the user's for_claude.zip (made by the Get Images file) so you can SEE every picture.

  python3 review_images.py for_claude.zip      # -> images/ (review copies, same names as on the user's PC),
                                                #    review/sheet_01.jpg ... (look at every sheet), a text summary
  python3 review_images.py credits project.json # -> credits.txt for the pictures the edit really uses

The review copies are max 1920 px (documents 2400). The user's PC keeps the full-size files with the same names,
and images/_sizes.json tells the engine their real size, so your stills look like the final render.
"""
import sys, os, json, zipfile, shutil

IMG = 'images'


def font(size):
    from PIL import ImageFont
    for f in ('DejaVuSans.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'Arial.ttf'):
        try: return ImageFont.truetype(f, size)
        except Exception: pass
    try: return ImageFont.load_default(size=size)
    except Exception: return ImageFont.load_default()


def review(zpath):
    from PIL import Image, ImageDraw
    os.makedirs(IMG, exist_ok=True); os.makedirs('review', exist_ok=True)
    man = None
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            base = os.path.basename(info.filename)
            if not base or info.is_dir() or '__MACOSX' in info.filename: continue
            if base == 'manifest.json': man = json.loads(z.read(info)); continue
            if not base.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): continue
            with z.open(info) as src, open(os.path.join(IMG, base), 'wb') as dst: shutil.copyfileobj(src, dst)
    if not man:
        print('No manifest.json in the zip: these pictures were not made by the Get Images file. They still work; check each licence yourself.')
        man = {'images': [{'file': f, 'slot': os.path.splitext(f)[0], 'what': '', 'license': 'unknown: check', 'title': f}
                          for f in sorted(os.listdir(IMG)) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))], 'missing': []}
    # merge with an earlier upload (the user may send a second zip with extra pictures)
    old = os.path.join(IMG, '_manifest.json')
    if os.path.exists(old):
        prev = json.load(open(old)); have = {m['file'] for m in man['images']}
        man['images'] = [m for m in prev.get('images', []) if m['file'] not in have] + man['images']
    json.dump(man, open(old, 'w'), indent=1)
    sizes = {}
    for m in man['images']:
        p = os.path.join(IMG, m['file'])
        if m.get('width'): sizes[m['file']] = [m['width'], m['height']]
        elif os.path.exists(p):
            with Image.open(p) as im: sizes[m['file']] = list(im.size)
    json.dump(sizes, open(os.path.join(IMG, '_sizes.json'), 'w'))
    # contact sheets: 12 per sheet, big enough to judge faces and documents
    items = sorted((m for m in man['images'] if os.path.exists(os.path.join(IMG, m['file']))), key=lambda m: m['file'])
    TW, TH, LH, COLS, ROWS = 560, 380, 58, 4, 3; f1, f2 = font(19), font(16)
    for s in range(0, len(items), COLS * ROWS):
        chunk = items[s:s + COLS * ROWS]; rows = (len(chunk) + COLS - 1) // COLS
        sheet = Image.new('RGB', (COLS * (TW + 8) + 8, rows * (TH + LH + 8) + 8), (24, 22, 20)); d = ImageDraw.Draw(sheet)
        for k, m in enumerate(chunk):
            x, y = 8 + (k % COLS) * (TW + 8), 8 + (k // COLS) * (TH + LH + 8)
            try:
                with Image.open(os.path.join(IMG, m['file'])) as im:
                    im = im.convert('RGB'); im.thumbnail((TW, TH)); sheet.paste(im, (x + (TW - im.width) // 2, y + (TH - im.height) // 2))
            except Exception: d.text((x + 10, y + 10), 'cannot open', fill=(255, 80, 80), font=f1)
            w, h = sizes.get(m['file'], ['?', '?'])
            d.text((x + 4, y + TH + 4), m['file'], fill=(255, 225, 0), font=f1)
            d.text((x + 4, y + TH + 30), f"{w}x{h}  {str(m.get('license', ''))[:34]}", fill=(200, 200, 200), font=f2)
        out = f'review/sheet_{s // (COLS * ROWS) + 1:02d}.jpg'; sheet.save(out, quality=86); print('sheet:', out)
    print(f"\n{len(items)} pictures for {len({m['slot'] for m in items})} slots. Look at EVERY sheet before planning the edit.")
    for m in items:
        w, h = sizes.get(m['file'], ['?', '?'])
        print(f"- {m['file']} | wanted: {m.get('what', '')[:60]} | file: {str(m.get('title', '')).replace('File:', '')[:70]} | {w}x{h} | {m.get('license', '')}"
              + (f" | {str(m.get('date', '')).split(' date QS')[0]}" if m.get('date') else '') + (f"\n    {m['desc'][:160]}" if m.get('desc') else ''))
    if man.get('missing'):
        print('\nNOT FOUND (plan a Claude-made scene there, or ask for one exact file):')
        for x in man['missing']: print(f"- {x['slot']}: {x.get('what', '')}")


def credits(proj):
    p = json.load(open(proj, encoding='utf-8')); man = json.load(open(os.path.join(IMG, '_manifest.json')))
    used = set()
    for s in p.get('scenes', []):
        if s.get('img'): used.add(s['img'])
        for it in s.get('items', []) or []:
            if it.get('img'): used.add(it['img'])
    tb = p.get('thumbnail') or {}
    for n in (tb.get('img'), tb.get('img2'), (tb.get('portrait') or {}).get('img')):
        if n: used.add(n)
    lines, check = [], []
    for m in sorted(man['images'], key=lambda m: m['file']):
        if m['file'] not in used: continue
        if 'by hand' in str(m.get('license', '')) or 'unknown' in str(m.get('license', '')): check.append(m['file'])
        who = m.get('artist') or m.get('credit') or 'Unknown author'
        lines.append(f"\"{str(m.get('title', m['file'])).replace('File:', '')}\" by {who}, {m.get('license', '')}" + (f", via Wikimedia Commons ({m['page']})" if m.get('page') else ''))
    open('credits.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
    missing = sorted(used - {m['file'] for m in man['images']})
    if missing: print('\nNot in the manifest (check these):', ', '.join(missing))
    if check: print('\nAdded by hand, ask the user where they come from and the licence:', ', '.join(check))


if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    if sys.argv[1] == 'credits': credits(sys.argv[2])
    else: review(sys.argv[1])

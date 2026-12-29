#!/usr/bin/env python3
"""Build the one-file PC render kit for a project.

usage: python3 build_kit.py project.json OUT.html [--images images]
The HTML holds the engine, fonts, map data and the scene plan. The viewer opens it in Chrome or Edge,
picks the voiceover + images folder (+ optional music), chooses 1080p or 4K and renders on their own computer.
"""
import sys, os, json, base64

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, 'lib')


def main():
    proj_file, out = sys.argv[1], sys.argv[2]
    project = json.load(open(proj_file, encoding='utf-8'))
    imgdir = sys.argv[sys.argv.index('--images') + 1] if '--images' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(proj_file)), 'images')
    sz = os.path.join(imgdir, '_sizes.json')
    if not project.get('imageSizes') and os.path.exists(sz): project['imageSizes'] = json.load(open(sz))  # real sizes on the user's PC
    tpl = open(os.path.join(HERE, 'kit_template.html'), encoding='utf-8').read()
    libs = '\n'.join(open(os.path.join(LIB, f), encoding='utf-8').read() for f in ['d3-array.min.js', 'd3-geo.min.js', 'topojson-client.min.js', 'mp4-muxer.js'])
    fonts = {}
    for key, f in {'eb4': 'eb-garamond-latin-400-normal', 'eb6': 'eb-garamond-latin-600-normal', 'eb7': 'eb-garamond-latin-700-normal', 'ebi': 'eb-garamond-latin-400-italic',
                   'cp4': 'courier-prime-latin-400-normal', 'cp7': 'courier-prime-latin-700-normal', 'in5': 'inter-latin-500-normal', 'in7': 'inter-latin-700-normal', 'ant': 'anton-latin-400-normal'}.items():
        fonts[key] = base64.b64encode(open(os.path.join(LIB, 'fonts', f + '.woff2'), 'rb').read()).decode()
    needs_map = any(s.get('type') == 'map' for s in project.get('scenes', [])) or bool((project.get('thumbnail') or {}).get('map'))
    world = open(os.path.join(LIB, 'countries-50m.json'), encoding='utf-8').read() if needs_map else 'null'
    close = any(s.get('type') == 'map' and any((v.get('span') or 99) < 14 for v in s.get('views', [])) for s in project.get('scenes', [])) or ((project.get('thumbnail') or {}).get('map') or {}).get('span', 99) < 14
    world10 = open(os.path.join(LIB, 'countries-10m.json'), encoding='utf-8').read() if close else 'null'  # detailed coastline only when a map zooms in close
    imgs = set()
    for s in project.get('scenes', []):
        if s.get('img'): imgs.add(s['img'])
        for it in s.get('items', []) or []:
            if it.get('img'): imgs.add(it['img'])
    esc = lambda s: s.replace('</', '<\\/')
    title = project.get('title', 'Documentary').replace('<', '&lt;')
    html = (tpl.replace('/*__LIBS__*/', esc(libs))
               .replace('/*__ENGINE__*/', esc(open(os.path.join(HERE, 'engine.js'), encoding='utf-8').read()))
               .replace('/*__PROJECT__*/null', esc(json.dumps(project, ensure_ascii=False)))
               .replace('/*__WORLD__*/null', world)
               .replace('/*__WORLD10__*/null', world10)
               .replace('/*__FONTS__*/{}', json.dumps(fonts))
               .replace('__TITLE__', title)
               .replace('__VOICE__', os.path.basename(project.get('voice', 'your voiceover')))
               .replace('__NIMG__', str(len(imgs))))
    open(out, 'w', encoding='utf-8').write(html)
    print(f'Render kit: {out} ({os.path.getsize(out) / 1e6:.1f} MB), {len(imgs)} images needed')


if __name__ == '__main__':
    main()

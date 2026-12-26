#!/usr/bin/env python3
"""Check project.json before any render. Fix every ERROR, and every WARN you can.
usage: python3 check_project.py project.json [--images DIR] [--words words.json]
"""
import sys, os, json, re

HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = {'photo', 'prints', 'document', 'quote', 'map', 'chapter', 'date', 'counter', 'statement', 'title',
         'timeline', 'board', 'transcript', 'headline', 'bars'}
REAL = {'photo': 1.0, 'prints': 1.0, 'document': 1.0}  # share of a scene that counts as real archive image
TAGS = {'banner', 'name', 'datetag', 'stamp', 'note', 'counter', 'doccard'}
THEMES = {'tda', 'umber', 'navy', 'teal', 'ash', 'oxblood'}


def arg(name, default=None):
    return sys.argv[sys.argv.index('--' + name) + 1] if '--' + name in sys.argv else default


def main():
    p = json.load(open(sys.argv[1], encoding='utf-8'))
    img_dir, words_file = arg('images'), arg('words')
    errs, warns = [], []
    E = lambda m: errs.append(m)
    Wn = lambda m: warns.append(m)
    names = {g['properties']['name'].lower() for g in json.load(open(os.path.join(HERE, 'lib', 'countries-50m.json')))['objects']['countries']['geometries']}
    sc = p.get('scenes', [])
    dur = p.get('duration')
    if not sc: E('no scenes'); return report(errs, warns, p)
    if not dur: E('duration missing')
    if p.get('theme') not in THEMES: E(f"theme must be one of {sorted(THEMES)}")
    words = json.load(open(words_file)) if words_file else None
    if words:
        last = words['words'][-1]['e']
        if dur and dur < last + 1.0: E(f'duration {dur} ends too soon after the last word ({last:.2f}); use {last + 1.5:.1f}')
        if p.get('voiceDuration') and abs(p['voiceDuration'] - words['duration']) > 0.2: Wn('voiceDuration differs from words.json duration')
    # timeline
    if abs(sc[0]['start']) > 0.01: E('first scene must start at 0')
    for i, s in enumerate(sc):
        tag = f"scene {i} ({s.get('type')} {s.get('start')}-{s.get('end')})"
        if s.get('type') not in TYPES: E(f"{tag}: unknown type"); continue
        if s['end'] <= s['start']: E(f'{tag}: end before start')
        if i and abs(s['start'] - sc[i - 1]['end']) > 0.05: E(f'{tag}: gap/overlap with the scene before ({sc[i-1]["end"]} -> {s["start"]})')
        L = s['end'] - s['start']
        if L < 1.5 and s.get('type') != 'chapter': Wn(f'{tag}: very short ({L:.1f}s)')
        lim = 14 if s['type'] in ('map', 'document', 'quote', 'timeline', 'board', 'transcript', 'headline') else 9 if s['type'] == 'bars' else 7.5
        if L > lim: Wn(f'{tag}: {L:.1f}s is long for a {s["type"]} scene (max ~{lim}s): split it')
        for key in ('img',):
            if s.get(key): check_img(s[key], img_dir, tag, E)
        for it in s.get('items', []) or []:
            if s['type'] == 'prints' or it.get('img'): check_img(it.get('img'), img_dir, tag, E)
            if it.get('caption') and len(it['caption']) > 34: Wn(f"{tag}: caption too long: {it['caption']}")
            if it.get('at') is not None and not (s['start'] - 0.01 <= it['at'] <= s['end'] - 0.4): E(f'{tag}: print at {it["at"]} outside the scene')
        if s['type'] == 'prints' and not (1 <= len(s.get('items', [])) <= 4): E(f'{tag}: prints needs 1-4 items')
        if s['type'] == 'document':
            if not s.get('highlights'): Wn(f'{tag}: document without highlights')
            for h in s.get('highlights', []):
                r = h.get('rect', [])
                if len(r) != 4 or not all(0 <= v <= 1 for v in r) or r[2] <= r[0] or r[3] <= r[1]: E(f'{tag}: bad highlight rect {r}')
                if not (s['start'] <= h.get('at', -1) <= s['end'] - 0.5): E(f'{tag}: highlight at {h.get("at")} outside the scene')
        if s['type'] == 'map':
            for v in s.get('views', []):
                if v.get('span', 99) < 2.5: Wn(f'{tag}: span {v["span"]} is tighter than the map detail (min 2.5; for a town use a point + callout, then cut to a photo)')
            for f in s.get('fills', []):
                for c in [f['country']] if isinstance(f.get('country'), str) else f.get('country', []):
                    if c.lower() not in names: E(f'{tag}: country "{c}" not in the map. Close names: {close(c, names)}')
            for o in s.get('outlines', []):
                if o['country'].lower() not in names: E(f'{tag}: outline country "{o["country"]}" not in the map. Close: {close(o["country"], names)}')
            if not any(s.get(k) for k in ('fills', 'labels', 'points', 'routes', 'arrows', 'units', 'callout', 'outlines')): Wn(f'{tag}: empty map (nothing happens on it)')
        if s['type'] == 'statement' and len(s.get('text', '').split()) > 14: Wn(f'{tag}: statement over 14 words')
        if s['type'] == 'timeline':
            ev = s.get('events', [])
            if not (2 <= len(ev) <= 6): E(f'{tag}: timeline needs 2-6 events')
            for e in ev:
                if not e.get('date') or not e.get('text'): E(f'{tag}: every timeline event needs date + text')
                if len(str(e.get('text', ''))) > 60: Wn(f"{tag}: timeline text too long: {e.get('text')}")
                if e.get('at') is not None and not (s['start'] - 0.01 <= e['at'] <= s['end'] - 0.5): E(f'{tag}: event at {e["at"]} outside the scene')
        if s['type'] == 'board':
            its = s.get('items', [])
            if not (1 <= len(its) <= 5): E(f'{tag}: board needs 1-5 items')
            for it in its:
                if not it.get('img') and not it.get('text'): E(f'{tag}: board item needs img or text')
                if it.get('text') and len(it['text']) > 60: Wn(f"{tag}: board note too long: {it['text']}")
                if it.get('at') is not None and not (s['start'] - 0.01 <= it['at'] <= s['end'] - 0.4): E(f'{tag}: board item at {it["at"]} outside the scene')
            for lk in s.get('links', []):
                if not (0 <= lk.get('from', -1) < len(its) and 0 <= lk.get('to', -1) < len(its)): E(f'{tag}: link {lk} points to a missing item')
                if not (s['start'] <= lk.get('at', -1) <= s['end'] - 0.4): E(f'{tag}: link at {lk.get("at")} outside the scene')
            if s.get('zoom') and not (0 <= s['zoom'].get('item', -1) < len(its)): E(f'{tag}: zoom item missing')
        if s['type'] == 'transcript':
            n = len(str(s.get('text', '')).split())
            if not n: E(f'{tag}: transcript has no text')
            if n > 60: Wn(f'{tag}: transcript over 60 words: show only the key lines')
            if s.get('style', 'telegram') not in ('telegram', 'letter', 'report'): E(f'{tag}: style must be telegram, letter or report')
        if s['type'] == 'headline':
            if not s.get('paper') or not s.get('date') or not s.get('lines'): E(f'{tag}: headline needs paper, date and lines (the REAL headline words)')
            if len(s.get('lines', [])) > 3: E(f'{tag}: headline max 3 lines')
            if s.get('img'): check_img(s['img'], img_dir, tag, E)
        if s['type'] == 'bars':
            its = s.get('items', [])
            if not (2 <= len(its) <= 4): E(f'{tag}: bars needs 2-4 items')
            if any(not isinstance(it.get('value'), (int, float)) for it in its): E(f'{tag}: every bar needs a number value')
            if not s.get('source'): Wn(f'{tag}: bars without a source line')
        if s['type'] == 'quote' and len(s.get('text', '').split()) > 45: Wn(f'{tag}: quote over 45 words')
        for g in s.get('tags', []) or []:
            if g.get('type') not in TAGS: E(f'{tag}: unknown tag {g.get("type")}'); continue
            if not (s['start'] - 0.01 <= g.get('at', -1) <= s['end'] - 0.3): E(f'{tag}: {g["type"]} at {g.get("at")} outside the scene')
            if g['type'] == 'banner' and (len(str(g.get('text', '')).split()) > 7 or len(str(g.get('text', ''))) > 42): Wn(f'{tag}: banner too long: {g.get("text")}')
            if g['type'] == 'name' and len(str(g.get('text', ''))) > 32: Wn(f'{tag}: name tag too long')
    if abs(sc[-1]['end'] - (dur or 0)) > 0.05: E(f'last scene must end at duration ({sc[-1]["end"]} vs {dur})')
    # variety + dead air
    for i in range(2, len(sc)):
        if sc[i]['type'] == sc[i - 1]['type'] == sc[i - 2]['type']: Wn(f'3 {sc[i]["type"]} scenes in a row at {sc[i-2]["start"]:.1f}s: mix it up')
    ev = sorted(event_times(sc))
    for a, b in zip(ev, ev[1:]):
        if b - a > 6.0: Wn(f'nothing new on screen from {a:.1f}s to {b:.1f}s ({b - a:.1f}s): add a tag, a highlight, a map event or split the scene')
    flashes = sum(1 for s in sc if s.get('trans') == 'flash'); stamps = sum(1 for s in sc for g in s.get('tags', []) or [] if g.get('type') == 'stamp')
    if flashes > 2: Wn(f'{flashes} flash transitions (max 2)')
    if stamps > 2: Wn(f'{stamps} stamps (max 2)')
    image_rules(sc, dur or sc[-1]['end'], Wn)
    for f in p.get('sfxFiles', []) or []:
        if not f.get('file') or f.get('at') is None or not (0 <= f['at'] < (dur or 0)): E(f'sfxFiles entry needs file + at inside the video: {f}')
    if words:
        for snt in words['sentences']:
            if re.match(r'chapter\b', snt['text'], re.I) and not any(s['type'] == 'chapter' and abs(s['start'] - snt['s']) < 1.2 for s in sc):
                Wn(f'spoken chapter line at {snt["s"]:.1f}s has no chapter card starting there')
    report(errs, warns, p)


def event_times(sc):
    ev = []
    for s in sc:
        ev.append(s['start'])
        for g in s.get('tags', []) or []: ev.append(g.get('at', s['start']))
        for h in s.get('highlights', []) or []: ev.append(h.get('at', s['start']))
        for it in s.get('items', []) or []: ev.append(it.get('at', s['start']))
        for k in ('fills', 'labels', 'points', 'routes', 'arrows', 'units', 'outlines'):
            for x in s.get(k, []) or []: ev.append(x.get('at', s['start']))
        for v in s.get('views', []) or []: ev.append(v.get('at', s['start']))
        if s.get('callout'): ev.append(s['callout'].get('at', s['start']))
        if s.get('colorAt') is not None: ev.append(s['colorAt'])
        if s.get('zoomAt') is not None: ev.append(s['zoomAt'])
        if s.get('circle'): ev.append(s['circle'].get('at', s['start']))
        for e in s.get('events', []) or []: ev.append(e.get('at', s['start']))
        for k in s.get('path', []) or []: ev.append(k.get('at', s['start']))
        for pu in ([s['punch']] if isinstance(s.get('punch'), dict) else s.get('punch') or []): ev.append(pu.get('at', s['start']))
        for lk in s.get('links', []) or []: ev.append(lk.get('at', s['start']))
        if s.get('zoom'): ev.append(s['zoom'].get('at', s['start']))
        if s.get('type') == 'transcript':  # typing counts as constant motion
            ev.extend(x / 2 for x in range(int(s['start'] * 2), int(s['end'] * 2)))
        if s.get('type') == 'headline':
            a0 = s.get('at', s['start'] + 0.9); ev.extend(a0 + i * 0.45 for i in range(len(s.get('lines', []))))
    ev.append(sc[-1]['end'])
    return ev


def scene_images(s):
    out = [s['img']] if s.get('img') else []
    return out + [it['img'] for it in s.get('items', []) or [] if it.get('img')]


def real_share(s):
    if s['type'] in REAL: return REAL[s['type']]
    if s['type'] == 'board':
        its = s.get('items', []) or [{}]; return 0.8 * sum(1 for i in its if i.get('img')) / len(its)
    if s['type'] == 'headline' and s.get('img'): return 0.3
    return 0.0


def image_rules(sc, dur, Wn):
    """The hybrid rule: about half the screen time is real archive images, the rest Claude-made scenes."""
    real = sum((s['end'] - s['start']) * real_share(s) for s in sc)
    share = real / max(1, dur)
    hook = [s for s in sc if s['start'] < 30]
    hook_real = sum((min(s['end'], 30) - s['start']) * real_share(s) for s in hook) / max(1, min(30, dur))
    uses = {}
    for s in sc:
        for n in dict.fromkeys(scene_images(s)): uses.setdefault(n, []).append(s['start'])
    run, longest, at = 0, (0, 0), 0
    for s in sc:
        if real_share(s) >= 0.5: run = 0; continue
        if run == 0: at = s['start']
        run += s['end'] - s['start']
        if run > longest[0]: longest = (run, at)
    if dur > 90:
        if share < 0.40: Wn(f'only {share:.0%} of the video is real images (target 45-60%): swap some Claude-made scenes for photos, prints or documents')
        if share > 0.70: Wn(f'{share:.0%} real images (target 45-60%): add timelines, boards, maps or bars between the photos')
        if hook_real < 0.5: Wn(f'the hook (first 30 s) is only {hook_real:.0%} real images: open on the strongest real photo or document (target ~70%)')
        if longest[0] > 15.5: Wn(f'{longest[0]:.0f}s without a real image from {longest[1]:.1f}s (max ~15 s): bring a photo or document back')
    for n, ts in uses.items():
        if len(ts) > 3: Wn(f'"{n}" is used {len(ts)} times (max 3)')
        for a, b in zip(ts, ts[1:]):
            if 0 < b - a < 40: Wn(f'"{n}" comes back after only {b - a:.0f}s ({a:.0f}s and {b:.0f}s): wait ~1 min or use another image'); break
    print(f'Real images: {len(uses)} different, {sum(len(v) for v in uses.values())} uses, {share:.0%} of screen time (target 45-60%), hook {hook_real:.0%}')


def check_img(name, d, tag, E):
    if not name: E(f'{tag}: image name missing'); return
    if d and not os.path.exists(os.path.join(d, name)):
        low = {f.lower(): f for f in os.listdir(d)}
        E(f'{tag}: image "{name}" not found' + (f' (did you mean "{low[name.lower()]}"?)' if name.lower() in low else ''))


def close(c, names):
    c = c.lower()
    hits = [n for n in names if c[:4] in n or n[:4] in c]
    return ', '.join(sorted(hits)[:6]) or 'see the map list'


def report(errs, warns, p):
    for e in errs: print('ERROR:', e)
    for w in warns: print('WARN: ', w)
    n = len(p.get('scenes', []))
    print(f"{'OK' if not errs else 'FIX ERRORS'}: {n} scenes, {p.get('duration', 0):.1f}s, {len(errs)} errors, {len(warns)} warnings")
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()

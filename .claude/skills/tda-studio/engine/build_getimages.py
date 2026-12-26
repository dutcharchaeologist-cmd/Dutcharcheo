#!/usr/bin/env python3
"""Build the one-click "Get Images" file for the user (their browser searches Wikimedia Commons and
downloads every picture into one folder, so nothing has to reach Wikimedia from this chat).

usage: python3 build_getimages.py images_plan.json "Get Images - <title>.html"

images_plan.json:
{"title": "Titanic: The Lifeboats Nobody Filled", "slug": "titanic_lifeboats",
 "images": [
   {"name": "03_rostron", "what": "Captain Arthur Rostron, portrait", "kind": "portrait",
    "files": ["File:Arthur Henry Rostron.jpg"], "query": "Arthur Rostron captain portrait"},
   {"name": "07_carpathia_pier", "what": "Carpathia arriving at Pier 54, New York 1912", "kind": "photo",
    "query": "Carpathia New York April 1912", "count": 2},
   {"name": "12_wreck_commissioner", "what": "Wreck commissioner's report, lifeboat page", "kind": "document",
    "query": "Titanic British Wreck Commissioner report 1912"}]}

name: lowercase letters/digits/_ only, story order (01_, 02_...), no extension. Each picture is saved
as <name>__1.jpg, <name>__2.jpg (one per candidate). kind: photo | portrait | place | document | object.
files: exact Commons file titles you found with web search (best for people and key documents).
query: Commons search words (subject + year + place). count: candidates to download (1-3, default 2).
"""
import sys, json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    plan = json.load(open(sys.argv[1], encoding='utf-8'))
    errs, seen, total = [], set(), 0
    if not plan.get('title') or not plan.get('slug'): errs.append('plan needs "title" and "slug"')
    imgs = plan.get('images') or []
    if not imgs: errs.append('plan has no images')
    for i, it in enumerate(imgs):
        n = it.get('name', '')
        if not re.fullmatch(r'[a-z0-9_]{3,48}', n): errs.append(f'image {i}: bad name "{n}" (lowercase, digits, _ only, no extension)')
        if n in seen: errs.append(f'duplicate name {n}')
        seen.add(n)
        if not it.get('query') and not it.get('files'): errs.append(f'{n}: needs "query" or "files"')
        for f in it.get('files', []) or []:
            if not f.startswith('File:'): errs.append(f'{n}: file titles start with "File:" ({f})')
        c = int(it.get('count') or (min(3, len(it['files'])) if it.get('files') else 2))
        if not 1 <= c <= 3: errs.append(f'{n}: count must be 1-3')
        if it.get('kind', 'photo') not in ('photo', 'portrait', 'place', 'document', 'object'): errs.append(f'{n}: unknown kind')
        total += c
    if total > 110: errs.append(f'{total} downloads planned: keep it under ~100 (fewer candidates per picture)')
    if errs:
        for e in errs: print('ERROR:', e)
        sys.exit(1)
    html = open(os.path.join(HERE, 'getimages_template.html'), encoding='utf-8').read()
    data = json.dumps(plan, ensure_ascii=False).replace('</', '<\\/')
    title = re.sub(r'[<>&"]', '', plan['title'])
    html = html.replace('/*__PLAN__*/null', data).replace('__TITLE__', title)
    open(sys.argv[2], 'w', encoding='utf-8').write(html)
    print(f'OK: {sys.argv[2]} ({len(imgs)} pictures, up to {total} downloads, {os.path.getsize(sys.argv[2]) // 1024} KB)')


if __name__ == '__main__':
    main()

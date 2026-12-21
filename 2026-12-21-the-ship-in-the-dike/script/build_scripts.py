#!/usr/bin/env python3
"""Bouw Script-EN.txt (schoon) en Voiceover-v4.txt (met ElevenLabs-tags) uit Script-EN-regie.md."""
import re, os
HERE=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(HERE,'Script-EN-regie.md')).read()
TAGS=r'\[(short pause|slower|serious|reflective|thoughtful|long pause|questioning)\]\s*'
vo=[];clean=[]
for line in s.splitlines():
    if line.startswith('#') or line.startswith('Bronnummers'): continue
    l=re.sub(r'\[ON SCREEN:[^\]]*\]','',line)
    l=re.sub(r'\[PI[^\]]*\]','',l)
    l=re.sub(r'\s*\((?:\d|quote|Parool)[^)]*\)\s*$','',l)
    l=re.sub(r'\s{2,}',' ',l).strip()
    if not l: continue
    vo.append(l)
    c=re.sub(TAGS,'',l).strip()
    if c: clean.append(c)
open(os.path.join(HERE,'Voiceover-v4.txt'),'w').write('\n\n'.join(vo)+'\n')
open(os.path.join(HERE,'Script-EN.txt'),'w').write('\n\n'.join(clean)+'\n')
w=len(' '.join(clean).split())
print(f'words {w}  est {w/167:.2f} min @167wpm (+pauses)')

#!/usr/bin/env python3
"""Check a documentary script before showing it: length, pace, AI-slop words, hook, rhythm.
usage: python3 script_check.py script.txt [--minutes 10]
"""
import sys, re

BANNED = ['delve', 'tapestry', 'testament', 'unravel', 'shrouded', 'enigma', 'enigmatic', 'little did they know', 'in a world where',
          'buckle up', 'journey', 'realm', 'pivotal', 'intricate', 'embark', 'navigate', 'nestled', 'bustling', 'amidst', 'captivating',
          'fascinating', 'intriguing', 'mysterious figure', 'forever changed', 'changed the course of history', 'the rest is history',
          'a stark reminder', "it's important to note", 'it is important to note', "it's worth noting", 'in conclusion', 'ultimately',
          'plays a crucial role', 'serves as', 'a symbol of', 'stands as', 'echoes', 'legacy lives on', 'game-changer', 'game changer',
          'at the end of the day', 'needless to say', 'sent shockwaves', 'rocked the world', 'like never before', 'one thing is certain',
          'dive into', 'not just', "in today's video", 'have you ever wondered', 'what if i told you', 'welcome back']


def main():
    text = open(sys.argv[1], encoding='utf-8').read().strip()
    minutes = float(sys.argv[sys.argv.index('--minutes') + 1]) if '--minutes' in sys.argv else None
    low = text.lower()
    sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    words = text.split()
    problems, notes = [], []
    n = len(words)
    est = n / 150
    notes.append(f'{n} words, about {est:.1f} min at 150 words a minute, {len(sents)} sentences')
    if minutes:
        lo, hi = minutes * 150 * 0.95, minutes * 150 * 1.05
        if not (lo <= n <= hi): problems.append(f'length: {n} words, target {int(lo)}-{int(hi)} for {minutes:g} min')
    lens = [len(s.split()) for s in sents]
    avg = sum(lens) / max(1, len(lens))
    notes.append(f'average sentence {avg:.1f} words (aim 10-14)')
    if avg > 15.5: problems.append(f'sentences too long on average ({avg:.1f} words): split some')
    if avg < 8: problems.append(f'sentences too choppy ({avg:.1f} words): join some')
    for s in sents:
        if len(s.split()) > 28: problems.append(f'long sentence ({len(s.split())} words): "{s[:80]}..."')
    for b in BANNED:
        for m in re.finditer(r'\b' + re.escape(b) + r'\b', low):
            ctx = text[max(0, m.start() - 30): m.end() + 30].replace('\n', ' ')
            problems.append(f'slop word "{b}": ...{ctx}...')
    if '—' in text or ' -- ' in text: problems.append(f'em dashes: {text.count("—") + text.count(" -- ")} (use a period or a comma)')
    if ';' in text: problems.append(f'semicolons: {text.count(";")}')
    q_run = 0
    for s in sents:
        q_run = q_run + 1 if s.endswith('?') else 0
        if q_run >= 2: problems.append(f'two questions in a row: "{s[:70]}"'); q_run = 0
    for i in range(2, len(sents)):
        a, b, c = (x.split()[0].lower().strip(',') for x in sents[i - 2:i + 1])
        if a == b == c: problems.append(f'3 sentences in a row start with "{a}": "{sents[i][:60]}"')
    nx = len(re.findall(r"\bnot\b[^.]{0,40}\.\s+(it was|it's|this was)", low))
    if nx > 2: problems.append(f'"Not X. It was Y." used {nx} times (max 2)')
    first = sents[0] if sents else ''
    if len(first.split()) > 25: problems.append('first sentence is too long for a hook (max 25 words)')
    if not re.search(r'\d|[A-Z][a-z]+', first[1:]): problems.append('first sentence has no date, number or name: make it concrete')
    hook = ' '.join(words[:190]).lower()
    if ' but ' not in hook and 'but ' not in hook[:3]: problems.append('no "but" flip in the first ~75 seconds (hook beat 2)')
    if '?' not in ' '.join(words[:210]): problems.append('no question in the first ~80 seconds (hook beat 4)')
    ch = re.findall(r'\bchapter (one|two|three|four|five|six|seven|eight|nine|ten|\d+)\b', low)
    notes.append(f'{len(ch)} spoken chapter lines')
    if est > 7 and len(ch) < max(2, int(est / 5)): problems.append(f'only {len(ch)} chapters for {est:.0f} minutes (aim one every 3-5 min)')
    for x in notes: print('INFO:', x)
    for x in problems: print('FIX: ', x)
    print('CLEAN' if not problems else f'{len(problems)} things to fix')


if __name__ == '__main__':
    main()

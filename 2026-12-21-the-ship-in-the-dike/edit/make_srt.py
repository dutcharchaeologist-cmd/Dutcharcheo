#!/usr/bin/env python3
"""SRT uit Script-EN.txt (juiste spelling) met tijden van words_master.json (+VO-offset)."""
import json, re, difflib, os
EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OFF = 0.5
W = json.load(open(f'{EP}/audio/words_master.json'))
txt = open(f'{EP}/script/Script-EN.txt').read()
txt = re.sub(r'\[[^\]]*\]', '', txt)
toks = txt.split()
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
NUM = {'1836': ['one', 'thousand', 'eight', 'hundred', 'and', 'thirty-six']}
a = [norm(t) for t in toks]
b = [norm(w[2]) for w in W]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
tt = [None] * len(toks)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        for k in range(i2 - i1): tt[i1 + k] = (W[j1 + k][0], W[j1 + k][1])
    elif j2 > j1:  # vervang/verschil: verdeel tijd evenredig
        s, e = W[j1][0], W[j2 - 1][1]
        n = i2 - i1
        for k in range(n): tt[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
# gaten vullen
for i in range(len(tt)):
    if tt[i] is None:
        p = tt[i - 1] if i else (0, 0)
        tt[i] = (p[1], p[1] + .2)
# cues: breek op zinseinde, ≤ 84 tekens, ≤ 6 s
cues = []; cur = []
def flush():
    if cur:
        cues.append((tt[cur[0]][0] + OFF, tt[cur[-1]][1] + OFF, ' '.join(toks[k] for k in cur)))
for i, t in enumerate(toks):
    if cur:
        line = ' '.join(toks[k] for k in cur + [i])
        if (len(line) > 84 and not (re.search(r'[.?!]$', toks[i]) and len(line) <= 100)) or tt[i][1] - tt[cur[0]][0] > 6.0 or (tt[i][0] - tt[cur[-1]][1] > 0.6):
            cm = [j for j, k in enumerate(cur[:-1]) if toks[k].endswith((',', ';', ':')) and j >= 2]
            if cm and len(cur) - cm[-1] - 1 <= 6:
                rest = cur[cm[-1] + 1:]; cur = cur[:cm[-1] + 1]; flush(); cur = rest
            else:
                flush(); cur = []
    cur.append(i)
    if re.search(r'[.?!]["”’]?$', t) and len(' '.join(toks[k] for k in cur)) > 20:
        flush(); cur = []
flush()
SUBS = [
 ('one thousand, eight hundred and thirty-six', '1,836'), ('one thousand eight hundred and thirty-six', '1,836'),
 ('nineteen fifty-three', '1953'), ('nineteen-oh-three', '1903'), ('nineteen sixty-eight', '1968'),
 ('nineteen seventy-seven', '1977'), ('nineteen seventy-eight', '1978'), ('nineteen fifty-eight', '1958'),
 ('nineteen fifty', '1950'), ('nineteen eighty-three', '1983'), ('eighteen sixty-five', '1865'),
 ('two thousand and nine', '2009'), ('thirty-first of January', '31st of January'), ('twenty-fifth of February', '25th of February'),
 ('eighteen metres', '18 metres'), ('fifteen metres', '15 metres'), ('three metres thirty wide', '3.30 metres wide'),
 ('fifteen-horsepower', '15-horsepower'), ('seven metres', '7 metres'), ('thirty-eight metres', '38 metres'),
 ('forty-four metres', '44 metres'), ('Fifty thousand', '50,000'), ('three million', '3 million'), ('Three million', '3 million'),
 ('About a hundred', 'About 100'), ('forty-seven', '47'), ('seventy-eight', '78'), ('twenty-two-year-old', '22-year-old'),
 ('twenty-two', '22'), ('Twenty-five years', '25 years'), ('fifty-five years', '55 years')]
def numerals(s):
    for a, b in SUBS:
        s = s.replace(a, b)
    return s
def wrap(s):
    if len(s) <= 42: return s
    best = min(range(len(s)), key=lambda k: abs(k - len(s) / 2) if s[k] == ' ' else 999)
    return s[:best] + '\n' + s[best + 1:]
def ts(x):
    ms = int(round(x * 1000)); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
with open(f'{EP}/deliver_srt.tmp', 'w') as f:
    for n, (s, e, t) in enumerate(cues, 1):
        e2 = min(e + 0.25, cues[n][0] - 0.04) if n < len(cues) else e + 1.0
        f.write(f'{n}\n{ts(s)} --> {ts(max(e2, s + 0.8))}\n{wrap(numerals(t))}\n\n')
print(len(cues), 'cues; laatste', cues[-1])

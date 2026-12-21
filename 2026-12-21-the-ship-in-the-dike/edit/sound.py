#!/usr/bin/env python3
"""Originele score + sounddesign (gesynthetiseerd, geen samples van derden).
Schrijft audio/stems/{music,sfx,amb}.wav (48 kHz stereo) op de filmtijdlijn.
Toegevoegd geluid is sounddesign, geen authentieke opname."""
import os, sys, json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(__file__))
import build_film as BF
import shots as SH

SR = 48000
EP = BF.EP
N = int(BF.FILM_END * SR) + SR
rng = np.random.default_rng(1953)
OUT = os.path.join(EP, 'audio/stems')
os.makedirs(OUT, exist_ok=True)

starts = [0.0] + [BF.fr(BF.cue(s['at'])) for s in SH.S[1:]]
ends = starts[1:] + [BF.FILM_END]
def sh_t(i): return starts[i], ends[i]
def T(c): return BF.cue(c, 0.0)   # filmtijd van een VO-cue (exact op het woord)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2):
    return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)


def env(n, a, r, sustain=True):
    e = np.ones(n)
    ai, ri = int(a * SR), int(r * SR)
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e


def add(buf, t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[:N - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    if sig.ndim == 1:
        buf[i:i + len(sig), 0] += sig * gain * l * 1.414
        buf[i:i + len(sig), 1] += sig * gain * r * 1.414
    else:
        buf[i:i + len(sig)] += sig * gain


def hz(note):  # MIDI -> Hz
    return 440 * 2 ** ((note - 69) / 12)


# ------------------------------------------------------------------ MUZIEK
def pad_voice(f, dur, bright=1800):
    """strijkersachtige pad: gedetunede zaagtanden door laagdoorlaat + traag vibrato"""
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for det in (-0.12, 0.0, 0.11):
        ph = 2 * np.pi * np.cumsum(f * 2 ** (det / 12) * (1 + 0.0025 * np.sin(2 * np.pi * 4.6 * t + det * 9))) / SR
        out += 2 * ((ph / (2 * np.pi)) % 1) - 1
    out = lp(out / 3, bright, 2)
    return out


def chord(notes, dur, gain=0.08, a=2.5, r=3.0, bright=1500):
    n = int(dur * SR)
    s = sum(pad_voice(hz(m), dur, bright) for m in notes) / len(notes)
    return s * env(n, a, r) * gain


def pluck(f, dur=3.0, gain=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .12 * np.sin(2 * np.pi * 3.01 * f * t))
    return s * np.exp(-t * 2.2) * env(n, .004, .3) * gain


def thump(dur=.5, f0=55, gain=.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.5 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * gain


music = np.zeros((N, 2))
# progressies (MIDI): Dm, Bb, F, C (laag) en donkere variant
DM, BB, F_, C_ = [50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [48, 55, 60, 64]
GM, A7 = [43, 55, 58, 62], [45, 52, 57, 61]


def progression(t0, t1, seq, step, gain, bright=1400, pan_drift=True):
    t = t0; k = 0
    while t < t1 - 1:
        d = min(step + 3.0, t1 - t + 3.0)
        c = chord(seq[k % len(seq)], d, gain, a=2.2, r=3.0, bright=bright)
        add(music, t, c, 1.0, pan=0.25 * np.sin(k) if pan_drift else 0)
        t += step; k += 1


# 1. hook: drone + losse noten
add(music, 0.3, chord([38, 45], 7.0, 0.07, a=1.5, r=2.0, bright=600))
for k, (tt, m) in enumerate([(0.6, 74), (2.4, 69), (4.2, 72)]):
    add(music, tt, pluck(hz(m)), pan=(-.3, .3, 0)[k])
# 2. spanningspuls tot titel
t_title = sh_t(6)[0]
for tt in np.arange(5.4, t_title, 1.0):
    add(music, tt, thump(f0=48, gain=.22))
add(music, 5.4, chord([38, 45, 50], t_title - 5.4 + 2.5, 0.06, a=2.0, r=2.0, bright=900))
add(music, t_title, chord(DM, 4.5, 0.10, a=0.05, r=3.0, bright=2200))
add(music, t_title, thump(f0=40, gain=.5))
# 3. context + nacht: donkere progressie
t_skip = sh_t(28)[0] if False else T(27)
progression(t_title + 3.0, T(27) - 0.5, [DM, GM, BB, A7], 7.5, 0.055, bright=1100)
# 4. de schipper: warmer
t_man = T(60)
progression(T(27) - 0.5, T(53), [DM, BB, F_, C_], 8.0, 0.05, bright=1300)
# 5. vanaf "the question of how": pulse die versnelt tot de dreun
t_thud = T((66, 4)) - 0.35  # "heard the thud" — dreun op 'thud'
t_swing = T(64)
progression(T(53), t_swing, [DM, A7], 6.0, 0.05, bright=1500)
tt = T(53); per = 1.0
while tt < t_swing:
    add(music, tt, thump(f0=50, gain=.16)); tt += per; per = max(.55, per * .985)
add(music, t_swing, chord([38, 45, 50, 53, 57], T(66) - t_swing + .2, 0.075, a=1.0, r=0.15, bright=2600))
tt = t_swing
while tt < T(66) - 0.6:
    add(music, tt, thump(f0=50, gain=.2)); tt += .45
# stilte vanaf T(66) tot na de dreun; daarna nasleep
t_after = T(69)
progression(t_after, T(72) - .2, [F_, C_, DM], 6.0, 0.05, bright=1200)
# 6. de omkering (Ouderkerk): lage, open kwinten, één klok-noot
add(music, T(72) - .2, chord([33, 40], T(78) - T(72) + 3, 0.075, a=.4, r=3, bright=500))
add(music, T(73), pluck(hz(57), 5, .10), pan=.2)
progression(T(78), T(86), [BB, F_, C_, DM], 7.0, 0.05, bright=1300)
# 7. het getal: zwevend
progression(T(86), T(104), [GM, DM, BB, A7], 7.0, 0.045, bright=1100)
# 8. de legende: hogere register, lichter
progression(T(104), T(118), [[62, 69, 74], [58, 65, 70], [65, 69, 72], [60, 67, 72]], 6.5, 0.04, bright=2400)
for k, tt in enumerate(np.arange(T(104), T(118), 3.25)):
    add(music, tt, pluck(hz([74, 69, 72, 67][k % 4]), 2.5, .06), pan=(-.4, .4)[k % 2])
# 9. Deltawerken + payoff: opbouw naar oplossing
progression(T(118), T(122), [BB, C_], 4.0, 0.05, bright=1600)
add(music, T(122) - .3, chord([38, 45], T(130) - T(122) + 1, 0.06, a=.8, r=1.0, bright=700))
for k, tt in enumerate([T(124), T(125), T(126), T(127)]):
    add(music, tt, pluck(hz([62, 65, 69, 74][k]), 3, .09), pan=(-.3, -.1, .1, .3)[k])
add(music, T(130), chord([41, 48, 53, 57, 60], 9.5, 0.10, a=1.2, r=4.0, bright=2000))
add(music, T(130) + 6.5, chord([46, 53, 58, 62, 65], BF.FILM_END - T(130) - 6.5, 0.07, a=2.5, r=5.0, bright=1600))

# ------------------------------------------------------------------ SFX
sfx = np.zeros((N, 2))
amb = np.zeros((N, 2))


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def projector_run(dur, gain=.035):
    n = int(dur * SR); t = np.arange(n) / SR
    clicks = (np.sin(2 * np.pi * 24 * t) > .985).astype(float)
    clicks = lp(clicks, 2500) * 6
    whirr = bp(noise(dur), 300, 1800) * (0.6 + .4 * np.sin(2 * np.pi * 24 * t))
    return (clicks + whirr * .5) * gain * env(n, .15, .3)


def click(gain=.25):
    return hp(noise(.03), 1500) * np.exp(-np.arange(int(.03 * SR)) / SR * 150) * gain


def paper(gain=.10):
    d = .55; n = int(d * SR); t = np.arange(n) / SR
    s = bp(noise(d), 1800, 7000) * (np.abs(np.sin(2 * np.pi * 7 * t)) ** 2) * np.exp(-t * 4)
    return s * gain


def bell(f=392.0, dur=6.0, gain=.12):
    n = int(dur * SR); t = np.arange(n) / SR
    parts = [(.5, 1.0, 1.0), (1.0, .7, .8), (1.19, .5, 1.2), (1.5, .4, 1.6), (2.0, .3, 2.0), (2.66, .2, 2.6)]
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dcy) for r, a, dcy in parts)
    return s * env(n, .002, .5) * gain


def water(dur, gain=.06, lo=200, hi=2500):
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(noise(dur), lo, hi) * (0.75 + .25 * np.sin(2 * np.pi * .23 * t) * np.sin(2 * np.pi * .07 * t + 1))
    return s * gain * env(n, .6, .8)


def wind(dur, gain=.04):
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(noise(dur), 150, 900) * (0.5 + .5 * np.sin(2 * np.pi * .11 * t) ** 2)
    return s * gain * env(n, 1.0, 1.5)


def tick(gain=.12):
    d = .05; t = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 120) * gain


def boom(gain=.9):
    d = 3.0; n = int(d * SR); t = np.arange(n) / SR
    f = 42 * (1 + 2.2 * np.exp(-t * 18))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    s += lp(noise(d), 300) * np.exp(-t * 6) * .6
    wood = bp(noise(.4), 120, 900) * np.exp(-np.arange(int(.4 * SR)) / SR * 14) * .8
    s[:len(wood)] += wood
    return s * gain


# projector bij de start en bij de cut naar het echte schip
add(sfx, 0.0, projector_run(1.2, .05))
add(sfx, sh_t(2)[0] - .05, click(.35)); add(sfx, sh_t(2)[0] + .16, click(.2))
add(sfx, sh_t(1)[0] + .05, thump(.35, 70, .35))                       # stempel FICTION
add(sfx, BF.cue(130) - .05, click(.35))                                # terugkeer schip
# omgevingsgeluid onder flood-film en storm
for i, s in enumerate(SH.S):
    a, b = sh_t(i)
    L = s['L']
    if L == 'film':
        add(amb, a, projector_run(b - a, .02))
        if s['clip'].startswith(('sch', 'zb')):
            add(amb, a - .25, water(b - a + .6, .07))
        else:
            add(amb, a, wind(b - a + .5, .03))
    if L in ('doc', 'news', 'book'):
        add(sfx, a + .02, paper(.12))
    if L == 'clock':
        for k in range(int((b - a) / 1.0)):
            add(sfx, a + .1 + k, tick(.10 if k % 2 else .13))
    if L == 'stamp':
        pass
    if L == 'map':
        add(sfx, a + .05, paper(.05))
    if s.get('fx') == 'leak':
        add(sfx, a, lp(noise(.6), 900) * np.exp(-np.arange(int(.6 * SR)) / SR * 6) * .08)
# storm en water in de nachtscènes (zacht, onder de stem)
add(amb, T(7) - .4, wind(T(10) - T(7) + .8, .05))
add(amb, T(13) - .3, wind(T(20) - T(13), .035))
add(amb, T(35) + .2, water(T(41) - T(35), .07, 150, 1800))             # bres: water stort de polder in
# kerkklok begint vóór het beeld van de burgemeester
for k in range(5):
    add(sfx, T(20) - 1.2 + k * 1.6, bell(330.0, 5.0, .07 if k else .09), pan=-.2)
# de manoeuvre: motor, dreun, stilte, schroef
add(amb, T(64), lp(noise(T(66) - T(64)), 140) * .10 * env(int((T(66) - T(64)) * SR), .5, .1))
add(sfx, T((66, 4)) - 0.04, boom(.8))                                  # 'thud'
add(amb, T(67), bp(noise(T(69) - T(67)), 80, 600) * .06 * env(int((T(69) - T(67)) * SR), .2, .8))
# tweede doorbraak Ouderkerk
add(amb, T(73) - .3, water(T(76) - T(73), .055, 120, 1400))
# kraan tilt schip: lage metalen kreun
add(sfx, T(92) + .3, bp(noise(1.8), 90, 400) * np.exp(-np.arange(int(1.8 * SR)) / SR * 1.5) * .10)
# einde: projector loopt uit
add(sfx, BF.FILM_END - 2.0, projector_run(2.0, .04))


def save(name, buf):
    buf = buf[:int(BF.FILM_END * SR)]
    pk = np.abs(buf).max()
    if pk > .98:
        buf = buf * (.98 / pk)
    wavfile.write(os.path.join(OUT, name), SR, (buf * 32767).astype(np.int16))
    print(name, f'peak {pk:.2f}')


save('music.wav', music)
save('sfx.wav', sfx)
save('amb.wav', amb)
json.dump({'film_end': BF.FILM_END, 'vo_offset': BF.OFF}, open(os.path.join(OUT, 'timeline.json'), 'w'))

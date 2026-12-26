"""Makes raw recordings ready for the game: trimmed, equally loud, loops without a seam.
Usage: python tools/sounds.py <folder with raw files> <assets/snd>     Needs: numpy scipy soundfile, and ffmpeg.
A loop is written as a repeating signal with a little extra before and after it, because mp3 adds silence at both ends; js/audio.js plays from .1 s to .1 s + its length (LOOPS there)."""
import sys, subprocess, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
RAW, OUT = sys.argv[1:3]; SR = 44100; os.makedirs(OUT, exist_ok=True); only = sys.argv[3:]
def rd(f):
    y, sr = sf.read(f'{RAW}/{f}.wav', always_2d=True); y = y.mean(1); return resample_poly(y, SR, sr) if sr != SR else y
hp = lambda y, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), y); lp = lambda y, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), y)
def soft(y, k):  # presses loud peaks down, so that the rest may be louder
    e = np.sqrt(np.convolve(y ** 2, np.ones(882) / 882, 'same')) + 1e-5; g = (e / np.percentile(e, 60)) ** -k; return y * np.convolve(np.minimum(g, 3), np.ones(441) / 441, 'same')
def save(n, y, peak=None, rms=None, kb=64, rate=32000):
    y = y * (peak / np.abs(y).max() if peak else rms / np.sqrt((y ** 2).mean())); y = np.tanh(y * 1.02) if np.abs(y).max() > .97 else y; t = f'/tmp/{n}.wav'; sf.write(t, y.astype(np.float32), SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t, '-ac', '1', '-ar', str(rate), '-b:a', f'{kb}k', f'{OUT}/{n}.mp3'], check=True); os.remove(t); print(f'{n:12s} {len(y) / SR:5.2f}s {os.path.getsize(f"{OUT}/{n}.mp3") // 1024} KB')
def shot(n, f, a=0, b=None, fade=.25, peak=.95, eq=None, slow=None, **k):
    if only and n not in only: return
    y = rd(f); y = resample_poly(y, *slow) if slow else y; y = y[int(a * SR):int(b * SR) if b else None].copy(); y = eq(y) if eq else y; i = min(len(y), 40); y[:i] *= np.linspace(0, 1, i); m = int(fade * SR); y[-m:] *= np.linspace(1, 0, m) ** 1.5; save(n, y, peak=peak, **k)
def loop(n, f, a, b, x=.9, rms=.1, eq=None, k=.0, **o):  # from a to b seconds; the last x seconds melt into the beginning
    if only and n not in only: return
    y = rd(f); y = eq(y) if eq else y; y = soft(y, k) if k else y; y = y[int(a * SR):int(b * SR)]; m = int(x * SR); L = len(y) - m; t = np.linspace(0, 1, m); w = y[:L].copy(); w[:m] = y[:m] * np.sin(t * np.pi / 2) + y[L:] * np.cos(t * np.pi / 2); save(n, np.concatenate([w[-int(.1 * SR):], w, w[:int(.2 * SR)]]), rms=rms, **o); print('   loop', round(L / SR, 3))
crack = lambda y: y + .9 * hp(y, 1400) * np.exp(-np.arange(len(y)) / SR * 6)  # a little more bite at the start of a shot
# Cannon shots. A small speaker cannot play the deep boom, so every shot also needs a loud crack and a body between 200 and 4000 Hz: that comes from a recording
# in the public domain (tools/raw/cannon-nps.mp3, U.S. National Park Service, soundbible.com/909), lower and longer for the larger guns, over the deep new ones.
def slower(y, k): n = int(len(y) * k); return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y)
def gun(n, k, deep=None, g=.8, echo=(), T=2.8, at=0):
    if only and n not in only: return
    a = slower(rd('cannon-nps'), k); y = np.zeros(int(T * SR)); m = min(len(a), len(y)); y[:m] += a[:m] / np.abs(a).max()
    if deep: b = rd(deep)[int(at * SR):]; m = min(len(b), len(y)); y[:m] += g * b[:m] / np.abs(b).max()
    d = y.copy()
    for t, v, f in echo: q = int(t * SR); y[q:] += v * lp(d, f)[:len(y) - q]
    y = np.tanh(y * 1.7); y[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR)) ** 1.5; save(n, y, peak=.97, kb=80, rate=44100)
gun('cannon1', 1, 'cannon1', .55, T=2.4); gun('cannon2', 1.22, 'cannon2', .8, [(.34, .16, 2600)], 2.9, .19); gun('cannon3', 1.42, 'cannon3', .8, [(.42, .30, 2200), (.95, .22, 1500), (1.6, .14, 1000)], 4.8)
shot('sword-clash', 'clash2', 0, 1, .3, .85, kb=80, rate=44100); shot('sword-hit', 'sword-hit2', 0, .6, .2, .9, kb=80, rate=44100); 
shot('sword-whoosh', 'sword-whoosh', .45, .74, .04, .85, kb=80, rate=44100, eq=None, slow=(5, 4))
shot('gull1', 'gull1', 0, 1.8, .2, .8); shot('gull2', 'gull2', 0, 2.4, .2, .8); punch = lambda y: np.tanh(2.2 * (y + .9 * hp(np.tanh(9 * lp(y, 500)), 260)))  # overtones, so that a small speaker lets you hear a deep sound too
shot('thunder', 'thunder', 0, 5, 1.8, .95, eq=punch); shot('bell', 'bell', .38, 4, 1.4, .8); shot('cheer', 'cheer', 0, 2.4, .5, .85); shot('pistol', 'pistol2', .55, 1.6, .4, .95, eq=lambda y: np.tanh(3 * crack(y)))
loop('gulls', 'gulls', .1, 9, 1.2, .1); loop('storm', 'storm', .1, 9, 1.4, .16); loop('rain', 'rain', .1, 6, .9, .1, kb=56); loop('waves', 'waves', .3, 8, 1.2, .09, k=.35); loop('creak', 'creak2', .1, 7, 1.0, .1); loop('tavern', 'tavern', .1, 10, 1.4, .1); loop('fire', 'fire', .2, 6, .8, .06, k=.55); loop('under', 'under', .2, 7, 1.2, .12, eq=lambda y: hp(y, 45))
if not only or 'steps' in only:  # single steps out of a walk
    y = rd('steps-stone'); e = np.convolve(np.abs(hp(y, 200)), np.ones(441) / 441, 'same'); on = []; i = 0
    while i < len(e):
        if e[i] > e.max() * .30: on.append(i); i += int(.42 * SR)
        else: i += 1
    print('steps at', [round(q / SR, 2) for q in on])
    for j, q in enumerate(on[:4]): z = y[max(0, q - 700):q + int(.30 * SR)].copy(); z[-5000:] *= np.linspace(1, 0, 5000); save(f'step-stone{j + 1}', z, peak=.7, kb=56)

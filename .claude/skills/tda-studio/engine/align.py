#!/usr/bin/env python3
"""Time every word of the script in the voiceover (offline, free).

usage: python3 align.py VOICE.mp3 SCRIPT.txt words.json
needs: pip install pocketsphinx imageio-ffmpeg   (both come from PyPI, so they work on Claude's free plan)

Output words.json: {"duration": sec, "words": [{"w": "Saratoga,", "s": 1.23, "e": 1.71}, ...],
                    "sentences": [{"i": 0, "text": "...", "s": 0.4, "e": 5.2}], "matched": 0.87}
Every script word gets a time: recognised words keep their real time, the rest are spread
between their neighbours. "matched" under 0.6 means the voice and the script don't match: check the files.
"""
import sys, json, re, subprocess, difflib, io, os

NUM = {0: 'zero', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten',
       11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 16: 'sixteen', 17: 'seventeen', 18: 'eighteen',
       19: 'nineteen', 20: 'twenty', 30: 'thirty', 40: 'forty', 50: 'fifty', 60: 'sixty', 70: 'seventy', 80: 'eighty', 90: 'ninety'}


def say_num(n):
    if n < 21 or (n < 100 and n % 10 == 0): return NUM[n]
    if n < 100: return NUM[n // 10 * 10] + ' ' + NUM[n % 10]
    if n < 1000: return NUM[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + say_num(n % 100))
    if 1100 <= n < 2000 and n % 100 != 0: return say_num(n // 100) + ' ' + say_num(n % 100)  # years: nineteen fourteen
    if 2000 <= n < 2010: return 'two thousand' + ('' if n == 2000 else ' ' + NUM[n - 2000])
    if n < 1000000: return say_num(n // 1000) + ' thousand' + ('' if n % 1000 == 0 else ' ' + say_num(n % 1000))
    return str(n)


def norm_tokens(word):
    w = word.lower().replace('’', "'")
    w = re.sub(r"[^a-z0-9']+", ' ', w).strip()
    out = []
    for p in w.split():
        if p.isdigit() and len(p) < 7: out += say_num(int(p)).split()
        else: out.append(p.strip("'"))
    return [x for x in out if x]


def ffmpeg():
    if os.environ.get('FFMPEG'): return os.environ['FFMPEG']
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True); return 'ffmpeg'
    except Exception:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()


def read_pcm16k(voice):
    """16 kHz mono 16-bit PCM. Uses ffmpeg if there is one; plain WAV files also work without it."""
    try:
        return subprocess.run([ffmpeg(), '-v', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    except Exception:
        import wave, array
        w = wave.open(voice, 'rb'); n, ch, sr, sw = w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth()
        if sw != 2: raise SystemExit('Could not read the voiceover. Please export it as a 16-bit WAV file and upload it again.')
        a = array.array('h', w.readframes(n)); mono = a[::ch]
        step = sr / 16000.0; out = array.array('h', (mono[int(i * step)] for i in range(int(len(mono) / step))))
        return out.tobytes()


def fallback(words, raw, duration, out):
    """No speech recogniser available: find the spoken stretches by loudness and spread the sentences over them by length."""
    import array
    a = array.array('h'); a.frombytes(raw); hop = 160  # 10 ms
    en = [sum(abs(x) for x in a[i:i + hop]) / hop for i in range(0, len(a) - hop, hop)]
    thr = max(200.0, sorted(en)[int(len(en) * 0.3)] * 2.5) if en else 300
    speech = [e > thr for e in en]
    t0 = next((i for i, v in enumerate(speech) if v), 0) * 0.01
    t1 = (len(speech) - next((i for i, v in enumerate(reversed(speech)) if v), 0)) * 0.01
    total = sum(len(w) + 2 for w in words) or 1; t = t0; res = []
    for w in words:
        d = (t1 - t0) * (len(w) + 2) / total; res.append({'w': w, 's': round(t, 3), 'e': round(t + d * 0.92, 3)}); t += d
    # pauses (>= 0.22 s of quiet) = where sentences most likely start; snap each sentence start to the nearest one
    pauses, run = [], 0
    for i, v in enumerate(speech):
        if not v: run += 1
        else:
            if run >= 22: pauses.append(i * 0.01)
            run = 0
    bounds = [0]
    for i, w in enumerate(words[:-1]):
        if re.search(r'[.!?]["”’)]*$', w): bounds.append(i + 1)
    snapped = {}
    for b in bounds[1:]:
        est = res[b]['s']; near = [q for q in pauses if abs(q - est) < 2.5]
        if near: snapped[b] = min(near, key=lambda q: abs(q - est))
    keys = [0] + sorted(snapped) + [len(words)]
    times = {0: t0, len(words): t1}; times.update(snapped)
    for a0, b0 in zip(keys, keys[1:]):  # re-spread words inside each snapped stretch
        ta, tb = times[a0], times[b0]; tot = sum(len(words[i]) + 2 for i in range(a0, b0)) or 1; tt = ta
        for i in range(a0, b0):
            d = (tb - ta) * (len(words[i]) + 2) / tot; res[i] = {'w': words[i], 's': round(tt, 3), 'e': round(tt + d * 0.9, 3)}; tt += d
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if re.search(r'[.!?]["”’)]*$', w) or i == len(words) - 1:
            sents.append({'i': len(sents), 'text': ' '.join(words[j] for j in cur), 's': res[cur[0]]['s'], 'e': res[cur[-1]]['e'], 'w0': cur[0], 'w1': cur[-1]}); cur = []
    json.dump({'duration': round(duration, 3), 'matched': 0, 'estimated': True, 'words': res, 'sentences': sents}, open(out, 'w'), indent=1)
    print(f'ESTIMATED timing (no speech recogniser here): {len(words)} words over {t1 - t0:.1f} s of speech. Check the stills closely; sync can be off by a second or two.')


def main():
    voice, script_file, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(script_file, encoding='utf-8').read()
    words = text.split()
    raw = read_pcm16k(voice)
    duration = len(raw) / 32000.0
    try:
        from pocketsphinx import Decoder, Segmenter
    except ImportError:
        return fallback(words, raw, duration, out)
    seg, dec = Segmenter(sample_rate=16000), Decoder(samprate=16000)
    heard = []  # (token, start, end)
    for sp in seg.segment(io.BytesIO(raw)):
        dec.start_utt(); dec.process_raw(sp.pcm, full_utt=True); dec.end_utt()
        fr = dec.config['frate']
        for s in dec.seg():
            w = s.word.split('(')[0]
            if w.startswith('<') or w.startswith('['): continue
            heard.append((w.lower(), sp.start_time + s.start_frame / fr, sp.start_time + (s.end_frame + 1) / fr))
    # script tokens (numbers spelled out), remembering which script word each token belongs to
    toks, owner = [], []
    for i, w in enumerate(words):
        for t in norm_tokens(w): toks.append(t); owner.append(i)
    sm = difflib.SequenceMatcher(None, toks, [h[0] for h in heard], autojunk=False)
    ts = [None] * len(toks)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): ts[a + k] = (heard[b + k][1], heard[b + k][2])
    matched = sum(1 for x in ts if x) / max(1, len(ts))
    # word-level times
    W = [[None, None] for _ in words]
    for k, x in enumerate(ts):
        if not x: continue
        i = owner[k]
        W[i][0] = x[0] if W[i][0] is None else min(W[i][0], x[0])
        W[i][1] = x[1] if W[i][1] is None else max(W[i][1], x[1])
    # fill the gaps by spreading words evenly (by letters) between known neighbours
    known = [i for i, w in enumerate(W) if w[0] is not None]
    if not known:
        print('No words recognised. Is the voice file right?'); sys.exit(2)
    def fill(i0, i1, t0, t1):
        idx = list(range(i0, i1)); total = sum(len(words[i]) + 2 for i in idx) or 1; t = t0
        for i in idx:
            d = (t1 - t0) * (len(words[i]) + 2) / total; W[i] = [t, t + d * 0.92]; t += d
    if known[0] > 0: fill(0, known[0], max(0.0, W[known[0]][0] - 0.33 * known[0]), W[known[0]][0])
    for a, b in zip(known, known[1:]):
        if b - a > 1: fill(a + 1, b, W[a][1], W[b][0])
    if known[-1] < len(words) - 1: fill(known[-1] + 1, len(words), W[known[-1]][1], min(duration, W[known[-1]][1] + 0.33 * (len(words) - known[-1])))
    res = [{'w': w, 's': round(W[i][0], 3), 'e': round(W[i][1], 3)} for i, w in enumerate(words)]
    # sentences
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if re.search(r'[.!?]["”’)]*$', w) or i == len(words) - 1:
            sents.append({'i': len(sents), 'text': ' '.join(words[j] for j in cur), 's': res[cur[0]]['s'], 'e': res[cur[-1]]['e'], 'w0': cur[0], 'w1': cur[-1]}); cur = []
    json.dump({'duration': round(duration, 3), 'matched': round(matched, 3), 'words': res, 'sentences': sents}, open(out, 'w'), indent=1)
    print(f'{len(words)} words, {len(sents)} sentences, voice {duration:.1f} s, matched {matched:.0%}')
    if matched < 0.6: print('WARNING: low match. The voiceover may not follow the script, or the audio is noisy.')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Find the voiceover (and optional music) anywhere in a folder, whatever the file is called.
usage: python3 find_media.py <folder> [--words N]     (N = words in the script, to match the length)
Prints every audio/video file with its length, then the best voiceover guess. Never says "missing" without listing where it looked.
"""
import os, sys, json, subprocess

AUDIO = ('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.oga', '.opus', '.flac', '.aif', '.aiff', '.wma', '.mp4', '.mov', '.webm', '.mkv', '.m4v')


def duration(path):
    ff = 'ffprobe'
    try:
        import imageio_ffmpeg; ff = os.path.join(os.path.dirname(imageio_ffmpeg.get_ffmpeg_exe()), 'ffprobe')
        if not os.path.exists(ff): ff = 'ffprobe'
    except Exception: pass
    for cmd in ([ff, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],):
        try: return float(subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip())
        except Exception: pass
    try:  # fallback: ffmpeg prints Duration
        import imageio_ffmpeg, re
        out = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-i', path], capture_output=True, text=True).stderr
        h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', out).groups(); return int(h) * 3600 + int(m) * 60 + float(s)
    except Exception: return None


def main():
    root = sys.argv[1]; words = int(sys.argv[sys.argv.index('--words') + 1]) if '--words' in sys.argv else None
    found, dirs = [], []
    for d, sub, files in os.walk(root):
        sub[:] = [x for x in sub if not x.startswith('.') and x != '__MACOSX']; dirs.append(d)
        for f in files:
            if f.lower().endswith(AUDIO) and not f.startswith('._'):
                p = os.path.join(d, f); found.append({'file': p, 'music': 'music' in f.lower(), 'seconds': duration(p), 'mtime': os.path.getmtime(p)})
    if not found:
        print('NO AUDIO OR VIDEO FILE in', len(dirs), 'folders:', ', '.join(os.path.relpath(x, root) for x in dirs)); sys.exit(1)
    for x in found: print(f"- {os.path.relpath(x['file'], root)}  {('%.1f s' % x['seconds']) if x['seconds'] else '?'}{'  (music)' if x['music'] else ''}")
    voices = [x for x in found if not x['music']]
    target = words / 150 * 60 if words else None
    def score(x):
        if target and x['seconds']: return (0 if abs(x['seconds'] - target) <= 0.25 * target else 1, abs(x['seconds'] - target), -x['mtime'])
        return (0, 0, -x['mtime'])
    voices.sort(key=score)
    music = next((x for x in found if x['music']), None)
    print(json.dumps({'voice': voices[0]['file'] if voices else None, 'voice_seconds': voices[0]['seconds'] if voices else None,
                      'music': music['file'] if music else None, 'other_candidates': [v['file'] for v in voices[1:]]}, indent=1))


if __name__ == '__main__':
    main()

"""Insert a full-frame moving shot into a constant-frame-rate film. Keep base sound."""
import argparse, json, subprocess, math
from fractions import Fraction
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for key in ('base','clip','start','duration','output'):
    p.add_argument(key,type=float if key in ('start','duration') else Path)
a=p.parse_args()
def probe(path):
    r=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration,width,height,avg_frame_rate','-of','json',str(path.resolve())])
    return json.loads(r)['streams'][0]
b,c=probe(a.base),probe(a.clip)
s,d=a.start,a.duration
if not (math.isfinite(s+d) and s>=0 and d>0 and s+d<=float(b['duration'])+.001 and d<=float(c['duration'])+.001):
    p.error('Check clip duration and base timeline')
w,h=b['width'],b['height']
fps=Fraction(b['avg_frame_rate'])
if fps<=0: p.error('Unknown frame rate')
graph=(f'[1:v]trim=duration={d},setpts=PTS-STARTPTS,fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,setpts=PTS+{s}/TB[shot];'
       f"[0:v][shot]overlay=eof_action=pass:enable='gte(t,{s})*lt(t,{s+d})'[v]")
subprocess.run(['ffmpeg','-v','error','-n','-i',str(a.base.resolve()),'-i',str(a.clip.resolve()),'-filter_complex',graph,'-map','[v]','-map','0:a?','-c:a','copy','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output.resolve())],check=True)

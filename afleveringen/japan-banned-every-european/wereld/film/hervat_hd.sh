cd /tmp/claude-0/s/482401277063/scratchpad/japan/werk/wereld/film
pgrep -x -f "bash film_hd.sh" > /dev/null && { echo "loopt al"; exit; }
grep -q HDKLAAR film_hd.log 2>/dev/null && { echo "al klaar"; exit; }
python3 - <<'X'
import os,glob
for d in('frh','uith'):
    for p in sorted(glob.glob(d+'/*.jpg'),key=os.path.getmtime)[-60:]:
        ok=os.path.getsize(p)>2
        if ok:
            with open(p,'rb') as f: f.seek(-2,2);ok=f.read()==b'\xff\xd9'
        if not ok: os.remove(p)
X
rm -f segh/tmp.mp4; nohup setsid bash film_hd.sh >> film_hd.log 2>&1 < /dev/null &
sleep 1; echo gestart

# hervat het renderen na een herstart
cd /tmp/claude-0/s/482401277063/scratchpad/wereld/film
ps aux | grep -q "[b]ash film.sh" && { echo "loopt al"; exit; }
python3 - <<'E'
import os,glob
for d in('fr','uit'):
    for p in sorted(glob.glob(d+'/*.jpg'),key=os.path.getmtime)[-60:]:
        ok=os.path.getsize(p)>2
        if ok:
            with open(p,'rb') as f: f.seek(-2,2);ok=f.read()==b'\xff\xd9'
        if not ok: print('weg',p);os.remove(p)
E
rm -f seg/tmp.mp4
nohup setsid bash film.sh >> film.log 2>&1 < /dev/null &
sleep 1
ps aux | grep -q "[b]ash eind.sh" || nohup setsid bash eind.sh >> eind.log 2>&1 < /dev/null &

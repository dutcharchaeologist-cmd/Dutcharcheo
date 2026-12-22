B=/tmp/claude-0/s/482401277063/scratchpad; cd $B/wereld/film; export NODE_PATH=$(npm root -g); P=../../map3d/v/bin/python; N=15230; S=1200; date -u
for a in $(seq 0 $S $((N-1))); do b=$((a+S)); [ $b -gt $N ] && b=$N; [ -f seg/$(printf %05d $a).mp4 ] && continue
 for poging in 1 2 3; do n=$(python3 -c "import os;print(sum(not os.path.exists('fr/%05d.jpg'%f) for f in range($a,$b)))"); [ "$n" = 0 ] && break; for k in 0 1 2 3; do node render.js fr $k/4/$a/$b 1280 > w$k.log 2>&1 & done; wait; done
 for k in 0 1 2 3; do $P mont4.py uit $k/4/$a/$b > m$k.log 2>&1 & done; wait; mkdir -p seg
 ffmpeg -v error -y -framerate 24 -start_number $a -i uit/%05d.jpg -frames:v $((b-a)) -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -g 48 seg/tmp.mp4 && mv seg/tmp.mp4 seg/$(printf %05d $a).mp4; echo "$a-$b $(date -u +%H:%M:%S) $(ls -la seg/$(printf %05d $a).mp4 | awk '{print $5}')"; done; echo FILMKLAAR

# hele Indonesie-film in Full HD, in stukken van 600 beelden; gaat na een herstart verder waar hij was
# MAXS=seconden: begin na zoveel tijd niet meer aan een nieuw stuk (de rekenmachine slaapt als er niets op de voorgrond loopt)
B=/tmp/claude-0/s/482401277063/scratchpad/indonesie/werk; cd $B/wereld/film; export NODE_PATH=$(npm root -g); P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python; N=18960; S=600; mkdir -p frh uith segh
T0=$(date +%s); pkill -f 'render.js frh' 2>/dev/null; pkill -f 'monti.py frh' 2>/dev/null
for a in $(seq 0 $S $((N-1))); do b=$((a+S)); [ $b -gt $N ] && b=$N; s=$(printf %05d $a); [ -f segh/$s.mp4 ] && continue
 [ $(( $(date +%s)-T0 )) -gt ${MAXS:-9999999} ] && { echo "PAUZE $(date -u +%H:%M:%S)"; exit 0; }
 for poging in 1 2 3 4 5 6; do n=$(python3 -c "import os;print(sum(not os.path.exists('frh/%05d.jpg'%f) for f in range($a,$b)))"); [ "$n" = 0 ] && break; for k in 0 1 2 3 4; do node render.js frh $k/5/$a/$b 1920 > h$k.log 2>&1 & done; wait; done
 for k in 0 1 2 3; do $P ../../tafel/monti.py frh uith $k/4/$a/$b 1920 > hm$k.log 2>&1 & done; wait
 ffmpeg -v error -y -framerate 24 -start_number $a -i uith/%05d.jpg -frames:v $((b-a)) -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -g 48 segh/tmp.mp4 && [ "$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 segh/tmp.mp4)" = $((b-a)) ] && mv segh/tmp.mp4 segh/$s.mp4 && for f in $(seq $a $((b-1))); do g=$(printf %05d $f); rm -f frh/$g.jpg uith/$g.jpg; done; echo "$a-$b $(date -u +%H:%M:%S)"; done
ls segh/[0-9]*.mp4 | sort | sed "s#^segh/#file '#; s#\$#'#" > segh/lijst.txt; [ $(wc -l < segh/lijst.txt) = 32 ] && ffmpeg -v error -y -f concat -safe 0 -i segh/lijst.txt -i ../../tafel/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart ../../../../indonesie-video-fullhd.mp4 && echo HDKLAAR

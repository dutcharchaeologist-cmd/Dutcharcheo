# hele film in Full HD, in stukken van 600 beelden; gaat na een herstart verder
B=WERKMAP; cd $B/wereld/film; export NODE_PATH=$(npm root -g); P=../../map3d/v/bin/python; N=15230; S=600; mkdir -p frh uith segh
for a in $(seq 0 $S $((N-1))); do b=$((a+S)); [ $b -gt $N ] && b=$N; s=$(printf %05d $a); [ -f segh/$s.mp4 ] && continue
 for poging in 1 2 3; do n=$(python3 -c "import os;print(sum(not os.path.exists('frh/%05d.jpg'%f) for f in range($a,$b)))"); [ "$n" = 0 ] && break; for k in 0 1 2 3; do node render.js frh $k/4/$a/$b 1920 > h$k.log 2>&1 & done; wait; done
 for k in 0 1 2 3; do $P mont_hd.py uith $k/4/$a/$b > hm$k.log 2>&1 & done; wait
 ffmpeg -v error -y -framerate 24 -start_number $a -i uith/%05d.jpg -frames:v $((b-a)) -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -g 48 segh/tmp.mp4 && [ "$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 segh/tmp.mp4)" = $((b-a)) ] && mv segh/tmp.mp4 segh/$s.mp4 && for f in $(seq $a $((b-1))); do g=$(printf %05d $f); rm -f frh/$g.jpg uith/$g.jpg; done; echo "$a-$b $(date -u +%H:%M:%S)"; done
ls segh/[01]*.mp4 | sort | sed "s#^segh/#file '#; s#\$#'#" > segh/lijst.txt; [ $(wc -l < segh/lijst.txt) = 26 ] && ffmpeg -v error -y -f concat -safe 0 -i segh/lijst.txt -i ../../tafel/vol.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart ../../video-fullhd.mp4 && echo HDKLAAR

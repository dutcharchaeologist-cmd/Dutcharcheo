# proef van de Indonesie-film in Full HD: opening (0-48 s) en slot (764-790 s)
B=/tmp/claude-0/s/482401277063/scratchpad/indonesie/werk; cd $B/wereld/film; export NODE_PATH=$(npm root -g); P=/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python; mkdir -p frh uith
for r in "0 1152 opening 0" "18336 18960 slot 764"; do set -- $r; a=$1; b=$2; naam=$3; t0=$4
 for poging in 1 2 3; do n=$(python3 -c "import os;print(sum(not os.path.exists('frh/%05d.jpg'%f) for f in range($a,$b)))"); [ "$n" = 0 ] && break; for k in 0 1 2 3 4; do node render.js frh $k/5/$a/$b 1920 > h$k.log 2>&1 & done; wait; done
 for k in 0 1 2 3; do $P ../../tafel/monti.py frh uith $k/4/$a/$b 1920 > hm$k.log 2>&1 & done; wait
 ffmpeg -v error -y -framerate 24 -start_number $a -i uith/%05d.jpg -ss $t0 -t $(python3 -c "print(($b-$a)/24)") -i ../../voice/vo.wav -frames:v $((b-a)) -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af apad -c:a aac -b:a 192k -shortest -movflags +faststart /tmp/claude-0/s/482401277063/scratchpad/indonesie-proef-$naam.mp4 && echo "$naam klaar $(date -u +%H:%M:%S)"
done; echo PROEFKLAAR
